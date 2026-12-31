"""E71: underperformance and stabilization measured before the proposed entry."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from modelFactory.oracle.security_continuity import load_security_discontinuities
from scripts.research import us_e70_gagnants as prior
from scripts.research.us_e70_gagnants import base, cap

DOC = Path("doc/backtesting/us_e71_rebonds_20261228")
OUT = Path("artifacts/research/us_e71_rebonds/20261228-v1")
WINDOWS = (3, 5, 10, 20, 40, 60)
HORIZONS = tuple(f"H{n}" for n in WINDOWS)
FLAGS = [*list("ABCDEF"), *HORIZONS]
EXCEPTIONS = tuple("E71" + v for v in "ABCDEF") + HORIZONS
FLAG = dict(zip(EXCEPTIONS, FLAGS, strict=True))
ARMS = prior.REFERENCES + EXCEPTIONS


def rules(x):
    for n in WINDOWS:
        x[f"H{n}"] = x[f"relative{n}"].lt(0)
    x["A"] = x.H5 & x.H20
    x["drop"] = x.A & (x.ret5.le(-0.05 + 1e-12) | x.ret20.le(-0.10 + 1e-12))
    x["B"] = x["drop"] & x.prev3.lt(0) & x.last3.gt(x.prev3)
    x["C"] = x["drop"] & x.gain5.gt(1e-10)
    x["D"] = x["drop"] & x.prob5.gt(1e-12)
    x["E"] = x["drop"] & x.stable & x.pressure.lt(x.prev_pressure)
    x["F"] = (x.B | x.E) & (x.C | x.D)
    x["votes"] = x[["B", "C", "D", "E"]].sum(axis=1)
    return x


def market_features(x, prices, volumes, breaks):
    i = prices.dates.get_indexer(x.signal)
    j = np.array([prices.cols.get(s, -1) for s in x.symbol])
    if (i < 60).any():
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
        for n in WINDOWS:
            ret = close[i, j] / close[i - n, j] - 1
            benchmark = close[i, spy] / close[i - n, spy] - 1
            rel = np.where(complete(n, j) & complete(n, spy), ret - benchmark, np.nan)
            if n in (5, 20):
                np.testing.assert_allclose(x[f"relative{n}"], rel, atol=1e-12, rtol=0)
            x[f"ret{n}"] = np.where(complete(n, j), ret, np.nan)
            x[f"relative{n}"] = rel
        # Seven closes define two non-overlapping blocks of three daily returns.
        dates = i[:, None] + np.arange(-6, 1)
        p = close[dates, j[:, None]]
        v = volumes[dates[:, 1:], j[:, None]]
        good = complete(6, j) & np.isfinite(v).all(axis=1) & (v > 0).all(axis=1)
        downside = np.maximum(0.0, 1 - p[:, 1:] / p[:, :-1])
        new = p[:, -3:]
        old = p[:, 1:4]
        narrow = new.max(axis=1) / new.min(axis=1) <= old.max(axis=1) / old.min(axis=1)
        x["stable"] = good & narrow & (p[:, -1] >= p[:, -3:-1].min(axis=1))
        for field, part in (("pressure", slice(3, 6)), ("prev_pressure", slice(0, 3))):
            value = (downside[:, part] * v[:, part]).sum(axis=1) / v[:, part].sum(axis=1)
            x[field] = np.where(good, value, np.nan)
    return rules(x)


def verify():
    hashes = json.loads((OUT / "features.json").read_bytes())
    for name, value in hashes.items():
        if cap.source.digest(Path(name)) != value:
            raise ValueError(f"Different features {name}")


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    DOC.mkdir(exist_ok=True, parents=True)
    prior.verify()
    files = [DOC / "protocole.md", Path(__file__).resolve().relative_to(Path.cwd()), prior.OUT / "features.json"]
    for name in ("E49.parquet", "B29.parquet"):
        path = prior.OUT / name
        base.verified(prior.DOC, [path])
        data = pd.read_parquet(
            path, columns=["signal", "symbol", "gain5", "prob5", "relative5", "relative20", "last3", "prev3"]
        )
        dates = pd.DatetimeIndex(sorted(data.signal.unique()))
        prices, volume = prior.market(name.startswith("B29"), dates)
        features = market_features(data, prices, volume, load_security_discontinuities())
        features.to_parquet(OUT / name, index=False)
        files.extend([path, OUT / name])
        print(name, len(features), len(dates), flush=True)
    (OUT / "features.json").write_text(
        json.dumps({f.as_posix(): cap.source.digest(f) for f in files}, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
