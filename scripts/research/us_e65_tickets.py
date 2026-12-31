"""E65-B: independently replay each eligible ticket, including skipped candidates."""

import numpy as np
import pandas as pd

from scripts.research import us_e65_capacity as cap
from scripts.research.us_e65_capacity import DOC, LISTS, OUT, Book, PilotSettings


def ticket(span, symbol, bp):
    """One new book per symbol/date. Never count truncated paths, even after an early stop."""
    if len(span) != 11 or not cap.qualified_open(span[0], symbol):
        return {"complete": False}
    book = Book("isolated", PilotSettings(positions=1, sizing="T3", weight=0.2), cap.TOTAL, bp / 10000, 0.065)
    for k, d in enumerate(span):
        if symbol not in d.tape:
            raise ValueError(f"Unpriced ticket {d.day} {symbol}")
        if k and abs(d.prices.ret[d.i, d.prices.cols[symbol]]) > 0.45:
            raise ValueError(f"Check held ticket {symbol} {d.day}")
        bought = book.settle(*d.inputs, {symbol: 0.2} if k == 0 else {})
        if not k and symbol not in bought:
            raise ValueError("Unexecutable ticket")
        if not book.held:
            break
    if book.held or len(book.orders) != 2:
        raise ValueError("Incomplete ticket")
    entry, sale = book.orders
    amount = entry["qty"] * entry["price"]
    np.testing.assert_allclose(sale["pnl"], book.nav - cap.TOTAL, atol=1.0e-6, rtol=0)
    return {
        "complete": True,
        "amount": amount,
        "pnl": sale["pnl"],
        "net": sale["pnl"] / amount,
        "reason_exit": sale["reason"],
        "exit": sale["day"],
        "age": sale["holding_days"],
    }


def measure(days, m, selection, cache):
    decisions = pd.read_csv(OUT / f"{selection}_A_opportunities.csv")
    if len(decisions) != sum(len(d.names) for d in days):
        raise ValueError("Coverage")
    receipts = pd.read_csv(OUT / f"{selection}_A_orders.csv")
    actual = receipts[receipts.reason.eq("OPEN")].set_index(["day", "symbol"])
    bought = decisions[decisions.reason.eq("bought")].set_index(["entry", "symbol"])
    if set(actual.index) != set(bought.index) or len(actual) != len(bought):
        raise ValueError("Unpaired purchases")
    lookup = {str(d.day): k for k, d in enumerate(days)}
    rows = []
    for row in decisions.itertuples(index=False):
        k = lookup[row.entry]
        d = days[k]
        s = row.symbol
        for bp in (8, 18):
            key = (k, s, bp)
            if key not in cache:
                cache[key] = ticket(days[k : k + 11], s, bp)
            result = cache[key]
            rows.append(
                dict(
                    selection=selection,
                    bp=bp,
                    **row._asdict(),
                    **result,
                    oracle_rank=d.lookup[s].oracle_rank,
                    probability=d.lookup[s].long_probability,
                    method=m.quality[row.entry, s],
                )
            )
    return pd.DataFrame(rows)


def positions(days, selection):
    x = pd.read_csv(OUT / f"{selection}_A_held.csv")
    orders = pd.read_csv(OUT / f"{selection}_A_orders.csv")
    sessions = [str(d.day) for d in days]
    sales = {(r.entry, r.symbol): r for r in orders[orders.pnl.notna()].itertuples()}
    out = []
    for t in x.itertuples(index=False):
        i = sessions.index(t.entry)
        s = t.symbol
        lot = sessions[i - t.age]
        sale = sales.get((lot, s))
        d = days[i]
        if sale and sale.day < t.entry:
            raise ValueError("Invalid holding")
        # From next open, before costs, to actual exit or third close, whichever comes first.
        horizon = i + 2
        value = np.nan
        if horizon < len(days):
            if sale and sale.day <= sessions[horizon]:
                end = sale.price
            else:
                end = days[horizon].tape[s][-1, 2]
            value = end / d.tape[s][0, 0] - 1
        out.append(dict(selection=selection, **t._asdict(), lot=lot, forward3=value))
    return pd.DataFrame(out)


def main():
    m, dates, _, paths = cap.load()
    cache, tickets, held = {}, [], []
    for name in LISTS:
        days = cap.prepare(m, dates, paths, name)
        tickets.append(measure(days, m, name, cache))
        held.append(positions(days, name))
    data = pd.concat(tickets, ignore_index=True)
    data.to_csv(DOC / "opportunities.csv", index=False)
    pd.concat(held, ignore_index=True).to_csv(DOC / "held.csv", index=False)
    complete = data[data.complete].copy()
    complete["win"] = complete.pnl.gt(0)
    complete["large"] = complete.net.ge(0.15)
    summary = []
    for label, frame in (
        ("all", complete),
        ("first_missed", complete[complete.first_missed]),
        ("capacity", complete[complete.reason.isin(["pilot_full", "account_full"])]),
        *complete.groupby("reason"),
    ):
        stats = (
            frame.groupby(["selection", "bp"])
            .agg(
                n=("pnl", "size"),
                days=("signal", "nunique"),
                mean_usd=("pnl", "mean"),
                mean=("net", "mean"),
                median=("net", "median"),
                positive=("win", "sum"),
                large=("large", "sum"),
            )
            .reset_index()
        )
        summary.append(stats.assign(group=label))
    pd.concat(summary).to_csv(DOC / "tickets.csv", index=False)
    print("Distinct ticket dates and symbols", len(cache) // 2)


if __name__ == "__main__":
    main()
