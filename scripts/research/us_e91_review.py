"""Evaluate the frozen E91 rules and measure marginal contributions for B, C and D."""

import json
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e91_impact as impact
from scripts.research.us_e91_chart import plot
from scripts.research.us_e91_checks import audit, baseline, check_b
from scripts.research.us_e91_replay import ARMS, DOC, KEY, e, old
from scripts.research.us_e91_sensitivity import drop_date, sensitivity

check = baseline.check


def main():
    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        daily, orders, req = audit(m.prices)
        frame = check.prior.base.prefixes(daily)
        report["matched_b"] = check_b(frame)
        events = impact.events(req, orders)
        stress = sensitivity(m, raw, daily, req, events)
    with patch.object(baseline.review, "ARMS", ARMS):
        winners = baseline.review.capture(orders)
    retention = check.contributions(orders)
    # This project-wide helper also expects the legacy references T and E82.
    refs = check.read("horizons", baseline.source.DOC)
    external = refs[refs.arm.isin(["T", "E86-D", *e.REF])]

    comparisons, decision = check.compare(pd.concat([frame, external], ignore_index=True), retention)
    pairs = impact.paired(frame)
    decisions = decision[decision.arm != "B"].copy()
    against_b = pairs[(pairs.ref == "B") & pairs.arm.isin(["C", "D"])]
    for n, name in [(178, "mean"), (40, "median_changed")]:
        result = against_b[against_b.sessions == n][["bp", "arm", name]].rename(columns={name: f"vs_b_{n}"})
        decisions = decisions.merge(result, on=["bp", "arm"], validate="one_to_one")
    decisions["eligible"] = decisions.passed & (decisions.vs_b_178 > 0) & (decisions.vs_b_40 > 0)
    plot(pairs, DOC / "e91.png")
    outputs = {
        "horizons": frame,
        "comparisons": comparisons,
        "decision": decision,
        "confirmation": decisions,
        "paired": pairs,
        "winners": winners,
        "contributions": retention,
        "activity": impact.activity(events),
        "events": events,
        "impact": impact.contributions(events),
        "sensitivity": stress,
        "drop_date": drop_date(frame, events),
    }
    for name, data in outputs.items():
        path = DOC / f"{name}.csv"
        data.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    passed = decisions.groupby("arm").eligible.all()
    report["eligible"] = passed[passed].index.tolist()
    report["accounts"] = daily.groupby(KEY).ngroups
    for path in (
        DOC / "replay.json",
        DOC / "e91.png",
        *Path("scripts/research").glob("us_e91_*.py"),
        Path("tests/test_us_e91_confirmation.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["matched_b"], report["eligible"])


if __name__ == "__main__":
    main()
