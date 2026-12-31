"""Extend the sector proxy history for E112. Local MySQL, SELECT only."""

import pandas as pd

from scripts.research.us_e112_univers import CACHE


def snapshot():
    from sqlalchemy import bindparam, text

    from database.connection import get_sqlalchemy_engine

    hist = pd.read_parquet("artifacts/research/us_sector_residual_reversion/20261019-v1/etf-bars.parquet")
    sql = text("""SELECT symbol,date,close,is_filled,data_source,data_adjustment FROM stock_bars_daily
        WHERE symbol IN :symbols AND date BETWEEN '2020-01-01' AND '2022-12-31'
        ORDER BY symbol,date""").bindparams(bindparam("symbols", expanding=True))
    engine = get_sqlalchemy_engine(db_name="alpha_trade")
    with engine.connect() as conn:
        conn.execute(text("SET SESSION TRANSACTION READ ONLY"))
        old = pd.read_sql_query(sql, conn, params={"symbols": sorted(hist.symbol.unique())})
        conn.rollback()
    engine.dispose()
    old["date"] = pd.to_datetime(old.date)
    print(old.groupby(["symbol", "data_source", "data_adjustment"]).date.agg(["min", "max", "size"]))
    full = pd.concat([old, hist[old.columns]], ignore_index=True)
    assert not full.duplicated(["symbol", "date"]).any()
    CACHE.mkdir(parents=True, exist_ok=True)
    full.to_parquet(CACHE / "etf.parquet", index=False)


if __name__ == "__main__":
    snapshot()
