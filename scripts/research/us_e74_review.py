"""Audit exposure calibration, holdings and chronological comparators for E74."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e74_chart import draw
from scripts.research.us_e74_replay import DOC, FILES, GRID, OUT, RULES, STARTS, cap, e73, inputs

KEY = ["selection", "bp", "period", "offset"]
JOB = ["selection", "bp"]
EPS = 1e-8


def gather(name):
    x = pd.concat([pd.read_csv(OUT / f"{s}_{bp}_{name}.csv") for s in RULES for bp in (8, 18)], ignore_index=True)
    x.to_csv(DOC / f"{name}.csv", index=False)
    return x


def verify_calibration(history, plans):
    for key, h in history.groupby(JOB):
        if len(h) != 198 or not h.date.is_monotonic_increasing or not h.date.is_unique or h.bars.min() <= 0:
            raise ValueError("Invalid history")
        hist = h.set_index("date")
        for p in plans[(plans.selection == key[0]) & (plans.bp == key[1])].itertuples():
            prior = hist[hist.index < p.effective]
            if p.arm == "R":
                prior = prior.tail(60)
            if (prior.index[0], prior.index[-1], len(prior)) != (p.since, p.until, p.sessions):
                raise ValueError("Incorrect calibration interval")
            ratios = prior[[str(k) for k in GRID]].sum() / prior.bars.sum()
            target = prior.D.sum() / prior.bars.sum()
            closest = ratios.sub(target).abs().idxmin()
            np.testing.assert_allclose(
                [p.target, p.achieved, p.factor], [target, ratios[closest], int(closest) / 100], atol=1e-10, rtol=0
            )


def audit(accounts, history, calibration, daily, proposals, orders, rotations, grid, holdings):
    verify_calibration(history, calibration)
    if len(accounts) != 4 * (3 + 6 + 5 + len(STARTS) * 5) or accounts.duplicated([*KEY, "arm"]).any():
        raise ValueError("Missing or repeated replay")
    if daily.positions.max() > 5 or not (proposals.signal < proposals.entry).all():
        raise ValueError("Invalid execution")
    if not accounts.groupby(KEY).initial.nunique().eq(1).all():
        raise ValueError("Unequal starting capital")
    np.testing.assert_allclose(accounts.ret, accounts.end / accounts.initial - 1)
    np.testing.assert_allclose(proposals.target, proposals.base * proposals.multiplier * proposals.mixed)
    ids = [*KEY, "arm", "entry", "symbol"]
    buys = orders[orders.reason == "OPEN"].copy()
    buys["entry"] = buys.day
    if (
        not buys.set_index(ids, verify_integrity=True)
        .index.isin(proposals.set_index(ids, verify_integrity=True).index)
        .all()
    ):
        raise ValueError("Extra purchases")
    selected = accounts[accounts.period.isin(["ongoing", "fresh"]) & accounts.arm.ne("posthoc")]
    paired = selected.set_index([*KEY, "arm"]).sort_index()
    groups = daily.groupby([*KEY, "arm"])
    for metric, observed in (
        ("end", groups.nav.last()),
        ("dd", groups.dd.min()),
        ("buys", buys.groupby([*KEY, "arm"]).size()),
        ("exposure", groups.gross_ratio_sum.sum() / groups.bars.sum()),
    ):
        pd.testing.assert_series_equal(paired[metric], observed, check_names=False, atol=1e-6, rtol=0)
    if not groups.size().eq(84).all():
        raise ValueError("Incomplete path")
    archive = pd.read_csv(e73.e72.DOC / "equity.csv")
    for (s, bp), x in accounts.groupby(JOB):
        ref = archive[
            (archive.selection == s) & (archive.bp == bp) & (archive.period == "continuous") & (archive.arm == RULES[s])
        ]
        initial = ref[ref.date == "2026-06-17"].iloc[0]
        np.testing.assert_allclose(x[x.period == "ongoing"].initial, initial.nav, atol=1e-6, rtol=0)
        if len(holdings[(holdings.selection == s) & (holdings.bp == bp)]) != initial.positions:
            raise ValueError("Lost opening positions")
        for period in ("ongoing", "fresh"):
            p = proposals[(proposals.selection == s) & (proposals.bp == bp) & (proposals.period == period)]
            plans = calibration[(calibration.selection == s) & (calibration.bp == bp) & (calibration.period == period)]
            cols = ["signal", "entry", "symbol", "base"]
            for arm, part in p.groupby("arm"):
                pd.testing.assert_frame_equal(
                    part[cols].reset_index(drop=True), p[p.arm == "D"][cols].reset_index(drop=True)
                )
                if arm in ("H", "R"):
                    coeff = plans[plans.arm == arm].set_index("effective").factor
                    np.testing.assert_allclose(part.multiplier, coeff.reindex(part.entry, method="ffill"))
                if arm in ("N", "F90"):
                    np.testing.assert_allclose(part.multiplier, 1 if arm == "N" else 0.9)
            if period == "ongoing":
                shifts = rotations[(rotations.selection == s) & (rotations.bp == bp)]
                if sorted(shifts["shift"]) != list(range(1, len(p[p.arm == "D"]))):
                    raise ValueError("Missing rotations")
        fixed = grid[(grid.selection == s) & (grid.bp == bp)].sort_values("percent")
        if list(fixed.percent) != list(GRID):
            raise ValueError("Missing constant controls")
        continued = x[x.period == "ongoing"].set_index("arm", verify_integrity=True)
        closest = fixed.loc[(fixed.exposure - continued.loc["D", "exposure"]).abs().idxmin()]
        for field in ("percent", "end", "dd", "exposure"):
            np.testing.assert_allclose(closest[field], continued.loc["posthoc", field], atol=1e-8, rtol=0)
        if set(x[x.period == "window"].offset) != set(STARTS):
            raise ValueError("Different window grid")
        observed = daily[(daily.selection == s) & (daily.bp == bp) & (daily.period == "ongoing") & (daily.arm == "D")]
        pd.testing.assert_series_equal(
            observed.set_index("date").nav, ref[ref.date > "2026-06-17"].set_index("date").nav, atol=1e-6, rtol=0
        )


def contrasts(accounts):
    d = accounts[accounts.arm == "D"].set_index(KEY, verify_integrity=True)
    cols = ["ret", "dd", "end", "exposure"]
    joined = accounts[accounts.arm != "D"].join(d[cols].add_suffix("_D"), on=KEY, validate="m:1")
    for field in cols:
        joined["delta_" + field] = (joined[field + "_D"] - joined[field]) * (1 if field == "end" else 100)
    joined.to_csv(DOC / "comparisons.csv", index=False)
    return joined


def passed(part, windows):
    if (
        set(part.arm) != {"H", "R", "posthoc"}
        or len(part) != 3
        or len(windows) != 30
        or set(windows.arm) != {"H", "R"}
        or not windows.groupby("arm").size().eq(15).all()
    ):
        raise ValueError("Incomplete criteria")
    return {
        "balances": part.delta_end.gt(EPS).all(),
        "risk": part.delta_dd.ge(-1 - 1e-9).all(),
        "matched": part[part.arm == "posthoc"].delta_exposure.abs().le(1 + 1e-9).all(),
        "majority": windows.delta_end.gt(EPS).groupby(windows.arm).sum().ge(8).all(),
    }


def evaluate(comparisons, rotations):
    rows = []
    for (s, bp), part in comparisons.groupby(JOB):
        wins = part[(part.period == "window") & part.arm.isin(["H", "R"])]
        main = part[(part.period == "ongoing") & part.arm.isin(["H", "R", "posthoc"])]
        tests = passed(main, wins)
        rows.append({"selection": s, "bp": bp, **tests, "passed": all(tests.values())})
    result = pd.DataFrame(rows)
    result["eligible"] = result.groupby("selection").passed.transform("all")
    result.to_csv(DOC / "summary.csv", index=False)
    windows = comparisons[comparisons.period == "window"]
    windows.groupby([*JOB, "arm"]).agg(
        n=("delta_end", "size"),
        wins=("delta_end", lambda x: x.gt(EPS).sum()),
        ties=("delta_end", lambda x: x.abs().le(EPS).sum()),
        median_points=("delta_ret", "median"),
        safer=("delta_dd", lambda x: x.gt(EPS).sum()),
    ).to_csv(DOC / "windows.csv")
    ref = comparisons[(comparisons.arm == "N") & (comparisons.period == "ongoing")].set_index(JOB)
    shifts = rotations.join(ref[["end_D", "exposure_D", "dd_D"]], on=JOB, validate="m:1")
    shifts["close"] = shifts.exposure.sub(shifts.exposure_D).abs().le(0.01 + 1e-10)
    shifts["advantage"] = shifts.end_D - shifts.end
    shifts["risk_gain"] = 100 * (shifts.dd_D - shifts.dd)
    shifts.to_csv(DOC / "timing.csv", index=False)
    shifts[shifts.close].groupby(JOB).agg(
        n=("end", "size"),
        wins=("advantage", lambda x: x.gt(EPS).sum()),
        median=("advantage", "median"),
        safer=("risk_gain", lambda x: x.gt(EPS).sum()),
    ).to_csv(DOC / "timing_summary.csv")
    return result


def path_diagnostic(daily, accounts, grid):
    p = daily[daily.period == "ongoing"].pivot(index=[*JOB, "date"], columns="arm", values="nav").sort_index()
    p["gap"] = p.D - p.F90
    p["change"] = p.groupby(level=JOB).gap.diff().fillna(p.gap)
    np.testing.assert_allclose(p.groupby(level=JOB).change.sum(), p.groupby(level=JOB).gap.last())
    p = p.reset_index()
    p.to_csv(DOC / "daily_gap.csv", index=False)
    draw(p[p.bp == 8], DOC / "e74.png")
    d = accounts[(accounts.period == "ongoing") & (accounts.arm == "D")].set_index(JOB)
    controls = grid.join(d[["end", "exposure"]].add_suffix("_D"), on=JOB, validate="m:1")
    controls["advantage"] = controls.end_D - controls.end
    controls["gap_points"] = 100 * (controls.exposure_D - controls.exposure)
    controls[controls.gap_points.abs() <= 1 + 1e-9].to_csv(DOC / "nearby.csv", index=False)


def main():
    if inputs() != json.loads((OUT / "inputs.json").read_bytes()):
        raise ValueError("Changed inputs or protocol")
    data = {name: gather(name) for name in FILES}
    audit(**data)
    result = evaluate(contrasts(data["accounts"]), data["rotations"])
    path_diagnostic(data["daily"], data["accounts"], data["grid"])
    parent = json.loads((e73.DOC / "manifest.json").read_bytes())
    files = [
        *(Path(k) for k in parent["sha256"]),
        e73.DOC / "manifest.json",
        OUT / "inputs.json",
        *OUT.glob("*.csv"),
        *Path("scripts/research").glob("us_e74_*.py"),
        Path("tests/test_us_e74_exposition.py"),
        *DOC.glob("*.md"),
        *DOC.glob("*.png"),
        *DOC.glob("*.csv"),
    ]
    counts = {name: len(df) for name, df in data.items()}
    counts["eligible"] = result.loc[result.eligible, "selection"].unique().tolist()
    manifest = {
        "batch": parent["batch"],
        "checks": counts,
        "sha256": {f.as_posix(): cap.source.digest(f) for f in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(counts)


if __name__ == "__main__":
    main()
