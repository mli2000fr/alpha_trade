"""E19. Historical leadership and sector rotation, offline only."""

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e18_etats as prev
from scripts.research.us_e12_regimes import E9, ETF, audit, data, digest

DOC = Path("doc/backtesting/us_e19_rotation_20261223")
OUT = data.RESEARCH / "us_e19_rotation/20261223-v1"
HORIZONS = (5, 10, 20, 60)
ARMS = ("reference", "strength", "rotation", "e19")
KEY = ["date", "symbol"]
SEED = 20261223


def seal():
    prev.seal()
    OUT.mkdir(exist_ok=True, parents=True)
    prior = json.loads((prev.DOC / "manifest.json").read_bytes())["hashes"]
    for name in ("daily.csv", "equity.csv", "protocol.json"):
        path = prev.OUT / name
        if digest(path) != prior[path.as_posix()]:
            raise ValueError(f"Different E18 archive {name}")
    files = [
        Path(__file__),
        Path(__file__).with_name("us_e19_portfolio.py"),
        DOC / "protocole.md",
        prev.DOC / "manifest.json",
        audit.PANEL,
        ETF,
        data.SPLITS,
        E9 / "benchmark.parquet",
    ]
    hashes = {p.resolve().relative_to(audit.ROOT).as_posix(): digest(p) for p in files}
    file = OUT / "protocol.json"
    if file.exists():
        if json.loads(file.read_bytes())["hashes"] != hashes:
            raise ValueError("Changed E19 protocol")
    else:
        with file.open("x", encoding="utf-8") as handle:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": hashes}, handle, indent=2)


def relative(bars, spy, splits):
    """Log price performance versus SPY. Never cross a missing session or a change of identity."""
    x = bars.sort_values(["symbol", "date"]).copy()
    previous = x.close.shift()
    ok = x.is_filled.eq(0) & x.close.gt(0) & x.open.gt(0)
    valid = ok & ok.shift(fill_value=False)
    for col in ["symbol", "instrument_id", "data_source", "data_adjustment"]:
        valid &= x[col].notna() & x[col].eq(x[col].shift())
    idx = spy.index.get_indexer(x.date)
    if idx.min() < 0:
        raise ValueError("Non-market date")
    valid &= np.diff(idx, prepend=-2) == 1
    ratio = x.close / previous
    split = splits.reindex(pd.MultiIndex.from_frame(x[KEY])).fillna(1).to_numpy()
    adjusted = (x.open * split / previous - 1).abs() < 0.15
    raw = ratio.where(~adjusted, ratio * split) - 1
    logret = np.log1p(raw.where(valid & raw.abs().lt(0.8)).clip(-0.30, 0.30))
    prices = x[KEY].assign(logret=logret).pivot(index="date", columns="symbol", values="logret").reindex(spy.index)
    return prices.sub(np.log(spy).diff(), axis=0)


def momentum(r, scale):
    values = {h: r.rolling(h, min_periods=h).sum() for h in HORIZONS}
    strength = sum(np.tanh(values[h] / (scale * np.sqrt(h))) for h in HORIZONS) / len(HORIZONS)
    now = np.tanh(values[20] / (scale * np.sqrt(20)))
    rotation = 0.5 * strength + 0.25 * (now - now.shift(20))
    return {
        **{f"rel{h}": v for h, v in values.items()},
        "prior20": values[20].shift(20),
        "strength": strength,
        "rotation": rotation,
    }


def association(stock, etfs):
    """Rows are decisions, columns the 60 common sessions ending at t-20."""
    ok = np.isfinite(stock) & np.isfinite(etfs)
    n = ok.sum(axis=1)

    def center(x):
        mean = np.where(ok, x, 0.0).sum(axis=1) / np.maximum(n, 1)
        return np.where(ok, x - mean[:, None], 0.0)

    a, b = center(stock), center(etfs)
    den = np.sqrt((a * a).sum(axis=1) * (b * b).sum(axis=1))
    return np.divide((a * b).sum(axis=1), den, out=np.full(len(n), np.nan), where=(den > 1e-14) & (n >= 50))


def proxy(r, etfs, rotation, i, j):
    if i.min() < 79:
        raise ValueError("Insufficient warm-up")
    rows = i[:, None] - np.arange(20, 80)
    stocks = r.to_numpy()[rows, j[:, None]]
    corr = np.stack([association(stocks, etfs[col].to_numpy()[rows]) for col in etfs], axis=1)
    best = np.where(np.isfinite(corr), corr, -np.inf).argmax(axis=1)
    quality = corr[np.arange(len(i)), best]
    sector = rotation.to_numpy()[i, best]
    valid = (quality >= 0.20) & np.isfinite(sector)
    return np.where(valid, etfs.columns.to_numpy()[best], None), quality, np.where(valid, sector, np.nan)


def classify(frame):
    # Compare both periods in the same point-in-time universe.
    valid = frame.rel20.notna() & frame.prior20.notna() & frame.strength.notna()
    dates = frame.date
    count = valid.groupby(dates).transform("sum")

    def leader(series):
        rank = series.where(valid).groupby(dates).rank(ascending=False, method="average")
        return (rank <= count // 4) & series.gt(0)

    past, current = leader(frame.prior20), leader(frame.rel20)
    enough = valid & count.ge(0.9 * valid.groupby(dates).transform("size"))
    return np.select(
        [~enough, past & current, current, past], ["unknown", "persistent", "new", "faded"], default="other"
    )


def calculate():
    seal()
    dates = pd.read_csv(prev.OUT / "daily.csv", index_col=0, parse_dates=[0]).loc["2022":].index
    benchmark = pd.read_parquet(E9 / "benchmark.parquet").set_index("date").loc["2021" : dates[-1]]
    spy = benchmark.close.where(benchmark.is_filled.eq(0))
    if not spy.loc["2022":].index.equals(dates) or spy.isna().any():
        raise ValueError("Calendar")
    panel = pd.read_parquet(
        audit.PANEL, columns=[*KEY, "oracle_rank", "long_probability", "selected", "net", "available"]
    )
    panel = panel[panel.date.isin(dates)].copy()
    if panel.duplicated(KEY).any() or not panel.groupby("date").size().reindex(dates).eq(179).all():
        raise ValueError("Oracle membership")
    splits = (
        pd.read_csv(data.SPLITS, parse_dates=["event_ex_date"])
        .rename(columns={"event_ex_date": "date"})
        .drop_duplicates(KEY)
        .set_index(KEY)
        .split_ratio
    )
    etfs = relative(pd.read_parquet(ETF), spy, splits)
    sector = momentum(etfs, 0.01)["rotation"]
    sector.to_csv(DOC / "sectors.csv", index_label="date")
    parts = []
    for file in sorted((E9 / "bars").glob("*.parquet")):
        bars = pd.read_parquet(file, filters=[("date", ">=", spy.index[0]), ("date", "<=", dates[-1])])
        v = panel[panel.symbol.isin(bars.symbol.unique())].copy()
        if v.empty:
            continue
        r = relative(bars, spy, splits)
        i = spy.index.get_indexer(v.date)
        j = r.columns.get_indexer(v.symbol)
        if i.min() < 0 or j.min() < 0:
            raise ValueError("Unknown observation")
        for col, values in momentum(r, 0.02).items():
            v[col] = values.to_numpy()[i, j]
        v["etf"], v["corr"], v["sector"] = proxy(r, etfs, sector, i, j)
        parts.append(v)
    frame = pd.concat(parts).sort_values(["date", "oracle_rank"]).reset_index(drop=True)
    if len(frame) != len(panel) or frame.duplicated(KEY).any():
        raise ValueError("Unmatched candidate")
    frame["group"] = classify(frame)
    frame["e19"] = 0.8 * frame.rotation + 0.2 * frame.sector.fillna(frame.rotation)
    frame.loc[frame.sector.isna(), "e19"] = frame.rotation
    frame.to_parquet(OUT / "candidates.parquet", index=False)
    selected = frame[frame.selected].copy()
    print(len(frame), "candidates", len(selected), "LONG", selected.etf.notna().sum(), "ETF links", flush=True)
    return selected
