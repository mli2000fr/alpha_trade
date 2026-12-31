"""E86. Penalize pilot underperformance using only completed sessions."""

import json
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e85_replay as old

DOC = Path("doc/backtesting/us_e86_fiabilite_20261229")
e = old.e
FILES = (*e.engine.FILES, "weights", "pilots")
HORIZONS = (5, 10, 20, 60)


def signals(nav):
    """Row i precedes settlement i. Include the initial cash as mark zero."""
    if nav.ndim != 2 or nav.shape[1] != 5 or not np.isfinite(nav).all() or (nav <= 0).any():
        raise ValueError("Invalid pilot history")
    prior = np.vstack([np.full(5, e.CAPITAL), nav[:-1]])
    relative = {}
    for n in HORIZONS:
        change = prior[n:] / prior[:-n] - 1
        status = np.zeros_like(prior, dtype=np.int8)
        status[n:] = np.sign(change - np.median(change, axis=1, keepdims=True))
        relative[n] = status
    weak = (relative[5] < 0) & (relative[10] < 0)
    strong = (relative[5] > 0) & (relative[10] > 0)
    confirmed = weak & (relative[20] < 0)
    slow = confirmed.copy()
    slow[60:] &= relative[60][60:] < 0
    steps = np.zeros_like(relative[5])
    for i in range(1, len(nav)):
        steps[i] = np.clip(steps[i - 1] + weak[i] - strong[i], 0, 4)
    return {
        "A": np.zeros_like(prior),
        "B": weak.astype(float),
        "C": slow.astype(float),
        "D": steps / 4,
        "C20": confirmed.astype(float),
    }


def redistribute(base, penalty):
    if base.shape != penalty.shape or base.shape[-1] != 5 or not ((penalty >= 0) & (penalty <= 1)).all():
        raise ValueError("Invalid penalty")
    debit = (base - 0.1) * 0.5 * penalty
    room = (0.3 - base) * (penalty == 0)
    take = debit.sum(axis=-1, keepdims=True)
    capacity = room.sum(axis=-1, keepdims=True)
    amount = np.minimum(take, capacity)
    result = (
        base - debit * (amount / np.where(take > 0, take, 1)) + room * (amount / np.where(capacity > 0, capacity, 1))
    )
    if not ((result >= 0.1 - 1e-12) & (result <= 0.3 + 1e-12)).all():
        raise ValueError("Voice outside permitted bounds")
    np.testing.assert_allclose(result.sum(axis=-1), 1, rtol=0, atol=1e-12)
    return result


def group(raw, origin, stop):
    paths = []
    guides = []
    for arm in e.SOLO:
        path = e.e62.replay.reset(raw[arm][origin:stop])
        paths.append(path)
        with e.e82.documented_move() if arm == "R85" else nullcontext():
            guides.append(e.engine.proposals(path))
    panels = {}
    for bp in e.engine.FEES:
        store = {"sleeves": [], "weights": []}
        _, base = old.r.prepare(paths, guides, origin, "A", bp, store)
        nav = pd.DataFrame(store["sleeves"])[list(e.SOLO)].values
        panels[bp] = (base, nav, signals(nav))
    return paths, guides, panels


def simulate(start, cold, warm, storage):
    n = old.horizon(start)
    paths, guides, _ = cold
    history, _, prepared = warm
    days = [e.merged(x) for x in zip(*(p[:n] for p in paths), strict=True)]
    prev = history[0][: 20 + n]
    if len(days) != n or [d.day for d in prev[20:]] != [d.day for d in days]:
        raise ValueError("Misaligned calendars")
    proposals = list(zip(*(p[:n] for p in guides), strict=True))
    for bp, (base, nav, levels) in prepared.items():
        for j, d in enumerate(prev):
            storage["pilots"].append(
                {
                    "offset": start,
                    "bp": bp,
                    "date": str(d.day),
                    "relative": j - 20,
                    **dict(zip(e.SOLO, nav[j], strict=True)),
                }
            )
        for arm, level in levels.items():
            if arm == "C20" and start not in old.LONG:
                continue
            penalty = level[20 : 20 + n]
            weights = redistribute(base[20 : 20 + n], penalty)
            plans = [e.combine(p, v) for p, v in zip(proposals, weights, strict=True)]
            for j, (day, v) in enumerate(zip(days, weights, strict=True)):
                storage["weights"].append(
                    {
                        "arm": arm,
                        "bp": bp,
                        "offset": start,
                        "signal": str(day.signal.date()),
                        "entry": str(day.day),
                        "observations": j + 20,
                        **dict(zip(e.SOLO, v, strict=True)),
                        **{"penalty_" + s: k for s, k in zip(e.SOLO, penalty[j], strict=True)},
                    }
                )
            e.engine.simulate(days, plans, arm, bp, "launch", start, storage)


def batch(residues):
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        data = {k: [] for k in FILES}
        crossings = set()
        with e.e62.audit_settlement(m, crossings):
            for residue in residues:
                warm = None
                for origin in range(residue, 159, 20):
                    stop = max(i + old.horizon(i) for i in (origin, origin + 20) if i in old.STARTS)
                    cold = group(raw, origin, stop)
                    if warm is not None:
                        simulate(origin, cold, warm, data)
                    warm = cold
                print("Group", residue, flush=True)
        if crossings - {("2026-03-03", "ZD")}:
            raise ValueError(crossings)
        return data


def verify(data):
    for name in ("daily", "weights"):
        previous = pd.read_csv(old.DOC / f"{name}.csv", float_precision="round_trip")
        current = pd.DataFrame(data[name])
        key = ["offset", "bp", "date" if name == "daily" else "entry"]
        cols = (
            list(e.SOLO)
            if name == "weights"
            else ["prior", "nav", "high", "low", "cash", "buys", "fees", "held", "intraday", "exposed"]
        )

        def index(df, key=key, cols=cols):
            return df[df.arm == "A"].fillna({"held": ""}).set_index(key, verify_integrity=True).sort_index()[cols]

        pd.testing.assert_frame_equal(
            index(previous), index(current), rtol=0, atol=1e-12 if name == "weights" else 1e-6
        )
    return len(current[current.arm == "A"])


def main():
    manifests = [d / "manifest.json" for d in (old.DOC, old.r.DOC, e.DOC, e.e82.DOC)]
    files = [*manifests, DOC / "protocole.md", Path("scripts/research/us_e86_replay.py")]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    data = {name: [] for name in FILES}
    with ProcessPoolExecutor(max_workers=4) as pool:
        for result in pool.map(batch, [range(i, 20, 4) for i in range(4)]):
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
