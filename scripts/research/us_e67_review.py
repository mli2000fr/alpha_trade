"""Paired E67 checks and predeclared selection rules."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from scripts.research import us_e67_events as events
from scripts.research.us_e67_reprise import ARMS, CANDIDATES, DOC, OUT, base, cap


def collect(name):
    result = pd.concat([pd.read_csv(OUT / f"{s}_{name}.csv") for s in (*cap.LISTS, "B29")], ignore_index=True)
    result.to_csv(DOC / (name + ".csv"), index=False)
    return result


def audit(rows, prices, decisions, orders):
    keys = ["selection", "period", "arm", "bp"]
    if prices.positions.max() > 5 or not (decisions.signal < decisions.entry).all():
        raise ValueError("Invalid execution")
    cols = ["signal", "entry", "symbol", "base", "oracle_gain", "prob_gain"]
    for _, frame in decisions.groupby(keys[:2]):
        ref = frame[(frame.arm == "N") & (frame.bp == 8)][cols].reset_index(drop=True)
        for _, z in frame.groupby(["arm", "bp"]):
            pd.testing.assert_frame_equal(ref, z[cols].reset_index(drop=True), check_exact=True)
    expected = (
        decisions.arm.str.endswith("C")
        & decisions.cut.gt(0)
        & decisions.oracle_gain.gt(1e-12)
        & decisions.prob_gain.gt(1e-12)
    )
    if not expected.equals(decisions.override):
        raise ValueError("Invalid anticipation")
    np.testing.assert_allclose(decisions.base * decisions.multiplier * decisions.mixed, decisions.target)
    buys = orders[orders.reason == "OPEN"].copy()
    buys["entry"] = buys.day
    matched = buys.merge(decisions, on=[*keys, "entry", "symbol"], how="left", validate="1:1")
    if matched.target.isna().any():
        raise ValueError("Replacement trade")
    checked = rows[rows.period.isin(["continuous", "winter"])].set_index(keys, verify_integrity=True).sort_index()
    for name, series in (
        ("buys", buys.groupby(keys).size()),
        ("end", prices.groupby(keys).nav.last()),
        ("proposed", decisions.groupby(keys).size()),
        ("overrides", decisions.groupby(keys).override.sum()),
    ):
        pd.testing.assert_series_equal(checked[name], series, check_names=False, atol=1e-6, rtol=0)
    matched.to_csv(DOC / "buys.csv", index=False)


def compare(runs):
    rows = []
    stress = (
        runs[(runs.selection == "B29") & (runs.period == "continuous")]
        .set_index(["bp", "arm"], verify_integrity=True)
        .stress
    )
    for selection, x in runs[runs.selection != "B29"].groupby("selection"):
        pairs = x[x.bp == 8].pivot(index=["period", "offset", "start", "last"], columns="arm", values=["dd", "end"])
        if pairs.isna().any().any() or len(pairs) != 147:
            raise ValueError("Unpaired launches")
        for arm in ARMS:
            if arm[-1] not in "ABC":
                continue
            ref = arm[0] + "R"
            counts = {}
            for name, periods, n in (
                ("starts", ["continuous", "offset"], 25),
                ("spring", ["winter_spring"], 75),
                ("summer", ["summer"], 45),
            ):
                part = pairs[pairs.index.get_level_values("period").isin(periods)]
                if len(part) != n:
                    raise ValueError("Unexpected window count")
                delta = part.end[arm] - part.end[ref]
                counts[name + "_wins"] = int((delta > 1e-8).sum())
                counts[name + "_equal"] = int((delta.abs() <= 1e-8).sum())
                counts[name + "_median"] = delta.median()
                counts[name + "_dd"] = int((part.dd[arm] > part.dd.N + 1e-10).sum())
            for bp in (8, 18):
                frame = x[(x.bp == bp) & x.period.isin(["continuous", "fresh"])].set_index(
                    ["period", "arm"], verify_integrity=True
                )
                main = frame.loc["continuous"]
                r = main.loc[arm]
                fresh = frame.loc["fresh"].end
                winter = stress.loc[bp]
                tests = {
                    "better_dd": r.dd > main.loc["N", "dd"],
                    "gain_kept": r.end - cap.TOTAL >= 0.75 * (main.loc["N", "end"] - cap.TOTAL),
                    "beats_ref": r.end > main.loc[ref, "end"],
                    "beats_constant": r.end > r.constant,
                    "fresh_normal": fresh[arm] > fresh["N"],
                    "fresh_ref": fresh[arm] > fresh[ref],
                    "better_winter": winter[arm] > winter["N"],
                    "majority_starts": counts["starts_wins"] >= 13,
                    "majority_summer": counts["summer_wins"] >= 23,
                }
                rows.append(
                    {
                        "selection": selection,
                        "arm": arm,
                        "bp": bp,
                        "end": r.end,
                        "dd": r.dd,
                        "constant": r.constant,
                        "fresh": fresh[arm],
                        "winter_B29": winter[arm],
                        **counts,
                        **tests,
                        "passed": all(tests.values()),
                    }
                )
    result = pd.DataFrame(rows)
    result["eligible"] = result.groupby(["selection", "arm"]).passed.transform("all")
    return result


def chart(prices, runs):
    navy, green, red = "#18354e", "#087c74", "#bc432f"
    fig = Figure(figsize=(12, 5.1), dpi=135)
    ax, bx = fig.subplots(1, 2, sharey=True)
    fig.subplots_adjust(left=0.075, right=0.965, top=0.72, bottom=0.22, wspace=0.10)
    fig.text(
        0.037, 0.90, "E67   |   La reprise immédiate face à la règle E66-E", fontsize=18, weight="bold", color=navy
    )
    fig.text(
        0.037,
        0.83,
        "Écart de capital en dollars   •   Liste B5, 2026   •   100 000 $ au départ   •   Frais de 0,08 % par côté",
        color="#405b71",
        fontsize=11,
    )
    daily = prices[(prices.selection == "B5") & (prices.bp == 8)].pivot(index="date", columns="arm", values="nav")
    delta = daily.EA - daily.ER
    dates = pd.to_datetime(delta.index)
    ax.plot(dates, delta, color=navy, lw=1.6)
    for sign, color in [(1, green), (-1, red)]:
        ax.fill_between(dates, 0, delta, where=(sign * delta >= 0), color=color, alpha=0.27, interpolate=True)
    ax.set_xticks(
        pd.to_datetime(["2026-01-05", "2026-04-01", "2026-07-01", "2026-09-01", "2026-10-16"]),
        ["5 janv.", "1 avr.", "1 juil.", "1 sept.", "16 oct."],
    )
    ax.set_title(
        f"Compte continu   ·   {delta.iloc[-1]:+,.0f} $ à l’arrivée".replace(",", " "),
        loc="left",
        color=navy,
        weight="bold",
        size=12,
        pad=12,
    )
    arr = runs[(runs.selection == "B5") & (runs.period == "summer")].pivot(index="start", columns="arm", values="end")
    diff = arr.EA - arr.ER
    bx.bar(np.arange(len(arr)), diff, color=np.where(diff > 0, green, red), width=0.82)
    equal = np.flatnonzero(diff.abs().to_numpy() <= 1e-8)
    bx.scatter(equal, np.zeros(len(equal)), c="#98aab6", s=13, zorder=3)
    bx.set_xticks([0, 14, 29, 44], ["18 juin", "10 juil.", "31 juil.", "21 août"])
    bx.set_title(
        f"45 départs   ·   {(diff > 1e-8).sum()} avances, {len(equal)} égalités, {(diff < -1e-8).sum()} retards",
        loc="left",
        color=navy,
        weight="bold",
        size=12,
        pad=12,
    )
    ax.set_xlabel("Date de clôture")
    bx.set_xlabel("Début de chaque période de 40 séances")
    for a in (ax, bx):
        a.set_axisbelow(True)
        a.grid(axis="y", color="#e2e8ee", lw=0.8)
        a.axhline(0, color="#889aaa", lw=0.8, zorder=1)
        a.tick_params(length=0, pad=5, colors="#42586b")
        a.spines[:].set_visible(False)
        a.margins(x=0.025)
        a.xaxis.label.set_color(navy)
        a.xaxis.labelpad = 9
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:,.0f}".replace(",", " ")))
    fig.text(
        0.038,
        0.035,
        "Au-dessus de zéro, le retour immédiat à 100 % termine devant E66-E. Les périodes de 40 séances se chevauchent.",
        color="#405b71",
        size=10,
    )
    fig.savefig(DOC / "e67.png")


def main():
    runs, prices, decisions, orders = map(collect, ["accounts", "equity", "decisions", "orders"])
    audit(runs, prices, decisions, orders)
    result = compare(runs)
    result.to_csv(DOC / "summary.csv", index=False)
    events.report(prices)
    chart(prices, runs)
    parents = json.loads((base.DOC / "manifest.json").read_bytes())
    files = [
        *(Path(k) for k in parents["sha256"]),
        base.DOC / "manifest.json",
        CANDIDATES,
        *Path("scripts/research").glob("us_e67_*.py"),
        Path("tests/test_us_e67_reprise.py"),
        *DOC.glob("*.md"),
        *DOC.glob("*.png"),
        *DOC.glob("*.csv"),
    ]
    checks = {
        "runs": len(runs),
        "modern": int((runs.selection != "B29").sum()),
        "references": int(runs.arm.isin(["N", "ER", "DR"]).sum()),
        "eligible_B5": result.loc[result.eligible & (result.selection == "B5"), "arm"].unique().tolist(),
    }
    manifest = {
        "batch": parents["batch"],
        "checks": checks,
        "sha256": {f.as_posix(): cap.source.digest(f) for f in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(checks)


if __name__ == "__main__":
    main()
