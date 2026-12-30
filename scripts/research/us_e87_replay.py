"""E87. Separate the proposal group's reliability impact on ranks and sizes."""

import json
from concurrent.futures import ProcessPoolExecutor
from math import fsum
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e86_replay as prev

e = prev.e
old = prev.old
DOC = Path("doc/backtesting/us_e87_priorite_20261229")
ARMS = ("A", "B", "C", "D", "U")
FILES = (*e.engine.FILES, "pilots", "requests")


def requests(today, voices, level):
    """Keep the original denominator even when one supporting pilot is penalized."""
    base = e.combine(today, voices)
    if len(level) != 5 or not np.all((level >= 0) & (level <= 1)):
        raise ValueError("Invalid penalties")
    support = {}
    for plan, v, p in zip(today, voices, level, strict=True):
        for s, w in plan.items():
            support.setdefault(s, []).append((v, w, p))
    total = {s: fsum(v for v, _, _ in values) for s, values in support.items()}

    def scores(rate):
        return {s: fsum(v * w * (1 - rate * p) for v, w, p in values) for s, values in support.items()}

    def ranked(score):
        return sorted(score, key=lambda s: (-score[s], s))[:5]

    raw, full, half = scores(0), scores(0.25), scores(0.125)
    reduced = {s: full[s] / total[s] for s in base}
    uniform = fsum(reduced.values()) / fsum(base.values()) if fsum(base.values()) else 1.0
    return {
        "A": base,
        "B": reduced,
        "C": {s: raw[s] / total[s] for s in ranked(full)},
        "D": {s: half[s] / total[s] for s in ranked(half)},
        "U": {s: w * uniform for s, w in base.items()},
    }


def simulate(start, raw, ref, data):
    n = old.horizon(start)
    paths, guides, panels = prev.group(raw, start, start + n)
    days = [e.merged(x) for x in zip(*paths, strict=True)]
    proposals = list(zip(*guides, strict=True))
    for bp, (_, nav, levels) in panels.items():
        voices = ref[bp, start]
        if list(voices.entry) != [str(d.day) for d in days] or list(voices.signal) != [
            str(d.signal.date()) for d in days
        ]:
            raise ValueError("Misaligned reference")
        book_plans = {k: [] for k in ARMS}
        for j, (day, plans, weight, p) in enumerate(
            zip(days, proposals, voices[list(e.SOLO)].values, levels["D"], strict=True)
        ):
            meta = {"offset": start, "bp": bp, "signal": str(day.signal.date()), "entry": str(day.day)}
            data["pilots"].append(
                {
                    **meta,
                    **dict(zip(e.SOLO, nav[j], strict=True)),
                    **{"penalty_" + s: v for s, v in zip(e.SOLO, p, strict=True)},
                }
            )
            variants = requests(plans, weight, p)
            for a, targets in variants.items():
                book_plans[a].append(targets)
                for rank, (s, size) in enumerate(targets.items(), 1):
                    data["requests"].append(
                        {
                            **meta,
                            "arm": a,
                            "rank": rank,
                            "symbol": s,
                            "size": size,
                            "unpenalized": variants["A"].get(s, size if a == "C" else None),
                        }
                    )
        for a, plan in book_plans.items():
            e.engine.simulate(days, plan, a, bp, "launch", start, data)


def batch(starts):
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        weights = pd.read_csv(prev.DOC / "weights.csv", float_precision="round_trip")
        ref = dict(tuple(weights[weights.arm == "A"].groupby(["bp", "offset"])))
        data = {k: [] for k in FILES}
        crossings = set()
        with e.e62.audit_settlement(m, crossings):
            for start in starts:
                simulate(start, raw, ref, data)
        if crossings - {("2026-03-03", "ZD")}:
            raise ValueError(crossings)
        return data


def verify(data):
    src = pd.read_csv(prev.DOC / "daily.csv", float_precision="round_trip")
    key = ["offset", "bp", "date"]

    def index(frame):
        return (
            frame[frame.arm == "A"]
            .fillna({"held": "", "previous": ""})
            .set_index(key, verify_integrity=True)
            .sort_index()
        )

    expected = index(src)
    pd.testing.assert_frame_equal(index(pd.DataFrame(data["daily"])), expected, rtol=0, atol=1e-6)
    return len(expected)


def main():
    manifests = [d / "manifest.json" for d in (prev.DOC, old.DOC, old.r.DOC, e.DOC, e.e82.DOC)]
    files = [*manifests, DOC / "protocole.md", Path("scripts/research/us_e87_replay.py")]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    data = {name: [] for name in FILES}
    with ProcessPoolExecutor(max_workers=4) as pool:
        for result in pool.map(batch, [old.STARTS[i::4] for i in range(4)]):
            for name, rows in result.items():
                data[name].extend(rows)
    matched = verify(data)
    for name in FILES:
        path = DOC / f"{name}.csv"
        frame = pd.DataFrame(data.pop(name))
        frame.sort_values(["offset", "bp"] + ([] if name == "pilots" else ["arm"]), kind="stable").to_csv(
            path, index=False
        )
        files.append(path)
    meta = {"matched": matched, "sha256": {p.as_posix(): e.digest(p) for p in files}}
    (DOC / "replay.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("Matched", matched)


if __name__ == "__main__":
    main()
