"""E70: signal-close features only. No trades, labels or future membership criteria."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from backtesting.winner_pilot_data import DATA, SPLITS, checked
from modelFactory.oracle.security_continuity import load_security_discontinuities
from scripts.research import us_e69_reprise as prior
from scripts.research.us_e67_reprise import CANDIDATES
from scripts.research.us_e68_confirmations import base, cap, history, inputs

DOC = Path("doc/backtesting/us_e70_gagnants_20261228")
OUT = Path("artifacts/research/us_e70_gagnants/20261228-v1")
VOLUME = DATA / "volume.parquet"
PROTOCOL = Path("artifacts/research/us_e2_capacity/20261222-v1/protocol.json")
KEY = ["signal", "symbol"]
FLAGS = list("ABCDE")
REFERENCES = ("N", "C")
EXCEPTIONS = ("E70A", "E70B", "E70C", "E70D", "F")
ARMS = REFERENCES + EXCEPTIONS
FLAG = dict(zip(EXCEPTIONS, FLAGS, strict=True))
BARS = cap.source.OUT / "bars.parquet"


def rank_features(pool, dates):
    if not dates.is_unique or not dates.is_monotonic_increasing or pool.duplicated(["date", "symbol"]).any():
        raise ValueError("Invalid signal panel")
    z = pool[pool.date.isin(dates) & pool.oracle_rank.le(179)].copy()
    z["i"] = dates.get_indexer(z.date)
    z = z.sort_values(["symbol", "i"]).reset_index(drop=True)
    by_symbol = z.groupby("symbol", sort=False)
    ranks = np.full((len(z), 5), np.nan)
    probabilities = np.full_like(ranks, np.nan)
    for lag in range(5):
        old = by_symbol[["i", "version", "oracle_rank", "long_probability"]].shift(lag)
        gap = z.i - old.i
        mask = gap.between(0, 4)
        ix = np.flatnonzero(mask)
        ranks[ix, 4 - gap.iloc[ix].to_numpy(dtype=int)] = old.oracle_rank.to_numpy()[ix]
        ix = np.flatnonzero(mask & old.version.notna() & old.version.eq(z.version))
        probabilities[ix, 4 - gap.iloc[ix].to_numpy(dtype=int)] = old.long_probability.to_numpy()[ix]
    z["gain3"] = -base.slope(ranks[:, -3:], 3)
    z["gain5"] = -base.slope(ranks, 5)
    z["prob5"] = base.slope(probabilities, 5)
    z.loc[z.i < 4, ["gain5", "prob5"]] = np.nan
    z.loc[z.i < 2, "gain3"] = np.nan
    z["A"] = z.gain5.gt(1e-10) & (z.gain3 - z.gain5).gt(1e-10)
    z["B"] = z.prob5.gt(1e-12) & z.long_probability.gt(0.5)
    return z.drop(columns="i").rename(columns={"date": "signal"})


def market(legacy, dates):
    if legacy:
        prices = history.old.market()
        volume = pd.read_parquet(VOLUME)
        if not volume.index.equals(prices.dates):
            raise ValueError("Invalid volume calendar")
        volume = volume.reindex(columns=list(prices.cols))
    else:
        bars = pd.read_parquet(BARS)
        bars["date"] = pd.to_datetime(bars.date)
        grid = pd.DatetimeIndex(sorted(bars.date.unique()))
        bars = bars[bars.is_filled.eq(0)]
        names = sorted(bars.symbol.unique())
        prices, _ = inputs.src.price_panel(bars, grid, names)
        volume = bars.pivot(index="date", columns="symbol", values="volume").reindex(index=grid, columns=names)
    idx = prices.dates.get_indexer(dates)
    if idx.min() < 20 or not np.all(np.diff(idx) == 1):
        raise ValueError("Missing or non-contiguous history")
    return prices, volume.to_numpy(dtype=float)


def market_features(x, prices, volumes, breaks):
    i = prices.dates.get_indexer(x.signal)
    j = np.array([prices.cols.get(s, -1) for s in x.symbol])
    if (i < 20).any():
        raise ValueError("Missing history")
    close, opening = prices.close, prices.open
    spy = prices.cols["SPY"]
    valid = np.isfinite(close) & (close > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        ok = valid[1:] & valid[:-1] & (opening[1:] > 0) & (np.abs(opening[1:] / close[:-1] - 1) <= 0.45)
        ok &= (np.abs(close[1:] / close[:-1] - 1) <= 0.45) & (prices.split[1:] == 1)
    for symbol, items in breaks.items():
        if symbol in prices.cols:
            for b in items:
                mask = (prices.dates[:-1] <= b.last_predecessor_date) & (prices.dates[1:] >= b.first_successor_date)
                ok[mask, prices.cols[symbol]] = False
    errors = np.vstack([np.zeros(close.shape[1], int), np.cumsum(~ok, axis=0)])

    def complete(n, col):
        return (col >= 0) & (errors[i, col] == errors[i - n, col])

    with np.errstate(invalid="ignore", divide="ignore"):
        for n in (5, 20):
            delta = close[i, j] / close[i - n, j] - close[i, spy] / close[i - n, spy]
            x[f"relative{n}"] = np.where(complete(n, j) & complete(n, spy), delta, np.nan)
        current = close[i, j] / close[i - 3, j] - 1
        previous = close[i - 3, j] / close[i - 6, j] - 1
        v = volumes[i[:, None] - np.arange(13), j[:, None]]
        good = complete(12, j) & np.isfinite(v).all(axis=1) & (v > 0).all(axis=1)
        ratio = v[:, :3].mean(axis=1) / v[:, 3:].mean(axis=1)
    x["volume_ratio"] = np.where(good, ratio, np.nan)
    x["last3"] = np.where(complete(6, j), current, np.nan)
    x["prev3"] = np.where(complete(6, j), previous, np.nan)
    x["C"] = x.relative5.gt(0) & x.relative20.gt(0)
    x["D"] = x.last3.gt(0) & x.last3.gt(x.prev3) & x.volume_ratio.ge(1.25)
    x["votes"] = x[FLAGS[:4]].sum(axis=1)
    x["E"] = x.votes.ge(3)
    return x


def build(legacy):
    dates = pd.read_csv(prior.DOC / "signals.csv", parse_dates=["signal"], usecols=["signal", "selection"])
    dates = pd.DatetimeIndex(dates[dates.selection == ("B29" if legacy else "B5")].signal)
    cols = ["date", "symbol", "oracle_rank", "long_probability"]
    if legacy:
        pool = pd.read_parquet(history.old.PANEL, columns=cols)
        ids = pd.read_parquet(CANDIDATES, columns=["date", "symbol", "version"])
        pool = pool.merge(ids, on=["date", "symbol"], validate="1:1", how="left")
    else:
        pool = pd.read_parquet(cap.source.prior.RANKS, columns=[*cols, "long_model_sha256"]).rename(
            columns={"long_model_sha256": "version"}
        )
    x = rank_features(pool, dates)
    prices, volumes = market(legacy, dates)
    x = market_features(x, prices, volumes, load_security_discontinuities())
    x.to_parquet(OUT / ("B29.parquet" if legacy else "E49.parquet"), index=False)
    print("B29" if legacy else "E49", len(x), len(dates), flush=True)


def verify():
    hashes = json.loads((OUT / "features.json").read_bytes())
    for name, value in hashes.items():
        if cap.source.digest(Path(name)) != value:
            raise ValueError(f"Different features {name}")


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    DOC.mkdir(exist_ok=True, parents=True)
    checked(VOLUME, json.loads(PROTOCOL.read_bytes())["sha256"][VOLUME.as_posix()])
    checked(SPLITS)
    sources = [history.old.PANEL, cap.source.prior.RANKS, BARS, CANDIDATES, prior.DOC / "signals.csv"]
    base.verified(prior.DOC, sources)
    for legacy in (False, True):
        build(legacy)
    files = [
        *sources,
        VOLUME,
        SPLITS,
        DOC / "protocole.md",
        Path(__file__).resolve().relative_to(Path.cwd()),
        OUT / "E49.parquet",
        OUT / "B29.parquet",
    ]
    (OUT / "features.json").write_text(
        json.dumps({f.as_posix(): cap.source.digest(f) for f in files}, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
