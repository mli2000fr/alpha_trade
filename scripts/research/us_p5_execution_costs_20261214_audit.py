"""Read-only coverage and post-period validation. No access to broker credentials or order submission."""
from pathlib import Path
import pandas as pd
from database.connection import get_sqlalchemy_engine
from sqlalchemy import text, bindparam
from scripts.research import us_p4_signal_decay_20261214 as p4

OUT = Path('artifacts/research/us_p5_execution_costs/20261214-v1')


def collect():
    OUT.mkdir(parents=True, exist_ok=True)
    symbols = sorted(set(p4.read('original').symbol) | set(p4.read('ranked').symbol))
    engine = get_sqlalchemy_engine(db_name='alpha_trade')
    with engine.connect() as c:
        c.exec_driver_sql('START TRANSACTION READ ONLY')

        def read(sql):
            return pd.read_sql(text(sql).bindparams(bindparam('names', expanding=True)), c,
                               params={'names': symbols})

        report = read("""SELECT year(quote_date) AS yr, count(*) AS total,
                   sum(ask_price>bid_price AND bid_price>0) as paired,
                   sum(quality_status='VALID_RTH' AND feed='sip') AS qualified
                   FROM stock_quote_snapshots WHERE symbol IN :names
                   AND quote_date BETWEEN '2021-01-04' AND '2026-10-01' GROUP BY 1""")
        report.astype(float).fillna(0).astype(int).to_csv(OUT/'historical-coverage.csv', index=False)
        q = read("""SELECT symbol,quote_date AS date,quote_timestamp AS stamp,
                    bid_price AS bid,ask_price AS ask FROM stock_quote_snapshots
                    WHERE symbol IN :names AND provider='alpaca' AND feed='sip'
                    AND quality_status='VALID_RTH' AND ask_price>bid_price AND bid_price>0
                    AND quote_date BETWEEN '2026-10-02' AND '2026-12-11'""")
        bar = read("""SELECT symbol,date,open,close,volume FROM stock_bars_daily
                  WHERE symbol IN :names AND date BETWEEN '2026-08-03' AND '2026-12-11'
                  AND data_source='alpaca_sip' AND data_adjustment='split' AND COALESCE(is_filled,0)=0""")
        assert not bar.duplicated(['symbol','date']).any()
        assert not q.duplicated(['symbol','date']).any()
        bar.to_parquet(OUT/'post-bars.parquet',index=False)
        q.to_parquet(OUT/'post-quotes.parquet',index=False)
        print(len(symbols),len(q),q.symbol.nunique(),len(bar),bar.symbol.nunique(),report.to_string(index=False))
        c.rollback()


if __name__ == '__main__':
    collect()
