"""Audit E99 and measure the incremental effects of the two E98 exceptions."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e96_review as previous
from scripts.research.us_e96_review import baseline, check, decision, impact, stress
from scripts.research.us_e96_sensitivity import reprice
from scripts.research.us_e98_review import attribution, rolling_b
from scripts.research.us_e99_attribution import subsets
from scripts.research.us_e99_replay import ARMS, DAY, DOC, KEY, SLATE, e, old, prior, read

CORE = ("BA", "CA", "DA", "UA", "RA")
PAIRS = CORE + ("AB", "CB", "DB", "UB", "BR", "AR", "BU", "CD", "CR", "DR", "UR")


def audit():
    with patch.multiple(baseline, ARMS=ARMS, DOC=DOC, audit_signals=previous.audit_signals):
        daily, orders, signals, pilots = baseline.audit()
    if len(signals) != len(pilots):
        raise ValueError("Missing pilot marks")
    pd.testing.assert_frame_equal(signals, read("signals", prior.DOC), check_exact=True)
    r = read("requests")
    frozen = read("requests", prior.DOC)
    cols = SLATE + ["A", "R", "B", "U", "widening", "completed", "spread", "collective", "votes"]
    expected = frozen[cols].rename(columns={"A": "R", "B": "A", "R": "normal"})
    pd.testing.assert_frame_equal(r[expected.columns], expected, check_exact=True)
    for arm, ratios in {
        "A": [0.5, 0.5, 0.75, 1, 1],
        "B": [0.50] * 5,
        "C": [0.50, 0.50, 0.75, 0.50, 0.50],
        "D": [0.5, 0.5, 0.50, 1, 1],
        "R": [0.75] * 5,
    }.items():
        target = r.normal * np.where(r.widening, np.array(ratios)[r.votes - 1], 1.0)
        np.testing.assert_array_equal(r[arm], target)
    np.testing.assert_allclose(r.A - r.B, (r.C - r.B) + (r.D - r.B), rtol=0, atol=1.0e-14)
    np.testing.assert_allclose(r.groupby(DAY).A.sum(), r.groupby(DAY).U.sum(), atol=1.0e-14, rtol=0)
    return daily, orders, r


def main():
    from scripts.research.us_e99_chart import plot

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with threadpool_limits(limits=1):
        daily, orders, r = audit()
        frame = check.prior.base.prefixes(daily)
        m, raw = old.r.inputs()
        trials, effects = subsets(m, raw, r, daily, orders)
        omissions = reprice(m, raw, r, read("accounts"))
        cancelled = rolling_b(m, raw, r, frame)
        panel, support = attribution(r, orders)
        with patch.object(previous, "PAIRS", PAIRS):
            events = previous.executions(r, orders)
        with patch.multiple(impact, PAIRS=PAIRS, ARMS=ARMS):
            pairs = impact.paired(frame)
            disjoint = impact.paired(frame[frame.offset.isin(old.STARTS[::40]) & (frame.sessions == 40)])
            direct = events[events.request_change.abs() > 1e-12].copy()
            # E91 counts an opening via a non-missing quantity. Keep explicit zeros in the exported events.
            direct[["qty", "qty_ref"]] = direct[["qty", "qty_ref"]].replace(0, np.nan)
            activity = impact.activity(direct)
            if (activity.changes > activity.executed).any():
                raise ValueError("An execution is missing")
        with patch.object(stress, "PAIRS", CORE):
            dropped = stress.drop_date(frame, events)
    with patch.object(baseline.review, "ARMS", ARMS):
        winners = baseline.review.capture(orders)
    winners = winners.merge(
        r[DAY + ["symbol", "votes", "widening"]], on=DAY + ["symbol"], how="left", validate="many_to_one"
    )
    if winners.votes.isna().any():
        raise ValueError("Winner without votes")
    retention = check.contributions(orders)
    top = (
        winners.groupby(KEY)
        .agg(matched=("retained", "sum"), captured=("pnl", "sum"), top=("reference", "sum"))
        .reset_index()
    )
    retention = retention.merge(top, on=KEY, validate="one_to_one")
    np.testing.assert_array_equal(retention.retained, retention.matched)
    results = decision(pairs, retention)
    plot(pairs, frame, effects, DOC / "e99.png")
    outputs = {
        "subsets": trials,
        "effects": effects,
        "horizons": frame,
        "disjoint": disjoint,
        "decision": results,
        "paired": pairs,
        "winners": winners,
        "contributions": retention,
        "activity": activity,
        "events": events,
        "support": support,
        "alert_orders": panel,
        "drop_date": dropped,
        "omit_alert": omissions,
        "omit_rolling": cancelled,
    }
    for name, data in outputs.items():
        path = DOC / f"{name}.csv"
        data.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    passed = results.groupby("arm").passed.all()
    report["eligible"] = passed[passed].index.tolist()
    report["accounts"] = daily.groupby(KEY).ngroups
    for path in (
        DOC / "replay.json",
        DOC / "e99.png",
        *Path("scripts/research").glob("us_e99_*.py"),
        Path("tests/test_us_e99_uniforme.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
