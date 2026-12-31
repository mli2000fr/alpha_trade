"""Paired E89 checks and post-replay attribution of restored purchases."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_e88_review as baseline
from scripts.research.us_e89_replay import ARMS, DOC, KEY, e, source

check = baseline.check
DAY = ["offset", "bp", "entry"]


def read(name):
    return check.read(name, DOC)


def audit_signals(pilots, recorded):
    capital = pilots[list(e.SOLO)].sum(axis=1).shift(1, fill_value=100000.0)
    rising = capital.diff() > 0
    ready = np.arange(len(capital)) >= 10
    for n, arm in [(2, "B"), (3, "C")]:
        expected = rising.rolling(n).sum().eq(n) & ready
        np.testing.assert_array_equal(recorded[arm], expected)
    vol = capital.pct_change(fill_method=None).abs().rolling(10).mean()
    speed = capital.pct_change(2, fill_method=None).div(2 * vol.where(vol > 0)).clip(0, 1).fillna(0)
    np.testing.assert_allclose(recorded.D, speed, atol=1e-12, rtol=0)
    np.testing.assert_array_equal(recorded.weak, (capital < capital.shift(5)) & (capital < capital.shift(10)))
    np.testing.assert_array_equal(recorded.signal, pilots.signal)
    np.testing.assert_array_equal(recorded.entry, pilots.entry)
    np.testing.assert_array_equal(recorded.prior, capital)


def audit():
    # Keep E88's date, fee and opening checks. Replace its policy-specific checks locally.
    with patch.multiple(baseline, ARMS=ARMS, DOC=DOC, audit_signals=audit_signals):
        daily, orders, signals, pilots = baseline.audit()
    req = read("requests")
    if req.duplicated([*DAY, "symbol"]).any() or req.duplicated([*DAY, "rank"]).any():
        raise ValueError("Duplicate proposal")
    rates = signals.set_index(DAY, verify_integrity=True).loc[pd.MultiIndex.from_frame(req[DAY])]
    for arm in ARMS:
        fraction = rates[arm].to_numpy()
        np.testing.assert_allclose(req[arm], req.A * (1 - fraction) + req.N * fraction, atol=1e-14, rtol=0)
    return daily, orders, signals, pilots, req


def outcomes(signals, pilots, orders, requests):
    """Tie realized P&L to the date and ticker, including an explicit open-lot flag."""
    path = pilots[pilots.offset == 20].copy()
    nav = path[list(e.SOLO)].sum(axis=1)
    path["forward5"] = nav.groupby(path.bp).shift(-4) / nav.groupby(path.bp).shift(1, fill_value=100000.0) - 1
    tags = signals[signals.offset == 20][[*DAY, "signal", "weak"]].merge(
        path[[*DAY, "forward5"]], on=DAY, validate="one_to_one"
    )
    requests = requests[requests.offset == 20].merge(tags, on=DAY, validate="many_to_one")
    orders = orders[orders.offset == 20]

    def lots(a):
        df = orders[orders.arm == a]
        opened = df[df.reason == "OPEN"][["bp", "day", "symbol", "qty"]].rename(columns={"day": "entry"})
        closed = df[df.pnl.notna()][["bp", "entry", "symbol", "pnl"]]
        return opened.merge(closed, on=["bp", "entry", "symbol"], how="left", validate="one_to_one")

    results = []
    for arm in "BCDUN":
        x = requests[requests[arm] > requests.A + 1e-12].copy()
        x["arm"] = arm
        x["restored"] = x[arm] - x.A
        x = x.merge(lots("A"), on=["bp", "entry", "symbol"], how="left", validate="one_to_one")
        x = x.merge(
            lots(arm), on=["bp", "entry", "symbol"], how="left", suffixes=("_base", "_new"), validate="one_to_one"
        )
        x["bought"] = x.qty_new.notna()
        x["reversal"] = np.where(x.forward5.isna(), np.nan, (x.forward5 < 0).astype(float))
        x["pnl_gap"] = x.pnl_new - x.pnl_base
        results.append(x.drop(columns=list(ARMS)))
    return pd.concat(results, ignore_index=True)


def summarize(events):
    rows = []
    for (bp, arm), x in events.groupby(["bp", "arm"]):
        days = x.drop_duplicates("entry")
        bought = x[x.bought]
        closed = bought[bought.pnl_gap.notna()]
        rows.append(
            {
                "bp": bp,
                "arm": arm,
                "days": len(days),
                "weak_days": int(days.weak.sum()),
                "evaluated": int(days.forward5.count()),
                "negative": int((days.forward5 < 0).sum()),
                "mean5": days.forward5.mean(),
                "buys": len(bought),
                "more_shares": int((bought.qty_new > bought.qty_base).sum()),
                "matched_closed": len(closed),
                "pnl_gap": closed.pnl_gap.sum(),
                "gap_reversal": closed.loc[closed.reversal == 1, "pnl_gap"].sum(),
                "gap_nonnegative": closed.loc[closed.reversal == 0, "pnl_gap"].sum(),
            }
        )
    return pd.DataFrame(rows)


def controls(frame):
    rows = []
    for bp, g in frame[frame.sessions == 40].groupby("bp"):
        end = g.pivot(index="offset", columns="arm", values="end")
        dd = g.pivot(index="offset", columns="arm", values="dd")
        for a in "BCDUN":
            for ref in ("A", "U", "N"):
                if ref == a:
                    continue
                rows.append(
                    {
                        "bp": bp,
                        "arm": a,
                        "ref": ref,
                        "less_dd": int((dd[a] > dd[ref]).sum()),
                        **check.prior.base.gaps(end[a], end[ref]),
                    }
                )
    return pd.DataFrame(rows)


def main():
    from scripts.research.us_e89_chart import plot
    from scripts.research.us_e89_sensitivity import sensitivity

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    daily, orders, signals, pilots, requests = audit()
    refs = check.read("horizons", source.DOC)
    external = refs[refs.arm.isin(["T", "E86-D", *e.REF])]
    frame = pd.concat([check.prior.base.prefixes(daily), external], ignore_index=True)
    with patch.object(baseline.review, "ARMS", ARMS):
        winners = baseline.review.capture(orders)
    summary = (
        winners.groupby(KEY)
        .agg(matched=("retained", "sum"), captured=("pnl", "sum"), top=("reference", "sum"))
        .reset_index()
    )
    retention = check.contributions(orders).merge(summary, on=KEY, validate="one_to_one")
    np.testing.assert_array_equal(retention.retained, retention.matched)
    retention["share"] = retention.captured / retention.top
    pairs, decision = check.compare(frame, retention)
    events = outcomes(signals, pilots, orders, requests)
    stress = sensitivity(events, requests, daily)
    plot(decision, stress, DOC / "e89.png")
    outputs = {
        "horizons": frame,
        "comparisons": pairs,
        "decision": decision,
        "contributions": retention,
        "winners": winners,
        "activity": summarize(events),
        "events": events,
        "sensitivity": stress,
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
        DOC / "e89.png",
        Path("scripts/research/us_e89_sensitivity.py"),
        Path("scripts/research/us_e89_chart.py"),
        Path("scripts/research/us_e89_review.py"),
        Path("tests/test_us_e89_reprise.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
