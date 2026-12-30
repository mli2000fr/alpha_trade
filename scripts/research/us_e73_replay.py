"""E73. Replay C5 with pairs of D exceptions disabled, keeping proposals unchanged."""

import json
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e72_replay as e72
from scripts.research.us_e71_concentration import without_exception
from scripts.research.us_e72_replay import RESTORE, base, cap, engine, previous

DOC = Path("doc/backtesting/us_e73_duos_20261228")
OUT = Path("artifacts/research/us_e73_duos/20261228-v1")
FIXED = ("CIEN", "VSEC")
MAIN = ("continuous", "fresh")
METRICS = ["end", "dd", "fees", "buys", "factor", "overrides", "exposure"]


def inputs():
    e72.inputs()
    parent = e72.DOC / "manifest.json"
    base.verified(e72.DOC, [Path(f) for f in json.loads(parent.read_bytes())["sha256"]])
    files = [parent, Path(__file__).resolve().relative_to(Path.cwd()), DOC / "protocole.md"]
    return {f.as_posix(): cap.source.digest(f) for f in files}


def suspend(days, pair):
    a, b = pair
    if a == b:
        raise ValueError("Two distinct symbols required")
    return without_exception(without_exception(days, a, "D"), b, "D")


def verify(row, expected):
    np.testing.assert_allclose([row[k] for k in METRICS], expected[METRICS].to_numpy(dtype=float), rtol=0, atol=1e-6)


def simulate(days, guides, selection, period, offset, storage):
    arm = storage["arm"]
    main = period in MAIN
    fixed = suspend(days, FIXED)
    for bp in (8, 18) if main or period == "reference" else (8,):
        original, _, proposals, _ = e72.run(days, guides, arm, bp, False, main)
        ref = storage["archive"].loc[(period, offset, bp)]
        verify(original, ref)
        row, daily, decisions, orders = e72.run(fixed, guides, arm, bp, False, main)
        info = {"period": period, "offset": offset, "bp": bp, "arm": arm}
        storage["fixed"].append({**info, **row})
        if not main:
            continue
        if [(p["entry"], p["symbol"], p["base"]) for p in proposals] != [
            (p["entry"], p["symbol"], p["base"]) for p in decisions
        ]:
            raise ValueError("Different proposal")
        if any(p["override"] and p["symbol"] in FIXED for p in decisions):
            raise ValueError("Suspended symbol restored")
        for name, data in (("equity", daily), ("decisions", decisions), ("orders", orders)):
            storage[name].extend({**v, **info} for v in data)
        eligible = sorted({p["symbol"] for p in proposals if p["D"]})
        active = {p["symbol"] for p in proposals if p["override"]}
        for pair in combinations(eligible, 2):
            joint = row if pair == FIXED else e72.run(suspend(days, pair), guides, arm, bp, False, False)[0]
            count = len(active.intersection(pair))
            if count == 0:
                verify(joint, ref)
            storage["pairs"].append(
                {**info, "first": pair[0], "second": pair[1], "active": count, **{k: joint[k] for k in METRICS}}
            )


def replay(arm):
    archive = pd.read_csv(e72.DOC / "accounts.csv")
    original = archive[(archive.arm == arm) & (archive.selection == "C5")].set_index(
        ["period", "offset", "bp"], verify_integrity=True
    )
    names = ("fixed", "pairs", "equity", "decisions", "orders")
    storage = {name: [] for name in names}
    storage.update(arm=arm, archive=original)
    # Isolated worker. Reuse E70 preparation, time spans and E71 signals, with no E70 monthly tests.
    with threadpool_limits(limits=1), patch.multiple(engine, OUT=previous.OUT, FLAGS=["D"], simulate=simulate):
        engine.modern("C5", storage)
    if len(storage["fixed"]) != len(original):
        raise ValueError("Missing launch")
    for name in names:
        pd.DataFrame(storage[name]).to_csv(OUT / f"{arm}_{name}.csv", index=False)
    print(arm, len(storage["fixed"]), len(storage["pairs"]), flush=True)


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "inputs.json").write_text(json.dumps(inputs(), indent=2), encoding="utf-8")
    with ProcessPoolExecutor(max_workers=4) as executor:
        list(executor.map(replay, RESTORE))


if __name__ == "__main__":
    main()
