"""Rebuild independent buy proposals for every E87 launch, before opening prices."""

import json
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e97_replay as prior
from scripts.research.us_e96_replay import e, old

DOC = Path("doc/backtesting/us_e98_consensus_20261229")
PILOTS = list(e.SOLO)
ID = ["offset", "entry", "signal", "symbol"]


def batch(starts):
    with threadpool_limits(limits=1):
        m, raw = old.r.inputs()
        records = []
        crossings = set()
        with e.e62.audit_settlement(m, crossings):
            for start in starts:
                n = old.horizon(start)
                for name in PILOTS:
                    days = e.e62.replay.reset(raw[name][start : start + n])
                    with e.e82.documented_move() if name == "R85" else nullcontext():
                        plans = e.engine.proposals(days)
                    for day, plan in zip(days, plans, strict=True):
                        for symbol, w in plan.items():
                            records.append((start, str(day.day), str(day.signal.date()), symbol, name, w))
        if crossings - {("2026-03-03", "ZD")}:
            raise ValueError(crossings)
        return records


def aggregate(rows):
    x = pd.DataFrame(rows, columns=[*ID, "pilot", "size"])
    if (
        not set(x.pilot).issubset(PILOTS)
        or not np.isfinite(x["size"]).all()
        or (x["size"] <= 0).any()
        or not (x.signal < x.entry).all()
    ):
        raise ValueError("Invalid pilot proposal")
    votes = x.pivot(index=ID, columns="pilot", values="size").reindex(columns=PILOTS).fillna(0.0)
    votes["votes"] = (votes[PILOTS] > 0).sum(axis=1)
    return votes.reset_index()


def main():
    manifests = [
        prior.DOC / "manifest.json",
        *[
            Path(p)
            for p in json.loads((prior.DOC / "replay.json").read_bytes())["sha256"]
            if p.endswith("manifest.json")
        ],
    ]
    files = [*manifests, DOC / "protocole.md", Path("scripts/research/us_e98_votes.py")]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    rows = []
    with ProcessPoolExecutor(max_workers=3) as pool:
        for block in pool.map(batch, [old.STARTS[i::3] for i in range(3)]):
            rows.extend(block)
            print("Proposals", len(rows), flush=True)
    votes = aggregate(rows)
    votes.to_csv(DOC / "votes.csv", index=False)
    files.append(DOC / "votes.csv")
    (DOC / "votes.json").write_text(
        json.dumps({"sha256": {p.as_posix(): e.digest(p) for p in files}}, indent=2), encoding="utf-8"
    )
    print("Candidate rows", len(votes))


if __name__ == "__main__":
    main()
