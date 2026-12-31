"""E106. Verify each delayed release against the original stop on the same purchase."""

import json
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e105_review as ref
from scripts.research.us_e105_review import check, impact, previous
from scripts.research.us_e106_replay import ARMS, DOC, KEY, e, old, prior, read

PAIRS = ("BA", "CA", "BC", "CB")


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
    pd.testing.assert_frame_equal(req, frozen.drop(columns="D"), check_exact=True)
    return daily, orders


def verify(z, m, orders):
    trace = ref.trace(m)
    reviews = read("reviews").set_index(ref.LOT, verify_integrity=True).to_dict("index")
    key = ["offset", "bp", "entry", "symbol"]
    locks = read("locks").set_index(key, verify_integrity=True).to_dict("index")
    sells = orders[(orders.arm == "C") & orders.pnl.notna()].set_index(key, verify_integrity=True).qty.to_dict()
    expected = defaultdict(dict)
    dates = [str(d.date()) for d in m.prices.dates]
    loc = {d: i for i, d in enumerate(dates)}
    checks = []
    for r in z.itertuples():
        arm = "A" if r.arm == "A" else "B"
        args = (r.entry, r.symbol, r.buy, r.stop, min(r.available, 11))
        check5, exit = trace(*args, arm)
        log = reviews.pop(tuple(getattr(r, k) for k in ref.LOT), None)
        if (check5 is None) != (log is None) or (
            log
            and (*check5, r.stop, r.buy) != (log["decision"], log["close5"], log["level"], log["previous"], log["buy"])
        ):
            raise ValueError(f"Incorrect review {r}")
        if (not exit and pd.notna(r.exit)) or (exit and exit != (r.exit, r.reason, r.sale, r.minute)):
            raise ValueError(f"Incorrect sale {r}")
        if r.arm != "C" or not r.stopped or not check5 or check5[-1] <= r.stop:
            continue
        _, shadow = trace(*args, "A")
        end = loc[shadow[0]] if shadow else loc[r.entry] + r.available
        start = loc[r.exit] + int(r.minute != 0)
        if shadow and shadow[3] > 0:
            end += 1
        k = (r.offset, r.bp, r.entry, r.symbol)
        if end < start:
            raise ValueError("Premature release")
        amount = r.sale * sells[k] * (1 - r.bp / 10000)
        for day in dates[start:end]:
            busy = expected[r.offset, r.bp, day]
            if r.symbol in busy:
                raise ValueError("Duplicate reservation")
            busy[r.symbol] = amount
        lock = locks.pop(k, None)
        if lock:
            released = None if pd.isna(lock["released"]) else lock["released"]
            if (
                released != (shadow[0] if shadow else None)
                or lock["sold"] != r.exit
                or lock["openings"] != end - start
                or abs(lock["net"] - amount) > 1e-7
                or (shadow and lock["timing"] != ("open" if shadow[3] == 0 else "session"))
            ):
                raise ValueError(f"Incorrect lock {lock}")
        elif end != start:
            raise ValueError("Missing reservation")
        checks.append(
            dict(
                zip(key, k, strict=True),
                sale=r.exit,
                actual=r.sale,
                original=shadow[0] if shadow else None,
                original_price=shadow[2] if shadow else None,
                openings=end - start,
                net=amount,
            )
        )
    if reviews or locks:
        raise ValueError("Unmatched logs")
    ledger = read("ledger")
    opened = z[z.arm == "C"].groupby(["offset", "bp", "entry"]).symbol.agg(set).to_dict()
    if ledger.duplicated(["offset", "bp", "date"]).any() or len(ledger) != sum(old.horizon(i) for i in old.STARTS) * 2:
        raise ValueError("Ledger coverage")
    for row in ledger.itertuples():
        k = (row.offset, row.bp, row.date)
        busy = expected.pop(k, {})
        if (
            row.slots != len(busy)
            or abs(row.reserved - sum(busy.values())) > 1e-7
            or row.invested_slots + row.slots > 5
            or (
                busy
                and (
                    set(row.symbols.split()) != set(busy)
                    or row.cash_after_buys + 1e-6 < row.reserved
                    or set(busy) & opened.get(k, set())
                )
            )
        ):
            raise ValueError(f"Incorrect reservation {row}")
    if expected:
        raise ValueError("Reservations outside the account")
    return pd.DataFrame(checks)


def preference(pairs):
    rows = []
    for (arm, bp), g in pairs[(pairs.ref != "A")].groupby(["arm", "bp"]):
        p = g.set_index("sessions")
        w = p.loc[40]
        long = p.loc[[78, 84, 178], "wins"].sum()
        passes = (
            w.wins >= 70
            and w["median"] > 0
            and long >= 2
            and p.loc[178, "mean"] > 0
            and p.loc[178, "median_dd_gain"] >= 0
        )
        rows.append({"arm": arm, "bp": bp, "long_wins": long, "wins": w.wins, "median": w["median"], "passed": passes})
    return pd.DataFrame(rows)


def summarize(frame):
    p = frame.pivot(index=["offset", "start", "last", "sessions", "bp"], columns="arm", values="end")
    return p.assign(C_A=p.C - p.A, B_C=p.B - p.C, B_A=p.B - p.A).reset_index()


def main():
    report = json.loads((DOC / "replay.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    daily, orders = audit()
    z = ref.lots(daily, orders)
    with threadpool_limits(limits=1):
        m, _ = old.r.inputs()
        checks = verify(z, m, orders)
        frame = check.prior.base.prefixes(daily)
    with patch.multiple(impact, PAIRS=PAIRS, ARMS=ARMS):
        pairs = impact.paired(frame)
        disjoint = impact.paired(frame[frame.offset.isin(old.STARTS[::40]) & (frame.sessions == 40)])
    retention = check.contributions(orders)
    with patch.object(previous.review, "ARMS", ARMS):
        results = previous.review.decision(pairs, retention)
    pref = preference(pairs)
    effects = summarize(frame)
    holdings = z.pivot(index=["offset", "bp", "entry", "symbol"], columns="arm", values="shares").reset_index()
    outputs = {
        "horizons": frame,
        "paired": pairs,
        "disjoint": disjoint,
        "contributions": retention,
        "decision": results,
        "preference": pref,
        "effects": effects,
        "lots": z,
        "entries": holdings,
        "shadow": checks,
    }
    for name, data in outputs.items():
        path = DOC / f"{name}.csv"
        data.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    for path in (DOC / "replay.json", Path("scripts/research/us_e106_review.py")):
        report["sha256"][path.as_posix()] = e.digest(path)
    passed = pref.groupby("arm").passed.all()
    report.update(
        accounts=daily.groupby(KEY).ngroups,
        purchases=len(z),
        preferred=passed[passed].index.tolist(),
        checked_stops=len(checks),
    )
    (DOC / "review.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(len(z), len(checks), pref)


if __name__ == "__main__":
    main()
