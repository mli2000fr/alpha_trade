"""Cross the two selection stages separately, retaining the archived E133 corners."""
import shutil
import sys
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e132_replay as e132
from scripts.research.us_e133_context import folder
from scripts.research.us_e133_scores import predict, p2
from scripts.research.us_e134_replay import ev, weights
from scripts.research.us_e135_replay import WORK, FIELDS, daily_slates, replay

AXES = ("O","I","S","V","P")
MIXED = {"O":"B","I":"A"}


def location(code):
    if ("O" in code) == ("I" in code):
        return folder(code.replace("OI","M"))
    if code in MIXED:
        return e132.WORK, MIXED[code]
    return WORK, code


def narrow(axis):
    name = axis+"S"
    src = e132.WORK/MIXED[axis]
    dest = WORK/name
    dest.mkdir(parents=True, exist_ok=True)
    for field in FIELDS[:3]:
        shutil.copyfile(src/f"{field}.parquet", dest/f"{field}.parquet")
    oracle, individual, allocation = e132.MIX[MIXED[axis]]
    roots = dict(e132.ROOTS, **{name:e132.ROOTS[individual]})
    with patch.multiple(e132.ranking, WORK=WORK, ROOTS=roots):
        top = e132.ranking.rank(name, top_n=163, oracle_scores=e132.scores(oracle),
                                 panel_dir=e132.SOURCE/"panel")
    top = top[top.date <= e132.DATES[-12]]
    assert len(top) == 240*163
    top.to_parquet(dest/"top.parquet", index=False)
    with patch.multiple(e132.inputs, WORK=WORK, ROOTS=roots):
        e132.inputs.inputs(name, allocation_root=roots[allocation], benchmark=e132.SOURCE/"spy.parquet")


def run(base):
    if base.endswith("S"):
        narrow(base[0])
    directory, name = location(base)
    src = directory/name
    top = pd.read_parquet(src/"top.parquet")
    slates = daily_slates(src).reset_index(drop=True)
    predictions = {}
    for label, root in e132.ROOTS.items():
        models, row, _ = weights(root)
        assert pd.Timestamp(row["available"]) < top.date.min()
        scored = predict(root, top)
        scored["ev"] = ev.score(models, top).ev
        joined = slates[e132.KEY].merge(scored,on=e132.KEY,how="left",validate="m:1")
        cols = ["ev", *p2.HEADS]
        assert joined[cols].notna().all().all()
        if label == "reference":
            np.testing.assert_allclose(slates[cols], joined[cols], rtol=0, atol=1e-12)
        predictions[label] = joined
    for changes in (("",) if base.endswith("S") else ()) + ("V","P","VP"):
        code = base+changes
        if changes:
            dest = WORK/code
            dest.mkdir(parents=True, exist_ok=True)
            data = slates.copy()
            cols = (["ev"] if "V" in changes else []) + (list(p2.HEADS) if "P" in changes else [])
            data[cols] = predictions["candidat"][cols]
            data.to_parquet(dest/"slates.parquet",index=False)
            for field in FIELDS:
                shutil.copyfile(src/f"{field}.parquet",dest/f"{field}.parquet")
        with patch.object(replay, "WORK", WORK):
            print(code, flush=True)
            replay.run(code, "principal")


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        for base in sys.argv[1:]:
            run(base)
