"""E107. Rebuild shadow exits and verify every early replacement and reservation."""

import json
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e105_review as ref
from scripts.research.us_e105_review import check, impact, previous
from scripts.research.us_e107_replay import ARMS, DOC, KEY, e, old, prior, read

PAIRS = ("BA", "CA", "DA", "BC", "BD", "CD", "AT", "BT", "CT", "DT")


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
    pd.testing.assert_frame_equal(req[frozen.columns], frozen, check_exact=True)
    return daily, orders


def verify(z, m, orders):
    trace = ref.trace(m)
    reviews = read("reviews").set_index(ref.LOT, verify_integrity=True).to_dict("index")
    key = ref.LOT
    locks = read("locks").set_index(key, verify_integrity=True).to_dict("index")
    sells = orders[orders.pnl.notna()].set_index(key, verify_integrity=True).qty.to_dict()
    expected = defaultdict(dict)
    dates = [str(d.date()) for d in m.prices.dates]
    loc = {d: i for i, d in enumerate(dates)}
    checks = []
    for r in z.itertuples():
        arm = "B"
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
        if not r.stopped or not check5 or check5[-1] <= r.stop:
            continue
        _, shadow = trace(*args, "A")
        end = loc[shadow[0]] + int(shadow[3] > 0) if shadow else loc[r.entry] + r.available
        start = loc[r.exit] + int(r.minute != 0)
        k = tuple(getattr(r, col) for col in key)
        amount = r.sale * sells[k] * (1 - r.bp / 10000)
        lock = locks.pop(k, None)
        filled = False
        if lock:
            released = None if pd.isna(lock["released"]) else lock["released"]
            filled = lock["timing"] == "filled"
            if lock["sold"] != r.exit or abs(lock["net"] - amount) > 1e-7:
                raise ValueError(f"Incorrect proceeds {lock}")
            if filled:
                if not start <= loc[released] < end:
                    raise ValueError(f"Out-of-window purchase {lock}")
                end = loc[released]
            elif released != (shadow[0] if shadow else None) or (
                shadow and lock["timing"] != ("open" if shadow[3] == 0 else "session")
            ):
                raise ValueError(f"Wrong release {lock}")
            if lock["openings"] != end - start + int(filled):
                raise ValueError(f"Opening count {lock}")
        elif end != start:
            raise ValueError("Missing reservation")
        for day in dates[start:end]:
            expected[(*k[:3], day)][k[3:]] = amount
        checks.append(
            dict(
                zip(key, k, strict=True),
                sale=r.exit,
                actual=r.sale,
                original=shadow[0] if shadow else None,
                original_price=shadow[2] if shadow else None,
                unfilled_openings=end - start,
                net=amount,
                filled=filled,
            )
        )
    if reviews or locks:
        raise ValueError("Unmatched logs")
    ledger = read("ledger")
    if ledger.duplicated([*KEY, "date"]).any() or len(ledger) != sum(old.horizon(i) for i in old.STARTS) * 2 * len(
        ARMS
    ):
        raise ValueError("Ledger coverage")
    for row in ledger.itertuples():
        busy = expected.pop(tuple(getattr(row, c) for c in [*KEY, "date"]), {})
        if (
            row.slots != len(busy)
            or abs(row.reserved - sum(busy.values())) > 1e-7
            or row.invested_slots + row.slots > 5
            or (
                busy
                and (
                    sorted(row.symbols.split()) != sorted(k[-1] for k in busy)
                    or row.cash_after_buys + 1e-6 < row.reserved
                )
            )
        ):
            raise ValueError(f"Incorrect ledger {row}")
    if expected:
        raise ValueError("Reservations outside the account")
    return pd.DataFrame(checks)


def replacements(z):
    attempts = read("attempts")
    keys = [*KEY, "date", "symbol"]
    if attempts.duplicated(keys).any() or not (attempts.held + attempts.pending == 5).all():
        raise ValueError("Ordinary slot filtered")
    req = read("requests").rename(columns={"entry": "date"})
    k = ["offset", "bp", "date", "symbol", "rank", "votes", "growing"]
    obs = attempts.merge(req[k + ["signal", "v3", "v2", "v1"]], on=k, how="left", validate="many_to_one")
    if obs.signal.isna().any() or not (obs.signal < obs.date).all():
        raise ValueError("Absent vote record")
    votes = obs.votes
    rising = (obs.v3 <= obs.v2) & (obs.v2 <= obs.v1) & obs.v1.between(1, 4) & (obs.v1 < votes)
    expected = (
        (obs.arm == "A")
        | ((obs.arm == "B") & (votes >= 3))
        | ((obs.arm == "C") & (votes >= 4))
        | ((obs.arm == "D") & rising)
    )
    np.testing.assert_array_equal(expected, obs.allowed)
    if (obs.filled & ~obs.allowed).any():
        raise ValueError("Forbidden replacement")
    locks = (
        read("locks")
        .query("timing=='filled'")
        .rename(columns={"released": "date", "symbol": "origin", "replacement": "symbol"})
    )
    pair = keys + ["origin", "entry"]
    if (
        set(map(tuple, locks[pair].values)) != set(map(tuple, obs[obs.filled][pair].values))
        or len(locks) != obs.filled.sum()
    ):
        raise ValueError("Unmatched released slots")
    fills = z.rename(columns={"entry": "date"})[keys + ["shares", "pnl", "exit", "reason"]]
    result = obs.merge(fills, on=keys, how="left", validate="one_to_one")
    np.testing.assert_array_equal(result.filled, result.shares.notna())
    return result


def compare(frame):
    prior_frame = read("horizons", prior.DOC).query("arm=='C'").assign(arm="T")
    combined = pd.concat([frame, prior_frame], ignore_index=True)
    equity = combined.pivot(index=["offset", "sessions", "bp", "start", "last"], columns="arm", values="end")
    if equity.isna().any().any():
        raise ValueError("Different horizons")
    with patch.multiple(impact, PAIRS=PAIRS, ARMS=(*ARMS, "T")):
        pairs = impact.paired(combined)
        disjoint = impact.paired(combined[combined.offset.isin(old.STARTS[::40]) & (combined.sessions == 40)])
    return pairs, disjoint, equity.reset_index()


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
    pairs, disjoint, effects = compare(frame)
    attempts = replacements(z)
    retention = check.contributions(orders)
    with patch.object(previous.review, "ARMS", ARMS):
        results = previous.review.decision(pairs, retention)

    holdings = z.pivot(index=["offset", "bp", "entry", "symbol"], columns="arm", values="shares").reset_index()
    outputs = {
        "horizons": frame,
        "paired": pairs,
        "disjoint": disjoint,
        "contributions": retention,
        "decision": results,
        "replacements": attempts,
        "effects": effects,
        "lots": z,
        "entries": holdings,
        "shadow": checks,
    }
    for name, data in outputs.items():
        path = DOC / f"{name}.csv"
        data.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    for path in (DOC / "replay.json", Path("scripts/research/us_e107_review.py")):
        report["sha256"][path.as_posix()] = e.digest(path)
    passed = results.groupby("arm").passed.all()
    report.update(
        accounts=daily.groupby(KEY).ngroups,
        purchases=len(z),
        preferred=passed[passed].index.tolist(),
        checked_stops=len(checks),
    )
    (DOC / "review.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(len(z), len(checks), results)


if __name__ == "__main__":
    main()
