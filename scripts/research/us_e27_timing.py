"""Exploratory E27 timing check. Preserve each stock's mix of size reductions."""

import numpy as np
import pandas as pd

from scripts.research.us_e27_robustesse import OUT, books_and_days, follow, inputs, plan, shuffle, verify


def timing():
    verify()
    pool = inputs()
    books, days, _ = books_and_days(pool)
    eligible = pool[pool.ready]
    groups = list(eligible.groupby("symbol").groups.values())
    rng = np.random.default_rng(270028)
    rows = []
    f = pool.matched.to_numpy()
    for i in range(200):
        factors = shuffle(f, groups, rng)
        guides = plan(pool, factors, len(days))
        for bp, book in books.items():
            row, _, _ = follow(days, guides, book, bp, "timing", np.ones(len(days)), 0)
            rows.append({**row, "label": i, "moves": int(np.sum(factors != f))})
    pd.DataFrame(rows).to_csv(OUT / "timing.csv", index=False)


if __name__ == "__main__":
    timing()
