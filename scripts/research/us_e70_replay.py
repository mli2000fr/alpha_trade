"""E70: per-symbol exceptions to E68-C. No changes to order selection or real accounts."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e70_gagnants import (
    ARMS,
    DOC,
    EXCEPTIONS,
    FLAG,
    FLAGS,
    OUT,
    REFERENCES,
    base,
    cap,
    history,
    prior,
)
from scripts.research.us_e70_gagnants import (
    verify as verify_features,
)


def attach(days, selection):
    prior.attach(days, selection)
    x = pd.read_parquet(
        OUT / ("B29.parquet" if selection == "B29" else "E49.parquet"), columns=["signal", "symbol", *FLAGS, "votes"]
    )
    groups = dict(iter(x.groupby("signal")))
    for d in days:
        z = groups[pd.Timestamp(d.signal)]
        d.votes = (
            z[z.symbol.isin(d.names)].drop(columns="signal").set_index("symbol", verify_integrity=True).to_dict("index")
        )


def allow(arm, cut, flags, disabled):
    return not disabled and cut > 0 and arm in FLAG and bool(flags[FLAG[arm]])


def run(days, guides, arm, bp, legacy, trace, *, control_month=None):
    book = cap.Book("account", cap.settings("A"), cap.TOTAL, bp / 10000, 0.065)
    if not legacy:
        book.mixed.observe(book, days[0].spy_open, {})
    gate = prior.prior.Gate()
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
            override = allow(arm, cut, flags, disabled)
            factor = 1.0 if override else defensive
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
    trace = legacy or period == "continuous"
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
            if trace:
                for name, part in (("equity", daily), ("decisions", proposals), ("orders", orders)):
                    storage[name].extend({**v, "period": period, "arm": arm, "bp": bp} for v in part)


def sensitivity(days, guides):
    rows = []
    for arm in EXCEPTIONS:
        for bp in (8, 18):
            for month in sorted({str(d.day)[:7] for d in days}):
                row = run(days, guides, arm, bp, False, False, control_month=month)[0]
                rows.append(dict(row, month=month))
    pd.DataFrame(rows).to_csv(OUT / "sensitivity.csv", index=False)


def verify(selection, accounts, equity):
    ref = pd.read_csv(prior.DOC / "accounts.csv")
    curves = pd.read_csv(prior.DOC / "equity.csv")
    ref = ref[ref.selection == selection]
    curves = curves[curves.selection == selection]
    for frame, original, keys, fields in (
        (
            accounts,
            ref,
            ["period", "start", "last", "bp"],
            ["end", "dd", "fees", "exposure", "buys", "factor", "proposed"],
        ),
        (equity, curves, ["period", "date", "bp"], ["nav", "positions", "bought"]),
    ):
        for arm in REFERENCES:
            left = frame[frame.arm == arm].set_index(keys, verify_integrity=True)[fields].sort_index()
            right = original[original.arm == arm].set_index(keys, verify_integrity=True)[fields].sort_index()
            pd.testing.assert_frame_equal(left, right, atol=1e-6, rtol=0, check_dtype=False)


def modern(selection, storage):
    m, dates, cut, paths = cap.load()
    days = cap.prepare(m, dates, paths, selection)
    base.modern_inputs(m, days, dates)
    attach(days, selection)
    cache, crossings = {}, set()
    with cap.engine.audit_settlement(m, crossings):
        for period, first, last in cap.engine.replay.spans(len(days), cut):
            if first in cache:
                span, guides = cache[first]
            else:
                span = cap.engine.replay.reset(days[first:last])
                guides = [{s: plan.weights[s] for s in plan.targets} for plan in cap.guides(span, "A")]
                if first < 25 or first == cut:
                    cache[first] = span, guides
            if len(span) < last - first:
                raise ValueError("Incomplete cached span")
            if selection == "B5" and period == "continuous":
                sensitivity(span, guides)
            simulate(span[: last - first], guides[: last - first], selection, period, first, storage)
    if crossings:
        raise ValueError("Unexpected price discontinuity")


def replay(selection):
    storage = {name: [] for name in ("accounts", "equity", "decisions", "orders")}
    with threadpool_limits(limits=1):
        if selection == "B29":
            ref, days, guides = history.inputs()
            attach(days, selection)
            simulate(days, guides, selection, "continuous", 0, storage)
            start, last = ref.index.get_loc(history.HIGH), ref.index.get_loc(history.LOW)
            simulate(days[start:last], guides[start:last], selection, "winter", start, storage)
        else:
            modern(selection, storage)
        frames = {name: pd.DataFrame(data).assign(selection=selection) for name, data in storage.items()}
        verify(selection, frames["accounts"], frames["equity"])
        for name, frame in frames.items():
            frame.to_csv(OUT / f"{selection}_{name}.csv", index=False)
        print("Matched E69", selection, flush=True)
        return selection


def main():
    DOC.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    verify_features()
    cap.engine.replay.base.verify_sources()
    base.verified(prior.DOC, [Path(f) for f in json.loads((prior.DOC / "manifest.json").read_bytes())["sha256"]])

    with ProcessPoolExecutor(max_workers=4) as executor:
        list(executor.map(replay, (*cap.LISTS, "B29")))


if __name__ == "__main__":
    main()
