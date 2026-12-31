"""Audit E103 signals independently from E98 pilot streams and reconcile fills with end values."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e96_review as previous
from scripts.research.us_e96_review import baseline, check, impact
from scripts.research.us_e103_replay import ARMS, DAY, DOC, KEY, SLATE, e, old, prior, read
from scripts.research.us_e103_sensitivity import aggregate, reprice

PAIRS = ("BA", "CA", "CB")


def audit():
    with patch.multiple(baseline, ARMS=ARMS, DOC=DOC, audit_signals=previous.audit_signals):
        daily, orders, signals, pilots = baseline.audit()
    if len(signals) != len(pilots):
        raise ValueError("Missing pilot marks")
    pd.testing.assert_frame_equal(signals, read("signals", prior.DOC), check_exact=True)
    r = read("requests")
    frozen = read("requests", prior.DOC)
    cols = SLATE + ["A", "normal", "completed", "widening", "spread", "collective", "votes", "v1"]
    pd.testing.assert_frame_equal(r[cols], frozen[cols], check_exact=True)
    votes = read("votes", prior.VOTES)
    voters = {
        (row.offset, row.entry, row.symbol): {k for k in prior.PILOTS if getattr(row, k) > 0}
        for row in votes.itertuples()
    }
    flags = []
    for row in r.itertuples():
        today = voters[row.offset, row.entry, row.symbol]
        yesterday = voters.get((row.offset, row.signal, row.symbol), set())
        if len(today) != row.votes or (row.completed and len(yesterday) != row.v1):
            raise ValueError("Wrong pilot count")
        flags.append(row.widening and len(today) == 1 and len(yesterday) >= 2 and today < yesterday)
    np.testing.assert_array_equal(r.boost, flags)
    ratio = np.where(r.widening, np.select([r.votes <= 2, r.votes == 3], [0.5, 0.75], default=1.0), 1.0)
    for arm, mult in zip(ARMS, [0.5, 0.75, 1.0], strict=True):
        np.testing.assert_allclose(r[arm], r.normal * np.where(flags, mult, ratio), atol=1e-14, rtol=0)
    return daily, orders, r


def fills(r, orders):
    keys = DAY + ["symbol", "arm"]
    signals = r[r.boost].melt(
        id_vars=DAY + ["symbol", "signal", "rank", "pilot", "v1", "normal", "completed"],
        value_vars=ARMS,
        var_name="arm",
        value_name="requested",
    )
    plans = read("plans")
    opened = orders[orders.reason == "OPEN"].drop(columns="entry").rename(columns={"day": "entry"})
    closed = orders[orders.pnl.notna()].rename(columns={"day": "exit", "price": "exit_price"})
    result = signals.merge(plans[keys + ["target"]], on=keys, how="left", validate="one_to_one")
    result = result.merge(opened[keys + ["qty", "price"]], on=keys, how="left", validate="one_to_one")
    result = result.merge(
        closed[keys + ["exit", "exit_price", "pnl", "reason"]], on=keys, how="left", validate="one_to_one"
    )
    if result.target.isna().any() or (result.pnl.notna() & result.qty.isna()).any():
        raise ValueError("Plan or entry missing")
    result["amount"] = result.qty * result.price
    return result


def check_no_effect(frame, events):
    rows = []
    for bp, g in frame[frame.sessions == 40].groupby("bp"):
        end = g.pivot(index="offset", columns="arm", values="end")
        dd = g.pivot(index="offset", columns="arm", values="dd")
        for arm in "BC":
            subset = events[(events.arm == arm) & (events.ref == "A") & (events.bp == bp) & (events.completed < 40)]
            direct = subset[subset.request_change.abs() > 1e-12]
            changes = direct[direct.shares != 0]
            modified = end.index.isin(changes.offset)
            gap = end[arm] - end.A
            np.testing.assert_array_equal(gap[~modified], 0.0)
            np.testing.assert_array_equal((dd[arm] - dd.A)[~modified], 0.0)
            rows.append(
                {
                    "bp": bp,
                    "arm": arm,
                    "total": len(end),
                    "signals": direct.offset.nunique(),
                    "affected": int(modified.sum()),
                    "no_signal": len(end) - direct.offset.nunique(),
                    "unfilled": direct.offset.nunique() - modified.sum(),
                    "changed_mean": gap[modified].mean(),
                    "changed_median": gap[modified].median(),
                }
            )
    return pd.DataFrame(rows)


def main():

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with threadpool_limits(limits=1):
        daily, orders, r = audit()
        frame = check.prior.base.prefixes(daily)
        m, raw = old.r.inputs()
        omissions = reprice(m, raw, r, frame)
        cancelled = aggregate(omissions, frame)
        panel = fills(r, orders)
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
        unchanged = check_no_effect(frame, events)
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
    with patch.object(previous.review, "ARMS", ARMS):
        results = previous.review.decision(pairs, retention)
    outputs = {
        "unaffected": unchanged,
        "horizons": frame,
        "disjoint": disjoint,
        "decision": results,
        "paired": pairs,
        "winners": winners,
        "contributions": retention,
        "activity": activity,
        "events": events,
        "alert_orders": panel,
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
        Path("scripts/research/us_e103_sensitivity.py"),
        Path("scripts/research/us_e103_review.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "review.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
