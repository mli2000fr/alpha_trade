"""E96. Test whether diverging pilot returns warrant smaller new purchases."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e87_replay as source
from scripts.research import us_e95_replay as prior

DOC = Path("doc/backtesting/us_e96_dispersion_20261229")
ARMS = tuple("ABCDUR")
KEY = prior.KEY
e = prior.e
old = prior.old
engine = prior.engine
DAY = engine.DAY


def read(name, folder=DOC):
    return prior.read(name, folder)


GROUP = ["offset", "bp"]
SLATE = [*DAY, "signal", "rank", "symbol"]


def divergence(nav):
    """Row i uses only marks available before opening i."""
    x = np.asarray(nav, dtype=float)
    if x.ndim != 2 or x.shape[1] != 5 or not np.isfinite(x).all() or (x <= 0).any():
        raise ValueError("Invalid pilot panel")
    marks = np.vstack([np.full(5, e.CAPITAL), x])[:-1]
    result = pd.DataFrame(index=range(len(x)))
    r = np.full_like(marks, np.nan)
    r[5:] = marks[5:] / marks[:-5] - 1
    total = marks.sum(axis=1)
    result["best"] = r.max(axis=1)
    result["worst"] = r.min(axis=1)
    result["spread"] = result.best - result.worst
    result["previous_spread"] = result.spread.shift(5)
    result["collective"] = pd.Series(total).pct_change(5, fill_method=None)
    ready = np.arange(len(x)) >= 10
    result["divided"] = ready & result.best.gt(0) & result.worst.lt(0) & result.spread.ge(0.05 - 1e-12)
    result["widening"] = result.divided & result.spread.gt(result.previous_spread + 1e-12)
    result["early"] = result.divided & result.collective.ge(0)
    return result


def signals_for(pilots):
    groups = []
    for _, g in pilots.groupby(GROUP):
        if (
            not g.entry.is_monotonic_increasing
            or not g.entry.is_unique
            or not (g.signal < g.entry).all()
            or g.signal.iloc[1:].tolist() != g.entry.iloc[:-1].tolist()
        ):
            raise ValueError("Invalid signal calendar")
        frame = g[DAY + ["signal"]].reset_index(drop=True)
        frame["completed"] = np.arange(len(g))
        groups.append(frame.join(divergence(g[list(e.SOLO)])))
    return pd.concat(groups, ignore_index=True)


def proposals(frozen, signals):
    r = (
        frozen[SLATE + ["A", "base"]]
        .rename(columns={"base": "R"})
        .merge(signals, on=DAY + ["signal"], how="left", validate="many_to_one")
    )
    if r.completed.isna().any() or r.duplicated([*DAY, "rank"]).any() or r.duplicated([*DAY, "symbol"]).any():
        raise ValueError("Misaligned or repeated request")
    for a, col in zip("BCD", ["divided", "widening", "early"], strict=True):
        r[a] = r.A * (1 - 0.25 * r[col])
    r["U"] = r.A.where(r.completed < 10, r.A * 0.95)
    return r


def verify(data):
    def index(df):
        return df.fillna({"previous": "", "held": ""}).set_index([*KEY, "date"], verify_integrity=True).sort_index()

    ref = read("daily", prior.DOC)
    original = read("daily", source.DOC)
    expected = pd.concat([ref[ref.arm == "A"], original[original.arm == "B"].assign(arm="R")], ignore_index=True)
    daily = pd.DataFrame(data["daily"])
    pd.testing.assert_frame_equal(index(daily[daily.arm.isin(["A", "R"])]), index(expected), rtol=0, atol=1e-6)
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
    files = [*manifests, DOC / "protocole.md", Path("scripts/research/us_e96_replay.py")]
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
