"""Descriptive comparison of five random omissions to the adverse E34 omission."""
import numpy as np
import pandas as pd

from scripts.research.us_e34_validation import DOC, REF, SIGNALS, base, prev, verify, weights


def samples(p, count=200):
    rng = np.random.default_rng(340035)
    symbols = sorted(p.loc[p.changed, "symbol"].unique())
    for i in range(count):
        removed = sorted(rng.choice(symbols, size=5, replace=False))
        mask = p.symbol.isin(removed)
        yield i, removed, np.where(mask, p.E26, p.trajectory)


def run():
    verify()
    p = pd.read_csv(DOC / "decisions.csv", parse_dates=["date"], float_precision="round_trip")
    np.testing.assert_array_equal(weights(p), p.trajectory)
    ref = pd.read_csv(REF, index_col="date", parse_dates=True)
    books, days, _ = prev.prepare(ref.iloc[:-1], p, pd.read_parquet(SIGNALS))
    rows = []
    for i, excluded, factors in samples(p):
        guide = base.plan(p, factors, len(days))
        for bp in base.FEES:
            r, _, _ = base.follow(days, guide, books[100000, bp], bp, "control", np.ones(len(days)), 0)
            rows.append(dict(trial=i, symbols=",".join(excluded), bp=bp, end=r["end"],
                             moves=int((p.trajectory != factors).sum()), intraday_dd=r["intraday_dd"]))
    pd.DataFrame(rows).to_csv(DOC / "five_random.csv", index=False)


if __name__ == "__main__":
    run()
