"""Paired inference, date sensitivity and preregistered checks for E43."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e7_report import bootstrap
from scripts.research.us_e43_deux_tailles import ARMS, DOC, FEES, OUT, e
from scripts.research.us_e43_replay import verify

CONTROLS = ARMS[:2]


def paired_windows(runs):
    index = ["period", "start", "end_date", "bp", "sessions"]
    pivot = runs.pivot(index=index, columns="arm", values=["initial", "end", "ret"])
    if pivot.isna().any().any() or not pivot.initial.nunique(axis=1).eq(1).all():
        raise ValueError("Unpaired starting amounts")
    paired = pivot.ret.copy()
    rows = []
    for arm in CONTROLS:
        diff = pivot.end.E43 - pivot.end[arm]
        paired[f"delta_{arm}"] = diff
        paired[f"points_{arm}"] = 100 * (pivot.ret.E43 - pivot.ret[arm])
        for (window, bp), g in diff.groupby(level=["period", "bp"]):
            if window not in ("q1", "q2", "q4"):
                continue
            wins = (g > 0.01).sum()
            losses = (g < -0.01).sum()
            rows.append(
                [
                    window,
                    bp,
                    arm,
                    len(g),
                    wins,
                    len(g) - wins - losses,
                    losses,
                    paired.loc[g.index, f"points_{arm}"].median(),
                ]
            )
    counts = pd.DataFrame(rows, columns=["period", "bp", "control", "n", "wins", "ties", "losses", "median_points"])
    return paired.reset_index(), counts


def statistics(nav):
    samples = []
    for bp in FEES:
        cols = [f"main_{arm}_{bp}" for arm in ARMS]
        common = nav[cols].dropna(how="all")
        if common.isna().any().any() or len(common) != 940:
            raise ValueError("Incomplete trajectory")
        ret = common.pct_change(fill_method=None).iloc[1:]
        gap = pd.DataFrame({arm: ret[f"main_E43_{bp}"] - ret[f"main_{arm}_{bp}"] for arm in CONTROLS})
        samples.extend(bootstrap(gap, n).assign(bp=bp) for n in (10, 20, 40))
    return pd.concat(samples, ignore_index=True).rename(columns={"arm": "control"})


def decision(runs, counts, tests, restore):
    indexed = runs.loc[runs.period.isin(["main", "early", "winter"])].set_index(
        ["period", "bp", "arm"], verify_integrity=True
    )
    top = restore[restore.group.eq("top5")].set_index(["bp", "control"], verify_integrity=True)
    result = {}
    for bp in FEES:
        for period in ("main", "early"):
            for arm in CONTROLS:
                result[f"{period}_{bp}_{arm}"] = (
                    indexed.at[(period, bp, "E43"), "end"] > indexed.at[(period, bp, arm), "end"]
                )
        for arm in CONTROLS:
            result[f"top5_{bp}_{arm}"] = top.at[(bp, arm), "delta"] > 0
        result[f"risk_{bp}"] = (
            indexed.at[("main", bp, "E43"), "intraday_dd"] >= indexed.at[("main", bp, "B29"), "intraday_dd"]
        )
        result[f"winter_{bp}"] = indexed.at[("winter", bp, "E43"), "ret"] > indexed.at[("winter", bp, "B29"), "ret"]
    result["winners"] = indexed.at[("main", 8, "E43"), "winner_share"] >= 0.95
    for arm in CONTROLS:
        row = counts.query("period=='q4' and bp==8 and control==@arm")
        result[f"majority_{arm}"] = row.wins.item() > row.n.item() / 2
        result[f"bootstrap_{arm}"] = tests.query("block==20 and bp==8 and control==@arm").passed.item()
    return {k: bool(v) for k, v in result.items()}


def carried_orders(orders, first):
    carried = orders.loc[
        orders.period.isin(["main", "continuous"]) & orders.entry.le(first) & orders.day.gt(first) & orders.pnl.notna()
    ]
    return carried.pivot(
        index=["bp", "arm", "symbol", "entry", "day"], columns="period", values=["qty", "pnl"]
    ).sort_index()


def calculate():
    verify()
    runs = pd.read_csv(DOC / "accounts.csv")
    restore = pd.read_csv(DOC / "restored.csv")
    nav = pd.read_csv(OUT / "equity.csv", index_col=0, parse_dates=True)
    for r in runs[runs.period.isin(["main", "early", "continuous"])].itertuples():
        curve = nav[f"{r.period}_{r.arm}_{r.bp}"].dropna()
        assert (
            len(curve) == r.sessions + 1
            and curve.index[0] == pd.Timestamp(r.start)
            and curve.index[-1] == pd.Timestamp(r.end_date)
        )
        np.testing.assert_allclose(
            [r.initial, r.end, r.close_dd], [curve.iloc[0], curve.iloc[-1], (curve / curve.cummax() - 1).min()]
        )
    paired, counts = paired_windows(runs)
    paired.to_csv(DOC / "windows.csv", index=False)
    counts.to_csv(DOC / "stability.csv", index=False)
    tests = statistics(nav)
    tests.to_csv(DOC / "tests.csv", index=False)
    carried = carried_orders(pd.read_csv(OUT / "orders.csv"), runs.loc[runs.period.eq("main"), "start"].iloc[0])
    carried.columns = ["_".join(c) for c in carried]
    carried.to_csv(DOC / "carry.csv")
    return paired, decision(runs, counts, tests, restore)


def main():
    from scripts.research.us_e43_chart import chart

    paired, checks = calculate()
    chart(paired)
    files = [
        *sorted(Path("scripts/research").glob("us_e43_*.py")),
        Path("tests/test_us_e43_deux_tailles.py"),
        DOC / "protocole.md",
        DOC / "e43.png",
        *sorted(DOC.glob("*.csv")),
        *sorted(OUT.glob("*.*")),
    ]
    report = {
        "criteria": checks,
        "historical_pass": all(checks.values()),
        "prospective_validation": False,
        "hashes": {f.as_posix(): e.digest(f) for f in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(checks)


if __name__ == "__main__":
    main()
