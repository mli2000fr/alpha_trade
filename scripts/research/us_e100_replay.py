"""E100. Apply trajectory adjustments to E98-B using only available pilot histories."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e99_replay as prior

DOC = Path("doc/backtesting/us_e100_trajectoire_20261230")
SHORT = Path("doc/backtesting/us_e82_consensus_20261229")
VOTES = prior.prior.DOC
PILOTS = prior.prior.PILOTS
ARMS = tuple("ABCDUR")
DAY, KEY, SLATE = prior.DAY, prior.KEY, prior.SLATE
e, old, engine = prior.e, prior.old, prior.engine


def read(name, folder=DOC):
    return prior.read(name, folder)


def history(r, signals, votes, selections):
    cols = ["offset", "completed", "entry", "signal"]
    cal = signals.loc[signals.bp == 8, cols].reset_index(drop=True)
    pd.testing.assert_frame_equal(cal, signals.loc[signals.bp == 18, cols].reset_index(drop=True))
    if (
        not cal.completed.eq(cal.groupby("offset").cumcount()).all()
        or not (
            cal.signal.lt(cal.entry) & (cal.completed.eq(0) | cal.signal.eq(cal.groupby("offset").entry.shift()))
        ).all()
    ):
        raise ValueError("Broken session sequence")
    if len(r.merge(cal, on=cols, validate="many_to_one")) != len(r):
        raise ValueError("Request outside calendar")
    v = votes.merge(cal, on=["offset", "signal", "entry"], how="left", validate="many_to_one")
    p = selections[selections.arm.isin(PILOTS)].rename(columns={"trade_date": "signal"})
    if p.duplicated(["signal", "symbol", "arm"]).any() or v.completed.isna().any():
        raise ValueError("Invalid sources")
    if not cal.signal.isin(p.signal).all():
        raise ValueError("Missing shortlists")
    counts = p.groupby(["signal", "symbol"]).size().rename("count").reset_index()
    index = ["offset", "completed", "symbol"]
    proposals = v.set_index(index, verify_integrity=True).votes
    shortlists = cal.merge(counts, on="signal").set_index(index, verify_integrity=True)["count"]
    for prefix, source, n in [("v", proposals, 4), ("p", shortlists, 10)]:
        for lag in range(n):
            key = pd.MultiIndex.from_arrays([r.offset, r.completed - lag, r.symbol])
            r[prefix + str(lag)] = np.where(r.completed < lag, np.nan, source.reindex(key, fill_value=0).to_numpy())
    if not r.v0.eq(r.votes).all() or not r.p0.ge(r.v0).all():
        raise ValueError("Inconsistent current counts")
    return r


def four(a, b, c, d):
    return np.select([(a <= b) & (b <= c) & (c > 0) & (c < d), d < np.maximum(np.maximum(a, b), c)], [1, -1], default=0)


def ten(values):
    before = values[:, :5].sum(axis=1)
    after = values[:, 5:].sum(axis=1)
    today = 5 * values[:, -1]
    return np.select(
        [(before > 0) & (after > before) & (today > before), (after > 0) & (after < before) & (today < before)],
        [1, -1],
        default=0,
    )


def size(r):
    for arm, prefix in [("B", "v"), ("C", "p")]:
        r["dir_" + arm] = four(*(r[prefix + str(k)] for k in (3, 2, 1, 0)))
    r["dir_D"] = ten(r[[f"p{k}" for k in reversed(range(10))]].to_numpy())
    for arm in "BCD":
        ratio = (r.A / r.normal + 0.25 * r["dir_" + arm]).clip(0.25, 1)
        r[arm] = r.A.where(~r.widening | r["dir_" + arm].eq(0), r.normal * ratio)
    budget = r.groupby(DAY)[["normal", "C"]].transform("sum")
    r["U"] = r.normal.where(~r.widening, r.normal * (budget.C / budget.normal))
    return r


def proposals(frozen, signals, votes, selections):
    r = frozen.drop(columns=["C", "D", "R", "U"]).rename(columns={"B": "R"}).copy()
    if (r.widening & (r.completed < 10)).any() or not r.normal.gt(0).all():
        raise ValueError("Invalid request")
    return size(history(r, signals, votes, selections))


def verify(data):
    def index(df):
        return df.fillna({"previous": "", "held": ""}).set_index([*KEY, "date"], verify_integrity=True).sort_index()

    ref = read("daily", prior.DOC)
    expected = ref[ref.arm.isin(["A", "B"])].replace({"arm": {"B": "R"}})
    daily = pd.DataFrame(data["daily"])
    pd.testing.assert_frame_equal(index(daily[daily.arm.isin(["A", "R"])]), index(expected), rtol=0, atol=1.0e-6)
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
    files = [
        *manifests,
        DOC / "protocole.md",
        Path("scripts/research/us_e100_replay.py"),
        VOTES / "votes.csv",
        SHORT / "selections.csv",
    ]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    signals = read("signals", prior.DOC)
    req = proposals(read("requests", prior.DOC), signals, read("votes", VOTES), read("selections", SHORT))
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
