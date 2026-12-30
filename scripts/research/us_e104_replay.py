"""E104. Five full sessions vs ten in the follower, using identical E98-B requests."""

import json
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e103_replay as prior

DOC = Path("doc/backtesting/us_e104_stops_20261230")
ARMS = tuple("AB")
e, old, engine = prior.e, prior.old, prior.engine
KEY = prior.KEY


def read(name, folder=DOC):
    return prior.read(name, folder)


class FiveBook(e.engine.Book):
    """The archived book uses i only for lot age. Two ticks per day reach ten ticks at open six."""

    def settle(self, day, i, *args, **kwargs):
        first = len(self.orders)
        bought = super().settle(day, i * 2, *args, **kwargs)
        for order in self.orders[first:]:
            if "holding_days" in order:
                age = order["holding_days"]
                if age % 2 or age > 10:
                    raise ValueError("Invalid exit clock")
                order["holding_days"] = age // 2
        return bought


def replay(m, raw, signals, req):
    simulate = e.engine.simulate

    def follower(days, plans, arm, *args):
        if arm == "B":
            with patch.object(e.engine, "Book", FiveBook):
                return simulate(days, plans, arm, *args)
        return simulate(days, plans, arm, *args)

    with patch.object(engine, "ARMS", ARMS), patch.object(e.engine, "simulate", follower):
        return engine.replay(m, raw, signals, req)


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
        *[
            Path(p)
            for p in json.loads((prior.DOC / "replay.json").read_bytes())["sha256"]
            if p.endswith("manifest.json")
        ],
    ]
    files = [
        *manifests,
        DOC / "protocole.md",
        Path("scripts/research/us_e104_replay.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("backtesting/winner_mixed.py"),
    ]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    signals = read("signals", prior.DOC)
    req = read("requests", prior.DOC).drop(columns=["C", "boost"])
    req["B"] = req.A
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        data = replay(m, raw, signals, req)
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
