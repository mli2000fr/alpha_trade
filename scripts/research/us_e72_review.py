"""Paired E72 checks and predeclared selection rules."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e70_detection import ID
from scripts.research.us_e72_chart import draw
from scripts.research.us_e72_replay import DOC, FILES, OUT, PARTIAL, RESTORE, cap, inputs, previous

KEY = ["selection", "period", "arm", "bp"]
REFERENCES = ("N", "C", "E71D")


def collect(name):
    result = pd.concat([pd.read_csv(OUT / f"{s}_{name}.csv") for s in (*cap.LISTS, "B29")], ignore_index=True)
    result.to_csv(DOC / (name + ".csv"), index=False)
    return result


def audit(rows, prices, decisions, orders):
    keys = ["selection", "period", "arm", "bp"]
    if prices.positions.max() > 5 or not (decisions.signal < decisions.entry).all():
        raise ValueError("Invalid execution")
    cols = ["signal", "entry", "symbol", "base", "D"]
    for _, frame in decisions.groupby(keys[:2]):
        ref = frame[(frame.arm == "N") & (frame.bp == 8)][cols].reset_index(drop=True)
        for _, z in frame.groupby(["arm", "bp"]):
            pd.testing.assert_frame_equal(ref, z[cols].reset_index(drop=True), check_exact=True)
    np.testing.assert_allclose(decisions.defensive, 1 - decisions.cut * 0.25)
    expected_flag = decisions.D & decisions.arm.isin(RESTORE) & decisions.cut.gt(0)
    np.testing.assert_array_equal(decisions.override, expected_flag)
    portion = decisions.arm.map(RESTORE).fillna(0).where(expected_flag, 0)
    np.testing.assert_allclose(decisions.multiplier, decisions.defensive + (1 - decisions.defensive) * portion)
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
    checked = (
        rows[rows.period.isin(["continuous", "fresh", "winter"])].set_index(keys, verify_integrity=True).sort_index()
    )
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
    paired = trades[trades.arm.isin(RESTORE)][[*ids, "arm", *cols]].merge(controls, on=ids, how="left", validate="m:1")
    changed = paired[paired.multiplier_C.notna() & paired.multiplier.ne(paired.multiplier_C)].copy()
    changed["pnl_difference"] = changed.pnl - changed.pnl_C
    changed.to_csv(DOC / "changed_buys.csv", index=False)


def attribution(orders, rows):
    # Reconcile paired realized gains with the full book, retaining unmatched positions separately.
    labels = pd.read_csv(previous.DOC / "labels.csv")
    settled = orders[(orders.period == "continuous") & orders.pnl.notna()].pivot(index=ID, columns="arm", values="pnl")
    labels = labels.set_index(ID, verify_integrity=True).reindex(settled.index)
    np.testing.assert_allclose(labels.pnl, settled.N, equal_nan=True)
    records = []
    for arm in RESTORE:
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
    changes = main[list(RESTORE)].sub(main.C, axis=0).stack().rename("end_delta")
    total["paired"] = total.sum(axis=1)
    total = total.join(changes)
    total["residual"] = total.end_delta - total.paired
    total.to_csv(DOC / "attribution.csv")


def controls(runs, prices, decisions, checks):
    def compare(name, frame, keys, metrics, arms=REFERENCES):
        old = pd.read_csv(previous.DOC / (name + ".csv"))

        def indexed(x):
            return x[x.arm.isin(arms)].set_index(keys, verify_integrity=True).sort_index()[metrics]

        pd.testing.assert_frame_equal(indexed(old), indexed(frame), atol=1e-6, rtol=0, check_dtype=False)

    compare("accounts", runs, [*KEY, "start", "last"], ["end", "dd", "fees", "buys", "factor", "stress", "constant"])
    compare("equity", prices[prices.period != "fresh"], [*KEY, "date"], ["nav", "positions", "bought"])
    compare(
        "decisions",
        decisions[decisions.period != "fresh"],
        [*KEY, "entry", "symbol"],
        ["D", "base", "multiplier", "target"],
    )
    compare(
        "concentration", checks[checks.selection == "B5"], ["period", "arm", "bp", "symbol"], ["end", "dd"], ["E71D"]
    )


def concentration(runs, decisions, checks):
    ids = [*KEY, "symbol"]
    expected = decisions[decisions.override][ids].drop_duplicates()
    pd.testing.assert_index_equal(
        expected.set_index(ids).index.sort_values(), checks.set_index(ids, verify_integrity=True).index.sort_values()
    )
    traced = runs[runs.period.isin(["continuous", "fresh", "winter"])].set_index(KEY, verify_integrity=True)
    np.testing.assert_allclose(checks.original, traced.end.reindex(checks.set_index(KEY).index), atol=1e-6, rtol=0)
    ref = traced.xs("C", level="arm").end.rename("reference")
    result = checks.join(ref, on=["selection", "period", "bp"], validate="m:1")
    result["vs_C"] = result.end - result.reference
    result["impact"] = result.original - result.end
    result.to_csv(DOC / "concentration.csv", index=False)
    group = result.sort_values(["vs_C", "symbol"]).groupby(KEY)
    worst = group.agg(
        tested=("symbol", "size"),
        worst_symbol=("symbol", "first"),
        worst_delta=("vs_C", "min"),
        failures=("vs_C", lambda x: (x <= 1e-8).sum()),
    )
    frame = traced.join(ref, on=["selection", "period", "bp"])
    frame["delta"] = frame.end - frame.reference
    frame["dd_delta"] = (
        frame.dd - frame.join(traced.xs("C", level="arm").dd.rename("ref_dd"), on=["selection", "period", "bp"]).ref_dd
    )
    frame = frame.join(worst)
    frame.to_csv(DOC / "resistance.csv")
    return frame.reset_index()


def criteria(frame, starts, summer):
    if (
        set(zip(frame.period, frame.bp, strict=True))
        != {("continuous", 8), ("continuous", 18), ("fresh", 8), ("fresh", 18)}
        or len(frame) != 4
    ):
        raise ValueError("Incomplete paired comparisons")
    return {
        "balances": frame.delta.gt(1e-8).all(),
        "drawdowns": frame.dd_delta.ge(-0.01 - 1e-12).all(),
        "all_symbols": frame.tested.gt(0).all() and frame.worst_delta.gt(1e-8).all(),
        "starts": starts >= 13,
        "summer": summer >= 23,
    }


def compare(runs, resistance):
    rows = []
    for selection in cap.LISTS:
        x = runs[(runs.selection == selection) & (runs.bp == 8)]
        pairs = x.pivot(index=["period", "offset", "start", "last"], columns="arm", values="end")
        if pairs.isna().any().any() or len(pairs) != 147:
            raise ValueError("Missing or duplicated launches")
        for arm in RESTORE:
            counts = {}
            for name, periods, n in (
                ("starts", ["continuous", "offset"], 25),
                ("spring", ["winter_spring"], 75),
                ("summer", ["summer"], 45),
            ):
                part = pairs[pairs.index.get_level_values("period").isin(periods)]
                if len(part) != n:
                    raise ValueError("Unexpected launch count")
                delta = part[arm] - part.C
                counts[name + "_wins"] = int(delta.gt(1e-8).sum())
                counts[name + "_ties"] = int(delta.abs().le(1e-8).sum())
                counts[name + "_median"] = delta.median()
            tests = criteria(
                resistance[(resistance.selection == selection) & (resistance.arm == arm)],
                counts["starts_wins"],
                counts["summer_wins"],
            )
            rows.append(
                {
                    "selection": selection,
                    "arm": arm,
                    **counts,
                    **tests,
                    "eligible": selection == "B5" and arm in PARTIAL and all(tests.values()),
                }
            )
    result = pd.DataFrame(rows)
    result.to_csv(DOC / "summary.csv", index=False)
    return result


def monthly(runs):
    tests = pd.read_csv(OUT / "sensitivity.csv")
    if len(tests) != 80 or tests.duplicated(["arm", "bp", "month"]).any():
        raise ValueError("Incomplete monthly tests")
    x = runs[(runs.selection == "B5") & (runs.period == "continuous")]
    tests = tests.join(x.set_index(["arm", "bp"]).end.rename("original"), on=["arm", "bp"])
    tests["vs_C"] = tests.end - tests.bp.map(x[x.arm == "C"].set_index("bp").end)
    tests["impact"] = tests.original - tests.end
    tests.to_csv(DOC / "sensitivity.csv", index=False)


def main():
    if inputs() != json.loads((OUT / "inputs.json").read_bytes()):
        raise ValueError("Source or protocol changed")
    runs, prices, decisions, orders, checks = map(collect, FILES)
    controls(runs, prices, decisions, checks)
    audit(runs, prices, decisions, orders)
    attribution(orders, runs)
    resistance = concentration(runs, decisions, checks)
    result = compare(runs, resistance)
    monthly(runs)
    draw(resistance, pd.read_csv(DOC / "concentration.csv"), DOC / "e72.png")
    parent = json.loads((previous.DOC / "manifest.json").read_bytes())
    files = [
        *(Path(k) for k in parent["sha256"]),
        previous.DOC / "manifest.json",
        OUT / "inputs.json",
        *OUT.glob("*.csv"),
        *Path("scripts/research").glob("us_e72_*.py"),
        Path("tests/test_us_e72_progression.py"),
        *DOC.glob("*.md"),
        *DOC.glob("*.png"),
        *DOC.glob("*.csv"),
    ]
    counts = {
        "runs": len(runs),
        "controls": int(runs.arm.isin(REFERENCES).sum()),
        "single_symbols": len(checks),
        "eligible": result[result.eligible].arm.tolist(),
    }
    manifest = {
        "batch": parent["batch"],
        "checks": counts,
        "sha256": {f.as_posix(): cap.source.digest(f) for f in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(counts)


if __name__ == "__main__":
    main()
