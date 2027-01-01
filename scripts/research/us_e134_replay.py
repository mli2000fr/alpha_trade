"""E134 — Expected return swaps with fully independent simulated books."""
from pathlib import Path
import shutil
import sys
from unittest.mock import patch

import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from modelFactory.oracle_path import expected_value as ev
from scripts.research.us_e131_data import KEY, ROOTS, WORK as SOURCE
from scripts.research.us_e132_replay import SIGNAL, daily_slates, replay
from scripts.research.us_e133_context import folder

DOC = Path("doc/backtesting/us_e134_20270101")
WORK = Path("artifacts/research/us_e134")
CONTEXT = {"A": ("reference", "", "V"), "N": ("candidat", "MSP", "MSVP")}
HEADS = {"P": "prob", "G": "gain", "L": "loss"}
ARMS = ("old", "P", "G", "L", "PG", "PL", "GL", "PGL")
sim = replay.sim


def save(frame, name):
    DOC.mkdir(parents=True, exist_ok=True)
    frame.to_csv(DOC / f"{name}.csv", encoding="utf-8-sig", index=False,
                 sep=";", decimal=",", float_format="%.10f")


def weights(root):
    manifest = ev.load_manifest(root)
    row = next(m for m in manifest["models"] if m["year"] == 2026)
    return joblib.load(root / row["file"]), row, manifest


def mix(code, a, b):
    if code not in ARMS or not a.index.equals(b.index):
        raise ValueError("Combinaison ou index incorrect")
    p, g, l = [(b if k in code else a)[column] for k, column in HEADS.items()]
    return p*g - (1-p)*l


def archive(code):
    root, name = folder(code)
    return daily_slates(root/name).reset_index(drop=True)


def inputs(context):
    name, before, after = CONTEXT[context]
    top = pd.read_parquet(SOURCE/name/"top.parquet").reset_index(drop=True)
    a, b = archive(before), archive(after)
    assert not a.duplicated(SIGNAL).any()
    pd.testing.assert_frame_equal(a.drop(columns="ev"), b.drop(columns="ev"), check_exact=True)
    scores = []
    for lot, slate in zip(("reference", "candidat"), (a, b)):
        models, row, _ = weights(ROOTS[lot])
        assert pd.Timestamp(row["available"]) < top.date.min()
        scored = pd.concat([top[KEY], ev.score(models, top)], axis=1)
        result = slate[KEY].merge(scored, on=KEY, how="left", validate="m:1")
        np.testing.assert_allclose(slate.ev, result.ev, atol=1e-12, rtol=0)
        scores.append(result)
    return a, scores


def frozen_priority(original):
    """Override only priority(), leaving candidate EV on every input row."""
    lookup = original.set_index(SIGNAL).ev.to_dict()
    priority = sim.priority

    class Frozen(sim.Guide):
        def plan(self, ctx, slate, p2=True, rare=False, legacy=False, p3=False, early=False):
            def restore(names, expected, returns, weights):
                if legacy:
                    return priority(names, expected, returns, weights)
                rows = {r.symbol: r for r in slate}
                old = {}
                for s in names:
                    r = rows[s]
                    value = lookup[ctx[0], r.signal, s]
                    old[s] = value/(1 + r.lost) if p3 and value > 0 else value
                order = sorted(names, key=lambda s: (-old[s], rows[s].oracle_rank, s))
                return priority(order, old, returns, weights)

            with patch.object(sim, "priority", restore):
                return super().plan(ctx, slate, p2, rare, legacy, p3, early)
    return Frozen


def run(context, arms):
    src = SOURCE/CONTEXT[context][0]
    original, scores = inputs(context)
    for arm in arms:
        code = context + "_" + arm
        target = WORK/code
        target.mkdir(parents=True, exist_ok=True)
        frozen = arm == "fixed"
        data = original.assign(ev=mix("PGL" if frozen else arm, *scores))
        data.to_parquet(target/"slates.parquet", index=False)
        for field in ("open", "low", "close", "enhanced"):
            shutil.copyfile(src/f"{field}.parquet", target/f"{field}.parquet")
        guide = frozen_priority(original) if frozen else sim.Guide
        with patch.object(replay, "WORK", WORK), patch.object(sim, "Guide", guide):
            print(code, flush=True)
            replay.run(code, "principal")


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        for context in sys.argv[1]:
            run(context, sys.argv[2:] or (*ARMS, "fixed"))
