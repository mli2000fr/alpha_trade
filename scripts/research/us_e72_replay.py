"""Offline E72 sizing experiment, reusing E70 settlement and frozen E71 signals."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e70_replay as engine
from scripts.research import us_e71_rebonds as previous
from scripts.research.us_e70_replay import history
from scripts.research.us_e71_rebonds import base, cap

DOC = Path("doc/backtesting/us_e72_progression_20261228")
OUT = Path("artifacts/research/us_e72_progression/20261228-v1")
PARTIAL = {"E72A": 0.25, "E72B": 0.50, "E72C": 0.75}
RESTORE = {**PARTIAL, "E71D": 1.0}
ARMS = ("N", "C", *RESTORE)
FILES = ("accounts", "equity", "decisions", "orders", "concentration")


def multiplier(arm, cut, confirmed, disabled=False):
    if cut not in range(4) or arm not in ARMS:
        raise ValueError("Invalid sizing inputs")
    if arm == "N":
        return 1.0
    restored = RESTORE.get(arm, 0.0) if not disabled and pd.notna(confirmed) and confirmed else 0.0
    return 1.0 - 0.25 * cut * (1.0 - restored)


# Keep the same daily chronology as E70. Apply the partial amount before mixed protection.
def run(days, guides, arm, bp, legacy, trace, *, control_month=None, exclude=None):
    book = cap.Book("account", cap.settings("A"), cap.TOTAL, bp / 10000, 0.065)
    if not legacy:
        book.mixed.observe(book, days[0].spy_open, {})
    gate = engine.prior.prior.Gate()
    overrides = 0
    nav, daily, decisions = [book.nav], [], []
    total = adjusted = 0.0
    proposed = reduced = streak = confirmed = expired = waiting = 0
    for d, weights in zip(days, guides, strict=True):
        level = base.portfolio_level(nav)
        streak = streak + 1 if len(nav) > 1 and nav[-1] > nav[-2] else 0
        status = gate.advance("N" if arm == "N" else "C", level, streak, d.flags)
        cut = gate.cut
        disabled = bool(control_month and str(d.day).startswith(control_month))
        confirmed += status == "confirmed"
        expired += status.endswith("expired")
        waiting += status == "wait"
        defensive = 1.0 - cut * 0.25
        targets = {}
        if trace:
            info = {
                "signal": str(pd.Timestamp(d.signal).date()),
                "level": level,
                "cut": cut,
                "status": status,
                "streak": streak,
                "defensive": defensive,
                "mixed": book.mixed.factor,
            }
        for s, w in weights.items():
            flags = d.votes[s]
            factor = multiplier(arm, cut, flags["D"], disabled or s == exclude)
            override = factor > defensive
            overrides += int(override)
            total += w
            adjusted += factor * w
            proposed += 1
            reduced += int(factor < 1)
            targets[s] = w * (factor * book.mixed.factor)
            if trace:
                decisions.append(
                    {
                        **info,
                        "override": override,
                        "multiplier": factor,
                        **flags,
                        "entry": str(d.day),
                        "symbol": s,
                        "base": w,
                        "target": targets[s],
                    }
                )
        if not legacy:
            targets = {s: w for s, w in targets.items() if cap.qualified_open(d, s)}
        if set(book.held) - d.tape.keys():
            raise ValueError("Missing holding price")
        bought = book.settle(*d.inputs, targets)
        book.mixed.observe(book, d.spy, {s: d.tape[s][-1, 2] for s in book.held})
        nav.append(book.nav)
        if trace:
            daily.append(
                {**info, "date": str(d.day), "nav": book.nav, "positions": len(book.held), "bought": len(bought)}
            )
    row = {
        "arm": arm,
        "bp": bp,
        "start": str(days[0].day),
        "last": str(days[-1].day),
        "end": book.nav,
        "dd": book.dd,
        "exposure": book.exposure / book.bars,
        "buys": sum(o["reason"] == "OPEN" for o in book.orders),
        "fees": book.fees,
        "factor": adjusted / total if total else 1.0,
        "proposed": proposed,
        "reduced": reduced,
        "confirmed": confirmed,
        "expired": expired,
        "waiting": waiting,
        "overrides": overrides,
    }
    return row, daily, decisions, book.orders


def simulate(days, guides, selection, period, offset, storage):
    legacy = selection == "B29"
    main = legacy or period in ("continuous", "reference", "fresh")
    trace = legacy or period in ("continuous", "fresh")
    for arm in ARMS:
        for bp in (8, 18) if main else (8,):
            row, daily, proposals, orders = run(days, guides, arm, bp, legacy, trace)
            if main:
                row["constant"] = (
                    row["end"]
                    if row["factor"] == 1
                    else base.run(days, guides, "A", bp, historical=legacy, fixed=row["factor"])[0]["end"]
                )
            if legacy:
                nav = {d["date"]: d["nav"] for d in daily}
                row["stress"] = nav[history.LOW] / nav.get(history.HIGH, cap.TOTAL) - 1
                row["early"] = nav[history.MID] / nav.get(history.HIGH, cap.TOTAL) - 1
            storage["accounts"].append({"period": period, "offset": offset, **row})
            if trace and arm in RESTORE:
                for symbol in sorted({p["symbol"] for p in proposals if p["override"]}):
                    check = run(days, guides, arm, bp, legacy, False, exclude=symbol)[0]
                    storage["concentration"].append(
                        {
                            "period": period,
                            "arm": arm,
                            "bp": bp,
                            "symbol": symbol,
                            "original": row["end"],
                            "end": check["end"],
                            "dd": check["dd"],
                            "buys": check["buys"],
                        }
                    )
            if trace:
                for name, part in (("equity", daily), ("decisions", proposals), ("orders", orders)):
                    storage[name].extend({**v, "period": period, "arm": arm, "bp": bp} for v in part)


def sensitivity(days, guides):
    data = []
    for arm in RESTORE:
        for bp in (8, 18):
            for month in sorted({str(d.day)[:7] for d in days}):
                row = run(days, guides, arm, bp, False, False, control_month=month)[0]
                data.append({**row, "month": month})
    pd.DataFrame(data).to_csv(OUT / "sensitivity.csv", index=False)


def replay(selection):
    storage = {name: [] for name in FILES}
    # Process-local hooks reuse the verified E70 preparation, spans and proposal cache.
    with (
        threadpool_limits(limits=1),
        patch.multiple(engine, OUT=previous.OUT, FLAGS=["D"], simulate=simulate, sensitivity=sensitivity),
    ):
        if selection == "B29":
            ref, days, guides = history.inputs()
            engine.attach(days, selection)
            simulate(days, guides, selection, "continuous", 0, storage)
            start, last = ref.index.get_loc(history.HIGH), ref.index.get_loc(history.LOW)
            simulate(days[start:last], guides[start:last], selection, "winter", start, storage)
        else:
            engine.modern(selection, storage)
    frames = {k: pd.DataFrame(v).assign(selection=selection) for k, v in storage.items()}
    curves = frames["equity"]
    engine.verify(selection, frames["accounts"], curves[curves.period != "fresh"])
    for k, data in frames.items():
        data.to_csv(OUT / f"{selection}_{k}.csv", index=False)
    print(selection, len(frames["accounts"]), len(frames["concentration"]), flush=True)


def inputs():
    previous.verify()
    cap.engine.replay.base.verify_sources()
    hashes = json.loads((previous.DOC / "manifest.json").read_bytes())["sha256"]
    base.verified(previous.DOC, [Path(f) for f in hashes])
    paths = [DOC / "protocole.md", Path(__file__).resolve().relative_to(Path.cwd()), previous.DOC / "manifest.json"]
    return {f.as_posix(): cap.source.digest(f) for f in paths}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frozen = inputs()
    (OUT / "inputs.json").write_text(json.dumps(frozen, indent=2), encoding="utf-8")
    with ProcessPoolExecutor(max_workers=4) as executor:
        list(executor.map(replay, ("B29", *cap.LISTS)))


if __name__ == "__main__":
    main()
