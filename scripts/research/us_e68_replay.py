"""E68. Pair all forecasts and recheck archived E67 controls."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e67_reprise as prior
from scripts.research.us_e68_confirmations import ARMS, BARS, DOC, OUT, REFERENCES, attach, base, cap, history, run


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
    for arm in "ABCDE":
        for bp in (8, 18):
            for month in sorted({str(d.day)[:7] for d in days}):
                row = run(days, guides, arm, bp, False, False, immediate_month=month)[0]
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
        for arm, old in REFERENCES.items():
            left = frame[frame.arm == arm].set_index(keys, verify_integrity=True)[fields].sort_index()
            right = original[original.arm == old].set_index(keys, verify_integrity=True)[fields].sort_index()
            pd.testing.assert_frame_equal(left, right, atol=1e-6, rtol=0, check_dtype=False)


def modern(selection, storage):
    m, dates, cut, paths = cap.load()
    days = cap.prepare(m, dates, paths, selection)
    base.modern_inputs(m, days, dates)
    attach(days, m).to_csv(OUT / f"{selection}_signals.csv", index_label="signal")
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
            attach(days).to_csv(OUT / f"{selection}_signals.csv", index_label="signal")
            simulate(days, guides, selection, "continuous", 0, storage)
            start, last = ref.index.get_loc(history.HIGH), ref.index.get_loc(history.LOW)
            simulate(days[start:last], guides[start:last], selection, "winter", start, storage)
        else:
            modern(selection, storage)
        frames = {name: pd.DataFrame(data).assign(selection=selection) for name, data in storage.items()}
        verify(selection, frames["accounts"], frames["equity"])
        for name, frame in frames.items():
            frame.to_csv(OUT / f"{selection}_{name}.csv", index=False)
        print("Matched E67", selection, flush=True)
        return selection


def main():
    DOC.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    cap.engine.replay.base.verify_sources()
    base.verified(prior.DOC, [Path(f) for f in json.loads((prior.DOC / "manifest.json").read_bytes())["sha256"]])
    base.verified(base.E61, [BARS])
    with ProcessPoolExecutor(max_workers=4) as executor:
        list(executor.map(replay, (*cap.LISTS, "B29")))


if __name__ == "__main__":
    main()
