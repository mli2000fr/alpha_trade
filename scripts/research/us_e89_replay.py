"""E89. Restore some or all of each E87-B cut using settled pilot marks."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e88_replay as previous

DOC = Path("doc/backtesting/us_e89_reprise_20261229")
e = previous.e
source = previous.source
old = previous.old
ARMS = (*source.ARMS, "N")
KEY = previous.KEY


def recovery(nav):
    x = np.asarray(nav, dtype=float)
    if x.ndim != 2 or x.shape[1] != 5 or not np.isfinite(x).all() or (x <= 0).any():
        raise ValueError("Invalid pilot panel")
    totals = np.r_[len(e.SOLO) * e.CAPITAL, x.sum(axis=1)]
    returns = totals[1:] / totals[:-1] - 1
    streak = 0
    rows = []
    for i in range(len(x)):
        if i:
            streak = streak + 1 if totals[i] > totals[i - 1] else 0
        ready = i >= 10
        move = totals[i] / totals[i - 2] - 1 if i >= 2 else 0.0
        scale = np.abs(returns[i - 10 : i]).mean() if ready else 0.0
        fraction = min(1.0, max(0.0, move / (2 * scale))) if scale else 0.0
        rows.append(
            {
                "completed": i,
                "prior": totals[i],
                "streak": streak,
                "ret2": move,
                "scale": scale,
                "weak": bool(ready and totals[i] < min(totals[i - 5], totals[i - 10])),
                "A": 0.0,
                "B": float(ready and streak >= 2),
                "C": float(ready and streak >= 3),
                "D": fraction,
                "U": 0.5,
                "N": 1.0,
            }
        )
    return pd.DataFrame(rows)


def restore(reduced, normal, fraction):
    if list(reduced) != list(normal) or not 0 <= fraction <= 1:
        raise ValueError("Inconsistent restoration")
    if any(not 0 <= size <= normal[s] + 1e-14 for s, size in reduced.items()):
        raise ValueError("Invalid size")
    if fraction == 1:
        return normal.copy()
    return {s: w + fraction * (normal[s] - w) for s, w in reduced.items()}


def replay(market, raw, pilots, books):
    data = {name: [] for name in (*e.engine.FILES, "signals", "requests")}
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
                factors = recovery(group[list(e.SOLO)].values)
                tape = pd.concat([group[["offset", "bp", "signal", "entry"]], factors], axis=1)
                data["signals"].extend(tape.to_dict("records"))
                plans = {a: [] for a in ARMS}
                for row in tape.itertuples():
                    low = books.get((start, bp, "B", row.entry), {})
                    high = books.get((start, bp, "A", row.entry), {})
                    for a in ARMS:
                        plans[a].append(restore(low, high, getattr(row, a)))
                    for rank, s in enumerate(low, 1):
                        data["requests"].append(
                            {
                                "offset": start,
                                "bp": bp,
                                "entry": row.entry,
                                "rank": rank,
                                "symbol": s,
                                **{a: plans[a][-1][s] for a in ARMS},
                            }
                        )
                for a, targets in plans.items():
                    e.engine.simulate(days, targets, a, bp, "launch", start, data)
    if crossings - {("2026-03-03", "ZD")}:
        raise ValueError(crossings)
    return data


def verify(data):
    src = pd.read_csv(source.DOC / "daily.csv", float_precision="round_trip")

    def index(frame):
        return frame.fillna({"held": "", "previous": ""}).set_index([*KEY, "date"], verify_integrity=True).sort_index()

    expected = index(src[src.arm.isin(["A", "B"])].replace({"arm": {"B": "A", "A": "N"}}))
    daily = pd.DataFrame(data["daily"])
    pd.testing.assert_frame_equal(index(daily[daily.arm.isin(["A", "N"])]), expected, rtol=0, atol=1e-6)
    return len(expected)


def main():
    manifests = [
        d / "manifest.json" for d in (previous.DOC, source.DOC, source.prev.DOC, old.DOC, old.r.DOC, e.DOC, e.e82.DOC)
    ]
    files = [*manifests, DOC / "protocole.md", Path("scripts/research/us_e89_replay.py")]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    pilots = pd.read_csv(source.DOC / "pilots.csv", float_precision="round_trip")
    books = previous.requests(pd.read_csv(source.DOC / "requests.csv", float_precision="round_trip"))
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
