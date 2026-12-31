"""Audit every simulated lot, including stopped and still-open trades, without look-ahead in decisions."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e96_review as previous
from scripts.research.us_e96_review import baseline, check, impact
from scripts.research.us_e104_replay import ARMS, DOC, KEY, e, old, prior, read

LOT = [*KEY, "entry", "symbol"]
LIMIT = {"A": 10, "B": 5}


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
    first = groups.head(5).pivot(index=["offset", "bp", "date"], columns="arm", values="nav")
    np.testing.assert_array_equal(first.A, first.B)
    pd.testing.assert_frame_equal(signals, read("signals", prior.DOC), check_exact=True)
    req = read("requests")
    np.testing.assert_array_equal(req.A, req.B)
    frozen = read("requests", prior.DOC)
    pd.testing.assert_frame_equal(req.drop(columns="B"), frozen.drop(columns=["B", "C", "boost"]), check_exact=True)
    return daily, orders


def lots(daily, orders):
    calendar = daily[KEY + ["date"]].copy()
    calendar["idx"] = calendar.groupby(KEY).cumcount()
    opened = (
        orders[orders.reason == "OPEN"]
        .drop(columns="entry")
        .rename(columns={"day": "entry", "price": "buy", "qty": "shares"})
    )
    closed = orders[orders.pnl.notna()].rename(columns={"day": "exit", "price": "sale"})
    z = opened[LOT + ["buy", "shares", "stop"]].merge(
        closed[LOT + ["exit", "sale", "pnl", "holding_days", "reason", "entry_price"]],
        on=LOT,
        how="outer",
        validate="one_to_one",
    )
    z = z.merge(
        calendar.rename(columns={"date": "entry", "idx": "first"}),
        on=KEY + ["entry"],
        how="left",
        validate="many_to_one",
    )
    z = z.merge(
        calendar.rename(columns={"date": "exit", "idx": "last"}), on=KEY + ["exit"], how="left", validate="many_to_one"
    )
    done = z.exit.notna()
    if z["first"].isna().any() or not z["last"].notna().eq(done).all():
        raise ValueError("Unpaired lot")
    np.testing.assert_array_equal(z.loc[done, "entry_price"], z.loc[done, "buy"])
    np.testing.assert_array_equal(z.loc[done, "last"] - z.loc[done, "first"], z.loc[done, "holding_days"])
    np.testing.assert_allclose(z.stop, z.buy * 0.95, atol=0.005001, rtol=0)
    limit = z.arm.map(LIMIT)
    z["stopped"] = z.reason.isin(["STOP", "STOP_GAP"])
    if (
        not z.reason.eq("HORIZON_OPEN").eq(z.holding_days.eq(limit)).all()
        or not z.stopped.eq(done & z.holding_days.lt(limit)).all()
    ):
        raise ValueError("Incorrect exit age")
    if (z.loc[z.stopped, "sale"] > z.loc[z.stopped, "stop"] + 1e-8).any():
        raise ValueError("Stop filled too high")
    final = daily.groupby(KEY).tail(1).set_index(KEY).held.fillna("").map(lambda s: sorted(s.split()))
    actual = z[~done].groupby(KEY).symbol.agg(sorted).to_dict()
    if any(actual.get(key, []) != symbols for key, symbols in final.items()):
        raise ValueError("Unmatched open holdings")
    z["available"] = z.offset.map(old.horizon) - z["first"]
    if ((~done) & (z.available > limit)).any():
        raise ValueError("Overdue open position")
    return z


def marks(m, entry, symbol):
    """Report unlevered prices after splits. The intraday tape determines scheduled opens."""
    p = m.prices
    i, j = p.dates.get_loc(pd.Timestamp(entry)), p.cols[symbol]
    result = {}
    for name, k in [("close5", 4), ("open6", 5), ("open11", 10)]:
        if i + k >= len(p.dates) or p.dates[i + k] > pd.Timestamp("2026-10-16"):
            continue
        factor = p.split[i + 1 : i + k + 1, j]
        if not np.isfinite(factor).all() or (factor <= 0).any():
            raise ValueError("Invalid split")
        day = str(p.dates[i + k].date())
        if name == "close5":
            price = p.close[i + k, j]
        else:
            tape = m.t.get(day, {}).get(symbol)
            price = tape[0, 0] if tape is not None else p.open[i + k, j]
            result["fallback_" + name] = tape is None
        if np.isfinite(price) and price > 0:
            result[name] = price * factor.prod()
    return result


def enrich(m, z):
    keys = ["entry", "symbol"]
    rows = [
        {"entry": d, "symbol": s, **marks(m, d, s)}
        for d, s in z[keys].drop_duplicates().itertuples(index=False, name=None)
    ]
    z = z.merge(pd.DataFrame(rows), on=keys, how="left", validate="many_to_one")
    for field, n in [("close5", 5), ("open6", 6), ("open11", 11)]:
        z.loc[z.available < n, field] = np.nan
        z["ret_" + field] = z[field] / z.buy - 1
    for arm, field in [("A", "open11"), ("B", "open6")]:
        h = z[(z.arm == arm) & z.reason.eq("HORIZON_OPEN")]
        np.testing.assert_allclose(h.sale, h[field], atol=1e-8, rtol=0)
    return z


def diagnostic(z):
    stopped = z.stopped
    early = stopped & z.holding_days.lt(5)
    late = stopped & ~early
    early5 = early & z.close5.notna()
    seen = stopped & z.open11.notna()
    positive = z.close5.gt(z.buy)
    expired = z.reason.eq("HORIZON_OPEN")
    return {
        "buys": len(z),
        "open": int(z.exit.isna().sum()),
        "expired": int(expired.sum()),
        "stops": int(stopped.sum()),
        "gaps": int(z.reason.eq("STOP_GAP").sum()),
        "early": int(early.sum()),
        "late": int(late.sum()),
        "early_known": int(early5.sum()),
        "recovered": int((early5 & positive).sum()),
        "early_further_loss": int((early5 & z.close5.lt(z.sale)).sum()),
        "positive5": int(positive.sum()),
        "positive_then_stop": int((positive & late).sum()),
        "positive_then_loss": int((positive & late & z.pnl.lt(0)).sum()),
        "positive_then_expired_loss": int((positive & expired & z.pnl.lt(0)).sum()),
        "stops_known11": int(seen.sum()),
        "worse11": int((seen & z.open11.lt(z.sale)).sum()),
        "recovered11": int((seen & z.open11.gt(z.buy)).sum()),
        "stop_pnl": z.loc[stopped, "pnl"].sum(),
        "expiry_pnl": z.loc[expired, "pnl"].sum(),
        "early_worse_both": int((early5 & seen & z.close5.lt(z.sale) & z.open11.lt(z.sale)).sum()),
        "missing5": int(((z.available >= 5) & z.close5.isna()).sum()),
        "missing11": int(((z.available >= 11) & z.open11.isna()).sum()),
    }


def compare_lots(z):
    keys = ["offset", "bp", "entry", "symbol"]
    fields = ["shares", "exit", "pnl", "reason", "holding_days"]
    a, b = [z[z.arm == k][keys + fields] for k in ARMS]
    comp = a.merge(b, on=keys, how="outer", validate="one_to_one", suffixes=("_A", "_B"), indicator="match")
    summary = (
        comp.groupby(["offset", "bp", "match"], observed=True)
        .agg(
            entries=("entry", "size"),
            closed_A=("pnl_A", "count"),
            closed_B=("pnl_B", "count"),
            pnl_A=("pnl_A", "sum"),
            pnl_B=("pnl_B", "sum"),
        )
        .reset_index()
    )
    return comp, summary


def main():
    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    daily, orders = audit()
    z = lots(daily, orders)
    print("Validated purchases", len(z), flush=True)
    with threadpool_limits(limits=1):
        m, _ = old.r.inputs()
        panel = enrich(m, z)
        frame = check.prior.base.prefixes(daily)
    stats = pd.DataFrame([{**dict(zip(KEY, key, strict=True)), **diagnostic(g)} for key, g in panel.groupby(KEY)])
    comp, summary = compare_lots(panel)
    with patch.multiple(impact, PAIRS=("BA",), ARMS=ARMS):
        pairs = impact.paired(frame)
        disjoint = impact.paired(frame[frame.offset.isin(old.STARTS[::40]) & (frame.sessions == 40)])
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
    with patch.object(previous.review, "ARMS", ARMS):
        results = previous.review.decision(pairs, retention)
    outputs = {
        "horizons": frame,
        "paired": pairs,
        "disjoint": disjoint,
        "decision": results,
        "winners": winners,
        "contributions": retention,
        "lots": panel,
        "diagnostics": stats,
        "matches": comp,
        "entry_groups": summary,
    }
    for name, data in outputs.items():
        path = DOC / f"{name}.csv"
        data.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    passed = results.groupby("arm").passed.all()
    report["eligible"] = passed[passed].index.tolist()
    report["accounts"] = daily.groupby(KEY).ngroups
    for path in (DOC / "replay.json", Path("scripts/research/us_e104_review.py")):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "review.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
