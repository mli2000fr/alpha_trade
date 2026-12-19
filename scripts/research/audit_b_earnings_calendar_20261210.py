"""Read-only inventory of historical earnings schedule knowledge, no credentials logged."""
from datetime import datetime,timezone
import json
import os
from pathlib import Path
from sqlalchemy import text

from scripts.research.us_concentrated_historical_tapes import atomic_json

ROOT=Path('artifacts/research/us_b_targeted_protection/20261210-v1')


def main():
    os.environ.pop('SSLKEYLOGFILE',None)
    ROOT.mkdir(parents=True,exist_ok=True)
    from database.connection import get_sqlalchemy_engine
    engine=get_sqlalchemy_engine();result=dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),SQL_writes=0)
    with engine.connect() as conn:
        conn.execute(text('SET TRANSACTION READ ONLY'));conn.commit()
        with conn.begin():
            names=conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name LIKE '%earnings%'")).scalars().all()
            result['tables']=names;result['inventory']={}
            for name in names:
                columns=conn.execute(text("SELECT column_name,data_type FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name=:name"),dict(name=name)).all()
                result['inventory'][name]=dict(columns=[dict(name=c,type=t) for c,t in columns])
            row=conn.execute(text('SELECT COUNT(*) n,MIN(earnings_date) first_event,MAX(earnings_date) last_event,MIN(last_updated) first_observed,MAX(last_updated) last_observed FROM stock_earnings_calendar')).mappings().one()
            result['calendar_summary']={k:str(v) if v is not None else None for k,v in row.items()}
            frame=conn.execute(text('SELECT YEAR(earnings_date) year,COUNT(*) n,MIN(last_updated) earliest_current_version,SUM(last_updated < earnings_date) versions_observed_before_event FROM stock_earnings_calendar WHERE earnings_date BETWEEN :a AND :b GROUP BY YEAR(earnings_date)'),dict(a='2021-01-01',b='2026-10-01')).mappings().all()
            result['years']=[{k:str(v) if v is not None else None for k,v in r.items()} for r in frame]
    # Inventory is a qualification gate, never a proxy for an old forecast.
    result['status']='REQUIRES_SNAPSHOT_REVIEW'
    atomic_json(ROOT/'earnings-calendar-audit.json',result)
    print(json.dumps(result,ensure_ascii=False,default=str),flush=True)


if __name__=='__main__':main()
