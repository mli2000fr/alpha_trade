"""Post-hoc sensitivity of E105-B to individual decisions and additional winners."""

import json
from functools import partial
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e105_replay import DOC, ProtectedBook, e, old, read


class OmitBook(ProtectedBook):
    def __init__(self, *args, skip, **kw):
        super().__init__(*args, **kw)
        self.skip = skip

    def settle(self, day, i, *args, **kwargs):
        first = len(self.log)
        bought = super().settle(day, i, *args, **kwargs)
        for event in self.log[first:]:
            if (event["entry"], event["symbol"]) == self.skip:
                self.held[event["symbol"]]["stop"] = event["previous"]
        return bought


def without(plans, days, keys):
    return [{s: w for s, w in plan.items() if (str(d.day), s) not in keys} for plan, d in zip(plans, days, strict=True)]


def trials(m, raw):
    requests = read("requests").query("offset==20")
    accounts = read("accounts").query("offset==20")
    decisions = read("lots").query("offset==20 and arm=='B' and raised")
    extras = read("matches").query("offset==20 and arm=='B' and match=='right_only' and pnl>0")
    paths = [e.e62.replay.reset(raw[a][20:198]) for a in e.SOLO]
    days = [e.merged(x) for x in zip(*paths, strict=True)]
    crossings = set()
    rows = []
    with e.e62.audit_settlement(m, crossings):
        for bp in e.engine.FEES:
            groups = dict(tuple(requests[requests.bp == bp].sort_values("rank").groupby("entry")))
            control = accounts[accounts.bp == bp].set_index("arm")
            plans = []
            for d in days:
                g = groups.get(str(d.day))
                plans.append({} if g is None else dict(zip(g.symbol, g.B, strict=True)))
            top = extras[extras.bp == bp].nlargest(3, "pnl")
            keys = list(zip(top.entry, top.symbol, strict=True))
            if len(keys) != 3:
                raise ValueError("Too few unique winners")
            tests = [("control", None, []), ("skip_three", None, keys)]
            tests.extend(("skip_buy", None, [k]) for k in keys)
            tests.extend(("skip_stop", (r.entry, r.symbol), []) for r in decisions[decisions.bp == bp].itertuples())
            for kind, skip, excluded in tests:
                data = {k: [] for k in e.engine.FILES}
                factory = partial(OmitBook, arm="B", prices=m.prices, log=[], meta={}, skip=skip)
                with patch.object(e.engine, "Book", factory):
                    e.engine.simulate(days, without(plans, days, excluded), "B", bp, "launch", 20, data)
                result = data["accounts"][0]
                if kind == "control":
                    np.testing.assert_allclose(
                        [result["end"], result["dd"]], control.loc["B", ["end", "dd"]].astype(float), atol=1e-8, rtol=0
                    )
                if {(o["day"], o["symbol"]) for o in data["orders"] if o["reason"] == "OPEN"}.intersection(excluded):
                    raise ValueError("Excluded purchase")
                rows.append(
                    {
                        "bp": bp,
                        "trial": kind,
                        "omitted": " ".join(f"{d}/{s}" for d, s in ([skip] if skip else excluded)),
                        "end": result["end"],
                        "dd": result["dd"],
                        "vs_A": result["end"] - control.loc["A", "end"],
                        "vs_B": result["end"] - control.loc["B", "end"],
                    }
                )
    if crossings - {("2026-03-03", "ZD")}:
        raise ValueError(crossings)
    return pd.DataFrame(rows)


def main():
    report = json.loads((DOC / "review.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        results = trials(m, raw)
    results.to_csv(DOC / "sensitivity.csv", index=False)
    for path in [DOC / "review.json", DOC / "sensitivity.csv", Path("scripts/research/us_e105_sensitivity.py")]:
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "sensitivity.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(results.groupby(["bp", "trial"]).vs_A.agg(["min", "max", "size"]))


if __name__ == "__main__":
    main()
