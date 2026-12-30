"""Audit E92 factors and compare both filters against each other and the frozen controls."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e91_checks as checks
from scripts.research import us_e91_impact as impact
from scripts.research import us_e91_sensitivity as stress
from scripts.research.us_e92_replay import ARMS, DOC, KEY, e, old, previous, read

PAIRS = ("BA", "CA", "DA", "BD", "CD", "BC", "AR", "BR", "CR", "DR")
baseline = checks.baseline
check = baseline.check


def audit(prices):
    with patch.multiple(baseline, ARMS=ARMS, DOC=DOC, audit_signals=checks.audit_signals):
        daily, orders, signals, pilots = baseline.audit()
    if len(signals) != len(pilots):
        raise ValueError("Incomplete pilot coverage")
    pd.testing.assert_frame_equal(signals, read("signals", previous.DOC), check_exact=True)
    features = read("features", previous.DOC)
    checks.audit_features(prices, features)
    r = read("requests")
    frozen = read("requests", previous.DOC)
    metadata = frozen.drop(columns=list(previous.ARMS))
    pd.testing.assert_frame_equal(r[metadata.columns], metadata, check_exact=True)
    np.testing.assert_array_equal(r.base, frozen.A)
    np.testing.assert_array_equal(r.A, frozen.B)
    np.testing.assert_array_equal(r.D, frozen.C)
    prices = features.set_index(["entry", "symbol"], verify_integrity=True).loc[
        pd.MultiIndex.from_frame(r[["entry", "symbol"]])
    ]
    clock = signals.set_index(previous.DAY, verify_integrity=True).loc[pd.MultiIndex.from_frame(r[previous.DAY])]
    for k in ["signal", "earlier", "recent"]:
        np.testing.assert_array_equal(r[k], prices[k])
    for k in ["previous", "ret1", "recent2", "weak", "completed", "signal"]:
        np.testing.assert_array_equal(r[k], clock[k])
    ease = r.weak & (r.previous < r.ret1) & (r.ret1 < 0)
    np.testing.assert_array_equal(r.ease, ease)
    np.testing.assert_array_equal(r.active, ease & (r.normal > r.base + 1e-12))
    for arm, threshold, col in [("B", r.earlier, "improves"), ("C", r.recent2, "stronger")]:
        yes = r.recent.sub(threshold).gt(0)
        np.testing.assert_array_equal(r[col], yes)
        np.testing.assert_allclose(
            r[arm], np.where(ease & yes, 0.75 * r.base + 0.25 * r.normal, r.base), rtol=0, atol=1e-14
        )
    np.testing.assert_array_equal(np.minimum(r.B, r.C), r.D)
    return daily, orders, r


def combinations(req, orders):
    lots = impact.LOT
    buys = orders[orders.reason == "OPEN"].drop(columns="entry").rename(columns={"day": "entry"})
    qty = buys.pivot(index=lots, columns="arm", values="qty").add_prefix("qty_")
    panel = req[req.active].merge(qty, on=lots, how="left", validate="one_to_one")
    panel["extra"] = panel.qty_A > panel.qty_R
    rows = []
    for name, x in [("178", panel[panel.offset == 20]), ("rolling40", panel[panel.completed < 40])]:
        for (bp, own, rel), g in x.groupby(["bp", "improves", "stronger"]):
            extra = g[g.extra]
            rows.append(
                {
                    "period": name,
                    "bp": bp,
                    "improves": own,
                    "stronger": rel,
                    "requests": len(g),
                    "buys": int(g.qty_A.notna().sum()),
                    "more": len(extra),
                    "dates": extra.entry.nunique(),
                    "launches": extra.offset.nunique(),
                }
            )
    return pd.DataFrame(rows)


def add_reference(table, name):
    prior = read(name, previous.DOC)
    ref = prior[prior.arm == "A"].assign(arm="R")
    return pd.concat([table, ref], ignore_index=True)


def main():
    from scripts.research.us_e92_chart import plot

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        daily, orders, req = audit(m.prices)
        frame = check.prior.base.prefixes(daily)
        full = add_reference(frame, "horizons")
        all_orders = add_reference(orders, "orders")
        buckets = combinations(req, all_orders)
        req = req.assign(R=req.base)
        with patch.multiple(impact, PAIRS=PAIRS, ARMS=(*ARMS, "R")):
            pairs = impact.paired(full)
            events = impact.events(req, all_orders)
            activity = impact.activity(events)
        with patch.object(stress, "PAIRS", PAIRS[:6]):
            sensitivity = stress.sensitivity(m, raw, daily, req, events)
            dropped = stress.drop_date(full, events)
    with patch.object(baseline.review, "ARMS", (*ARMS, "R")):
        winners = baseline.review.capture(all_orders)
    retention = check.contributions(all_orders)
    top = (
        winners.groupby(KEY)
        .agg(matched=("retained", "sum"), captured=("pnl", "sum"), top=("reference", "sum"))
        .reset_index()
    )
    retention = retention.merge(top, on=KEY, validate="one_to_one")
    np.testing.assert_array_equal(retention.retained, retention.matched)
    refs = check.read("horizons", baseline.source.DOC)
    external = refs[refs.arm.isin(["T", "E86-D", *e.REF])]
    comparisons, decision = check.compare(pd.concat([frame, external], ignore_index=True), retention)
    plot(pairs, DOC / "e92.png")
    outputs = {
        "horizons": full,
        "comparisons": comparisons,
        "decision": decision,
        "paired": pairs,
        "winners": winners,
        "contributions": retention,
        "activity": activity,
        "combinations": buckets,
        "events": events,
        "impact": impact.contributions(events),
        "sensitivity": sensitivity,
        "drop_date": dropped,
    }
    for name, data in outputs.items():
        path = DOC / f"{name}.csv"
        data.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    passed = decision.groupby("arm").passed.all()
    report["eligible"] = passed[passed].index.tolist()
    report["accounts"] = daily.groupby(KEY).ngroups
    for path in (
        DOC / "replay.json",
        DOC / "e92.png",
        *Path("scripts/research").glob("us_e92_*.py"),
        Path("tests/test_us_e92_composantes.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
