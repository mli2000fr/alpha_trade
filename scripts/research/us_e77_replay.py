"""E77. Causal reversal rules, settled with E76's unchanged cash and order engine."""

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e76_replay as e76
from scripts.research import us_e77_skill as skill
from scripts.research.us_e76_replay import RULES, base, cap, e74, e75, engine, previous

DOC = Path("doc/backtesting/us_e77_retournements_20261229")
OUT = Path("artifacts/research/us_e77_retournements/20261229-v1")
CONTROLS = ("C5", "B5", "H", "A")
VARIANTS = ("77A", "77B", "77C", "77D")
ARMS = CONTROLS + VARIANTS
FILES = e76.FILES
EPS = 1e-12


def inputs():
    e76.inputs()
    parent = e76.DOC / "manifest.json"
    base.verified(e76.DOC, [Path(f) for f in json.loads(parent.read_bytes())["sha256"]])
    files = [
        parent,
        Path(__file__).resolve().relative_to(Path.cwd()),
        Path("scripts/research/us_e77_skill.py"),
        DOC / "protocole.md",
        *skill.FILES,
    ]
    return {f.as_posix(): cap.source.digest(f) for f in files}


def indicators(history, scores):
    if len(history["C5"]) != len(history["B5"]):
        raise ValueError("Unaligned returns")
    values = {}
    for n in (1, 5, 10, 20):
        if len(history["C5"]) <= n:
            continue
        c, b = (history[k][-1] / history[k][-1 - n] for k in RULES)
        values[n] = c ** (1 / n) - b ** (1 / n)
        if n == 1:
            values.update(c1=c - 1, b1=b - 1)
        if n == 5:
            values["gap5"] = c - b
    values["skill_c"] = scores["C5"]
    values["skill_b"] = scores["B5"]
    return values


def direction(arm, x):
    if arm not in VARIANTS:
        raise ValueError("Unknown rule")
    short = arm in ("77A", "77B")
    diff = x.get("gap5" if short else 20, 0.0)
    lag = int(diff < -EPS) - int(diff > EPS)
    if not lag or arm == "77A":
        return lag
    if arm == "77B":
        return lag if lag * x[1] > EPS and x["c1" if lag > 0 else "b1"] > EPS else 0
    if lag * (x[10] - x[20]) <= EPS or lag * (x[5] - x[10]) <= EPS:
        return 0
    if arm == "77D" and not x["skill_c" if lag > 0 else "skill_b"] > EPS:
        return 0
    return lag


def step(arm, previous_weight, tilt):
    if arm == "77A":
        return round(min(0.75, max(0.25, previous_weight + 0.05 * tilt)), 12)
    goal = 0.5 + (0.25 if arm == "77B" else 0.20) * tilt
    return round(max(previous_weight - 0.05, min(previous_weight + 0.05, goal)), 12)


def simulate(days, plans, bp, period, offset, arm, storage, refs, *, scores, fork=None, month="all", snapshot=None):
    args = (days, plans, bp, period, offset, arm, storage, refs)
    if arm in CONTROLS:
        return e76.simulate(*args, fork=fork, snapshot=snapshot)
    signals = []

    def policy(mode, last, edges):
        # E76 calls this exactly once before each opening, including suspended months.
        j = len(signals)
        d = days["C5"][j]
        end = j + 1 + (offset if fork is not None else 0)
        x = indicators({s: refs[s][:end] for s in RULES}, scores[str(d.signal.date())])
        if edges[5] is not None and abs(edges[5] - x["gap5"]) > EPS:
            raise ValueError("Timing error")
        expected = "A" if str(d.day)[:7] == month else arm
        if mode != expected:
            raise ValueError("Intervention mismatch")
        tilt = direction(arm, x)
        signals.append(
            {
                "tilt": tilt,
                "skill_c": x["skill_c"],
                "skill_b": x["skill_b"],
                "one_c": x.get("c1"),
                "one_b": x.get("b1"),
                "rate5": x.get(5),
                "rate10": x.get(10),
                "rate20": x.get(20),
            }
        )
        return 0.5 if mode == "A" else step(arm, last, tilt)

    begin = len(storage["daily"])
    with patch.object(e76, "target", policy):
        result = e76.simulate(*args, fork=fork, month=month)
    for row, signal in zip(storage["daily"][begin:], signals, strict=True):
        row.update(signal)
    return result


def job(bp):
    scores = pd.read_csv(OUT / "skill.csv", index_col="signal", float_precision="round_trip").to_dict("index")
    storage = {name: [] for name in FILES}
    with threadpool_limits(limits=1), patch.multiple(engine, OUT=previous.OUT, FLAGS=["D"]):
        market, dates, cut, paths = cap.load()
        full = {}
        for s in RULES:
            full[s] = cap.prepare(market, dates, paths, s)
            base.modern_inputs(market, full[s], dates)
            engine.attach(full[s], s)
        if cut != 114 or len(full["C5"]) != 198:
            raise ValueError("Unexpected calendar")
        crossings = set()
        with cap.engine.audit_settlement(market, crossings):
            for period, start, stop in [
                ("whole", 0, 198),
                ("fresh", cut, 198),
                *(("window", i, i + 40) for i in e74.STARTS),
            ]:
                days = {s: cap.engine.replay.reset(full[s][start:stop]) for s in RULES}
                plans = {s: e75.guide(days[s]) for s in RULES}
                refs, snap = {}, {}
                for arm in ARMS:
                    path = simulate(
                        days,
                        plans,
                        bp,
                        period,
                        start,
                        arm,
                        storage,
                        refs,
                        scores=scores,
                        snapshot=snap if arm == "A" and not start else None,
                    )
                    if arm in RULES:
                        refs[arm] = path
                if start:
                    continue
                tail = {s: days[s][cut:] for s in RULES}
                forecasts = {s: plans[s][cut:] for s in RULES}
                months = sorted({str(d.day)[:7] for d in tail["C5"]})
                for arm in ("A", *VARIANTS):
                    for month in ["all", *(months if arm != "A" else [])]:
                        simulate(
                            tail, forecasts, bp, "fork", cut, arm, storage, refs, scores=scores, fork=snap, month=month
                        )
        if crossings:
            raise ValueError("Price discontinuity")
    data = pd.DataFrame(storage["accounts"])
    old = pd.read_csv(e76.DOC / "accounts.csv")
    old = old[(old.bp == bp) & old.arm.isin(CONTROLS)]

    def select(x):
        return x.set_index(["period", "offset", "arm", "month"], verify_integrity=True).sort_index()[
            ["initial", "end", "dd", "fees", "buys", "exposure"]
        ]

    pd.testing.assert_frame_equal(select(data[data.arm.isin(CONTROLS)]), select(old), atol=1e-6, rtol=0)
    for name, rows in storage.items():
        pd.DataFrame(rows).to_csv(OUT / f"{bp}_{name}.csv", index=False)
    print(bp, len(data), "paths including E76 controls", flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "inputs.json").write_text(json.dumps(inputs(), indent=2), encoding="utf-8")
    skill.build(OUT)
    with ProcessPoolExecutor(max_workers=2) as pool:
        list(pool.map(job, [8, 18]))


if __name__ == "__main__":
    main()
