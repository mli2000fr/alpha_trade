"""Additional descriptive checks, after the main E32 results."""
import numpy as np
import pandas as pd

from scripts.research.us_e32_hausses_fragiles import DOC, REF, SIGNALS, base, ceilings, prev, sizing, verify


def variants(pool):
    for symbol in sorted(pool.loc[pool.E32.ne(pool.E31cap), "symbol"].unique()):
        yield "symbol", symbol, pool.E32.where(pool.symbol.ne(symbol), pool.E31cap)
    missing = pool.points.notna() & pool.long.isna()
    yield "LONG", "extra_point", pool.E32.where(~missing, np.minimum(pool.matched, ceilings(pool.points + 1)))
    yield "LONG", "fixed_cap", pool.E32.where(~missing, pool.E31cap)


def run():
    verify()
    pool = pd.read_csv(DOC / "decisions.csv", parse_dates=["date"], float_precision="round_trip")
    np.testing.assert_array_equal(sizing(pool).E32, pool.E32)
    ref = pd.read_csv(REF, index_col="date", parse_dates=True)
    books, days, _ = prev.prepare(ref.iloc[:-1], pool, pd.read_parquet(SIGNALS))
    rows = []
    for kind, name, factors in variants(pool):
        guides = base.plan(pool, factors, len(days))
        for bp in base.FEES:
            r, _, _ = base.follow(days, guides, books[100000, bp], bp, "sensitivity", np.ones(len(days)), 0)
            rows.append(dict(kind=kind, name=name, bp=bp, changed=int(pool.E32.ne(factors).sum()),
                             end=r["end"], intraday_dd=r["intraday_dd"]))
    pd.DataFrame(rows).to_csv(DOC / "influence.csv", index=False)


if __name__ == "__main__":
    run()
