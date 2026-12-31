"""Read the October extension and September overlap from local historical bars once."""

import pandas as pd
from sqlalchemy import bindparam, text

from database.connection import get_sqlalchemy_engine
from scripts.research.us_e122_retours import OUT, SCORES


def main():
    target = OUT / "sip.parquet"
    if target.exists():
        return
    names = pd.read_parquet(
        SCORES, columns=["symbol"], filters=[("date", ">=", pd.Timestamp("2026-09-01"))]
    ).symbol.unique()
    query = text("""
        SELECT date,symbol,open,high,low,close,adj_close,volume,is_filled,instrument_id,data_source,data_adjustment
        FROM stock_bars_daily
        WHERE data_source='alpaca_sip' AND date BETWEEN '2026-09-01' AND '2026-11-02'
          AND symbol IN :symbols ORDER BY symbol,date
    """).bindparams(bindparam("symbols", expanding=True))
    with get_sqlalchemy_engine(db_name="alpha_trade").connect() as conn:
        x = pd.read_sql(query, conn, params={"symbols": list(names)}, parse_dates=["date"])
    assert not x.duplicated(["symbol", "date"]).any() and len(x) > 0
    OUT.mkdir(exist_ok=True, parents=True)
    x.to_parquet(target, index=False)
    print(x.groupby("data_adjustment").date.agg(["min", "max", "size"]))


if __name__ == "__main__":
    main()
