"""Audit E75 and separate month-end differences from later portfolio effects."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.research.us_e75_chart import draw
from scripts.research.us_e75_replay import DOC, FILES, FIXED, OUT, RULES, cap, e74, inputs

KEY = ["selection", "bp", "period"]
ARM = [*KEY, "control", "month"]


def passed(gain, dd_points):
    return gain > 1e-8 and dd_points >= -1 - 1e-8


def gather(name):
    df = pd.concat([pd.read_csv(OUT / f"{s}_{bp}_{name}.csv") for s in RULES for bp in (8, 18)], ignore_index=True)
    df.to_csv(DOC / f"{name}.csv", index=False)
    return df


def audit(accounts, daily, proposals):
    if (
        len(accounts) != 196
        or accounts.duplicated(ARM).any()
        or not accounts.groupby(KEY).initial.nunique().eq(1).all()
    ):
        raise ValueError("Invalid account grid")
    if daily.duplicated(ARM + ["date"]).any() or not daily.positions.between(0, 5).all():
        raise ValueError("Invalid settlements")
    if proposals.duplicated(ARM + ["entry", "symbol"]).any() or not (proposals.signal < proposals.entry).all():
        raise ValueError("Repeated proposal or lookahead")
    np.testing.assert_allclose(accounts.ret, accounts.end / accounts.initial - 1)
    np.testing.assert_allclose(proposals.target, proposals.base * proposals.factor * proposals.mixed)
    paths = {k: v.reset_index(drop=True) for k, v in daily.groupby(ARM)}
    for row in accounts.itertuples():
        selection, bp, period = row.selection, row.bp, row.period
        path = paths[selection, bp, period, row.control, row.month]
        origin = paths[selection, bp, "whole", "D", "all"]
        dates = origin.date.iloc[114:] if period != "whole" else origin.date
        if len(origin) != 198 or not dates.is_monotonic_increasing or list(path.date) != list(dates):
            raise ValueError("Dates differ")
        np.testing.assert_allclose([row.end, row.dd], [path.nav.iloc[-1], path.dd.min()])
        prefix = origin.nav.iloc[103:114].tolist() if period == "ongoing" else [100000.0]
        np.testing.assert_allclose(row.initial, prefix[-1])
        nav = pd.Series(prefix + path.nav.tolist())
        level = sum(nav.le(nav.shift(10) * threshold).astype(int) for threshold in (0.98, 0.95, 0.92))
        np.testing.assert_array_equal(level.tail(len(path)), path.level)
        if period == "ongoing" and row.control == "D":
            np.testing.assert_allclose(path.nav, origin.nav.iloc[114:])
    # All proposals use the risk state at the previous close, including 17 June.
    cuts = daily.copy()
    cuts["prior"] = cuts.groupby(ARM).cut_next.shift()
    for (s, bp), group in cuts.groupby(["selection", "bp"]):
        initial = paths[s, bp, "whole", "D", "all"].cut_next.iloc[113]
        cuts.loc[group.index, "prior"] = group.prior.fillna(group.period.eq("ongoing").astype(int) * initial)
    linked = proposals.merge(
        cuts.rename(columns={"date": "entry"})[ARM + ["entry", "prior"]], on=ARM + ["entry"], how="left", validate="m:1"
    )
    np.testing.assert_array_equal(linked.cut, linked.prior)
    fixed = linked.control.ne("D") & (linked.month.eq("all") | linked.entry.str[:7].eq(linked.month))
    factor = np.where(linked.selection.eq("C5") & linked.D, 1, 1 - linked.cut * 0.25)
    np.testing.assert_allclose(linked.factor, np.where(fixed, linked.control.map(FIXED), factor))


def evaluate(accounts, daily, proposals):
    paths = {k: v.set_index("date") for k, v in daily.groupby(ARM)}
    plans = {k: v.reset_index(drop=True) for k, v in proposals.groupby(ARM)}
    rows, summary = [], []
    for key, group in accounts.groupby(KEY):
        grid = group.set_index(["control", "month"])
        original = grid.loc[("D", "all")]
        d = paths[(*key, "D", "all")]
        p = plans[(*key, "D", "all")]
        months = sorted(set(d.index.str[:7]))
        info = dict(zip(KEY, key, strict=True))
        for control in FIXED:
            fixed = grid.loc[(control, "all")]
            gain = original.end - fixed.end
            dd = 100 * (original.dd - fixed.dd)
            cases = []
            for month in months:
                scenario = grid.loc[(control, month)]
                alt = paths[(*key, control, month)]
                q = plans[(*key, control, month)]
                pd.testing.assert_frame_equal(
                    p[["signal", "entry", "symbol", "base", "D"]], q[["signal", "entry", "symbol", "base", "D"]]
                )
                before = d.index.str[:7] < month
                np.testing.assert_allclose(d.nav[before], alt.nav[before], atol=1e-7, rtol=0)
                changes = (p.factor != q.factor) | (p.mixed != q.mixed)
                when = p.entry.str[:7]
                if changes[when < month].any():
                    raise ValueError("Premature intervention")
                end = d.index[d.index.str[:7] == month][-1]
                immediate = d.loc[end, "nav"] - alt.loc[end, "nav"]
                impact = original.end - scenario.end
                delta = scenario.end - fixed.end
                points = 100 * (scenario.dd - fixed.dd)
                cases.append(
                    dict(
                        **info,
                        control=control,
                        month=month,
                        until=end,
                        original_gain=gain,
                        gain=delta,
                        dd_points=points,
                        impact=impact,
                        month_end_impact=immediate,
                        after=impact - immediate,
                        changed_in=int(changes[when == month].sum()),
                        changed_after=int(changes[when > month].sum()),
                        passed=passed(delta, points),
                    )
                )
            rows.extend(cases)
            worst = min(cases, key=lambda r: r["gain"])
            summary.append(
                dict(
                    **info,
                    control=control,
                    original_gain=gain,
                    original_dd_points=dd,
                    worst_month=worst["month"],
                    min_gain=worst["gain"],
                    min_dd_points=min(r["dd_points"] for r in cases),
                    positive=sum(r["gain"] > 1e-8 for r in cases),
                    passed_months=sum(r["passed"] for r in cases),
                    months=len(cases),
                    passed=passed(gain, dd) and all(r["passed"] for r in cases),
                )
            )
    if len(rows) != 160 or len(summary) != 24:
        raise ValueError("Missing comparisons")
    result = pd.DataFrame(summary)
    result["both_fees"] = result.groupby(["selection", "period", "control"]).passed.transform("all")
    return pd.DataFrame(rows), result


def main():
    if inputs() != json.loads((OUT / "inputs.json").read_bytes()):
        raise ValueError("Input drift")
    data = {name: gather(name) for name in FILES}
    audit(**data)
    effects, summary = evaluate(**data)
    effects.to_csv(DOC / "effects.csv", index=False)
    summary.to_csv(DOC / "summary.csv", index=False)
    draw(effects, DOC / "e75.png")
    parent = json.loads((e74.DOC / "manifest.json").read_bytes())
    files = [
        *(Path(k) for k in parent["sha256"]),
        e74.DOC / "manifest.json",
        OUT / "inputs.json",
        *OUT.glob("*.csv"),
        *Path("scripts/research").glob("us_e75_*.py"),
        Path("service/q051_paper/e74.py"),
        Path("tests/test_us_e75_mois.py"),
        *DOC.glob("*.md"),
        *DOC.glob("*.png"),
        *DOC.glob("*.csv"),
    ]
    counts = {name: len(df) for name, df in data.items()}
    counts["suspensions"] = len(effects)
    counts["resistant"] = (
        summary.loc[(summary.period == "ongoing") & (summary.control == "F90") & summary.both_fees, "selection"]
        .unique()
        .tolist()
    )
    manifest = {
        "batch": parent["batch"],
        "checks": counts,
        "sha256": {f.as_posix(): cap.source.digest(f) for f in files},
    }
    (DOC / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(counts)


if __name__ == "__main__":
    main()
