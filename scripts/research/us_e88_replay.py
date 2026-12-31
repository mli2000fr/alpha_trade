"""E88. Test collective cuts using only settled E87 pilot marks and the frozen slates."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e87_replay as source

DOC = Path("doc/backtesting/us_e88_collectif_20261229")
e = source.e
old = source.old
ARMS = (*source.ARMS, "E87-B")
KEY = ["offset", "bp", "arm"]


def collective(nav):
    """Row i is fixed before settlement i. Mark zero is the five cash accounts."""
    x = np.asarray(nav, dtype=float)
    if x.ndim != 2 or x.shape[1] != 5 or not np.isfinite(x).all() or (x <= 0).any():
        raise ValueError("Invalid pilot panel")
    marks = np.vstack([np.full(5, e.CAPITAL), x])
    totals = marks.sum(axis=1)
    records = []
    step = 0
    for i in range(len(x)):
        count = 0
        recent = previous = ten = None
        trend = False
        if i >= 10:
            count = int(((marks[i] < marks[i - 5]) & (marks[i] < marks[i - 10])).sum())
            recent = totals[i] / totals[i - 5] - 1
            previous = totals[i - 5] / totals[i - 10] - 1
            ten = totals[i] / totals[i - 10] - 1
            trend = bool(recent < 0 and ten < 0 and recent < previous)
        target = count - 2 + int(trend) if count >= 3 else 0
        step += (target > step) - (target < step)
        records.append(
            {
                "completed": i,
                "losing": count,
                "recent5": recent,
                "previous5": previous,
                "last10": ten,
                "target": target,
                "step": step,
                "A": 1.0,
                "B": 0.75 if count >= 3 else 1.0,
                "C": 0.75 if trend else 1.0,
                "D": 1 - step / 16,
                "U": 0.95 if i >= 10 else 1.0,
            }
        )
    return pd.DataFrame(records)


def requests(frame):
    books = {}
    for row in frame[frame.arm.isin(["A", "B"])].itertuples():
        plan = books.setdefault((row.offset, row.bp, row.arm, row.entry), {})
        if row.rank != len(plan) + 1 or row.symbol in plan or not 0 <= row.size <= 1:
            raise ValueError("Invalid ranking")
        plan[row.symbol] = row.size
    return books


def replay(market, raw, pilots, books):
    data = {name: [] for name in (*e.engine.FILES, "signals")}
    crossings = set()
    with e.e62.audit_settlement(market, crossings):
        for start in old.STARTS:
            n = old.horizon(start)
            paths = [e.e62.replay.reset(raw[a][start : start + n]) for a in e.SOLO]
            days = [e.merged(x) for x in zip(*paths, strict=True)]
            for bp in e.engine.FEES:
                group = pilots[start, bp].reset_index(drop=True)
                if list(group.entry) != [str(d.day) for d in days] or list(group.signal) != [
                    str(d.signal.date()) for d in days
                ]:
                    raise ValueError("Displaced signals")
                factors = collective(group[list(e.SOLO)].values)
                tape = pd.concat([group[["offset", "bp", "signal", "entry"]], factors], axis=1)
                data["signals"].extend(tape.to_dict("records"))
                base = [books.get((start, bp, "A", d), {}) for d in group.entry]
                for arm in ARMS:
                    if arm == "E87-B":
                        targets = [books.get((start, bp, "B", d), {}) for d in group.entry]
                    else:
                        targets = [
                            {s: w * f for s, w in plan.items()} for plan, f in zip(base, factors[arm], strict=True)
                        ]
                    if any(list(plan) != list(ref) for plan, ref in zip(targets, base, strict=True)):
                        raise ValueError("Order changed")
                    e.engine.simulate(days, targets, arm, bp, "launch", start, data)
    if crossings - {("2026-03-03", "ZD")}:
        raise ValueError(crossings)
    return data


def verify(data):
    src = pd.read_csv(source.DOC / "daily.csv", float_precision="round_trip")
    key = [*KEY, "date"]

    def index(frame):
        return frame.fillna({"held": "", "previous": ""}).set_index(key, verify_integrity=True).sort_index()

    expected = index(src[src.arm.isin(["A", "B"])].replace({"arm": {"B": "E87-B"}}))
    daily = pd.DataFrame(data["daily"])
    actual = index(daily[daily.arm.isin(["A", "E87-B"])])
    pd.testing.assert_frame_equal(actual, expected, rtol=0, atol=1e-6)
    return len(expected)


def main():
    manifests = [d / "manifest.json" for d in (source.DOC, source.prev.DOC, old.DOC, old.r.DOC, e.DOC, e.e82.DOC)]
    files = [*manifests, DOC / "protocole.md", Path("scripts/research/us_e88_replay.py")]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    pilots = pd.read_csv(source.DOC / "pilots.csv", float_precision="round_trip")
    books = requests(pd.read_csv(source.DOC / "requests.csv", float_precision="round_trip"))
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        data = replay(m, raw, dict(tuple(pilots.groupby(["offset", "bp"]))), books)
    matched = verify(data)
    for name, rows in data.items():
        path = DOC / f"{name}.csv"
        pd.DataFrame(rows).to_csv(path, index=False)
        files.append(path)
    meta = {"matched": matched, "sha256": {p.as_posix(): e.digest(p) for p in files}}
    (DOC / "replay.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("Matched", matched)


if __name__ == "__main__":
    main()
