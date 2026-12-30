"""E76. Two whole-share sleeves with an internal cash transfer before the open."""

import json
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e75_replay as e75
from scripts.research.us_e75_replay import RULES, advance_risk, base, cap, e74, engine, previous

DOC = Path("doc/backtesting/us_e76_combinaison_20261229")
OUT = Path("artifacts/research/us_e76_combinaison/20261229-v1")
FILES = ("daily", "orders", "accounts")
ARMS = ("C5", "B5", "H", "A", "B", "C")
HORIZONS = (5, 10, 20)


def inputs():
    e75.inputs()
    parent = e75.DOC / "manifest.json"
    base.verified(e75.DOC, [Path(f) for f in json.loads(parent.read_bytes())["sha256"]])
    files = [parent, Path(__file__).resolve().relative_to(Path.cwd()), DOC / "protocole.md"]
    return {f.as_posix(): cap.source.digest(f) for f in files}


def spread(history, n):
    if len(history["C5"]) <= n:
        return None
    a, b = (history[k][-1] / history[k][-1 - n] for k in RULES)
    return a - b


def target(arm, last, edges):
    if arm == "A" or edges[5] is None:
        return 0.5

    def vote(x):
        return int(x > 1e-12) - int(x < -1e-12)

    if arm == "B":
        return round(min(0.75, max(0.25, last + 0.05 * vote(edges[5]))), 12)
    if arm != "C":
        raise ValueError("Unexpected arm")
    if edges[20] is None:
        return 0.5
    goal = 0.5 + 0.2 * sum(vote(edges[n]) for n in HORIZONS) / 3
    return round(max(last - 0.05, min(last + 0.05, goal)), 12)


def funding(total, weight, nav_c, cash_c, cash_b):
    """Signed USD entering C5. Cannot withdraw pending dividends or sell shares."""
    return min(max(cash_b, 0.0), max(-max(cash_c, 0.0), total * weight - nav_c))


class Sleeve:
    def __init__(self, days, bp, amount):
        self.book = cap.Book("account", cap.settings("A"), amount, bp / 10000, 0.065)
        self.book.mixed.observe(self.book, days[0].spy_open, {})
        self.risk = {"nav": [amount], "cut": 0, "level": 0, "wait": 0}

    def flow(self, amount):
        b = self.book
        if not amount:
            return
        if amount < -max(0.0, b.cash) - 1e-7 or b.nav + amount <= 0:
            raise ValueError("Unfunded transfer")
        ratio = (b.nav + amount) / b.nav
        self.risk["nav"] = [v * ratio for v in self.risk["nav"]]
        b.mixed.closes = [[v * ratio, spy] for v, spy in b.mixed.closes]
        b.cash += amount
        b.nav += amount
        b.peak *= ratio

    def settle(self, d, weights, rule):
        b = self.book
        targets = {}
        for s, w in weights.items():
            factor = e75.allocation(rule, self.risk["cut"], d.votes[s]["D"], "D", "all", d.day)
            if cap.qualified_open(d, s):
                targets[s] = w * (factor * b.mixed.factor)
        if set(b.held) - d.tape.keys():
            raise ValueError("Missing quote")
        b.settle(*d.inputs, targets)
        marks = {s: d.tape[s][-1, 2] for s in b.held}
        b.mixed.observe(b, d.spy, marks)
        self.risk = advance_risk(self.risk, b.nav, d.spy > d.spy_open)
        return {s: float(p * b.held[s]["qty"]) for s, p in marks.items()}


def simulate(days, plans, bp, period, offset, arm, storage, refs, *, fork=None, month="all", snapshot=None):
    names = [arm] if arm in RULES else list(RULES)
    sleeves = deepcopy(fork) if fork is not None else {s: Sleeve(days[s], bp, cap.TOTAL / len(names)) for s in names}
    meta = {"bp": bp, "period": period, "offset": offset, "arm": arm, "month": month}
    last = 0.5
    rows = []
    for j, d in enumerate(days[names[0]]):
        if snapshot is not None and j == 114:
            snapshot.update(deepcopy(sleeves))
        info = dict(**meta, signal=str(d.signal.date()), date=str(d.day))
        books = {s: r.book for s, r in sleeves.items()}
        prior = sum(b.nav for b in books.values())
        weight = 1.0 if arm == "C5" else 0.0 if arm == "B5" else books["C5"].nav / prior
        actual = goal = weight
        moved = 0.0
        edges = dict.fromkeys(HORIZONS)
        if len(names) == 2:
            index = j + (offset if fork is not None else 0)
            history = {s: refs[s][: index + 1] for s in RULES}
            edges = {n: spread(history, n) for n in HORIZONS}
            if arm != "H":
                goal = target("A" if str(d.day)[:7] == month else arm, last, edges)
                moved = funding(prior, goal, books["C5"].nav, books["C5"].cash, books["B5"].cash)
                sleeves["C5"].flow(moved)
                sleeves["B5"].flow(-moved)
                actual = books["C5"].nav / prior
                last = goal
        if abs(sum(b.nav for b in books.values()) - prior) > 1e-6:
            raise ValueError("Cash creation")
        values = {}
        common = set()
        fees = 0.0
        buys = 0
        for s, b in books.items():
            event = days[s][j]
            if event.day != d.day or event.signal != d.signal:
                raise ValueError("Unmatched session")
            before = b.fees
            marks = sleeves[s].settle(event, plans[s][j], RULES[s])
            fees += b.fees - before
            common.update(values.keys() & marks.keys())
            for sym, v in marks.items():
                values[sym] = values.get(sym, 0.0) + v
            for order in b.orders:
                buys += int(order["reason"] == "OPEN")
                storage["orders"].append(dict(**info, sleeve=s, **order))
            b.orders.clear()
        equity = sum(b.last_equity for b in books.values())
        gross = sum(b.last_gross for b in books.values())
        end = sum(b.nav for b in books.values())
        if (
            abs(end - equity[-1] + sum(b.last_interest for b in books.values())) > 1e-6
            or abs(sum(values.values()) - gross[-1]) > 1e-6
        ):
            raise ValueError("Broken valuation")
        marks = np.append(equity, end)
        row = dict(
            **info,
            prior=prior,
            nav=end,
            goal=goal,
            before=weight,
            actual=actual,
            moved=moved,
            c5_end=books["C5"].nav if "C5" in books else 0.0,
            b5_end=books["B5"].nav if "B5" in books else 0.0,
            low=marks.min(),
            high=marks.max(),
            within=(marks / np.maximum.accumulate(marks) - 1).min(),
            fees=fees,
            buys=buys,
            bars=len(equity),
            gross_sum=(gross / equity).sum(),
            positions=len(values),
            overlap=len(common),
            largest=max(values.values(), default=0.0) / end,
            **{f"edge{n}": v for n, v in edges.items()},
        )
        rows.append(row)
    storage["daily"].extend(rows)
    storage["accounts"].append(summarize(rows, meta))
    if period == "whole":
        storage["accounts"].append(summarize(rows[114:], dict(meta, period="ongoing", offset=114)))
    return [rows[0]["prior"], *[r["nav"] for r in rows]]


def summarize(rows, meta):
    peak = initial = rows[0]["prior"]
    dd = 0.0
    for r in rows:
        dd = min(dd, r["low"] / peak - 1, r["within"])
        peak = max(peak, r["high"])
    end = rows[-1]["nav"]
    gaps = [abs(r["goal"] - r["actual"]) for r in rows]
    return dict(
        **meta,
        start=rows[0]["date"],
        last=rows[-1]["date"],
        sessions=len(rows),
        initial=initial,
        end=end,
        ret=end / initial - 1,
        dd=dd,
        fees=sum(r["fees"] for r in rows),
        buys=sum(r["buys"] for r in rows),
        transfer=sum(abs(r["moved"]) for r in rows),
        exposure=sum(r["gross_sum"] for r in rows) / sum(r["bars"] for r in rows),
        constrained=sum(x > 1e-9 for x in gaps),
        mean_gap=np.mean(gaps),
        max_gap=max(gaps),
        avg_c5=np.mean([r["actual"] for r in rows]),
        max_symbol=max(r["largest"] for r in rows),
        overlap_days=sum(r["overlap"] > 0 for r in rows),
        avg_names=np.mean([r["positions"] for r in rows]),
    )


def job(bp):
    storage = {name: [] for name in FILES}
    with threadpool_limits(limits=1), patch.multiple(engine, OUT=previous.OUT, FLAGS=["D"]):
        market, dates, cut, paths = cap.load()
        full = {}
        for s in RULES:
            full[s] = cap.prepare(market, dates, paths, s)
            base.modern_inputs(market, full[s], dates)
            engine.attach(full[s], s)
        if cut != 114 or len(full["C5"]) != 198:
            raise ValueError("Unexpected calendar")
        crossings = set()
        with cap.engine.audit_settlement(market, crossings):
            for period, start, stop in [
                ("whole", 0, 198),
                ("fresh", cut, 198),
                *(("window", i, i + 40) for i in e74.STARTS),
            ]:
                days = {s: cap.engine.replay.reset(full[s][start:stop]) for s in RULES}
                plans = {s: e75.guide(days[s]) for s in RULES}
                refs, snap = {}, {}
                for arm in ARMS:
                    path = simulate(
                        days,
                        plans,
                        bp,
                        period,
                        start,
                        arm,
                        storage,
                        refs,
                        snapshot=snap if arm == "A" and not start else None,
                    )
                    if arm in RULES:
                        refs[arm] = path
                if start:
                    continue
                tail = {s: days[s][cut:] for s in RULES}
                forecasts = {s: plans[s][cut:] for s in RULES}
                months = sorted({str(d.day)[:7] for d in tail["C5"]})
                for arm in "ABC":
                    for month in ["all", *(months if arm != "A" else [])]:
                        simulate(tail, forecasts, bp, "fork", cut, arm, storage, refs, fork=snap, month=month)
        if crossings:
            raise ValueError("Price discontinuity")
    data = pd.DataFrame(storage["accounts"])
    old = pd.read_csv(e75.DOC / "accounts.csv")
    old = old[(old.control == "D") & (old.bp == bp)].rename(columns={"selection": "arm"})
    current = data[data.arm.isin(RULES) & data.period.isin(old.period)]

    def select(x):
        return x.set_index(["period", "arm"], verify_integrity=True).sort_index()[
            ["initial", "end", "dd", "fees", "buys", "exposure"]
        ]

    pd.testing.assert_frame_equal(select(current), select(old), atol=1e-6, rtol=0)
    for name, rows in storage.items():
        pd.DataFrame(rows).to_csv(OUT / f"{bp}_{name}.csv", index=False)
    print(bp, len(data), "paths including E75 controls", flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "inputs.json").write_text(json.dumps(inputs(), indent=2), encoding="utf-8")
    with ProcessPoolExecutor(max_workers=2) as pool:
        list(pool.map(job, [8, 18]))


if __name__ == "__main__":
    main()
