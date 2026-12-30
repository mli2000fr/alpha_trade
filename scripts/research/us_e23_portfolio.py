"""E23: controlled and self-financing sales at the next B29 opening."""

import json

import numpy as np
import pandas as pd

from scripts.research.us_e1_b29 import FEES, ranking
from scripts.research.us_e1_inputs import ARGS, CFG, digest
from scripts.research.us_e2_capacity import Book, advance, fork, guide_day, load
from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e22_sorties import START, ExitPolicy, entries, pair
from scripts.research.us_e23_perdants import ARMS, DOC, OUT, calculate, prior


def alerts(predictions, arm):
    if arm == "reference":
        return {}
    z = predictions[predictions[arm].eq(True)]
    return {(str(o.entry.date()), o.symbol): str(o.decision.date()) for o in z.itertuples()}


def morning(book, d, guide, pending):
    """Use Book's maturity path only for execution, after checking the opening stop."""
    offset = len(book.orders)
    ages = {}
    for s in pending:
        lot = book.held[s]
        age = d.j - lot["index"]
        if age not in (2, 3):
            raise ValueError("Wrong morning")
        if d.tape[s][0, 0] > lot["stop"]:
            ages[s] = age
            lot["index"] = d.j - 10
    advance(book, d, guide)
    today = book.orders[offset:]
    for o in today:
        if o["symbol"] in ages and o["reason"] == "HORIZON_OPEN":
            assert o["minute"] == 0
            o.update(reason="E23_EXIT", holding_days=ages.pop(o["symbol"]))
    if ages:
        raise ValueError("Missed sale")
    return today


def run(days, guides, start, bp, arm, signals, fixed=None):
    book = fork(start)
    policy = book.mixed = ExitPolicy(book.mixed)
    book.dd, book.peak, book.exposure, book.bars = 0.0, book.nav, 0.0, 0
    nav = [book.nav]
    journal = []
    pending = []
    gaps = 0
    mixed = observations = daily = partial = 0
    for d, guide in zip(days, guides, strict=True):
        policy.index = d.j
        mixed += policy.active
        prior = set(book.held)
        if fixed is not None:
            policy.fixed = fixed[d.j]
            guide = {}
        today = morning(book, d, guide, pending)
        gaps += len(pending) - sum(o["reason"] == "E23_EXIT" for o in today)
        journal.append(today)
        used = prior | {o["symbol"] for o in today if o["reason"] == "OPEN"}
        observations += len(used)
        daily += sum(d.method[s].startswith("DAILY") for s in used)
        partial += sum(d.method[s].startswith("PARTIAL") for s in used)
        pending = [s for s, lot in book.held.items() if signals.get((lot["entry"], s)) == str(d.day)]
        nav.append(book.nav)
    closed = [o for o in book.orders if "pnl" in o and o["entry"] >= START]
    buys = [o for o in book.orders if o["reason"] == "OPEN"]
    stops = [o for o in closed if o["reason"].startswith("STOP")]
    row = {
        "arm": arm,
        "bp": bp,
        "initial": nav[0],
        "end": nav[-1],
        "ret": nav[-1] / nav[0] - 1,
        "intraday_dd": book.dd,
        "close_dd": (nav / np.maximum.accumulate(nav) - 1).min(),
        "exposure": book.exposure / book.bars,
        "buys": len(buys),
        "closed": len(closed),
        "stops": len(stops),
        "positive_stops": sum(o["pnl"] > 0 for o in stops),
        "large": sum(o["pnl"] >= 0.15 * o.get("initial_qty", o["qty"]) * o["entry_price"] for o in closed),
        "fees": book.fees - start.fees,
        "mixed": mixed,
        "early": sum(o["reason"] == "E23_EXIT" for o in closed),
        "gaps": gaps,
        "pending": len(pending),
        "observations": observations,
        "daily": daily,
        "partial": partial,
    }
    return row, nav, {d.j: orders for d, orders in zip(days, journal, strict=True)}, book.orders


def simulate():
    predictions = calculate()
    schedule = load()
    first = next(i for i, d in enumerate(schedule) if d.signal >= "2022-01-01")
    days = schedule[first:]
    assert str(days[0].day) == START
    dates = pd.DatetimeIndex([str(d.day) for d in schedule[first - 1 :]])
    ref = pd.read_csv(prior.OUT / "equity.csv", index_col=0, parse_dates=[0]).loc[dates]
    archived = pd.read_csv(prior.OUT / "orders.csv").query("mode=='account' and arm=='reference' and reason=='OPEN'")
    pilot = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    history = []
    guides = [guide_day(pilot, history, d, ranking(d, pilot)[0]) for d in schedule]
    rows, receipts, paired, paths = [], [], [], {}
    for bp in FEES:
        initial = Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual)
        for d, guide in zip(schedule[:first], guides[:first], strict=True):
            advance(initial, d, guide)
        for arm in ARMS:
            signals = alerts(predictions, arm)
            row, nav, journal, orders = run(days, guides[first:], initial, bp, arm, signals)
            paths[f"{arm}_{bp}"] = nav
            if arm == "reference":
                base, events = orders, journal
                np.testing.assert_allclose(nav, ref[f"reference_{bp}"], atol=1e-6, rtol=0)
                expected = archived.loc[archived.bp.eq(bp), ["day", "symbol", "qty", "price"]].reset_index(drop=True)
                pd.testing.assert_frame_equal(
                    pd.DataFrame(entries(base), columns=expected.columns), expected, check_dtype=False
                )
            matched, constant, _, fixed = run(days, guides[first:], initial, bp, arm, signals, events)
            if arm == "reference":
                np.testing.assert_allclose(constant, nav, atol=1e-6, rtol=0)
            q = pair(base, fixed, arm, bp)
            paired.append(q)
            row.update(
                fixed_changed=int(q.changed.sum()),
                fixed_delta=q.delta.sum(),
                fixed_early=matched["early"],
                lost15=int((q.net_base.ge(0.15) & q.net.lt(0.15)).sum()),
                kept15=float(q.net[q.net_base.ge(0.15)].ge(0.15).mean()),
                saved=q.delta.clip(lower=0).sum(),
                sacrificed=-q.delta.clip(upper=0).sum(),
                entry_changes=len({e[:2] for e in entries(orders)} ^ {e[:2] for e in entries(base)}),
            )
            rows.append(row)
            for mode, orderset in (("fixed", fixed), ("account", orders)):
                receipts.extend(dict(mode=mode, arm=arm, bp=bp, **o) for o in orderset)
        print(bp, "bp completed", flush=True)
    equity = pd.DataFrame(paths, index=dates)
    equity.to_csv(OUT / "equity.csv", index_label="date")
    pd.DataFrame(receipts).to_csv(OUT / "orders.csv", index=False)
    pd.concat(paired, ignore_index=True).to_csv(OUT / "matched.csv", index=False)
    ret = equity.pct_change().iloc[1:]
    diff = pd.DataFrame({f"{arm}_{bp}": ret[f"{arm}_{bp}"] - ret[f"reference_{bp}"] for bp in FEES for arm in ARMS[1:]})
    stats = pd.concat([bootstrap(diff, n) for n in (20, 10, 40)])
    stats.to_csv(DOC / "bootstrap.csv", index=False)
    result = pd.DataFrame(rows)
    for bp in FEES:
        base = result[result.bp.eq(bp)].iloc[0]
        for i, r in result[result.bp.eq(bp)].iterrows():
            result.loc[i, "pass_fee"] = bool(
                r.fixed_changed >= 50
                and r.fixed_delta > 0
                and r.kept15 >= 0.95
                and r.end > base.end
                and r.intraday_dd >= base.intraday_dd
                and stats[stats.block.eq(20)].set_index("arm").at[f"{r.arm}_{bp}", "passed"]
            )
    result.to_csv(DOC / "portfolios.csv", index=False)
    passed = result.groupby("arm").pass_fee.all()
    files = [
        *OUT.glob("*.txt"),
        OUT / "predictions.parquet",
        DOC / "fits.csv",
        *[OUT / x for x in ("protocol.json", "equity.csv", "orders.csv", "matched.csv")],
    ] + [DOC / x for x in ("portfolios.csv", "bootstrap.csv", "protocole.md")]
    (DOC / "manifest.json").write_text(
        json.dumps(
            {"approved": passed[passed].index.tolist(), "hashes": {p.as_posix(): digest(p) for p in files}}, indent=2
        )
    )
    print(
        result[["arm", "bp", "end", "intraday_dd", "fixed_changed", "fixed_delta", "lost15", "pass_fee"]]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    simulate()
