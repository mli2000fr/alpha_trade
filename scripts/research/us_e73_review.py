"""Audit E73 and evaluate the frozen C5 protocol against N and E68-C."""

import json
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e73_chart import draw
from scripts.research.us_e73_replay import DOC, FIXED, MAIN, OUT, RESTORE, cap, e72, inputs

KEY = ["period", "bp", "arm"]
SPAN = ["period", "offset", "bp"]
EPS = 1e-8


def gather(name):
    x = pd.concat([pd.read_csv(OUT / f"{arm}_{name}.csv") for arm in RESTORE], ignore_index=True)
    if name != "pairs":
        x.to_csv(DOC / f"{name}.csv", index=False)
    return x


def archive(name):
    data = pd.read_csv(e72.DOC / f"{name}.csv")
    return data[data.selection == "C5"].copy()


def audit(fixed, eq, decisions, orders):
    original = archive("decisions")
    original = original[original.arm.isin(RESTORE)]
    ids = [*KEY, "entry", "symbol"]
    cols = ["signal", "base"]

    def indexed(x):
        return x.set_index(ids, verify_integrity=True).sort_index()

    left, right = indexed(decisions), indexed(original)
    pd.testing.assert_frame_equal(left[cols], right[cols], check_exact=True)
    if not (decisions.signal < decisions.entry).all() or eq.positions.max() > 5:
        raise ValueError("Invalid execution")
    np.testing.assert_array_equal(left.D, right.D & ~left.index.get_level_values("symbol").isin(FIXED))
    np.testing.assert_array_equal(left.override, left.D & left.cut.gt(0))
    amount = left.defensive + (1 - left.defensive) * left.D * left.index.get_level_values("arm").map(RESTORE)
    np.testing.assert_allclose(left.multiplier, amount)
    np.testing.assert_allclose(left.target, left.base * left.multiplier * left.mixed)
    previous = eq.groupby(KEY).nav.shift().fillna(cap.TOTAL)
    earlier = eq.groupby(KEY).nav.shift(11).mask(eq.groupby(KEY).cumcount() == 10, cap.TOTAL)
    np.testing.assert_array_equal(eq.level, sum((previous <= t * earlier).astype(int) for t in (0.98, 0.95, 0.92)))
    buys = orders[orders.reason == "OPEN"].copy()
    buys["entry"] = buys.day
    if not indexed(buys).index.isin(left.index).all():
        raise ValueError("Unexpected purchase")
    main = fixed[fixed.period.isin(MAIN)].set_index(KEY, verify_integrity=True).sort_index()
    for field, values in (
        ("end", eq.groupby(KEY).nav.last()),
        ("buys", buys.groupby(KEY).size()),
        ("overrides", decisions.groupby(KEY).override.sum()),
    ):
        pd.testing.assert_series_equal(main[field], values, check_names=False, atol=1e-6, rtol=0)
    return original


def top_two(singles):
    ordered = singles[singles.impact > 0].sort_values(["impact", "symbol"], ascending=[False, True])
    if len(ordered) < 2 or not ordered.symbol.is_unique:
        raise ValueError("Need two distinct positive contributors")
    return tuple(sorted(ordered.symbol.iloc[:2]))


def references(frame, accounts):
    result = frame.copy()
    for arm in ("N", "C"):
        keys = ["period", "bp"] if "offset" not in result else SPAN
        x = accounts[accounts.arm == arm]
        if "offset" not in result:
            x = x[x.period.isin(MAIN)]
        ref = x.set_index(keys, verify_integrity=True)[["end", "dd"]].add_suffix("_" + arm)
        result = result.join(ref, on=keys, validate="m:1")
        result["vs_" + arm] = result.end - result["end_" + arm]
        result["dd_vs_" + arm] = 100 * (result.dd - result["dd_" + arm])
    if result[["vs_N", "vs_C", "dd_vs_N", "dd_vs_C"]].isna().any().any():
        raise ValueError("Missing controls")
    return result


def analyse_pairs(pairs, signals, accounts, fixed):
    singles = archive("concentration")
    live = accounts[accounts.period.isin(MAIN)].set_index(KEY, verify_integrity=True)
    locked = fixed[fixed.period.isin(MAIN)].set_index(KEY, verify_integrity=True)
    single_groups = singles.groupby(KEY)
    signal_groups = signals.groupby(KEY)
    output = []
    for key, x in pairs.groupby(KEY):
        p = signal_groups.get_group(key)
        single = single_groups.get_group(key)
        eligible = sorted(p[p.D].symbol.unique())
        active = set(p[p.override].symbol)
        idx = x.set_index(["first", "second"], verify_integrity=True).sort_index()
        if list(idx.index) != list(combinations(eligible, 2)) or active != set(single.symbol):
            raise ValueError("Incorrect pair universe")
        np.testing.assert_array_equal(idx.active, [len(active.intersection(pair)) for pair in idx.index])
        top = top_two(single)
        if key[0] == "continuous" and top != FIXED:
            raise ValueError("Inconsistent January pair")
        np.testing.assert_allclose(
            idx.loc[FIXED, ["end", "dd"]].to_numpy(dtype=float),
            locked.loc[key, ["end", "dd"]].to_numpy(dtype=float),
            atol=1e-6,
            rtol=0,
        )
        impacts = single.set_index("symbol").impact.to_dict()
        baseline = live.loc[key]
        x = x.copy()
        x["fixed_pair"] = (x["first"] == FIXED[0]) & (x["second"] == FIXED[1])
        x["top_pair"] = (x["first"] == top[0]) & (x["second"] == top[1])
        x["original"] = baseline.end
        x["impact"] = x.original - x.end
        x["individual_sum"] = x["first"].map(impacts).fillna(0) + x["second"].map(impacts).fillna(0)
        x["interaction"] = x.impact - x.individual_sum
        output.append(x)
    if len(output) != 16:
        raise ValueError("Incomplete double suspensions")
    result = references(pd.concat(output, ignore_index=True), accounts)
    result.to_csv(DOC / "pairs.csv", index=False)
    return result


def scenarios(pairs, accounts):
    records = []
    raw = accounts[accounts.period.isin(MAIN) & accounts.arm.isin(RESTORE)]
    for key, x in pairs.groupby(KEY):
        for name, part in (
            ("fixed", x[x.fixed_pair]),
            ("top", x[x.top_pair]),
            ("worst_end", x.nsmallest(1, "end")),
            ("worst_dd", x.nsmallest(1, "dd")),
        ):
            if len(part) != 1:
                raise ValueError(f"Bad scenario {name} {key}")
            records.append(part.assign(scenario=name))
    result = pd.concat([references(raw, accounts).assign(scenario="original"), *records], ignore_index=True)
    result.to_csv(DOC / "scenarios.csv", index=False)
    rows = []
    for key, x in pairs.groupby(KEY):
        for subset, group in (("all", x), ("both_active", x[x.active == 2])):
            rec = dict(zip(KEY, key, strict=True))
            rec.update(subset=subset, n=len(group))
            for ref in ("C", "N"):
                delta = group["vs_" + ref]
                dd = group["dd_vs_" + ref]
                rec.update(
                    {
                        f"wins_{ref}": int(delta.gt(EPS).sum()),
                        f"safer_{ref}": int(dd.gt(EPS).sum()),
                        f"worst_{ref}": delta.min(),
                        f"min_dd_gain_{ref}": dd.min(),
                    }
                )
            rows.append(rec)
    pd.DataFrame(rows).to_csv(DOC / "counts.csv", index=False)
    return result


def evaluate(main, windows):
    tests = {}
    for ref in ("C", "N"):
        tests["capital_" + ref] = main["vs_" + ref].gt(EPS).all()
        tests["risk_" + ref] = main["dd_vs_" + ref].gt(EPS).all()
        tests["majority_" + ref] = windows["starts_" + ref].gt(12).all() and windows["summer_" + ref].gt(22).all()
        tests["resistant_" + ref] = tests["capital_" + ref] and tests["majority_" + ref]
    tests["eligible"] = tests["resistant_C"] and tests["resistant_N"] and tests["risk_N"]
    return tests


def compare(pairs, accounts, fixed):
    ref = accounts[accounts.arm.isin(RESTORE)]
    paths = references(
        pd.concat([ref.assign(mode="original"), fixed.assign(mode="fixed")], ignore_index=True), accounts
    )
    paths.to_csv(DOC / "accounts.csv", index=False)
    rows = []
    for (arm, mode), x in paths[paths.bp == 8].groupby(["arm", "mode"]):
        row = {"arm": arm, "mode": mode}
        if x.duplicated(SPAN).any() or len(x) != 147:
            raise ValueError("Check repeated starts")
        for label, periods, n in (
            ("starts", ["continuous", "offset"], 25),
            ("spring", ["winter_spring"], 75),
            ("summer", ["summer"], 45),
        ):
            part = x[x.period.isin(periods)]
            if len(part) != n:
                raise ValueError("Unexpected count")
            for ref in ("C", "N"):
                delta = part["vs_" + ref]
                row[label + "_" + ref] = int(delta.gt(EPS).sum())
                row[label + "_ties_" + ref] = int(delta.abs().le(EPS).sum())
                row[label + "_median_" + ref] = delta.median()
        rows.append(row)
    windows = pd.DataFrame(rows)
    windows.to_csv(DOC / "windows.csv", index=False)
    summary = []
    for arm in RESTORE:
        untouched = paths[(paths.arm == arm) & (paths["mode"] == "original") & paths.period.isin(MAIN)]
        data = pd.concat([untouched, pairs[pairs.arm == arm]], ignore_index=True)
        checks = windows[windows.arm == arm]
        if len(untouched) != 4 or set(checks["mode"]) != {"original", "fixed"}:
            raise ValueError("Missing controls")
        summary.append(
            {
                "arm": arm,
                **evaluate(data, checks),
                "min_dd_gain_N": data.dd_vs_N.min(),
                "min_vs_C": data.vs_C.min(),
                "min_vs_N": data.vs_N.min(),
            }
        )
    result = pd.DataFrame(summary)
    result.to_csv(DOC / "summary.csv", index=False)
    return result


def midyear(accounts):
    """Return on the same dates for continuing portfolios and separate cash starts."""
    equity = archive("equity")
    close = equity[(equity.period == "continuous") & (equity.date == "2026-06-17")]
    values = accounts[accounts.period.isin(["reference", "continuous", "fresh"])].pivot(
        index=["arm", "bp"], columns="period", values="end"
    )
    measured = values.join(close.set_index(["arm", "bp"], verify_integrity=True)[["nav", "positions"]])
    np.testing.assert_allclose(measured.nav, measured.reference, atol=1e-6, rtol=0)
    measured["ongoing_return"] = measured.continuous / measured.nav - 1
    measured["fresh_return"] = measured.fresh / cap.TOTAL - 1
    measured.to_csv(DOC / "midyear.csv")


def main():
    if inputs() != json.loads((OUT / "inputs.json").read_bytes()):
        raise ValueError("Changed inputs or protocol")
    fixed, eq, decisions, orders, pairs = map(gather, ["fixed", "equity", "decisions", "orders", "pairs"])
    original = audit(fixed, eq, decisions, orders)
    accounts = archive("accounts")
    accounts.to_csv(DOC / "baseline.csv", index=False)
    midyear(accounts)
    results = analyse_pairs(pairs, original, accounts, fixed)
    detail = scenarios(results, accounts)
    summary = compare(results, accounts, fixed)
    draw(results, detail, DOC / "e73.png")
    parent = json.loads((e72.DOC / "manifest.json").read_bytes())
    files = [
        *(Path(k) for k in parent["sha256"]),
        e72.DOC / "manifest.json",
        OUT / "inputs.json",
        *OUT.glob("*.csv"),
        *Path("scripts/research").glob("us_e73_*.py"),
        Path("tests/test_us_e73_duos.py"),
        *DOC.glob("*.md"),
        *DOC.glob("*.png"),
        *DOC.glob("*.csv"),
    ]
    counts = {
        "double_suspensions": len(results),
        "both_active": int(results.active.eq(2).sum()),
        "fixed": len(fixed),
        "overlap": int(results.fixed_pair.sum()),
        "scenarios": len(detail),
        "eligible": summary[summary.eligible].arm.tolist(),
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
