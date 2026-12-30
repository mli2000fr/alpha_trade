"""E63: compare the seven policies on the frozen E62 price tape."""

from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import pandas as pd

from scripts.research import us_e62_replay as engine
from scripts.research.us_e63_selection import ARMS, DOC, OUT, old


def check_reference(rows):
    a = pd.DataFrame(rows)
    a[["start", "last"]] = a[["start", "last"]].astype(str)
    prior = pd.read_csv(old.DOC / "accounts.csv")
    f = prior[prior.arm.eq("F")].assign(arm="A").reset_index(drop=True)
    if len(a) != 150:
        raise ValueError("Reference launches")
    pd.testing.assert_frame_equal(a, f, rtol=0, atol=1e-6)


def run(arms):
    with patch.multiple(engine, DOC=DOC, OUT=OUT, ARMS=ARMS), patch.object(engine.replay, "compare", check_reference):
        return engine.run_group(arms)


def main():
    engine.replay.base.verify_sources()
    results = {}
    with ProcessPoolExecutor(max_workers=3) as executor:
        for group in executor.map(run, ["ABG", "CD", "EF"]):
            results.update(group)
    plans = {a: results[a][0] for a in ARMS}
    events = {a: results[a][1] for a in ARMS}
    with patch.multiple(engine, DOC=DOC, OUT=OUT), patch.multiple(engine.replay, OUT=OUT, ARMS=ARMS):
        m, dates, _ = engine.market()
        crossings = set()
        omitted = []
        singles = []
        with engine.audit_settlement(m, crossings):
            for arm in ARMS:
                # Each policy must retain its own opening marks when proposals are removed.
                days, _ = engine.replay.prepare(m, arm, dates)
                rows = engine.replay.omissions(days, {arm: plans[arm]}, events)
                omitted.extend(rows)
                names = {s for row in rows if row["origin"] in ("A", arm) for s in row["excluded"].split()}
                if arm == "A":
                    names = {s for row in rows for s in row["excluded"].split()}
                for name in sorted(names):
                    seq = [{s: w for s, w in day.items() if s != name} for day in plans[arm]]
                    marks, _ = engine.replay.base.simulate(days, seq, engine.replay.base.TOTAL, 8)
                    singles.append({"arm": arm, "excluded": name, "end": marks[-1, 0]})
    pd.DataFrame(omitted).to_csv(DOC / "omissions.csv", index=False)
    one = pd.DataFrame(singles)
    one["reference"] = one.excluded.map(one[one.arm.eq("A")].set_index("excluded").end)
    one["gap"] = one.end - one.reference
    one.to_csv(DOC / "single_exclusions.csv", index=False)
    audit = {a: results[a][2] for a in ARMS}
    audit["omissions"] = sorted(crossings)
    pd.DataFrame([{"arm": a, "crossings": len(v), "details": str(v)} for a, v in audit.items()]).to_csv(
        DOC / "crossings.csv", index=False
    )
    print("Crossings", audit)


if __name__ == "__main__":
    main()
