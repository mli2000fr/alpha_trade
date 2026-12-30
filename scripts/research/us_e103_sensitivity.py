"""E103. Replay each decision at its reference size, including subsequent cash effects."""

import numpy as np
import pandas as pd

from scripts.research.us_e103_replay import e, old


def targets(days, requests, arm):
    groups = dict(tuple(requests.sort_values("rank").groupby("entry")))
    plans = []
    overrides = {}
    for i, day in enumerate(days):
        g = groups.get(str(day.day))
        plan = {}
        if g is not None:
            for r in g.itertuples():
                plan[r.symbol] = getattr(r, arm)
                if r.boost:
                    overrides[i, r.symbol] = r.A
        plans.append(plan)
    return plans, overrides


def restore(plans, key, weight):
    i, symbol = key
    result = plans.copy()
    result[i] = {**plans[i], symbol: weight}
    return result


def reprice(m, raw, r, frame):
    outcomes = frame.set_index(["offset", "bp", "arm", "sessions"], verify_integrity=True)
    records = []
    crossings = set()
    with e.e62.audit_settlement(m, crossings):
        for start in sorted(r.loc[r.boost, "offset"].unique()):
            start = int(start)
            paths = [e.e62.replay.reset(raw[a][start : start + old.horizon(start)]) for a in e.SOLO]
            days = [e.merged(x) for x in zip(*paths, strict=True)]
            for bp in e.engine.FEES:
                requests = r[(r.offset == start) & (r.bp == bp)]
                for n in sorted({40, len(days)}):
                    subset = requests[requests.completed < n]
                    if not subset.boost.any():
                        continue
                    control = outcomes.loc[start, bp, "A", n]
                    for arm in "BC":
                        plans, overrides = targets(days[:n], subset, arm)
                        if len(overrides) != subset.boost.sum():
                            raise ValueError("Missing signal")
                        original = outcomes.loc[start, bp, arm, n]
                        for key in [None, *overrides]:
                            data = {name: [] for name in e.engine.FILES}
                            orders = plans if key is None else restore(plans, key, overrides[key])
                            e.engine.simulate(days[:n], orders, arm, bp, "launch", start, data)
                            result = data["accounts"][0]
                            if key is None:
                                np.testing.assert_allclose(
                                    [result["end"], result["dd"]], [original.end, original.dd], atol=1e-9, rtol=0
                                )
                                continue
                            if len(overrides) == 1:
                                np.testing.assert_allclose(
                                    [result["end"], result["dd"]], [control.end, control.dd], atol=1e-9, rtol=0
                                )
                            i, symbol = key
                            records.append(
                                {
                                    "offset": start,
                                    "bp": bp,
                                    "arm": arm,
                                    "sessions": n,
                                    "entry": str(days[i].day),
                                    "symbol": symbol,
                                    "end": result["end"],
                                    "dd": result["dd"],
                                    "restored_gap": result["end"] - control.end,
                                    "restored_dd_gain": result["dd"] - control.dd,
                                    "effect": original.end - result["end"],
                                }
                            )
    if crossings - {("2026-03-03", "ZD")}:
        raise ValueError(crossings)
    return pd.DataFrame(records)


def aggregate(omissions, frame):
    rows = []
    for (bp, arm), g in omissions[omissions.sessions == 40].groupby(["bp", "arm"]):
        ref = frame[(frame.bp == bp) & (frame.sessions == 40)].pivot(index="offset", columns="arm", values="end")
        original = ref[arm] - ref.A
        for (day, symbol), trials in g.groupby(["entry", "symbol"]):
            adjusted = original.copy()
            changes = trials.set_index("offset", verify_integrity=True).restored_gap
            adjusted.loc[changes.index] = changes
            np.testing.assert_allclose((original - adjusted).sum(), trials.effect.sum(), rtol=0, atol=1e-7)
            rows.append(
                {
                    "bp": bp,
                    "arm": arm,
                    "entry": day,
                    "symbol": symbol,
                    "affected": int((trials.effect.abs() > 1e-8).sum()),
                    "wins": int((adjusted > 0).sum()),
                    "ties": int((adjusted == 0).sum()),
                    "losses": int((adjusted < 0).sum()),
                    "mean": adjusted.mean(),
                    "median": adjusted.median(),
                    "effect": original.mean() - adjusted.mean(),
                }
            )
    return pd.DataFrame(rows)
