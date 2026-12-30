"""Audit E95 pilot crossings against the archived prices and realized quantities."""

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
from scripts.research.us_e95_replay import ARMS, DAY, DOC, KEY, e, old, prior, read

TWINS = ("BP", "CP", "DP", "CB", "DB", "DC")
CORE = tuple(a + "A" for a in ARMS[1:]) + TWINS
PAIRS = CORE + tuple(a + b for b in "XR" for a in ARMS)
baseline = checks.baseline
check = baseline.check


def audit(prices):
    with patch.multiple(baseline, ARMS=ARMS, DOC=DOC, audit_signals=checks.audit_signals):
        daily, orders, signals, pilots = baseline.audit()
    if len(signals) != len(pilots):
        raise ValueError("Incomplete pilot coverage")
    pd.testing.assert_frame_equal(signals, read("signals", prior.DOC), check_exact=True)
    features = read("features", prior.DOC)
    review.audit_features(prices, features)
    r = read("requests")
    frozen = read("requests", prior.DOC)
    metadata = frozen.drop(columns=list(prior.ARMS))
    pd.testing.assert_frame_equal(r[metadata.columns], metadata, check_exact=True)
    np.testing.assert_array_equal(r.A, frozen.A)
    np.testing.assert_array_equal(r.P, frozen.P)
    prices = features.set_index(["entry", "symbol"], verify_integrity=True).loc[
        pd.MultiIndex.from_frame(r[["entry", "symbol"]])
    ]
    for k in prices.columns:
        np.testing.assert_array_equal(r[k], prices[k])
    np.testing.assert_allclose(r.stock2, r.recent, atol=1e-12, rtol=0)
    np.testing.assert_allclose(r.stock1, r.earlier, atol=1e-12, rtol=0)
    clock = signals.copy()
    clock["change"] = clock.groupby(["offset", "bp"]).prior.pct_change(2, fill_method=None)
    for k in range(3):
        clock[f"pilot{k}"] = clock.groupby(["offset", "bp"]).change.shift(4 - 2 * k)
    aligned = clock.set_index(DAY, verify_integrity=True).loc[pd.MultiIndex.from_frame(r[DAY])]
    for k in ["previous", "ret1", "recent2", "weak", "completed", "signal", "pilot0", "pilot1", "pilot2"]:
        np.testing.assert_array_equal(r[k], aligned[k])
    allowed = r.weak & (r.previous < r.ret1) & (r.ret1 < 0)
    np.testing.assert_array_equal(allowed, r.ease)
    crossed = allowed & (r.stock1 <= r.pilot1) & (r.stock2 > r.pilot2)
    confirmed = crossed & (r.stock2 > r.stock1)
    large = (r.stock2 - r.pilot2) >= (r.pilot1 - r.stock1)
    for a, w in zip("BCD", [crossed, confirmed, np.where(crossed, np.where(large, 1.0, 0.5), 0.0)], strict=True):
        np.testing.assert_allclose(r[a], r.base * (1 - w * 0.25) + r.normal * w * 0.25, atol=1e-14, rtol=0)
    return daily, orders, r.assign(X=r.base.where(~r.ease, r.base + 0.25 * (r.normal - r.base)), R=r.base)


def decision(pairs, retention):
    with patch.object(review, "ARMS", ARMS):
        return review.decision(pairs, retention)


references = review.references


def main():
    from scripts.research.us_e95_chart import plot

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        daily, orders, r = audit(m.prices)
        frame = references(check.prior.base.prefixes(daily), "horizons")
        orders = references(orders, "orders")
        with patch.multiple(impact, PAIRS=PAIRS, ARMS=(*ARMS, "X", "R")):
            pairs = impact.paired(frame)
            disjoint = impact.paired(frame[frame.offset.isin(old.STARTS[::40]) & (frame.sessions == 40)])
            events = impact.events(r, orders)
            activity = impact.activity(events)
        with patch.object(stress, "PAIRS", CORE):
            sensitivity = stress.sensitivity(m, raw, daily, r, events)
            dropped = stress.drop_date(frame, events)
    with patch.object(baseline.review, "ARMS", (*ARMS, "X", "R")):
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
    plot(pairs, DOC / "e95.png")
    outputs = {
        "horizons": frame,
        "disjoint": disjoint,
        "decision": results,
        "paired": pairs,
        "winners": winners,
        "contributions": retention,
        "activity": activity,
        "events": events,
        "impact": impact.contributions(events),
        "sensitivity": sensitivity,
        "drop_date": dropped,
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
        DOC / "e95.png",
        *Path("scripts/research").glob("us_e95_*.py"),
        Path("tests/test_us_e95_retournement.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
