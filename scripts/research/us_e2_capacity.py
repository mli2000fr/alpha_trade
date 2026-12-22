"""E2, independent ten-session capacity experiments. No network, order routing or fitting."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from datetime import datetime, UTC
from pathlib import Path
from unittest.mock import patch
import json

import numpy as np
import pandas as pd

from scripts.research import us_e1_inputs as inputs
from scripts.research.us_e1_b29 import CAPITALS, FEES, ranking, weights, settle
from scripts.research.us_e1_inputs import ARGS, CFG, data, digest
from backtesting.winner_pilot_book import Book

OUT = data.RESEARCH / "us_e2_capacity/20261222-v1"
DOC = Path("doc/backtesting/us_e2_capacity_20261222")
H = 10
PLAN = dict(
    dates=["2021-01-04", "2026-10-01"], capital=4000, capitals=CAPITALS, fees_bp=FEES,
    pilot="100000 at 8bp, unchanged P2-P4, mixed follower, E1 off",
    eligibility="5 seats in pilot and follower after horizon and opening stops, oldest pilot lot "
                "in insertion order also held by follower since same day; first eligible new P2 name",
    intervention="one paired switch at open, no further forced sales, discard both legs if infeasible",
    horizon="10 open-to-open returns including mandatory exits at final open, no new orders there",
    primary="paired net value delta divided by identical opening equity, bp, per executable event",
    robustness="10-session close, all capitals, nonoverlap, calendar cohorts, variable cost overlay",
    gate="minimum 50 decisions, positive arithmetic mean at both costs, reproducible with "
         "one-sided Holm adjusted p<=0.05 at both costs and joint SPA <=0.05 before training",
    inference="5000 paired stationary resamples of calendar, mean length 20 (10,40 checks), seed 20261222",
    continuous="conditional only, daily paired net difference, at most one switch/day, extra cost+20bp")
E1 = inputs.OUT


def seal():
    OUT.mkdir(parents=True, exist_ok=True)
    files = [Path("scripts/research/us_e2_capacity.py"), Path("scripts/research/us_e1_inputs.py"),
             Path("scripts/research/us_e1_b29.py"), Path("scripts/research/us_p5_execution_costs_20261214.py"),
             Path("risk_management/concentration.py"), Path("common/mixed_protection.py"),
             Path("common/p4_signal_decay.py"), Path("service/q051_paper/virtual_p2.py"),
             Path("backtesting/winner_mixed.py"), Path("backtesting/winner_pilot_hashes.json"),
             *Path("backtesting").glob("winner_pilot*.py"), data.CACHE/"cache.json", data.SPLITS,
             data.DATA/"volume.parquet", data.P2_SIGNALS, E1/"verified.json", E1/"equity.csv",
             E1/"reference_daily.csv", E1/"results.csv"]
    spec = dict(plan=PLAN, sha256={p.as_posix(): digest(p) for p in files})
    path = OUT/"protocol.json"
    if path.exists():
        previous = json.loads(path.read_bytes())
        previous.pop("utc")
        if previous != json.loads(json.dumps(spec)):
            raise ValueError("Changement du protocole ou des entrées E2")
    else:
        path.write_text(json.dumps(dict(utc=datetime.now(UTC).isoformat(), **spec), indent=2))


def load():
    # Reuse E1's verified market adapter without reading the vote study or writing its files.
    with patch.object(inputs, "consensus", lambda _: defaultdict(lambda: None)):
        return inputs.load_days()


def fork(book):
    # Transaction history is write-only. Preserve trackers, claims and pending protection in isolation.
    return deepcopy(book, {id(book.orders): []})


def exits(book, d):
    return [s for s, lot in book.held.items()
            if d.j-lot["index"] == H or d.tape[s][0, 0] <= lot["stop"]]


def opening(book, d):
    """Mark current lots, include ex-date claims once, charge automatic sales before any new buy."""
    due = set(exits(book, d))
    nav = book.cash + sum(v for _, v in book.claims)
    nav += sum(amount*book.held[s]["qty"] for s, amount, _ in d.div if s in book.held)
    for s, lot in book.held.items():
        nav += lot["qty"] * d.tape[s][0, 0] * (1-book.fee if s in due else 1)
    return nav


def eligible(book, d, s):
    return (s not in book.held and book.count.allow_entry(s, d.day, "buy")
            and not book.loss.is_blacklisted(s, d.day, "buy"))


def proposal(pilot, d, rank):
    if len(pilot.held) < CFG.positions:
        return "PILOT_SPACE", "", ""
    if exits(pilot, d):
        return "PILOT_EXIT", "", ""
    old = min(pilot.held, key=lambda s: pilot.held[s]["index"])
    new = next((s for s in rank if eligible(pilot, d, s)), "")
    return ("CANDIDATE" if new else "NO_NEW_NAME"), old, new


def check_account(book, d, old, new, index):
    if len(book.held) < CFG.positions:
        return "FOLLOWER_SPACE"
    if exits(book, d):
        return "FOLLOWER_EXIT"
    if old not in book.held or book.held[old]["index"] != index:
        return "DIFFERENT_INCUMBENT"
    if not eligible(book, d, new):
        return "FOLLOWER_BLOCKED"
    return "READY"


def advance(book, d, targets, old=None):
    """Use Book's opening liquidation path on the fork only.

    The synthetic maturity flag is consumed before mixed adjustments. It is never
    used in ranking, sizing or later dates. Restore the actual age and exit reason
    on the receipt. An elective sale counts as a non-stop, like a maturity.
    """
    offset = len(book.orders)
    if old:
        assert len(book.held) == CFG.positions and not exits(book, d) and old not in targets
        age = d.j - book.held[old]["index"]
        assert 0 < age < H
        book.held[old]["index"] = d.j-H
    if book.pilot:
        bought = book.settle(d.day, d.j, d.px, d.tape, d.n, d.div, targets)
    else:
        bought = settle(book, d, targets)
        book.mixed.observe(book, d.spy, {s: d.tape[s][-1, 2] for s in book.held})
    if old:
        order = book.orders[offset]
        assert order["symbol"] == old and order["reason"] == "HORIZON_OPEN" and order["minute"] == 0
        order.update(reason="E2_SWITCH", holding_days=age)
    return bought


def guide_day(pilot, history, d, names, old=None):
    targets = advance(pilot, d, dict.fromkeys(names, CFG.weight), old)
    history[:] = [(j, raw) for j, raw in history if j >= d.j-252]
    guide = weights(d, targets, [raw for _, raw in history])
    history.extend((d.j, d.risk[s]) for s in targets)
    return guide


def terminal(book, d):
    """End at the opening auction after stops and maturities. Ignore the rest of that session."""
    expected = opening(book, d)
    if book.mixed:
        book.mixed.pending.clear()
    tape = {s: np.full((1, 3), d.tape[s][0, 0]) for s in book.held}
    book.settle(d.day, d.j, {}, tape, 1, d.div, {})
    assert abs(book.nav + book.last_interest - expected) < 1e-6
    return expected


def replay(pilot, history, account, window, old=None, new=None):
    """Exactly one intervention, then normal path-dependent portfolio management."""
    p, b, hist = fork(pilot), fork(account), history.copy()
    nav, close, mixed, buys, intraday = [], [], [], [], []
    fees0, expo0, bars0 = b.fees, b.exposure, b.bars
    fallback = partial = observations = 0
    for t, d in enumerate(window[:-1]):
        nav.append(opening(b, d))
        before = set(b.held)
        mixed.append(b.mixed.active)
        names = [new] if not t and new else ranking(d, p)[0]
        guide = guide_day(p, hist, d, names, None if t else old)
        bought = advance(b, d, guide, None if t else old)
        if not t:
            if new and new not in bought:
                return None
            assert list(bought) == ([new] if new else [])
        buys.append(frozenset(bought))
        for s in before | set(bought):
            observations += 1
            fallback += d.method[s].startswith("DAILY")
            partial += d.method[s].startswith("PARTIAL")
        close.append(b.nav)
        intraday.append(b.last_equity)
    nav.append(terminal(b, window[-1]))
    assert len(nav) == H+1
    curve = np.concatenate(([nav[0]], *intraday, [nav[-1]]))
    closes = np.array([nav[0], *close])
    return dict(nav=np.array(nav), close=closes, orders=b.orders, mixed=np.array(mixed), buys=buys,
                fees=b.fees-fees0, exposure=100*(b.exposure-expo0)/(b.bars-bars0-1),
                intra=100*(curve/np.maximum.accumulate(curve)-1).min(),
                dd=100*(closes/np.maximum.accumulate(closes)-1).min(),
                fallback=fallback, partial=partial, observations=observations)


def campaign(orders, s, entry):
    rows = [o for o in orders if o["symbol"] == s and o.get("entry") == entry]
    assert len(rows) == 1
    return rows[0]


def outcome(o):
    return 100*o["pnl"]/(o.get("initial_qty", o["qty"])*o["entry_price"])


def extra(orders, costs):
    total = 0.
    for o in orders:
        value = o["qty"]*o["price"]
        total += value*(costs[o["day"], o["symbol"]].estimate(value)-8)/10000
    return total


def compare(row, ref, alt, costs):
    a, b = ref["nav"], alt["nav"]
    assert a[0] == b[0] and len(a) == H+1
    scale = 10000/a[0]
    kept = campaign(ref["orders"], row["old"], row["entry"])
    sold = campaign(alt["orders"], row["old"], row["entry"])
    added = campaign(alt["orders"], row["new"], row["date"])
    assert sold["reason"] == "E2_SWITCH"
    delta = b[-1]-a[-1]
    direct = sold["pnl"]-kept["pnl"]+added["pnl"]
    row.update(status="EXECUTED", initial=a[0], keep=a[-1], switch=b[-1], delta_usd=delta,
               delta_bp=delta*scale, close_bp=(alt["close"][-1]-ref["close"][-1])*scale,
               day_bp=10000*np.mean(b[1:]/b[:-1]-a[1:]/a[:-1]),
               direct_bp=direct*scale, other_bp=(delta-direct)*scale,
               incremental_fees_bp=(alt["fees"]-ref["fees"])*scale,
               keep_pct=outcome(kept), sold_pct=outcome(sold), added_pct=outcome(added),
               keep_exit=kept["reason"], added_exit=added["reason"], keep_end=kept["day"],
               added_end=added["day"], future_changes=sum(x != y for x, y in zip(ref["buys"][1:], alt["buys"][1:])),
               mixed_changes=int((ref["mixed"] != alt["mixed"]).sum()))
    if row["bp"] == 8:
        row["variable_bp"] = (delta-extra(alt["orders"], costs)+extra(ref["orders"], costs))*scale
    for label, run in [("keep", ref), ("switch", alt)]:
        row.update({label+"_"+k: run[k] for k in ("fees","dd","intra","exposure","fallback","partial","observations")})
        row[label+"_turnover"] = sum(o["price"]*o["qty"] for o in run["orders"])/a[0]
    return [dict(capital=row["capital"], bp=row["bp"], date=row["date"], step=i,
                 keep=x, switch=y, delta_bp=(y-x)*scale) for i, (x, y) in enumerate(zip(a,b))]


def run_capital(k):
    days, costs = MARKET
    pilot = Book("pilot", CFG, CFG.capital, .0008, ARGS.margin_interest_annual)
    books = {bp: Book("account", CFG, k, bp/10000, ARGS.margin_interest_annual) for bp in FEES}
    for b in books.values():
        b.mixed.observe(b, days[0].spy_open, {})
    baseline = pd.read_csv(E1/"equity.csv", index_col="date")
    decisions = pd.read_csv(E1/"reference_daily.csv", keep_default_na=False)
    history, records, paths, receipts = [], [], [], []
    for d in days:
        rank = ranking(d, pilot)[0]
        assert " ".join(rank) == decisions.priority.iat[d.j]
        status, old, new = proposal(pilot, d, rank)
        for bp, book in books.items():
            row = dict(capital=k, bp=bp, j=d.j, signal=d.signal, date=str(d.day),
                       status=status, old=old, new=new, pilot_held=len(pilot.held), account_held=len(book.held))
            records.append(row)
            if status != "CANDIDATE":
                continue
            index = pilot.held[old]["index"]
            row.update(entry=pilot.held[old]["entry"], remaining=H-d.j+index, rank=rank.index(new)+1,
                       tied_oldest=sum(v["index"] == index for v in pilot.held.values()))
            row["status"] = check_account(book, d, old, new, index)
            if row["status"] != "READY":
                continue
            if d.j+H >= len(days):
                row["status"] = "CENSORED"
                continue
            window = days[d.j:d.j+H+1]
            row["end"] = str(window[-1].day)
            alt = replay(pilot, history, book, window, old, new)
            if alt is None:
                row["status"] = "NO_FILL"
                continue
            ref = replay(pilot, history, book, window)
            assert np.max(np.abs(ref["close"][1:] - baseline[f"reference_{k}_{bp}"].values[d.j:d.j+H])) < 1e-6
            paths.extend(compare(row, ref, alt, costs))
            if k == 4000:
                for case, run in [("keep", ref), ("switch", alt)]:
                    receipts.extend(dict(case=case, origin=row["date"], bp=bp, **o) for o in run["orders"])
        guide = guide_day(pilot, history, d, rank)
        assert " ".join(guide) == decisions.pilot.iat[d.j]
        for bp, book in books.items():
            advance(book, d, guide)
            assert abs(book.nav-baseline.at[str(d.day), f"reference_{k}_{bp}"]) < 1e-6
    print(k, pd.DataFrame(records).status.value_counts().to_dict(), flush=True)
    return records, paths, receipts


def init(days, costs):
    global MARKET
    MARKET = days, costs


def run():
    from scripts.research.us_p5_execution_costs_20261214 import factors, Cost
    seal()
    days = load()
    symbols = sorted({s for d in days for s in d.tape})
    half, impact = factors(*(pd.read_parquet(data.DATA/f"{name}.parquet", columns=symbols)
                             for name in ("open","close","volume")))
    costs = {(str(d.day), s): Cost(half.at[pd.Timestamp(d.day), s], impact.at[pd.Timestamp(d.day), s])
             for d in days for s in d.tape}
    results = []
    with ProcessPoolExecutor(max_workers=5, initializer=init, initargs=(days, costs)) as pool:
        results.extend(pool.map(run_capital, CAPITALS))
    for file, group in zip(("decisions", "paths", "orders"), zip(*results)):
        pd.DataFrame([r for part in group for r in part]).to_csv(OUT/f"{file}.csv", index=False)


if __name__ == "__main__":
    run()
