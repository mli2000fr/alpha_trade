"""Finalize recovered prices without asking for post-delisting holding prices.

THR's only near-delisting signal is May29 -> June1 entry. Official June1 8-K
confirms suspension BEFORE the open. Keep that signal: native Winner rejects
the unavailable opening. Do not remove it or replace it with another rank.
Any potential pre-suspension holding crossing the merger remains fatal.
"""
from datetime import datetime,UTC
from pathlib import Path
import json

import pandas as pd

from scripts.research import us_b_dec04_retrospective_20261208 as study

SOURCE='https://www.sec.gov/Archives/edgar/data/1489096/000110465926068666/tm2616040d1_8k.htm'
HALT=pd.Timestamp('2026-06-01')


def required_prices(signals,calendar):
    needed=set();no_entry=[]
    for r in signals.itertuples():
        pos=calendar.get_loc(pd.Timestamp(r.trade_date));window=pd.DatetimeIndex(calendar[pos+1:pos+12])
        if not len(window):continue
        if r.symbol=='THR':
            if window[0]>=HALT:
                no_entry.append(dict(symbol=r.symbol,signal_date=str(pd.Timestamp(r.trade_date).date()),
                    entry_date=str(window[0].date()),reason='CONFIRMED_SUSPENSION_BEFORE_ENTRY_OPEN',
                    signal_retained=True,no_refill=True))
                continue
            if (window>=HALT).any():
                raise ValueError('Pre-suspension THR exposure requires qualified merger conversion')
        needed.update((r.symbol,pd.Timestamp(day)) for day in window)
    return needed,no_entry


def finalize_prices():
    from modelFactory.oracle_path.train import digest,atomic_json
    from modelFactory.oracle.build_labels import nyse_sessions
    from scripts.research.repair_us_b_model_refresh_prices_20261207 import append_missing
    root=study.ROOT;plan=study.read(root/'protocol.json');study.verify(plan);folder=root/'prices'
    with study.isolated():
        primary=pd.read_parquet(folder/'primary.parquet');signals=pd.read_parquet(root/'signals.parquet')
        calendar=nyse_sessions(pd.Timestamp(plan['signal_days'][0]).date(),pd.Timestamp(plan['end']).date())
        needed,no_entry=required_prices(signals,calendar)
        sources={str(folder/'primary.parquet'):digest(folder/'primary.parquet'),
                 str(root/'signals.parquet'):digest(root/'signals.parquet')}
        daily=primary.copy()
        for marker in sorted(folder.glob('symbol-*/qualified.seal.json')):
            file=marker.parent/'qualified.parquet'
            if digest(file)!=study.read(marker)['sha256']:raise ValueError('Recovered prices changed')
            sources[str(file)]=digest(file)
            daily,_=append_missing(daily,pd.read_parquet(file))
        invalid=daily.symbol.eq('THR')&daily.date.ge(HALT)
        daily.loc[invalid].to_csv(folder/'post-delisting-quarantine.csv',index=False)
        daily=daily.loc[~invalid].copy()
        residual=needed-set(zip(daily.symbol,pd.to_datetime(daily.date)))
        if residual:raise ValueError('Unresolved executable-position prices: '+str(sorted(residual)[:10]))
        daily.to_parquet(folder/'daily.parquet',index=False)
        pd.DataFrame(no_entry).to_csv(folder/'confirmed-nonexecutables.csv',index=False)
        evidence=dict(adapter_sha256=digest(__file__),source_url=SOURCE,event_date=str(HALT.date()),
            event='THR NYSE suspension before open after merger',signals_unchanged=True,
            post_delisting_rows_quarantined=int(invalid.sum()),nonexecutables=no_entry,inputs=sources,
            SQL_writes=0,production_changed=False,provider_calls_during_resume=0,
            caveat='The 8-K is retrospective evidence of exchange status, not a directional signal.')
        receipt=root/'resume-confirmed-delisting.json'
        if receipt.exists() and study.read(receipt)!=evidence:raise ValueError('Lifecycle recovery contract changed')
        atomic_json(receipt,evidence)
        atomic_json(folder/'seal.json',dict(sha256=digest(folder/'daily.parquet'),SQL_writes=0,
            signal_exclusions=0,confirmed_nonexecutables=len(no_entry),lifecycle_receipt_sha256=digest(receipt)))
        atomic_json(folder/'recovery-final.json',dict(status='COMPLETED',unresolved_executable_prices=0,
            signals_unchanged=True,confirmed_nonexecutables=len(no_entry)))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--allow-in-sample-lookahead',action='store_true')
    args=parser.parse_args()
    if not args.allow_in_sample_lookahead:raise ValueError('Explicit authorization required')
    try:
        finalize_prices()
        from scripts.research.resume_us_b_dec04_retrospective_20261208 import main
        main(['all','--allow-in-sample-lookahead'])
    except Exception as exc:
        from modelFactory.oracle_path.train import atomic_json
        failure=dict(status='FAILED',error_type=type(exc).__name__,error=str(exc),phase='confirmed_delisting_resume',
            observed_at=datetime.now(UTC).isoformat(),evaluation_mode=study.MODE)
        atomic_json(study.ROOT/'progress.json',failure);atomic_json(study.ROOT/'delisting-failure.json',failure)
        raise
