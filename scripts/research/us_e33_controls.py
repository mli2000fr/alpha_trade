"""Descriptive risk and concentration checks after E33."""
import numpy as np
import pandas as pd

from scripts.research.us_e33_ventes_marges import DOC, REF, OUT, base, prev, sizing, verify


def controls():
    verify()
    pool = pd.read_csv(DOC / "decisions.csv", parse_dates=["date"], float_precision="round_trip")
    selected = pd.read_parquet(OUT / "signals.parquet")
    ref = pd.read_csv(REF, index_col="date", parse_dates=True)
    books, days, _ = prev.prepare(ref.iloc[:-1], pool, selected)
    masks = sizing(pool)
    runs = pd.read_csv(DOC / "portfolios.csv")
    results = []

    def run(factors, arm, bp, kind, value):
        guides = base.plan(pool, factors, len(days))
        r, _, _ = base.follow(days, guides, books[100000, bp], bp, "control", np.ones(len(days)), 0)
        return dict(arm=arm, bp=bp, kind=kind, value=value, end=r["end"], exposure=r["exposure"],
                    intraday_dd=r["intraday_dd"], large=r["large"])

    for arm in ("E33", "trajectory"):
        f = masks[arm]
        np.testing.assert_array_equal(f, pool[arm])
        for bp in base.FEES:
            target = runs[(runs.capital == 100000) & (runs.bp == bp) & (runs.arm == arm)].exposure.item()
            lo, hi = .25, 1.
            attempts = []
            for _ in range(12):
                limit = (lo + hi) / 2
                coef = np.where(pool.rising, np.minimum(limit, pool.E26), pool.E26)
                r = run(coef, arm, bp, "fixed", limit)
                attempts.append(r)
                if r["exposure"] < target:
                    lo = limit
                else:
                    hi = limit
            results.append(min(attempts, key=lambda a: abs(a["exposure"] - target)))
            for symbol in sorted(pool.loc[f.ne(pool.E26), "symbol"].unique()):
                coef = f.where(pool.symbol.ne(symbol), pool.E26)
                results.append(run(coef, arm, bp, "symbol", symbol))
        print(arm, "completed", flush=True)
    sub = pool[pool.rising]
    strata = list(sub.groupby([sub.date.dt.year, "E26"]).groups.values())
    rng = np.random.default_rng(330034)
    for i in range(100):
        coef = base.shuffle(masks.trajectory.to_numpy(), strata, rng)
        results.extend(run(coef, "trajectory", bp, "random", i) for bp in base.FEES)
    pd.DataFrame(results).to_csv(DOC / "diagnostics.csv", index=False)


if __name__ == "__main__":
    controls()
