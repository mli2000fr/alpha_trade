"""E63: compare causal rank and probability slopes on the E62-F candidate pool."""

import json
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e61_scores as scores
from scripts.research import us_e62_selection as old
from scripts.research.us_e61_inputs import KEY, digest, src

DOC = Path("doc/backtesting/us_e63_trajectoires_20261228")
OUT = Path("artifacts/research/us_e63_trajectoires/20261228-v1")
ARMS = tuple("ABCDEFG")
WINDOWS = (3, 5, 10, 20)
METRICS = {"long": ("long_rank", -1), "oracle": ("oracle_rank", -1), "prob": ("long_probability", 1)}
RANKS = src.OUT / "ranks.parquet"
ARCHIVES = ("features.parquet", "bars.parquet", "actions.parquet", "tape.npz", "quality.csv")


def slope(values, h):
    """One row per window, oldest first. Missing observations keep their original time index."""
    y = np.asarray(values, dtype=float)
    if y.ndim != 2 or y.shape[1] != h or h < 2:
        raise ValueError("Invalid history")
    valid = np.isfinite(y)
    n = valid.sum(axis=1)
    usable = (n >= np.ceil(h * 0.6)) & valid[:, -1]
    t = np.arange(h)
    tx = np.where(valid, t, 0).sum(axis=1) / n.clip(min=1)
    dx = np.where(valid, t - tx[:, None], 0.0)
    dy = np.where(valid, y - y[:, -1:], 0.0)
    result = np.full(len(y), np.nan)
    np.divide((dx * dy).sum(axis=1), (dx**2).sum(axis=1), out=result, where=usable)
    return result


def strength(slopes, days):
    mag = slopes.abs().where(slopes.abs().gt(1e-12))
    return (np.sign(slopes) * mag.groupby(days).rank(pct=True, method="average")).fillna(0)


def adjustments(x):
    a, b = x.long5, x.oracle5
    return {
        "A": 0.0,
        "B": a,
        "C": b,
        "D": np.minimum(a, b).clip(lower=0),
        "E": x.prob5,
        "F": x[[f"{name}{h}" for name in METRICS for h in WINDOWS]].mean(axis=1),
        "G": np.maximum(a, b).clip(upper=0),
    }


def trajectories(pool):
    if pool.duplicated(["date", "symbol"]).any():
        raise ValueError("Duplicate observation")
    known = pool[pool.long_probability.notna()]
    if known.long_model_sha256.isna().any() or known.groupby("symbol").long_model_sha256.nunique().gt(1).any():
        raise ValueError("Inconsistent models")
    x = pool[
        pool.oracle_rank.le(179) & pool.long_rank.le(20) & pool.long_probability.gt(0.5) & pool.long_auc.ge(0.5)
    ].copy()
    if not pd.to_datetime(x.long_auc_available_date).lt(x.date).all():
        raise ValueError("Future calibration")
    x = x.sort_values(["date", "symbol"]).reset_index(drop=True)
    symbols = x.symbol.unique()
    for name, (field, direction) in METRICS.items():
        wide = pool.pivot(index="date", columns="symbol", values=field).sort_index()[symbols]
        i, j = wide.index.get_indexer(x.date), wide.columns.get_indexer(x.symbol)
        for h in WINDOWS:
            matrix = np.lib.stride_tricks.sliding_window_view(
                np.pad(wide.to_numpy(dtype=float), ((h - 1, 0), (0, 0)), constant_values=np.nan), h, axis=0
            )
            raw = direction * slope(matrix[i, j], h)
            raw[i < h - 1] = np.nan
            key = f"{name}{h}"
            x["slope_" + key] = raw
            x[key] = strength(x["slope_" + key], x.date)
    return x


def choose(x):
    g = x.groupby("date")
    x = x.assign(
        k=g.long_rank.transform(lambda r: r.le(10).sum()),
        n=g.symbol.transform("size"),
        base=(g.long_rank.rank() + g.oracle_rank.rank()) / 2,
    )
    result = []
    for arm, value in adjustments(x).items():
        y = x.assign(arm=arm, adjustment=value, criterion=x.base - value * (x.n - 1) / 4)
        y = y.sort_values(["date", "criterion", "oracle_rank", "symbol"])
        y["priority"] = y.groupby("date").cumcount() + 1
        result.append(y[y.priority.le(y.k)])
    ref = result[0].set_index(["date", "symbol"]).index
    y = pd.concat(result, ignore_index=True)
    y["new"] = ~y.set_index(["date", "symbol"]).index.isin(ref)
    return y.rename(columns={"date": "trade_date"})


def check_scores(actual):
    ref = pd.read_parquet(old.OUT / "F.parquet")

    def ordered(frame):
        return frame.drop(columns="new").astype({"p2_sha256": "string"}).set_index(KEY).sort_index()

    pd.testing.assert_frame_equal(ordered(actual), ordered(ref), rtol=0, atol=1e-10)


def prepare():
    DOC.mkdir(exist_ok=True, parents=True)
    OUT.mkdir(exist_ok=True, parents=True)
    hashes = json.loads((old.DOC / "manifest.json").read_bytes())["sha256"]
    for path in [
        RANKS,
        old.DOC / "selections.csv",
        old.DOC / "accounts.csv",
        old.OUT / "F.parquet",
        *(old.OUT / name for name in ARCHIVES),
    ]:
        if digest(path) != hashes[path.as_posix()]:
            raise ValueError(f"Archive changed: {path}")
    for name in ARCHIVES:
        copyfile(old.OUT / name, OUT / name)
    pool = pd.read_parquet(
        RANKS,
        columns=[
            "date",
            "symbol",
            "long_rank",
            "oracle_rank",
            "long_probability",
            "long_auc",
            "long_auc_available_date",
            "long_model_sha256",
        ],
    )
    pool = pool[pool.date.lt(pool.date.max())]
    x = trajectories(pool)
    selected = choose(x)
    prior = pd.read_csv(old.DOC / "selections.csv", parse_dates=["trade_date"])
    for arm, actual in (("C", x.rename(columns={"date": "trade_date"})), ("F", selected[selected.arm.eq("A")])):
        keys = KEY if arm == "C" else KEY + ["priority"]
        pd.testing.assert_index_equal(
            prior[prior.arm.eq(arm)].set_index(keys).index.sort_values(), actual.set_index(keys).index.sort_values()
        )
    if not selected.groupby("arm").trade_date.nunique().eq(198).all():
        raise ValueError("Incomplete slates")
    x.drop(columns="long_model_sha256").to_csv(DOC / "trajectories.csv", index=False)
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
    print(selected.groupby("arm").new.agg(["size", "sum"]), flush=True)
    with patch.multiple(scores, DOC=DOC, OUT=OUT, ARMS=ARMS, check=check_scores):
        scores.score()


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        prepare()
