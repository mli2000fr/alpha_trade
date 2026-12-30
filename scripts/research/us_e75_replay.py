"""E75. Isolate one month's allocations and recompute the full subsequent account path."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e74_replay as e74
from scripts.research.us_e74_replay import RULES, base, cap, engine, previous
from service.q051_paper.e74 import advance_risk

DOC = Path("doc/backtesting/us_e75_mois_20261228")
OUT = Path("artifacts/research/us_e75_mois/20261228-v1")
FILES = ("accounts", "daily", "proposals")
FIXED = {"N": 1.0, "F90": 0.9}


def inputs():
    e74.inputs()
    parent = e74.DOC / "manifest.json"
    base.verified(e74.DOC, [Path(f) for f in json.loads(parent.read_bytes())["sha256"]])
    files = [
        parent,
        Path(__file__).resolve().relative_to(Path.cwd()),
        DOC / "protocole.md",
        Path("service/q051_paper/e74.py"),
    ]
    return {f.as_posix(): cap.source.digest(f) for f in files}


def allocation(rule, cut, confirmed, control, month, day):
    normal = 1.0 if rule == "E71D" and confirmed else 1.0 - cut * 0.25
    if control == "D":
        return normal
    if month == "all" or str(day)[:7] == month:
        return FIXED[control]
    return normal


def run(days, guides, book, risk, rule, control, month, storage=None, period=None):
    info = {"period": period, "control": control, "month": month}
    capital = book.nav
    for d, weights in zip(days, guides, strict=True):
        targets = {}
        for symbol, w in weights.items():
            flag = d.votes[symbol]["D"]
            factor = allocation(rule, risk["cut"], flag, control, month, d.day)
            target = w * (factor * book.mixed.factor)
            if storage is not None:
                storage["proposals"].append(
                    {
                        **info,
                        "signal": str(pd.Timestamp(d.signal).date()),
                        "entry": str(d.day),
                        "symbol": symbol,
                        "base": w,
                        "D": flag,
                        "cut": risk["cut"],
                        "factor": factor,
                        "mixed": book.mixed.factor,
                        "target": target,
                    }
                )
            if cap.qualified_open(d, symbol):
                targets[symbol] = target
        if set(book.held) - d.tape.keys():
            raise ValueError("Missing quote")
        book.settle(*d.inputs, targets)
        book.mixed.observe(book, d.spy, {s: d.tape[s][-1, 2] for s in book.held})
        risk = advance_risk(risk, book.nav, d.spy > d.spy_open)
        if storage is not None:
            storage["daily"].append(
                {
                    **info,
                    "date": str(d.day),
                    "nav": book.nav,
                    "dd": book.dd,
                    "level": risk["level"],
                    "cut_next": risk["cut"],
                    "wait": risk["wait"],
                    "positions": len(book.held),
                }
            )
    if storage is not None:
        storage["accounts"].append({**info, **e74.measures(book, capital)})
    return risk


def guide(days):
    return [{s: p.weights[s] for s in p.targets} for p in cap.guides(days, "A")]


def compare(days, guides, book, risk, period, rule, storage):
    months = sorted({str(d.day)[:7] for d in days})
    run(days, guides, e74.inherit(book), risk, rule, "D", "all", storage, period)
    for control in FIXED:
        for month in ["all", *months]:
            run(days, guides, e74.inherit(book), risk, rule, control, month, storage, period)


def replay(job):
    selection, bp = job
    rule = RULES[selection]
    storage = {f: [] for f in FILES}
    with threadpool_limits(limits=1), patch.multiple(engine, OUT=previous.OUT, FLAGS=["D"]):
        market, dates, cut, paths = cap.load()
        days = cap.prepare(market, dates, paths, selection)
        base.modern_inputs(market, days, dates)
        engine.attach(days, selection)
        crossings = set()
        with cap.engine.audit_settlement(market, crossings):
            full = cap.engine.replay.reset(days)
            guides = guide(full)
            book = e74.start(full, bp)
            risk = {"nav": [cap.TOTAL], "level": 0, "cut": 0, "wait": 0}
            compare(full, guides, book, risk, "whole", rule, storage)
            state = run(full[:cut], guides[:cut], book, risk, rule, "D", "all")
            if len(book.held) != 5 or len(state["nav"]) != 11:
                raise ValueError("Missing inherited holdings")
            compare(full[cut:], guides[cut:], book, state, "ongoing", rule, storage)
            fresh = cap.engine.replay.reset(days[cut:])
            compare(fresh, guide(fresh), e74.start(fresh, bp), risk, "fresh", rule, storage)
        if crossings:
            raise ValueError("Price discontinuity")
    rows = pd.DataFrame(storage["accounts"])
    archive = pd.read_csv(e74.DOC / "accounts.csv")
    mask = (
        (archive.selection == selection)
        & (archive.bp == bp)
        & archive.period.isin(["ongoing", "whole", "fresh"])
        & archive.arm.isin(["D", *FIXED])
    )
    old = archive[mask].rename(columns={"arm": "control"})
    fields = ["initial", "end", "dd", "fees", "exposure", "buys"]

    def ordered(x):
        return x.set_index(["period", "control"], verify_integrity=True).sort_index()[fields]

    pd.testing.assert_frame_equal(ordered(rows[rows.month == "all"]), ordered(old), rtol=0, atol=1e-6)
    for name, data in storage.items():
        pd.DataFrame(data).assign(selection=selection, bp=bp).to_csv(OUT / f"{selection}_{bp}_{name}.csv", index=False)
    print(selection, bp, len(rows), "matched E74", flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "inputs.json").write_text(json.dumps(inputs(), indent=2), encoding="utf-8")
    with ProcessPoolExecutor(max_workers=4) as executor:
        list(executor.map(replay, [(s, bp) for s in RULES for bp in (8, 18)]))


if __name__ == "__main__":
    main()
