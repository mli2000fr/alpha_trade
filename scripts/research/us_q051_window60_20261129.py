"""Q051 classic TOP10: newly fitted J-60..J LONG and optional pooled SL heads.

Same frozen annual Oracle population, SL5/open11, capital and native engine.
Research-owned outputs only; provider/broker calls forbidden, SQL reads only
when freezing prices for newly selected symbol/session pairs.
"""
import argparse
from copy import deepcopy
from dataclasses import asdict
from datetime import datetime,timezone
from functools import lru_cache
from pathlib import Path
import gc
import hashlib
import json
import logging
import os
import shutil
import subprocess
import sys
import time
from unittest.mock import patch

import numpy as np
import pandas as pd
import requests

from modelFactory.oracle_path import window60 as window
from scripts.research import us_q051_classic_top10_20261115 as classic
from scripts.research import us_q051_decline_rebound_20261126 as witness
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

ROOT=Path('artifacts/research/us_q051_window60/20261129-v2')
ANTI_CONTRACT=window.WindowContract(indicator_mode='anti44')
CASES={'LONG60':'Q051 TOP10 — LONG fenêtre J-60..J',
       'LONG60_ANTI60':'Q051 TOP10 — LONG et anti-SL fenêtre J-60..J'}


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def verify(files):
    for name,sha in files.items():
        if digest(name)!=sha:raise ValueError('Changed sealed source: '+name)


def no_http(*a,**kw):raise ValueError('Provider/broker HTTP forbidden in window60 research')


def prepare():
    from modelFactory.oracle_path.anti_sl import oof_pool
    if (ROOT/'protocol.json').exists():
        verify({k:v for k,v in read(ROOT/'protocol.json')['sources'].items() if k.endswith('.py')});return
    ROOT.mkdir(parents=True,exist_ok=True);(ROOT/'years').mkdir(exist_ok=True)
    base=read(classic.shared.ROOT/'protocol.json');old=read(classic.ROOT/'cases/TOP10/protocol.json')
    if read(classic.ROOT/'validation-independent.json')['status']!='PASS':raise ValueError('Invalid witness')
    cfg=witness.configuration()
    if json.loads(json.dumps(asdict(cfg),default=str))!=read(witness.ROOT/'protocol.json')['configuration']:
        raise ValueError('Native witness configuration changed')
    last=read(Path('artifacts/research/us_q051_b_early_sl/20261116-v1/protocol.json'))
    def benchmark_for(year):
        model=Path('artifacts/models')/base['annual_models'][str(year)]['batch_id']/'oracle_path'
        native=model/'directional/benchmark.parquet'
        # The 2025 legacy bundle did not archive this optional native file.
        # A dated, frozen SPY reconstruction already exists for that window.
        return native if native.is_file() else Path(last['models'][str(year)]['benchmark'])
    tasks=[];models={};sources={}
    for year in range(2021,2027):
        item=base['annual_models'][str(year)];model=Path('artifacts/models')/item['batch_id']/'oracle_path'
        p=read(model/'protocol.json');folder=ROOT/'years'/str(year);folder.mkdir(exist_ok=True)
        source=classic.shared.ROOT/'inputs/rankings'/f'{year}.parquet'
        if digest(source)!=base['selection_sources'][str(year)]['archive_sha256']:raise ValueError('Oracle archive changed')
        a=pd.read_parquet(source);a['date']=pd.to_datetime(a.date)
        keep=['date','symbol','proba_extreme','fold_start','lineage_fold_start','model_available_date',
              'target_name','target_horizon','model_sha256','feature_profile_sha256']
        oracle=a[keep].copy()
        if oracle.duplicated(['date','symbol']).any():raise ValueError('Duplicate Oracle scores')
        if oracle.groupby('date').size().min()<int(np.ceil(.93*len(p['universe']))):raise ValueError('Oracle coverage below witness contract')
        oracle.to_parquet(folder/'oracle.parquet',index=False)
        pool=oracle.sort_values(['date','proba_extreme','symbol'],ascending=[True,False,True]).groupby('date').head(179)
        pool.to_parquet(folder/'pool.parquet',index=False)
        historical=oof_pool(model,p);historical.to_parquet(folder/'oof-pool.parquet',index=False)
        sources[str(source)]=digest(source)
        benchmark=benchmark_for(year)
        for file in [model/'protocol.json',model/'feature_profile.json',benchmark]:
            sources[str(file)]=digest(file)
        for file in (model/'folds').glob('*/done.json'):sources[str(file)]=digest(file)
        models[str(year)]=dict(**item,root=str(model),seed=p['training_config']['reproducibility']['seed'],
            benchmark=str(benchmark),benchmark_native=(benchmark==model/'directional/benchmark.parquet'))
        if pd.Timestamp(item['training_end'])>=pd.Timestamp(year,1,1):raise ValueError('Future annual training')
        next_model=(Path('artifacts/models')/base['annual_models'][str(year+1)]['batch_id']/'oracle_path' if year<2026 else None)
        for file in sorted((model/'chunks').glob('*/bars.parquet')):
            number=file.parent.name
            future=(next_model/'chunks'/number/'bars.parquet' if next_model else Path(next(t for t in last['tasks'] if t['key']==f'{year}-{number}')['future'][0]))
            expected=read(file.parent/'done.json')['files']['bars.parquet']
            if digest(file)!=expected:raise ValueError('Changed frozen training candles')
            if not future.is_file():raise ValueError('Missing frozen test candles')
            for f in [file,future]:sources[str(f)]=digest(f)
            tasks.append(dict(key=f'{year}-{number}',year=year,source=str(file),future=str(future)))
        bench_future=(benchmark_for(year+1) if next_model else Path('artifacts/research/us_q051_global_rank_h10/20261115-v1'))
        if year==2026:
            from scripts.research.us_q051_global_rank_h10_20261115 import FEATURE_2026
            bench_future=FEATURE_2026/'directional/benchmark.parquet'
        models[str(year)]['benchmark_future']=str(bench_future);sources[str(bench_future)]=digest(bench_future)
        for f in folder.glob('*.parquet'):sources[str(f)]=digest(f)
    for f in [Path(__file__),Path(window.__file__),Path('modelFactory/oracle_path/directional.py'),
            Path('modelFactory/oracle_path/anti_sl.py'),Path('modelFactory/features.py'),
            Path('backtesting/winner_intraday.py'),Path('backtesting/winner_daily_entry.py'),
            classic.ROOT/'cases/TOP10/result/report.json',classic.ROOT/'cases/TOP10/result/equity-daily.csv']:
        sources[str(f)]=digest(f)
    plan=dict(start='2021-01-01',end='2026-10-01',initial_equity=4000.,annual_reset=False,
        reference=old['reference'],annual_models=base['annual_models'],models=models,tasks=tasks,sources=sources,
        window_contract=asdict(window.WindowContract()),window_sha256=window.contract_hash(),features=window.columns(),
        anti_window_contract=asdict(ANTI_CONTRACT),anti_window_sha256=window.contract_hash(ANTI_CONTRACT),anti_features=window.columns(ANTI_CONTRACT),
        estimator='LightGBM120/depth3/leaves7, native compact hyperparameters; Platt past-year calibration',
        long_target='Profitable native LONG SL5/open11 net8bp per leg',
        anti_target='Rounded SL5 hit during first session J+1, known J+2; own classic causal OOF pool',
        split='Fit before year-1 and mature labels before year-1; calibration previous year with labels mature before year',
        selection='Original TOP179 Oracle -> TOP10 new LONG, score>.50/AUCcal>=.50; optional annual anti risk>past calibration q90 veto, no refill',
        cases=CASES,configuration=asdict(cfg),provider_calls=0,broker_orders=0,SQL_writes=0,production_changes=False,
        strict_pit=False,new_holdout=False,created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json',plan);atomic_json(ROOT/'progress.json',dict(status='READY',training_jobs=len(tasks)))


def load_symbol_data(task,plan):
    item=plan['models'][str(task['year'])];end=pd.Timestamp(min(plan['end'],f"{task['year']}-12-31"))
    first=pd.read_parquet(task['source']);future=pd.read_parquet(task['future'])
    # Chunks must refer to exactly the same frozen symbol identities.
    names=set(first.symbol)
    extra=future[future.symbol.isin(names)&future.date.gt(item['training_end'])&future.date.le(end)]
    from common.daily_bar_sources import select_daily_bars
    bars=select_daily_bars(pd.concat([first,extra],ignore_index=True)).sort_values(['symbol','date'])
    if bars.duplicated(['symbol','date']).any():raise ValueError('Duplicate source candle')
    bench=pd.read_parquet(item['benchmark']);more=pd.read_parquet(item['benchmark_future'])
    extra=more[more.date.gt(bench.date.max())&more.date.le(end)]
    if not extra.empty:bench=pd.concat([bench,extra],ignore_index=True)
    return bars,bench,end


def worker(key):
    import joblib
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.oracle_path import directional as d,anti_sl
    from modelFactory.oracle.security_continuity import load_security_discontinuities
    from common.config_loader import replay_market_registry
    plan=read(ROOT/'protocol.json');task=next(t for t in plan['tasks'] if t['key']==key)
    out=ROOT/'jobs'/key;out.mkdir(parents=True,exist_ok=True)
    if (out/'done.json').exists():verify(read(out/'done.json')['files']);return
    verify({k:v for k,v in plan['sources'].items() if k.endswith('.py') or k in (task['source'],task['future'])})
    year=task['year'];item=plan['models'][str(year)];bars,bench,end=load_symbol_data(task,plan)
    pool=pd.read_parquet(ROOT/'years'/str(year)/'pool.parquet')
    oof=pd.read_parquet(ROOT/'years'/str(year)/'oof-pool.parquet')
    heads=[];head_x=[];serve=[];serve_x=[];prob=[];records=[];skipped=[];long_windows=[]
    with replay_market_registry(classic.shared.restore_registry(classic.shared.ROOT)),patch.object(requests.Session,'request',no_http):
        calendar=nyse_sessions(pd.Timestamp(item['training_start']).date(),end.date());registry=load_security_discontinuities()
        for n,(symbol,g) in enumerate(bars.groupby('symbol')):
            atomic_json(out/'progress.json',dict(status='TRAINING_WINDOW60',symbol=symbol,completed=n,total=bars.symbol.nunique()))
            f=d.panels(g,bench,calendar,feature_mode='compact')
            meta,x=window.windows(g,f,calendar)
            if meta.empty:continue
            meta['_row']=np.arange(len(meta))
            long=meta.merge(d.labels(g,calendar,d.Settings(horizon_sessions=10),registry.get(symbol,())),on='date',how='left',validate='one_to_one')
            anti_features=anti_sl.path_features(d.panels(g,bench,calendar,feature_mode='compact_volatility'),calendar)
            anti_meta,anti_x=window.windows(g,anti_features,calendar,ANTI_CONTRACT)
            anti_meta['_row']=np.arange(len(anti_meta))
            early=anti_meta.merge(anti_sl.labels(g,calendar,.05,registry.get(symbol,())),on='date',how='left',validate='one_to_one')
            h=oof[oof.symbol.eq(symbol)].merge(early,on=['date','symbol'],validate='one_to_one')
            h=h[h.first_session_sl.notna()]
            if len(h):heads.append(h.drop(columns='_row'));head_x.append(anti_x[h._row.to_numpy()])
            wanted=pool[pool.symbol.eq(symbol)][['date','symbol']].merge(meta,on=['date','symbol'],validate='one_to_one')
            if len(wanted):long_windows.append(wanted.drop(columns='_row'))
            anti_wanted=pool[pool.symbol.eq(symbol)][['date','symbol']].merge(anti_meta,on=['date','symbol'],validate='one_to_one')
            if len(anti_wanted):serve.append(anti_wanted.drop(columns='_row'));serve_x.append(anti_x[anti_wanted._row.to_numpy()])
            for model_year,a in wanted.groupby(wanted.date.dt.year):
                fit,cal=d.split(long,int(model_year),'long')
                if (len(fit)<756 or len(cal)<126 or fit.long.value_counts().reindex([0.,1.],fill_value=0).min()<40
                        or cal.long.value_counts().reindex([0.,1.],fill_value=0).min()<15):
                    skipped.append(dict(symbol=symbol,year=int(model_year),reason='INSUFFICIENT_CAUSAL_HISTORY',fit=len(fit),cal=len(cal)));continue
                w,m=window.fit(x[fit._row.to_numpy()],fit.long,x[cal._row.to_numpy()],cal.long,seed=item['seed'])
                if w is None:skipped.append(dict(symbol=symbol,year=int(model_year),**m));continue
                path=out/'models'/(hashlib.sha256(symbol.encode()).hexdigest()[:16]+f'-long-{model_year}.joblib')
                path.parent.mkdir(exist_ok=True);joblib.dump(w,path,compress=3);sha=digest(path)
                available=str(cal.available.max().date())
                if not a.date.gt(pd.Timestamp(available)).all():raise ValueError('Future LONG model')
                p=a[['date','symbol']].copy();p['long_probability']=window.predict(w,x[a._row.to_numpy()])
                p['long_auc']=m['auc'];p['long_auc_available_date']=available;p['long_model_sha256']=sha
                p['long_auc_model_sha256']=sha;p['long_auc_source']='calibration';prob.append(p)
                records.append(dict(symbol=symbol,year=int(model_year),file=str(path),sha256=sha,calibration=m,
                    fit_start=str(fit.date.min().date()),fit_end=str(fit.date.max().date()),fit_available_max=str(fit.available.max().date()),
                    calibration_start=str(cal.date.min().date()),calibration_end=str(cal.date.max().date()),available=available,
                    fit_rows=len(fit),calibration_rows=len(cal),window_sha256=window.contract_hash()))
    empty=pd.DataFrame(columns=['date','symbol','long_probability','long_auc','long_auc_available_date','long_model_sha256','long_auc_model_sha256','long_auc_source'])
    (pd.concat(prob,ignore_index=True) if prob else empty).to_parquet(out/'probabilities.parquet',index=False)
    (pd.concat(long_windows,ignore_index=True) if long_windows else pd.DataFrame(columns=['date','symbol'])).to_parquet(out/'long-window-rows.parquet',index=False)
    for name,frames,arrays in [('head',heads,head_x),('serve',serve,serve_x)]:
        m=pd.concat(frames,ignore_index=True) if frames else pd.DataFrame(columns=['date','symbol','first_session_sl','available'])
        m.to_parquet(out/(name+'-rows.parquet'),index=False)
        np.save(out/(name+'-x.npy'),np.concatenate(arrays) if arrays else np.empty((0,len(window.columns(ANTI_CONTRACT))),np.float32))
    atomic_json(out/'models.json',dict(models=records,skipped=skipped,window_contract=asdict(window.WindowContract())))
    files={str(f):digest(f) for f in out.glob('*') if f.is_file() and f.name not in ('progress.json','done.json')}
    for r in records:files[r['file']]=r['sha256']
    atomic_json(out/'done.json',dict(status='COMPLETED',files=files,models=len(records)))
    atomic_json(out/'progress.json',dict(status='COMPLETED',models=len(records)))


def train_head(year):
    import joblib
    plan=read(ROOT/'protocol.json');folder=ROOT/'heads'/str(year);folder.mkdir(parents=True,exist_ok=True)
    if (folder/'done.json').exists():verify(read(folder/'done.json')['files']);return
    tasks=[t for t in plan['tasks'] if t['year']==year];parts=[];sizes=[]
    for task in tasks:
        out=ROOT/'jobs'/task['key'];verify(read(out/'done.json')['files'])
        m=pd.read_parquet(out/'head-rows.parquet');parts.append(m);sizes.append(len(m))
    meta=pd.concat(parts,ignore_index=True)
    if meta.duplicated(['date','symbol']).any():raise ValueError('Duplicate pooled head rows')
    scratch=folder/'temporary-head-x.npy'
    matrix=np.lib.format.open_memmap(scratch,mode='w+',dtype=np.float32,shape=(len(meta),len(window.columns(ANTI_CONTRACT))))
    offset=0
    for task,size in zip(tasks,sizes):
        matrix[offset:offset+size]=np.load(ROOT/'jobs'/task['key']/'head-x.npy',mmap_mode='r');offset+=size
    matrix.flush();models=[];predictions=[]
    years=sorted(set(pd.read_parquet(ROOT/'years'/str(year)/'pool.parquet').date.dt.year))
    for model_year in years:
        a,b=pd.Timestamp(model_year-1,1,1),pd.Timestamp(model_year,1,1)
        fit=np.flatnonzero((meta.date.lt(a)&meta.available.lt(a)).to_numpy())
        cal=np.flatnonzero((meta.date.ge(a)&meta.date.lt(b)&meta.available.lt(b)).to_numpy())
        fy=meta.iloc[fit].first_session_sl;cy=meta.iloc[cal].first_session_sl
        atomic_json(folder/'progress.json',dict(status='FITTING_ANTI60',model_year=int(model_year),fit=len(fit),cal=len(cal)))
        if len(fit)<2000 or len(cal)<500 or fy.value_counts().reindex([0.,1.],fill_value=0).min()<30 or cy.value_counts().reindex([0.,1.],fill_value=0).min()<10:
            models.append(dict(year=int(model_year),status='ABSTAIN_INSUFFICIENT_CAUSAL_OOF'));continue
        w,metrics=window.fit(matrix[fit],fy,matrix[cal],cy,seed=plan['models'][str(year)]['seed'],jobs=2,contract=ANTI_CONTRACT)
        if w is None:models.append(dict(year=int(model_year),status='ABSTAIN_CONSTANT'));continue
        threshold=float(np.quantile(window.predict(w,matrix[cal]),.90))
        available=str(meta.iloc[cal].available.max().date())
        path=folder/f'anti-{model_year}.joblib';joblib.dump(w,path,compress=3)
        record=dict(year=int(model_year),file=str(path),sha256=digest(path),threshold=threshold,available=available,
            calibration=metrics,fit_rows=len(fit),calibration_rows=len(cal),fit_start=str(meta.iloc[fit].date.min().date()),
            fit_end=str(meta.iloc[fit].date.max().date()),fit_available_max=str(meta.iloc[fit].available.max().date()),
            calibration_start=str(meta.iloc[cal].date.min().date()),calibration_end=str(meta.iloc[cal].date.max().date()))
        models.append(record)
        for task in tasks:
            job=ROOT/'jobs'/task['key'];rows=pd.read_parquet(job/'serve-rows.parquet')
            idx=np.flatnonzero(rows.date.dt.year.eq(model_year).to_numpy())
            if not len(idx):continue
            g=rows.iloc[idx].copy()
            if not g.date.gt(pd.Timestamp(available)).all():raise ValueError('Future anti60 model')
            x=np.load(job/'serve-x.npy',mmap_mode='r');g['anti_risk']=window.predict(w,x[idx])
            g['anti_threshold']=threshold;g['anti_available']=available;g['anti_model_sha256']=record['sha256'];predictions.append(g)
        del w;gc.collect()
    del matrix;gc.collect()
    # The assembled scratch is disposable; the sealed chunk matrices remain.
    if scratch.resolve().is_relative_to(ROOT.resolve()):scratch.unlink()
    empty=pd.DataFrame(columns=['date','symbol','anti_risk','anti_threshold','anti_available','anti_model_sha256'])
    (pd.concat(predictions,ignore_index=True) if predictions else empty).to_parquet(folder/'probabilities.parquet',index=False)
    atomic_json(folder/'models.json',dict(models=models,window_sha256=window.contract_hash(ANTI_CONTRACT)))
    files={str(f):digest(f) for f in folder.iterdir() if f.is_file() and f.name not in ('progress.json','done.json')}
    atomic_json(folder/'done.json',dict(status='COMPLETED',files=files))
    atomic_json(folder/'progress.json',dict(status='COMPLETED'))


def assemble():
    from backtesting.per_symbol_selection import PerSymbolSelection,select_per_symbol
    plan=read(ROOT/'protocol.json');selected={c:[] for c in CASES};all_decisions=[]
    for year in range(2021,2027):
        parts=[];windows=[]
        for task in [t for t in plan['tasks'] if t['year']==year]:
            job=ROOT/'jobs'/task['key'];verify(read(job/'done.json')['files'])
            parts.append(pd.read_parquet(job/'probabilities.parquet'))
            windows.append(pd.read_parquet(job/'long-window-rows.parquet')[['date','symbol']])
        oracle=pd.read_parquet(ROOT/'years'/str(year)/'oracle.parquet')
        scored=oracle.merge(pd.concat(parts,ignore_index=True),on=['date','symbol'],how='left',validate='one_to_one')
        available_windows=pd.concat(windows,ignore_index=True).assign(window_status='COMPLETE_J_MINUS60_TO_J')
        scored=scored.merge(available_windows,on=['date','symbol'],how='left',validate='one_to_one')
        scored['window_status']=scored.window_status.fillna('MISSING_OR_INCOMPATIBLE_WINDOW')
        scored['short_probability']=np.nan
        decision=select_per_symbol(scored,PerSymbolSelection(oracle_top_n=179,long_top_n=10,allow_short=False,min_long_probability=.5,min_long_auc=.5))
        chosen=decision[decision.selected].copy();selected['LONG60'].append(chosen.assign(entry_year=year))
        head=ROOT/'heads'/str(year);verify(read(head/'done.json')['files'])
        risk=pd.read_parquet(head/'probabilities.parquet')
        filtered=chosen.merge(risk,on=['date','symbol'],how='left',validate='one_to_one')
        known=filtered.anti_risk.notna()&filtered.anti_threshold.notna()
        if (known&pd.to_datetime(filtered.anti_available).ge(filtered.date)).any():raise ValueError('Future anti filter')
        filtered['anti_known']=known;filtered['anti_excluded']=known&filtered.anti_risk.gt(filtered.anti_threshold)
        all_decisions.append(filtered.assign(entry_year=year))
        selected['LONG60_ANTI60'].append(filtered[~filtered.anti_excluded].assign(entry_year=year))
        scored.to_parquet(ROOT/'years'/str(year)/'ranking.parquet',index=False)
    (ROOT/'inputs').mkdir(exist_ok=True)
    for case,parts in selected.items():
        f=pd.concat(parts,ignore_index=True).rename(columns={'date':'trade_date'});f['side']='long';f['rank']=f['rank'].astype(int)
        f.sort_values(['trade_date','rank','symbol']).to_parquet(ROOT/'inputs'/f'signals-{case}.parquet',index=False)
    pd.concat(all_decisions,ignore_index=True).to_parquet(ROOT/'inputs/anti-decisions.parquet',index=False)
    atomic_json(ROOT/'selection-validation.json',dict(status='PASS',no_refill=True,window_sha256=window.contract_hash(),
        counts={c:len(pd.read_parquet(ROOT/'inputs'/f'signals-{c}.parquet')) for c in CASES}))


def freeze_market():
    from sqlalchemy import text,bindparam
    from database.connection import get_sqlalchemy_engine
    from backtesting.isolation import ReadOnlyReplay
    from backtesting.winner_data import daily_bars
    from backtesting.winner_campaign_replay import SqlIntradaySource
    from common.config_loader import replay_market_registry
    from scripts.research.us_winner_vol20_extensions_20261109 import ExtendedPrices
    if (ROOT/'inputs/market-manifest.json').exists():return
    inputs=ROOT/'inputs';tape=inputs/'intraday';tape.mkdir(exist_ok=True)
    pivots={c:pd.read_parquet(witness.ROOT/'inputs'/(c+'.parquet')) for c in ['open','high','low','close','volume']}
    sectors=pd.read_parquet(witness.ROOT/'inputs/sectors.parquet');actions=pd.read_parquet(witness.ROOT/'inputs/actions.parquet')
    selections=[pd.read_parquet(inputs/f'signals-{c}.parquet') for c in CASES]
    original=pd.read_parquet(witness.ROOT/'inputs/signals-REFERENCE.parquet')
    names=set().union(*(set(f.symbol) for f in selections));extra=sorted(names-set(pivots['close']))
    sessions=[d.date() for d in pivots['close'].index if '2021-01-01'<=str(d.date())<='2026-10-01']
    needed=classic.shared.supplemental_windows(selections,sessions,set(),horizon=10)
    protected=classic.shared.supplemental_windows([original],sessions,set(),horizon=10)
    old=ExtendedPrices(classic.EXT);engine=get_sqlalchemy_engine(db_name='alpha_trade')
    with ReadOnlyReplay(ROOT).install(),replay_market_registry(classic.shared.restore_registry(classic.shared.ROOT)),engine.connect() as conn,conn.begin(),patch.object(requests.Session,'request',no_http):
        conn.execute(text('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY'))
        if extra:
            daily=pd.concat([daily_bars(conn,extra[i:i+100],pivots['close'].index.min().date(),pd.Timestamp('2026-10-01').date()) for i in range(0,len(extra),100)],ignore_index=True)
            for c in pivots:pivots[c]=pd.concat([pivots[c],daily.pivot(index='date',columns='symbol',values=c)],axis=1).sort_index()
            def query(sql):return pd.read_sql(text(sql).bindparams(bindparam('symbols',expanding=True)),conn,params=dict(symbols=extra))
            sectors=pd.concat([sectors,query('SELECT symbol,sector FROM stock_metadata WHERE symbol IN :symbols')],ignore_index=True)
            actions=pd.concat([actions,query("SELECT symbol,ca_type,ex_date,payable_date,amount_per_share,currency FROM corporate_actions_events WHERE symbol IN :symbols AND ex_date BETWEEN '2021-01-01' AND '2026-10-01'")],ignore_index=True)
        source=SqlIntradaySource(conn,discard_unqualified=True,allow_daily_fallback=True)
        for i,day in enumerate(sessions):
            receipt=tape/(str(day)+'.json')
            if not receipt.exists():
                missing=sorted(needed[day]-set(old.day(day))-protected[day])
                parts=[source(day,missing[j:j+100]) for j in range(0,len(missing),100)]
                parts=[f for f in parts if not f.empty]
                f=pd.concat(parts,ignore_index=True) if parts else pd.DataFrame()
                if not f.empty and set(f.symbol)&protected[day]:raise ValueError('Would alter original witness coverage')
                f.to_parquet(tape/(str(day)+'.parquet'),index=False)
                atomic_json(receipt,dict(status='FROZEN',requested=missing,rows=len(f),old_witness_coverage_preserved=True))
            atomic_json(ROOT/'progress.json',dict(status='FREEZING_MARKET_READ_ONLY',completed=i+1,total=len(sessions),last_date=str(day)))
    for c,f in pivots.items():f.to_parquet(inputs/(c+'.parquet'))
    sectors.to_parquet(inputs/'sectors.parquet',index=False);actions.to_parquet(inputs/'actions.parquet',index=False)
    atomic_json(inputs/'market-manifest.json',dict(files={str(f):digest(f) for f in inputs.rglob('*') if f.is_file() and f.name!='market-manifest.json'},
        baseline_coverage_preserved=True,additional_symbols=extra,SQL_writes=0,provider_calls=0))


def replay(case):
    from backtesting.simulator import BacktestEngine,BacktestResult
    from backtesting.winner_campaign_replay import metrics
    from backtesting.isolation import ReadOnlyReplay
    from common.config_loader import replay_market_registry
    from scripts.research.us_winner_vol20_extensions_20261109 import ExtendedPrices
    plan=read(ROOT/'protocol.json');verify({k:v for k,v in plan['sources'].items() if k.endswith('.py')})
    verify(read(ROOT/'inputs/market-manifest.json')['files'])
    folder=ROOT/'cases'/case;folder.mkdir(parents=True,exist_ok=False);out=folder/'result';out.mkdir()
    cfg=witness.configuration();pivots={c:pd.read_parquet(ROOT/'inputs'/(c+'.parquet')) for c in ['open','high','low','close','volume']}
    signals=pd.read_parquet(ROOT/'inputs'/f'signals-{case}.parquet');sectors=pd.read_parquet(ROOT/'inputs/sectors.parquet');actions=pd.read_parquet(ROOT/'inputs/actions.parquet')
    class Prices(ExtendedPrices):
        @lru_cache(maxsize=6)
        def day(self,day):
            groups=dict(super().day(day));extra=pd.read_parquet(ROOT/'inputs/intraday'/(str(day)+'.parquet'))
            for symbol,g in extra.groupby('symbol') if not extra.empty else []:
                if symbol in groups:raise ValueError('Would replace a frozen price group')
                groups[symbol]=g
            return groups
    atomic_json(folder/'protocol.json',{**plan,'case':case,'signals_sha256':digest(ROOT/'inputs'/f'signals-{case}.parquet')})
    atomic_json(out/'configuration.json',dict(profile=case,portfolio=asdict(cfg)))
    with ReadOnlyReplay(folder).install(),replay_market_registry(classic.shared.restore_registry(classic.shared.ROOT)),patch.object(requests.Session,'request',no_http):
        def tick(done,total,day):atomic_json(folder/'progress.json',dict(status='REPLAYING',completed=done,total=total,last_date=str(day)))
        result=BacktestEngine(cfg).run(open_df=pivots['open'],close=pivots['close'],high=pivots['high'],low=pivots['low'],volume=pivots['volume'],
            signals_df=signals,sector_map=sectors.set_index('symbol').sector.to_dict(),intraday_source=Prices(classic.EXT),
            winner_research_assumptions=True,winner_progress=tick,winner_corporate_actions=actions.to_dict('records'))
        result.equity_curve.rename('equity').to_csv(out/'equity-daily.csv');result.intraday_equity_curve.to_parquet(out/'equity-5m.parquet',index=False)
        result.closed_trades_df.to_csv(out/'trades.csv',index=False);result.trade_events_df.to_csv(out/'events.csv',index=False)
        result.drawdown_breaker_df.to_csv(out/'risk-5m.csv',index=False);report=metrics(result,4000.);annual=[];opening=4000.
        for year in range(2021,2027):
            e=result.equity_curve[result.equity_curve.index.year==year];t=result.closed_trades_df;m=result.intraday_equity_curve
            part=BacktestResult(equity_curve=e,closed_trades_df=t[pd.to_datetime(t.exit_date,utc=True).dt.year.eq(year)],
                intraday_equity_curve=m[pd.to_datetime(m.timestamp,utc=True).dt.year.eq(year)],tracker_snapshot={'winner_replay':{'status':report['status'],'full_live_parity':False}})
            annual.append(dict(year=year,**metrics(part,opening)));opening=float(e.iloc[-1])
        pd.DataFrame(annual).to_csv(out/'annual-summary.csv',index=False)
        report.update(case=case,selected_signals=len(signals),annual_reset=False,strict_pit=False,model_timing_oos=True,
            provider_calls=0,SQL_writes=0,orders=0,window_sha256=window.contract_hash(),finished_at_utc=datetime.now(timezone.utc).isoformat())
        atomic_json(out/'report.json',report)
    atomic_json(folder/'progress.json',dict(status='COMPLETED_EXPLORATORY'))


def finish():
    from scripts.research.us_q051_feature_groups_replay_20261116 import validate_case
    from ihm.services.backtesting_import import import_continuous_winner
    rows=[];curves=[]
    for case,label,folder in [('CONTROL','Q051 témoin TOP10 — 24 variables',classic.ROOT/'cases/TOP10'),
            *[(case,label,ROOT/'cases'/case) for case,label in CASES.items()]]:
        validate_case(folder);out=folder/'result';r=read(out/'report.json')
        rows.append(dict(case=case,label=label,**{k:r.get(k) for k in ['final_equity','return_pct','max_drawdown_pct','win_pct','closed_lot_trades',
            'average_winning_pnl','average_losing_pnl','average_gross_capital','average_gross_equity_ratio','maximum_gross_capital','costs']}))
        curves.append(pd.read_csv(out/'equity-daily.csv',index_col=0,parse_dates=True).equity.rename(label))
        if case!='CONTROL':
            rec=import_continuous_winner(folder,run_id='20261129_q051_window60_'+case.lower(),label=label+' — 2021–2026 — recherche',result_subdir='result')
            atomic_json(folder/'ihm.json',dict(run_id=rec['run_id']))
    pd.DataFrame(rows).to_csv(ROOT/'comparison.csv',index=False);curves=pd.concat(curves,axis=1);curves.to_csv(ROOT/'capital-curves.csv')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,(ax,dd)=plt.subplots(2,1,figsize=(13,8),sharex=True,gridspec_kw={'height_ratios':[2,1]})
    for row,color in zip(rows,['#2455cc','#009777','#ba4092']):
        e=curves[row['label']];ax.plot(e.index,e,color=color,label=row['label']+f" : {row['return_pct']:+.2f} %")
        dd.plot(e.index,100*(e/e.cummax().clip(lower=4000.)-1),color=color)
    ax.set_title('Q051 TOP10 — indicateurs et bougies des 61 séances J-60..J');ax.set_ylabel('Capital ($), départ 4 000');ax.legend(fontsize=9)
    dd.set_ylabel('DD aux clôtures (%)');ax.grid(alpha=.2);dd.grid(alpha=.2)
    fig.text(.07,.012,'2021–1 octobre 2026. Même Oracle classique, SL5/open11, plafond1x, sans B4/vol20/régime.\nExploratoire : fenêtres chevauchantes, univers rétrospectif, 5m partiel / repli OHLC. Frais inclus.',fontsize=9)
    fig.tight_layout(rect=(0,.06,1,1));fig.savefig(ROOT/'capital-comparison.png',dpi=150);plt.close(fig)
    atomic_json(ROOT/'validation.json',dict(status='PASS',same_training_serving_window=True,no_refill=True,model_timing_oos=True,strict_pit=False))
    text=['# Q051 TOP10 — fenêtres de 61 séances','',
        '2021–1 octobre 2026 ; 4 000 USD continus. Même Oracle classique ; score LONG>0,50 / AUC calibration≥0,50, SL5/open11, sans TP/trailing, plafond1x, sans B4/vol20/régime.',
        'Deux nouveaux entraînements : LONG par titre sur 61×29 valeurs (24 indicateurs+OHLCV), puis tête commune anti-SL sur 61×49 valeurs (44 indicateurs+OHLCV). Fit/calibration annuels causaux ; les mêmes constructeurs de fenêtres servent en prédiction.',
        '', '| Cas | Capital final $ | Rendement | DD max | Gagnants | Trades |','| --- | ---: | ---: | ---: | ---: | ---: |']
    for r in rows:text.append(f"| {r['label']} | {r['final_equity']:.2f} | {r['return_pct']:+.2f} % | {r['max_drawdown_pct']:.2f} % | {r['win_pct']:.2f} % | {r['closed_lot_trades']} |")
    text+=['','Sources/poids/fenêtres : protocol.json, jobs/*/models.json, heads/*/models.json. '
        'Prix historiques supplémentaires figés en lecture seule ; aucun remplacement de prix ou couverture dans les fenêtres du témoin. '
        'Période déjà étudiée, aucune nouvelle validation indépendante et aucune certification PIT/live. Aucun changement de production.']
    report='\n'.join(text)+'\n';(ROOT/'results.md').write_text(report,encoding='utf-8')
    Path('doc/ml/q051_window60_20261129.md').write_text(report,encoding='utf-8')
    target=Path('doc/ml/experiences_done.md');marker='<!-- Q051_WINDOW60_20261129 -->'
    if marker not in target.read_text(encoding='utf-8'):
        with target.open('a',encoding='utf-8') as stream:stream.write('\n'+marker+'\n\n'+report)
    atomic_json(ROOT/'progress.json',dict(status='COMPLETED_EXPLORATORY',cases=rows))
    print(json.dumps(rows,ensure_ascii=False),flush=True)


def launch(tasks,workers):
    pending=list(tasks);active=[]
    while pending or active:
        while pending and len(active)<workers:
            key,arguments=pending.pop(0);logs=ROOT/'logs';logs.mkdir(exist_ok=True)
            stream=(logs/(key+'.log')).open('ab')
            p=subprocess.Popen([sys.executable,'-X','utf8','-u','-m','scripts.research.us_q051_window60_20261129',*arguments],
                stdout=stream,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            active.append((key,p,stream))
        for item in active[:]:
            key,p,stream=item
            if p.poll() is not None:
                stream.close();active.remove(item)
                if p.returncode:raise ValueError(f'Worker {key} failed, see logs/{key}.log')
        atomic_json(ROOT/'progress.json',dict(status='RUNNING',pending=len(pending),running=[key for key,_,_ in active],total=len(tasks),
            completed=len(tasks)-len(pending)-len(active),updated_at_utc=datetime.now(timezone.utc).isoformat()))
        if active:time.sleep(5)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--phase',choices=['prepare','worker','head','assemble','market','case','finish','all'],required=True)
    parser.add_argument('--key');parser.add_argument('--year',type=int);parser.add_argument('--case',choices=list(CASES));parser.add_argument('--workers',type=int,default=2)
    a=parser.parse_args();logging.basicConfig(level=logging.WARNING)
    if a.phase=='prepare':prepare()
    elif a.phase=='worker':worker(a.key)
    elif a.phase=='head':train_head(a.year)
    elif a.phase=='assemble':assemble()
    elif a.phase=='market':freeze_market()
    elif a.phase=='case':replay(a.case)
    elif a.phase=='finish':finish()
    else:
        prepare();plan=read(ROOT/'protocol.json')
        tasks=[(t['key'],['--phase','worker','--key',t['key']]) for t in plan['tasks'] if not (ROOT/'jobs'/t['key']/'done.json').exists()]
        launch(tasks,a.workers)
        launch([(str(y),['--phase','head','--year',str(y)]) for y in range(2021,2027) if not (ROOT/'heads'/str(y)/'done.json').exists()],1)
        assemble();freeze_market()
        launch([(c,['--phase','case','--case',c]) for c in CASES if not (ROOT/'cases'/c/'result/report.json').exists()],2)
        finish()


if __name__=='__main__':
    try:main()
    except BaseException as exc:
        ROOT.mkdir(parents=True,exist_ok=True)
        atomic_json(ROOT/'progress.json',dict(status='FAILED',error_type=type(exc).__name__,error=str(exc)));raise
