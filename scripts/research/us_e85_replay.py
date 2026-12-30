"""E85. One common proposal stream, four transfers of pilot influence."""

import json
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e84_replay as r

e = r.e
DOC = Path("doc/backtesting/us_e85_transition_20261229")
STARTS = tuple(range(20, 159))
LONG = (20, 114, 120)
DURATIONS = {"A": None, "B": 5, "C": 10, "D": 20, "T": 0}
FILES = (*e.engine.FILES, "weights")
CONTROLS = {"A": "votes_B", "T": "A", **{a: a for a in e.REF}}


def horizon(start):
    if start not in STARTS:
        raise ValueError("Incomplete history or evaluation")
    return 198 - start if start in LONG else 40


def mix(prepared, recent, duration):
    if (
        duration not in DURATIONS.values()
        or prepared.shape != recent.shape
        or prepared.ndim != 2
        or prepared.shape[1] != 5
    ):
        raise ValueError("Invalid voice panels")
    if duration is None:
        share = np.zeros(len(recent))
    elif duration == 0:
        share = np.ones(len(recent))
    else:
        share = np.minimum(1.0, np.arange(len(recent)) / duration)
    v = prepared * (1 - share[:, None]) + recent * share[:, None]
    if not np.isfinite(v).all() or np.min(v) < 0.1 - 1e-12 or np.max(v) > 0.3 + 1e-12:
        raise ValueError("Invalid pilot weight")
    np.testing.assert_allclose(v.sum(axis=1), 1, atol=1e-12, rtol=0)
    return share, v


def pilots(raw, origin, stop):
    paths = []
    guides = []
    for arm in e.SOLO:
        path = e.e62.replay.reset(raw[arm][origin:stop])
        paths.append(path)
        with e.e82.documented_move() if arm == "R85" else nullcontext():
            guides.append(e.engine.proposals(path))
    # prepare() also verifies every daily voice from the underlying sleeve NAVs.
    panels = {}
    for bp in e.engine.FEES:
        _, panels[bp] = r.prepare(paths, guides, origin, "A", bp, {"sleeves": [], "weights": []})
    return paths, guides, panels


def investor(start, raw, cold, warm):
    n = horizon(start)
    paths, guides, recent = cold
    history, _, prepared = warm
    joined = [e.merged(group) for group in zip(*(p[:n] for p in paths), strict=True)]
    if [d.day for d in joined] != [d.day for d in history[0][20 : 20 + n]] or len(joined) != n:
        raise ValueError("Warm-up calendar shifted")
    proposals = list(zip(*(p[:n] for p in guides), strict=True))
    data = {name: [] for name in FILES}
    for ref, arm in e.REF.items():
        path = e.e62.replay.reset(raw[arm][start : start + n])
        plan = e.engine.proposals(path)
        for bp in e.engine.FEES:
            e.engine.simulate(path, plan, ref, bp, "launch", start, data)
    for bp in e.engine.FEES:
        for arm, duration in DURATIONS.items():
            share, weights = mix(prepared[bp][20 : 20 + n], recent[bp][:n], duration)
            plans = [e.combine(p, v) for p, v in zip(proposals, weights, strict=True)]
            for j, (day, v) in enumerate(zip(joined, weights, strict=True)):
                data["weights"].append(
                    {
                        "offset": start,
                        "arm": arm,
                        "bp": bp,
                        "signal": str(day.signal.date()),
                        "entry": str(day.day),
                        "completed": j,
                        "recent_share": share[j],
                        **dict(zip(e.SOLO, v, strict=True)),
                    }
                )
            e.engine.simulate(joined, plans, arm, bp, "launch", start, data)
    return data


def batch(residues):
    # A pilot group at origin i also supplies the prepared voices at i+20.
    # Run the required prefix only once. The allocator sees no future rows.
    with threadpool_limits(limits=1):
        m, raw = r.inputs()
        combined = {k: [] for k in FILES}
        crossings = set()
        with e.e62.audit_settlement(m, crossings):
            for residue in residues:
                warm = None
                for origin in range(residue, 159, 20):
                    stop = max(i + horizon(i) for i in (origin, origin + 20) if i in STARTS)
                    cold = pilots(raw, origin, stop)
                    if warm is not None:
                        data = investor(origin, raw, cold, warm)
                        for k, rows in data.items():
                            combined[k].extend(rows)
                    warm = cold
                print("Group", residue, flush=True)
        if crossings - {("2026-03-03", "ZD")}:
            raise ValueError(crossings)
        return combined


def verify(daily):
    old = pd.read_csv(r.DOC / "daily.csv", float_precision="round_trip")
    expected = old[old.arm.isin(CONTROLS.values())].replace({"arm": {v: k for k, v in CONTROLS.items()}})
    actual = daily[daily.offset.isin(r.LAUNCHES) & daily.arm.isin(CONTROLS)]
    key = ["arm", "offset", "bp", "date"]
    cols = ["prior", "nav", "cash", "buys", "fees", "low", "high", "held", "intraday", "exposed"]

    def ordered(df):
        return df.fillna({"held": ""}).set_index(key, verify_integrity=True).sort_index()[cols]

    pd.testing.assert_frame_equal(ordered(actual), ordered(expected), rtol=0, atol=1e-6)
    return len(expected)


def main():
    sources = [
        r.DOC / "manifest.json",
        e.DOC / "manifest.json",
        e.e82.DOC / "manifest.json",
        DOC / "protocole.md",
        Path("scripts/research/us_e85_replay.py"),
    ]
    for manifest in sources[:3]:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    data = {name: [] for name in FILES}
    with ProcessPoolExecutor(max_workers=4) as pool:
        for batch_data in pool.map(batch, [range(i, 20, 4) for i in range(4)]):
            for name, rows in batch_data.items():
                data[name].extend(rows)
    matched = verify(pd.DataFrame(data["daily"]))
    for name in FILES:
        path = DOC / f"{name}.csv"
        pd.DataFrame(data.pop(name)).sort_values(["offset", "bp", "arm"], kind="stable").to_csv(path, index=False)
        sources.append(path)
    meta = {"matched": matched, "sha256": {p.as_posix(): e.digest(p) for p in sources}}
    (DOC / "replay.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("Matched", matched)


if __name__ == "__main__":
    main()
