"""E101. Record the original E98 pilot books immediately before each forecast."""

import json
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e100_replay as prior
from scripts.research.us_e98_votes import ID, PILOTS, aggregate, e, old

DOC = Path("doc/backtesting/us_e101_retraits_20261230")
DAY = ID[:-1]


def snapshot(days, name):
    pilot = e.e62.replay.base.pilot
    recorded = []
    with e.e82.documented_move() if name == "R85" else nullcontext():
        forecast = pilot.forecast

        def observe(book, index, prices, entry, scored, history, **kw):
            d = days[len(recorded)]
            if index != len(recorded) or entry != d.day or prices.dates[-1] != d.signal or d.signal.date() >= entry:
                raise ValueError("Wrong pilot clock")
            held = set(book.held)
            allowed = set(scored.symbol)
            if not index and held:
                raise ValueError("Nonempty launch")
            recorded.append((held, allowed))
            return forecast(book, index, prices, entry, scored, history, **kw)

        with patch.object(pilot, "forecast", observe):
            plans = e.engine.proposals(days)
    return zip(days, recorded, plans, strict=True)


def batch(starts):
    rows = []
    votes = []
    crossings = set()
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        with e.e62.audit_settlement(m, crossings):
            for start in starts:
                for name in PILOTS:
                    days = e.e62.replay.reset(raw[name][start : start + old.horizon(start)])
                    for day, (held, allowed), plan in snapshot(days, name):
                        if set(plan) - allowed or set(plan) & held or allowed - set(day.lookup):
                            raise ValueError("Inconsistent pilot decision")
                        key = (start, str(day.day), str(day.signal.date()))
                        rows.append((*key, name, *[" ".join(sorted(x)) for x in (held, allowed, plan)]))
                        votes.extend((*key, s, name, w) for s, w in plan.items())
    if crossings - {("2026-03-03", "ZD")}:
        raise ValueError(crossings)
    return rows, votes


def validate(snap, votes):
    calendar = prior.read("signals").query("bp==8")[DAY]
    expected = calendar.merge(pd.DataFrame({"pilot": PILOTS}), how="cross")
    idx = DAY + ["pilot"]
    pd.testing.assert_index_equal(
        expected.set_index(idx, verify_integrity=True).sort_index().index,
        snap.set_index(idx, verify_integrity=True).sort_index().index,
    )
    ref = prior.read("votes", prior.VOTES)
    pd.testing.assert_frame_equal(
        aggregate(votes).set_index(ID).sort_index(), ref.set_index(ID).sort_index(), check_names=False, check_exact=True
    )
    return len(ref)


def main():
    manifests = [
        prior.DOC / "manifest.json",
        *[
            Path(p)
            for p in json.loads((prior.DOC / "replay.json").read_bytes())["sha256"]
            if p.endswith("manifest.json")
        ],
    ]
    for file in manifests:
        for path, sha in json.loads(file.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    rows = []
    votes = []
    with ProcessPoolExecutor(max_workers=3) as pool:
        for data, streams in pool.map(batch, [old.STARTS[i::3] for i in range(3)]):
            rows.extend(data)
            votes.extend(streams)
            print("Snapshots", len(rows), flush=True)
    snap = pd.DataFrame(rows, columns=[*DAY, "pilot", "held", "eligible", "proposed"]).sort_values(DAY + ["pilot"])
    matched = validate(snap, votes)
    snap.to_csv(DOC / "snapshots.csv", index=False)
    files = [
        *manifests,
        DOC / "protocole.md",
        DOC / "snapshots.csv",
        Path("scripts/research/us_e101_snapshots.py"),
        Path("service/q051_paper/pilot.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("scripts/research/us_e54_consensus.py"),
    ]
    report = {
        "snapshots": len(rows),
        "matched": matched,
        "proposals": len(votes),
        "sha256": {p.as_posix(): e.digest(p) for p in files},
    }
    (DOC / "snapshots.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Matched", matched)


if __name__ == "__main__":
    main()
