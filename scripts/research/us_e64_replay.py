"""E64. Matched launches and concentration checks against A and B5."""

from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch

import pandas as pd

from scripts.research import us_e62_replay as engine
from scripts.research.us_e63_replay import check_reference
from scripts.research.us_e64_selection import ARMS, CONTROLS, DOC, OUT, prior


def run(arms):
    with patch.multiple(engine, DOC=DOC, OUT=OUT, ARMS=ARMS), patch.object(engine.replay, "compare", check_reference):
        return engine.run_group(arms)


def verify():
    old = pd.read_csv(prior.DOC / "accounts.csv")
    equity = pd.read_csv(prior.DOC / "equity.csv")
    for arm, original in CONTROLS.items():
        for suffix, ref in [("runs", old), ("equity", equity)]:
            actual = pd.read_csv(OUT / f"{arm}_{suffix}.csv")
            expected = ref[ref.arm.eq(original)].assign(arm=arm).reset_index(drop=True)
            pd.testing.assert_frame_equal(actual, expected, rtol=0, atol=1e-6)


def exclusions(results):
    plans = {a: results[a][0] for a in ARMS}
    events = {a: results[a][1] for a in ARMS}
    with patch.multiple(engine, DOC=DOC, OUT=OUT), patch.object(engine.replay, "OUT", OUT):
        market, dates, _ = engine.market()
        crossings = set()
        omitted, singles = [], []
        with engine.audit_settlement(market, crossings):
            for arm in ARMS:
                days, _ = engine.replay.prepare(market, arm, dates)
                # Compare each strategy and both controls on exactly its own top three contributors.
                with patch.object(engine.replay, "ARMS", ARMS if arm in CONTROLS else (arm,)):
                    rows = engine.replay.omissions(days, {arm: plans[arm]}, events)
                omitted.extend(rows)
                for name in sorted({s for row in rows for s in row["excluded"].split()}):
                    seq = [{s: w for s, w in day.items() if s != name} for day in plans[arm]]
                    marks, _ = engine.replay.base.simulate(days, seq, engine.replay.base.TOTAL, 8)
                    singles.append({"arm": arm, "excluded": name, "end": marks[-1, 0]})
    pd.DataFrame(omitted).to_csv(DOC / "omissions.csv", index=False)
    one = pd.DataFrame(singles)
    for arm in CONTROLS:
        one[arm] = one.excluded.map(one[one.arm.eq(arm)].set_index("excluded").end)
    one.to_csv(DOC / "single_exclusions.csv", index=False)
    audit = {a: results[a][2] for a in ARMS}
    audit["omissions"] = sorted(crossings)
    pd.DataFrame([{"arm": a, "crossings": len(v), "details": str(v)} for a, v in audit.items()]).to_csv(
        DOC / "crossings.csv", index=False
    )
    print("Omissions", len(omitted), len(one), "crossings", sum(map(len, audit.values())))


def main():
    engine.replay.base.verify_sources()
    results = {}
    with ProcessPoolExecutor(max_workers=6) as executor:
        for group in executor.map(run, [ARMS[i::6] for i in range(6)]):
            results.update(group)
    verify()
    exclusions(results)


if __name__ == "__main__":
    main()
