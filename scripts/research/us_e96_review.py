"""E96. Recompute the decision clock, forecast quality and actual book effects."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e91_checks as checks
from scripts.research import us_e91_impact as impact
from scripts.research import us_e91_sensitivity as stress
from scripts.research import us_e94_review as review
from scripts.research.us_e96_forecast import outcomes, summarize
from scripts.research.us_e96_replay import ARMS, DAY, DOC, KEY, SLATE, e, old, prior, read, source
from scripts.research.us_e96_sensitivity import reprice, rolling

CORE = ("BA", "CA", "DA", "UA", "RA")
PAIRS = CORE + ("BU", "CU", "DU", "BR", "CR", "DR", "CB", "DB")
baseline = checks.baseline
check = baseline.check


def audit_signals(pilots, s):
    np.testing.assert_array_equal(s.signal, pilots.signal)
    np.testing.assert_array_equal(s.entry, pilots.entry)
    np.testing.assert_array_equal(s.completed, np.arange(len(s)))
    marks = pilots[list(e.SOLO)].shift(1, fill_value=20000.0)
    ret = marks.pct_change(5, fill_method=None)
    width = ret.max(axis=1) - ret.min(axis=1)
    change = marks.sum(axis=1).pct_change(5, fill_method=None)
    for k, t in [
        ("best", ret.max(axis=1)),
        ("worst", ret.min(axis=1)),
        ("spread", width),
        ("previous_spread", width.shift(5)),
        ("collective", change),
    ]:
        np.testing.assert_allclose(s[k], t, atol=1e-14, rtol=0, equal_nan=True)
    mask = ret.gt(0).any(axis=1) & ret.lt(0).any(axis=1) & (width >= 0.05 - 1e-12) & width.shift(5).notna()
    for k, t in [
        ("divided", mask),
        ("widening", mask & (width - width.shift(5) > 1e-12)),
        ("early", mask & (change >= 0)),
    ]:
        np.testing.assert_array_equal(s[k], t)


def audit():
    with patch.multiple(baseline, ARMS=ARMS, DOC=DOC, audit_signals=audit_signals):
        daily, orders, signals, pilots = baseline.audit()
    if len(signals) != len(pilots):
        raise ValueError("Missing pilot marks")
    r = read("requests")
    frozen = read("requests", prior.DOC)
    pd.testing.assert_frame_equal(r[SLATE + ["A"]], frozen[SLATE + ["A"]], check_exact=True)
    original = read("requests", source.DOC)
    expected = original[original.arm == "B"].set_index(SLATE, verify_integrity=True)["size"].sort_index()
    pd.testing.assert_series_equal(
        r.set_index(SLATE, verify_integrity=True).R.sort_index(), expected, check_names=False, check_exact=True
    )
    merged = r[SLATE].merge(signals, on=DAY + ["signal"], how="left", validate="many_to_one")
    pd.testing.assert_frame_equal(r[merged.columns], merged, check_exact=True)
    for a, flag in zip("BCD", ["divided", "widening", "early"], strict=True):
        np.testing.assert_array_equal(r[a], r.A.where(~r[flag], 0.75 * r.A))
    np.testing.assert_allclose(r.U, np.where(r.completed >= 10, 0.95 * r.A, r.A), rtol=0, atol=1e-14)
    return daily, orders, signals, r


def executions(r, orders):
    # Include downstream changes even on days when the requested weights match.
    keys = DAY + ["symbol"]
    buys = orders[orders.reason == "OPEN"].drop(columns="entry").rename(columns={"day": "entry"})
    qty = buys.pivot(index=keys, columns="arm", values="qty").fillna(0)
    plans = r.set_index(keys, verify_integrity=True)
    if len(qty.index.difference(plans.index)):
        raise ValueError("Unexpected purchase")
    frames = []
    for arm, ref in PAIRS:
        sizes = plans[arm] - plans[ref]
        change = (qty[arm] - qty[ref]).reindex(plans.index, fill_value=0)
        x = plans[["signal", "completed", "spread", "collective"]].assign(
            arm=arm,
            ref=ref,
            request_change=sizes,
            shares=change,
            qty=qty[arm].reindex(plans.index, fill_value=0),
            qty_ref=qty[ref].reindex(plans.index, fill_value=0),
        )
        frames.append(x[(sizes.abs() > 1e-12) | (change != 0)].reset_index())
    events = pd.concat(frames, ignore_index=True)
    events["matched"] = (events.qty > 0) & (events.qty_ref > 0)
    return events


def decision(pairs, retention):
    with patch.object(review, "ARMS", ARMS):
        return review.decision(pairs, retention)


def main():
    from scripts.research.us_e96_chart import plot

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with threadpool_limits(limits=1):
        daily, orders, signals, r = audit()
        frame = check.prior.base.prefixes(daily)
        m, raw = old.r.inputs()
        omissions = reprice(m, raw, r, read("accounts"))
        cancelled = rolling(m, raw, r, frame)
        panel = outcomes(signals, daily)
        forecasts = summarize(panel)
        events = executions(r, orders)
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
    retention = check.contributions(orders)
    top = (
        winners.groupby(KEY)
        .agg(matched=("retained", "sum"), captured=("pnl", "sum"), top=("reference", "sum"))
        .reset_index()
    )
    retention = retention.merge(top, on=KEY, validate="one_to_one")
    np.testing.assert_array_equal(retention.retained, retention.matched)
    results = decision(pairs, retention)
    plot(pairs, forecasts, DOC / "e96.png")
    outputs = {
        "horizons": frame,
        "disjoint": disjoint,
        "decision": results,
        "paired": pairs,
        "winners": winners,
        "contributions": retention,
        "activity": activity,
        "events": events,
        "forecasts": forecasts,
        "outcomes": panel,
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
        DOC / "e96.png",
        *Path("scripts/research").glob("us_e96_*.py"),
        Path("tests/test_us_e96_dispersion.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
