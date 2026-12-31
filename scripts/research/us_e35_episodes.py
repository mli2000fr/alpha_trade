"""Post-hoc diagnostic. Disable one contiguous warning episode at a time."""
import numpy as np
import pandas as pd

from scripts.research.us_e35_alertes import DOC, OUT, base, inputs, old, prev, seal
from scripts.research.us_e35_review import episodes


def main():
    seal()
    ref, a, pool, daily = inputs()
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    windows = list(episodes(a.join(pd.read_csv(DOC / "outcomes.csv", index_col=0, parse_dates=True))))
    assert sum(w["sessions"] for w in windows) == a.E35.sum()
    books, days, _ = prev.prepare(a, pool, pd.read_parquet(old.SIGNALS))
    guides = base.plan(pool, pool.E26, len(days))
    rows = []
    for bp in base.FEES:
        curve = nav[f"E26_E35_{bp}"]
        for w in windows:
            gate = a.E35.copy()
            gate.loc[w["start"]:w["end"]] = False
            r, values, _ = base.follow(days, guides, books[100000, bp], bp, "without",
                                        np.where(gate, .5, 1.), 0)
            i = gate.index.get_loc(w["start"])
            np.testing.assert_allclose(values[:i], curve.iloc[1:i+1], atol=1e-6, rtol=0)
            if not w["proposals"]:
                np.testing.assert_allclose(values, curve.iloc[1:], atol=1e-6, rtol=0)
            rows.append(dict(w, bp=bp, without=r["end"], delta=r["end"]-curve.iloc[-1],
                             dd=r["intraday_dd"]))
    pd.DataFrame(rows).to_csv(DOC / "influence.csv", index=False)


if __name__ == "__main__":
    main()
