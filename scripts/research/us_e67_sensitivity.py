"""Descriptive only. Turn off the recovery action for each month or changed day."""

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e67_reprise import DOC, OUT, attach, base, cap, run


def evaluate(selection, arm):
    m, dates, _, paths = cap.load()
    days = cap.prepare(m, dates, paths, selection)
    base.modern_inputs(m, days, dates)
    attach(days, False)
    span = cap.engine.replay.reset(days)
    accounts = pd.read_csv(OUT / f"{selection}_accounts.csv").query("period=='continuous'").set_index(["bp", "arm"])
    rows = []
    crossings = set()
    with cap.engine.audit_settlement(m, crossings):
        guides = [{s: plan.weights[s] for s in plan.targets} for plan in cap.guides(span, "A")]
        for bp in (8, 18):

            def simulate(excluded, fee=bp):
                return run(span, guides, arm, fee, False, True, baseline_dates=excluded)

            ref = accounts.loc[(bp, arm[0] + "R"), "end"]
            orig, _, decisions, _ = simulate(set())
            np.testing.assert_allclose(orig["end"], accounts.loc[(bp, arm), "end"], atol=1e-6, rtol=0)
            np.testing.assert_allclose(simulate({d.day for d in span})[0]["end"], ref, atol=1e-6, rtol=0)
            changed = {t["entry"] for t in decisions if t["multiplier"] != 1 - t["level"] * 0.25}
            for kind, values in (("month", sorted({str(d.day)[:7] for d in span})), ("day", sorted(changed))):
                for key in values:
                    excluded = {d.day for d in span if str(d.day).startswith(key)}
                    alt = simulate(excluded)[0]
                    rows.append(
                        {
                            "selection": selection,
                            "arm": arm,
                            "bp": bp,
                            "kind": kind,
                            "excluded": key,
                            "original": orig["end"],
                            "reference": ref,
                            "end": alt["end"],
                            "dd": alt["dd"],
                            "vs_reference": alt["end"] - ref,
                            "contribution": orig["end"] - alt["end"],
                        }
                    )
    if crossings:
        raise ValueError("Unexpected discontinuity")
    return rows


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        output = evaluate("B5", "EA") + evaluate("C5", "EC")
        pd.DataFrame(output).to_csv(DOC / "sensitivity.csv", index=False)
