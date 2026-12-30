"""E68. Shared alert dates for measuring filters independently of path changes."""

import numpy as np
import pandas as pd

from scripts.research.us_e67_events import marks
from scripts.research.us_e68_confirmations import DOC, WAIT, Gate, cap


def delay(rule, levels, streaks, flags, i):
    if i == 0 or levels[i] >= levels[i - 1]:
        raise ValueError("Expected first easing")
    state = Gate(previous=levels[i - 1], cut=levels[i - 1])
    for j in range(i, min(i + WAIT, len(levels))):
        status = state.advance(rule, levels[j], streaks[j], flags[j])
        if status == "confirmed":
            return j - i
        if status in ("expired", "risk"):
            return None
    return None


def study(curves, signals):
    entries = []
    for (selection, bp), x in curves[curves.period == "continuous"].groupby(["selection", "bp"]):
        nav = x.pivot(index="date", columns="arm", values="nav").sort_index()
        ref = x[x.arm == "R"].set_index("date").loc[nav.index]
        if nav.isna().any().any() or list(nav.index[:-1]) != list(ref.signal.iloc[1:]):
            raise ValueError("Wrong signal alignment")
        tape = signals[signals.selection == selection].set_index("signal", verify_integrity=True).loc[ref.signal]
        flags = tape[["market_up", "reliability_up", "majority"]].to_numpy(dtype=bool)
        levels, streaks = ref.level.to_numpy(), ref.streak.to_numpy()
        for i, kind in marks(levels):
            if kind != "ease":
                continue
            for horizon in (5, 10):
                if i + horizon > len(nav):
                    continue
                returns = nav.iloc[i + horizon - 1] / (nav.iloc[i - 1] if i else cap.TOTAL) - 1
                for rule in "IVABCDE":
                    wait = delay(rule, levels, streaks, flags, i)
                    entries.append(
                        {
                            "selection": selection,
                            "bp": bp,
                            "signal": ref.signal.iloc[i],
                            "first": nav.index[i],
                            "last": nav.index[i + horizon - 1],
                            "horizon": horizon,
                            "arm": rule,
                            "rebound": bool(returns["N"] > 0),
                            "confirmed_now": wait == 0,
                            "confirmed": wait is not None,
                            "delay": wait,
                            "normal": returns["N"],
                            "immediate": returns["I"],
                            "ret": returns[rule],
                            "vs_immediate": returns[rule] - returns["I"],
                        }
                    )
    return pd.DataFrame(entries)


def report(curves, signals):
    events = study(curves, signals)
    events.to_csv(DOC / "events.csv", index=False)
    summary = events.groupby(["selection", "bp", "arm", "horizon", "rebound"]).agg(
        n=("signal", "size"),
        immediate_signals=("confirmed_now", "sum"),
        confirmations=("confirmed", "sum"),
        mean_delay=("delay", "mean"),
        normal=("normal", "mean"),
        immediate=("immediate", "mean"),
        ret=("ret", "mean"),
        vs_immediate=("vs_immediate", "mean"),
        wins=("vs_immediate", lambda d: np.count_nonzero(d > 1e-10)),
    )
    summary.to_csv(DOC / "rebounds.csv")
