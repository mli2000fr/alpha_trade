"""E92. Separate the two price conditions on the exact frozen E91 proposals."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e91_replay as previous

DOC = Path("doc/backtesting/us_e92_composantes_20261229")
ARMS = tuple("ABCD")
KEY = previous.KEY
e = previous.e
old = previous.old


def read(name, folder=DOC):
    return previous.read(name, folder)


def split_rules(frame):
    r = frame.drop(columns=list(previous.ARMS)).copy()
    r["base"] = frame.A
    valid = np.isfinite(r[["recent", "earlier", "recent2"]]).all(axis=1)
    r["improves"] = valid & (r.recent > r.earlier)
    r["stronger"] = valid & (r.recent > r.recent2)
    r["active"] = r.ease & (r.normal > r.base + 1e-12)
    r["A"] = r.base.where(~r.ease, r.base + 0.25 * (r.normal - r.base))
    r["B"] = r.A.where(r.improves, r.base)
    r["C"] = r.A.where(r.stronger, r.base)
    r["D"] = r.A.where(r.improves & r.stronger, r.base)
    return r


def verify(data):
    def index(df):
        return df.fillna({"previous": "", "held": ""}).set_index([*KEY, "date"], verify_integrity=True).sort_index()

    prior = read("daily", previous.DOC)
    expected = prior[prior.arm.isin(["B", "C"])].replace({"arm": {"B": "A", "C": "D"}})
    daily = pd.DataFrame(data["daily"])
    pd.testing.assert_frame_equal(index(daily[daily.arm.isin(["A", "D"])]), index(expected), rtol=0, atol=1e-6)
    return len(expected)


def main():
    manifests = [
        previous.DOC / "manifest.json",
        *[
            Path(p)
            for p in json.loads((previous.DOC / "replay.json").read_bytes())["sha256"]
            if p.endswith("manifest.json")
        ],
    ]
    files = [*manifests, DOC / "protocole.md", Path("scripts/research/us_e92_replay.py")]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    signals = read("signals", previous.DOC)
    frozen = read("requests", previous.DOC)
    req = split_rules(frozen)
    np.testing.assert_array_equal(req.A, frozen.B)
    np.testing.assert_array_equal(req.D, frozen.C)
    with threadpool_limits(limits=1), patch.object(previous, "ARMS", ARMS):
        m, raw = old.r.inputs()
        data = previous.replay(m, raw, signals, req)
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
