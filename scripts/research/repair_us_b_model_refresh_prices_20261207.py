"""Versioned price repair for refresh comparison; original study stays sealed.

Two missing OTC ADR daily histories, fetched separately SIP then Yahoo, are
used only when existing daily prices are absent. No entry is removed because
of future data availability. No new HTTP calls, SQL writes or broker calls.
"""
from contextlib import ExitStack
from copy import deepcopy
from dataclasses import replace
from datetime import datetime,UTC
import json
import logging
import os
from pathlib import Path
import shutil
import time
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_b_model_refresh_20261207 as study
from scripts.research.resume_us_b_model_refresh_20261207 import simulation_config

ORIGINAL=study.ROOT
ROOT=ORIGINAL/'price-repair-v2'
SYMBOLS=('TKOMY','LNVGY')


def yahoo_frame(payload,symbol):
    result=payload['chart']['result'][0];meta=result['meta']
    if (meta.get('symbol')!=symbol or meta.get('currency')!='USD'
            or meta.get('instrumentType')!='EQUITY'
            or meta.get('exchangeTimezoneName')!='America/New_York'
            or result.get('events',{}).get('splits')):
        raise ValueError('Yahoo identity, currency, timezone or split history unqualified')
    frame=pd.DataFrame(result['indicators']['quote'][0])
    frame['date']=pd.to_datetime(result['timestamp'],unit='s',utc=True).tz_convert('America/New_York').tz_localize(None).normalize()
    frame['symbol']=symbol
    numbers=frame[['open','high','low','close','volume']].apply(pd.to_numeric,errors='coerce')
    valid=(np.isfinite(numbers).all(axis=1)&numbers[['open','high','low','close']].gt(0).all(axis=1)
        &numbers.volume.ge(0)&numbers.high.ge(numbers[['open','close','low']].max(axis=1))
        &numbers.low.le(numbers[['open','close','high']].min(axis=1)))
    if frame.date.duplicated().any():raise ValueError('Duplicate Yahoo daily dates')
    frame=frame.loc[valid].copy()
    frame['data_source']='yahoo_chart_research';frame['data_adjustment']='split';frame['is_filled']=0
    return frame


def append_missing(original,recovered):
    if original.duplicated(['date','symbol']).any() or recovered.duplicated(['date','symbol']).any():
        raise ValueError('Duplicate price keys in repair')
    prior=pd.MultiIndex.from_frame(original[['date','symbol']])
    new=recovered.loc[~pd.MultiIndex.from_frame(recovered[['date','symbol']]).isin(prior)].copy()
    return pd.concat([original,new],ignore_index=True).sort_values(['date','symbol']).reset_index(drop=True),new


def verify_overlap(original,recovered,symbol):
    a=original.loc[original.symbol.eq(symbol)]
    b=recovered.loc[recovered.symbol.eq(symbol)]
    joined=a.merge(b,on=['date','symbol'],suffixes=('_db','_recovered'),validate='one_to_one')
    if len(joined)<2:raise ValueError('Two historical overlap sessions required for '+symbol)
    for col in ['open','high','low','close']:
        if not np.allclose(joined[col+'_db'],joined[col+'_recovered'],rtol=.001,atol=.005):
            raise ValueError('Historical price scale mismatch for '+symbol)
    return dict(symbol=symbol,sessions=len(joined),currency='USD',OHLC_overlap='PASS',
        from_date=str(joined.date.min().date()),through_date=str(joined.date.max().date()))


def main():
    from database.connection import get_sqlalchemy_engine
    from modelFactory.oracle_path.train import atomic_json,digest
    import backtesting.winner_data as data
    from backtesting.isolation import ReadOnlyReplay
    from common import q051_paper
    import requests
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(name)s %(message)s')
    ROOT.mkdir(exist_ok=True)
    original_plan=study.read(ORIGINAL/'plan.json');study.verify(original_plan)
    raw_files=[ORIGINAL/(s.lower()+'-price-probe')/'yahoo.json' for s in SYMBOLS]
    all_files=[Path(__file__),Path(simulation_config.__code__.co_filename),ORIGINAL/'plan.json',*raw_files]
    for case in ['BASE','REFRESH']:
        all_files.extend(ORIGINAL/'comparison'/case/n for n in ['oracle.parquet','directional.parquet','prediction.json'])
    evidence=dict(original_plan_sha256=digest(ORIGINAL/'plan.json'),
        files={str(p.resolve()):digest(p) for p in all_files},
        recovery_request_count=4,providers=['alpaca_sip: empty for both symbols','yahoo: historical daily OHLCV'],
        SQL_writes=0,production_changed=False,entry_exclusions=0,reprioritization=False,
        reason='Missing daily held-position price after EODHD collection stopped; real Yahoo prices fill absent keys only')
    marker=ROOT/'repair-contract.json'
    if marker.exists() and study.read(marker)!=evidence:raise ValueError('Price repair inputs changed')
    atomic_json(marker,evidence)
    recovered=pd.concat([yahoo_frame(study.read(p),s) for s,p in zip(SYMBOLS,raw_files)],ignore_index=True)
    factory=q051_paper.execution_config;original_daily=data.daily_bars
    os.environ.pop('SSLKEYLOGFILE',None)
    def replay_config(*a,**kw):return simulation_config(replace(factory(*a,**kw),dry_run=True))
    def no_http(*a,**kw):raise RuntimeError('No HTTP during repaired comparison')
    with ReadOnlyReplay(ROOT).install(),patch.object(requests.Session,'request',no_http):
        engine=get_sqlalchemy_engine(db_name='alpha_trade')
        with engine.connect() as c:
            historical=original_daily(c,list(SYMBOLS),'2026-10-15','2026-12-04')
        checks=[verify_overlap(historical,recovered,s) for s in SYMBOLS]
        atomic_json(ROOT/'overlap-validation.json',dict(status='PASS',checks=checks))
        for case in ['BASE','REFRESH']:
            folder=ROOT/'comparison'/case;folder.mkdir(parents=True,exist_ok=True)
            for name in ['oracle.parquet','directional.parquet','prediction.json']:
                source=ORIGINAL/'comparison'/case/name;destination=folder/name
                if destination.exists():
                    if digest(source)!=digest(destination):raise ValueError('Prediction copy changed')
                else:shutil.copyfile(source,destination)
        def daily(*args,**kw):
            before=original_daily(*args,**kw)
            combined,added=append_missing(before,recovered)
            added.to_csv(ROOT/'recovered-daily-prices.csv',index=False)
            return combined
        local_plan=deepcopy(original_plan)
        # Absolute path keeps the exact trained candidate; outputs go to v2.
        local_plan['models']['validation']=str(ORIGINAL/'models'/original_plan['models']['validation'])
        atomic_json(ORIGINAL/'progress.json',dict(status='RUNNING',phase='comparison_price_repair',
            comparison_path=str(ROOT),current_training='INDEPENDENT',updated_at=datetime.now(UTC).isoformat()))
        with patch.object(study,'ROOT',ROOT),patch.object(data,'daily_bars',daily),\
                patch.object(q051_paper,'execution_config',replay_config):
            study.compare(local_plan)
        report=study.read(ROOT/'comparison.json')
        old=study.read(ORIGINAL/'comparison/BASE/report.json');new=report['results']['BASE']
        for field in ['final_equity','return_pct','max_drawdown_pct','win_pct','closed_lot_trades']:
            if not np.isclose(old[field],new[field],rtol=0,atol=1e-8):
                raise ValueError('Baseline economics changed unexpectedly: '+field)
        report.update(price_repair_contract_sha256=digest(marker),baseline_identity='PASS',
            recovery_request_count=4,additional_provider_calls_in_replay=0,
            daily_prices_repaired=['TKOMY','LNVGY'])
        atomic_json(ROOT/'comparison.json',report)
        atomic_json(ORIGINAL/'comparison-price-repaired.json',report)
    deadline=time.monotonic()+6*3600
    while True:
        success=ORIGINAL/'current-validation.json'
        model_progress=ORIGINAL/'models'/original_plan['models']['current']/'oracle_path/progress.json'
        if success.exists() and study.read(success).get('status')=='PASS':break
        if model_progress.exists() and study.read(model_progress).get('status')=='FAILED':
            raise RuntimeError('Current model training failed; inspect current-independent.stderr.log')
        if time.monotonic()>deadline:raise RuntimeError('Current model training monitoring deadline exceeded')
        atomic_json(ORIGINAL/'progress.json',dict(status='RUNNING',phase='current',comparison='COMPLETED_EXPLORATORY',
            comparison_path=str(ROOT/'comparison.json'),updated_at=datetime.now(UTC).isoformat()))
        time.sleep(10)
    study.verify(original_plan)
    atomic_json(ORIGINAL/'progress.json',dict(status='COMPLETED_EXPLORATORY',automatic_promotion=False,
        comparison_path=str(ROOT/'comparison.json'),current_validation=str(success),updated_at=datetime.now(UTC).isoformat()))


if __name__=='__main__':
    try:main()
    except Exception as exc:
        from modelFactory.oracle_path.train import atomic_json
        failure=dict(status='FAILED',error=str(exc),phase='price_repair_v2',observed_at=datetime.now(UTC).isoformat())
        atomic_json(ROOT/'failure.json',failure);atomic_json(ORIGINAL/'progress.json',failure)
        raise
