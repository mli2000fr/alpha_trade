"""Reprice a portfolio after cancelling the cut on one date at a time."""

import pandas as pd

from scripts.research.us_e96_replay import e, old


def reprice(m, raw, requests, accounts, start=20, n=178, arms="BCD"):
    paths = [e.e62.replay.reset(raw[a][start : start + n]) for a in e.SOLO]
    days = [e.merged(x) for x in zip(*paths, strict=True)]
    crossings = set()
    rows = []
    with e.e62.audit_settlement(m, crossings):
        for bp in e.engine.FEES:
            r = requests[(requests.offset == start) & (requests.bp == bp)]
            groups = dict(tuple(r.sort_values("rank").groupby("entry")))
            control = accounts[(accounts.bp == bp) & (accounts.offset == start)].set_index("arm")
            for arm in arms:
                plans = []
                restore = {}
                for j, day in enumerate(days):
                    slate = groups.get(str(day.day))
                    plan = {} if slate is None else dict(zip(slate.symbol, slate[arm], strict=True))
                    plans.append(plan)
                    if slate is not None and (slate[arm] != slate.A).any():
                        restore[j] = dict(zip(slate.symbol, slate.A, strict=True))
                for omit in [None, *restore]:
                    targets = plans.copy()
                    if omit is not None:
                        targets[omit] = restore[omit]
                    data = {k: [] for k in e.engine.FILES}
                    e.engine.simulate(days, targets, arm, bp, "launch", start, data)
                    out = data["accounts"][0]
                    if omit is None:
                        if (
                            abs(out["end"] - control.loc[arm, "end"]) > 1e-6
                            or abs(out["dd"] - control.loc[arm, "dd"]) > 1e-12
                        ):
                            raise ValueError("Mismatched control")
                        continue
                    rows.append(
                        {
                            "bp": bp,
                            "offset": start,
                            "arm": arm,
                            "entry": str(days[omit].day),
                            "end": out["end"],
                            "dd": out["dd"],
                            "gap": out["end"] - control.loc["A", "end"],
                            "dd_gain": out["dd"] - control.loc["A", "dd"],
                            "effect": control.loc[arm, "end"] - out["end"],
                        }
                    )
    if crossings - {("2026-03-03", "ZD")}:
        raise ValueError(crossings)
    return pd.DataFrame(rows)


def rolling(m, raw, requests, horizons):
    """Post-hoc sensitivity of C to the same calendar decision across all launches."""
    control = horizons[horizons.sessions == 40]
    trials = pd.concat([reprice(m, raw, requests, control, start, 40, "C") for start in old.STARTS], ignore_index=True)
    records = []
    for bp, g in control.groupby("bp"):
        end = g.pivot(index="offset", columns="arm", values="end")
        ref = end.C - end.A
        if len(ref) != 139:
            raise ValueError("Incomplete starts")
        for day, rows in trials[trials.bp == bp].groupby("entry"):
            gap = ref.copy()
            changes = rows.set_index("offset", verify_integrity=True).gap
            gap.loc[changes.index] = changes
            records.append(
                {
                    "bp": bp,
                    "entry": day,
                    "restored": len(changes),
                    "wins": int((gap > 0).sum()),
                    "ties": int((gap == 0).sum()),
                    "losses": int((gap < 0).sum()),
                    "mean": gap.mean(),
                    "median": gap.median(),
                    "effect": ref.mean() - gap.mean(),
                }
            )
    return pd.DataFrame(records)
