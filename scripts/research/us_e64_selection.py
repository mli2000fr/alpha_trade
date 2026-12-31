"""E64. Separate reward, penalty and shape of the Oracle rank path before ranking."""

import json
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e63_selection as prior
from scripts.research.us_e61_inputs import KEY, digest
from scripts.research.us_e61_scores import score

DOC = Path("doc/backtesting/us_e64_oracle_20261228")
OUT = Path("artifacts/research/us_e64_oracle/20261228-v1")
WINDOWS = prior.WINDOWS
RULES = "BCDEFG"
ARMS = ("A", *(f"{rule}{h}" for rule in RULES for h in WINDOWS))
CONTROLS = {"A": "A", "B5": "C"}


def shapes(paths, days, signal):
    """Use only the dates in the input window, with the pivot shared by the two slopes."""
    h = paths.shape[1]
    if h < 3 or len(days) != len(paths):
        raise ValueError("Invalid Oracle history")
    complete = np.isfinite(paths).all(axis=1)
    move = np.abs(np.diff(paths, axis=1)).sum(axis=1)
    progress = np.maximum(0, paths[:, 0] - paths[:, -1])
    efficiency = np.divide(progress, move, out=np.zeros(len(days)), where=complete & (move > 0))
    pivot = h // 2
    first = pd.Series(-prior.slope(paths[:, : pivot + 1], pivot + 1), index=days.index).where(complete)
    last = pd.Series(-prior.slope(paths[:, pivot:], h - pivot), index=days.index).where(complete)
    delta = last - first
    accel = delta.where(first.ge(0) & delta.gt(0))
    median = first.where(first.gt(0)).groupby(days).transform("median")
    reversal = last.where(first.ge(median) & last.lt(0))
    return {
        "first": first,
        "last": last,
        "median": median,
        "efficiency": efficiency,
        "B": signal,
        "C": signal.clip(lower=0),
        "D": signal.clip(upper=0),
        "E": signal.clip(lower=0) * efficiency,
        "F": prior.strength(accel, days),
        "G": prior.strength(reversal, days),
    }


def trajectories(ranks, eligible):
    x = eligible.reset_index(drop=True).copy()
    panel = ranks.pivot(index="date", columns="symbol", values="oracle_rank").sort_index()[x.symbol.unique()]
    i, j = panel.index.get_indexer(x.date), panel.columns.get_indexer(x.symbol)
    if (i < 0).any() or (j < 0).any():
        raise ValueError("Unknown observation")
    values = panel.to_numpy(dtype=float)
    np.testing.assert_array_equal(values[i, j], x.oracle_rank)
    extra = {}
    for h in WINDOWS:
        matrix = np.lib.stride_tricks.sliding_window_view(
            np.pad(values, ((h - 1, 0), (0, 0)), constant_values=np.nan), h, axis=0
        )
        paths = matrix[i, j]
        raw = -prior.slope(paths, h)
        raw[i < h - 1] = np.nan
        signal = prior.strength(pd.Series(raw), x.date)
        np.testing.assert_allclose(signal, x[f"oracle{h}"], atol=1e-12, rtol=0)
        for key, col in shapes(paths, x.date, signal).items():
            extra[key + str(h)] = col
    return x.assign(**extra)


def adjustments(x):
    return {"A": 0.0, **{arm: x[arm] for arm in ARMS[1:]}}


def verify_scores(actual, ref_arm="A"):
    ref = pd.read_parquet(prior.OUT / (ref_arm + ".parquet"))

    def ordered(frame):
        return frame.astype({"p2_sha256": "string"}).set_index(KEY).sort_index()

    pd.testing.assert_frame_equal(ordered(actual), ordered(ref), rtol=0, atol=1e-10)


def prepare():
    DOC.mkdir(exist_ok=True, parents=True)
    OUT.mkdir(exist_ok=True, parents=True)
    hashes = json.loads((prior.DOC / "manifest.json").read_bytes())["sha256"]
    for path in [
        prior.RANKS,
        *(prior.DOC / (name + ".csv") for name in ("trajectories", "accounts", "selections", "equity")),
        *(prior.OUT / (arm + ".parquet") for arm in CONTROLS.values()),
        *(prior.OUT / name for name in prior.ARCHIVES),
    ]:
        if digest(path) != hashes[path.as_posix()]:
            raise ValueError(f"Archive changed: {path}")
    for name in prior.ARCHIVES:
        copyfile(prior.OUT / name, OUT / name)
    pool = pd.read_parquet(prior.RANKS, columns=["date", "symbol", "oracle_rank"])
    eligible = pd.read_csv(prior.DOC / "trajectories.csv", parse_dates=["date"], float_precision="round_trip")
    x = trajectories(pool[pool.date.le(eligible.date.max())], eligible)
    with patch.object(prior, "adjustments", adjustments):
        selected = prior.choose(x)
    ref = pd.read_csv(prior.DOC / "selections.csv", parse_dates=["trade_date"])
    for arm, original in CONTROLS.items():
        keys = KEY + ["priority"]
        pd.testing.assert_index_equal(
            ref[ref.arm.eq(original)].set_index(keys).index.sort_values(),
            selected[selected.arm.eq(arm)].set_index(keys).index.sort_values(),
        )
    counts = selected.groupby(["trade_date", "arm"]).size().unstack()
    if counts.shape != (198, len(ARMS)) or not counts.eq(counts.A, axis=0).all().all():
        raise ValueError("Changed quotas")
    x.to_csv(DOC / "trajectories.csv", index=False)
    cols = [
        *KEY,
        "arm",
        "priority",
        "new",
        "long_rank",
        "oracle_rank",
        "long_probability",
        "long_auc",
        "n",
        "k",
        "base",
        "adjustment",
        "criterion",
    ]
    selected[cols].to_csv(DOC / "selections.csv", index=False)
    with patch.multiple(prior.scores, DOC=DOC, OUT=OUT, ARMS=ARMS, check=verify_scores):
        score()
    verify_scores(pd.read_parquet(OUT / "B5.parquet"), "C")


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        prepare()
