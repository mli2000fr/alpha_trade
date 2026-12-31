"""Reproduce the two historical accounts with the comparison dialog's $4,000 capital."""

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e37_replay import engine, priority_path, select

DOC = Path("doc/backtesting/us_e33_e37_virtuel_20261227")
ROOT = Path("artifacts/research")
E37 = ROOT / "us_e37_scores/20261226-v1"


def main():
    old = pd.read_csv(DOC.parent / "us_e28_virtuel_20261226/backtest.csv", index_col=0, parse_dates=True)
    ref = pd.read_csv(E37 / "equity.csv", index_col=0, parse_dates=True)
    e33 = pd.read_csv(ROOT / "us_e33_ventes_marges/20261226-v1/equity.csv", index_col=0, parse_dates=True)
    if not ref.index.equals(e33.index) or not old.loc[ref.index[0] :].index.equals(ref.index):
        raise ValueError("Incompatible calendars")
    for x, y in [
        (ref.B29_8, e33.B29_100000_8),
        (old.reference_8.loc[ref.index], e33.B29_4000_8),
        (old.matched_8.loc[ref.index], e33.E26_4000_8),
    ]:
        np.testing.assert_allclose(x, y, rtol=0, atol=1e-6)
    p = select(pd.read_parquet(E37 / "features.parquet"))
    days = engine.load()
    start = len(days) - len(ref) + 1
    pilot = engine.Book("pilot", engine.CFG, engine.CFG.capital, 0.0008, engine.ARGS.margin_interest_annual)
    books = [engine.Book("account", engine.CFG, c, 0.0008, engine.ARGS.margin_interest_annual) for c in (4000, 100000)]
    history = []
    for d in days[:start]:
        guide = engine.guide_day(pilot, history, d, engine.ranking(d, pilot)[0])
        for book in books:
            engine.advance(book, d, guide)
    selected = p[p.selected].set_index("symbol")
    ranks = {
        str(t.date()): (g.rarity.dropna().rank(ascending=False) - 1).to_dict() for t, g in selected.groupby("date")
    }
    test = days[start:]
    guides, _ = priority_path(pilot, history, test, [ranks.get(d.signal, {}) for d in test], "rarity")
    result = old[["reference_8"]].rename(columns={"reference_8": "E33"})
    result["E37"] = result.E33
    result.loc[ref.index, "E33"] = e33.trajectory_4000_8
    for b in books:
        _, nav, _ = engine.follow(test, guides, b, 8, "rarity", np.ones(len(test)), 0)
        curve = np.r_[b.nav, nav]
        if b is books[0]:
            result.loc[ref.index, "E37"] = curve
        else:
            np.testing.assert_allclose(curve, ref.rarity_8, rtol=0, atol=1e-6)
    DOC.mkdir(parents=True, exist_ok=True)
    raw = result.to_csv(lineterminator="\n").encode()
    (DOC / "backtest.csv").write_bytes(raw)
    print(result.tail(1), hashlib.sha256(raw).hexdigest())


if __name__ == "__main__":
    main()
