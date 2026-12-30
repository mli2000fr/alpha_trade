"""Shared lagged features for the E1-E12 retrospective and E14, local archives only."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e13_trajectoires as old
from scripts.research.us_e13_trajectoires import E9, KEY, TARGETS, WINDOWS, audit, data, digest

DOC = Path("doc/backtesting/us_e14_formes_20261223")
OUT = data.RESEARCH / "us_e14_formes/20261223-v1"
DAY = list(old.CHANNELS)
STATS = [f"{stat}_{c}_{h}" for h in WINDOWS for stat in ("mean", "std", "min", "max") for c in DAY]
SHAPES = [
    "accel",
    "slowdown",
    "bounce",
    "drawdown",
    "vol_shift",
    "squeeze",
    "accumulation",
    "dry_drop",
    "price_volume",
    "relative_accel",
    "resistance",
    "relative_volume",
]
FORMS = [f"{s}_{h}" for h in WINDOWS for s in SHAPES]


def shapes(rows):
    """The leading column of the time dimension is today's close."""
    features = []
    for h in WINDOWS:
        x = rows[:, :h, :]
        r = np.clip((1 + x[:, :, 0]) * (1 + x[:, :, 1]) - 1, -0.3, 0.3)
        market = x[:, :, 4]
        logvol = x[:, :, 3]
        mid = h // 2
        newest, older = r[:, :mid], r[:, mid:]
        a, b = newest.mean(axis=1), older.mean(axis=1)
        rel = r - market
        v = logvol[:, :mid].mean(axis=1)
        cumulative = np.cumsum(np.log1p(r), axis=1)
        stress = market < 0
        count = stress.sum(axis=1)
        down = np.divide(np.where(stress, rel, 0).sum(axis=1), np.maximum(count, 1))
        short = newest.std(axis=1)
        base = older.std(axis=1)
        recent = max(1, h // 5)
        expansion = np.abs(r[:, :recent]).mean(axis=1) - np.abs(r[:, recent:mid]).mean(axis=1)
        squeeze = expansion * (np.abs(r[:, recent:mid]).mean(axis=1) < np.abs(older).mean(axis=1))
        features.extend(
            [
                a - b,
                (a - b) * (b < 0),
                np.maximum(0, cumulative.max(axis=1)),
                np.minimum(0, cumulative.min(axis=1)),
                short - base,
                squeeze,
                v * (np.abs(a) < 0.005),
                np.maximum(-v, 0) * np.maximum(-a, 0),
                (r * logvol).mean(axis=1) - r.mean(axis=1) * logvol.mean(axis=1),
                rel[:, :mid].mean(axis=1) - rel[:, mid:].mean(axis=1),
                down,
                (rel * logvol).mean(axis=1),
            ]
        )
    return np.column_stack(features)


def build_part(panel, ranks, number, market):
    bars = pd.read_parquet(E9 / f"bars/{number}.parquet")
    cal = market.index
    grid = bars.set_index(["symbol", "date"]).reindex(
        pd.MultiIndex.from_product([bars.symbol.unique(), cal], names=["symbol", "date"])
    )
    a, op, lo = old.channels(grid, market)
    v = ranks[ranks.symbol.isin(bars.symbol.unique())].merge(panel, on=KEY, how="left", validate="1:1", indicator=True)
    idx = grid.index.get_indexer(pd.MultiIndex.from_frame(v[["symbol", "date"]]))
    if (idx < 0).any() or (idx % len(cal) < old.MAX).any():
        raise ValueError("Invalid history")
    qualified = v.net.notna().to_numpy()
    if not np.array_equal(cal[idx[qualified] % len(cal) + 11], v.available[qualified]):
        raise ValueError("Maturity")
    result = old.outcomes(op, lo, idx[qualified])
    np.testing.assert_allclose(result[:, -1], v.net[qualified], atol=1e-10, rtol=0)
    v.loc[qualified, TARGETS[:-1]] = result[:, :-1]
    x = old.design(a, idx)
    v["valid"] = np.isfinite(x).all(axis=1) & v._merge.eq("both")
    tail = old.MAX * old.WIDTH
    lag = x[:, :tail].reshape(len(v), old.MAX, old.WIDTH)
    table = pd.DataFrame(np.column_stack([lag[:, 0], x[:, tail:], shapes(lag)]), columns=DAY + STATS + FORMS)
    return v.drop(columns="_merge").join(table), x


def rebuild():
    old.seal()
    hashes = json.loads((old.DOC / "manifest.json").read_bytes())["hashes"]
    for path in [
        old.OUT / "protocol.json",
        old.OUT / "scores.parquet",
        old.DOC / "fits.csv",
        *[old.OUT / f"weights-{year}.npz" for year in old.YEARS],
    ]:
        if digest(path) != hashes[path.as_posix()]:
            raise ValueError("Changed E13 archive")
    spy = pd.read_parquet(E9 / "benchmark.parquet").set_index("date")
    market = spy.close.where(spy.is_filled.eq(0)).pct_change(fill_method=None).clip(-0.3, 0.3)
    ranks = pd.read_parquet(audit.PANEL, columns=[*KEY, "selected", "oracle_rank", "long_probability", "long_auc"])
    ranks = ranks[ranks.date.ge("2021-01-01")]
    frames, raw = [], []
    for item in json.loads((E9 / "panel.json").read_bytes()):
        path = E9 / "panels" / (item["number"] + ".parquet")
        if digest(path) != item["sha256"]:
            raise ValueError("Changed E9 outcomes")
        panel = pd.read_parquet(
            path, columns=[*KEY, "available", "net"], filters=[("date", ">=", pd.Timestamp("2021-01-01"))]
        )
        part, x = build_part(panel, ranks, item["number"], market)
        frames.append(part)
        raw.append(x)
    obs = pd.concat(frames, ignore_index=True)
    if len(obs) != len(ranks) or obs.duplicated(KEY).any():
        raise ValueError("Oracle membership")
    matrix = np.vstack(raw)
    fits = pd.read_csv(old.DOC / "fits.csv")
    for year in old.YEARS:
        take = obs.date.dt.year.eq(year)
        x = matrix[take]
        with np.load(old.OUT / f"weights-{year}.npz") as weights:
            for arm, ordered in [("day", False), ("summary", False), ("e13", True)]:
                pred = []
                for h in [1] if arm == "day" else WINDOWS:
                    name = "day" if h == 1 else ("path" if ordered else "summary") + str(h)
                    beta = weights[name][:, -1]
                    pred.append(x[:, old.columns(h, ordered)] @ beta[1:] + beta[0])
                score = np.mean(pred, axis=0)
                cut = fits[(fits.year == year) & (fits.arm == arm)].iloc[0]
                f = np.select([score <= cut.q10, score <= cut.q25], [0.5, 0.7], default=1.0)
                obs.loc[take, "old_" + arm] = np.where(obs.valid[take], f, 1.0)
    actual = obs[obs.selected & obs.date.dt.year.ge(2022)].set_index(KEY).sort_index()
    expected = pd.read_parquet(old.OUT / "scores.parquet").set_index(KEY).sort_index()
    assert actual.index.equals(expected.index)
    for arm in ["day", "summary", "e13"]:
        np.testing.assert_array_equal(actual["old_" + arm], expected[arm])
    OUT.mkdir(exist_ok=True, parents=True)
    obs.sort_values(KEY).to_parquet(OUT / "panel.parquet", index=False)
    print("Verified", len(actual), "selections,", len(obs), "candidates", flush=True)


if __name__ == "__main__":
    with threadpool_limits(limits=4, user_api="blas"):
        rebuild()
