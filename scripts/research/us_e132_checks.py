"""Sensibilités explicatives après les quatre essais. Aucun réglage."""
from unittest.mock import patch
import sys
import shutil
import pandas as pd
from threadpoolctl import threadpool_limits

from backtesting.per_symbol_selection import PerSymbolSelection, select_per_symbol
from scripts.research.us_e132_replay import (
    ACTIVE, DATES, KEY, NEW, ROOTS, SOURCE, WORK, daily_slates, inputs, replay,
)


def swap_allocation(t, c, columns):
    different = {"ev", "early", "win", "tail"}
    if not set(columns) <= different:
        raise ValueError("Changement hors allocation")
    pd.testing.assert_frame_equal(t.drop(columns=list(different)), c.drop(columns=list(different)))
    out = t.copy()
    out[columns] = c[columns]
    return out


def restore_nvda():
    """Only restore NVDA's 2026 personal model, including its calibration and paths."""
    from scripts.research import us_virtual30_overlays as overlays
    folder = WORK / "NVDA"
    x = pd.read_parquet(WORK / "A/ranks.parquet")
    ref = pd.read_parquet(SOURCE / ACTIVE / "ranks.parquet")
    nvda = ref.loc[ref.symbol.eq("NVDA")]
    same = x.loc[x.symbol.eq("NVDA")]
    pd.testing.assert_frame_equal(nvda[KEY+["oracle_rank","proba_extreme"]], same[KEY+["oracle_rank","proba_extreme"]])
    mixed = pd.concat([x[x.symbol.ne("NVDA")], nvda], ignore_index=True)
    policy = PerSymbolSelection(oracle_top_n=179, long_top_n=10, min_long_probability=.5, min_long_auc=.5)
    ranked = select_per_symbol(mixed, policy, apply_anti_sl=False)
    ranked.to_parquet(folder / "ranks.parquet", index=False)
    top = ranked[ranked.oracle_rank.le(179) & ranked.date.le(DATES[-12])].copy()
    top["long_auc_available_date"] = pd.to_datetime(top.long_auc_available_date)
    panel = pd.read_parquet(SOURCE / "panel")
    top.merge(panel, on=KEY, how="left", validate="1:1").to_parquet(folder / "top.parquet", index=False)
    compute = overlays.current_paths

    def trajectories(t, bars, bench, calendar):
        pieces = []
        for mask, root in [(t.symbol.eq("NVDA"), ROOTS[ACTIVE]), (t.symbol.ne("NVDA"), ROOTS[NEW])]:
            if mask.any():
                with patch.object(overlays, "ROOT", root):
                    pieces.append(compute(t.loc[mask], bars, bench, calendar))
        return pd.concat(pieces, ignore_index=True)

    with (patch.multiple(inputs, WORK=WORK, ROOTS=dict(ROOTS, NVDA=ROOTS[NEW])),
          patch.object(overlays, "current_paths", trajectories)):
        inputs.inputs("NVDA", allocation_root=ROOTS[ACTIVE], benchmark=SOURCE / "spy.parquet")


def run(arm):
    folder = WORK / arm
    folder.mkdir(exist_ok=True)
    for field in ("open", "low", "close"):
        shutil.copyfile(SOURCE / ACTIVE / f"{field}.parquet", folder / f"{field}.parquet")
    if arm == "NVDA":
        restore_nvda()
    else:
        cols = {"EV": ["ev"], "P2": ["early", "win", "tail"]}[arm]
        a, b = [daily_slates(WORK / k).reset_index(drop=True) for k in ("T", "C")]
        swap_allocation(a, b, cols).to_parquet(folder / "slates.parquet", index=False)
        shutil.copyfile(WORK / "T/enhanced.parquet", folder / "enhanced.parquet")
    with patch.object(replay, "WORK", WORK):
        for case in replay.CASES:
            replay.run(arm, case)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        for item in sys.argv[1:]:
            run(item)
