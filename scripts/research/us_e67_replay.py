"""E67. Pair each start to E66, keeping the original forecast and settlement."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e67_reprise import CANDIDATES, DOC, OUT, REFERENCES, attach, base, cap, history, simulate


def verify(selection, accounts, equity):
    legacy = selection == "B29"
    ref = pd.read_csv(base.DOC / ("historical.csv" if legacy else "accounts.csv"))
    curves = pd.read_csv(base.DOC / ("historical_equity.csv" if legacy else "equity.csv"))
    if not legacy:
        ref = ref[ref.selection == selection]
        curves = curves[curves.selection == selection].assign(period="continuous")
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
    attach(days, False)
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
            simulate(span[: last - first], guides[: last - first], selection, period, first, storage)
    if crossings:
        raise ValueError("Unexpected price discontinuity")


def replay(selection):
    storage = {name: [] for name in ("accounts", "equity", "decisions", "orders")}
    with threadpool_limits(limits=1):
        if selection == "B29":
            ref, days, guides = history.inputs()
            attach(days, True)
            simulate(days, guides, selection, "continuous", 0, storage)
            start, last = ref.index.get_loc(history.HIGH), ref.index.get_loc(history.LOW)
            simulate(days[start:last], guides[start:last], selection, "winter", start, storage)
        else:
            modern(selection, storage)
        frames = {name: pd.DataFrame(data).assign(selection=selection) for name, data in storage.items()}
        verify(selection, frames["accounts"], frames["equity"])
        for name, frame in frames.items():
            frame.to_csv(OUT / f"{selection}_{name}.csv", index=False)
        print("Matched E66", selection, flush=True)
        return selection


def main():
    DOC.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    cap.engine.replay.base.verify_sources()
    base.verified(base.DOC, [Path(f) for f in json.loads((base.DOC / "manifest.json").read_bytes())["sha256"]])
    base.verified(history.E59, [CANDIDATES])
    with ProcessPoolExecutor(max_workers=4) as executor:
        list(executor.map(replay, (*cap.LISTS, "B29")))


if __name__ == "__main__":
    main()
