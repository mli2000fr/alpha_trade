"""E74: compare adaptive allocations to uniform purchase sizes on identical inherited books."""

import json
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e72_replay as e72
from scripts.research import us_e73_replay as e73
from scripts.research.us_e72_replay import base, cap, engine, previous

DOC = Path("doc/backtesting/us_e74_exposition_20261228")
OUT = Path("artifacts/research/us_e74_exposition/20261228-v1")
RULES = {"C5": "E71D", "B5": "C"}
GRID = tuple(range(50, 101))
STARTS = tuple(range(60, 159, 7))
FILES = ("accounts", "history", "calibration", "daily", "proposals", "orders", "rotations", "grid", "holdings")


def inputs():
    e73.inputs()
    parent = e73.DOC / "manifest.json"
    base.verified(e73.DOC, [Path(f) for f in json.loads(parent.read_bytes())["sha256"]])
    files = [parent, Path(__file__).resolve().relative_to(Path.cwd()), DOC / "protocole.md"]
    return {f.as_posix(): cap.source.digest(f) for f in files}


def inherit(book):
    # Only the measurement period starts over. Keep mixed protection, trade counters and lots.
    result = deepcopy(book)
    result.peak = result.nav
    result.dd = result.exposure = result.fees = 0.0
    result.bars = 0
    result.orders.clear()
    return result


def start(days, bp):
    book = cap.Book("account", cap.settings("A"), cap.TOTAL, bp / 10000, 0.065)
    book.mixed.observe(book, days[0].spy_open, {})
    return book


def pick(levels, target):
    if not np.isfinite(target) or not np.isfinite(list(levels.values())).all():
        raise ValueError("Invalid exposure")
    return min(levels, key=lambda k: (abs(levels[k] - target), k))


def calibration(history, stop, rolling):
    if stop < 60 or stop > len(history):
        raise ValueError("Insufficient calibration history")
    first = stop - 60 if rolling else 0
    part = history.iloc[first:stop]
    exp = part[["D", *GRID]].sum() / part.bars.sum()
    best = pick(exp.loc[list(GRID)].to_dict(), exp["D"])
    return {
        "factor": best / 100,
        "target": exp["D"],
        "achieved": exp[best],
        "since": part.date.iloc[0],
        "until": part.date.iloc[-1],
        "sessions": len(part),
    }


def measures(book, initial):
    return {
        "initial": initial,
        "end": book.nav,
        "ret": book.nav / initial - 1,
        "dd": book.dd,
        "exposure": book.exposure / book.bars,
        "buys": sum(o["reason"] == "OPEN" for o in book.orders),
        "fees": book.fees,
    }


def follow(book, days, guides, factors, *, snapshots=None, trace=None):
    if sum(map(len, guides)) != len(factors):
        raise ValueError("Multiplier count")
    flow = iter(factors)
    initial = book.nav
    for i, (d, weights) in enumerate(zip(days, guides, strict=True)):
        if snapshots is not None and i in snapshots:
            snapshots[i] = inherit(book)
        total, bars = book.exposure, book.bars
        mixed = book.mixed.factor
        targets = {}
        for symbol, weight in weights.items():
            f = float(next(flow))
            target = weight * (f * mixed)
            if trace is not None:
                trace["proposals"].append(
                    {
                        "entry": str(d.day),
                        "signal": str(pd.Timestamp(d.signal).date()),
                        "symbol": symbol,
                        "base": weight,
                        "multiplier": f,
                        "mixed": mixed,
                        "target": target,
                    }
                )
            if cap.qualified_open(d, symbol):
                targets[symbol] = target
        if set(book.held) - d.tape.keys():
            raise ValueError("Missing quote")
        book.settle(*d.inputs, targets)
        book.mixed.observe(book, d.spy, {s: d.tape[s][-1, 2] for s in book.held})
        if trace is not None:
            trace["daily"].append(
                {
                    "date": str(d.day),
                    "nav": book.nav,
                    "dd": book.dd,
                    "positions": len(book.held),
                    "gross_ratio_sum": book.exposure - total,
                    "bars": book.bars - bars,
                }
            )
    if trace is not None:
        trace["orders"].extend(book.orders)
    return measures(book, initial)


def trace_data():
    return {"daily": [], "proposals": [], "orders": []}


def strategy(days, bp, rule, archive, period, snapshots=None):
    guides = [{s: plan.weights[s] for s in plan.targets} for plan in cap.guides(days, "A")]
    row, daily, proposals, _ = e72.run(days, guides, rule, bp, False, True)
    check(row, archive.loc[(period, rule)])
    factors = np.array([p["multiplier"] for p in proposals])
    trace = trace_data()
    calc = follow(start(days, bp), days, guides, factors, snapshots=snapshots, trace=trace)
    check(calc, row)
    np.testing.assert_allclose([r["nav"] for r in trace["daily"]], [r["nav"] for r in daily], atol=1e-6, rtol=0)
    return guides, factors, trace, calc


def check(row, reference):
    cols = ["end", "dd", "fees", "buys", "exposure"]
    np.testing.assert_allclose([row[k] for k in cols], [reference[k] for k in cols], atol=1e-6, rtol=0)


def record(storage, tag, arm, row, trace=None):
    storage["accounts"].append({**tag, "arm": arm, **row})
    if trace:
        for name, rows in trace.items():
            storage[name].extend({**tag, "arm": arm, **v} for v in rows)


def schedule(history, offset, guides, rolling, storage, tag):
    seq = []
    for i, weights in enumerate(guides):
        if i == 0 or (rolling and i % 20 == 0):
            spec = calibration(history, offset + i, rolling)
            storage["calibration"].append(
                {**tag, "arm": "R" if rolling else "H", "effective": history.date.iloc[offset + i], **spec}
            )
        seq.extend([spec["factor"]] * len(weights))
    return np.array(seq)


def compare(days, guides, factors, initial, history, offset, period, storage, nav):
    main = period != "window"
    tag = {"period": period, "offset": offset, "start": str(days[0].day), "last": str(days[-1].day)}
    if main:
        for symbol, lot in initial.held.items():
            storage["holdings"].append(
                {
                    **tag,
                    "symbol": symbol,
                    "qty": lot["qty"],
                    "entry": lot["entry"],
                    "stop": lot["stop"],
                    "cash": initial.cash,
                    "nav": initial.nav,
                }
            )
    policies = {
        "D": factors,
        "N": np.ones(len(factors)),
        "F90": np.full(len(factors), 0.9),
        "H": schedule(history, offset, guides, False, storage, tag),
        "R": schedule(history, offset, guides, True, storage, tag),
    }
    rows = {}
    for arm, values in policies.items():
        trace = trace_data() if main else None
        row = follow(inherit(initial), days, guides, values, trace=trace)
        if arm == "D":
            np.testing.assert_allclose(row["end"], nav[-1], atol=1e-6, rtol=0)
            if main:
                np.testing.assert_allclose([v["nav"] for v in trace["daily"]], nav, atol=1e-6, rtol=0)
        record(storage, tag, arm, row, trace)
        rows[arm] = row
    if period == "ongoing":
        grid = {}
        for percent in GRID:
            result = follow(inherit(initial), days, guides, np.full(len(factors), percent / 100))
            grid[percent] = result
            storage["grid"].append({"percent": percent, **result})
        for name, percent in (("N", 100), ("F90", 90), ("H", round(policies["H"][0] * 100))):
            check(rows[name], grid[percent])
        nearest = pick({p: r["exposure"] for p, r in grid.items()}, rows["D"]["exposure"])
        record(storage, tag, "posthoc", {**grid[nearest], "percent": nearest})
        for shift in range(1, len(factors)):
            result = follow(inherit(initial), days, guides, np.roll(factors, shift))
            storage["rotations"].append({"shift": shift, "count": len(factors), **result})
    return rows


def run(days, bp, rule, cut, archive, storage):
    full = cap.engine.replay.reset(days)
    if cut != 114 or len(full) != 198:
        raise ValueError("Unexpected calendar")
    shots = dict.fromkeys((*STARTS, cut))
    guides, factors, trace, calc = strategy(full, bp, rule, archive, "continuous", shots)
    whole = {"period": "whole", "offset": 0, "start": str(full[0].day), "last": str(full[-1].day)}
    record(storage, whole, "D", calc)
    history = pd.DataFrame(trace["daily"])[["date", "nav", "bars", "gross_ratio_sum"]].rename(
        columns={"gross_ratio_sum": "D"}
    )
    for pct in GRID:
        data = trace_data()
        result = follow(start(full, bp), full, guides, np.full(len(factors), pct / 100), trace=data)
        history[pct] = [r["gross_ratio_sum"] for r in data["daily"]]
        if pct in (90, 100):
            record(storage, whole, "N" if pct == 100 else "F90", result)
            if pct == 100:
                check(result, archive.loc[("continuous", "N")])
    storage["history"] = history.to_dict("records")
    indices = np.r_[0, np.cumsum(list(map(len, guides)))]
    for i in (*STARTS, cut):
        last = len(full) if i == cut else i + 40
        compare(
            full[i:last],
            guides[i:last],
            factors[indices[i] : indices[last]],
            shots[i],
            history,
            i,
            "ongoing" if i == cut else "window",
            storage,
            history.nav.iloc[i:last].to_numpy(),
        )
    fresh = cap.engine.replay.reset(days[cut:])
    plans, values, track, _ = strategy(fresh, bp, rule, archive, "fresh")
    rows = compare(
        fresh, plans, values, start(fresh, bp), history, cut, "fresh", storage, [r["nav"] for r in track["daily"]]
    )
    check(rows["N"], archive.loc[("fresh", "N")])


def replay(job):
    selection, bp = job
    archive = pd.read_csv(e72.DOC / "accounts.csv")
    mask = (archive.selection == selection) & (archive.bp == bp) & archive.period.isin(["continuous", "fresh"])
    storage = {name: [] for name in FILES}
    with threadpool_limits(limits=1), patch.multiple(engine, OUT=previous.OUT, FLAGS=["D"]):
        market, dates, cut, paths = cap.load()
        days = cap.prepare(market, dates, paths, selection)
        base.modern_inputs(market, days, dates)
        engine.attach(days, selection)
        crossings = set()
        with cap.engine.audit_settlement(market, crossings):
            run(
                days,
                bp,
                RULES[selection],
                cut,
                archive[mask].set_index(["period", "arm"], verify_integrity=True),
                storage,
            )
        if crossings:
            raise ValueError("Price discontinuity")
    for name, data in storage.items():
        pd.DataFrame(data).assign(selection=selection, bp=bp).to_csv(OUT / f"{selection}_{bp}_{name}.csv", index=False)
    print(selection, bp, len(storage["accounts"]), len(storage["rotations"]), flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "inputs.json").write_text(json.dumps(inputs(), indent=2), encoding="utf-8")
    with ProcessPoolExecutor(max_workers=4) as executor:
        list(executor.map(replay, [(s, bp) for s in RULES for bp in (8, 18)]))


if __name__ == "__main__":
    main()
