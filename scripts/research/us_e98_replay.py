"""E98. Vary only the size of requests on E96-C alert dates."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e97_replay as prior
from scripts.research.us_e96_replay import DAY, KEY, SLATE, e, engine, old, source
from scripts.research.us_e98_votes import DOC, ID, PILOTS

ARMS = tuple("ABCDUR")


def read(name, folder=DOC):
    return prior.read(name, folder)


def verify_votes(votes):
    """Prove that the five streams recover E87-B incl. weighted rank, denominator and penalties."""
    if not np.array_equal(votes.votes, (votes[PILOTS] > 0).sum(axis=1)) or votes.duplicated(ID).any():
        raise ValueError("Invalid votes")
    proposals = {}
    for row in votes.itertuples():
        plans = proposals.setdefault((row.offset, row.entry, row.signal), [{} for _ in PILOTS])
        for plan, name in zip(plans, PILOTS, strict=True):
            if getattr(row, name) > 0:
                plan[row.symbol] = getattr(row, name)
    w = read("weights", source.prev.DOC)
    p = read("pilots", source.DOC)
    cols = DAY + ["signal"]
    panel = p.merge(w.loc[w.arm == "A", cols + PILOTS], on=cols, suffixes=("_nav", ""), validate="one_to_one")
    if len(panel) != len(p):
        raise ValueError("Missing pilot weights")
    rows = []
    for row in panel.itertuples():
        plans = proposals.get((row.offset, row.entry, row.signal), [{} for _ in PILOTS])
        voices = [getattr(row, k) for k in PILOTS]
        levels = np.array([getattr(row, "penalty_" + k) for k in PILOTS])
        sizes = source.requests(plans, voices, levels)["B"]
        for rank, (symbol, size) in enumerate(sizes.items(), 1):
            rows.append((row.offset, row.bp, row.entry, row.signal, rank, symbol, size))
    actual = pd.DataFrame(rows, columns=[*SLATE, "size"]).set_index(SLATE, verify_integrity=True).sort_index()
    ref = read("requests", source.DOC)
    expected = ref.loc[ref.arm == "B", [*SLATE, "size"]].set_index(SLATE, verify_integrity=True).sort_index()
    pd.testing.assert_frame_equal(actual, expected, rtol=0, atol=1.0e-13)
    return len(expected)


def proposals(frozen, votes):
    r = frozen[SLATE + ["A", "R", "widening", "completed", "spread", "collective"]].merge(
        votes[ID + ["votes"]], on=ID, how="left", validate="many_to_one"
    )
    if (
        not r.votes.isin(range(1, 6)).all()
        or r.duplicated([*DAY, "symbol"]).any()
        or r.duplicated([*DAY, "rank"]).any()
    ):
        raise ValueError("Missing support or duplicated slate")
    if not r.R.between(0, 0.2 + 1.0e-12, inclusive="right").all():
        raise ValueError("Invalid base weights")
    high = r.widening & r.votes.ge(4)
    low = r.widening & r.votes.le(2)
    r["C"] = r.A.where(~high, r.R)
    r["D"] = r.A.where(~low, 0.50 * r.R)
    r["B"] = r.C.where(~low, r.D)
    budget = r.groupby(DAY)[["R", "B"]].transform("sum")
    r["U"] = r.R.where(~r.widening, r.R * (budget.B / budget.R))
    return r


def verify(data):
    def index(df):
        return df.fillna({"previous": "", "held": ""}).set_index([*KEY, "date"], verify_integrity=True).sort_index()

    ref = read("daily", prior.DOC)
    expected = ref[ref.arm.isin(["A", "R"])]
    daily = pd.DataFrame(data["daily"])
    pd.testing.assert_frame_equal(index(daily[daily.arm.isin(["A", "R"])]), index(expected), rtol=0, atol=1.0e-6)
    return len(expected)


def main():
    report = json.loads((DOC / "votes.json").read_bytes())
    files = [Path(k) for k in report["sha256"]]
    for path in files:
        if e.digest(path) != report["sha256"][path.as_posix()]:
            raise ValueError(path)
    files.extend([DOC / "votes.json", Path("scripts/research/us_e98_replay.py")])
    signals = read("signals", prior.DOC)
    votes = read("votes")
    checked = verify_votes(votes)
    print("Matched ranked requests", checked, flush=True)
    req = proposals(read("requests", prior.DOC), votes)
    with threadpool_limits(limits=1), patch.object(engine, "ARMS", ARMS):
        m, raw = old.r.inputs()
        data = engine.replay(m, raw, signals, req)
    matched = verify(data)
    for name, rows in {**data, "signals": signals, "requests": req}.items():
        path = DOC / f"{name}.csv"
        pd.DataFrame(rows).to_csv(path, index=False)
        files.append(path)
    report = {"matched": matched, "verified_requests": checked, "sha256": {p.as_posix(): e.digest(p) for p in files}}
    (DOC / "replay.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Matched", matched)


if __name__ == "__main__":
    main()
