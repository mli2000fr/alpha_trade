"""E97. Signed dispersion speed and acceleration on completed pilot marks."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e96_replay as prior
from scripts.research.us_e96_replay import DAY, GROUP, KEY, SLATE, e, engine, old, source

DOC = Path("doc/backtesting/us_e97_acceleration_20261229")
ARMS = tuple("ABCDUR")
HORIZONS = (3, 5, 10, 20)
TOL = 1e-12


def read(name, folder=DOC):
    return prior.read(name, folder)


def motion(nav):
    result = prior.divergence(nav)
    marks = pd.DataFrame(np.vstack([np.full(5, e.CAPITAL), nav])[:-1])
    ready = marks.index >= 10
    for h in HORIZONS:
        ret = marks.pct_change(h, fill_method=None)
        hi, lo = ret.max(axis=1), ret.min(axis=1)
        gap = hi - lo
        speed = gap.diff(2) / 2
        accel = speed.diff(2) / 2
        split = ready & accel.notna() & (hi > 0) & (lo < 0) & (gap >= 0.05 - TOL)
        result[f"gap{h}"] = gap
        result[f"speed{h}"] = speed
        result[f"accel{h}"] = accel
        result[f"expands{h}"] = split & speed.gt(TOL)
        result[f"faster{h}"] = result[f"expands{h}"] & accel.gt(TOL)
    result["available"] = sum((marks.index >= h + 4).astype(int) for h in HORIZONS)
    for count, prefix in [("expanding", "expands"), ("accelerating", "faster")]:
        result[count] = result[[f"{prefix}{h}" for h in HORIZONS]].sum(axis=1)
    return result


def signals_for(pilots):
    calendar = prior.signals_for(pilots)[DAY + ["signal", "completed"]]
    metrics = pd.concat([motion(g[list(e.SOLO)].values) for _, g in pilots.groupby(GROUP)], ignore_index=True)
    return calendar.join(metrics)


def proposals(frozen, signals):
    r = (
        frozen[SLATE + ["A", "C"]]
        .rename(columns={"A": "R", "C": "A"})
        .merge(
            signals[DAY + ["signal", "widening", "completed", "expanding", "accelerating", "spread", "collective"]],
            on=DAY + ["signal"],
            how="left",
            validate="many_to_one",
        )
    )
    if r.completed.isna().any() or r.duplicated([*DAY, "symbol"]).any() or r.duplicated([*DAY, "rank"]).any():
        raise ValueError("Invalid slate")
    ladder = np.array([1.0, 0.90, 0.75, 0.50, 0.50])
    r["B"] = r.R * ladder[r["expanding"]]
    r["C"] = r.R * ladder[r.accelerating]
    r["D"] = r.R * np.where(r.widening, ladder[np.minimum(4, 1 + r.accelerating)], 1.0)
    r["U"] = r.R * np.where(r.accelerating > 0, 0.75, 1.0)
    return r


def verify(data):
    def index(df):
        return df.fillna({"previous": "", "held": ""}).set_index([*KEY, "date"], verify_integrity=True).sort_index()

    ref = read("daily", prior.DOC)
    expected = ref[ref.arm.isin(["A", "C"])].replace({"arm": {"A": "R", "C": "A"}})
    daily = pd.DataFrame(data["daily"])
    pd.testing.assert_frame_equal(index(daily[daily.arm.isin(["A", "R"])]), index(expected), rtol=0, atol=1.0e-6)
    return len(expected)


def main():
    manifests = [
        prior.DOC / "manifest.json",
        *[
            Path(p)
            for p in json.loads((prior.DOC / "replay.json").read_bytes())["sha256"]
            if p.endswith("manifest.json")
        ],
    ]
    files = [*manifests, DOC / "protocole.md", Path("scripts/research/us_e97_replay.py")]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    signals = signals_for(read("pilots", source.DOC))
    frozen = read("requests", prior.DOC)
    with threadpool_limits(limits=1), patch.object(engine, "ARMS", ARMS):
        m, raw = old.r.inputs()
        req = proposals(frozen, signals)
        data = engine.replay(m, raw, signals, req)
    matched = verify(data)
    for name, rows in {**data, "signals": signals, "requests": req}.items():
        path = DOC / f"{name}.csv"
        pd.DataFrame(rows).to_csv(path, index=False)
        files.append(path)
    report = {"matched": matched, "sha256": {p.as_posix(): e.digest(p) for p in files}}
    (DOC / "replay.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Matched", matched)


if __name__ == "__main__":
    main()
