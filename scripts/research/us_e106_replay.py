"""E106. Keep the proceeds and slot of an early exit idle until its original exit."""

import json
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e105_replay as prior

DOC = Path("doc/backtesting/us_e106_reinvestissement_20261230")
ARMS = tuple("ABC")
e, old, engine, KEY = prior.e, prior.old, prior.engine, prior.KEY


def read(name, folder=DOC):
    return prior.read(name, folder)


class ReservedBook(prior.ProtectedBook):
    def __init__(self, *args, locks, ledger, **kw):
        super().__init__(*args, arm="B", **kw)
        self.locks = locks
        self.ledger = ledger
        self.pending = {}
        self.initial = {}

    def settle(self, day, i, prices, tape, n, dividends, targets):
        start = len(self.orders)
        first = len(self.log)
        before = self.held.copy()
        datestr = str(day)
        previous = set(self.pending)

        def release(symbol, when):
            row = self.pending.pop(symbol)
            row.update(released=datestr, timing=when)

        for s in previous:
            lock = self.pending[s]
            if i == lock["expiry"] or tape[s][0, 0] <= lock["initial"]:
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
                "timing": None,
                "openings": 0,
            }
            self.pending[s] = row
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
            # Retain reserved cash in NAV, exclude it from the mixed restore budget.
            if not locked:
                return execute(book, day, marks, unpaid)
            book.cash -= locked
            execute(book, day, marks, unpaid + locked)
            book.cash += locked

        def requests():
            for s, w in targets.items():
                if s in previous or s in self.pending:
                    continue
                if locked:
                    if len(self.held) + len(self.pending) >= self.config.positions:
                        break
                    available = self.cash - locked
                    if available < 50:
                        break
                    eq = (
                        self.cash
                        + sum(v for _, v in self.claims)
                        + sum(tape[k][0, 0] * lot["qty"] for k, lot in self.held.items())
                    )
                    w = min(w, available / ((1 + self.fee) * eq))
                yield s, w

        with patch.object(self.mixed, "execute", at_open):
            bought = super().settle(day, i, prices, tape, n, dividends, SimpleNamespace(items=requests))
        for row in self.log[first:]:
            row["arm"] = "C"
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
                "symbols": " ".join(sorted(self.pending)),
            }
        )
        for order in intraday:
            register(order)
        for s in list(self.pending):
            if tape[s][:, 1].min() <= self.pending[s]["initial"]:
                release(s, "session")
        return bought


def replay(m, raw, signals, req):
    simulate = e.engine.simulate
    log, locks, ledger = [], [], []

    def follower(days, plans, arm, bp, period, offset, data):
        kw = {"prices": m.prices, "log": log, "meta": {"bp": bp, "offset": offset}}
        factory = (
            partial(ReservedBook, locks=locks, ledger=ledger, **kw)
            if arm == "C"
            else partial(prior.ProtectedBook, arm=arm, **kw)
        )
        with patch.object(e.engine, "Book", factory):
            return simulate(days, plans, arm, bp, period, offset, data)

    with patch.object(engine, "ARMS", ARMS), patch.object(e.engine, "simulate", follower):
        data = engine.replay(m, raw, signals, req)
    return {**data, "reviews": log, "locks": locks, "ledger": ledger}


def verify(data):
    for name in ("daily", "orders", "plans", "accounts", "reviews"):
        actual = pd.DataFrame(data[name])
        ref = read(name, prior.DOC)

        def control(x):
            out = x[x.arm.isin(["A", "B"])].reset_index(drop=True)
            for column in ("held", "previous", "excluded"):
                if column in out:
                    out[column] = out[column].astype("string").fillna("")
            return out

        pd.testing.assert_frame_equal(control(actual), control(ref), rtol=0, atol=1e-7)
    return int(pd.DataFrame(data["daily"]).arm.isin(["A", "B"]).sum())


def main():
    manifests = [
        prior.DOC / "manifest.json",
        *[
            Path(p)
            for p in json.loads((prior.DOC / "replay.json").read_bytes())["sha256"]
            if p.endswith("manifest.json")
        ],
    ]
    files = [
        *manifests,
        DOC / "protocole.md",
        Path("scripts/research/us_e106_replay.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("backtesting/winner_mixed.py"),
    ]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    signals = read("signals", prior.DOC)
    req = read("requests", prior.DOC)
    req = req.drop(columns="D")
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
