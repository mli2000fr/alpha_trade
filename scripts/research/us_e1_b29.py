"""E1. Full path-dependent P2-P4 mixed replay, isolated from trading and prospectives."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
import hashlib
import json

import numpy as np
import pandas as pd

from backtesting.winner_pilot_book import Book, priority, sizes
from service.q051_paper.virtual_p2 import coefficient
from scripts.research.us_e1_inputs import ARGS, CFG, MODELS, OUT, VARIANTS, data, digest, load_days

SEED = 20261222
CAPITALS = (4000, 2000, 6000, 8000, 10000)
FEES = (8, 18)
PLACEBOS = tuple(f"random{k:03}" for k in range(100))
MAIN = ("reference", "E1")
PLAN = dict(seed=SEED, portfolios=list(MAIN + PLACEBOS), start=str(ARGS.start_date), end=str(ARGS.end_date),
            pilot="100000 USD at 8bp, fixed across follower costs as in positions220",
            follower="P2-P4 mixed, 5 slots, 20%, whole shares, J+1 to open J+11, SL5 with gaps",
            capitals=CAPITALS, fees_bp=FEES, primary_capital=4000, random_capital=4000,
            rule="Only the exact marginal T3+P2 tied group after exclusions and opening exits. "
                 "Stable unanimous first, missing model -> unchanged. No reordering if same basket.",
            random="ascending sha256(seed,replicate,signal,symbol), same draws across costs",
            primary="mean paired daily follower return in bp, all sessions, E1 minus reference",
            thresholds="50 direct changed follower baskets per cost, positive at both costs, "
                       "intraday DD > -30% and no more than 2pp worse, adjusted p <= .05",
            inference="paired stationary bootstrap, 5000 draws, mean block 20 (10/40 sensitivity), "
                      "studentized max SPA and one-sided Holm on 8bp and 18bp. Exploratory.")


def protocol():
    paths = [VARIANTS / m / f for m in MODELS for f in ("pool.parquet", "signals.parquet")]
    paths += [Path(__file__), Path("scripts/research/us_e1_inputs.py"), data.CACHE / "cache.json",
              data.P2_SIGNALS, Path("backtesting/winner_pilot_hashes.json"),
              data.DATA / "volume.parquet", data.SPLITS, OUT / "verified.json",
              Path("risk_management/concentration.py"), Path("service/q051_paper/virtual_p2.py"),
              Path("common/mixed_protection.py"), Path("common/p4_signal_decay.py")]
    paths += list(Path("backtesting").glob("winner_pilot*.py")) + [Path("backtesting/winner_mixed.py")]
    info = dict(plan=PLAN, sha256={p.as_posix(): digest(p) for p in paths})
    path = OUT / "protocol.json"
    if path.exists():
        saved = json.loads(path.read_bytes())
        saved.pop("created_utc")
        if saved != json.loads(json.dumps(info)):
            raise ValueError("Protocole ou entrées modifiés. Créer une nouvelle version.")
    else:
        path.write_text(json.dumps(dict(created_utc=datetime.now(UTC).isoformat(), **info), indent=2))


def ranking(d, pilot):
    if d.fallback or any(not np.isfinite(d.returns[s]).all() for s in set(d.names) | set(pilot.held)):
        return d.names, {}
    weights = {s: d.prior[s] * v["qty"] / pilot.nav for s, v in pilot.held.items()}
    t3 = priority(d.names, d.ev, d.returns, weights, CFG.weight)
    total = {s: i + d.rank[s] for i, s in enumerate(t3)}
    return sorted(t3, key=total.get), total


def choose(names, total, seats, votes, rule, signal):
    """No tolerances. An equality inside the bought set alone is immaterial."""
    if not total or not 0 < seats < len(names) or total[names[seats-1]] != total[names[seats]]:
        return names, []
    group = [s for s in names if total[s] == total[names[seats]]]
    start = names.index(group[0])
    if rule == "reference" or any(votes[s] is None for s in group):
        return names, group
    if rule == "E1":
        ordered = sorted(group, key=lambda s: not votes[s])
    elif rule in PLACEBOS:
        ordered = sorted(group, key=lambda s: hashlib.sha256(f"{SEED}|{rule}|{signal}|{s}".encode()).digest())
    else:
        raise ValueError(rule)
    k = seats - start
    if set(group[:k]) == set(ordered[:k]):
        return names, group
    return names[:start] + ordered + names[start+len(group):], group


def opening_preview(pilot, d, names):
    """Determine actual capacity in the unchanged book using ONLY the first open.

    Prior holdings and blocked entries have already been excluded from names.
    On a different symbol the two exclusion trackers are independent.
    """
    shadow = Book("pilot", CFG, CFG.capital, pilot.fee, pilot.financing)
    shadow.cash, shadow.nav = pilot.cash, pilot.nav
    shadow.claims = pilot.claims.copy()
    shadow.held = {s: v.copy() for s, v in pilot.held.items()}
    tape = {s: np.full((1, 3), d.tape[s][0, 0]) for s in set(names) | set(shadow.held)}
    return shadow.settle(d.day, d.j, d.px, tape, 1, d.div, dict.fromkeys(names, CFG.weight))


def weights(d, basket, earlier):
    return {s: w * (coefficient(sizes(d.risk[s], earlier)["P1-A"], d.joint[s]) * d.p4[s])
            for s, w in basket.items()}


def settle(book, d, targets):
    scaled = {s: w * book.mixed.factor for s, w in targets.items()}
    return book.settle(d.day, d.j, d.px, d.tape, d.n, d.div, scaled)


def simulate(days, rule):
    detailed = rule in MAIN
    pilot = Book("pilot", CFG, CFG.capital, .0008, ARGS.margin_interest_annual)
    books = {(k, bp): Book("account", CFG, k, bp/10000, ARGS.margin_interest_annual)
             for k in (CAPITALS if detailed else (4000,)) for bp in FEES}
    equity = {key: [] for key in books}
    quality = {key: Counter() for key in books}
    changes, mixed, entries = Counter(), Counter(), Counter()
    for b in books.values():
        b.mixed.observe(b, days[0].spy_open, {})
    history, decisions, daily = [], [], []
    for d in days:
        rank, total = ranking(d, pilot)
        eligible = [s for s in rank if s not in pilot.held and pilot.count.allow_entry(s, d.day, "buy")
                    and not pilot.loss.is_blacklisted(s, d.day, "buy")]
        ordered, group, counter = eligible, [], None
        if total and len({total[s] for s in eligible}) < len(eligible):
            counter = opening_preview(pilot, d, eligible)
            ordered, group = choose(eligible, total, len(counter), d.votes, rule, d.signal)
        targets = pilot.settle(d.day, d.j, d.px, d.tape, d.n, d.div, dict.fromkeys(ordered, CFG.weight))
        if counter is not None:
            assert list(targets) == ordered[:len(counter)]
        changed = ordered != eligible
        if group:
            assert bool(changed) == (set(targets) != set(counter))
            decisions.append(dict(rule=rule, date=str(d.day), signal=d.signal, score=total[group[0]],
                                  group=" ".join(group), unanimous=" ".join(s for s in group if d.votes[s]),
                                  before=" ".join(counter), after=" ".join(targets), changed=changed))
        history = [(i, v) for i, v in history if i >= d.j-252]
        earlier = [v for i, v in history]
        guide = weights(d, targets, earlier)
        other = weights(d, counter, earlier) if changed and detailed else {}
        history.extend((d.j, d.risk[s]) for s in targets)
        record = dict(date=str(d.day), priority=" ".join(rank), pilot=" ".join(targets),
                      pilot_equity=pilot.nav, changed=changed)
        for key, book in books.items():
            k, bp = key
            prior = set(book.held)
            mixed[key] += int(book.mixed.active)
            if other:
                # Fork this exact state for one opening to isolate direct effects from cascades.
                shadow = deepcopy(book, {id(book.orders): []})
                alternative = settle(shadow, d, other)
            bought = settle(book, d, guide)
            entries[key] += len(bought)
            if other:
                direct = set(alternative) != set(bought)
                changes[key] += int(direct)
                if k == 4000:
                    decisions[-1].update({f"direct_{bp}": direct, f"before_{bp}": " ".join(alternative),
                                          f"after_{bp}": " ".join(bought)})
            quality[key].update(d.method[s] for s in prior | set(bought))
            if detailed and k == 4000:
                record[f"buys_{bp}"] = " ".join(bought)
                record[f"mixed_{bp}"] = book.mixed.active
            book.mixed.observe(book, d.spy, {s: d.tape[s][-1, 2] for s in book.held})
            equity[key].append(book.nav)
        if detailed:
            daily.append(record)
    if detailed:
        pd.DataFrame(daily).to_csv(OUT / f"{rule}_daily.csv", index=False)
        pd.DataFrame(pilot.orders).to_csv(OUT / f"{rule}_pilot.csv", index=False)
    results, curves = [], {}
    for key, b in books.items():
        k, bp = key
        nav = np.array([k] + equity[key])
        returns = nav[1:] / nav[:-1] - 1
        curves[f"{rule}_{k}_{bp}"] = equity[key]
        q = quality[key]
        closed = [o for o in b.orders if "pnl" in o]
        large = sum(o["pnl"] / (o.get("initial_qty", o["qty"]) * o["entry_price"]) >= .15 for o in closed)
        assert len(closed) == b.closed == entries[key] - len(b.held)
        assert all(o["qty"] > 0 and int(o["qty"]) == o["qty"] for o in b.orders)
        results.append(dict(rule=rule, capital=k, bp=bp, final=b.nav, ret=100*(b.nav/k-1),
                            mean_bp=returns.mean()*10000, worst_pct=returns.min()*100,
                            dd_close=100*(nav / np.maximum.accumulate(nav) - 1).min(), dd_intra=100*b.dd,
                            exposure=100*b.exposure/b.bars, fees=b.fees, interest=b.interest,
                            turnover=sum(o["price"]*o["qty"] for o in b.orders)/nav.mean(),
                            closed=b.closed, open=len(b.held), wins=b.wins, stops=b.stops, large=large,
                            mixed_days=mixed[key], ties=len(decisions), pilot_changes=sum(r["changed"] for r in decisions),
                            direct_days=changes[key] if detailed else None, observations=sum(q.values()),
                            partial=sum(v for m,v in q.items() if m.startswith("PARTIAL")),
                            fallback=sum(v for m,v in q.items() if m.startswith("DAILY"))))
        if detailed and k == 4000:
            pd.DataFrame(b.orders).to_csv(OUT / f"{rule}_{bp}_orders.csv", index=False)
    return results, curves, decisions


def verify(days, curves):
    ref = OUT / "reference"
    np.testing.assert_allclose(curves["reference_4000_8"], pd.read_csv(ref / "equity.csv").equity,
                               rtol=0, atol=1e-7)
    daily = pd.read_csv(OUT / "reference_daily.csv", keep_default_na=False).set_index("date")
    decisions = pd.read_csv(ref / "pilot-decisions.csv")
    for day, g in decisions.groupby("entry_date"):
        assert daily.at[day, "priority"] == " ".join(g.symbol)
        assert daily.at[day, "pilot"] == " ".join(g.loc[g.target.notna(), "symbol"])
    assert len(daily) == len(days) == 1443


def init_worker(days):
    global MARKET
    MARKET = days


def worker(rule):
    return simulate(MARKET, rule)


def run():
    protocol()
    days = load_days()
    rows, curves, events = simulate(days, "reference")
    verify(days, curves)
    print("Verified reference for 1443 dates.", flush=True)
    rr, cc, ee = simulate(days, "E1")
    rows.extend(rr)
    curves.update(cc)
    events.extend(ee)
    print(pd.DataFrame(rows).query("capital==4000").T, flush=True)
    with ProcessPoolExecutor(max_workers=5, initializer=init_worker, initargs=(days,)) as pool:
        for i, (rr, cc, ee) in enumerate(pool.map(worker, PLACEBOS), 1):
            rows.extend(rr)
            curves.update(cc)
            events.extend(ee)
            if i % 10 == 0:
                print(i, "permutations", flush=True)
    pd.DataFrame(rows).to_csv(OUT / "results.csv", index=False)
    pd.DataFrame(events).to_csv(OUT / "ties.csv", index=False)
    pd.DataFrame(curves, index=[d.day for d in days]).to_csv(OUT / "equity.csv", index_label="date")


if __name__ == "__main__":
    run()

