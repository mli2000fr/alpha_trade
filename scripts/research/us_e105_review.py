"""E105. Verify stops from five-minute bars. Separate effects on original entries and portfolio paths."""

import json
from functools import cache
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e96_review as previous
from scripts.research.us_e96_review import baseline, check, impact
from scripts.research.us_e105_replay import ARMS, DOC, KEY, e, old, prior, read

LOT = [*KEY, "entry", "symbol"]
PAIRS = ("BA", "CA", "DA", "CB", "DB", "DC")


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
    for arm in ARMS[1:]:
        np.testing.assert_array_equal(first.A, first[arm])
    pd.testing.assert_frame_equal(signals, read("signals", prior.DOC), check_exact=True)
    req = read("requests")
    for arm in ARMS[1:]:
        np.testing.assert_array_equal(req.A, req[arm])
    frozen = read("requests", prior.DOC)
    pd.testing.assert_frame_equal(req.drop(columns=["C", "D"]), frozen, check_exact=True)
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
        closed[LOT + ["exit", "sale", "pnl", "holding_days", "reason", "entry_price", "minute"]],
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
    limit = 10
    z["stopped"] = z.reason.isin(["STOP", "STOP_GAP"])
    if (
        not z.reason.eq("HORIZON_OPEN").eq(z.holding_days.eq(limit)).all()
        or not z.stopped.eq(done & z.holding_days.lt(limit)).all()
    ):
        raise ValueError("Incorrect exit age")
    final = daily.groupby(KEY).tail(1).set_index(KEY).held.fillna("").map(lambda s: sorted(s.split()))
    actual = z[~done].groupby(KEY).symbol.agg(sorted).to_dict()
    if any(actual.get(key, []) != symbols for key, symbols in final.items()):
        raise ValueError("Unmatched open holdings")
    z["available"] = z.offset.map(old.horizon) - z["first"]
    if ((~done) & (z.available > limit)).any():
        raise ValueError("Overdue open position")
    return z


def quote(tape, stop, age):
    if age == 10:
        return "HORIZON_OPEN", float(tape[0, 0]), 0
    hits = np.flatnonzero(tape[:, 1] <= stop)
    if not len(hits):
        return None
    bar = int(hits[0])
    px = float(tape[bar, 0])
    if px <= stop:
        return "STOP_GAP", px, 5 * bar
    return "STOP", stop, 5 * (bar + 1)


def trace(m):
    prices = m.prices
    dates = [str(d.date()) for d in prices.dates]
    indices = {d: i for i, d in enumerate(dates)}

    @cache
    def path(entry, symbol, buy, initial, days, arm):
        start = indices[entry]
        stop = initial
        review = None
        for age in range(days):
            day = dates[start + age]
            sale = quote(m.t[day][symbol], stop, age)
            if sale is not None:
                return review, (day, *sale)
            if age == 4:
                j = prices.cols[symbol]
                close = float(prices.close[start + 4, j])
                if close > buy and arm != "A":
                    # Independent check, retaining the archived cent rounding.
                    value = {"B": buy * 0.975, "C": buy, "D": (close + buy) * 0.5}[arm]
                    stop = max(initial, round(float(value), 2))
                review = (day, close, stop)
        return review, None

    return path


def verify_lots(z, m):
    logs = read("reviews").set_index(LOT, verify_integrity=True)
    records = logs.to_dict("index")
    lookup = trace(m)
    fixed = []
    for row in z.itertuples():
        key = tuple(getattr(row, k) for k in LOT)
        args = (row.entry, row.symbol, row.buy, row.stop, min(row.available, 11))
        check5, trade = lookup(*args, row.arm)
        log = records.pop(key, None)
        if (log is None) != (check5 is None):
            raise ValueError(f"Incorrect review timing {key}")
        if log is not None and (log["decision"], log["close5"], log["level"], log["buy"], log["previous"]) != (
            *check5,
            row.buy,
            row.stop,
        ):
            raise ValueError(f"Incorrect stop {key}")
        if trade is None:
            if pd.notna(row.exit):
                raise ValueError(f"Unexpected exit {key}")
        elif trade != (row.exit, row.reason, row.sale, row.minute):
            raise ValueError(f"Exit mismatch {key}: {trade} vs {row.exit, row.reason, row.sale, row.minute}")
        if row.arm != "A" or check5 is None or check5[1] <= row.buy:
            continue
        for arm in ARMS[1:]:
            review, other = lookup(*args, arm)
            if trade and not other:
                raise ValueError("A tighter stop cannot extend the holding")
            fixed.append(
                {
                    "offset": row.offset,
                    "bp": row.bp,
                    "arm": arm,
                    "entry": row.entry,
                    "symbol": row.symbol,
                    "buy": row.buy,
                    "close5": check5[1],
                    "level": review[2],
                    "exit_A": row.exit,
                    "sale_A": row.sale,
                    "reason_A": row.reason,
                    "pnl_A": row.pnl,
                    "exit": other[0] if other else None,
                    "reason": other[1] if other else None,
                    "sale": other[2] if other else np.nan,
                    "changed": other != trade,
                    "price_gain": (other[2] - row.sale) / row.buy if trade else np.nan,
                }
            )
    if records:
        raise ValueError("Reviews without matching lots")
    z = z.merge(logs.reset_index()[LOT + ["decision", "level", "close5"]], how="left", on=LOT, validate="one_to_one")
    z["raised"] = z.level > z.stop
    return z, pd.DataFrame(fixed)


def compare_lots(z):
    keys = ["offset", "bp", "entry", "symbol"]
    fields = ["shares", "exit", "pnl", "reason", "holding_days", "raised", "sale", "buy"]
    ref = z[z.arm == "A"][keys + fields]
    rows = []
    for arm in ARMS[1:]:
        g = z[z.arm == arm][keys + fields]
        x = ref.merge(g, on=keys, how="outer", validate="one_to_one", suffixes=("_A", ""), indicator="match")
        rows.append(x.assign(arm=arm))
    comp = pd.concat(rows, ignore_index=True)
    summary = (
        comp.groupby([*KEY, "match"], observed=True)
        .agg(
            entries=("entry", "size"),
            closed_A=("pnl_A", "count"),
            closed=("pnl", "count"),
            pnl_A=("pnl_A", "sum"),
            pnl=("pnl", "sum"),
        )
        .reset_index()
    )
    return comp, summary


def stats(z):
    closed = z[z.pnl.notna()]
    return {
        "buys": len(z),
        "reviews": int(z.level.notna().sum()),
        "raised": int(z.raised.sum()),
        "raised_stops": int((closed.raised & closed.stopped).sum()),
        "raised_gaps": int((closed.raised & closed.reason.eq("STOP_GAP")).sum()),
        "raised_losses": int((closed.raised & closed.pnl.lt(0)).sum()),
        "open": len(z) - len(closed),
        "stops": int(closed.stopped.sum()),
        "realized": closed.pnl.sum(),
    }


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
        panel, fixed = verify_lots(z, m)
        frame = check.prior.base.prefixes(daily)
    diagnostics = pd.DataFrame([{**dict(zip(KEY, key, strict=True)), **stats(g)} for key, g in panel.groupby(KEY)])
    comp, summary = compare_lots(panel)
    with patch.multiple(impact, PAIRS=PAIRS, ARMS=ARMS):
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
        "diagnostics": diagnostics,
        "fixed_entries": fixed,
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
    for path in (DOC / "replay.json", Path("scripts/research/us_e105_review.py")):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "review.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(report["accounts"], report["eligible"])


if __name__ == "__main__":
    main()
