"""Audit E98 and separate the effect of strong support from that of smaller purchases."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e96_review as previous
from scripts.research.us_e96_review import baseline, check, decision, impact, stress
from scripts.research.us_e96_sensitivity import reprice, rolling
from scripts.research.us_e98_replay import ARMS, DAY, DOC, ID, KEY, PILOTS, SLATE, e, old, prior, read

CORE = ("BA", "CA", "DA", "UA", "RA")
PAIRS = CORE + ("BU", "BC", "BD", "CD", "BR", "CR", "DR", "UR")


def audit():
    with patch.multiple(baseline, ARMS=ARMS, DOC=DOC, audit_signals=previous.audit_signals):
        daily, orders, signals, pilots = baseline.audit()
    if len(signals) != len(pilots):
        raise ValueError("Missing pilot marks")
    pd.testing.assert_frame_equal(signals, read("signals", prior.DOC), check_exact=True)
    r = read("requests")
    frozen = read("requests", prior.DOC)
    cols = SLATE + ["A", "R", "widening", "completed", "spread", "collective"]
    pd.testing.assert_frame_equal(r[cols], frozen[cols], check_exact=True)
    votes = read("votes").set_index(ID, verify_integrity=True)
    observed = votes.loc[pd.MultiIndex.from_frame(r[ID]), PILOTS].gt(0).sum(axis=1)
    np.testing.assert_array_equal(r.votes, observed)
    for arm, ratios in {
        "A": [0.75] * 5,
        "B": [0.50, 0.50, 0.75, 1, 1],
        "C": [0.75, 0.75, 0.75, 1, 1],
        "D": [0.5, 0.5, 0.75, 0.75, 0.75],
    }.items():
        expected = r.R * np.where(r.widening, np.array(ratios)[r.votes - 1], 1.0)
        np.testing.assert_allclose(r[arm], expected, atol=1.0e-14, rtol=0)
    np.testing.assert_allclose(r.groupby(DAY).B.sum(), r.groupby(DAY).U.sum(), atol=1.0e-14, rtol=0)
    ratio = (r.U / r.R).groupby([r[k] for k in DAY])
    if (ratio.max() - ratio.min() > 1.0e-12).any():
        raise ValueError("Unequal control factor")
    return daily, orders, r


def attribution(r, orders):
    """Match by opening date and symbol. Keep unfilled, open and closed positions distinct."""
    keys = ["bp", "offset", "entry", "symbol"]
    panel = r[r.offset.isin(old.LONG) & r.widening][keys + ["signal", "votes", *ARMS]]
    panel = panel.melt(id_vars=keys + ["signal", "votes"], value_vars=ARMS, var_name="arm", value_name="requested")
    join = [*keys, "arm"]
    opens = orders[orders.reason == "OPEN"].drop(columns="entry").rename(columns={"day": "entry"})
    closed = orders[orders.pnl.notna()]
    panel = panel.merge(opens[join + ["price", "qty"]], on=join, how="left", validate="one_to_one").merge(
        closed[join + ["pnl"]], on=join, how="left", validate="one_to_one"
    )
    if (panel.pnl.notna() & panel.qty.isna()).any():
        raise ValueError("Exit without entry")
    panel["amount"] = panel.price * panel.qty
    panel["wins"] = panel.pnl.clip(lower=0.0)
    panel["losses"] = panel.pnl.clip(upper=0.0)
    stats = (
        panel.groupby(["offset", "bp", "arm", "votes"])
        .agg(
            requests=("symbol", "size"),
            days=("entry", "nunique"),
            bought=("qty", "count"),
            amount=("amount", "sum"),
            closed=("pnl", "count"),
            gains=("wins", "sum"),
            losses=("losses", "sum"),
            net=("pnl", "sum"),
        )
        .reset_index()
    )
    return panel, stats


def rolling_b(m, raw, r, frame):
    # The E96 helper uses C as its candidate. Relabel only within the paired sensitivity check.
    return rolling(m, raw, r.rename(columns={"B": "C", "C": "B"}), frame.replace({"arm": {"B": "C", "C": "B"}})).assign(
        arm="B"
    )


def main():
    from scripts.research.us_e98_chart import plot

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with threadpool_limits(limits=1):
        daily, orders, r = audit()
        frame = check.prior.base.prefixes(daily)
        m, raw = old.r.inputs()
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
    plot(pairs, frame, support, DOC / "e98.png")
    outputs = {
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
        DOC / "e98.png",
        *Path("scripts/research").glob("us_e98_*.py"),
        Path("tests/test_us_e98_consensus.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
