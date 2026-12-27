"""E55. Keep the four E54 pilots frozen, vary the eligibility rule of one follower."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from backtesting.winner_pilot_book import Book, PilotSettings
from scripts.research import us_e54_consensus as prev

DOC = Path("doc/backtesting/us_e55_force_consensus_20261227")
RULES = ("single", "half", "vote1", "all4", "min3", "split", "rise3", "rise5")


def joined(history, symbol, today, window):
    prior = {k for day in history[-(window - 1) :] for k, p in enumerate(day) if symbol in p}
    return bool(today - prior) and len(today | prior) >= 3


def proposals(paths, days):
    result = {name: [] for name in RULES}
    history = []
    records = []
    for i, day in enumerate(days):
        today = [path[i - shift] if i >= shift else {} for shift, path in zip(prev.e53.OFFSETS, paths, strict=True)]
        plans = {name: {} for name in RULES}
        for s, (w, _) in today[0].items():
            plans["single"][s] = w
            plans["half"][s] = w / 2
        for s, (n, rank, w) in prev.consensus(today, []).items():
            voters = {k for k, p in enumerate(today) if s in p}
            plans["vote1"][s] = w * n / 4
            if n == 4:
                plans["all4"][s] = w
            if n >= 3:
                plans["min3"][s] = w
                plans["split"][s] = w if n == 4 else w / 2
            for window in (3, 5):
                if n >= 3 or joined(history, s, voters, window):
                    plans[f"rise{window}"][s] = w
            records.append(
                {
                    "i": i,
                    "signal": day.signal.date(),
                    "date": day.day,
                    "symbol": s,
                    "pilots": "".join(str(k + 1) for k in sorted(voters)),
                    "votes": n,
                    "base": w,
                    "rank": rank,
                    "join3": n < 3 and s in plans["rise3"],
                    "join5": n < 3 and s in plans["rise5"],
                }
            )
        for name, plan in plans.items():
            result[name].append(plan)
        history.append(today)
    return result, records


def independent(days, records):
    """One position at a time, equal target size, no portfolio protection or selection bias from fills."""
    for r in records:
        i, s = r["i"], r["symbol"]
        if i < 15 or i + 10 >= len(days):
            continue
        book = Book("probe", PilotSettings(), 100000, 0.0008, 0.065)
        for j in range(i, i + 11):
            book.settle(*days[j].inputs, {s: 0.1} if i == j else {})
            if not book.held:
                break
        if not book.closed or len(book.orders) != 2:
            raise ValueError(f"Unsettled proposal {s} {i}")
        lot = book.orders[-1]
        yield dict(**r, exit_date=lot["day"], reason=lot["reason"], net=lot["pnl"] / (lot["qty"] * lot["entry_price"]))


def omissions(days, plans, orders):
    cache = {}
    for rule in RULES:
        frame = pd.DataFrame(orders[rule])
        winners = frame.groupby("symbol").pnl.sum().sort_values(ascending=False, kind="stable")
        for count in (1, 3, 5):
            excluded = tuple(sorted(winners[winners > 0].head(count).index))
            for mode in dict.fromkeys((rule, "vote1", "single")):
                if (excluded, mode) not in cache:
                    filtered = [{s: w for s, w in plan.items() if s not in excluded} for plan in plans[mode]]
                    marks, _ = prev.simulate(days, filtered, prev.TOTAL, 8)
                    cache[excluded, mode] = marks[-1, 0]
                yield {
                    "basis": rule,
                    "count": count,
                    "excluded": " ".join(excluded),
                    "mode": mode,
                    "end": cache[excluded, mode],
                }


def trial(m, arm, period, bounds, out):
    eligibility = pd.read_csv(prev.DOC / "eligibility.csv", parse_dates=["trade_date"], float_precision="round_trip")
    changes = {
        day: g.set_index("symbol").adjusted.to_dict()
        for day, g in eligibility[eligibility.arm == arm].groupby("trade_date")
    }
    dates = m.dates[(m.dates >= bounds[0]) & (m.dates <= bounds[1])]
    rolling = period in ("summer", "winter_spring")
    length = prev.HORIZON if rolling else len(dates) - 1

    @lru_cache(maxsize=20)
    def path(start):
        days = prev.days_for(m, arm, dates[start], dates[min(start + length, len(dates) - 1)])
        for d in days:
            d.spy_open = d.prices.close[d.i - 1, d.prices.cols["SPY"]]
        return days, prev.guides(days, changes)

    for i in range(len(dates) - length):
        days = path(i)[0]
        paths = [path(i + offset)[1][: length - offset] for offset in prev.e53.OFFSETS]
        edges = np.cumsum([0] + [d.inputs[4] for d in days])
        meta = {"period": period, "arm": arm, "start": days[0].day, "last": days[-1].day}
        plans, records = proposals(paths, days)
        orders = {}
        for bp in (8,) if rolling else prev.FEES:
            for mode, plan in plans.items():
                bars, events = prev.simulate(days, plan, prev.TOTAL, bp)
                key = dict(**meta, bp=bp, mode=mode)
                out["runs"].append(
                    dict(**key, **prev.metrics(bars, edges, length), buys=sum(t["reason"] == "OPEN" for t in events))
                )
                if not rolling and bp == 8:
                    orders[mode] = events
                    out["orders"].extend(dict(**key, **e) for e in events)
                    out["equity"].extend(
                        dict(**key, date=d.day, nav=nav) for d, nav in zip(days, bars[edges[1:] - 1, 0], strict=True)
                    )
        if not rolling:
            out["votes"].extend(dict(**meta, **r) for r in records)
        if period == "continuous":
            out["probes"].extend(dict(arm=arm, **r) for r in independent(days, records))
            out["omissions"].extend(dict(arm=arm, **r) for r in omissions(days, plans, orders))
        if i % 25 == 0:
            print(arm, period, i, flush=True)


def check(frame):
    keys = ["arm", "period", "start", "mode", "bp"]
    measures = ["end", "dd", "exposure", "after", "buys"]

    def controls(f):
        return f[f["mode"].isin(RULES[:3])].set_index(keys)[measures].sort_index()

    old = controls(pd.read_csv(prev.DOC / "runs.csv"))
    new = controls(frame.assign(start=frame.start.astype(str)))
    pd.testing.assert_index_equal(old.index, new.index)
    np.testing.assert_allclose(old, new, rtol=0, atol=1.0e-6)


def main():
    prev.verify_sources()
    for path, digest in json.loads((prev.DOC / "manifest.json").read_bytes())["sha256"].items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"E54 source changed: {path}")
    windows = prev.intervals(pd.read_csv(prev.E52 / "coverage.csv", index_col="date", parse_dates=["date"]))
    m = prev.market()
    out = {name: [] for name in ("runs", "equity", "votes", "orders", "probes", "omissions")}
    for arm in ("E49", "hybrid"):
        for period in ("continuous", "reference", "fresh", "summer", "winter_spring"):
            key = {"summer": "fresh", "winter_spring": "reference"}.get(period, period)
            trial(m, arm, period, windows[key], out)
            for name, rows in out.items():
                pd.DataFrame(rows).to_csv(DOC / f"{name}.csv", index=False)
    check(pd.DataFrame(out["runs"]))
    print("E54 controls confirmed", flush=True)


if __name__ == "__main__":
    main()
