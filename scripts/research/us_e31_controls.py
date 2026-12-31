"""Descriptive controls requested by the lower exposure seen in the E31 run."""
import numpy as np
import pandas as pd

from scripts.research.us_e31_divergences import DOC, OUT, REF, base, prev, sizing, verify


def alternate_caps(p, n=100):
    rng = np.random.default_rng(310032)
    rising = p[p.group.isin(["improving_up", "weakening_up"])]
    strata = list(rising.groupby([rising.date.dt.year, "matched"]).groups.values())
    for i in range(n):
        yield i, base.shuffle(p.cap.to_numpy(), strata, rng)


def compare():
    verify()
    pool = pd.read_csv(DOC / "decisions.csv", parse_dates=["date"], float_precision="round_trip")
    selected = pd.read_parquet(OUT / "signals.parquet")
    ref = pd.read_csv(REF, index_col="date", parse_dates=True)
    books, days, _ = prev.prepare(ref.iloc[:-1], pool, selected)
    runs = pd.read_csv(DOC / "portfolios.csv")
    np.testing.assert_array_equal(sizing(pool).cap, pool.cap)
    outcomes = []
    for bp in base.FEES:
        account = books[100000, bp]
        target = runs[(runs.capital == 100000) & (runs.bp == bp) & (runs.arm == "cap")].iloc[0]

        def run(factors, name, trial, scale=None):
            guide = base.plan(pool, factors, len(days))
            row, nav, _ = base.follow(days, guide, account, bp, name, np.ones(len(days)), 0)
            curve = pd.Series(np.r_[account.nav, nav], index=ref.index)
            return dict(bp=bp, control=name, trial=trial, scale=scale, end=row["end"],
                        intraday_dd=row["intraday_dd"], exposure=row["exposure"],
                        stress=curve.loc["2025-04-08"] / curve.loc["2024-11-26"] - 1)

        actual = run(pool.cap, "cap", 0)
        np.testing.assert_allclose(actual["end"], target.end, atol=1e-6, rtol=0)
        outcomes.append(actual)
        lo, hi = 0., 1.
        attempts = []
        for i in range(12):
            scale = (lo + hi) / 2
            row = run(pool.matched * scale, "uniform", i, scale)
            attempts.append(row)
            if row["exposure"] < target.exposure:
                lo = scale
            else:
                hi = scale
        outcomes.append(min(attempts, key=lambda a: abs(a["exposure"] - target.exposure)))
        for i, factors in alternate_caps(pool):
            outcomes.append(run(factors, "shuffle_rising", i))
        print(bp, "completed", flush=True)
    pd.DataFrame(outcomes).to_csv(DOC / "extra.csv", index=False)


if __name__ == "__main__":
    compare()
