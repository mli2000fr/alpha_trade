"""Remove INTU and TSEM symmetrically, recalculating exposed launches with frozen pilot decisions."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e109_replay import DOC, e, old, read, replay
from scripts.research.us_e109_review import check, compare

KEYS = frozenset({("2026-02-24", "INTU"), ("2026-03-10", "TSEM")})
SYMBOLS = frozenset(s for _, s in KEYS)


def scenario(m, raw, signals, req, offsets, *, omit=frozenset(), exclude=frozenset()):
    with patch.object(old, "STARTS", tuple(sorted(offsets))):
        data = replay(m, raw, signals, req[req.offset.isin(offsets)], omit=omit, exclude=exclude)
    opens = {(o["day"], o["symbol"]) for o in data["orders"] if o["reason"] == "OPEN"}
    if omit.intersection(opens) or any(symbol in exclude for _, symbol in opens):
        raise ValueError("Buy exclusion failed")
    actual = check.prior.base.prefixes(pd.DataFrame(data["daily"]))
    controls = read("horizons")
    expected = controls[controls.offset.isin(offsets)]
    idx = ["offset", "bp", "arm", "sessions", "start", "last"]
    pd.testing.assert_index_equal(
        actual.set_index(idx, verify_integrity=True).sort_index().index,
        expected.set_index(idx, verify_integrity=True).sort_index().index,
    )
    if not omit and not exclude:
        np.testing.assert_allclose(actual.sort_values(idx).end, expected.sort_values(idx).end, atol=1e-7, rtol=0)
    return actual


def main():
    report = json.loads((DOC / "review.json").read_bytes())
    for name, value in report["sha256"].items():
        if e.digest(Path(name)) != value:
            raise ValueError(name)
    req, signals, frame = map(read, ["requests", "signals", "horizons"])
    affected = set(req.loc[pd.MultiIndex.from_frame(req[["entry", "symbol"]]).isin(KEYS), "offset"])
    if 20 not in affected:
        raise ValueError("Missing selected dates")
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        scenario(m, raw, signals, req, [20])
        # Launches with neither request are unchanged by construction.
        adjusted = scenario(m, raw, signals, req, affected, omit=KEYS)
        combined = pd.concat([frame[~frame.offset.isin(affected)], adjusted], ignore_index=True)
        pairs, disjoint, effects = compare(combined, uniform=False)
        launches = [
            frame.query("sessions==178").assign(trial="base"),
            adjusted.query("sessions==178").assign(trial="dates"),
        ]
        for entry, symbol in sorted(KEYS):
            x = scenario(m, raw, signals, req, [20], omit={(entry, symbol)})
            launches.append(x.query("sessions==178").assign(trial=symbol))
        # Exploratory check after observing the only changed multiplier between A and R.
        without_pvh = scenario(m, raw, signals, req, [20], omit={("2026-06-24", "PVH")})
        launches.append(without_pvh.query("sessions==178").assign(trial="PVH"))
        whole = scenario(m, raw, signals, req, [20], exclude=SYMBOLS)
        launches.append(whole.query("sessions==178").assign(trial="symbols"))
    result = pd.concat(launches, ignore_index=True)
    view = result.pivot(index=["trial", "bp"], columns="arm", values="end")
    for who in ("T", "R"):
        result["vs_" + who] = result.end - result.groupby(["trial", "bp"]).end.transform(
            lambda g, who=who: g[result.loc[g.index, "arm"] == who].item()
        )
    for name, table in {
        "sensitivity": result,
        "omitted_pairs": pairs,
        "omitted_disjoint": disjoint,
        "omitted_effects": effects,
    }.items():
        path = DOC / f"{name}.csv"
        table.to_csv(path, index=False)
        report["sha256"][path.as_posix()] = e.digest(path)
    report["affected_offsets"] = sorted(int(i) for i in affected)
    for path in (DOC / "review.json", Path("scripts/research/us_e109_sensitivity.py")):
        report["sha256"][path.as_posix()] = e.digest(path)
    (DOC / "sensitivity.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(len(affected), view.round(2))


if __name__ == "__main__":
    main()
