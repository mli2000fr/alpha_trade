"""E100. Reconstruct the vote history, audit portfolios and measure subsequent stock returns."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e96_review as previous
from scripts.research.us_e96_review import baseline, check, decision, impact, stress
from scripts.research.us_e96_sensitivity import reprice, rolling
from scripts.research.us_e98_review import attribution
from scripts.research.us_e100_replay import ARMS, DAY, DOC, KEY, PILOTS, SHORT, VOTES, e, old, prior, read

CORE = ("BA", "CA", "DA", "UA", "RA")
PAIRS = CORE + ("BC", "CU", "BU", "DU", "BR", "CR", "DR", "CD")


def audit():
    with patch.multiple(baseline, ARMS=ARMS, DOC=DOC, audit_signals=previous.audit_signals):
        daily, orders, signals, pilots = baseline.audit()
    if len(signals) != len(pilots):
        raise ValueError("Missing pilot marks")
    pd.testing.assert_frame_equal(signals, read("signals", prior.DOC), check_exact=True)
    r = read("requests")
    frozen = read("requests", prior.DOC)
    expected = frozen.drop(columns=["C", "D", "R", "U"]).rename(columns={"B": "R"})
    pd.testing.assert_frame_equal(r[expected.columns], expected, check_exact=True)
    by_day = signals[signals.bp == 8].groupby("offset").signal.agg(list).to_dict()
    v = read("votes", VOTES).set_index(["offset", "signal", "symbol"]).votes.to_dict()
    p = read("selections", SHORT)
    p = p[p.arm.isin(PILOTS)].groupby(["trade_date", "symbol"]).arm.nunique().to_dict()
    histories = []
    for row in r.itertuples():
        dates = by_day[row.offset][max(row.completed - 9, 0) : row.completed + 1][::-1]
        if dates[0] != row.signal:
            raise ValueError("Wrong decision day")
        vs = [v.get((row.offset, d, row.symbol), 0) for d in dates[:4]]
        ps = [p.get((d, row.symbol), 0) for d in dates]

        def trend(xs):
            if len(xs) < 4:
                return 0
            if xs[0] < max(xs[1:4]):
                return -1
            return int(xs[0] > xs[1] > 0 and xs[1] >= xs[2] >= xs[3])

        long = 0
        if len(ps) == 10 and any(ps[:5]) and any(ps[5:]):
            a, b = sum(ps[5:]) / 5, sum(ps[:5]) / 5
            long = int(min(b, ps[0]) > a) - int(max(b, ps[0]) < a)
        histories.append(
            [*vs, *([np.nan] * (4 - len(vs))), *ps, *([np.nan] * (10 - len(ps))), trend(vs), trend(ps), long]
        )
    cols = [f"v{k}" for k in range(4)] + [f"p{k}" for k in range(10)] + ["dir_B", "dir_C", "dir_D"]
    np.testing.assert_array_equal(r[cols], histories)
    base = np.select([r.votes <= 2, r.votes == 3], [2, 3], default=4)
    for arm in "ABCDR":
        units = base if arm == "A" else 2 if arm == "R" else base + r["dir_" + arm]
        target = r.normal * np.where(r.widening, np.clip(units, 1, 4) / 4, 1)
        np.testing.assert_allclose(r[arm], target, atol=1e-14, rtol=0)
    np.testing.assert_allclose(r.groupby(DAY).C.sum(), r.groupby(DAY).U.sum(), atol=1e-14, rtol=0)
    if (r.U / r.normal).groupby([r[k] for k in DAY]).std().gt(1e-12).any():
        raise ValueError("Non-uniform budget")
    return daily, orders, r


def forward(prices, day, symbol):
    """Opening to fifth close. The entry price already reflects any opening split."""
    i, j = prices.dates.get_loc(pd.Timestamp(day)), prices.cols[symbol]
    after = slice(i, i + 5)
    o, c = prices.open[after, j], prices.close[after, j]
    splits = prices.split[i + 1 : i + 5, j]
    if len(c) != 5 or not np.isfinite([o, c]).all() or min(o.min(), c.min()) <= 0:
        return np.nan
    if np.any(np.abs(o[1:] * splits / c[:-1] - 1) > 0.45):
        return np.nan
    return c[-1] * splits.prod() / o[0] - 1


def evaluate(prices, r):
    panels = []
    alerts = r[(r.bp == 8) & r.widening]
    for scope, group, n in [("main", alerts[alerts.offset == 20], 178), ("rolling", alerts[alerts.completed < 40], 40)]:
        for arm, prefix, length in [("B", "v", 4), ("C", "p", 4), ("D", "p", 10)]:
            x = group[["offset", "completed", "entry", "symbol", "votes", "p0"]].copy()
            x["scope"], x["arm"] = scope, arm
            path = group[[prefix + str(k) for k in reversed(range(length))]].to_numpy()
            x["strict"] = (np.diff(path, axis=1) > 0).all(axis=1)
            x["present"] = (path > 0).all(axis=1)
            sign = group["dir_" + arm]
            x["state"] = np.select(
                [sign > 0, sign < 0, path[:, :-1].sum(axis=1) == 0], ["up", "down", "new"], default="other"
            )
            x["complete"] = x.completed <= n - 5
            panels.append(x)
    rows = pd.concat(panels, ignore_index=True)
    keys = ["entry", "symbol"]
    obs = rows.loc[rows.complete, keys].drop_duplicates()
    obs["ret5"] = [forward(prices, d, s) for d, s in obs.itertuples(index=False, name=None)]
    rows = rows.merge(obs, on=keys, how="left", validate="many_to_one")
    rows.loc[~rows.complete, "ret5"] = np.nan
    dims = ["scope", "arm", "votes", "state"]
    unique = rows.dropna(subset=["ret5"]).drop_duplicates(dims + keys)
    stats = (
        unique.groupby(dims)
        .agg(
            n=("symbol", "size"),
            days=("entry", "nunique"),
            positive=("ret5", lambda g: (g > 0).sum()),
            mean=("ret5", "mean"),
            median=("ret5", "median"),
        )
        .reset_index()
    )
    return rows, stats


def matched_counts(paths):
    """Exploratory breakdown controlling for both current counts, one date-symbol per cell."""
    dims = ["scope", "arm", "votes", "p0", "state"]
    cases = paths.loc[paths.arm.isin(["C", "D"]) & paths.state.isin(["up", "down"])].dropna(subset=["ret5"])
    unique = cases.drop_duplicates([*dims, "entry", "symbol"])
    groups = (
        unique.groupby(dims)
        .agg(
            n=("symbol", "size"),
            days=("entry", "nunique"),
            positive=("ret5", lambda g: (g > 0).sum()),
            mean=("ret5", "mean"),
            median=("ret5", "median"),
        )
        .reset_index()
    )
    return groups[groups.groupby(dims[:-1]).state.transform("size") == 2]


def main():
    from scripts.research.us_e100_chart import plot

    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with threadpool_limits(limits=1):
        daily, orders, r = audit()
        frame = check.prior.base.prefixes(daily)
        m, raw = old.r.inputs()
        paths, stats = evaluate(m.prices, r)
        omissions = reprice(m, raw, r, read("accounts"))
        cancelled = rolling(m, raw, r, frame)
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
    plot(pairs, frame, DOC / "e100.png")
    outputs = {
        "paths": paths,
        "forward": stats,
        "matched_counts": matched_counts(paths),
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
        DOC / "e100.png",
        *Path("scripts/research").glob("us_e100_*.py"),
        Path("tests/test_us_e100_trajectoire.py"),
    ):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
