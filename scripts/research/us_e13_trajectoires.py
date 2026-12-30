"""E13. Compare daily observations, unordered summaries and ordered paths at matched horizons."""

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e12_regimes as previous
from scripts.research.us_e12_regimes import E9, audit, data, digest

DOC = Path("doc/backtesting/us_e13_trajectoires_20261223")
OUT = data.RESEARCH / "us_e13_trajectoires/20261223-v1"
YEARS = range(2022, 2027)
WINDOWS = (5, 10, 20, 60)
CHANNELS = ("gap", "day", "low", "log_volume", "spy", "absolute", "market_interaction")
TARGETS = ["stop1", "stop2", "stop3", "gap7", "large", "net"]
KEY = ["date", "symbol"]
WIDTH = len(CHANNELS)
MAX = max(WINDOWS)
DIM = WIDTH * (MAX + 4 * len(WINDOWS))
ARMS = ["day", *[f"{a}{h}" for h in WINDOWS for a in ("summary", "path")], "summary", "e13"]


def seal():
    file = previous.OUT / "protocol.json"
    if digest(file) != json.loads((previous.DOC / "manifest.json").read_bytes())["hashes"][file.as_posix()]:
        raise ValueError("Changed E12 archive")
    previous.seal()
    files = [
        DOC / "protocole.md",
        Path(__file__),
        Path(__file__).with_name("us_e13_portfolio.py"),
        file,
        previous.DOC / "manifest.json",
        E9 / "panel.json",
    ]
    hashes = {p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}
    OUT.mkdir(exist_ok=True, parents=True)
    spec = OUT / "protocol.json"
    if spec.exists():
        if json.loads(spec.read_bytes())["hashes"] != hashes:
            raise ValueError("Changed E13 protocol")
    else:
        with spec.open("x", encoding="utf-8") as handle:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": hashes}, handle, indent=2)


def columns(h, ordered):
    if h == 1:
        return np.arange(WIDTH)
    offset = WIDTH * (MAX + 4 * WINDOWS.index(h))
    return np.r_[0 : WIDTH * (h if ordered else 1), offset : offset + 4 * WIDTH]


def design(observations, idx):
    # Rows are contiguous within each instrument, most recent observation first.
    if idx.min() < MAX - 1:
        raise ValueError("Insufficient history")
    rows = observations[idx[:, None] - np.arange(MAX)]
    out = np.empty((len(idx), DIM), dtype=float)
    out[:, : MAX * WIDTH] = rows.reshape(len(idx), -1)
    for k, h in enumerate(WINDOWS):
        a = rows[:, :h, :]
        start = (MAX + 4 * k) * WIDTH
        out[:, start : start + 4 * WIDTH] = np.hstack([a.mean(axis=1), a.std(axis=1), a.min(axis=1), a.max(axis=1)])
    return out


def outcomes(op, low, idx):
    entry = op[idx + 1]
    stop = 0.95 * entry
    touched = low[idx[:, None] + np.arange(1, 11)] <= stop[:, None]
    hit = touched.any(axis=1)
    first = touched.argmax(axis=1) + 1
    gap = op[idx + first]
    exit_price = np.where(hit, np.minimum(gap, stop), op[idx + 11])
    net = exit_price / entry * (1 - 0.0008) / (1 + 0.0008) - 1
    return np.column_stack([*(hit & (first <= h) for h in (1, 2, 3)), hit & (gap <= entry * 0.93), net >= 0.15, net])


def channels(grid, market):
    c = grid.close
    factor = grid.adj_close.fillna(c) / c
    op, lo, close = (grid[name] * factor for name in ("open", "low", "close"))
    prev = close.shift()
    ratio = close / prev - 1
    gap = op / prev - 1
    for row in pd.read_csv(data.SPLITS).drop_duplicates(["symbol", "event_ex_date"]).itertuples():
        key = (row.symbol, pd.Timestamp(row.event_ex_date))
        if key in grid.index and abs((1 + gap.at[key]) * row.split_ratio - 1) < 0.15:
            gap.at[key] = (1 + gap.at[key]) * row.split_ratio - 1
            ratio.at[key] = (1 + ratio.at[key]) * row.split_ratio - 1
    valid = grid.is_filled.eq(0) & grid.volume.gt(0) & op.gt(0) & lo.gt(0) & close.gt(0) & lo.le(op) & lo.le(close)
    ok = valid & valid.shift(fill_value=False) & ratio.abs().lt(0.8) & gap.abs().lt(0.8)
    for key in ("instrument_id", "data_source", "data_adjustment"):
        ok &= grid[key].eq(grid[key].shift()) & grid[key].notna()
    ok &= (
        grid.index.get_level_values("symbol")
        .to_series(index=grid.index)
        .eq(grid.index.get_level_values("symbol").to_series(index=grid.index).shift())
    )
    ret = ratio.clip(-0.3, 0.3)
    spy = market.reindex(grid.index.get_level_values("date")).to_numpy()
    logvol = np.log(grid.volume.where(grid.volume.gt(0))).diff().clip(-3, 3)
    values = np.column_stack(
        [
            gap.clip(-0.3, 0.3),
            (close / op - 1).clip(-0.3, 0.3),
            (lo / op - 1).clip(-0.3, 0.3),
            logvol,
            spy,
            ret.abs(),
            ret * spy,
        ]
    )
    values[~ok.to_numpy()] = np.nan
    return values, op.to_numpy(), lo.to_numpy()


def chunk(number, calendar, market, panel, selected):
    bars = pd.read_parquet(E9 / f"bars/{number}.parquet")
    grid = bars.set_index(["symbol", "date"]).reindex(
        pd.MultiIndex.from_product([bars.symbol.unique(), calendar], names=["symbol", "date"])
    )
    a, op, lo = channels(grid, market)
    idx = grid.index.get_indexer(pd.MultiIndex.from_frame(panel[["symbol", "date"]]))
    if (idx < 0).any() or (idx % len(calendar) < MAX).any():
        raise ValueError("Invalid history grid")
    y = np.full((len(panel), len(TARGETS)), np.nan)
    qualified = panel.net.notna().to_numpy()
    if not np.array_equal(calendar[idx[qualified] % len(calendar) + 11], panel.available[qualified]):
        raise ValueError("Incorrect maturity")
    y[qualified] = outcomes(op, lo, idx[qualified])
    np.testing.assert_allclose(y[:, -1], panel.net, atol=1e-10, rtol=0)
    x = design(a, idx)
    good = np.isfinite(x).all(axis=1)
    # Accumulate sufficient statistics once per first eligible year.
    stamps = panel.available.dt.year.fillna(9998).to_numpy().astype(int) + 1
    first = np.maximum(2022, stamps)
    cross = {}
    for year in YEARS:
        mask = good & qualified & (first == year)
        if mask.any():
            m = np.column_stack([np.ones(mask.sum()), x[mask], y[mask]])
            cross[year] = (m.T @ m, panel.available[mask].max())
    take = panel.set_index(KEY).index.isin(selected)
    picked = panel.loc[take, [*KEY, "available"]].copy()
    picked[TARGETS] = y[take]
    picked["valid"] = good[take]
    return cross, picked, x[take], int(good.sum()), int((good & qualified).sum())


def collect():
    spy = pd.read_parquet(E9 / "benchmark.parquet").set_index("date")
    market = spy.close.where(spy.is_filled.eq(0)).pct_change(fill_method=None).clip(-0.3, 0.3)
    slate = pd.read_parquet(audit.PANEL, columns=[*KEY, "selected"])
    selected = slate[slate.selected & slate.date.ge("2021-01-01")].set_index(KEY).index
    dim = DIM + 1 + len(TARGETS)
    total = {year: np.zeros((dim, dim)) for year in YEARS}
    known = dict.fromkeys(YEARS, pd.Timestamp.min)
    rows, features, coverage = [], [], []
    for k, r in enumerate(json.loads((E9 / "panel.json").read_bytes()), 1):
        path = E9 / "panels" / (r["number"] + ".parquet")
        if digest(path) != r["sha256"]:
            raise ValueError("Changed E9 labels")
        panel = pd.read_parquet(path, columns=[*KEY, "available", "net"])
        cross, frame, x, n, q = chunk(r["number"], spy.index, market, panel, selected)
        rows.append(frame)
        features.append(x)
        coverage.append({"chunk": r["number"], "rows": len(panel), "complete": n, "qualified": q})
        for year, (m, t) in cross.items():
            total[year] += m
            known[year] = max(known[year], t)
        if k % 12 == 0:
            print("Partitions", k, flush=True)
    pd.DataFrame(coverage).to_csv(DOC / "coverage.csv", index=False)
    obs = pd.concat(rows, ignore_index=True)
    if not obs.set_index(KEY, verify_integrity=True).index.sort_values().equals(selected.sort_values()):
        raise ValueError("Missing selected B29 rows")
    return total, known, obs, np.vstack(features)


def solve(m, cols):
    n = m[0, 0]
    ids = 1 + cols
    center = m[0, ids] / n
    scale = np.sqrt(np.maximum(m.diagonal()[ids] / n - center**2, 1e-12))
    mean_y = m[0, -len(TARGETS) :] / n
    gram = (m[np.ix_(ids, ids)] / n - np.outer(center, center)) / np.outer(scale, scale)
    rhs = (m[ids, -len(TARGETS) :] / n - np.outer(center, mean_y)) / scale[:, None]
    beta = np.linalg.solve(gram + 0.01 * np.eye(len(ids)), rhs) / scale[:, None]
    return np.vstack([mean_y - center @ beta, beta])


def constrain(pred):
    out = pred.copy()
    out[:, :-1] = np.clip(out[:, :-1], 0, 1)
    out[:, :3] = np.maximum.accumulate(out[:, :3], axis=1)
    return out


def fit(total, known, obs, x):
    moments = np.zeros_like(total[2022])
    frames, records = [], []
    for year in YEARS:
        moments += total[year]
        start = pd.Timestamp(year, 1, 1)
        if known[year] >= start:
            raise ValueError("Pending training labels")
        test = obs.date.dt.year.eq(year)
        calibration = obs.valid & obs.available.lt(start) & obs.net.notna()
        years = obs.loc[test].copy()
        predictions, weights = {}, {}
        for arm, h, ordered in [
            ("day", 1, False),
            *((a + str(h), h, a == "path") for h in WINDOWS for a in ("summary", "path")),
        ]:
            cols = columns(h, ordered)
            model = solve(moments, cols)
            weights[arm] = model
            predictions[arm] = constrain(x[:, cols] @ model[1:] + model[0])
        for name, family in [("summary", "summary"), ("e13", "path")]:
            predictions[name] = np.mean([predictions[family + str(h)] for h in WINDOWS], axis=0)
        np.savez(OUT / f"weights-{year}.npz", **weights)
        for arm, p in predictions.items():
            lo, hi = np.quantile(p[calibration, -1], [0.10, 0.25])
            years[[arm + "_" + t for t in TARGETS]] = np.where(years.valid.to_numpy()[:, None], p[test], np.nan)
            years[arm] = np.select([p[test, -1] <= lo, p[test, -1] <= hi], [0.5, 0.7], default=1.0)
            years.loc[~years.valid, arm] = 1.0
            records.append(
                {
                    "year": year,
                    "arm": arm,
                    "n": int(moments[0, 0]),
                    "known": known[year],
                    "calibration": int(calibration.sum()),
                    "q10": lo,
                    "q25": hi,
                }
            )
        frames.append(years)
    pd.DataFrame(records).to_csv(DOC / "fits.csv", index=False)
    result = pd.concat(frames).sort_values(KEY)
    result.to_parquet(OUT / "scores.parquet", index=False)
    return result


def calculate():
    seal()
    with threadpool_limits(limits=4, user_api="blas"):
        return fit(*collect())
