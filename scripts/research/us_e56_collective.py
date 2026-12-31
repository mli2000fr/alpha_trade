"""E56. Decide the session multiplier from proposals available at the signal close."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e55_consensus as e55
from scripts.research.us_e55_consensus import prev

DOC = Path("doc/backtesting/us_e56_collectif_20261227")
CONTROLS = ("split", "all4", "vote1")
RULES = ("strict", "soft", "half_split", "broad", "rising", "persistent")


def factors(current, history):
    previous = [v for v in history[-5:] if v is not None]
    rolling = [v for v in [*history[-4:], current] if v is not None]
    unanimous = current == 1
    broad = current is not None and current >= 0.75
    rising = broad and len(previous) >= 2 and current > sum(previous) / len(previous)
    persistent = broad and len(rolling) >= 3 and sum(rolling) / len(rolling) >= 0.75
    return {
        "strict": float(unanimous),
        "soft": 1.0 if unanimous else 0.5,
        "half_split": 0.5,
        "broad": 1.0 if broad else 0.5,
        "rising": 1.0 if rising else 0.5,
        "persistent": 1.0 if persistent else 0.5,
    }


def policies(days, paths):
    original, proposals = e55.proposals(paths, days)
    plans = {mode: original[mode] for mode in CONTROLS}
    plans.update({mode: [] for mode in RULES})
    counts = [[] for _ in days]
    for row in proposals:
        counts[row["i"]].append(row["votes"])
    records = []
    history = []
    for i, (day, votes, base) in enumerate(zip(days, counts, plans["split"], strict=True)):
        agreement = sum(votes) / (4 * len(votes)) if votes and i >= max(prev.e53.OFFSETS) else None
        mult = factors(agreement, history)
        for mode, scale in mult.items():
            plans[mode].append({s: w * scale for s, w in base.items()} if scale else {})
        records.append(
            dict(
                i=i,
                signal=day.signal.date(),
                date=day.day,
                names=len(votes),
                voices=sum(votes),
                unanimous=votes.count(4),
                agreement=agreement,
                **mult,
            )
        )
        history.append(agreement)
    return plans, records


def omissions(days, plans, orders):
    contributions = {}
    for o in orders:
        if "pnl" in o:
            contributions[o["symbol"]] = contributions.get(o["symbol"], 0.0) + o["pnl"]
    top = sorted((s for s, pnl in contributions.items() if pnl > 0), key=lambda s: (-contributions[s], s))
    for k in (1, 3, 5):
        excluded = top[:k]
        for mode, seq in plans.items():
            filtered = [{s: w for s, w in plan.items() if s not in excluded} for plan in seq]
            marks, _ = prev.simulate(days, filtered, prev.TOTAL, 8)
            yield {
                "requested": k,
                "removed": len(excluded),
                "excluded": " ".join(excluded),
                "mode": mode,
                "end": marks[-1, 0],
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
        plans, records = policies(days, paths)
        out["signals"].extend(dict(**meta, **r) for r in records)
        for bp in (8,) if rolling else prev.FEES:
            for mode, plan in plans.items():
                bars, events = prev.simulate(days, plan, prev.TOTAL, bp)
                key = dict(**meta, bp=bp, mode=mode)
                buys = [t for t in events if t["reason"] == "OPEN"]
                out["runs"].append(
                    dict(
                        **key,
                        **prev.metrics(bars, edges, length),
                        buys=len(buys),
                        entry_days=len({t["day"] for t in buys}),
                        eligible=sum(bool(x) for x in plan),
                    )
                )
                if not rolling and bp == 8:
                    out["orders"].extend(dict(**key, **e) for e in events)
                    out["equity"].extend(
                        dict(**key, date=d.day, nav=nav) for d, nav in zip(days, bars[edges[1:] - 1, 0], strict=True)
                    )
                    if period == "continuous" and mode == "strict":
                        out["omissions"].extend(dict(arm=arm, **r) for r in omissions(days, plans, events))
        if i % 25 == 0:
            print(arm, period, i, flush=True)


def check(frame):
    keys = ["arm", "period", "start", "mode", "bp"]
    measures = ["end", "dd", "exposure", "after", "buys"]

    def controls(f):
        return f[f["mode"].isin(CONTROLS)].set_index(keys)[measures].sort_index()

    old = controls(pd.read_csv(e55.DOC / "runs.csv"))
    new = controls(frame.assign(start=frame.start.astype(str)))
    pd.testing.assert_index_equal(old.index, new.index)
    np.testing.assert_allclose(old, new, rtol=0, atol=1.0e-6)


def main():
    prev.verify_sources()
    for folder in (prev.DOC, e55.DOC):
        for path, digest in json.loads((folder / "manifest.json").read_bytes())["sha256"].items():
            if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
                raise ValueError(f"Source changed: {path}")
    windows = prev.intervals(pd.read_csv(prev.E52 / "coverage.csv", index_col="date", parse_dates=["date"]))
    m = prev.market()
    out = {name: [] for name in ("runs", "equity", "signals", "orders", "omissions")}
    for arm in ("E49", "hybrid"):
        for period in ("continuous", "reference", "fresh", "summer", "winter_spring"):
            key = {"summer": "fresh", "winter_spring": "reference"}.get(period, period)
            trial(m, arm, period, windows[key], out)
            for name, rows in out.items():
                pd.DataFrame(rows).to_csv(DOC / f"{name}.csv", index=False)
    check(pd.DataFrame(out["runs"]))
    print("E55 controls confirmed", flush=True)


if __name__ == "__main__":
    main()
