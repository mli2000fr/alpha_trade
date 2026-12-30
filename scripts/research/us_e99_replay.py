"""E99. Compare the E98 consensus exceptions with a flat 50% exposure to each new request."""

import json
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e98_replay as prior

DOC = Path("doc/backtesting/us_e99_uniforme_20261230")
ARMS = tuple("ABCDUR")
DAY, KEY, SLATE = prior.DAY, prior.KEY, prior.SLATE
e, old, engine = prior.e, prior.old, prior.engine


def read(name, folder=DOC):
    return prior.read(name, folder)


def uniform(normal, alert):
    if (
        not normal.between(0, 0.2 + 1.0e-12, inclusive="right").all()
        or alert.dtype != bool
        or not normal.index.equals(alert.index)
    ):
        raise ValueError("Invalid weight or alert")
    return normal.where(~alert, 0.50 * normal)


def proposals(frozen):
    r = frozen.drop(columns=["C", "D"]).rename(columns={"A": "R", "B": "A", "R": "normal"}).copy()
    if (
        not r.votes.isin(range(1, 6)).all()
        or r.duplicated([*DAY, "symbol"]).any()
        or r.duplicated([*DAY, "rank"]).any()
    ):
        raise ValueError("Invalid support or repeated request")
    if (r.widening & (r.completed < 10)).any() or r.groupby(DAY).widening.nunique().gt(1).any():
        raise ValueError("Invalid alert clock")
    r["B"] = uniform(r.normal, r.widening)
    r["C"] = r.B.where(~(r.widening & r.votes.eq(3)), 0.75 * r.normal)
    r["D"] = r.B.where(~(r.widening & r.votes.ge(4)), r.normal)
    return r


def verify(data):
    def index(df):
        return df.fillna({"previous": "", "held": ""}).set_index([*KEY, "date"], verify_integrity=True).sort_index()

    ref = read("daily", prior.DOC)
    expected = ref[ref.arm.isin(["A", "B", "U"])].replace({"arm": {"A": "R", "B": "A"}})
    daily = pd.DataFrame(data["daily"])
    pd.testing.assert_frame_equal(index(daily[daily.arm.isin(["A", "R", "U"])]), index(expected), rtol=0, atol=1.0e-6)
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
    files = [*manifests, DOC / "protocole.md", Path("scripts/research/us_e99_replay.py")]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    signals = read("signals", prior.DOC)
    req = proposals(read("requests", prior.DOC))
    with threadpool_limits(limits=1), patch.object(engine, "ARMS", ARMS):
        m, raw = old.r.inputs()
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
