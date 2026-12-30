"""E61 read-only inputs. Use only archived E49 ranks and the local historical database."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e52_inputs as src
from scripts.research import us_e54_consensus as base
from scripts.research.us_e59_confiance import digest

DOC = Path("doc/backtesting/us_e61_selection_20261228")
OUT = Path("artifacts/research/us_e61_selection/20261228-v1")
ROOT = src.e49.ROOT
KEY = ["trade_date", "symbol"]


def ranks():
    path = src.OUT / "ranks.parquet"
    expected = json.loads((base.E52 / "manifest.json").read_bytes())["sha256"]
    if digest(path) != expected[path.as_posix()]:
        raise ValueError("Rank archive changed")
    x = pd.read_parquet(path)
    x = x[x.oracle_rank.le(179)].copy()
    if not x.groupby("date").symbol.nunique().eq(179).all() or x.symbol.isin(["SATS", "EXPI"]).any():
        raise ValueError("E49 pool")
    return x


def inputs(engine):
    from backtesting.winner_pilot_sql import rescore
    from modelFactory.oracle_path.labels import load_bars

    x = ranks()
    bars = load_bars(engine, sorted(x.symbol.unique()), str(x.date.min().date()), str(x.date.max().date()))
    bars.to_parquet(OUT / "labels_bars.parquet", index=False)
    print("Bars", len(bars), flush=True)
    mask = x.long_auc.ge(0.5) & x.long_probability.notna()
    y = x.loc[
        mask & x.date.lt(x.date.max()),
        ["date", "symbol", "rank", "long_probability", "oracle_rank", "fold_start", "long_model_sha256"],
    ].rename(columns={"date": "trade_date"})
    if not pd.to_datetime(x.loc[mask, "long_auc_available_date"]).lt(x.loc[mask, "date"]).all():
        raise ValueError("Future AUC")
    # EV is pointwise. Cross-sectional P2 and ranks are recomputed after selection.
    f = rescore(engine, ROOT, src.e49.BATCH, y, {}, None, return_inputs=True)
    a = pd.read_parquet(src.OUT / "E49.parquet")
    a = a[a.trade_date.lt(x.date.max())]
    match = a.merge(f, on=KEY, validate="1:1", how="left")
    for k in ("ev", "long_probability", "oracle_rank"):
        np.testing.assert_allclose(match[k + "_x"], match[k + "_y"], rtol=0, atol=1e-10)
    f.to_parquet(OUT / "features.parquet", index=False)
    print("EV", len(f), len(a), flush=True)


def tapes(engine):
    scores = pd.read_csv(DOC / "selections.csv", parse_dates=["trade_date"])[KEY].drop_duplicates()
    with engine.connect() as conn, patch.object(src, "OUT", OUT):
        conn.exec_driver_sql("START TRANSACTION READ ONLY")
        src.prices(conn, scores)


if __name__ == "__main__":
    import sys

    from database.connection import get_sqlalchemy_engine

    OUT.mkdir(exist_ok=True, parents=True)
    db = get_sqlalchemy_engine(db_name="alpha_trade")
    try:
        with threadpool_limits(limits=2):
            {"inputs": inputs, "tapes": tapes}[sys.argv[1]](db)
    finally:
        db.dispose()
