"""Paired E69 checks and predeclared selection rules."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research import us_e69_events as events
from scripts.research.us_e69_chart import chart
from scripts.research.us_e69_reprise import DOC, HYBRIDS, OUT, REFERENCES, cap, prior


def collect(name):
    result = pd.concat([pd.read_csv(OUT / f"{s}_{name}.csv") for s in (*cap.LISTS, "B29")], ignore_index=True)
    result.to_csv(DOC / (name + ".csv"), index=False)
    return result


def audit(rows, prices, decisions, orders):
    keys = ["selection", "period", "arm", "bp"]
    if prices.positions.max() > 5 or not (decisions.signal < decisions.entry).all():
        raise ValueError("Invalid execution")
    cols = ["signal", "entry", "symbol", "base"]
    for _, frame in decisions.groupby(keys[:2]):
        ref = frame[(frame.arm == "N") & (frame.bp == 8)][cols].reset_index(drop=True)
        for _, z in frame.groupby(["arm", "bp"]):
            pd.testing.assert_frame_equal(ref, z[cols].reset_index(drop=True), check_exact=True)
    np.testing.assert_allclose(decisions.multiplier, 1 - decisions.cut * 0.25)
    expected = prices.groupby(keys).nav.shift(1).fillna(cap.TOTAL)
    earlier = prices.groupby(keys).nav.shift(11)
    first = prices.groupby(keys).cumcount() == 10
    earlier = earlier.mask(first, cap.TOTAL)
    risk = sum((expected <= t * earlier).astype(int) for t in (0.98, 0.95, 0.92))
    np.testing.assert_array_equal(prices.level, risk)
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
        ("confirmed", prices.assign(done=prices.status.eq("confirmed")).groupby(keys).done.sum()),
    ):
        pd.testing.assert_series_equal(checked[name], series, check_names=False, atol=1e-6, rtol=0)
    matched.to_csv(DOC / "buys.csv", index=False)
    closed = orders[orders.pnl.notna()][[*keys, "entry", "symbol", "pnl"]]
    trades = matched.drop(columns="pnl").merge(closed, on=[*keys, "entry", "symbol"], how="left", validate="1:1")
    ids = ["selection", "period", "bp", "entry", "symbol"]
    cols = ["multiplier", "qty", "pnl"]
    controls = trades[trades.arm == "C"][[*ids, *cols]].rename(columns={k: k + "_C" for k in cols})
    paired = trades[trades.arm.isin(HYBRIDS)][[*ids, "arm", *cols]].merge(controls, on=ids, how="left", validate="m:1")
    changed = paired[paired.multiplier_C.notna() & paired.multiplier.ne(paired.multiplier_C)].copy()
    changed["pnl_difference"] = changed.pnl - changed.pnl_C
    changed.to_csv(DOC / "changed_buys.csv", index=False)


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
        for arm in HYBRIDS:
            ref = "C"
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
                    "beats_B": r.end > main.loc["B", "end"],
                    "beats_C": r.end > main.loc["C", "end"],
                    "beats_constant": r.end > r.constant,
                    "fresh_normal": fresh[arm] > fresh["N"],
                    "fresh_C": fresh[arm] > fresh[ref],
                    "fresh_B": fresh[arm] > fresh["B"],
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


def main():
    runs, prices, decisions, orders = map(collect, ["accounts", "equity", "decisions", "orders"])
    audit(runs, prices, decisions, orders)
    result = compare(runs)
    result.to_csv(DOC / "summary.csv", index=False)
    signals = pd.concat(
        [pd.read_csv(OUT / f"{s}_signals.csv").assign(selection=s) for s in (*cap.LISTS, "B29")], ignore_index=True
    )
    signals.to_csv(DOC / "signals.csv", index=False)
    for s in cap.LISTS:
        common = signals.drop(columns="selection")
        pd.testing.assert_frame_equal(
            common[signals.selection == s].reset_index(drop=True),
            common[signals.selection == "B5"].reset_index(drop=True),
        )
    events.report(prices, signals)
    events.winners(orders)
    chart(runs)
    tests = pd.read_csv(OUT / "sensitivity.csv")
    continuous = runs[(runs.selection == "B5") & (runs.period == "continuous")]
    tests = tests.merge(
        continuous[["arm", "bp", "end"]].rename(columns={"end": "original"}), on=["arm", "bp"], validate="m:1"
    )
    tests["vs_C"] = tests.end - tests.bp.map(continuous[continuous.arm == "C"].set_index("bp").end)
    tests["impact"] = tests.original - tests.end
    if len(tests) != 120 or tests.duplicated(["arm", "bp", "month"]).any():
        raise ValueError("Incomplete sensitivity")
    tests.to_csv(DOC / "sensitivity.csv", index=False)
    parents = json.loads((prior.DOC / "manifest.json").read_bytes())
    files = [
        *(Path(k) for k in parents["sha256"]),
        prior.DOC / "manifest.json",
        *Path("scripts/research").glob("us_e69_*.py"),
        Path("tests/test_us_e69_reprise.py"),
        *DOC.glob("*.md"),
        *DOC.glob("*.png"),
        *DOC.glob("*.csv"),
    ]
    checks = {
        "runs": len(runs),
        "modern": int((runs.selection != "B29").sum()),
        "references": int(runs.arm.isin(REFERENCES).sum()),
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
