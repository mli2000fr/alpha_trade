"""E135 — Neutraliser Win sans changer le poids des deux autres rangs."""
from pathlib import Path
import shutil
import sys
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research.us_e132_replay import SOURCE, daily_slates, replay, SIGNAL
from scripts.research.us_e133_replay import combined, guide_for, sim

WORK = Path("artifacts/research/us_e135")
DOC = Path("doc/backtesting/us_e135_20270101")
NATIVE = {"A": "reference", "N": "candidat"}
FIELDS = ("open","low","close","enhanced")


def save(frame, name):
    DOC.mkdir(parents=True, exist_ok=True)
    frame.to_csv(DOC/f"{name}.csv", encoding="utf-8-sig", index=False,
                 sep=";", decimal=",", float_format="%.10f")


def neutral(frame):
    # Tying Win gives each candidate rank (n+1)/2. Keep the divisor 3.
    result = frame.assign(win=.5)
    groups = frame.groupby(["date","signal"])
    z = groups[["early","tail"]].rank(method="average")
    n = groups.symbol.transform("size")
    score = 2*(z["tail"]-z.early)/3/(n-1).clip(lower=1)
    np.testing.assert_allclose(combined(result), score, atol=1e-14)
    return result


def run(context, variant):
    src = SOURCE/NATIVE[context]
    code = context + "_" + variant
    dest = WORK/code
    dest.mkdir(parents=True, exist_ok=True)
    original = daily_slates(src).reset_index(drop=True)
    assert not original.duplicated(SIGNAL).any()
    assert original.loc[original.signal.eq("base"),"old_score"].notna().all()
    modified = neutral(original)
    data = {"both": modified, "priority": modified, "size": original, "control": original}[variant]
    data.to_parquet(dest/"slates.parquet", index=False)
    for field in FIELDS:
        shutil.copyfile(src/f"{field}.parquet", dest/f"{field}.parquet")
    guide = guide_for(variant, original, modified) if variant in ("priority","size") else sim.Guide
    with patch.object(replay, "WORK", WORK), patch.object(sim, "Guide", guide):
        for case in replay.CASES if variant == "both" else ["principal"]:
            print(code, case, flush=True)
            replay.run(code, case)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        for context in sys.argv[1]:
            for variant in sys.argv[2:] or ("control","both","priority","size"):
                run(context, variant)
