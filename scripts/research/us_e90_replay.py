"""E90. Test early restoration only during weakness over both five and ten sessions."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e89_replay as previous

DOC = Path("doc/backtesting/us_e90_ralentissement_20261229")
e = previous.e
source = previous.source
old = previous.old
ARMS = previous.ARMS
KEY = previous.KEY


def slowdown(nav):
    x = np.asarray(nav, dtype=float)
    if x.ndim != 2 or x.shape[1] != 5 or not np.isfinite(x).all() or (x <= 0).any():
        raise ValueError("Invalid pilot panel")
    totals = np.r_[len(e.SOLO) * e.CAPITAL, x.sum(axis=1)]
    returns = np.diff(totals) / totals[:-1]
    rows = []
    step = 0
    for i, prior in enumerate(totals[:-1]):
        weak = i >= 10 and prior < min(totals[i - 5], totals[i - 10])
        a, b, c = returns[i - 3 : i] if i >= 3 else (0.0, 0.0, 0.0)
        early = prior2 = 0.0
        if i >= 4:
            early = totals[i - 2] / totals[i - 4] - 1
            prior2 = prior / totals[i - 2] - 1
        if weak and b < c < 0:
            step = 1
        elif weak and c > 0 and step:
            step = min(4, step + 1)
        else:
            step = 0
        fraction = min(1.0, (prior2 - early) / -early) if weak and early < 0 and prior2 > early else 0.0
        rows.append(
            {
                "completed": i,
                "prior": prior,
                "weak": weak,
                "ret1": returns[i - 1] if i else 0.0,
                "early2": early,
                "recent2": prior2,
                "A": 0.0,
                "B": 0.5 * float(weak and a < b < 0 < c),
                "C": step / 4,
                "D": fraction,
                "U": 0.5 * float(weak and b < 0 < c),
                "N": 1.0,
            }
        )
    return pd.DataFrame(rows)


def main():
    manifests = [
        p / "manifest.json"
        for p in (
            previous.DOC,
            previous.previous.DOC,
            source.DOC,
            source.prev.DOC,
            old.DOC,
            old.r.DOC,
            e.DOC,
            e.e82.DOC,
        )
    ]
    files = [*manifests, DOC / "protocole.md", Path("scripts/research/us_e90_replay.py")]
    for manifest in manifests:
        for path, sha in json.loads(manifest.read_bytes())["sha256"].items():
            if e.digest(Path(path)) != sha:
                raise ValueError(path)
    pilots = pd.read_csv(source.DOC / "pilots.csv", float_precision="round_trip")
    books = previous.previous.requests(pd.read_csv(source.DOC / "requests.csv", float_precision="round_trip"))
    # Run the frozen E89 simulator with only the recovery rule replaced in this process.
    with threadpool_limits(limits=1), patch.object(previous, "recovery", slowdown):
        m, raw = old.r.inputs()
        data = previous.replay(m, raw, dict(tuple(pilots.groupby(["offset", "bp"]))), books)
    matched = previous.verify(data)
    for name, rows in data.items():
        path = DOC / f"{name}.csv"
        pd.DataFrame(rows).to_csv(path, index=False)
        files.append(path)
    meta = {"matched": matched, "sha256": {p.as_posix(): e.digest(p) for p in files}}
    (DOC / "replay.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("Matched", matched)


if __name__ == "__main__":
    main()
