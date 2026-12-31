"""Post-hoc control for changing priority without using the relative signal."""
import numpy as np
import pandas as pd

from scripts.research.us_e37_replay import DOC, OUT, engine, e36, priority_path, seal


def main():
    seal()
    ref = pd.read_csv(e36.OUT / "equity.csv", index_col=0, parse_dates=True)
    schedule = engine.load()
    first = len(schedule)-len(ref)+1
    days = schedule[first:]
    if not pd.to_datetime([d.signal for d in days]).equals(ref.index[:-1]):
        raise ValueError("Signal dates")
    pilot = engine.Book("pilot", engine.CFG, engine.CFG.capital, .0008, engine.ARGS.margin_interest_annual)
    books = {bp:engine.Book("account", engine.CFG, 100000, bp/10000, engine.ARGS.margin_interest_annual)
             for bp in engine.FEES}
    history = []
    for d in schedule[:first]:
        guide = engine.guide_day(pilot, history, d, engine.ranking(d, pilot)[0])
        for book in books.values():
            engine.advance(book, d, guide)
    x = pd.read_csv(DOC / "choices.csv", float_precision="round_trip")
    rank = {day:g.set_index("symbol").rarity.dropna().rank(ascending=False).sub(1).to_dict()
            for day, g in x[x.selected].groupby("date")}
    original = [rank.get(d.signal, {}) for d in days]
    paths = pd.read_csv(OUT / "equity.csv")
    rng = np.random.default_rng(37037)
    rows = []
    for i in range(100):
        ranks = original if i == 0 else engine.permutations(original, rng)
        guides, _ = priority_path(pilot, history, days, ranks, "shuffle")
        for bp, book in books.items():
            r, nav, _ = engine.follow(days, guides, book, bp, "shuffle", np.ones(len(days)), 0)
            if i == 0:
                np.testing.assert_allclose(nav, paths[f"rarity_{bp}"].iloc[1:], rtol=0, atol=1e-6)
            else:
                rows.append(dict(trial=i, bp=bp, end=r["end"], dd=r["intraday_dd"], large=r["large"]))
        if i % 25 == 0:
            print(i, flush=True)
    pd.DataFrame(rows).to_csv(DOC / "permutations.csv", index=False)


if __name__ == "__main__":
    main()
