"""Reproduce the E49 risk and E50 sizing protocols on the entire E52 calendar."""

from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from threadpoolctl import threadpool_limits

from scripts.research import us_e50_inputs as e50
from scripts.research import us_e52_inputs as e52

DOC = Path("doc/backtesting/us_e58_accord_20261227")
OUT = Path("artifacts/research/us_e58_accord/20261227-v1")


def build(part):
    from database.connection import get_sqlalchemy_engine

    OUT.mkdir(exist_ok=True, parents=True)
    ranks = pd.read_parquet(e52.OUT / "ranks.parquet")
    last = ranks.date.max()
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    try:
        # Redirect only this process's legacy writers, never update sealed input versions.
        if part == "risk":
            with patch.multiple(e50.e49, LAST=str(last.date()), OUT=OUT):
                e50.e49.risk_factors(engine, ranks)
        elif part == "choices":
            names = sorted(set(ranks.loc[ranks.oracle_rank.le(179), "symbol"]) | {"SPY"})
            with engine.connect() as conn:
                conn.exec_driver_sql("START TRANSACTION READ ONLY")
                bars = e52.daily_bars(conn, names, e50.e49.START - timedelta(days=180), last.date())
            bars.to_parquet(OUT / "bars.parquet", index=False)
            ranks.to_parquet(OUT / "ranks.parquet", index=False)
            with patch.multiple(e50, grid=e52.grid, OUT=OUT, DOC=OUT):
                e50.choices()
        else:
            raise ValueError(part)
    finally:
        engine.dispose()


if __name__ == "__main__":
    import sys

    with threadpool_limits(limits=1):
        build(sys.argv[1])
