"""E97. Independent pilot clocks, size ladders and cash-account checks."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e96_review as previous
from scripts.research.us_e96_forecast import outcomes
from scripts.research.us_e96_review import baseline, check, decision, impact, stress
from scripts.research.us_e96_sensitivity import reprice, rolling
from scripts.research.us_e97_replay import ARMS, DAY, DOC, HORIZONS, KEY, SLATE, e, old, prior, read

CORE = ("BA", "CA", "DA", "UA", "RA")
PAIRS = CORE + ("CB", "CU", "BR", "CR", "DR", "UR")


def audit_signals(pilots, s):
    previous.audit_signals(pilots, s)
    marks = np.vstack([np.full(5, 20000.0), pilots[list(e.SOLO)].values])[:-1]
    ready = np.arange(len(marks))
    counts = np.zeros((3, len(marks)), dtype=int)
    for h in HORIZONS:
        r = np.full_like(marks, np.nan)
        r[h:] = marks[h:] / marks[:-h] - 1
        gap = np.ptp(r, axis=1)
        speed = np.full(len(r), np.nan)
        accel = speed.copy()
        speed[2:] = (gap[2:] - gap[:-2]) * 0.5
        accel[4:] = (gap[4:] - 2 * gap[2:-2] + gap[:-4]) * 0.25
        for key, expected in [("gap", gap), ("speed", speed), ("accel", accel)]:
            np.testing.assert_allclose(s[f"{key}{h}"], expected, atol=1.0e-14, rtol=0, equal_nan=True)
        valid = ready >= h + 4
        increase = (
            valid
            & (ready >= 10)
            & (r.min(axis=1) < 0)
            & (r.max(axis=1) > 0)
            & (gap >= 0.05 - 1.0e-12)
            & (speed > 1.0e-12)
        )
        faster = increase & (accel > 1.0e-12)
        np.testing.assert_array_equal(s[f"expands{h}"], increase)
        np.testing.assert_array_equal(s[f"faster{h}"], faster)
        counts += np.stack([valid, increase, faster])
    np.testing.assert_array_equal(s[["available", "expanding", "accelerating"]].values, counts.T)


def audit():
    with patch.multiple(baseline, ARMS=ARMS, DOC=DOC, audit_signals=audit_signals):
        daily, orders, signals, pilots = baseline.audit()
    if len(signals) != len(pilots):
        raise ValueError("Missing pilot marks")
    r = read("requests")
    frozen = read("requests", prior.DOC)
    pd.testing.assert_frame_equal(
        r[SLATE + ["A", "R"]], frozen[SLATE + ["C", "A"]].rename(columns={"A": "R", "C": "A"}), check_exact=True
    )
    metadata = signals[DAY + ["signal", "completed", "expanding", "accelerating", "widening", "spread", "collective"]]
    linked = r[SLATE].merge(metadata, on=DAY + ["signal"], how="left", validate="many_to_one")
    pd.testing.assert_frame_equal(r[linked.columns], linked, check_exact=True)
    for a, count in [("B", r["expanding"]), ("C", r.accelerating), ("D", (1 + r.accelerating) * r.widening)]:
        expected = np.select([count == 0, count == 1, count == 2], [1.0, 0.90, 0.75], default=0.50)
        np.testing.assert_array_equal(r[a], r.R * expected)
    np.testing.assert_array_equal(r.U, r.R.where(r.accelerating == 0, 0.75 * r.R))
    return daily, orders, signals, r


def forecast(signals, daily):
    panel = outcomes(signals, daily[daily.arm == "R"].assign(arm="A"))
    panel = panel.merge(signals[DAY + ["available", "accelerating", "expanding"]], on=DAY, validate="many_to_one")
    rows = []
    for (bp, h), g in panel.groupby(["bp", "horizon"]):
        for sample, mask in [
            ("main", g.offset == 20),
            ("full", (g.offset == 20) & (g.available == 4)),
            ("other_dates", (g.offset != 20) & (g.completed + h <= 40) & (g.available == 4)),
        ]:
            for n, subset in g[mask].groupby("accelerating"):
                x = subset.groupby("entry")[["change", "loss", "dip"]].mean()
                rows.append(
                    {"bp": bp, "horizon": h, "sample": sample, "accelerating": n, "dates": len(x), **x.mean().to_dict()}
                )
    return panel, pd.DataFrame(rows)


def main():
    from scripts.research.us_e97_chart import plot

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
        panel, forecasts = forecast(signals, daily)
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
    retention = check.contributions(orders)
    top = (
        winners.groupby(KEY)
        .agg(matched=("retained", "sum"), captured=("pnl", "sum"), top=("reference", "sum"))
        .reset_index()
    )
    retention = retention.merge(top, on=KEY, validate="one_to_one")
    np.testing.assert_array_equal(retention.retained, retention.matched)
    results = decision(pairs, retention)
    plot(pairs, frame, DOC / "e97.png")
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
        DOC / "e97.png",
        *Path("scripts/research").glob("us_e97_*.py"),
        Path("tests/test_us_e97_acceleration.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
