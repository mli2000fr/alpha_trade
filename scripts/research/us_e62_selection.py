"""E62. Widen the raw LONG cut before applying the existing E49 filters."""

import json
import sys
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e61_inputs as inputs
from scripts.research import us_e61_scores as scores
from service.q051_paper import virtual_p2
from service.q051_paper.virtual_p2 import predict as predict_ten

DOC = Path("doc/backtesting/us_e62_top_long_20261228")
OUT = Path("artifacts/research/us_e62_top_long/20261228-v1")
ARMS = tuple("ABCDEF")


def select(pool):
    ranked = pool.sort_values(["long_rank", "oracle_rank", "symbol"])
    if ranked.symbol.duplicated().any() or ranked.long_rank.dropna().duplicated().any():
        raise ValueError("Duplicate rank or symbol")
    valid = ranked[ranked.long_probability.gt(0.5) & ranked.long_auc.ge(0.5)]
    plans = {
        arm: valid.loc[valid.long_rank.le(limit), "symbol"].tolist()
        for arm, limit in zip("ABCD", (10, 15, 20, 25), strict=True)
    }
    reference = plans["A"]
    if reference != ranked.loc[ranked.selected, "symbol"].tolist():
        raise ValueError("E49 selection mismatch")
    k = len(reference)
    group = valid[valid.long_rank.le(20)].copy()
    extra = group[group.long_rank.gt(10)].sort_values(["oracle_rank", "symbol"]).symbol.tolist()
    n = min(k, 2, len(extra))
    plans["E"] = reference[: k - n] + extra[:n]
    group["total"] = group.oracle_rank.rank() + group.long_rank.rank()
    plans["F"] = group.sort_values(["total", "oracle_rank", "symbol"]).symbol.tolist()[:k]
    return plans


def prepare():
    OUT.mkdir(exist_ok=True, parents=True)
    DOC.mkdir(exist_ok=True, parents=True)
    hashes = json.loads((inputs.DOC / "manifest.json").read_bytes())["sha256"]
    source = inputs.OUT / "features.parquet"
    if inputs.digest(source) != hashes[source.as_posix()]:
        raise ValueError("Changed E61 features")
    copyfile(source, OUT / source.name)
    pool = inputs.ranks()
    pool = pool[pool.date.lt(pool.date.max())]
    rows = []
    for stamp, day in pool.groupby("date", sort=True):
        plans = select(day)
        for arm, names in plans.items():
            for priority, symbol in enumerate(names, 1):
                rows.append([stamp, symbol, arm, priority, symbol not in plans["A"]])
    selected = pd.DataFrame(rows, columns=[*inputs.KEY, "arm", "priority", "new"])
    fields = ["long_rank", "oracle_rank", "long_probability", "long_auc", "long_auc_available_date"]
    orig = pool.rename(columns={"date": "trade_date"})[inputs.KEY + fields]
    result = selected.merge(orig, on=inputs.KEY, how="left", validate="m:1")
    if not pd.to_datetime(result.long_auc_available_date).lt(result.trade_date).all():
        raise ValueError("Unavailable calibration")
    if not result.groupby("arm").trade_date.nunique().eq(198).all():
        raise ValueError("Missing signal dates")
    result.to_csv(DOC / "selections.csv", index=False)
    print(result.groupby("arm").new.agg(["size", "sum"]), flush=True)


def wide_predict(frame, day, *, weights=None):
    """Only the raw heads are pointwise. Rank once across the entire day's list."""
    if len(frame) <= 10:
        return predict_ten(frame, day, weights=weights)
    if len(frame) > 25 or frame.symbol.duplicated().any():
        raise ValueError("Invalid E62 group")
    outputs = {}
    for start in range(0, len(frame), 10):
        outputs.update(predict_ten(frame.iloc[start : start + 10], day, weights=weights))
    heads = pd.DataFrame.from_dict(outputs, orient="index")[list(virtual_p2.HEADS)]
    heads["score"] = virtual_p2.joint_score(heads)
    return heads.to_dict(orient="index")


def build():
    from database.connection import get_sqlalchemy_engine

    prepare()
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    try:
        # Reuse E61's read-only transaction and its price fallback convention.
        with patch.multiple(inputs, DOC=DOC, OUT=OUT):
            inputs.tapes(engine)
    finally:
        engine.dispose()


def rescore():
    with patch.multiple(scores, DOC=DOC, OUT=OUT, ARMS=ARMS), patch.object(virtual_p2, "predict", wide_predict):
        scores.score()


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        if "--scores-only" not in sys.argv:
            build()
        rescore()
