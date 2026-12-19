"""Read-only SPY data inventory/cache for the isolated B hedge study."""
import json
import os
from pathlib import Path
import pandas as pd
from sqlalchemy import text
from scripts.research.us_concentrated_historical_tapes import atomic_json

ROOT=Path('artifacts/research/us_b_spy_hedge/20261210-v1')


def main():
    os.environ.pop('SSLKEYLOGFILE',None);ROOT.mkdir(parents=True,exist_ok=True)
    from database.connection import get_sqlalchemy_engine
    engine=get_sqlalchemy_engine()
    with engine.connect() as conn:
        info={}
        for table in ['stock_bars_intraday','corporate_actions_events']:
            info[table]=[dict(r) for r in conn.execute(text('SELECT column_name,data_type FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name=:t'),dict(t=table)).mappings()]
        info['intraday_summary']=[dict(r) for r in conn.execute(text("SELECT provider,data_source,interval_code,COUNT(*) n,MIN(bar_timestamp) first_bar,MAX(bar_timestamp) last_bar FROM stock_bars_intraday WHERE symbol='SPY' GROUP BY provider,data_source,interval_code")).mappings()]
        info['actions']=[dict(r) for r in conn.execute(text("SELECT symbol,ca_type,ex_date,payable_date,amount_per_share,currency FROM corporate_actions_events WHERE symbol='SPY' AND ex_date BETWEEN '2021-01-01' AND '2026-10-01' ORDER BY ex_date")).mappings()]
    atomic_json(ROOT/'sql-inventory.json',info)
    print(json.dumps(info,default=str),flush=True)


if __name__=='__main__':main()
