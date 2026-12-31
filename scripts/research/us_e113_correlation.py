"""E113. One frozen correlation rule against independently settled B29 accounts."""

import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e111b_adaptatif as ref
from scripts.research import us_e112_signaux as prev
from scripts.research import us_virtual30_replay as sim

DOC = Path("doc/backtesting/us_e113_correlation_20261231")
CACHE = sim.OUT / "e113"
GRID = range(50, 101)


def save(df, name):
    df.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.8f", encoding="utf-8-sig")


def rule(rho):
    delta = prev.trajectory(rho)
    return pd.DataFrame({"rho": rho, "delta": delta, "factor": np.where(delta.le(0), 0.5, 1.0)})


def decisions(p, signals):
    cal = p.dates[(p.dates >= ref.START) & (p.dates <= ref.LAST)]
    ret = (1 + p.ret) * p.split - 1
    ret[np.abs(ret) >= 0.8] = np.nan
    rho = pd.Series(index=cal, dtype=float)
    for day in cal:
        i = p.dates.get_loc(day)
        cols = [p.cols[r.symbol] for r in signals[day]["base"]]
        if len(cols) >= 2:
            corr = pd.DataFrame(ret[i - 59 : i + 1, :][:, cols]).corr(min_periods=45).to_numpy()
            pairs = corr[np.triu_indices(len(cols), 1)]
            if np.isfinite(pairs).any():
                rho.loc[day] = np.nanmean(pairs)
    daily = rule(rho)
    daily["entry"] = p.dates[p.dates.get_indexer(cal) + 1]
    old = pd.read_csv(prev.DOC / "quotidien.csv", sep=";", decimal=",", parse_dates=["date"]).set_index("date")
    check = daily.loc[old.index]
    np.testing.assert_allclose(check.rho, old.D_corr, atol=5.1e-9, rtol=0)
    np.testing.assert_allclose(check.delta, old.delta_D_corr, atol=5.1e-9, rtol=0)
    assert check.factor.eq(1).equals(old.flag_D_corr.ne(0))
    return daily


def nearest(exposure, target):
    return min(exposure, key=lambda k: (abs(exposure[k] - target), k))


def replay(label, p, signals, daily, div, archive):
    start, fee = ref.CASES[label]
    cal = p.dates
    guide = sim.Guide()
    books = {k: sim.pilot.restore(simulation=sim.MIXED, capital=sim.CAPITAL) for k in [*GRID, "E113"]}
    for book in books.values():
        book.fee = fee
    spy = p.close[:, p.cols["SPY"]]
    stats = Counter()
    events = []
    trace = {k: [] for k in books}
    for j, i in enumerate(range(cal.get_loc(start), len(cal))):
        day, entry = cal[i - 1], cal[i].date()
        if j % 500 == 0:
            print(label, entry, flush=True)
        slate = signals[day]["base"]
        assert not slate or (ref.START <= day <= ref.LAST)
        factor = daily.at[day, "factor"] if day in daily.index else 1.0
        held = set(guide.book.held)
        ctx = (day, j, entry, *sim.inspect(p, i, {r.symbol for r in slate}, held, stats))
        plan = guide.plan(ctx, slate, early=False)
        budget = sim.scale(plan)
        proposed = set(budget)
        for book in books.values():
            if not j:
                book.mixed.observe(book, spy[i - 1], {})
            held.update(book.held)
        unchanged = ref.convert(p, i, [*books.values(), guide.book], held, proposed)
        px, paths, n = sim.market(p, i, proposed, unchanged, archive, stats, events)
        assert held.issubset(px)
        args = (entry, j + 1, px, paths, n, div[entry])
        wishes = plan["targets"]
        if guide.book.held or guide.book.claims or wishes:
            filled = guide.book.settle(*args, {t["symbol"]: t["weight"] for t in wishes})
            guide.history.extend((j + 1, t["raw"]) for t in wishes if t["symbol"] in filled)
            guide.book.orders.clear()
        for k, book in books.items():
            fraction = factor if k == "E113" else k / 100
            targets = {s: w * fraction * book.mixed.factor for s, w in budget.items()}
            if book.held or book.claims or targets:
                book.settle(*args, targets)
            marks = {s: paths[s][-1, 2] for s in book.held}
            book.mixed.observe(book, spy[i], marks)
            gross = sum(lot["qty"] * marks[s] for s, lot in book.held.items())
            trace[k].append(
                (
                    entry,
                    book.nav,
                    book.cash,
                    gross / book.nav,
                    len(book.held),
                    book.fees,
                    book.interest,
                    len(targets),
                    fraction,
                )
            )
    folder = CACHE / label
    folder.mkdir(parents=True, exist_ok=True)
    data = {
        k: pd.DataFrame(
            rows, columns=["date", "nav", "cash", "exposure", "positions", "fees", "interest", "proposals", "factor"]
        )
        for k, rows in trace.items()
    }
    avg = {k: data[k].exposure.mean() for k in GRID}
    match = nearest(avg, data["E113"].exposure.mean())
    modes = {"B29": 100, "E113": "E113", "Fixe75": 75, "Comparable": match}
    for b in books.values():
        assert not b.held and abs(sim.CAPITAL + sum(t.get("pnl", 0) for t in b.orders) - b.interest - b.nav) < 1e-5
    t = pd.concat([data[k].assign(mode=name) for name, k in modes.items()], ignore_index=True)
    nav = t.pivot(index="date", columns="mode", values="nav")
    nav.index = pd.to_datetime(nav.index)
    original = pd.read_csv(ref.CACHE / label / "nav.csv", index_col="date", parse_dates=True)
    assert original.index.equals(nav.index)
    np.testing.assert_allclose(nav[["B29", "Fixe75"]], original[["Top10", "Top10_75"]], atol=1e-7, rtol=0)
    orders = pd.DataFrame([dict(mode=name, **t) for name, k in modes.items() for t in books[k].orders])
    t.to_parquet(folder / "trace.parquet", index=False)
    orders.to_parquet(folder / "orders.parquet", index=False)
    pd.DataFrame(
        [
            {"factor": k, "exposure": v, "distance": abs(v - data["E113"].exposure.mean()), "selected": k == match}
            for k, v in avg.items()
        ]
    ).to_csv(folder / "grid.csv", index=False)
    (folder / "audit.json").write_text(json.dumps({"stats": stats, "events": events, "match": match}, default=str))
    print(label, match, nav.iloc[-1].round(2).to_dict(), flush=True)


def main():
    DOC.mkdir(parents=True, exist_ok=True)
    p = sim.b.Prices({s: pd.read_parquet(sim.OUT / f"{s}.parquet") for s in ("open", "low", "close")})
    signals = sim.get_slates(p)
    daily = decisions(p, signals)
    save(daily.rename_axis("date").reset_index(), "decisions")
    div = sim.dividends()
    archive = sim.tapes(p.dates.get_loc(ref.START), True)
    for label in ref.CASES:
        replay(label, p, signals, daily, div, {} if label == "journalier" else archive)


if __name__ == "__main__":
    with sim.profile_scope("q051_b_witness_v1"):
        main()
