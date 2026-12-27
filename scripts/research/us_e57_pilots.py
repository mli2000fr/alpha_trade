"""E57. Shared signal paths, one whole-share account per experiment."""

import argparse
import gzip
import json
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

from scripts.research.us_e57_inputs import OUT, SPAN, WARM_STARTS, calendar, e56, prev

MODES = ("split", "vote1", "strict", "soft", "broad", "rising")


def schedules():
    choices = {"original4": tuple(prev.e53.OFFSETS)}
    for n in (4, 8, 12, 20):
        choices[f"span{n}"] = tuple(round(i * SPAN / (n - 1)) for i in range(n))
        if n < 20:
            choices[f"daily{n}"] = tuple(range(n))
    for n, shifts in ((8, (0, 2)), (12, (0, 2, 4))):
        choices[f"nested{n}"] = tuple(sorted(d + shift for d in choices["original4"] for shift in shifts))
    return choices


def combine(today, n):
    if len(today) > n:
        raise ValueError("Too many pilots")
    votes = defaultdict(list)
    for book in today:
        for symbol, item in book.items():
            votes[symbol].append(item)
    ranked = []
    for symbol, items in votes.items():
        ranked.append((-len(items), min(r for _, r in items), symbol, sum(w for w, _ in items) / len(items)))
    base, proportional = {}, {}
    for neg, _, symbol, w in sorted(ranked):
        share = -neg / n
        proportional[symbol] = w * share
        if share >= 0.75:
            base[symbol] = w if share == 1 else w / 2
    count = sum(map(len, today))
    agreement = count / (n * len(votes)) if votes and len(today) == n else None
    return base, proportional, agreement


def diversity(today):
    groups = Counter(frozenset(p) for p in today)
    empty = groups.pop(frozenset(), 0)
    n = len(today)
    return {
        "distinct": len(groups),
        "active": n - empty,
        "matching": sum(c * (c - 1) // 2 for c in groups.values()),
        "pairs": (n * (n - 1) - empty * (empty - 1)) // 2,
    }


def plans_at(paths, first, end, offsets, audit=False):
    policies = {mode: [] for mode in MODES}
    history = []
    records = []
    for i in range(first, end):
        today = [paths[first + j][i - first - j] for j in offsets if first + j <= i]
        base, prop, value = combine(today, len(offsets))
        scales = e56.factors(value, history)
        policies["split"].append(base)
        policies["vote1"].append(prop)
        for mode in ("strict", "soft", "broad", "rising"):
            scale = scales[mode]
            policies[mode].append(base if scale == 1 else {s: w * scale for s, w in base.items()} if scale else {})
        if audit and i - first >= SPAN:
            records.append(dict(i=i, agreement=value, **diversity(today)))
        history.append(value)
    return policies, records


def write_arm(arm, market, extra_only=False):
    dates, cut = calendar(market)
    days = prev.days_for(market, arm, dates[0], dates[-1])
    for d in days:
        d.spy_open = d.prices.close[d.i - 1, d.prices.cols["SPY"]]
    raw = json.loads(gzip.decompress((OUT / f"{arm}.json.gz").read_bytes()))
    if raw["arm"] != arm or raw["dates"] != [str(d.date()) for d in dates]:
        raise ValueError("Pilot input dates")
    paths = {i: raw["paths"][str(d.day)] for i, d in enumerate(days) if str(d.day) in raw["paths"]}
    runs, equity, div, omissions = [], [], [], []
    if extra_only:
        for name, rows in (("runs", runs), ("equity", equity), ("diversity", div), ("omissions", omissions)):
            df = pd.read_csv(OUT / f"{arm}_{name}.csv", float_precision="round_trip")
            rows.extend(df[~df.schedule.str.startswith("nested")].to_dict("records"))
    n = len(days)
    for label, offsets in schedules().items():
        if extra_only and not label.startswith("nested"):
            continue
        print(arm, label, flush=True)
        meta = {"arm": arm, "schedule": label, "pilots": len(offsets)}

        def replay(period, start, last, plans, origin, meta=meta):
            span = days[start:last]
            edges = np.cumsum([0] + [d.inputs[4] for d in span])
            main = period in ("continuous", "reference", "fresh")
            for mode, seq in plans.items():
                targets = seq[start - origin : last - origin]
                for bp in prev.FEES if main else (8,):
                    bars, orders = prev.simulate(span, targets, prev.TOTAL, bp)
                    buys = [t for t in orders if t["reason"] == "OPEN"]
                    runs.append(
                        dict(
                            **meta,
                            mode=mode,
                            bp=bp,
                            period=period,
                            pilot_start=days[origin].day,
                            start=span[0].day,
                            last=span[-1].day,
                            buys=len(buys),
                            entry_days=len({t["day"] for t in buys}),
                            eligible=sum(bool(p) for p in targets),
                            **prev.metrics(bars, edges, len(span)),
                        )
                    )
                    if period == "continuous" and bp == 8:
                        equity.extend(
                            dict(**meta, mode=mode, date=d.day, nav=v)
                            for d, v in zip(span, bars[edges[1:] - 1, 0], strict=True)
                        )
                        winners = defaultdict(float)
                        for event in orders:
                            if "pnl" in event:
                                winners[event["symbol"]] += event["pnl"]
                        removed = sorted((s for s, v in winners.items() if v > 0), key=lambda s: (-winners[s], s))[:3]
                        filtered = [{s: w for s, w in t.items() if s not in removed} for t in targets]
                        marks, _ = prev.simulate(span, filtered, prev.TOTAL, 8)
                        omissions.append(dict(**meta, mode=mode, removed=" ".join(removed), end=marks[-1, 0]))

        for first in range(WARM_STARTS):
            warm, records = plans_at(paths, first, n, offsets, audit=first == 0)
            if first == 0:
                div.extend(dict(**meta, date=days[r["i"]].day, **r) for r in records)
                replay("continuous", 0, n, warm, 0)
                replay("reference", 0, cut, warm, 0)
            replay("warm", cut, n, warm, first)
        cold, _ = plans_at(paths, cut, n, offsets)
        replay("fresh", cut, n, cold, cut)
        for period, left, right in (("winter_spring", 0, cut), ("summer", cut, n)):
            for start in range(left, right - prev.HORIZON + 1):
                end = start + prev.HORIZON
                plans, _ = plans_at(paths, start, end, offsets)
                replay(period, start, end, plans, start)
        for name, data in [("runs", runs), ("equity", equity), ("diversity", div), ("omissions", omissions)]:
            pd.DataFrame(data).to_csv(OUT / f"{arm}_{name}.csv", index=False)
    check(pd.DataFrame(runs), arm)


def check(runs, arm):
    original = runs[runs.schedule == "original4"].copy()
    original["start"] = original.start.astype(str)
    original["pilot_start"] = original.pilot_start.astype(str)
    for period, file in (("warm", "pilot_starts"), ("other", "runs")):
        old = pd.read_csv(e56.DOC / f"{file}.csv")
        old = old[(old.arm == arm) & old["mode"].isin(MODES)]
        if period == "warm":
            new = original[(original.period == "warm") & (original["mode"] != "vote1")]
            keys = ["mode", "pilot_start"]
        else:
            new = original[original.period != "warm"]
            keys = ["period", "mode", "bp", "start"]
        a, b = [f.set_index(keys).sort_index() for f in (old, new)]
        pd.testing.assert_index_equal(a.index, b.index)
        cols = ["end", "dd", "exposure", "buys"]
        np.testing.assert_allclose(a[cols], b[cols], atol=1.0e-6, rtol=0)
    print("E56 matched", arm, flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("arm", choices=["E49", "hybrid"])
    parser.add_argument("--extra-only", action="store_true")
    args = parser.parse_args()
    write_arm(args.arm, prev.market(), args.extra_only)


if __name__ == "__main__":
    main()
