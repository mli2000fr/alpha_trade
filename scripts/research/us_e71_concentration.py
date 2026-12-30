"""Post-hoc E71 diagnostic. Keep each ticker in B5, remove only its allocation exception."""

from copy import copy
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e71_rebonds import DOC, FLAG, FLAGS, OUT, base, cap, verify
from scripts.research.us_e71_replay import engine


def without_exception(days, symbol, flag):
    result = []
    for d in days:
        if symbol in d.votes:
            d = copy(d)
            d.votes = {**d.votes, symbol: {**d.votes[symbol], flag: False}}
        result.append(d)
    return result


def diagnose():
    archive = pd.read_csv(OUT / "B5_accounts.csv").set_index(["period", "bp", "arm"])
    m, dates, cut, paths = cap.load()
    days = cap.prepare(m, dates, paths, "B5")
    base.modern_inputs(m, days, dates)
    engine.attach(days, "B5")
    checks = []
    crossings = set()
    with cap.engine.audit_settlement(m, crossings):
        for period, first in [("continuous", 0), ("fresh", cut)]:
            span = cap.engine.replay.reset(days[first:])
            guides = [{s: plan.weights[s] for s in plan.targets} for plan in cap.guides(span, "A")]
            for bp in (8, 18):
                frame = archive.loc[(period, bp, slice(None)), :].droplevel(["period", "bp"])
                for arm in ("E71A", "E71D", "E71F"):
                    original, _, proposals, _ = engine.run(span, guides, arm, bp, False, True)
                    np.testing.assert_allclose(original["end"], frame.loc[arm, "end"], atol=1e-6, rtol=0)
                    for symbol in sorted({p["symbol"] for p in proposals if p["override"]}):
                        replay = without_exception(span, symbol, FLAG[arm])
                        row = engine.run(replay, guides, arm, bp, False, False)[0]
                        checks.append(
                            {
                                "period": period,
                                "arm": arm,
                                "bp": bp,
                                "symbol": symbol,
                                "original": original["end"],
                                "end": row["end"],
                                "dd": row["dd"],
                                "vs_C": row["end"] - frame.loc["C", "end"],
                                "impact": original["end"] - row["end"],
                            }
                        )
    if crossings:
        raise ValueError("Unexpected discontinuity")
    return pd.DataFrame(checks)


def main():
    verify()
    cap.engine.replay.base.verify_sources()
    with threadpool_limits(limits=1), patch.multiple(engine, FLAG=FLAG, FLAGS=FLAGS, OUT=OUT):
        result = diagnose()
    result.to_csv(DOC / "concentration.csv", index=False)
    print(len(result))
    print(result.query("symbol=='STX'").round(2).to_string(index=False))


if __name__ == "__main__":
    main()
