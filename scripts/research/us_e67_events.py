"""Paired event study. Every rule sees the same dates selected by E66."""

import numpy as np
import pandas as pd

from scripts.research.us_e67_reprise import DOC, cap


def marks(levels):
    previous = 0
    waiting = False
    for i, level in enumerate(levels):
        if previous == 0 and level > 0:
            yield i, "onset"
            waiting = True
        if waiting and level < previous:
            yield i, "ease"
            waiting = False
        previous = level


def study(curves):
    events = []
    for (selection, bp), frame in curves[curves.period == "continuous"].groupby(["selection", "bp"]):
        nav = frame.pivot(index="date", columns="arm", values="nav").sort_index()
        start = frame[frame.arm == "N"].set_index("date").loc[nav.index, "signal"]
        if nav.isna().any().any() or list(start.iloc[1:]) != list(nav.index[:-1]):
            raise ValueError("Incomplete event calendar")
        for risk in "ED":
            ref = risk + "R"
            levels = frame[frame.arm == ref].set_index("date").loc[nav.index, "level"]
            for i, kind in marks(levels):
                before = nav.iloc[i - 1] if i else cap.TOTAL
                for horizon in (5, 10):
                    if i + horizon > len(nav):
                        continue
                    change = nav.iloc[i + horizon - 1] / before - 1
                    for rule in "RABC":
                        arm = risk + rule
                        events.append(
                            {
                                "selection": selection,
                                "bp": bp,
                                "risk": risk,
                                "signal": start.iloc[i],
                                "start": nav.index[i],
                                "last": nav.index[i + horizon - 1],
                                "kind": kind,
                                "horizon": horizon,
                                "arm": arm,
                                "normal": change.N,
                                "reference": change[ref],
                                "ret": change[arm],
                                "rebound": bool(change.N > 0),
                                "vs_normal": change[arm] - change.N,
                                "vs_reference": change[arm] - change[ref],
                            }
                        )
    return pd.DataFrame(events)


def report(curves):
    events = study(curves)
    events.to_csv(DOC / "events.csv", index=False)
    keys = ["selection", "risk", "bp", "kind", "horizon", "rebound", "arm"]
    summary = events.groupby(keys).agg(
        n=("signal", "size"),
        normal=("normal", "mean"),
        reference=("reference", "mean"),
        ret=("ret", "mean"),
        vs_normal=("vs_normal", "mean"),
        vs_reference=("vs_reference", "mean"),
        median_vs_reference=("vs_reference", "median"),
        wins=("vs_reference", lambda x: np.count_nonzero(x > 1e-10)),
    )
    summary.to_csv(DOC / "rebounds.csv")
