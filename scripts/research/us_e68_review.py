"""Paired E68 checks and predeclared selection rules."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from modelFactory.oracle.security_continuity import DEFAULT_REGISTRY_PATH
from scripts.research import us_e67_reprise as prior
from scripts.research import us_e68_events as events
from scripts.research.us_e68_chart import chart
from scripts.research.us_e68_confirmations import ARMS, BARS, DOC, OUT, cap, history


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
            if arm not in "ABCDE":
                continue
            ref = "I"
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
                    "beats_R": r.end > main.loc["R", "end"],
                    "beats_V": r.end > main.loc["V", "end"],
                    "beats_constant": r.end > r.constant,
                    "fresh_normal": fresh[arm] > fresh["N"],
                    "fresh_I": fresh[arm] > fresh[ref],
                    "fresh_R": fresh[arm] > fresh["R"],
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
    chart(runs)
    tests = pd.read_csv(OUT / "sensitivity.csv")
    continuous = runs[(runs.selection == "B5") & (runs.period == "continuous")]
    tests = tests.merge(
        continuous[["arm", "bp", "end"]].rename(columns={"end": "original"}), on=["arm", "bp"], validate="m:1"
    )
    tests["vs_immediate"] = tests.end - tests.bp.map(continuous[continuous.arm == "I"].set_index("bp").end)
    tests["impact"] = tests.original - tests.end
    if len(tests) != 100 or tests.duplicated(["arm", "bp", "month"]).any():
        raise ValueError("Incomplete sensitivity")
    tests.to_csv(DOC / "sensitivity.csv", index=False)
    parents = json.loads((prior.DOC / "manifest.json").read_bytes())
    files = [
        *(Path(k) for k in parents["sha256"]),
        prior.DOC / "manifest.json",
        BARS,
        DEFAULT_REGISTRY_PATH.resolve().relative_to(Path.cwd()),
        *(history.old.DATA / (k + ".parquet") for k in ("open", "low", "close")),
        *Path("scripts/research").glob("us_e68_*.py"),
        Path("tests/test_us_e68_confirmations.py"),
        *DOC.glob("*.md"),
        *DOC.glob("*.png"),
        *DOC.glob("*.csv"),
    ]
    checks = {
        "runs": len(runs),
        "modern": int((runs.selection != "B29").sum()),
        "references": int(runs.arm.isin(["N", "R", "I"]).sum()),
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
