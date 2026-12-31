"""E46. Relative resilience of individual B29 proposals in severe down markets."""

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e19_rotation as sector
from scripts.research import us_e31_divergences as archive
from scripts.research import us_e45_replay as old
from scripts.research.us_e45_replay import e

DOC = Path("doc/backtesting/us_e46_resistance_20261227")
OUT = Path("artifacts/research/us_e46_resistance/20261227-v1")
BASE = ["B29", "E42", "E43", "E44", "switch", "E45"]
RULES = ["E46", "market_only", "sector_only", "joint_day", "sector_strong", "partial", "blanket"]
ARMS = BASE + RULES
HORIZONS = (3, 5, 10, 20)


def matches(path, expected):
    if e.digest(path) == expected:
        return True
    if path.suffix not in (".py", ".md"):
        return False
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == expected


def seal():
    OUT.mkdir(exist_ok=True, parents=True)
    inputs = [DOC / "protocole.md", Path("scripts/research/us_e46_resistance.py")]
    sources = {
        old.DOC / "manifest.json": [
            old.OUT / "allocation.json",
            old.DOC / "signals.csv",
            old.DOC / "proposals.csv",
            old.DOC / "accounts.csv",
            old.OUT / "equity.csv",
            old.DOC / "protocole.md",
        ],
        archive.OUT / "protocol.json": [archive.SPLITS, archive.base.SPY, *archive.BARS],
        sector.OUT / "protocol.json": [sector.ETF, Path("scripts/research/us_e19_rotation.py")],
    }
    for folder in (e.e41.OUT, e.OUT, old.prior.OUT, old.old.OUT, old.OUT):
        for name in ("protocol.json", "replay.json" if folder == e.OUT else "allocation.json"):
            if folder == e.e41.OUT and name != "protocol.json":
                continue
            lock = folder / name
            sources[lock] = [Path(p) for p in json.loads(lock.read_bytes())["hashes"]]
    for spec, files in sources.items():
        hashes = json.loads(spec.read_bytes())["hashes"]
        if spec.parent == archive.OUT and {Path(k) for k in hashes if Path(k).parent == sector.E9 / "bars"} != set(
            archive.BARS
        ):
            raise ValueError("Incomplete price archive")
        for path in files:
            if not matches(path, hashes[path.as_posix()]):
                raise ValueError(f"Different source {path}")
        inputs.extend([spec, *files])
    e.freeze(OUT / "protocol.json", inputs)


def trajectories(z, stocks, funds):
    """E19 association uses only sessions ending before the first resilience return."""
    if not stocks.index.equals(funds.index) or not stocks.index.is_unique or not stocks.index.is_monotonic_increasing:
        raise ValueError("Invalid calendar")
    i = stocks.index.get_indexer(z.date)
    j = stocks.columns.get_indexer(z.symbol)
    if i.min() < 79 or j.min() < 0:
        raise ValueError("Unknown observation")
    names, quality, _ = sector.proxy(stocks, funds, funds, i, j)
    k = funds.columns.get_indexer(names)
    x = z.assign(etf=names, correlation=quality)
    for h in (1, *HORIZONS):
        rows = i[:, None] - np.arange(h)
        x[f"stock{h}"] = stocks.to_numpy()[rows, j[:, None]].sum(axis=1)
        values = funds.to_numpy()[rows, k[:, None]].sum(axis=1)
        x[f"fund{h}"] = np.where(k >= 0, values, np.nan)
    return x


def allocate(z):
    x = z.copy()
    if not np.isfinite(x.ret3).all() or not (x.E44.le(x.E43) & x.E43.le(1) & x.E44.gt(0)).all():
        raise ValueError("Invalid proposal")
    stock = x[[f"stock{h}" for h in HORIZONS]].to_numpy()
    fund = x[[f"fund{h}" for h in HORIZONS]].to_numpy()
    x["eligible46"] = x.state.eq(2) & x.ret3.lt(0)
    x["stock_ok"] = np.isfinite(stock).all(axis=1)
    x["covered"] = x.stock_ok & np.isfinite(fund).all(axis=1)
    x["votes46"] = ((stock > 0) & (stock > fund)).sum(axis=1)
    restore = x.covered & x.votes46.ge(3)
    rules = {
        "E46": restore,
        "market_only": x.stock_ok & ((stock > 0).sum(axis=1) >= 3),
        "sector_only": x.covered & ((stock > fund).sum(axis=1) >= 3),
        "joint_day": x.stock1.gt(0) & x.stock1.gt(x.fund1),
        "sector_strong": x.covered & (((stock > 0) & (fund > 0)).sum(axis=1) >= 3),
        "partial": restore,
        "blanket": True,
    }
    for arm, mask in rules.items():
        x[arm] = x.E44.where(~(x.eligible46 & mask), x.E42 if arm == "partial" else x.E43)
    return x


def main():
    seal()
    z = pd.read_csv(old.DOC / "proposals.csv", parse_dates=["date"], float_precision="round_trip")
    d = pd.read_csv(old.DOC / "signals.csv", index_col="date", parse_dates=True, float_precision="round_trip")
    z = z.join(d[["ret3"]], on="date", validate="m:1")
    benchmark = pd.read_parquet(archive.base.SPY).set_index("date").loc["2021" : d.index[-1]]
    spy = benchmark.close.where(benchmark.is_filled.eq(0))
    np.testing.assert_allclose(spy.pct_change(3, fill_method=None).loc[d.index], d.ret3, atol=1e-12)
    splits = (
        pd.read_csv(archive.SPLITS, parse_dates=["event_ex_date"])
        .rename(columns={"event_ex_date": "date"})
        .drop_duplicates(sector.KEY)
        .set_index(sector.KEY)
        .split_ratio
    )
    funds = sector.relative(pd.read_parquet(sector.ETF), spy, splits)
    parts = []
    for file in archive.BARS:
        bars = pd.read_parquet(
            file,
            filters=[
                ("date", ">=", spy.index[0]),
                ("date", "<=", spy.index[-1]),
                ("symbol", "in", z.symbol.unique().tolist()),
            ],
        )
        if not bars.empty:
            parts.append(sector.relative(bars, spy, splits))
    stocks = pd.concat(parts, axis=1, verify_integrity=True)
    x = allocate(trajectories(z, stocks, funds))
    x.to_csv(DOC / "proposals.csv", index=False)
    print(x[x.eligible46].groupby(x.date.dt.year).agg(proposals=("symbol", "size"), covered=("covered", "sum")))
    print(x[RULES].gt(x.E44, axis=0).groupby(x.date.dt.year).sum())


if __name__ == "__main__":
    main()
