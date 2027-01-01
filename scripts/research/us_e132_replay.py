"""E132 · Assemblages sur les scores Oracle et panels corrigés d’E131, hors production."""
from pathlib import Path
import shutil
import sys
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e127_data as ranking, us_e127_replay as inputs
from scripts.research import us_e131_replay as replay
from scripts.research.us_e131_data import DATES, NAMES, KEY, ROOTS, WORK as SOURCE, check

WORK = Path("artifacts/research/us_e132")
DOC = Path("doc/backtesting/us_e132_20270101")
ACTIVE, NEW = "reference", "candidat"
# Oracle, LONG and allocation. Keep all three assignments explicit.
MIX = {"A": (ACTIVE, NEW, ACTIVE), "B": (NEW, ACTIVE, ACTIVE),
       "T": (NEW, NEW, ACTIVE), "C": (NEW, NEW, NEW)}
ARMS = ("A", "B", "C", "D", "T")
SIGNAL = ["date", "signal", "symbol"]


def consensus(ref, candidate):
    """Match only same-date same-strategy picks, preserving reference priority."""
    if ref.duplicated(SIGNAL).any() or candidate.duplicated(SIGNAL).any():
        raise ValueError("Sélection dupliquée")
    return ref.merge(candidate[SIGNAL], how="inner", on=SIGNAL, sort=False, validate="1:1")


def daily_slates(folder):
    frame = pd.read_parquet(folder / "slates.parquet", filters=[("date", ">=", DATES[0])])
    if not set(frame.symbol) <= set(NAMES) or not frame.date.isin(DATES[:-11]).all():
        raise ValueError("Signal hors périmètre E131")
    return frame


def scores(oracle):
    frame = pd.read_parquet(SOURCE / oracle / "ranks.parquet", columns=KEY + ["fold_start", "proba_extreme"])
    assert not frame.duplicated(KEY).any() and set(frame.symbol) == set(NAMES)
    assert frame.groupby("date").size().reindex(DATES).eq(len(NAMES)).all()
    assert pd.to_datetime(frame.fold_start).le(frame.date).all()
    return frame


def prepare(arm):
    check()
    folder = WORK / arm
    folder.mkdir(exist_ok=True, parents=True)
    for field in ("open", "low", "close"):
        shutil.copyfile(SOURCE / ACTIVE / f"{field}.parquet", folder / f"{field}.parquet")
    if arm == "D":
        common = consensus(daily_slates(SOURCE / ACTIVE), daily_slates(SOURCE / NEW))
        common.to_parquet(folder / "slates.parquet", index=False)
        shutil.copyfile(SOURCE / ACTIVE / "enhanced.parquet", folder / "enhanced.parquet")
        return
    oracle, individual, allocation = MIX[arm]
    roots = dict(ROOTS, **{arm: ROOTS[individual]})
    with patch.multiple(ranking, WORK=WORK, ROOTS=roots):
        top = ranking.rank(arm, top_n=179, oracle_scores=scores(oracle), panel_dir=SOURCE / "panel")
    top = top[top.date <= DATES[-12]]
    assert top.date.nunique() == 240 and len(top) == 240 * 179
    top.to_parquet(folder / "top.parquet", index=False)
    with patch.multiple(inputs, WORK=WORK, ROOTS=roots):
        inputs.inputs(arm, allocation_root=ROOTS[allocation], benchmark=SOURCE / "spy.parquet")
    daily_slates(folder)


def main(arm, phase):
    if arm not in ARMS or phase not in {"prepare", "all", "run", *replay.CASES}:
        raise ValueError("Essai ou scénario E132 inconnu")
    if phase in {"prepare", "all"}:
        prepare(arm)
    if phase == "prepare":
        return
    with patch.object(replay, "WORK", WORK):
        for case in replay.CASES if phase in {"run", "all"} else [phase]:
            replay.run(arm, case)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        for arm in sys.argv[1:]:
            main(arm, "all")
