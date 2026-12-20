"""Audit US, extraction seule. Lancer à la racine avec python -m scripts.research.us_batch_long_20261220_extract."""
from pathlib import Path
import sys
import pandas as pd
from database.connection import get_sqlalchemy_engine

CACHE = Path("artifacts/research/us_batch_long_20261220")
queries = {
    "sector": """select symbol,snapshot_date d,sector,provider,greatest(available_at,observed_at) t,run_id
        from security_master_snapshots where sector is not null""",
    "runs": """select run_id,batch_name,status,started_at,finished_at,requested_count,persisted_count,failed_count,warning_count
        from pit_collection_runs where started_at<'2026-12-21' and batch_name not like 'us_pipeline%%'""",
    "bars": """select symbol, trade_date d, greatest(available_at,observed_at) t, open o, high h, low l, close c, volume v, run_id
        from stock_bars_daily_versions where provider='business_quant' and adjustment_mode='raw'""",
    "events": """select symbol,action_type kind,effective_date d,greatest(available_at,observed_at) t,run_id
        from corporate_action_source_events where effective_date>='2026-09-01'""",
    "macro": """select metric_key k,period_end d,value_num val,greatest(available_at,observed_at) t,run_id
        from macro_public_observation_versions""",
    "sec": """select symbol,form_type kind,filing_date d,greatest(available_at,observed_at) t,run_id
        from sec_filing_raw where filing_date>='2026-09-01' and symbol is not null""",
    "cap": """select symbol,observation_date d, greatest(computed_at,available_date) t,market_cap cap,source,run_id
        from stock_market_cap_daily where observation_date>='2026-09-01'""",
    "fund": """select symbol,trade_date d,greatest(fetched_at,available_date) t,source,roe,revenue_growth_yoy growth,net_margin,pe_ratio,form,fiscal_period_end
        from stock_fundamentals_daily where fetched_at>='2026-09-01' and source in ('Finnhub','SEC_EDGAR')""",
    "borrow": """select symbol,greatest(available_at,observed_at) t,shortable,easy_to_borrow easy,tradable,run_id
        from stock_borrow_status_snapshots""",
    "snap": """select underlying_symbol symbol,date(timestampadd(hour,if(observed_at<'2026-11-01 06:00:00',-4,-5),observed_at)) d,run_id,max(greatest(available_at,observed_at)) t,
        sum(if(option_type='CALL',open_interest,null)) co,sum(if(option_type='PUT',open_interest,null)) po,
        avg(if(option_type='CALL',implied_volatility,null)) ci,avg(if(option_type='PUT',implied_volatility,null)) pi,
        avg(if(ask>=bid and bid>0,2*(ask-bid)/(ask+bid),null)) spread,count(*) n
        from stock_option_snapshots where observed_at>='2026-09-01' and observed_at<'2026-12-21'
        and datediff(expiration_date,date(timestampadd(hour,if(observed_at<'2026-11-01 06:00:00',-4,-5),observed_at))) between 3 and 25
        group by 1,2,3""",
    "opt": """select underlying_symbol symbol,date(bar_timestamp) d,run_id,max(greatest(observed_at,available_at)) t,
        sum(if(upper(option_type)='CALL',volume,null)) cv,sum(if(upper(option_type)='PUT',volume,null)) pv,count(*) n
        from stock_option_bars_delayed where timeframe='30Min' and datediff(expiration_date,bar_timestamp) between 3 and 25
        and bar_timestamp>='2026-09-01' group by 1,2,3""",
    "cons": """select symbol,snapshot_date d,run_id,greatest(observed_at,available_at,ingestion_at) t,fiscal_period_end period,
        eps_avg,eps_current,eps_30d_ago,eps_analyst_count en,revisions_up_30d up30,revisions_down_30d dn30,
        revenue_avg rev,revenue_analyst_count rn,eps_low,eps_high,revenue_low rl,revenue_high rh
        from stock_analyst_consensus_eodhd_history where horizon_raw='0q' and abs(datediff(fiscal_period_end,snapshot_date))<=100""",
    "opening": """select symbol,date(bar_timestamp) d,run_id,max(greatest(observed_at,available_at)) t,
        max(if(minute(bar_timestamp)=30 and hour(bar_timestamp)=if(bar_timestamp<'2026-11-01',13,14),open,null)) a,
        max(if(minute(bar_timestamp)=44,close,null)) b,max(if(minute(bar_timestamp)=29,close,null)) z,
        sum(minute_volume) vol,count(*) n,count(distinct bar_timestamp) nu from stock_opening_window_bar_versions
        where session_name='OPEN' and feed='sip' and adjustment_mode='raw' and bar_timestamp>='2026-09-01'
        and time(bar_timestamp)>=if(bar_timestamp<'2026-11-01','13:30:00','14:30:00')
        and time(bar_timestamp)<if(bar_timestamp<'2026-11-01','14:30:00','15:30:00') group by 1,2,3""",
}
if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True, parents=True)
    with get_sqlalchemy_engine(db_name="alpha_trade").connect() as con:
        con.exec_driver_sql("START TRANSACTION READ ONLY")
        for key in sys.argv[1:] or queries:
            print(key,flush=True)
            data = pd.read_sql_query(queries[key],con)
            data.to_parquet(CACHE / (key+".parquet"),index=False)
            print(len(data),flush=True)
        con.rollback()
