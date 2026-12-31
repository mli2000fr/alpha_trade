"""E54. Freeze four proposals at J close. Settle pilots and followers separately at J+1."""

from copy import copy
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e53_replay import (
    E52,
    FEES,
    HORIZON,
    TOTAL,
    combine,
    days_for,
    intervals,
    market,
    metrics,
    simulate,
    verify_sources,
)
from service.q051_paper import e53, pilot, virtual_p2

DOC = Path("doc/backtesting/us_e54_consensus_20261227")
WINDOWS = (1, 3, 5)


def guides(days, changes):
    book = pilot.restore()
    history = []
    proposals = []
    for d in days:
        prices = copy(d.prices)
        for key in ("dates", "open", "close", "ret", "low", "split"):
            setattr(prices, key, getattr(prices, key)[: d.i])
        adjusted = changes.get(d.signal)
        if adjusted is not None and set(adjusted) != set(d.lookup):
            raise ValueError("Incomplete eligibility changes")
        scores = (
            {s: {"score": float(r.p2_score)} for s, r in d.lookup.items()}
            if adjusted is None
            else {s: {"score": v} for s, v in adjusted.items() if pd.notna(v)}
        )
        slate = d.slate if adjusted is None else d.slate[d.slate.symbol.isin(scores)]
        plan = pilot.forecast(book, d.j, prices, d.day, slate, history, p2_scores=scores)
        virtual_p2.adjust(plan, scores)
        proposals.append(
            {
                t["symbol"]: (
                    t["weight"] * t["coeff"]["P2"] * d.p4[t["symbol"]]["p4_factor"],
                    plan["ranking"].index(t["symbol"]) + 1,
                )
                for t in plan["targets"]
            }
        )
        # The price tape can affect future proposals only.
        bought = book.settle(*d.inputs, {t["symbol"]: t["weight"] for t in plan["targets"]})
        history.extend((d.day, t["raw"]) for t in plan["targets"] if t["symbol"] in bought)
        book.orders.clear()
    return proposals


def consensus(today, recent):
    """recent contains the preceding observations only. Never revive yesterday's candidate."""
    if len(today) != 4 or any(len(old) != 4 for old in recent):
        raise ValueError("Four pilots required")
    result = {}
    for symbol in set().union(*today):
        values = [p[symbol] for p in today if symbol in p]
        votes = sum(any(symbol in day[k] for day in [*recent, today]) for k in range(4))
        weight = sum(v for v, _ in values) / len(values)
        result[symbol] = (votes, min(rank for _, rank in values), weight)
    return {s: result[s] for s in sorted(result, key=lambda s: (-result[s][0], result[s][1], s))}


def strategies(days, pilots, meta, audit):
    plans = {"single": [{s: v for s, (v, _) in p.items()} for p in pilots[0]]}
    plans["half"] = [{s: w / 2 for s, w in plan.items()} for plan in plans["single"]]
    history = []
    for i, day in enumerate(days):
        today = [path[i - j] if i >= j else {} for j, path in zip(e53.OFFSETS, pilots, strict=True)]
        for n in WINDOWS:
            ranked = consensus(today, history[max(0, i - n + 1) :])
            plans.setdefault(f"vote{n}", []).append({s: v * w / 4 for s, (v, _, w) in ranked.items()})
            plans.setdefault(f"full{n}", []).append({s: w for s, (_, _, w) in ranked.items()})
            if audit is not None:
                for s, (votes, rank, weight) in ranked.items():
                    audit.append(
                        dict(
                            **meta,
                            signal=day.signal.date(),
                            date=day.day,
                            window=n,
                            symbol=s,
                            votes=votes,
                            rank=rank,
                            base=weight,
                            target=weight * votes / 4,
                            pilots="".join(str(k + 1) for k, p in enumerate(today) if s in p),
                        )
                    )
        history.append(today)
    return plans


def replay(m, arm, period, bounds, output):
    a = pd.read_csv(DOC / "eligibility.csv", parse_dates=["trade_date"], float_precision="round_trip")
    if not a.excluded.equals(a.adjusted.isna()):
        raise ValueError("Exclusions P2 incohérentes")
    changes = {day: g.set_index("symbol").adjusted.to_dict() for day, g in a[a.arm == arm].groupby("trade_date")}
    dates = m.dates[(m.dates >= bounds[0]) & (m.dates <= bounds[1])]
    rolling = period in ("summer", "winter_spring")
    length = HORIZON if rolling else len(dates) - 1

    @lru_cache(maxsize=20)
    def path(start):
        days = days_for(m, arm, dates[start], dates[min(start + length, len(dates) - 1)])
        for d in days:
            # E53 live seeds protection with the known SPY close, before J+1.
            d.spy_open = d.prices.close[d.i - 1, d.prices.cols["SPY"]]
        return days, guides(days, changes)

    for i in range(len(dates) - length):
        days = path(i)[0]
        paths = [path(i + offset)[1][: length - offset] for offset in e53.OFFSETS]
        edges = np.cumsum([0] + [d.inputs[4] for d in days])
        meta = {"period": period, "arm": arm, "start": days[0].day, "last": days[-1].day}
        plans = strategies(days, paths, meta, None if rolling else output["votes"])
        for bp in (8,) if rolling else FEES:
            for mode in [*plans, "four"]:
                if mode == "four":
                    parts = []
                    orders = []
                    for k, (offset, seq) in enumerate(zip(e53.OFFSETS, paths, strict=True)):
                        targets = [{s: w for s, (w, _) in p.items()} for p in seq]
                        part, items = simulate(days[offset:], targets, TOTAL / 4, bp)
                        parts.append(part)
                        orders.extend(dict(o, sleeve=k + 1) for o in items)
                    bars = combine(parts, e53.OFFSETS, edges)
                else:
                    bars, orders = simulate(days, plans[mode], TOTAL, bp)
                buys = [o for o in orders if o["reason"] == "OPEN"]
                key = dict(**meta, bp=bp, mode=mode)
                output["runs"].append(
                    dict(
                        **key,
                        **metrics(bars, edges, length),
                        buys=len(buys),
                        turnover=sum(o["qty"] * o["price"] for o in buys),
                    )
                )
                if not rolling and bp == 8:
                    output["orders"].extend(dict(**key, **o) for o in orders)
                    output["equity"].extend(
                        dict(**key, date=d.day, nav=nav) for d, nav in zip(days, bars[edges[1:] - 1, 0], strict=True)
                    )
        if i % 20 == 0:
            print(arm, period, i, flush=True)


def main():
    verify_sources()
    windows = intervals(pd.read_csv(E52 / "coverage.csv", index_col="date", parse_dates=["date"]))
    m = market()
    output = {k: [] for k in ("runs", "equity", "votes", "orders")}
    for arm in ("hybrid", "E49"):
        for period in ("continuous", "reference", "fresh", "summer", "winter_spring"):
            key = {"summer": "fresh", "winter_spring": "reference"}.get(period, period)
            replay(m, arm, period, windows[key], output)
            for name, rows in output.items():
                pd.DataFrame(rows).to_csv(DOC / f"{name}.csv", index=False)


if __name__ == "__main__":
    main()
