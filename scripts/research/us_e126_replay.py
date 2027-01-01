"""E126. Replay frozen recommendations with a two-name veto before planning."""

import sys
from unittest.mock import patch

from scripts.research import us_virtual30_replay as sim

REMOVED = frozenset({"DD", "MLI"})
CACHE = sim.OUT / "e126"


def filtered(days, sensitivity=False):
    for day, signals in days.items():
        excluded = set(REMOVED)
        if sensitivity:
            if str(day)[:10] >= "2026-05-07":
                excluded.add("SBS")
            if str(day)[:10] >= "2026-06-01":
                excluded.add("KLAC")
        for name, rows in signals.items():
            signals[name] = [r for r in rows if r.symbol not in excluded]
    return days


def run30(case="retrait"):
    original = sim.get_slates
    CACHE.mkdir(exist_ok=True)
    with patch.object(sim, "get_slates", lambda prices: filtered(original(prices), case == "sensibilite")):
        sim.run("e126/" + case)


def extra(case, *, start=None, last=None):
    """E113 and E114-A share a signal guide but settle in independent books."""
    from collections import Counter

    import numpy as np
    import pandas as pd

    from scripts.research import us_e113_correlation as prior

    p = sim.b.Prices({c: pd.read_parquet(sim.OUT / f"{c}.parquet") for c in ("open", "low", "close")})
    first = p.dates.get_loc(prior.ref.START if start is None else pd.Timestamp(start))
    days = sim.get_slates(p)
    remove = case != "reference"
    if remove:
        filtered(days, case == "sensibilite")
    rho = {}
    for i in range(first, p.dates.get_loc(prior.ref.LAST if last is None else pd.Timestamp(last)) + 1):
        day = p.dates[i]
        cols = [p.cols[r.symbol] for r in days[day]["base"]]
        rho[day] = np.nan
        if len(cols) >= 2:
            ix = np.s_[i - 59 : i + 1, cols]
            r = (1 + p.ret[ix]) * p.split[ix] - 1
            r[np.abs(r) >= 0.8] = np.nan
            corr = pd.DataFrame(r).corr(min_periods=45).to_numpy()[np.triu_indices(len(cols), 1)]
            if np.isfinite(corr).any():
                rho[day] = np.nanmean(corr)
    daily = prior.rule(pd.Series(rho))
    books = {k: sim.pilot.restore(simulation=sim.MIXED, capital=sim.CAPITAL) for k in ["E113", "E114-A"]}
    guide = sim.Guide()
    archive = sim.tapes(p.dates.get_loc(prior.ref.START), True)
    div = sim.dividends()
    spy = p.close[:, p.cols["SPY"]]
    nav = []
    counts = Counter()
    for j, i in enumerate(range(first, len(p.dates))):
        day, entry = p.dates[i - 1], p.dates[i].date()
        slate = days[day]["base"]
        caps = {r.symbol: r.cap33 for r in slate}
        held = set(guide.book.held)
        ctx = (day, j, entry, *sim.inspect(p, i, set(caps), held, counts))
        plan = guide.plan(ctx, slate)
        base = sim.scale(plan)
        factor = daily.at[day, "factor"] if day in daily.index else 1.0
        for book in books.values():
            if not j:
                book.mixed.observe(book, spy[i - 1], {})
            held.update(book.held)
        proposed = set(base)
        unchanged = prior.ref.convert(p, i, [*books.values(), guide.book], held, proposed)
        px, paths, n = sim.market(p, i, proposed, unchanged, archive, counts, [])
        args = (entry, j + 1, px, paths, n, div[entry])
        wishes = plan["targets"]
        if guide.book.held or guide.book.claims or wishes:
            filled = guide.book.settle(*args, {t["symbol"]: t["weight"] for t in wishes})
            guide.history.extend((j + 1, t["raw"]) for t in wishes if t["symbol"] in filled)
            guide.book.orders.clear()
        for key, book in books.items():
            targets = {
                s: w * (caps[s] if key == "E114-A" else 1.0) * factor * book.mixed.factor for s, w in base.items()
            }
            if book.held or book.claims or targets:
                book.settle(*args, targets)
            book.mixed.observe(book, spy[i], {s: paths[s][-1, 2] for s in book.held})
        nav.append({"date": entry, **{k: b.nav for k, b in books.items()}})
    curves = pd.DataFrame(nav)
    if not remove:
        old = pd.read_parquet(sim.OUT / "e113/principal/trace.parquet").query("mode=='E113'")
        other = pd.read_csv(sim.OUT / "e114/principal/courbes.csv")
        for key, frame, col in [("E113", old, "nav"), ("E114-A", other, "E114-A")]:
            assert list(pd.to_datetime(frame.date).dt.date) == curves.date.tolist()
            np.testing.assert_allclose(curves[key], frame[col], atol=1e-7, rtol=0)
    folder = CACHE / case
    orders = pd.DataFrame([{"mode": k, **order} for k, b in books.items() for order in b.orders])
    assert not any(b.held for b in books.values())
    if remove:
        assert not orders.symbol.isin(REMOVED).any()
    curves.to_csv(folder / "extra.csv", index=False)
    orders.to_parquet(folder / "extra.parquet", index=False)
    print(folder, curves.iloc[-1].to_dict(), flush=True)


if __name__ == "__main__":
    with sim.profile_scope("q051_b_witness_v1"):
        if sys.argv[1] == "extra":
            extra("reference")
            extra("retrait")
        elif sys.argv[1] == "sensibilite":
            run30("sensibilite")
            extra("sensibilite")
        elif sys.argv[1] == "retrait":
            run30()
        elif sys.argv[1] == "reference":
            CACHE.mkdir(exist_ok=True)
            sim.run("e126/reference")
        else:
            raise ValueError(sys.argv[1])
