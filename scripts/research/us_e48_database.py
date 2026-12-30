"""Aggregate read-only diagnostics. Never retrieve account identifiers or order payloads."""

from pathlib import Path

import pandas as pd
from sqlalchemy import text

from database.connection import get_sqlalchemy_engine
from scripts.research.us_e48_identite import LIVE, js

DOC = Path("doc/backtesting/us_e48_identite_20261227")
QUERIES = {
    "order_symbols": """SELECT symbol,side,normalized_status,count(*) n,
sum(filled_qty>0) with_fill,min(submitted_at) first_time,max(submitted_at) last_time
FROM execution_broker_orders GROUP BY symbol,side,normalized_status ORDER BY symbol,side,normalized_status""",
    "sats": """SELECT symbol,instrument_id,year(date) yr,month(date) mo,
min(date) first_day,max(date) last_day,count(*) n,sum(is_filled=0 and volume>0) observed
FROM stock_bars_daily WHERE symbol in ('ECHO','SATS') AND date>='2026-06-01'
GROUP BY symbol,instrument_id,year(date),month(date) ORDER BY symbol,yr,mo""",
    "sats_orders": """SELECT count(*) n,sum(symbol='SATS') sats,sum(symbol='ECHO') echo FROM execution_broker_orders""",
    "metadata": """SELECT m.symbol,m.instrument_id,m.status,m.tradable,m.history_status,i.is_active,
i.listing_date,i.delisting_date,p.provider,p.valid_from,p.valid_to
FROM stock_metadata m JOIN instruments i ON i.instrument_id=m.instrument_id
LEFT JOIN instrument_provider_symbols p ON p.instrument_id=m.instrument_id
WHERE m.symbol IN ('AGNT','EXPI')""",
    "bars": """SELECT symbol,instrument_id,min(date) first_day,max(date) last_day,count(*) n,
sum(is_filled=0 AND volume>0) observed FROM stock_bars_daily
WHERE symbol IN ('EXPI','AGNT') GROUP BY symbol,instrument_id""",
    "orders": """SELECT 'requests' stage,count(*) n,min(created_at) first_time,max(created_at) last_time,
sum(symbol='AGNT') agnt,sum(symbol='EXPI') expi FROM execution_order_requests
UNION ALL SELECT 'broker',count(*),min(submitted_at),max(submitted_at),
sum(symbol='AGNT'),sum(symbol='EXPI') FROM execution_broker_orders""",
    "predictions": """SELECT prediction_date, count(*) scored,sum(symbol='AGNT') agnt,
sum(symbol='EXPI') expi,sum(symbol in ('EXPI','AGNT') and selected=1) selected_pair
FROM oracle_path_directional_predictions WHERE batch_id='model-factory-20261213163023-2320eb'
AND prediction_date BETWEEN '2026-12-18' AND '2026-12-24' GROUP BY prediction_date ORDER BY prediction_date""",
    "asset_collisions": """SELECT count(*) duplicate_ids,coalesce(sum(n),0) symbols FROM
(SELECT count(distinct symbol) n FROM stock_metadata WHERE id_alpaca IS NOT NULL AND id_alpaca<>''
GROUP BY id_alpaca HAVING count(distinct symbol)>1) s""",
    "aliases": """SELECT MIN(symbol) symbol_a, MAX(symbol) symbol_b, count(distinct symbol) n
FROM stock_metadata WHERE id_alpaca IS NOT NULL AND id_alpaca<>''
GROUP BY id_alpaca HAVING count(distinct symbol)>1 ORDER BY symbol_a""",
}


def compare_assets(con):
    local = pd.read_sql(text("SELECT symbol,id_alpaca,company_name FROM stock_metadata"), con).set_index(
        "symbol", verify_integrity=True
    )
    batch = js(LIVE / "protocol.json")
    rows = []
    for folder in Path("artifacts/q051_paper").glob("q051-*"):
        report = js(folder / "selection.json")
        if report["batch_id"] != batch["batch_id"]:
            continue
        assets = js(folder / "alpaca_assets.json")
        active = {r["symbol"]: r for r in assets}
        by_id = {r["id"]: r["symbol"] for r in assets if r.get("id")}
        for symbol in batch["universe"]:
            code = local.at[symbol, "id_alpaca"] if symbol in local.index else None
            row = active.get(symbol, {})
            state = (
                "missing_id" if not code else "absent" if not row else "match" if code == row.get("id") else "different"
            )
            rows.append(
                [
                    report["trade_date"],
                    symbol,
                    state,
                    by_id.get(code),
                    row.get("tradable"),
                    row.get("name"),
                    local.at[symbol, "company_name"] if symbol in local.index else None,
                ]
            )
    x = pd.DataFrame(
        rows, columns=["date", "symbol", "identity", "same_id_now", "tradable", "broker_name", "local_name"]
    )
    x.sort_values(["date", "symbol"]).to_csv(DOC / "db_assets.csv", index=False)
    print(x.groupby(["date", "identity"]).size().unstack())


def main():
    with get_sqlalchemy_engine().connect() as con:
        con.exec_driver_sql("START TRANSACTION READ ONLY")
        try:
            compare_assets(con)
            for name, sql in QUERIES.items():
                frame = pd.read_sql(text(sql), con)
                print(name, len(frame), flush=True)
                frame.to_csv(DOC / f"db_{name}.csv", index=False)
        finally:
            con.rollback()


if __name__ == "__main__":
    main()
