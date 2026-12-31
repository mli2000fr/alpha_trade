"""E116. Chronological replay of B5 with three correlation universes."""

from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e114_correlation as parent
from scripts.research.us_e111b_rapport import stats
from scripts.research.us_e113_correlation import GRID, decisions, nearest, ref, sim

CACHE = sim.OUT / "e116"
DOC = Path("doc/backtesting/us_e116_correlation_b5_20261231")
MODES = ["E116-A", "E116-B", "E116-C"]
CONTROL = "E74-B5"
OLD = "E114-C"


def measure(p, i, left, right=None):
    """i is the next open. Read only completed returns."""
    names = sorted(set(left).union(right or ()))
    if len(names) < 2 or not left or (right is not None and not right):
        return None
    cols = [p.cols[s] for s in names]
    x = (1 + p.ret[i - 60 : i, cols]) * p.split[i - 60 : i, cols] - 1
    x[np.abs(x) >= 0.8] = np.nan
    rho = pd.DataFrame(x).corr(min_periods=45).to_numpy()
    idx = {s: j for j, s in enumerate(names)}
    if right is None:
        values = rho[np.triu_indices(len(names), 1)]
    else:
        pairs = sorted({tuple(sorted((idx[a], idx[b]))) for a in left for b in right if a != b})
        values = np.array([rho[a, b] for a, b in pairs])
    return float(np.nanmean(values)) if np.isfinite(values).any() else None


def signal(hist):
    if len(hist) < 25:
        return None, 1.0
    recent = [v for v in hist[-5:] if v is not None]
    old = [v for v in hist[-25:-5] if v is not None]
    if len(recent) < 3 or len(old) < 12:
        return None, 1.0
    delta = float(np.mean(recent) - np.mean(old))
    return delta, 0.5 if delta <= 0 else 1.0


def replay(case, p, slates, div, archive, b29):
    start, fee = ref.CASES[case]
    cal = p.dates
    first = cal.get_loc(start)
    books = {k: sim.pilot.restore(simulation=sim.MIXED, capital=sim.CAPITAL) for k in [*GRID, OLD, *MODES]}
    for b in books.values():
        b.fee = fee
    guide = sim.Guide()
    spy = p.close[:, p.cols["SPY"]]
    history = {m: [] for m in MODES}
    for i in range(max(cal.get_loc(ref.START) + 1, first - 24), first):
        history["E116-A"].append(measure(p, i, [r.symbol for r in slates[cal[i - 1]]["B5"]]))
    nav = []
    counts = Counter()
    events = []
    exposure = Counter()
    trace = []
    for j, i in enumerate(range(first, len(cal))):
        day, entry = cal[i - 1], cal[i].date()
        slate = slates[day]["B5"]
        names = [r.symbol for r in slate]
        held = set(guide.book.held)
        ctx = (day, j, entry, *sim.inspect(p, i, set(names), held, counts))
        plan = guide.plan(ctx, slate, early=True)
        budget = sim.scale(plan)
        proposed = set(budget)
        factors = {OLD: b29.at[day, "factor"] if day in b29.index else 1.0}
        assert not proposed or day in b29.index
        if day in b29.index:
            current = sorted(books["E116-C"].held)
            observations = [
                measure(p, i, names),
                measure(p, i, sorted(proposed)),
                measure(p, i, sorted(proposed), current),
            ]
            for m, rho in zip(MODES, observations, strict=True):
                history[m].append(rho)
                delta, factors[m] = signal(history[m])
                trace.append(
                    {
                        "scenario": case,
                        "mode": m,
                        "date": day,
                        "entry": entry,
                        "rho": rho,
                        "delta": delta,
                        "factor": factors[m],
                        "propositions": len(proposed),
                        "liste": ",".join(names),
                        "achats": ",".join(sorted(proposed)),
                        "detenus_C": ",".join(current),
                    }
                )
        targets = {}
        for k, b in books.items():
            w = k / 100 if isinstance(k, int) else factors.get(k, 1.0)
            if not j:
                b.mixed.observe(b, spy[i - 1], {})
            targets[k] = {s: q * w * b.mixed.factor for s, q in budget.items()}
            held.update(b.held)
        unchanged = ref.convert(p, i, [*books.values(), guide.book], held, proposed)
        px, paths, n = sim.market(p, i, proposed, unchanged, archive, counts, events)
        args = (entry, j + 1, px, paths, n, div[entry])
        wishes = plan["targets"]
        if wishes or guide.book.held or guide.book.claims:
            filled = guide.book.settle(*args, {t["symbol"]: t["weight"] for t in wishes})
            guide.history.extend((j + 1, t["raw"]) for t in wishes if t["symbol"] in filled)
            guide.book.orders.clear()
        for k, b in books.items():
            if b.held or b.claims or targets[k]:
                b.settle(*args, targets[k])
            marks = {s: paths[s][-1, 2] for s in b.held}
            b.mixed.observe(b, spy[i], marks)
            assert len(b.held) <= 5
            exposure[k] += sum(lot["qty"] * marks[s] for s, lot in b.held.items()) / b.nav
        nav.append({k: b.nav for k, b in books.items()})
    return finalize(case, books, exposure, pd.DataFrame(nav, index=cal[first:]), pd.DataFrame(trace), fee)


def finalize(case, books, expo, nav, trace, fee):
    old = pd.read_csv(parent.CACHE / case / "courbes.csv", index_col="date", parse_dates=True)
    assert nav.index.equals(old.index)
    np.testing.assert_allclose(nav[[100, OLD]], old[[CONTROL, OLD]], atol=1e-7, rtol=0)
    factors = {k: expo[k] / len(nav) for k in GRID}
    modes = {CONTROL: 100, OLD: OLD, **{m: m for m in MODES}}
    for m in MODES:
        modes[m + " fixe"] = nearest(factors, expo[m] / len(nav))
    curves = pd.DataFrame({name: nav[k] for name, k in modes.items()})
    result = stats(curves)
    orders = []
    for name, k in modes.items():
        b = books[k]
        assert not b.held and abs(sim.CAPITAL + sum(t.get("pnl", 0) for t in b.orders) - b.interest - b.nav) < 1e-5
        assert all(t["qty"] > 0 and t["qty"] % 1 == 0 for t in b.orders)
        assert abs(b.fees - sum(t["price"] * t["qty"] * fee for t in b.orders)) < 1e-5
        orders.extend(dict(mode=name, **t) for t in b.orders)
        pnl = [t["pnl"] for t in b.orders if t.get("pnl") is not None]
        result.loc[name, "frais"] = b.fees
        result.loc[name, "exposition"] = expo[k] / len(nav)
        result.loc[name, "operations"] = len(pnl)
        result.loc[name, "gagnantes"] = np.mean(np.array(pnl) > 0)
        if isinstance(k, int):
            result.loc[name, "budget"] = k
    folder = CACHE / case
    folder.mkdir(parents=True, exist_ok=True)
    result["operations"] = result.operations.astype(int)
    result.to_csv(folder / "bilan.csv", index_label="portefeuille")
    curves.to_csv(folder / "courbes.csv", index_label="date")
    pd.DataFrame(orders).to_parquet(folder / "ordres.parquet", index=False)
    trace.to_parquet(folder / "decisions.parquet", index=False)
    pd.Series(factors, name="exposition").to_csv(folder / "expositions.csv", index_label="budget")
    print(case, curves.iloc[-1].round(2).to_dict(), flush=True)


def main():
    p = sim.b.Prices({s: pd.read_parquet(sim.OUT / f"{s}.parquet") for s in ("open", "low", "close")})
    slates = sim.get_slates(p)
    b29 = decisions(p, slates)
    archive = sim.tapes(p.dates.get_loc(ref.START), True)
    div = sim.dividends()
    for case in ref.CASES:
        replay(case, p, slates, div, {} if case == "journalier" else archive, b29)


if __name__ == "__main__":
    with sim.profile_scope("q051_b_witness_v1"):
        main()
