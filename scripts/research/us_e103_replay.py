"""E103. Replay E98-B with two sizing overrides on E102 persistent proposals."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e100_replay as prior

DOC = Path("doc/backtesting/us_e103_renforcement_20261230")
SOURCE = Path("doc/backtesting/us_e102_derniere_voix_20261230")
ARMS = tuple("ABC")
ID = ["offset", "signal", "entry", "symbol"]
DAY, KEY, SLATE = prior.DAY, prior.KEY, prior.SLATE
e, old, engine = prior.e, prior.old, prior.engine


def read(name, folder=DOC):
    return prior.read(name, folder)


def proposals(frozen, paths):
    r = frozen[SLATE + ["normal", "A", "completed", "widening", "spread", "collective", "votes", "v1"]].copy()
    if (
        r.duplicated(DAY + ["symbol"]).any()
        or r.duplicated(DAY + ["rank"]).any()
        or not r.normal.between(0, 0.2 + 1e-12, inclusive="right").all()
    ):
        raise ValueError("Invalid slate")
    if (r.widening & r.completed.lt(10)).any() or not r.signal.lt(r.entry).all():
        raise ValueError("Invalid signal clock")
    cols = ID + ["state", "pilot", "before", "pilots1"]
    r = r.merge(paths[cols], on=ID, how="left", validate="many_to_one")
    singles = r.votes.eq(1) & r.completed.ge(3)
    current = r.loc[singles]
    if not singles.eq(r.state.notna()).all() or not current.before.eq(current.v1).all():
        raise ValueError("Incomplete E102 paths")
    same = [p in str(v).split() for p, v in zip(current.pilot, current.pilots1, strict=True)]
    if not current.state.eq("drop_same").eq(current.before.ge(2) & np.asarray(same, dtype=bool)).all():
        raise ValueError("Inconsistent pilot history")
    r["boost"] = r.widening & r.state.eq("drop_same")
    if not r.loc[r.boost, "A"].eq(r.loc[r.boost, "normal"] * 0.5).all():
        raise ValueError("Unexpected baseline")
    r["B"] = r.A.where(~r.boost, 0.75 * r.normal)
    r["C"] = r.A.where(~r.boost, r.normal)
    return r


def verify(data):
    for name in ("daily", "orders", "plans", "accounts"):
        actual = pd.DataFrame(data[name])
        ref = read(name, prior.DOC)

        def control(x):
            out = x[x.arm == "A"].reset_index(drop=True)
            for column in ("held", "previous", "excluded"):
                if column in out:
                    out[column] = out[column].astype("string").fillna("")
            return out

        pd.testing.assert_frame_equal(control(actual), control(ref), rtol=0, atol=1e-7)
    return int((pd.DataFrame(data["daily"]).arm == "A").sum())


def main():
    manifests = [
        prior.DOC / "manifest.json",
        SOURCE / "manifest.json",
        *[
            Path(p)
            for p in json.loads((prior.DOC / "replay.json").read_bytes())["sha256"]
            if p.endswith("manifest.json")
        ],
    ]
    files = [
        *manifests,
        DOC / "protocole.md",
        Path("scripts/research/us_e103_replay.py"),
        prior.VOTES / "votes.csv",
        SOURCE / "signals.csv",
    ]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    signals = read("signals", prior.DOC)
    req = proposals(read("requests", prior.DOC), read("signals", SOURCE))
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
