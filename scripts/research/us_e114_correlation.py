"""Replay four frozen pilots, independently sizing and settling their E114 variants."""

from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e113_correlation as prior
from scripts.research import us_virtual30_replay as sim
from scripts.research.us_e111b_rapport import stats

DOC = Path("doc/backtesting/us_e114_correlation_20261231")
CACHE = sim.OUT / "e114"
ARMS = {"E33": "E114-A", "E37": "E114-B", "E74-B5": "E114-C", "E105-B": "E114-D"}
ARCHIVE = {"principal": "principal", "frais18": "stress", "journalier": "daily"}
N = 5


def save(df, name):
    df.to_csv(DOC / f"{name}.csv", index=False, sep=";", decimal=",", float_format="%.8f", encoding="utf-8-sig")


def replay(case, p, days, div, archive, daily):
    start, fee = prior.ref.CASES[case]
    cal = p.dates
    books = {
        (name, k): sim.pilot.restore(simulation=sim.MIXED, capital=sim.CAPITAL)
        for name in ARMS
        for k in [*prior.GRID, "rule"]
    }
    for group in ("warm", "cold"):
        for k in range(N):
            books[group, k] = sim.pilot.restore(simulation=sim.MIXED, capital=sim.CAPITAL / N)
    for book in books.values():
        book.fee = fee
    guides = defaultdict(sim.Guide)
    marks = {g: [[sim.CAPITAL / N] * N] for g in ("warm", "cold")}
    levels = [0] * N
    counts = Counter()
    events = []
    nav = []
    spy = p.close[:, p.cols["SPY"]]
    exposure = Counter()
    for j, i in enumerate(range(cal.get_loc(start), len(cal))):
        day, entry = cal[i - 1], cal[i].date()
        if j % 500 == 0:
            print(case, entry, flush=True)
        slates = days[day]
        names = {r.symbol for slate in slates.values() for r in slate}
        held = {s for g in guides.values() for s in g.book.held}
        ctx = (day, j, entry, *sim.inspect(p, i, names, held, counts))
        plans = {}

        def plan(key, tag="base", *, plans=plans, ctx=ctx, slates=slates, **kw):
            plans[key] = guides[key].plan(ctx, slates[tag], **kw)
            return sim.scale(plans[key])

        reference = {}
        factors = {r.symbol: r.cap33 for r in slates["base"]}
        reference["E33"] = {s: w * factors[s] for s, w in plan("P2").items()}
        reference["E37"] = plan("rare", rare=True)
        reference["E74-B5"] = plan("B5", "B5", early=True)
        targets = {}
        for group in marks:
            if group == "cold" and j < 20:
                continue
            for k, signal in enumerate(sim.e83.NAMES):
                targets[group, k] = plan((group, k), signal, early=True)
        voices = sim.e83.voices(marks["warm"])
        cold = [targets.get(("cold", k), {}) for k in range(N)]
        normal = sim.e83.combine(cold, voices, [0] * N)
        reduced = sim.e83.combine(cold, voices, levels)
        adjusted, status = sim.e96.adjust(sim.view(p, i), marks["cold"], reduced, normal)
        consensus = {}
        for s, w in adjusted.items():
            votes = sum(s in t for t in cold)
            if status["alert"] and votes != 3:
                w = w / 0.75 * (1 if votes >= 4 else 0.5)
            consensus[s] = w
        reference["E105-B"] = consensus
        factor = daily.at[day, "factor"] if day in daily.index else 1.0
        assert not any(reference.values()) or day <= prior.ref.LAST
        for key, book in books.items():
            name, k = key
            if name in ARMS:
                fraction = factor if k == "rule" else k / 100
                targets[key] = {s: w * fraction for s, w in reference[name].items()}
            if not book.mixed.closes:
                book.mixed.observe(book, spy[i - 1], {})
            targets[key] = {s: w * book.mixed.factor for s, w in targets.get(key, {}).items()}
            held.update(book.held)
        proposed = {s for t in targets.values() for s in t} | {
            t["symbol"] for a in plans.values() for t in a["targets"]
        }
        unchanged = prior.ref.convert(p, i, [*books.values(), *(g.book for g in guides.values())], held, proposed)
        px, paths, n = sim.market(p, i, proposed, unchanged, archive, counts, events)
        args = (entry, j + 1, px, paths, n, div[entry])
        for key, order in plans.items():
            g = guides[key]
            if g.book.held or g.book.claims or order["targets"]:
                filled = g.book.settle(*args, {t["symbol"]: t["weight"] for t in order["targets"]})
                g.history.extend((j + 1, t["raw"]) for t in order["targets"] if t["symbol"] in filled)
                g.book.orders.clear()
        for key, book in books.items():
            if book.held or book.claims or targets[key]:
                book.settle(*args, targets[key])
                if key[0] == "E105-B":
                    sim.e98.protect(book, j + 1, i, p, [])
            closes = {s: paths[s][-1, 2] for s in book.held}
            book.mixed.observe(book, spy[i], closes)
            assert len(book.held) <= 5
            exposure[key] += sum(closes[s] * lot["qty"] for s, lot in book.held.items()) / book.nav
        for group in marks:
            if group == "cold" and j < 20:
                continue
            marks[group] = (marks[group] + [[books[group, k].nav for k in range(N)]])[-61:]
        levels = sim.e83.penalty(marks["cold"], levels)
        nav.append({key: b.nav for key, b in books.items()})
    return finalize(case, books, exposure, nav, cal[cal.get_loc(start) :], fee)


def finalize(case, books, exposure, nav, cal, fee):
    rows = []
    orders = []
    grid = []
    curves = pd.DataFrame(index=cal)
    for name, arm in ARMS.items():
        avg = {k: exposure[name, k] / len(cal) for k in prior.GRID}
        match = prior.nearest(avg, exposure[name, "rule"] / len(cal))
        grid.extend(
            {"scenario": case, "base": name, "budget": k, "exposition": v, "choisi": k == match} for k, v in avg.items()
        )
        for label, k in [(name, 100), (arm, "rule"), (arm + " fixe", match)]:
            key = name, k
            book = books[key]
            curves[label] = [r[key] for r in nav]
            assert (
                not book.held
                and abs(sim.CAPITAL + sum(t.get("pnl", 0) for t in book.orders) - book.interest - book.nav) < 1e-5
            )
            assert all(t["qty"] > 0 and t["qty"] % 1 == 0 for t in book.orders)
            closed = [t["pnl"] for t in book.orders if t.get("pnl") is not None]
            assert abs(sum(t["price"] * t["qty"] * fee for t in book.orders) - book.fees) < 1e-5
            rows.append(
                {
                    "portefeuille": label,
                    "base": name,
                    "scenario": case,
                    "budget": k,
                    "exposition": exposure[key] / len(cal),
                    "frais": book.fees,
                    "operations": len(closed),
                    "gagnantes": np.mean(np.array(closed) > 0),
                }
            )
            orders.extend(dict(mode=label, **t) for t in book.orders)
    if case in ARCHIVE:
        old = pd.read_csv(sim.OUT / ARCHIVE[case] / "nav.csv", index_col="date", parse_dates=True)
        assert old.index.equals(curves.index)
        np.testing.assert_allclose(curves[list(ARMS)], old[list(ARMS)], atol=1e-7, rtol=0)
    folder = CACHE / case
    folder.mkdir(parents=True, exist_ok=True)
    curves.to_csv(folder / "courbes.csv", index_label="date")
    pd.DataFrame(orders).to_parquet(folder / "ordres.parquet", index=False)
    summary = pd.DataFrame(rows).join(stats(curves), on="portefeuille")
    summary.to_csv(folder / "bilan.csv", index=False)
    pd.DataFrame(grid).to_csv(folder / "grid.csv", index=False)
    print(case, curves.iloc[-1].round().to_dict(), flush=True)


def main():
    p = sim.b.Prices({s: pd.read_parquet(sim.OUT / f"{s}.parquet") for s in ("open", "low", "close")})
    days = sim.get_slates(p)
    daily = prior.decisions(p, days)
    original = pd.read_csv(prior.DOC / "decisions.csv", sep=";", decimal=",", parse_dates=["date"]).set_index("date")
    pd.testing.assert_series_equal(daily.factor, original.factor)
    div = sim.dividends()
    archive = sim.tapes(p.dates.get_loc(prior.ref.START), True)
    for case in prior.ref.CASES:
        replay(case, p, days, div, {} if case == "journalier" else archive, daily)


if __name__ == "__main__":
    with sim.profile_scope("q051_b_witness_v1"):
        main()
