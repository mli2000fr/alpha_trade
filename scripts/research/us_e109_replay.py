"""E109. Reuse E108's allocation engine with price conditions fixed at signal close."""

import json
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e109_signals import ARMS, DOC, e, old, prior, read


def replay(m, raw, signals, req, **kwargs):
    work = req.assign(**{"size_" + arm: req["scale_" + arm] for arm in ARMS})
    with patch.object(prior, "ARMS", ARMS):
        return prior.replay(m, raw, signals, work, **kwargs)


def verify(data):
    for name in ("daily", "orders", "plans", "accounts", "reviews", "attempts", "locks", "ledger"):
        actual = pd.DataFrame(data[name])
        ref = read(name, prior.DOC)
        ref = ref[ref.arm.isin(["A", "B"])].replace({"arm": {"A": "T", "B": "R"}})

        def control(x):
            out = x[x.arm.isin(["T", "R"])].reset_index(drop=True)
            for column in ("held", "previous", "excluded", "symbols", "replacement", "released", "timing"):
                if column in out:
                    out[column] = out[column].astype("string").fillna("")
            return out

        pd.testing.assert_frame_equal(control(actual)[ref.columns], control(ref), rtol=0, atol=1e-7)
    return int(pd.DataFrame(data["daily"]).arm.isin(["T", "R"]).sum())


def main():
    report = json.loads((DOC / "signals.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        data = replay(m, raw, read("signals"), read("requests"))
    report["matched"] = verify(data)
    for name, rows in data.items():
        path = DOC / f"{name}.csv"
        pd.DataFrame(rows).to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    for path in (DOC / "signals.json", Path("scripts/research/us_e109_replay.py")):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "replay.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Matched", report["matched"])


if __name__ == "__main__":
    main()
