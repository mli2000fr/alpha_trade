"""E95. Recover a fraction of E87-B cuts when the stock overtakes the pilots."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e94_replay as prior

DOC = Path("doc/backtesting/us_e95_retournement_20261229")
ARMS = tuple("ABCDP")
KEY = prior.KEY
e = prior.e
old = prior.old
engine = prior.engine
DAY = engine.DAY


def read(name, folder=DOC):
    return prior.read(name, folder)


def rates(before, after, improves):
    before, after = np.asarray(before), np.asarray(after)
    cross = np.isfinite(before) & np.isfinite(after) & (before <= 0) & (after > 0)
    return np.column_stack((cross, cross & improves, np.where(cross, np.where(after >= -before, 1.0, 0.5), 0.0)))


def proposals(frozen):
    r = frozen.drop(columns=list(prior.ARMS)).copy()
    r["A"] = frozen.A
    r["P"] = frozen.P
    r["lag"] = r.stock1 - r.pilot1
    r["lead"] = r.stock2 - r.pilot2
    for a, fraction in zip("BCD", rates(r.lag, r.lead, r.improves).T, strict=True):
        r[a] = r.base + (r.normal - r.base) * 0.25 * fraction * r.ease
    return r


def verify(data):
    def index(df):
        return df.fillna({"previous": "", "held": ""}).set_index([*KEY, "date"], verify_integrity=True).sort_index()

    ref = read("daily", prior.DOC)
    expected = ref[ref.arm.isin(["A", "P"])]
    daily = pd.DataFrame(data["daily"])
    pd.testing.assert_frame_equal(index(daily[daily.arm.isin(["A", "P"])]), index(expected), rtol=0, atol=1e-6)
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
    files = [*manifests, DOC / "protocole.md", Path("scripts/research/us_e95_replay.py")]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    signals = read("signals", prior.DOC)
    frozen = read("requests", prior.DOC)
    with threadpool_limits(limits=1), patch.object(engine, "ARMS", ARMS):
        m, raw = old.r.inputs()
        req = proposals(frozen)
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
