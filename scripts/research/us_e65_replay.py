"""E65 historical accounts. Paired starts, fixed slates, independent pilots and controls."""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from backtesting.winner_pilot_book import Book
from scripts.research import us_e65_capacity as cap
from scripts.research.us_e65_capacity import ARMS, DOC, LISTS, OUT, TOTAL, engine, source


def classify(d, book, plan):
    due = cap.exits(book, d.j, {s: d.tape[s][0, 0] for s in book.held})
    return (
        set(book.held),
        {s for s in plan.ranking if not cap.eligible(book, d.day, s)},
        book.config.positions - len(book.held) + len(due),
    )


def opportunities(d, plan, state, bought):
    held, blocked, available = state
    first = True
    for rank, s in enumerate(plan.ranking, 1):
        if not cap.qualified_open(d, s):
            reason = "unqualified_open"
        elif s in bought:
            reason = "bought"
        elif s in held:
            reason = "held"
        elif s in blocked or s in plan.unavailable:
            reason = "blocked_or_pilot_held"
        elif s in plan.targets:
            reason = "account_full" if available <= len(bought) else "account_other"
        else:
            reason = "pilot_full" if plan.pilot_full else "pilot_other"
        missed = reason in ("account_full", "pilot_full")
        yield {
            "signal": str(d.signal.date()),
            "entry": str(d.day),
            "symbol": s,
            "priority": rank,
            "reason": reason,
            "first_missed": first and missed,
            "exceptional": s in plan.exceptional,
            "slots": available,
        }
        if missed:
            first = False


def simulate(days, plans, arm, bp, trace=False, excluded=(), frozen=None):
    book = Book("account", cap.settings(arm), TOTAL, bp / 10000, 0.065)
    book.mixed.observe(book, days[0].spy_open, {})
    bars, daily, opportunities_log, held_log = [], [], [], []
    positions = []
    for d, plan in zip(days, plans, strict=True):
        if trace and arm == "A":
            state = classify(d, book, plan)
            for s, lot in book.held.items():
                path = d.paths.get(s)
                held_log.append(
                    {
                        "signal": str(d.signal.date()),
                        "entry": str(d.day),
                        "symbol": s,
                        "age": d.j - lot["index"],
                        "full": len(book.held) == book.config.positions,
                        "oracle": getattr(path, "oracle", np.nan),
                        "probability": getattr(path, "long", np.nan),
                        "falling": cap.deteriorates(path),
                    }
                )
        start = len(book.orders)
        count = len(book.held)
        book, bought = cap.settle(book, d, plan, arm, excluded, frozen)
        opening = (
            count
            + len(bought)
            - sum(
                "pnl" in o
                and o["minute"] == 0
                and o["reason"] in ("E65_SWITCH", "HORIZON_OPEN", "STOP_GAP")
                and o["entry"] != str(d.day)
                for o in book.orders[start:]
            )
        )
        if opening > book.config.positions:
            raise ValueError("Exceeded capacity")
        if trace and arm == "A":
            opportunities_log.extend(opportunities(d, plan, state, bought))
        book.mixed.observe(book, d.spy, {s: d.tape[s][-1, 2] for s in book.held})
        equity = book.last_equity.copy()
        equity[-1] -= book.last_interest
        bars.append(np.column_stack((equity, book.last_gross)))
        positions.append(len(book.held))
        if trace:
            daily.append(
                {
                    "date": d.day,
                    "nav": book.nav,
                    "cash": book.cash,
                    "positions": len(book.held),
                    "opening_positions": opening,
                    "proposed": len(plan.targets),
                    "bought": len(bought),
                }
            )
    row = engine.replay.base.metrics(np.concatenate(bars), np.cumsum([0] + [d.inputs[4] for d in days]), len(days))
    row.update(
        bp=bp,
        buys=sum(o["reason"] == "OPEN" for o in book.orders),
        fees=book.fees,
        rotations=sum(o["reason"] == "E65_SWITCH" for o in book.orders),
        mean_positions=np.mean(positions),
        full=sum(n == book.config.positions for n in positions),
        max_positions=max(positions),
    )
    return row, book.orders, daily, opportunities_log, held_log


def run_group(task):
    selection, arms = task
    with threadpool_limits(limits=1):
        m, dates, cut, paths = cap.load()
        days = cap.prepare(m, dates, paths, selection)
        rows = {a: [] for a in arms}
        crossings = set()
        cache = {}
        with engine.audit_settlement(m, crossings):
            for period, first, last in engine.replay.spans(len(days), cut):
                if first in cache:
                    span, seq = cache[first]
                else:
                    span = engine.replay.reset(days[first:last])
                    seq = cap.guides(span, arms[0])
                    if first < 25 or first == cut:
                        cache[first] = span, seq
                span, seq = span[: last - first], seq[: last - first]
                for arm in arms:
                    for bp in (8, 18) if period in ("continuous", "reference", "fresh") else (8,):
                        trace = period == "continuous" and bp == 8
                        row, orders, daily, opps, held = simulate(span, seq, arm, bp, trace)
                        rows[arm].append(
                            dict(
                                selection=selection,
                                arm=arm,
                                period=period,
                                start=span[0].day,
                                last=span[-1].day,
                                offset=first,
                                **row,
                            )
                        )
                        if trace:
                            print(selection, arm, round(row["end"]), row["buys"], row["rotations"], flush=True)
                            for name, log in (
                                ("orders", orders),
                                ("equity", daily),
                                ("opportunities", opps),
                                ("held", held),
                            ):
                                if log:
                                    pd.DataFrame(log).to_csv(OUT / f"{selection}_{arm}_{name}.csv", index=False)
        for arm in arms:
            pd.DataFrame(rows[arm]).to_csv(OUT / f"{selection}_{arm}_runs.csv", index=False)
        print("Done", selection, arms, sorted(crossings), flush=True)
        return [{"selection": selection, "group": arms, "crossings": len(crossings), "details": str(sorted(crossings))}]


def verify_reference():
    old = pd.read_csv(source.DOC / "accounts.csv")
    equity = pd.read_csv(source.DOC / "equity.csv")
    for selection in LISTS:
        ref = old[old.arm.eq(selection)].reset_index(drop=True)
        a = pd.read_csv(OUT / f"{selection}_A_runs.csv")
        keys = [k for k in ref if k != "arm"]
        pd.testing.assert_frame_equal(a[keys], ref[keys], rtol=0, atol=1e-6)
        actual = pd.read_csv(OUT / f"{selection}_A_equity.csv")
        np.testing.assert_allclose(actual.nav, equity[equity.arm.eq(selection)].nav, rtol=0, atol=1e-6)


def omit(selection):
    with threadpool_limits(limits=1):
        m, dates, _, paths = cap.load()
        days = cap.prepare(m, dates, paths, selection)
        plans = {a: cap.guides(days, a) for a in "ACDE"}
        rows = []
        crossings = set()
        with engine.audit_settlement(m, crossings):
            for arm in ARMS:
                orders = pd.read_csv(OUT / f"{selection}_{arm}_orders.csv")
                winners = orders.groupby("symbol").pnl.sum().sort_values(ascending=False, kind="stable")
                names = winners[winners > 0].index[:3].tolist()
                frozen = {
                    pd.Timestamp(t.day).date(): (t.symbol, t.replacement, t.entry)
                    for t in orders[orders.reason.eq("E65_SWITCH")].itertuples()
                }
                for account in sorted({arm, "A"}):
                    for bp in (8, 18):
                        result = simulate(
                            days, plans.get(account, plans["A"]), account, bp, excluded=names, frozen=frozen
                        )[0]
                        rows.append(
                            {
                                "selection": selection,
                                "origin": arm,
                                "arm": account,
                                "bp": bp,
                                "excluded": " ".join(names),
                                "end": result["end"],
                            }
                        )
        pd.DataFrame(rows).to_csv(OUT / f"{selection}_omissions.csv", index=False)
        return [
            {
                "selection": selection,
                "group": "omissions",
                "crossings": len(crossings),
                "details": str(sorted(crossings)),
            }
        ]


def main():
    DOC.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    engine.replay.base.verify_sources()
    hashes = json.loads((source.DOC / "manifest.json").read_bytes())["sha256"]
    for path in [
        source.DOC / "accounts.csv",
        source.DOC / "equity.csv",
        source.DOC / "selections.csv",
        source.prior.RANKS,
        engine.SIP,
        *(source.OUT / (s + ".parquet") for s in LISTS),
        *(source.OUT / name for name in source.prior.ARCHIVES),
    ]:
        if source.digest(path) != hashes[path.as_posix()]:
            raise ValueError(f"Changed archive {path}")
    with ProcessPoolExecutor(max_workers=6) as pool:
        tasks = [(s, a) for s in LISTS for a in ["AFG", "C", "D", "E"]]
        log = [r for result in pool.map(run_group, tasks) for r in result]
        verify_reference()
        log.extend(r for result in pool.map(omit, LISTS) for r in result)
    pd.DataFrame(log).to_csv(DOC / "crossings.csv", index=False)
    print("All references matched", flush=True)


if __name__ == "__main__":
    main()
