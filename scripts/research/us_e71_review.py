"""Paired E71 checks and predeclared selection rules."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e70_detection import ID
from scripts.research.us_e70_gagnants import REFERENCES
from scripts.research.us_e71_chart import draw
from scripts.research.us_e71_rebonds import DOC, EXCEPTIONS, FLAG, OUT, cap, prior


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
    np.testing.assert_allclose(decisions.defensive, 1 - decisions.cut * 0.25)
    np.testing.assert_array_equal(decisions.votes, decisions[["B", "C", "D", "E"]].sum(axis=1))
    np.testing.assert_array_equal(decisions.A, decisions.H5 & decisions.H20)
    np.testing.assert_array_equal(decisions.F, (decisions.B | decisions.E) & (decisions.C | decisions.D))
    expected_flag = pd.Series(False, index=decisions.index)
    for arm, flag in FLAG.items():
        expected_flag |= decisions.arm.eq(arm) & decisions[flag] & decisions.cut.gt(0)
    np.testing.assert_array_equal(decisions.override, expected_flag)
    np.testing.assert_allclose(decisions.multiplier, np.where(expected_flag, 1.0, decisions.defensive))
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
    paired = trades[trades.arm.isin(EXCEPTIONS)][[*ids, "arm", *cols]].merge(
        controls, on=ids, how="left", validate="m:1"
    )
    changed = paired[paired.multiplier_C.notna() & paired.multiplier.ne(paired.multiplier_C)].copy()
    changed["pnl_difference"] = changed.pnl - changed.pnl_C
    changed.to_csv(DOC / "changed_buys.csv", index=False)


def attribution(orders, rows):
    # Reconcile paired realized gains with the full book, retaining unmatched positions separately.
    labels = pd.read_csv(DOC / "labels.csv")
    declines = labels[labels.reduced & labels["drop"]].copy()
    declines["trend"] = np.select([declines.prob5.isna(), declines.D], ["missing", "up"], default="down_or_flat")
    declines.groupby(["selection", "bp", "trend"]).agg(
        n=("ret", "size"), mean=("ret", "mean"), losses=("loss", "sum"), large=("large", "sum")
    ).to_csv(DOC / "coverage.csv")
    settled = orders[(orders.period == "continuous") & orders.pnl.notna()].pivot(index=ID, columns="arm", values="pnl")
    labels = labels.set_index(ID, verify_integrity=True).reindex(settled.index)
    np.testing.assert_allclose(labels.pnl, settled.N, equal_nan=True)
    records = []
    for arm in EXCEPTIONS:
        paired = settled[arm].notna() & settled.C.notna()
        delta = settled[arm] - settled.C
        category = np.select(
            [labels.large.eq(True), labels.loss.eq(True), labels.pnl.notna()],
            ["large", "loss", "other"],
            default="unclassified",
        )
        detail = delta[paired].rename("delta").to_frame()
        detail["category"] = pd.Series(category, index=settled.index).loc[paired]
        detail["arm"] = arm
        records.append(detail.reset_index())
    result = pd.concat(records, ignore_index=True)
    result.to_csv(DOC / "paired_trades.csv", index=False)
    keys = ["selection", "bp"]
    total = result.groupby([*keys, "arm", "category"]).delta.sum().unstack(fill_value=0)
    main = rows[rows.period == "continuous"].pivot(index=keys, columns="arm", values="end")
    changes = main[list(EXCEPTIONS)].sub(main.C, axis=0).stack().rename("end_delta")
    total["paired"] = total.sum(axis=1)
    total = total.join(changes)
    total["residual"] = total.end_delta - total.paired
    total.to_csv(DOC / "attribution.csv")


def compare(runs):
    detection = pd.read_csv(DOC / "detection.csv")
    reduced = detection[(detection.focus == "reduced") & (detection.bp == 8)].set_index(["selection", "rule"])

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
        for arm in EXCEPTIONS:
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
                fresh_dd = frame.loc["fresh"].dd
                winter = stress.loc[bp]
                tests = {
                    "dd_limit": r.dd >= main.loc[ref, "dd"] - 0.01,
                    "fresh_dd_limit": fresh_dd[arm] >= fresh_dd[ref] - 0.01,
                    "beats_C": r.end > main.loc[ref, "end"],
                    "fresh_C": fresh[arm] > fresh[ref],
                    "ten_hits": reduced.loc[(selection, FLAG[arm]), "n"] >= 10,
                    "better_mean": reduced.loc[(selection, FLAG[arm]), "mean"]
                    > reduced.loc[(selection, FLAG[arm]), "other_mean"],
                    "lower_loss": reduced.loc[(selection, FLAG[arm]), "loss_rate"]
                    < reduced.loc[(selection, FLAG[arm]), "other_loss_rate"],
                    "better_mean_B29": reduced.loc[("B29", FLAG[arm]), "mean"]
                    > reduced.loc[("B29", FLAG[arm]), "other_mean"],
                    "lower_loss_B29": reduced.loc[("B29", FLAG[arm]), "loss_rate"]
                    < reduced.loc[("B29", FLAG[arm]), "other_loss_rate"],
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
                        "fresh_dd": fresh_dd[arm],
                        "stress_B29": winter[arm],
                        **counts,
                        **tests,
                        "passed": arm == "E71F" and all(tests.values()),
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
    attribution(orders, runs)
    controls = pd.read_csv(prior.DOC / "accounts.csv")
    keys = ["selection", "period", "start", "last", "arm", "bp"]
    metrics = ["end", "dd", "fees", "buys", "factor"]

    def baseline(frame):
        return frame[frame.arm.isin(REFERENCES)].set_index(keys, verify_integrity=True).sort_index()[metrics]

    pd.testing.assert_frame_equal(baseline(runs), baseline(controls), rtol=0, atol=1e-6)
    tests = pd.read_csv(OUT / "sensitivity.csv")
    continuous = runs[(runs.selection == "B5") & (runs.period == "continuous")]
    tests = tests.merge(
        continuous[["arm", "bp", "end"]].rename(columns={"end": "original"}), on=["arm", "bp"], validate="m:1"
    )
    tests["vs_C"] = tests.end - tests.bp.map(continuous[continuous.arm == "C"].set_index("bp").end)
    tests["impact"] = tests.original - tests.end
    if len(tests) != 240 or tests.duplicated(["arm", "bp", "month"]).any():
        raise ValueError("Incomplete sensitivity")
    tests.to_csv(DOC / "sensitivity.csv", index=False)
    draw(runs, DOC / "e71.png")
    parents = json.loads((prior.DOC / "manifest.json").read_bytes())
    files = [
        *(Path(k) for k in parents["sha256"]),
        prior.DOC / "manifest.json",
        OUT / "features.json",
        *OUT.glob("*.csv"),
        *(Path(f) for f in json.loads((OUT / "features.json").read_bytes())),
        *Path("scripts/research").glob("us_e71_*.py"),
        Path("tests/test_us_e71_rebonds.py"),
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
