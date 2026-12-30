"""Remove only the largest realized restoration benefit, keeping the original purchase."""

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e89_replay import e, old


def sensitivity(events, requests, daily):
    rows = []
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        start = 20
        paths = [e.e62.replay.reset(raw[a][start:]) for a in e.SOLO]
        days = [e.merged(x) for x in zip(*paths, strict=True)]
        crossings = set()
        with e.e62.audit_settlement(m, crossings):
            for bp in e.engine.FEES:
                orders = requests[(requests.offset == start) & (requests.bp == bp)]
                by_day = dict(tuple(orders.sort_values("rank").groupby("entry")))
                original = daily[(daily.offset == start) & (daily.bp == bp)].groupby("arm").nav.last()
                for arm in "BCD":
                    eligible = events[(events.arm == arm) & (events.bp == bp) & (events.pnl_gap > 0)]
                    best = eligible.nlargest(1, "pnl_gap").iloc[0]
                    for remove in (False, True):
                        plans = []
                        changed = 0
                        for day in days:
                            stamp = str(day.day)
                            slate = by_day.get(stamp)
                            plan = {} if slate is None else dict(zip(slate.symbol, slate[arm], strict=True))
                            if remove and stamp == best.entry:
                                plan[best.symbol] = slate.loc[slate.symbol == best.symbol, "A"].item()
                                changed += 1
                            plans.append(plan)
                        data = {name: [] for name in e.engine.FILES}
                        e.engine.simulate(days, plans, arm, bp, "launch", start, data)
                        end = data["accounts"][0]["end"]
                        if not remove:
                            if abs(end - original[arm]) > 1e-6:
                                raise ValueError("Original account mismatch")
                        else:
                            if changed != 1:
                                raise ValueError("Expected one restored amount to revert")
                            rows.append(
                                {
                                    "bp": bp,
                                    "arm": arm,
                                    "entry": best.entry,
                                    "symbol": best.symbol,
                                    "original": original[arm],
                                    "reference": original["A"],
                                    "without_raise": end,
                                    "gap": end - original["A"],
                                }
                            )
        if crossings - {("2026-03-03", "ZD")}:
            raise ValueError(crossings)
    return pd.DataFrame(rows)
