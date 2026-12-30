"""Paired E88 evaluation and independent reconstruction of collective alerts."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_e87_review as review
from scripts.research.us_e88_replay import ARMS, DOC, KEY, e, old, source

check = review.check


def read(name):
    return check.read(name, DOC)


def audit_signals(pilots, recorded):
    x = pilots[list(e.SOLO)]
    last = x.shift(1, fill_value=e.CAPITAL)
    five = last.pct_change(5, fill_method=None)
    ten = last.pct_change(10, fill_method=None)
    count = ((five < 0) & (ten < 0)).sum(axis=1)
    total = last.sum(axis=1)
    current = total.pct_change(5, fill_method=None)
    earlier = current.shift(5)
    decline = (total < total.shift(10)) & (current < 0) & (current < earlier)
    np.testing.assert_array_equal(recorded.losing, count)
    np.testing.assert_array_equal(recorded.B, 1 - 0.25 * (count >= 3))
    np.testing.assert_array_equal(recorded.C, 1 - 0.25 * decline)
    stage = 0
    for i, (n, trend) in enumerate(zip(count, decline, strict=True)):
        desired = (0, 0, 0, 1, 2, 3)[n] + int(n >= 3 and trend)
        stage = min(stage + 1, max(stage - 1, desired))
        if recorded.D.iat[i] != 1 - stage * 0.0625:
            raise ValueError("Invalid severity")
    np.testing.assert_array_equal(recorded.U, np.where(np.arange(len(last)) >= 10, 0.95, 1))
    np.testing.assert_array_equal(recorded.signal, pilots.signal)
    np.testing.assert_array_equal(recorded.entry, pilots.entry)


def audit():
    daily, orders, signals, totals = map(read, ["daily", "orders", "signals", "accounts"])
    groups = daily.groupby(KEY)
    expected = {(i, bp, a): old.horizon(i) for i in old.STARTS for bp in e.engine.FEES for a in ARMS}
    indexed = totals.set_index(KEY, verify_integrity=True).sort_index()
    if groups.size().to_dict() != expected or indexed.sessions.to_dict() != expected:
        raise ValueError("Account coverage")
    if (
        daily.duplicated([*KEY, "date"]).any()
        or not (daily.signal < daily.date).all()
        or not groups.head(1).previous.isna().all()
    ):
        raise ValueError("Invalid account clock")
    np.testing.assert_array_equal(groups.prior.first(), 100000)
    np.testing.assert_allclose(groups.nav.last(), indexed.end, atol=1e-6, rtol=0)
    if not ((orders.qty > 0) & (orders.qty % 1 == 0)).all() or daily.positions.max() > 5:
        raise ValueError("Position limits")
    cost = orders.assign(cost=orders.price * orders.qty * orders.bp / 10000).groupby(KEY).cost.sum()
    np.testing.assert_allclose(cost, groups.fees.sum(), atol=1e-6, rtol=0)
    np.testing.assert_array_equal(orders[orders.reason == "OPEN"].groupby(KEY).size(), groups.buys.sum())
    first = groups.head(10).pivot(index=["offset", "bp", "date"], columns="arm", values="nav")
    for a in ARMS:
        np.testing.assert_array_equal(first.A, first[a])
    pilots = check.read("pilots", source.DOC)
    panels = dict(tuple(pilots.groupby(["offset", "bp"])))
    for k, g in signals.groupby(["offset", "bp"]):
        audit_signals(panels[k], g)
    return daily, orders, signals, pilots


def alerts(daily, signals, pilots):
    summary = []
    forecast = []
    for bp in e.engine.FEES:
        s = signals[(signals.offset == 20) & (signals.bp == bp)].reset_index(drop=True)
        nav = pilots[(pilots.offset == 20) & (pilots.bp == bp)][list(e.SOLO)].sum(axis=1).reset_index(drop=True)
        before = nav.shift(1, fill_value=100000.0)
        forward = before.shift(-5) / before - 1
        for arm in "BCDU":
            g = daily[(daily.offset == 20) & (daily.bp == bp) & (daily.arm == arm)].reset_index(drop=True)
            np.testing.assert_array_equal(g.date, s.entry)
            active = s[arm] < 1
            summary.append(
                {
                    "bp": bp,
                    "arm": arm,
                    "active_days": int(active.sum()),
                    "active_buy_days": int((active & (g.buys > 0)).sum()),
                    "affected_buys": int(g.buys[active].sum()),
                    "total_buys": int(g.buys.sum()),
                    "avg_cut_when_active": (1 - s.loc[active, arm]).mean(),
                }
            )
            if arm != "U":
                for flag in [True, False]:
                    ahead = forward[(s.completed >= 10) & (active == flag)].dropna()
                    forecast.append(
                        {
                            "bp": bp,
                            "arm": arm,
                            "active": flag,
                            "count": len(ahead),
                            "mean": ahead.mean(),
                            "median": ahead.median(),
                            "negative": int((ahead < 0).sum()),
                        }
                    )
    return pd.DataFrame(summary), pd.DataFrame(forecast)


def controls(frame):
    rows = []
    for bp, g in frame[frame.sessions == 40].groupby("bp"):
        end = g.pivot(index="offset", columns="arm", values="end")
        dd = g.pivot(index="offset", columns="arm", values="dd")
        for group, mask in {"all": end.A > 0, "loss": end.A < 100000, "nonloss": end.A >= 100000}.items():
            for a in ARMS[1:]:
                for ref in ("A", "E87-B", "U"):
                    if a == ref:
                        continue
                    delta = dd.loc[mask, a] - dd.loc[mask, ref]
                    rows.append(
                        {
                            "bp": bp,
                            "group": group,
                            "arm": a,
                            "ref": ref,
                            "count": int(mask.sum()),
                            "less_dd": int((delta > 0).sum()),
                            "median_dd_gain": delta.median(),
                            **check.prior.base.gaps(end.loc[mask, a], end.loc[mask, ref]),
                        }
                    )
    return pd.DataFrame(rows)


def episodes(signals, pilots):
    """Keep the first alert in each run, with disjoint five-session outcomes."""
    records = []
    for bp in e.engine.FEES:
        s = signals[(signals.offset == 20) & (signals.bp == bp)].reset_index(drop=True)
        path = pilots[(pilots.offset == 20) & (pilots.bp == bp)]
        equity = np.r_[100000.0, path[list(e.SOLO)].sum(axis=1).values]
        for arm in "BCD":
            active = s[arm] < 1
            next_start = 0
            for i in np.flatnonzero(active & ~active.shift(fill_value=False)):
                if i >= next_start and i + 5 <= len(s):
                    records.append(
                        {
                            "arm": arm,
                            "bp": bp,
                            "signal": s.signal.iat[i],
                            "first": s.entry.iat[i],
                            "last": s.entry.iat[i + 4],
                            "ret5": equity[i + 5] / equity[i] - 1,
                        }
                    )
                    next_start = i + 5
    return pd.DataFrame(records)


def main():
    from scripts.research.us_e88_chart import plot

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    daily, orders, signals, pilots = audit()
    refs = check.read("horizons", source.DOC)
    external = refs[refs.arm.isin(["T", "E86-D", *e.REF])]
    frame = pd.concat([check.prior.base.prefixes(daily), external], ignore_index=True)
    with patch.object(review, "ARMS", ARMS):
        winners = review.capture(orders)
    summary = (
        winners.groupby(KEY)
        .agg(matched=("retained", "sum"), captured=("pnl", "sum"), top=("reference", "sum"))
        .reset_index()
    )
    retention = check.contributions(orders).merge(summary, on=KEY, validate="one_to_one")
    np.testing.assert_array_equal(retention.retained, retention.matched)
    retention["share"] = retention.captured / retention.top
    pairs, decision = check.compare(frame, retention)
    activity, forward = alerts(daily, signals, pilots)
    plot(frame, signals, pilots, list(e.SOLO), DOC / "e88.png")
    outputs = {
        "horizons": frame,
        "comparisons": pairs,
        "decision": decision,
        "contributions": retention,
        "winners": winners,
        "activity": activity,
        "forward": forward,
        "episodes": episodes(signals, pilots),
        "controls": controls(frame),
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
        DOC / "e88.png",
        Path("scripts/research/us_e88_chart.py"),
        Path("scripts/research/us_e88_review.py"),
        Path("tests/test_us_e88_collectif.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
