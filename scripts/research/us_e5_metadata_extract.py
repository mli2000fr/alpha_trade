"""Read-only retrieval of same-run contract metadata for the exact E5 missing legs."""
import json
from pathlib import Path
import pandas as pd
from sqlalchemy import text,bindparam
from database.connection import get_sqlalchemy_engine

OUT=Path("artifacts/research/us_e5_iv_spread/20261222-v1")
def main():
    triples=pd.read_parquet(OUT/"potential_triples.parquet")
    meta=pd.read_parquet(OUT/"metadata_qualified.parquet")
    legs=pd.concat([triples[["symbol",side,day,run]].rename(columns={side:"contract",day:"session",run:"run_id"})
                    for day,run in [("session","run_id"),("session_prev","run_id_prev"),("session_first","run_id_first")]
                    for side in ["call","put"]]).drop_duplicates()
    legs=legs.merge(meta,on=["contract","session"],how="left",validate="many_to_one")
    needed=legs[~legs.standard & legs.m_t.isna()]
    records=[]
    q=text("""select p.id,p.run_id,p.entity_key,p.payload_hash,p.payload_json,
              greatest(p.observed_at,p.available_at,r.finished_at) t
              from pit_raw_payloads p join pit_collection_runs r on p.run_id=r.run_id
              where p.run_id=:run and p.endpoint='/v2/options/contracts' and p.http_status=200
              and r.status in ('COMPLETED','COMPLETED_WITH_WARNINGS') and p.entity_key in :keys
              """).bindparams(bindparam("keys",expanding=True))
    with get_sqlalchemy_engine(db_name="alpha_trade").connect() as con:
        con.exec_driver_sql("START TRANSACTION READ ONLY")
        for run,g in needed.groupby("run_id"):
            keys=[f"{symbol}:contracts:page:{i}" for symbol in g.symbol.unique() for i in range(1,11)]
            desired=set(g.contract)
            for block in pd.read_sql_query(q,con,params=dict(run=run,keys=keys),chunksize=20):
                for row in block.itertuples():
                    for item in json.loads(row.payload_json).get("option_contracts",[]):
                        if item.get("symbol") not in desired:
                            continue
                        records.append(dict(contract=item.get("symbol"),symbol=item.get("underlying_symbol"),
                            root=item.get("root_symbol"),expiry=item.get("expiration_date"),strike=item.get("strike_price"),
                            side=item.get("type"),style=item.get("style"),multiplier=item.get("multiplier"),
                            size=item.get("size"),deliverables=json.dumps(item.get("deliverables") or []),
                            contract_status=item.get("status"),run_id=run,t=row.t,payload_hash=row.payload_hash,id=row.id))
        con.rollback()
    result=pd.DataFrame(records)
    result.to_parquet(OUT/"metadata_raw_recovered.parquet",index=False)
    print("requested legs",len(needed),"recovered rows",len(result),flush=True)

if __name__=="__main__":
    main()
