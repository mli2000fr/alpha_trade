"""E133 · Expériences P2 en lecture seule sur les entrées E132."""
from pathlib import Path
import shutil
import sys
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e132_replay import WORK as SOURCE, daily_slates, replay, SIGNAL

WORK = Path("artifacts/research/us_e133")
DOC = Path("doc/backtesting/us_e133_20270101")
HEADS = {"E": "early", "W": "win", "T": "tail"}
MIXES = ("old", "E", "W", "T", "EW", "ET", "WT", "EWT")
ARMS = MIXES + ("priority", "size", "simple")
sim = replay.sim


def combined(frame):
    group = frame.groupby(["date", "signal"])
    z = group[list(HEADS.values())].rank(method="average")
    n = group.symbol.transform("size")
    return (z.win + z["tail"] - z.early - (n + 1) / 2) * 2 / 3 / (n - 1).clip(lower=1)


def paired():
    a, b = [daily_slates(SOURCE / k).reset_index(drop=True) for k in ("T", "P2")]
    assert not a.duplicated(SIGNAL).any() and a.signal.eq("base").sum() == 2297
    return a, b


def slates(arm, a, b):
    if arm not in ARMS:
        raise ValueError("Variante P2 inconnue")
    code = "EWT" if arm == "priority" else arm if arm in MIXES and arm != "old" else ""
    # Even expected value must stay fixed when testing just the P2 heads.
    fixed = list(HEADS.values())
    pd.testing.assert_frame_equal(a.drop(columns=fixed), b.drop(columns=fixed), check_exact=True)
    out = a.copy()
    for k in code:
        out[HEADS[k]] = b[HEADS[k]]
    return out


def guide_for(arm, a, b):
    # The guide chooses the order before it computes sizing. Override just the
    # sizing after planning to retain the selected priority and the pilot state.
    source = b if arm == "size" else a
    lookup = source.assign(score=combined(source)).set_index(SIGNAL).score.to_dict()

    class Counterfactual(sim.Guide):
        def plan(self, ctx, slate, p2=True, legacy=False, **kwargs):
            plan = super().plan(ctx, slate, p2=p2 and (arm != "simple" or legacy), legacy=legacy, **kwargs)
            if p2 and not legacy:
                for t in plan["targets"]:
                    coeff = t["coeff"]
                    coeff["P2"] = coeff["P1-A"] if arm == "simple" else sim.virtual_p2.coefficient(
                        coeff["P1-A"], lookup[ctx[0], slate[0].signal, t["symbol"]])
            return plan

    return Counterfactual


def run(code):
    native = code.endswith("163")
    arm = code.removesuffix("163")
    parent = WORK.parent / "us_e131/candidat" if native else SOURCE / "T"
    if native:
        a = daily_slates(WORK / "old163").reset_index(drop=True)
        b = daily_slates(parent).reset_index(drop=True)
    else:
        a, b = paired()
    target = WORK / code
    target.mkdir(exist_ok=True, parents=True)
    if arm in ("oldEV_old", "oldEV_new") and native:
        frame = a.copy() if arm == "oldEV_old" else b.copy()
        ev = pd.read_parquet(SOURCE/"T/scores.parquet",columns=["date","symbol","oracle_rank","ev"])
        frame = frame.drop(columns="ev").merge(ev, on=["date","symbol","oracle_rank"], how="left", validate="m:1")
        assert frame.ev.notna().all()
    else:
        frame = slates(arm, a, b)
    frame.to_parquet(target / "slates.parquet", index=False)
    for name in ("open", "low", "close", "enhanced"):
        shutil.copyfile(parent / (name + ".parquet"), target / (name + ".parquet"))
    guide = guide_for(arm, a, b) if arm in ("priority", "size", "simple") else sim.Guide
    with patch.object(replay, "WORK", WORK), patch.object(sim, "Guide", guide):
        for case in replay.CASES:
            print(arm, case, flush=True)
            replay.run(code, case)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        for item in sys.argv[1:]:
            run(item)
