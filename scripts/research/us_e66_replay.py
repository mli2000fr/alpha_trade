"""E66: freeze E65-A pilot targets for each paired start; no new model inference."""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e66_allocation as sizing
from scripts.research.us_e66_allocation import ARMS, DOC, OUT, cap


def verify(selection, accounts, equity):
    reference = pd.read_csv(cap.DOC / "accounts.csv")
    original = pd.read_csv(cap.DOC / "equity.csv")
    for arm, old in [("A", "A"), ("B", "F")]:
        ref = reference[(reference.selection == selection) & (reference.arm == old)]
        ours = accounts[accounts.arm.eq(arm)]
        keys = ["period", "start", "last", "bp"]
        if len(ours) != 150 or len(ref) != 150:
            raise ValueError("Incomplete launches")
        both = ref.merge(ours, on=keys, validate="1:1", how="left")
        for field in ("end", "dd", "exposure", "buys", "fees"):
            np.testing.assert_allclose(both[field + "_x"], both[field + "_y"], rtol=0, atol=1e-6)
        a = original[(original.selection == selection) & (original.arm == old)].set_index("date").nav
        b = equity[(equity.arm == arm) & (equity.bp == 8)].set_index("date").nav
        pd.testing.assert_series_equal(a, b, rtol=0, atol=1e-6)


def replay(selection):
    with threadpool_limits(limits=1):
        m, dates, cut, paths = cap.load()
        days = cap.prepare(m, dates, paths, selection)
        sizing.modern_inputs(m, days, dates)
        cache, crossings = {}, set()
        rows, curves, decisions, orders = [], [], [], []
        with cap.engine.audit_settlement(m, crossings):
            for period, first, last in cap.engine.replay.spans(len(days), cut):
                if first in cache:
                    span, guides = cache[first]
                else:
                    span = cap.engine.replay.reset(days[first:last])
                    seq = cap.guides(span, "A")
                    guides = [{s: plan.weights[s] for s in plan.targets} for plan in seq]
                    if first < 25 or first == cut:
                        cache[first] = span, guides
                span, guides = span[: last - first], guides[: last - first]
                main = period in ("continuous", "reference", "fresh")
                for arm in ARMS:
                    for bp in (8, 18) if main else (8,):
                        trace = period == "continuous"
                        row, daily, proposals, events = sizing.comparison(
                            span, guides, arm, bp, trace=trace, control=main
                        )
                        rows.append({"period": period, "offset": first, **row})
                        if trace:
                            for dest, part in ((curves, daily), (decisions, proposals), (orders, events)):
                                dest.extend({**t, "arm": arm, "bp": bp} for t in part)
                if period == "continuous":
                    print(selection, [(r["arm"], round(r["end"])) for r in rows if r["bp"] == 8], flush=True)
        if crossings:
            raise ValueError(f"Unverified price discontinuities {crossings}")
        frames = {
            name: pd.DataFrame(data).assign(selection=selection)
            for name, data in (("accounts", rows), ("equity", curves), ("decisions", decisions), ("orders", orders))
        }
        verify(selection, frames["accounts"], frames["equity"])
        for name, frame in frames.items():
            frame.to_csv(OUT / f"{selection}_{name}.csv", index=False)
        return selection


def main():
    DOC.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    cap.engine.replay.base.verify_sources()
    sizing.verified(sizing.E61, [sizing.REGIMES])
    sizing.verified(
        cap.DOC,
        [
            cap.DOC / "accounts.csv",
            cap.DOC / "equity.csv",
            cap.source.prior.RANKS,
            cap.source.DOC / "selections.csv",
            cap.engine.SIP,
            *(cap.source.OUT / (s + ".parquet") for s in cap.LISTS),
            *(cap.source.OUT / name for name in cap.source.prior.ARCHIVES),
        ],
    )
    with ProcessPoolExecutor(max_workers=4) as executor:
        for selection in executor.map(replay, cap.LISTS):
            print("Matched E65", selection, flush=True)


if __name__ == "__main__":
    main()
