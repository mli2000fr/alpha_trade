"""Read-only E5 extraction, using the existing archived LONG universe."""
from pathlib import Path
import pandas as pd
from sqlalchemy import text,bindparam
from database.connection import get_sqlalchemy_engine

OUT=Path("artifacts/research/us_e5_iv_spread/20261222-v1")
AUDIT=Path("artifacts/research/us_batch_long_20261220")
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    symbols=sorted(pd.read_parquet(AUDIT/"bars.parquet",columns=["symbol"]).symbol.unique())
    with get_sqlalchemy_engine(db_name="alpha_trade").connect() as con:
        con.exec_driver_sql("START TRANSACTION READ ONLY")
        query=text("""select s.id,s.underlying_symbol symbol,s.contract_symbol contract,s.expiration_date expiry,
                    s.strike,s.option_type side,s.observed_at observed,greatest(s.observed_at,s.available_at,r.finished_at) t,
                    s.provider_timestamp quote,s.bid,s.ask,s.implied_volatility iv,s.run_id,r.status
                    from stock_option_snapshots s join pit_collection_runs r on s.run_id=r.run_id
                    where s.provider='alpaca' and s.feed='indicative' and r.batch_name='oracle_options_indicative_snapshot'
                    and r.status in ('COMPLETED','COMPLETED_WITH_WARNINGS') and r.finished_at is not null
                    and s.observed_at>='2026-09-10' and s.observed_at<'2026-12-04'
                    and datediff(s.expiration_date,s.observed_at) between 6 and 26 and s.underlying_symbol in :symbols
                    """).bindparams(bindparam("symbols",expanding=True))
        snaps=pd.read_sql_query(query,con,params={"symbols":symbols})
        snaps.to_parquet(OUT/"snapshots.parquet",index=False)
        print("snapshots",len(snaps),flush=True)
        query=text("""select m.id,m.contract_symbol contract,m.underlying_symbol symbol,m.root_symbol root,
                    m.expiration_date expiry,m.strike,m.option_type side,m.exercise_style style,
                    m.multiplier,m.contract_size size,m.deliverables_json deliverables,m.status contract_status,
                    greatest(m.observed_at,m.available_at,r.finished_at) t,m.run_id
                    from stock_option_contract_versions m join pit_collection_runs r on m.run_id=r.run_id
                    where m.provider='alpaca' and r.status in ('COMPLETED','COMPLETED_WITH_WARNINGS')
                    and r.finished_at is not null and m.observed_at<'2026-12-04' and m.underlying_symbol in :symbols
                    """).bindparams(bindparam("symbols",expanding=True))
        meta=pd.read_sql_query(query,con,params={"symbols":symbols})
        meta.to_parquet(OUT/"metadata_versions.parquet",index=False)
        print("metadata",len(meta),flush=True)
        adj=pd.read_sql_query("""select old_option_root old_root,new_option_root new_root,effective_at effective,
                    published_at published,greatest(observed_at,available_at,r.finished_at) t,a.run_id
                    from option_contract_adjustments a join pit_collection_runs r on a.run_id=r.run_id
                    where r.status in ('COMPLETED','COMPLETED_WITH_WARNINGS') and r.finished_at is not null
                    and a.observed_at<'2026-12-04'""",con)
        adj.to_parquet(OUT/"adjustments.parquet",index=False)
        print("adjustments",len(adj),flush=True)
        query=text("""select p.id,p.run_id,p.endpoint,p.observed_at observed,greatest(p.available_at,p.observed_at,r.finished_at) t,
                      p.payload_json from pit_raw_payloads p join pit_collection_runs r on p.run_id=r.run_id
                      where p.batch_name='oracle_options_indicative_snapshot' and r.status in ('COMPLETED','COMPLETED_WITH_WARNINGS')
                      and p.observed_at>='2026-09-10' and p.observed_at<'2026-12-04'
                      and p.endpoint in ('/v2/stocks/snapshots','/v2/stocks/bars?feed=sip&timeframe=1Min')
                      and p.http_status=200 and r.finished_at is not null""")
        import json
        from service.forward_pit.batch import _underlying_price
        spot=[]
        for chunk in pd.read_sql_query(query,con,chunksize=100):
            for row in chunk.itertuples():
                for symbol,item in json.loads(row.payload_json).items():
                    if symbol not in symbols or not isinstance(item,dict):
                        continue
                    # Use the regular-close reference for legacy stock snapshots.
                    if row.endpoint=="/v2/stocks/snapshots":
                        block=item.get("dailyBar") or {}
                        price=block.get("c")
                        timestamp=block.get("t")
                    else:
                        block=item.get("latestTrade") or item.get("minuteBar") or {}
                        price=_underlying_price(item)
                        timestamp=block.get("t")
                    if price is not None and timestamp:
                        spot.append(dict(symbol=symbol,spot=float(price),price_ts=timestamp,run_id=row.run_id,
                                         t=row.t,observed=row.observed,endpoint=row.endpoint,id=row.id))
        pd.DataFrame(spot).to_parquet(OUT/"spots.parquet",index=False)
        print("spots",len(spot),flush=True)
        con.rollback()


if __name__ == '__main__':
    main()
