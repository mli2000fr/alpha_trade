"""E119. Flip a single day's E116-A budget, keeping subsequent signals unchanged."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e118_protection import SRC, A, decisions, prev, sim

DOC = Path("doc/backtesting/us_e119_trajectoires_20261231")
OUT = sim.OUT / "e119"
HORIZON = 11
DIRECTIONS = {"tendance": -1, "participation": -1, "volatilite": 1, "dispersion": 1}


def isolated(d):
    original = d.factor.eq(0.5).to_numpy()
    matrix = np.broadcast_to(original[:, None], (len(d), len(d) + 1)).copy()
    i = np.arange(len(d))
    matrix[i, i + 1] = ~original
    return pd.DataFrame(matrix, index=d.index, columns=[A, *d.index.strftime("%Y-%m-%d")])


def context(ret):
    spy = ret.SPY
    stocks = ret.drop(columns=["SPY"])
    participation = stocks.gt(0).where(stocks.notna()).mean(axis=1)
    daily = pd.DataFrame({"tendance": spy, "participation": participation, "dispersion": stocks.std(axis=1, ddof=0)})
    result = pd.DataFrame({"titres": stocks.count(axis=1)}, index=ret.index)
    for name, direction in DIRECTIONS.items():

        def measure(size, name=name):
            if name == "volatilite":
                return spy.rolling(size).std(ddof=0)
            return daily[name].rolling(size).mean()

        short = measure(5)
        long = measure(20).shift(5)
        result[name + "_5"] = short
        result[name + "_20"] = long
        result[name] = (short - long) * direction
    return result


def trajectories():
    p = sim.b.Prices({s: pd.read_parquet(sim.OUT / f"{s}.parquet") for s in ("open", "low", "close")})
    data = pd.DataFrame((1 + p.ret) * p.split - 1, index=p.dates, columns=list(p.cols))
    data = data.drop(columns=["EXPI", "SATS"])
    assert data.shape[1] == 1789
    return context(data.where(data.abs() < 0.8))


def paired(nav, d, horizon=HORIZON):
    rows = []
    for entry, r in d.iterrows():
        loc = nav.index.get_loc(entry)
        assert loc > 0 and nav.index[loc - 1] == r.date and loc + horizon <= len(nav)
        other = entry.strftime("%Y-%m-%d")
        np.testing.assert_allclose(nav[other].iloc[:loc], nav[A].iloc[:loc], rtol=0, atol=1e-7)
        keys = [A, other] if r.factor == 0.5 else [other, A]
        path = nav.iloc[loc - 1 : loc + horizon][keys].to_numpy()
        half, full = path[-1] / path[0] - 1
        dd_half, dd_full = (path / np.maximum.accumulate(path, axis=0) - 1).min(axis=0)
        rows.append(
            {
                "entry": entry,
                "fin": nav.index[loc + horizon - 1],
                "demi": half,
                "plein": full,
                "repli_demi": dd_half,
                "repli_plein": dd_full,
                "effet": half - full,
                "protection": dd_half - dd_full,
                "identique": bool(np.allclose(path[:, 0], path[:, 1], rtol=0, atol=1e-7)),
            }
        )
    return pd.DataFrame(rows).set_index("entry")


def main():
    d = decisions()
    masks = isolated(d)
    workers = 4
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(
            pool.map(
                prev.replay, [masks.iloc[:, idx] for idx in np.array_split(np.arange(len(masks.columns)), workers)]
            )
        )
    nav = pd.concat([part[0] for part in parts], axis=1)
    old = pd.read_csv(SRC / "courbes.csv", index_col="date", parse_dates=True)
    pd.testing.assert_series_equal(nav[A], old[A], rtol=0, atol=1e-7)
    assert nav.columns.equals(masks.columns) and nav.gt(0).all().all()
    result = paired(nav, d)
    print(result.groupby(d.factor)[["effet", "protection", "identique"]].mean())
    OUT.mkdir(exist_ok=True, parents=True)
    nav.to_parquet(OUT / "comptes.parquet")


if __name__ == "__main__":
    main()
