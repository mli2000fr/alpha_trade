"""E118. Replay the E116-A budget cuts with the matched E117 controls."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e117_hasard as prev
from scripts.research.us_e117_hasard import CONTROL, SRC, sim

A = "E116-A"
FIXED = A + " fixe"
OUT = sim.OUT / "e118"
DOC = Path("doc/backtesting/us_e118_protection_20261231")
SEED = 118


def decisions():
    raw = pd.read_parquet(SRC / "decisions.parquet")
    d = raw.loc[raw["mode"].eq(A) & raw.propositions.gt(0)].copy()
    d.entry = pd.to_datetime(d.entry)
    d = d.set_index("entry").sort_index()
    # The shared E117 settlement engine checks the underlying B5 proposals on every day.
    # Only the unscaled orders must match C. The cut calendar below comes from A.
    columns = ["date", "achats", "propositions"]
    pd.testing.assert_frame_equal(d[columns], prev.decisions()[columns])
    assert np.array_equal(d.factor, np.where(d.delta.le(0), 0.5, 1.0))
    return d


def schedules(d, n=prev.N):
    return prev.schedules(d, n=n, seed=SEED).rename(columns={prev.C: A})


def main():
    masks = schedules(decisions())
    workers = 6
    with ProcessPoolExecutor(max_workers=workers) as pool:
        parts = list(
            pool.map(
                prev.replay, [masks.iloc[:, idx] for idx in np.array_split(np.arange(len(masks.columns)), workers)]
            )
        )
    curves = pd.concat([p[0] for p in parts], axis=1)
    metrics = pd.concat([p[1] for p in parts])
    old = pd.read_csv(SRC / "courbes.csv", index_col="date", parse_dates=True)
    assert curves.index.equals(old.index) and curves.columns.equals(masks.columns)
    np.testing.assert_allclose(curves[[CONTROL, A]], old[[CONTROL, A]], atol=1e-7, rtol=0)
    OUT.mkdir(exist_ok=True, parents=True)
    curves.to_parquet(OUT / "courbes.parquet")
    masks.to_parquet(OUT / "reductions.parquet")
    metrics.to_csv(OUT / "bilan.csv", index_label="compte")
    print(metrics.groupby(metrics.index.str.split("_").str[0])[["final", "repli_max", "exposition"]].median())


if __name__ == "__main__":
    main()
