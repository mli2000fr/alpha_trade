"""Bounded read-only US data freshness inventory for the strategy review."""
from datetime import datetime,UTC
import json
import os
from pathlib import Path
from sqlalchemy import text


def main():
    os.environ.pop('SSLKEYLOGFILE',None)
    from database.connection import get_sqlalchemy_engine
    engine=get_sqlalchemy_engine()
    if engine.url.database!='alpha_trade':raise ValueError('US database required')
    queries={
        'news_latest': 'SELECT MAX(published_at_utc) latest_publication FROM news_raw',
        'ticker_sentiment_latest':'SELECT trade_date,COUNT(*) symbols,SUM(news_count_1d>0) symbols_with_news FROM ticker_daily_sentiment_features WHERE trade_date>="2026-10-01" GROUP BY trade_date ORDER BY trade_date DESC LIMIT 8',
        'checkpoint_status':'SELECT source_name,status,COUNT(*) symbols,MAX(news_ingested_at) latest_ingestion,MAX(features_aggregated_at) latest_aggregation,MAX(watermark_published_at_utc) latest_publication FROM news_ingestion_checkpoint GROUP BY source_name,status',
        'recent_pit_news':'SELECT batch_name,status,started_at,finished_at FROM pit_collection_runs WHERE batch_name IN ("eodhd_news_ingestion_sync","us_pipeline") ORDER BY started_at DESC LIMIT 6',
    }
    output=dict(observed_at=datetime.now(UTC).isoformat(),SQL_writes=0,broker_requests=0,queries={})
    with engine.connect() as conn:
        for key,query in queries.items():
            try:output['queries'][key]=[dict(r) for r in conn.execute(text(query)).mappings()]
            except Exception as exc:output['queries'][key]={'error_type':type(exc).__name__}
    folder=Path('artifacts/research/us_pipeline_deep_audit/20261212-v1');folder.mkdir(exist_ok=True,parents=True)
    (folder/'freshness.json').write_text(json.dumps(output,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print(json.dumps(output,ensure_ascii=False,default=str),flush=True)


if __name__=='__main__':main()
