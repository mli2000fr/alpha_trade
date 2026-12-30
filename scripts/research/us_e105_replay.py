"""E105. Raise stops once after the fifth close without changing pilot requests."""

import json
from functools import partial
from math import isfinite
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e104_replay as prior

DOC = Path("doc/backtesting/us_e105_protection_20261230")
ARMS = tuple("ABCD")
e, old, engine = prior.e, prior.old, prior.engine
KEY = prior.KEY


def read(name, folder=DOC):
    return prior.read(name, folder)


def revised(arm, price, close, stop):
    if arm not in ARMS or not all(isfinite(x) and x > 0 for x in (price, close, stop)):
        raise ValueError("Invalid stop parameters")
    if close <= price or arm == "A":
        return stop
    level = {"B": price * 0.975, "C": price, "D": (price + close) / 2}[arm]
    return max(stop, round(float(level), 2))


class ProtectedBook(e.engine.Book):
    def __init__(self, *args, arm, prices, log, meta, **kw):
        super().__init__(*args, **kw)
        self.arm, self.prices, self.log, self.meta = arm, prices, log, meta

    def settle(self, day, i, *args, **kwargs):
        bought = super().settle(day, i, *args, **kwargs)
        # Today's stops and the close mark are already settled. No further price is read.
        for symbol, lot in self.held.items():
            if i - lot["index"] != 4:
                continue
            idx = self.prices.dates.get_loc(pd.Timestamp(day))
            close = float(self.prices.close[idx, self.prices.cols[symbol]])
            new = revised(self.arm, lot["price"], close, lot["stop"])
            self.log.append(
                {
                    **self.meta,
                    "arm": self.arm,
                    "entry": lot["entry"],
                    "symbol": symbol,
                    "decision": str(day),
                    "buy": lot["price"],
                    "close5": close,
                    "previous": lot["stop"],
                    "level": new,
                }
            )
            lot["stop"] = new
        return bought


def replay(m, raw, signals, req):
    simulate = e.engine.simulate
    log = []

    def follower(days, plans, arm, bp, period, offset, data):
        factory = partial(ProtectedBook, arm=arm, prices=m.prices, log=log, meta={"bp": bp, "offset": offset})
        with patch.object(e.engine, "Book", factory):
            return simulate(days, plans, arm, bp, period, offset, data)

    with patch.object(engine, "ARMS", ARMS), patch.object(e.engine, "simulate", follower):
        data = engine.replay(m, raw, signals, req)
    return {**data, "reviews": log}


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
        Path("scripts/research/us_e105_replay.py"),
        Path("backtesting/winner_pilot_book.py"),
        Path("backtesting/winner_mixed.py"),
    ]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    signals = read("signals", prior.DOC)
    req = read("requests", prior.DOC)
    req["C"] = req["D"] = req.A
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
