"""E22. Close-confirmed exits on a frozen B29 pilot, offline only."""

import json
from datetime import UTC, datetime
from math import ceil
from pathlib import Path

import numpy as np
import pandas as pd

from backtesting.winner_mixed import MixedProtection
from scripts.research import us_e21_gagnants as prev
from scripts.research.us_e1_b29 import FEES, ranking
from scripts.research.us_e1_inputs import ARGS, CFG, digest
from scripts.research.us_e2_capacity import Book, advance, fork, guide_day, load
from scripts.research.us_e7_report import bootstrap

DOC = Path("doc/backtesting/us_e22_sorties_20261223")
OUT = prev.data.RESEARCH / "us_e22_sorties/20261223-v1"
ARMS = ("reference", "half10", "half15", "floor", "trail", "fade", "combined")
START = "2022-01-04"


def seal():
    prev.seal()
    files = [
        Path(__file__).resolve().relative_to(prev.audit.ROOT),
        DOC / "protocole.md",
        prev.DOC / "manifest.json",
        Path("scripts/research/us_e7_report.py"),
        Path("scripts/research/us_e2_capacity.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("backtesting/winner_mixed.py"),
    ]
    prior = json.loads((prev.DOC / "manifest.json").read_bytes())["hashes"]
    for name in ("equity.csv", "orders.csv", "protocol.json"):
        p = prev.OUT / name
        if digest(p) != prior[p.as_posix()]:
            raise ValueError(f"Different B29 archive {name}")
        files.append(p)
    OUT.mkdir(exist_ok=True, parents=True)
    spec = {p.as_posix(): digest(p) for p in files}
    file = OUT / "protocol.json"
    if file.exists():
        if spec != json.loads(file.read_bytes())["hashes"]:
            raise ValueError("Changed E22 protocol")
    else:
        with file.open("x", encoding="utf-8") as f:
            json.dump({"utc": datetime.now(UTC).isoformat(), "hashes": spec}, f, indent=2)


def decide(lot, arm, close, returns, fee):
    """Update after all intraday executions. Return a one-shot request for tomorrow."""
    history = lot.setdefault("history22", [])
    history.append(close)
    peak = max(history)
    cost = lot["price"] * (1 + fee) / (1 - fee)
    hurdle = 1.15 if arm == "half15" else 1.10
    if peak < cost * hurdle:
        return False
    if arm in ("floor", "trail", "combined"):
        floor = ceil(cost * 100) / 100
        if arm != "floor":
            sample = np.asarray(returns[-20:])
            if len(sample) != 20 or not np.isfinite(sample).all():
                raise ValueError("Volatility history")
            width = float(np.clip(2 * sample.std(), 0.04, 0.10))
            floor = max(floor, round(peak * (1 - width), 2))
        lot["stop"] = max(lot["stop"], floor)
    fade = len(history) >= 3 and history[-3] > history[-2] > close and close <= peak * 0.97
    sell = arm in ("half10", "half15") or (arm in ("fade", "combined") and fade)
    if sell and not lot.get("attempt22"):
        lot["attempt22"] = True
        return True
    return False


def change(book, lot, s, day, price, delta, reason):
    """Account for B29 trims/restores and E22 permanent sales in Book's cost basis."""
    if not delta or abs(delta) * price < 50:
        return
    if lot["qty"] + delta <= 0:
        raise ValueError("Closing a partial lot")
    fee = abs(delta) * price * book.fee
    book.cash -= delta * price + fee
    book.fees += fee
    lot["qty"] += delta
    lot["trimmed"] = lot.get("trimmed", 0) - delta
    lot["realised"] = lot.get("realised", 0.0) - delta * (price - lot["price"])
    lot["adjustment_fees"] = lot.get("adjustment_fees", 0.0) + fee
    if reason == "E22_HALF":
        lot["sold22"] = -delta
    book.orders.append(
        {
            "day": str(day),
            "symbol": s,
            "side": "buy" if delta > 0 else "sell",
            "qty": abs(delta),
            "price": price,
            "minute": 0,
            "reason": reason,
            "lot_start": lot["entry"],
        }
    )


def restorable(lot):
    return lot.get("trimmed", 0) - lot.get("sold22", 0)


class ExitPolicy(MixedProtection):
    """Hook after gap stops and before new buys. None means a self-financing account."""

    def __init__(self, old):
        super().__init__(**vars(old))
        self.half = []
        self.fixed = None
        self.skipped = 0
        self.cancelled = 0

    def execute(self, book, day, marks, unpaid):
        if self.fixed is None:
            for s, qty in list(self.pending.items()):
                if s in book.held and qty > 0:
                    self.pending[s] = min(qty, restorable(book.held[s]))
            super().execute(book, day, marks, unpaid)
        else:
            self.pending.clear()
            for o in self.fixed:
                s = o["symbol"]
                if s in book.held and o["reason"] in ("MIXED_TRIM", "MIXED_RESTORE"):
                    lot = book.held[s]
                    delta = min(o["qty"], restorable(lot)) if o["side"] == "buy" else -min(o["qty"], lot["qty"] - 1)
                    change(book, lot, s, day, marks[s], delta, o["reason"])
        for s in self.half:
            if s not in book.held:
                self.cancelled += 1
                continue
            lot = book.held[s]
            change(book, lot, s, day, marks[s], -(lot["qty"] // 2), "E22_HALF")
            self.skipped += int(not lot.get("sold22"))
        self.half.clear()
        if self.fixed is not None:
            # Mirror the B29 receipts without compounding changes in available cash.
            for o in self.fixed:
                if o["reason"] != "OPEN":
                    continue
                s = o["symbol"]
                if s in book.held:
                    raise ValueError("Overlapping entry")
                qty, p = o["qty"], o["price"]
                book.cash -= qty * p * (1 + book.fee)
                book.fees += qty * p * book.fee
                book.held[s] = {
                    "index": self.index,
                    "entry": str(day),
                    "qty": qty,
                    "price": p,
                    "stop": o["stop"],
                    "div": 0.0,
                }
                book.orders.append(o.copy())


def run(days, guides, start, bp, arm, fixed=None):
    book = fork(start)
    policy = book.mixed = ExitPolicy(book.mixed)
    book.dd, book.peak, book.exposure, book.bars = 0.0, book.nav, 0.0, 0
    nav = [book.nav]
    journal = []
    mixed = observations = daily = partial = 0
    for d, guide in zip(days, guides, strict=True):
        policy.index = d.j
        first = len(book.orders)
        mixed += policy.active
        prior = set(book.held)
        if fixed is not None:
            policy.fixed = fixed[d.j]
            guide = {}
        advance(book, d, guide)
        today = book.orders[first:]
        journal.append(today)
        used = prior | {o["symbol"] for o in today if o["reason"] == "OPEN"}
        observations += len(used)
        daily += sum(d.method[s].startswith("DAILY") for s in used)
        partial += sum(d.method[s].startswith("PARTIAL") for s in used)
        if arm != "reference":
            for s, lot in book.held.items():
                if (
                    lot["entry"] >= START
                    and d.j - lot["index"] < 9
                    and decide(lot, arm, float(d.tape[s][-1, 2]), d.returns[s], book.fee)
                ):
                    policy.half.append(s)
        nav.append(book.nav)
    closed = [o for o in book.orders if "pnl" in o and o["entry"] >= START]
    buys = [o for o in book.orders if o["reason"] == "OPEN"]
    stops = [o for o in closed if o["reason"].startswith("STOP")]
    row = {
        "arm": arm,
        "bp": bp,
        "initial": nav[0],
        "end": nav[-1],
        "ret": nav[-1] / nav[0] - 1,
        "intraday_dd": book.dd,
        "close_dd": (nav / np.maximum.accumulate(nav) - 1).min(),
        "exposure": book.exposure / book.bars,
        "buys": len(buys),
        "closed": len(closed),
        "stops": len(stops),
        "positive_stops": sum(o["pnl"] > 0 for o in stops),
        "large": sum(o["pnl"] >= 0.15 * o.get("initial_qty", o["qty"]) * o["entry_price"] for o in closed),
        "fees": book.fees - start.fees,
        "mixed": mixed,
        "halves": sum(o["reason"] == "E22_HALF" for o in book.orders),
        "skipped": policy.skipped,
        "cancelled": policy.cancelled,
        "observations": observations,
        "daily": daily,
        "partial": partial,
    }
    return row, nav, {d.j: orders for d, orders in zip(days, journal, strict=True)}, book.orders


def ledger(orders):
    lots = {}
    for o in orders:
        if o["reason"] == "OPEN":
            lots[o["symbol"]] = [o["day"], o["qty"], o["price"]]
        elif o.get("entry", "") >= START:
            entry, qty, price = lots.pop(o["symbol"])
            if o["entry"] != entry or o.get("initial_qty", o["qty"]) != qty or o["entry_price"] != price:
                raise ValueError("Cost basis mismatch")
            yield {
                "entry": entry,
                "symbol": o["symbol"],
                "qty": qty,
                "price": price,
                "pnl": o["pnl"],
                "net": o["pnl"] / (qty * price),
                "reason": o["reason"],
                "exit": o["day"],
            }


def entries(orders):
    return [(o["day"], o["symbol"], o["qty"], o["price"]) for o in orders if o["reason"] == "OPEN"]


def pair(base, orders, arm, bp):
    if entries(base) != entries(orders):
        raise ValueError("Changed entry")
    key = ["entry", "symbol", "qty", "price"]
    q = pd.DataFrame(ledger(base)).merge(
        pd.DataFrame(ledger(orders)), on=key, how="left", suffixes=("_base", ""), validate="1:1"
    )
    if q.pnl.isna().any() or (q.exit > q.exit_base).any():
        raise ValueError("Delayed or missing exit")
    q["delta"] = q.pnl - q.pnl_base
    q["changed"] = q.delta.abs() > 1e-8
    q["arm"], q["bp"] = arm, bp
    return q


def simulate():
    seal()
    schedule = load()
    first = next(i for i, d in enumerate(schedule) if d.signal >= "2022-01-01")
    days = schedule[first:]
    assert str(days[0].day) == START
    dates = pd.DatetimeIndex([str(d.day) for d in schedule[first - 1 :]])
    ref = pd.read_csv(prev.OUT / "equity.csv", index_col=0, parse_dates=[0]).loc[dates]
    prior = pd.read_csv(prev.OUT / "orders.csv").query("arm=='reference' and reason=='OPEN'")
    pilot = Book("pilot", CFG, CFG.capital, 0.0008, ARGS.margin_interest_annual)
    history = []
    guides = [guide_day(pilot, history, d, ranking(d, pilot)[0]) for d in schedule]
    rows, receipts, paired, paths = [], [], [], {}
    for bp in FEES:
        initial = Book("account", CFG, 4000, bp / 10000, ARGS.margin_interest_annual)
        for d, guide in zip(schedule[:first], guides[:first], strict=True):
            advance(initial, d, guide)
        for arm in ARMS:
            row, nav, journal, orders = run(days, guides[first:], initial, bp, arm)
            paths[f"{arm}_{bp}"] = nav
            if arm == "reference":
                base, events = orders, journal
                np.testing.assert_allclose(nav, ref[f"reference_{bp}"], atol=1e-6, rtol=0)
                expected = prior.loc[prior.bp.eq(bp), ["day", "symbol", "qty", "price"]].reset_index(drop=True)
                pd.testing.assert_frame_equal(
                    pd.DataFrame(entries(base), columns=expected.columns), expected, check_dtype=False
                )
            matched, constant, _, fixed = run(days, guides[first:], initial, bp, arm, events)
            if arm == "reference":
                np.testing.assert_allclose(constant, nav, atol=1e-6, rtol=0)
            q = pair(base, fixed, arm, bp)
            paired.append(q)
            row.update(
                fixed_changed=int(q.changed.sum()),
                fixed_delta=q.delta.sum(),
                fixed_halves=matched["halves"],
                saved=q.delta.clip(lower=0).sum(),
                sacrificed=-q.delta.clip(upper=0).sum(),
                entry_changes=len({e[:2] for e in entries(orders)} ^ {e[:2] for e in entries(base)}),
            )
            rows.append(row)
            for mode, orderset in (("fixed", fixed), ("account", orders)):
                receipts.extend(dict(mode=mode, arm=arm, bp=bp, **o) for o in orderset)
        print(bp, "bp completed", flush=True)
    equity = pd.DataFrame(paths, index=dates)
    equity.to_csv(OUT / "equity.csv", index_label="date")
    pd.DataFrame(receipts).to_csv(OUT / "orders.csv", index=False)
    pd.concat(paired, ignore_index=True).to_csv(OUT / "matched.csv", index=False)
    ret = equity.pct_change().iloc[1:]
    diff = pd.DataFrame({f"{arm}_{bp}": ret[f"{arm}_{bp}"] - ret[f"reference_{bp}"] for bp in FEES for arm in ARMS[1:]})
    stats = pd.concat([bootstrap(diff, n) for n in (20, 10, 40)])
    stats.to_csv(DOC / "bootstrap.csv", index=False)
    result = pd.DataFrame(rows)
    for bp in FEES:
        base = result[result.bp.eq(bp)].iloc[0]
        for i, r in result[result.bp.eq(bp)].iterrows():
            result.loc[i, "pass_fee"] = bool(
                r.fixed_changed >= 50
                and r.fixed_delta > 0
                and r.end > base.end
                and r.intraday_dd >= base.intraday_dd
                and stats[stats.block.eq(20)].set_index("arm").at[f"{r.arm}_{bp}", "passed"]
            )
    result.to_csv(DOC / "portfolios.csv", index=False)
    passed = result.groupby("arm").pass_fee.all()
    files = [OUT / x for x in ("protocol.json", "equity.csv", "orders.csv", "matched.csv")] + [
        DOC / x for x in ("portfolios.csv", "bootstrap.csv", "protocole.md")
    ]
    (DOC / "manifest.json").write_text(
        json.dumps(
            {"approved": passed[passed].index.tolist(), "hashes": {p.as_posix(): digest(p) for p in files}}, indent=2
        )
    )
    print(
        result[["arm", "bp", "end", "intraday_dd", "fixed_changed", "fixed_delta", "saved", "sacrificed", "pass_fee"]]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    simulate()
