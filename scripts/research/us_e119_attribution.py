"""E119 supplementary 2026 analysis. Ex-post exclusions are diagnostics only."""

from collections import Counter

import pandas as pd

from scripts.research.us_e119_rapport import save
from scripts.research.us_e119_trajectoires import HORIZON, OUT, A, decisions, isolated, paired, prev, sim


def scenarios(d, effects):
    masks = isolated(d)
    m = masks[[A, *effects.index.strftime("%Y-%m-%d")]].copy()
    for name, subset in [("couts", effects.nsmallest(3)), ("aides", effects.nlargest(3))]:
        m["sans_" + name] = m[A]
        m.loc[subset.index, "sans_" + name] = False
    m["sans_six"] = m.sans_couts & m.sans_aides
    return m


def orders(masks, reference):
    p = sim.b.Prices({s: pd.read_parquet(sim.OUT / f"{s}.parquet") for s in ("open", "low", "close")})
    first = p.dates.get_loc(prev.ref.START)
    slates, div, archive = sim.get_slates(p), sim.dividends(), sim.tapes(first, True)
    guide = sim.Guide()
    spy = p.close[:, p.cols["SPY"]]
    counts, events = Counter(), []
    books = {k: sim.pilot.restore(simulation=sim.MIXED, capital=sim.CAPITAL) for k in masks}
    for b in books.values():
        b.fee = prev.ref.CASES["principal"][1]
        b.mixed.observe(b, spy[first - 1], {})
    nav = []
    for j, i in enumerate(range(first, len(p.dates))):
        day, dt = p.dates[i - 1], p.dates[i]
        slate = slates[day]["B5"]
        held = set(guide.book.held)
        ctx = (day, j, dt.date(), *sim.inspect(p, i, {r.symbol for r in slate}, held, counts))
        plan = guide.plan(ctx, slate, early=True)
        budget = sim.scale(plan)
        assert bool(budget) == (dt in masks.index)
        for b in books.values():
            held.update(b.held)
        proposed = set(budget)
        unchanged = prev.ref.convert(p, i, [*books.values(), guide.book], held, proposed)
        args = (dt.date(), j + 1, *sim.market(p, i, proposed, unchanged, archive, counts, events), div[dt.date()])
        wishes = plan["targets"]
        if wishes or guide.book.held or guide.book.claims:
            filled = guide.book.settle(*args, {t["symbol"]: t["weight"] for t in wishes})
            guide.history.extend((j + 1, t["raw"]) for t in wishes if t["symbol"] in filled)
            guide.book.orders.clear()
        for k, b in books.items():
            if budget or b.held or b.claims:
                factor = 0.5 if budget and masks.at[dt, k] else 1.0
                b.settle(*args, {s: q * factor * b.mixed.factor for s, q in budget.items()})
            b.mixed.observe(b, spy[i], {s: args[3][s][-1, 2] for s in b.held})
        nav.append({k: b.nav for k, b in books.items()})
    curves = pd.DataFrame(nav, index=p.dates[first:])
    keys = curves.columns.intersection(reference.columns)
    assert len(keys) == len(books) - 3
    pd.testing.assert_frame_equal(curves[keys], reference[keys], rtol=0, atol=1e-7)
    for book in books.values():
        assert (
            not book.held
            and abs(sim.CAPITAL + sum(t.get("pnl", 0) for t in book.orders) - book.interest - book.nav) < 1e-5
        )
    return curves, {k: pd.DataFrame(b.orders) for k, b in books.items()}


def cohort(t, date):
    buys = t[t.reason.eq("OPEN") & t.day.eq(date)]
    closed = t[t.entry.eq(date) & t.pnl.notna()]
    assert len(buys) == len(closed) and set(buys.symbol) == set(closed.symbol)
    return closed.set_index("symbol").pnl


def main():
    d = decisions()
    ref = pd.read_parquet(OUT / "comptes.parquet")
    subset = d[(d.index.year == 2026) & d.factor.eq(0.5)]
    effects = paired(ref, subset).effet
    masks = scenarios(d, effects)
    curves, trades = orders(masks, ref)
    attribution = []
    symbols = []
    for dt, r in subset.iterrows():
        k = str(dt.date())
        start = curves.at[r.date, A]
        end = curves.index[curves.index.get_loc(dt) + HORIZON - 1]
        scaled = pd.concat(
            [cohort(trades[b], k).rename(label) for b, label in [(A, "net_demi"), (k, "net_plein")]], axis=1
        ).fillna(0.0)
        scaled["ecart"] = scaled.net_demi - scaled.net_plein
        symbols.append(scaled.assign(entry=k).reset_index())
        direct = scaled.ecart.sum() / start
        total = (curves.at[end, A] - curves.at[end, k]) / start
        assert abs(effects.at[dt] - total) < 1e-9
        attribution.append(
            {
                "entry": k,
                "propositions": r.achats,
                "capital": start,
                "effet": total,
                "achats_du_jour": direct,
                "reste": total - direct,
            }
        )
    y = pd.DataFrame(attribution)
    save(y, "attribution_2026")
    save(pd.concat(symbols, ignore_index=True), "titres_2026")
    rows = []
    for name in [A, "sans_couts", "sans_aides", "sans_six"]:
        removed = masks.index[masks[name] != masks[A]]
        rows.append(
            {
                "compte": name,
                "ouvertures_neutralisees": ",".join(removed.strftime("%Y-%m-%d")),
                "effet_moyen_restant": effects.drop(removed).mean(),
                "solde": curves[name].iat[-1],
                "ecart": curves[name].iat[-1] - curves[A].iat[-1],
            }
        )
    save(pd.DataFrame(rows), "sensibilite_2026")
    print(y.mean(numeric_only=True))
    print(y.nsmallest(3, "effet").to_string(index=False))
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    with sim.profile_scope("q051_b_witness_v1"):
        main()
