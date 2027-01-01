"""E128 · Lecture seule des archives et des références locales de marché."""
import json
from pathlib import Path
import sys

import pandas as pd
from sqlalchemy import bindparam, text

WORK = Path("artifacts/research/us_e128_20270101")
DOC = Path("doc/backtesting/us_e128_20270101")
BATCH = Path("artifacts/models/model-factory-20270101014824-caa8e0/oracle_path")
KEY = ["symbol", "date"]
END = "2026-12-31"
START = "2016-12-27"
PRICE = ["open", "high", "low", "close", "volume", "data_source", "is_filled", "adj_close"]


def universe():
    # E130 a réduit les fichiers opérationnels. E128 reste reproductible sur le lot original.
    frozen = json.loads((BATCH / "protocol.json").read_bytes())["universe"]
    assert len(set(frozen)) == len(frozen) == 1786
    return sorted(frozen)


def extract():
    from modelFactory.oracle_path.train import digest

    parts = []
    for path in sorted(BATCH.glob("chunks/*/bars.parquet")):
        expected = json.loads(path.with_name("done.json").read_bytes())["files"][path.name]
        assert digest(path) == expected
        parts.append(pd.read_parquet(path, columns=KEY + PRICE))
    x = pd.concat(parts, ignore_index=True).sort_values(KEY)
    assert sorted(x.symbol.unique()) == universe() and not x.duplicated(KEY).any()
    x.to_parquet(WORK / "batch.parquet", index=False)


def intraday(conn, shard=None, warm=False):
    # Reconstituer les heures UTC à partir de la séance locale, y compris les changements d'heure.
    source = "warmup.parquet" if warm else "batch.parquet"
    dates = pd.DatetimeIndex(pd.read_parquet(WORK / source, columns=["date"]).date.unique()).sort_values()
    times = (dates + pd.Timedelta(hours=9, minutes=30)).tz_localize("America/New_York").tz_convert("UTC")
    stamps = ",".join(times.strftime("'%Y-%m-%d %H:%M:%S'"))
    query = text(f"""SELECT symbol,trade_date AS date,open AS raw_open,high AS raw_high,
        low AS raw_low, close AS raw_close FROM stock_bars_intraday FORCE INDEX (PRIMARY)
        WHERE symbol=:s AND bar_timestamp IN ({stamps}) AND interval_code='5m'
        AND session_tag='regular' AND data_adjustment='raw' AND data_source='alpaca_sip'
        AND is_filled=0""")
    folder = WORK / ("before" if warm else "openings")
    folder.mkdir(exist_ok=True)
    symbols = universe()
    batches = list(range(0, len(symbols), 25))
    if shard is not None:
        batches = [i for i in reversed(batches) if i // 25 % 2 == shard]
    for i in batches:
        path = folder / f"{i:04d}.parquet"
        if path.exists():
            continue
        parts = [pd.read_sql(query, conn, params={"s": s}, parse_dates=["date"]) for s in symbols[i:i+25]]
        nonempty = [part for part in parts if len(part)]
        f = pd.concat(nonempty or parts[:1], ignore_index=True)
        assert not f.duplicated(KEY).any() and set(f.date) <= set(dates)
        temp = path.with_suffix(f".{shard}.tmp")
        f.to_parquet(temp, index=False)
        temp.replace(path)
        print(i, len(f), flush=True)


def context(conn):
    from common.daily_bar_sources import select_daily_bars

    symbols = universe()
    dates = pd.DatetimeIndex(pd.read_parquet(WORK / "batch.parquet", columns=["date"]).date.unique())
    dates = dates[dates >= "2026-09-08"]
    stamps = (dates + pd.Timedelta(hours=9, minutes=30)).tz_localize("America/New_York").tz_convert("UTC")
    times = ",".join(stamps.strftime("'%Y-%m-%d %H:%M:%S'"))
    opening = text(f"""SELECT symbol,DATE(bar_timestamp) AS date,open AS raw_open,
        high AS raw_high,low AS raw_low, close AS raw_close FROM stock_opening_window_bars
        WHERE symbol IN :symbols AND bar_timestamp IN ({times}) AND adjustment_mode='raw'
        AND provider='alpaca' AND feed='sip' AND session_name='OPEN'""").bindparams(bindparam("symbols", expanding=True))
    before = text("""SELECT symbol,date,open,high,low,close,volume,data_source,is_filled,adj_close
        FROM stock_bars_daily WHERE symbol IN :symbols AND date BETWEEN :start AND '2019-12-31'
        ORDER BY symbol,date""").bindparams(bindparam("symbols", expanding=True))
    for query, file in [(opening, "late"), (before, "warmup")]:
        frames = []
        for i in range(0, len(symbols), 50):
            part = pd.read_sql(query, conn, params=dict(start=START, symbols=symbols[i:i+50]), parse_dates=["date"])
            frames.append(part)
        df = pd.concat(frames, ignore_index=True)
        if file == "warmup":
            df = select_daily_bars(df)
        assert not df.duplicated(KEY).any()
        df.to_parquet(WORK / f"{file}.parquet", index=False)
        print(file, len(df), df.symbol.nunique(), flush=True)


def actions(conn):
    symbols = universe()
    q = text("""SELECT DISTINCT provider,symbol,action_type,effective_date AS date,value_num,related_symbol
        FROM corporate_action_source_events WHERE effective_date BETWEEN :start AND :end
        AND action_type NOT LIKE '%dividend%' AND symbol IN :symbols""").bindparams(bindparam("symbols", expanding=True))
    df = pd.read_sql(q, conn, params=dict(start=START, end=END, symbols=symbols), parse_dates=["date"])
    df.to_csv(WORK / "actions.csv", index=False)
    print(df.to_string(index=False), flush=True)


def mirrors(conn):
    from common.daily_bar_sources import select_daily_bars

    names = "SNEX MNST SFBS RUSHA EMBJ SITM ATRO SPGI REZI CLBK AVB TOELY DWAHY TKOMY KLAC NVDA SBS".split()
    sql = text("""SELECT d.symbol,d.date,d.data_source,d.data_adjustment,d.is_filled,
        d.open,d.close,d.high,d.low,d.volume,d.adj_close,b.data_source AS mirror_source,
        b.open_price,b.low_price,b.high_price,b.close_price,b.volume AS mirror_volume
        FROM stock_bars_daily d LEFT JOIN stock_bars b ON b.symbol=d.symbol
        AND b.timeframe='1D' AND b.timestamp=TIMESTAMP(d.date,'09:30:00')
        WHERE d.symbol IN :names AND d.date BETWEEN '2026-01-01' AND :end""")
    f = pd.read_sql(sql.bindparams(bindparam("names", expanding=True)), conn,
                    params=dict(names=names, end=END), parse_dates=["date"])
    x = select_daily_bars(f)
    assert not x.duplicated(KEY).any()
    x.to_parquet(WORK / "mirrors.parquet", index=False)
    print(len(x), x.open_price.count(), (x.open - x.open_price).abs().gt(.00001).sum())


if __name__ == "__main__":
    from database.connection import get_sqlalchemy_engine

    WORK.mkdir(exist_ok=True, parents=True)
    if "extract" in sys.argv:
        extract()
    with get_sqlalchemy_engine(db_name="alpha_trade").connect() as connection:
        connection.execute(text("SET TRANSACTION READ ONLY"))
        if "mirrors" in sys.argv:
            mirrors(connection)
        if "actions" in sys.argv:
            actions(connection)
        if "context" in sys.argv:
            context(connection)
        if "warm" in sys.argv:
            intraday(connection, warm=True)
        if "intraday" in sys.argv:
            intraday(connection, next((int(a) for a in sys.argv[1:] if a in ("0", "1")), None))
