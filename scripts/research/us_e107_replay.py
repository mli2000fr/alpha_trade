"""E107. Apply vote filters only when consuming an early exit slot."""

import json
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e100_replay as history
from scripts.research import us_e106_replay as prior

DOC = Path("doc/backtesting/us_e107_remplacement_20261230")
ARMS = tuple("ABCD")
e, old, engine, KEY = prior.e, prior.old, prior.engine, prior.KEY


def read(name, folder=DOC):
    return prior.read(name, folder)


def allowed(mode, votes, growing):
    if mode not in ARMS or votes not in range(1, 6):
        raise ValueError("Invalid replacement")
    return {"A": True, "B": votes >= 3, "C": votes >= 4, "D": bool(growing)}[mode]


def features(req, signals, votes):
    calendar = signals.loc[signals.bp == 8, ["offset", "entry", "signal", "completed"]].reset_index(drop=True)
    pd.testing.assert_frame_equal(calendar, signals.loc[signals.bp == 18, calendar.columns].reset_index(drop=True))
    if (
        not calendar.completed.eq(calendar.groupby("offset").cumcount()).all()
        or not (calendar.signal < calendar.entry).all()
        or not (calendar.completed.eq(0) | calendar.signal.eq(calendar.groupby("offset").entry.shift())).all()
    ):
        raise ValueError("Invalid decision clock")
    panel = votes.merge(calendar, on=["offset", "entry", "signal"], how="left", validate="many_to_one")
    if panel.completed.isna().any() or not ((panel[history.PILOTS] > 0).sum(axis=1) == panel.votes).all():
        raise ValueError("Invalid pilot counts")
    v = panel.set_index(["offset", "completed", "symbol"], verify_integrity=True).votes
    r = req.copy()
    for lag in range(4):
        idx = pd.MultiIndex.from_arrays([r.offset, r.completed - lag, r.symbol])
        x = np.where(r.completed < lag, np.nan, v.reindex(idx, fill_value=0).to_numpy())
        if lag in (0, 1):
            np.testing.assert_array_equal(x, r.votes if lag == 0 else r.v1)
        r["v" + str(lag)] = x
    r["growing"] = (r.v3 <= r.v2) & (r.v2 <= r.v1) & (r.v1 > 0) & (r.v1 < r.v0)
    r["D"] = r.A
    return r


class SelectiveBook(prior.prior.ProtectedBook):
    def __init__(self, *args, mode, support, locks, ledger, attempts, **kw):
        super().__init__(*args, arm="B", **kw)
        self.mode = mode
        self.support = support
        self.attempts = attempts
        self.locks = locks
        self.ledger = ledger
        self.pending = {}
        self.initial = {}

    def settle(self, day, i, prices, tape, n, dividends, targets):
        start = len(self.orders)
        first = len(self.log)
        before = self.held.copy()
        datestr = str(day)
        previous = list(self.pending)

        def release(symbol, when):
            row = self.pending.pop(symbol)
            row.update(released=datestr, timing=when)

        for s in previous:
            lock = self.pending[s]
            if i == lock["expiry"] or tape[s[1]][0, 0] <= lock["initial"]:
                release(s, "open")

        def register(order):
            s = order["symbol"]
            if order["reason"] not in ("STOP", "STOP_GAP") or s not in before:
                return
            lot = before[s]
            original = self.initial[s]
            if lot["stop"] <= original or tape[s][0, 0] <= original:
                return
            row = {
                **self.meta,
                "entry": lot["entry"],
                "symbol": s,
                "sold": datestr,
                "minute": order["minute"],
                "expiry": lot["index"] + 10,
                "initial": original,
                "net": order["price"] * order["qty"] * (1 - self.fee),
                "released": None,
                "replacement": None,
                "timing": None,
                "openings": 0,
            }
            self.pending[lot["entry"], s] = row
            self.locks.append(row)

        # The engine calls mixed.execute after gap exits and before processing purchases.
        execute = self.mixed.execute
        locked = 0.0

        def at_open(book, day, marks, unpaid):
            nonlocal locked
            for order in self.orders[start:]:
                register(order)
            for row in self.pending.values():
                row["openings"] += 1
            locked = sum(row["net"] for row in self.pending.values())
            execute(book, day, marks, unpaid)
            if locked and book.cash < locked - 1e-6:
                raise ValueError("Mixed protection spent reserved cash")

        def requests():
            nonlocal locked
            for rank, (s, w) in enumerate(targets.items(), 1):
                if len(self.held) >= self.config.positions:
                    break
                if s in before or s in self.held or s not in prices:
                    continue
                if len(self.held) + len(self.pending) < self.config.positions:
                    yield s, w
                    continue
                if not self.count.allow_entry(s, day, "buy") or self.loss.is_blacklisted(s, day, "buy"):
                    continue
                key = next(iter(self.pending))
                votes, growing = self.support[datestr, s]
                ok = allowed(self.mode, votes, growing)
                row = {
                    **self.meta,
                    "date": datestr,
                    "rank": rank,
                    "symbol": s,
                    "origin": key[1],
                    "entry": key[0],
                    "votes": votes,
                    "growing": growing,
                    "allowed": ok,
                    "filled": False,
                    "held": len(self.held),
                    "pending": len(self.pending),
                }
                self.attempts.append(row)
                if not ok:
                    continue
                yield s, w
                if s in self.held:
                    row["filled"] = True
                    lock = self.pending[key]
                    lock["replacement"] = s
                    release(key, "filled")
                    locked = sum(item["net"] for item in self.pending.values())

        with patch.object(self.mixed, "execute", at_open):
            bought = super().settle(day, i, prices, tape, n, dividends, SimpleNamespace(items=requests))
        for row in self.log[first:]:
            row["arm"] = self.mode
        new = self.orders[start:]
        for order in new:
            if order["reason"] == "OPEN":
                self.initial[order["symbol"]] = order["stop"]
        intraday = [o for o in new if o["reason"] in ("STOP", "STOP_GAP") and o["minute"] > 0]
        slots = (
            len(self.held)
            + len(intraday)
            + sum(o["reason"] == "STOP_GAP" and o["minute"] == 0 and o["entry"] == datestr for o in new)
        )
        # Reconstruct the cash just after purchases, before intraday sales.
        cash = (
            self.cash
            + self.last_interest
            - sum(
                o["price"] * o["qty"] * (1 - self.fee)
                for o in new
                if o in intraday or (o["reason"] == "STOP_GAP" and o["entry"] == datestr)
            )
        )
        if slots + len(self.pending) > self.config.positions or (locked and cash < locked - 1e-6):
            raise ValueError(f"Reservation breach {day}: {cash} vs {locked}")
        self.ledger.append(
            {
                **self.meta,
                "date": datestr,
                "reserved": locked,
                "slots": len(self.pending),
                "invested_slots": slots,
                "cash_after_buys": cash,
                "symbols": " ".join(sorted(k[1] for k in self.pending)),
            }
        )
        for order in intraday:
            register(order)
        for s in list(self.pending):
            if tape[s[1]][:, 1].min() <= self.pending[s]["initial"]:
                release(s, "session")
        return bought


def replay(m, raw, signals, req):
    simulate = e.engine.simulate
    log, locks, ledger, attempts = [], [], [], []
    support = {}
    for r in req.itertuples():
        support.setdefault((r.offset, r.bp), {})[r.entry, r.symbol] = (r.votes, r.growing)

    def follower(days, plans, arm, bp, period, offset, data):
        kw = {"prices": m.prices, "log": log, "meta": {"bp": bp, "offset": offset, "arm": arm}}
        factory = partial(
            SelectiveBook, mode=arm, support=support[offset, bp], locks=locks, ledger=ledger, attempts=attempts, **kw
        )
        with patch.object(e.engine, "Book", factory):
            return simulate(days, plans, arm, bp, period, offset, data)

    with patch.object(engine, "ARMS", ARMS), patch.object(e.engine, "simulate", follower):
        data = engine.replay(m, raw, signals, req)
    return {**data, "reviews": log, "locks": locks, "ledger": ledger, "attempts": attempts}


def verify(data):
    for name in ("daily", "orders", "plans", "accounts", "reviews"):
        actual = pd.DataFrame(data[name])
        ref = read(name, prior.DOC)
        ref = ref[ref.arm == "B"].assign(arm="A")

        def control(x):
            out = x[x.arm.eq("A")].reset_index(drop=True)
            for column in ("held", "previous", "excluded"):
                if column in out:
                    out[column] = out[column].astype("string").fillna("")
            return out

        pd.testing.assert_frame_equal(control(actual)[ref.columns], control(ref), rtol=0, atol=1e-7)
    return int(pd.DataFrame(data["daily"]).arm.eq("A").sum())


def main():
    manifests = [prior.DOC / "manifest.json", history.DOC / "manifest.json"]
    files = [
        *manifests,
        DOC / "protocole.md",
        Path("scripts/research/us_e107_replay.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("backtesting/winner_mixed.py"),
    ]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    signals = read("signals", prior.DOC)
    req = read("requests", prior.DOC)
    req = features(req, signals, read("votes", history.VOTES))
    cols = ["offset", "bp", "signal", "entry", "symbol", "rank", "votes", "A", "v0", "v1", "v2", "v3"]
    frozen = read("requests", history.DOC)
    pd.testing.assert_frame_equal(req[cols], frozen[cols], check_exact=True)
    np.testing.assert_array_equal(req.growing, frozen.dir_B == 1)
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        data = replay(m, raw, signals, req)
    matched = verify(data)
    for name, rows in {**data, "signals": signals, "requests": req}.items():
        path = DOC / f"{name}.csv"
        pd.DataFrame(rows).to_csv(path, index=False)
        files.append(path)
    report = {"matched": matched, "sha256": {p.as_posix(): e.digest(p) for p in files}}
    (DOC / "replay.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Matched", matched)


if __name__ == "__main__":
    main()
