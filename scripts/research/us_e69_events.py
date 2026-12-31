"""E69. Distinguish simultaneous votes, partial recovery and no signal on common dates."""

import numpy as np
import pandas as pd

from scripts.research.us_e67_events import marks
from scripts.research.us_e68_events import delay
from scripts.research.us_e69_reprise import DOC, HYBRIDS, WAIT, Hybrid, cap, prior


def classify(rule, levels, streaks, flags, i):
    if rule in ("B", "C"):
        lag = delay(rule, levels, streaks, [(t["A"], False, False) for t in flags], i)
        return ("full", lag) if lag is not None else ("none", None)
    if i == 0 or levels[i] >= levels[i - 1]:
        raise ValueError("Expected first easing")
    state = Hybrid(previous=levels[i - 1], defense=levels[i - 1])
    first = None
    for j in range(i, min(i + WAIT, len(levels))):
        status, _ = state.advance(rule, levels[j], streaks[j], flags[j])
        if status == "confirmed":
            return "full", j - i
        if status.startswith("partial") and first is None:
            first = j - i
        if status == "risk" or status.endswith("expired"):
            break
    return ("partial", first) if first is not None else ("none", None)


def study(curves, signals):
    entries = []
    for (selection, bp), x in curves[curves.period == "continuous"].groupby(["selection", "bp"]):
        nav = x.pivot(index="date", columns="arm", values="nav").sort_index()
        ref = x[x.arm == "R"].set_index("date").loc[nav.index]
        if nav.isna().any().any() or list(nav.index[:-1]) != list(ref.signal.iloc[1:]):
            raise ValueError("Wrong signal alignment")
        tape = signals[signals.selection == selection].set_index("signal", verify_integrity=True).loc[ref.signal]
        flags = tape[list(HYBRIDS)].to_dict("records")
        levels, streaks = ref.level.to_numpy(), ref.streak.to_numpy()
        for i, kind in marks(levels):
            if kind != "ease":
                continue
            for horizon in (5, 10):
                if i + horizon > len(nav):
                    continue
                returns = nav.iloc[i + horizon - 1] / (nav.iloc[i - 1] if i else cap.TOTAL) - 1
                for rule in ("B", "C", *HYBRIDS):
                    category, wait = classify(rule, levels, streaks, flags, i)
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
                            "stage": category,
                            "full": category == "full",
                            "partial": category == "partial",
                            "none": category == "none",
                            "delay": wait,
                            "normal": returns["N"],
                            "baseline": returns["C"],
                            "ret": returns[rule],
                            "vs_C": returns[rule] - returns["C"],
                        }
                    )
    return pd.DataFrame(entries)


def report(curves, signals):
    events = study(curves, signals)
    ref = pd.read_csv(prior.DOC / "events.csv")
    keys = ["selection", "bp", "signal", "horizon", "arm"]
    a = ref[ref.arm.isin(["B", "C"])].set_index(keys).sort_index()
    b = events[events.arm.isin(["B", "C"])].set_index(keys).sort_index()
    pd.testing.assert_index_equal(a.index, b.index)
    np.testing.assert_array_equal(a.confirmed, b.full)
    np.testing.assert_allclose(a.ret, b.ret, atol=1e-10, rtol=0)
    events.to_csv(DOC / "events.csv", index=False)
    summary = events.groupby(["selection", "bp", "arm", "horizon", "rebound"]).agg(
        n=("signal", "size"),
        full=("full", "sum"),
        partial=("partial", "sum"),
        none=("none", "sum"),
        normal=("normal", "mean"),
        baseline=("baseline", "mean"),
        ret=("ret", "mean"),
        vs_C=("vs_C", "mean"),
    )
    summary.to_csv(DOC / "rebounds.csv")


def winners(orders):
    closed = orders[(orders.period == "continuous") & orders.pnl.notna()].copy()
    ids = ["selection", "bp", "entry", "symbol"]
    if closed.duplicated([*ids, "arm"]).any():
        raise ValueError("Duplicate settlement")
    closed["initial"] = closed.initial_qty.fillna(closed.qty) * closed.entry_price
    cohort = closed[(closed.arm == "N") & (closed.pnl >= 0.15 * closed.initial)]
    arms = orders[["arm"]].drop_duplicates()
    detail = (
        cohort[ids]
        .merge(arms, how="cross")
        .merge(closed[[*ids, "arm", "day", "initial", "pnl"]], on=[*ids, "arm"], validate="1:1", how="left")
    )
    detail.to_csv(DOC / "winning_trades.csv", index=False)
    summary = detail.groupby(["selection", "bp", "arm"]).agg(
        total=("symbol", "size"), matched=("pnl", "count"), pnl=("pnl", "sum"), capital=("initial", "sum")
    )
    summary.to_csv(DOC / "winners.csv")
