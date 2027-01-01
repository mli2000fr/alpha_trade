"""Audit US des tables de travail, sans mise à jour."""
from pathlib import Path
import sys

import pandas as pd
from sqlalchemy import bindparam, text

WORK = Path("artifacts/research/us_e129")
DOC = Path("doc/backtesting/us_e129_20270101")
START = "2016-12-27"
END = "2026-12-31"
KEY = ["symbol", "date"]


def symbols():
    from scripts.research.us_e128_sources import universe
    return universe()


def extract(conn, refresh=None):
    names = sorted(set(symbols()) | {"SPY", "DD", "MLI"})
    folder = WORK / "audit"
    folder.mkdir(exist_ok=True, parents=True)
    daily = """SELECT d.symbol,d.date,d.open,d.high,d.low,d.close,d.adj_close,d.volume,
       d.is_filled,d.data_source,d.data_adjustment,d.instrument_id,d.daily_return,d.vwap,
       b.data_source AS mirror, b.data_adjustment AS mirror_adj,
       GREATEST(ABS(d.open-b.open_price),ABS(d.close-b.close_price),
       ABS(d.high-b.high_price),ABS(d.low-b.low_price)) AS price_diff,
       b.volume-d.volume AS vol_diff
       FROM stock_bars_daily d LEFT JOIN stock_bars b ON b.symbol=d.symbol
       AND b.timeframe='1D' AND b.timestamp=TIMESTAMP(d.date,'09:30:00')
       WHERE d.symbol IN :names AND d.date BETWEEN :first AND :last"""
    daily = daily.replace("b.volume-d.volume", "CAST(b.volume AS SIGNED)-CAST(d.volume AS SIGNED)")
    for i in range(0, len(names), 25):
        part = names[i:i+25]
        if refresh and not set(part).intersection(refresh):
            continue
        path = folder / f"{i:04d}.parquet"
        query = text(daily).bindparams(bindparam("names", expanding=True))
        x = pd.read_sql(query, conn, params=dict(names=part, first=START, last=END), parse_dates=["date"])
        x.to_parquet(path.with_suffix(".tmp"), index=False)
        path.with_suffix(".tmp").replace(path)
        print(i, len(x), flush=True)
    for name, sql in {
        "independent": """SELECT symbol,trade_date date,open,high,low,close,volume,observed_at
            FROM stock_bars_daily_versions WHERE provider='business_quant' AND adjustment_mode='raw'
            AND symbol IN :names AND trade_date BETWEEN :first AND :last""",
        "identity": """SELECT local_symbol symbol,instrument_id,exchange_mic,listing_date,delisting_date,
            mapping_status,is_active,instrument_type FROM instruments
            WHERE local_symbol IN :names AND market_code='US_EQ'""",
    }.items():
        query = text(sql).bindparams(bindparam("names", expanding=True))
        f = pd.read_sql(query, conn, params=dict(names=names, first=START, last=END))
        f.to_parquet(WORK / (name + ".parquet"), index=False)
        print(name, len(f))


def volume(conn):
    """Contrôle complémentaire des changements de base des volumes."""
    data = pd.read_csv("doc/backtesting/us_e128_20270101/transitions.csv", sep=";", decimal=",")
    names = sorted(set(data.loc[data.stable, "symbol"]))
    # Complément issu des médianes mensuelles quand aucune transition n'est visible sur deux jours.
    names += [s for s in ("EGO", "FLEX", "SPB", "TR", "WES") if s not in names]
    sql = text("""SELECT symbol,trade_date date,SUM(volume) as raw_v,COUNT(*) n,
          MAX(high) hi,MIN(low) lo FROM stock_bars_intraday FORCE INDEX (PRIMARY)
          WHERE symbol IN :names and bar_timestamp between :first and :last
          and interval_code='5m' and data_source='alpaca_sip' and data_adjustment='raw'
          and is_filled=0 and session_tag='regular' GROUP BY symbol,trade_date""")
    folder = WORK / "volumes"
    folder.mkdir(exist_ok=True, parents=True)
    for i in range(0, len(names), 5):
        if "complement" in sys.argv and i < 230:
            continue
        x = pd.read_sql(sql.bindparams(bindparam("names", expanding=True)), conn,
                        params=dict(names=names[i:i+5], first=START, last=END), parse_dates=["date"])
        x.to_parquet(folder / f"{i:04d}.parquet", index=False)
        print(i, len(x), flush=True)


if __name__ == "__main__":
    from database.connection import get_sqlalchemy_engine
    with get_sqlalchemy_engine(db_name="alpha_trade").connect() as connection:
        connection.execute(text("SET TRANSACTION READ ONLY"))
        if "volume" in sys.argv:
            volume(connection)
        else:
            extract(connection, sys.argv[1:])
