"""E111-B. Independent accounts fed by three continuously running J+1 guides."""

import json
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e111_fiabilite as diag
from scripts.research import us_virtual30_replay as sim
from scripts.research.us_virtual30_b5 import rank_only

DOC = Path("doc/backtesting/us_e111b_adaptatif_20261231")
CACHE = sim.OUT / "e111b"
FIXED = {"Top10": "base", "Rangs": "blend", "B5": "B5"}
MODES = [*FIXED, "Mix", "B1", "B2", "B3", "B4", "Top10_75", "B2_75"]
CASES = {
    "principal": ("2021-01-04", 0.0008),
    "frais18": ("2021-01-04", 0.0018),
    "journalier": ("2021-01-04", 0.0008),
    "depart2024": ("2024-01-02", 0.0008),
    "depart2026": ("2026-01-02", 0.0008),
}
LAST = pd.Timestamp("2026-10-16")
START = pd.Timestamp("2021-01-04")


def write(frame, name):
    frame.to_csv(DOC / (name + ".csv"), index=False, sep=";", decimal=",", float_format="%.8f", encoding="utf-8-sig")


def decisions(daily):
    # The index is the *signal* calendar, including missing observations.
    history = diag.history(daily, 20)
    delta = daily.B5 - daily.Top10
    wins = (delta.gt(1e-12).astype(float) + 0.5 * delta.abs().le(1e-12)).where(delta.notna())
    out = history.copy()
    out["poids_B5"] = diag.history(wins, 20).fillna(0.5)
    out["alerte"] = history.lt(0).all(axis=1)
    out["effectif"] = daily.Top10.shift(11).rolling(20, min_periods=1).count().fillna(0).astype(int)
    out["dernier_signal_possible"] = daily.index.to_series().shift(11)
    choice = history.dropna().idxmax(axis=1).reindex(daily.index)
    anchor = daily.index.get_loc("2024-01-02")
    for offset in range(20):
        renew = (np.arange(len(out)) - anchor - offset) % 20 == 0
        out["B1" if offset == 0 else f"phase{offset}"] = choice.where(renew).ffill().fillna("Top10")
    return out


def mixture(a, b, p):
    if p == 0 or list(a.items()) == list(b.items()):
        return dict(a)
    if p == 1:
        return dict(b)
    if not 0 < p < 1:
        raise ValueError(p)
    amounts = {s: (1 - p) * v for s, v in a.items()}
    for s, v in b.items():
        amounts[s] = amounts.get(s, 0) + p * v
    return dict(sorted(amounts.items(), key=lambda item: -item[1]))


def allocate(proposals, choice, phases):
    a, b = proposals["Top10"], proposals["B5"]
    factor = 0.5 if choice.alerte else 1.0
    mix = mixture(a, b, choice.poids_B5)
    budgets = {
        **proposals,
        "Mix": mixture(a, b, 0.5),
        "B1": proposals[choice.B1],
        "B2": mix,
        "B3": {s: v * factor for s, v in a.items()},
        "B4": {s: v * factor for s, v in mix.items()},
    }
    budgets["Top10_75"] = {s: 0.75 * v for s, v in a.items()}
    budgets["B2_75"] = {s: 0.75 * v for s, v in mix.items()}
    for phase in phases:
        budgets[phase] = proposals[getattr(choice, phase)]
    return budgets


def prepare():
    CACHE.mkdir(parents=True, exist_ok=True)
    p = sim.b.Prices({s: pd.read_parquet(sim.OUT / f"{s}.parquet") for s in ("open", "low", "close")})
    cal = p.dates
    x, grid = diag.panel()
    daily = diag.baskets(x[x.complete], grid).pivot(index="date", columns="group", values="net")
    d = daily[list(FIXED)].reindex(cal[cal >= START])
    assert d.notna().sum(axis=1).isin([0, 3]).all()
    choices = decisions(d)
    old = pd.read_csv(diag.DOC / "periodes.csv", sep=";", decimal=",", parse_dates=["date"])
    old = old[old.fenetre == 20].set_index("date")
    assert choices.loc[old.index, "B1"].eq(old.leader).all()
    assert choices.loc[old.index, "alerte"].eq(old.alerte).all()
    write(choices.loc[:LAST].reset_index(), "decisions")
    signals = sim.get_slates(p)
    for row in rank_only().itertuples(index=False):
        signals[row.date]["blend"].append(row)
    return p, signals, dict(zip(choices.index, choices.itertuples(index=False), strict=True)), sim.dividends()


def convert(prices, i, books, held, proposed):
    # Convert positions at the ex-date open. No adjustment of earlier signals.
    unchanged = held.copy()
    for s in held:
        ratio = prices.split[i, prices.cols[s]]
        if ratio == 1:
            continue
        assert ratio >= 1 and ratio.is_integer(), (prices.dates[i], s, ratio)
        for book in books:
            if s not in book.held:
                continue
            lot = book.held[s]
            for key in ("qty", "trimmed"):
                if key in lot:
                    lot[key] *= int(ratio)
            for key in ("price", "stop"):
                lot[key] /= ratio
            if book.mixed and s in book.mixed.pending:
                book.mixed.pending[s] *= int(ratio)
            book.orders.append(
                {
                    "day": str(prices.dates[i].date()),
                    "symbol": s,
                    "reason": "SPLIT",
                    "side": "split",
                    "qty": lot["qty"] // int(ratio) * (int(ratio) - 1),
                    "price": 0.0,
                }
            )
        unchanged.remove(s)
        proposed.add(s)
    return unchanged


def replay(label, setup):
    p, signals, choices, div = setup
    start, fee = CASES[label]
    cal = p.dates
    first = cal.get_loc(start)
    archive = sim.tapes(cal.get_loc(START), label != "journalier")
    phases = [f"phase{i}" for i in range(1, 20)] if label == "principal" else []
    books = {k: sim.pilot.restore(simulation=sim.MIXED, capital=sim.CAPITAL) for k in MODES + phases}
    for book in books.values():
        book.fee = fee
    guides = {k: sim.Guide() for k in FIXED}
    spy = p.close[:, p.cols["SPY"]]
    stats = Counter()
    events = []
    nav = []
    trace = []
    for j, i in enumerate(range(first, len(cal))):
        day, entry = cal[i - 1], cal[i].date()
        if j % 500 == 0:
            print(label, entry, flush=True)
        groups = signals[day]
        assert len({len(groups[tag]) for tag in FIXED.values()}) == 1
        names = {r.symbol for tag in FIXED.values() for r in groups[tag]}
        held = {s for g in guides.values() for s in g.book.held}
        ctx = (day, j, entry, *sim.inspect(p, i, names, held, stats))
        plans = {k: guides[k].plan(ctx, groups[tag], early=False) for k, tag in FIXED.items()}
        choice = choices.get(day)
        if choice is None:
            assert not names
            budgets = {k: {} for k in books}
        else:
            budgets = allocate({k: sim.scale(plan) for k, plan in plans.items()}, choice, phases)
        targets = {}
        for k, book in books.items():
            if not j:
                book.mixed.observe(book, spy[i - 1], {})
            targets[k] = {s: v * book.mixed.factor for s, v in budgets[k].items()}
            held.update(book.held)
        proposed = {s for t in targets.values() for s in t}
        assert not proposed or day <= LAST
        unchanged = convert(p, i, [*books.values(), *(g.book for g in guides.values())], held, proposed)
        px, paths, n = sim.market(p, i, proposed, unchanged, archive, stats, events)
        assert held.issubset(px)
        args = (entry, j + 1, px, paths, n, div[entry])
        for k, g in guides.items():
            wishes = plans[k]["targets"]
            if g.book.held or g.book.claims or wishes:
                filled = g.book.settle(*args, {t["symbol"]: t["weight"] for t in wishes})
                g.history.extend((j + 1, t["raw"]) for t in wishes if t["symbol"] in filled)
                g.book.orders.clear()
        for k, book in books.items():
            if book.held or book.claims or targets[k]:
                book.settle(*args, targets[k])
            book.mixed.observe(book, spy[i], {s: paths[s][-1, 2] for s in book.held})
            if k in MODES:
                gross = sum(lot["qty"] * paths[s][-1, 2] for s, lot in book.held.items())
                trace.append(
                    {
                        "date": entry,
                        "mode": k,
                        "nav": book.nav,
                        "cash": book.cash,
                        "exposure": gross / book.nav,
                        "positions": len(book.held),
                        "fees": book.fees,
                        "interest": book.interest,
                        "proposals": len(targets[k]),
                        "alert": bool(choice and choice.alerte and day <= LAST),
                    }
                )
        nav.append({"date": cal[i], **{k: v.nav for k, v in books.items()}})
    curves = pd.DataFrame(nav).set_index("date")
    assert np.isfinite(curves).all().all() and (curves > 0).all().all()
    if label == "principal":
        fixed = pd.read_csv(sim.OUT / "controle_b5.csv", index_col="date", parse_dates=True)
        assert fixed.index.equals(curves.index)
        np.testing.assert_allclose(curves[list(FIXED)], fixed[["B29", "rangs", "B5_pilote_B29"]], rtol=0, atol=1e-7)
    if label == "depart2026":
        fixed = pd.read_csv(sim.OUT / "controle_b5_2026.csv", index_col="date", parse_dates=True)
        np.testing.assert_allclose(curves[list(FIXED)], fixed[["B29", "rangs", "B5_pilote_B29"]], rtol=0, atol=1e-7)
    orders = []
    for k, book in books.items():
        assert not book.held
        assert all(t["qty"] > 0 and int(t["qty"]) == t["qty"] for t in book.orders)
        pnl = sum(t.get("pnl", 0) for t in book.orders)
        assert abs(sim.CAPITAL + pnl - book.interest - book.nav) < 1e-5, (k, pnl, book.nav)
        if k in MODES:
            orders.extend(dict(mode=k, **t) for t in book.orders)
    folder = CACHE / label
    folder.mkdir(exist_ok=True)
    if (folder / "nav.csv").exists():
        old = pd.read_csv(folder / "nav.csv", index_col="date", parse_dates=True)
        assert old.index.equals(curves.index)
        np.testing.assert_allclose(curves[old.columns], old, rtol=0, atol=1e-7)
    curves.to_csv(folder / "nav.csv")
    pd.DataFrame(trace).to_parquet(folder / "trace.parquet", index=False)
    pd.DataFrame(orders).to_parquet(folder / "orders.parquet", index=False)
    (folder / "audit.json").write_text(json.dumps({"stats": stats, "events": events}, default=str))
    print(label, curves[MODES].iloc[-1].round(2).to_dict(), flush=True)


if __name__ == "__main__":
    with sim.profile_scope("q051_b_witness_v1"):
        sources = prepare()
        for scenario in CASES:
            replay(scenario, sources)
