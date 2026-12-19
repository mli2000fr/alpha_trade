"""Predeclared B29 calibration/refit experiment on frozen causal Oracle pools.

No SQL, provider, broker or production writes. Annual identity probabilities
are checked against the original B archives; quarterly labels mature first.
"""
import argparse
from datetime import datetime,timezone
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import time
from unittest.mock import patch

import joblib
import numpy as np
import pandas as pd
import requests
from scipy.optimize import minimize
from scipy.special import expit,logit
from sklearn.linear_model import LogisticRegression
from scripts.research import us_q051_feature_groups_20261116 as base
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

ROOT=Path('artifacts/research/us_pipeline_improvements/20261205-v1/models')
ORIGINAL=base.ROOT
VARIANTS=['ANNUAL_CONTROL','ANNUAL_POOL','QUARTER_LOCAL','QUARTER_POOL']


def pooled_sigmoid(frame):
    """One observation unit per date, nonnegative slope, fixed C=1 penalty."""
    if frame.date.nunique()<60 or len(frame)<1000 or frame.y.value_counts().reindex([0.,1.],fill_value=0).min()<50:
        return None
    x=frame.logit.to_numpy(float);y=frame.y.to_numpy(float)
    w=1/frame.groupby('date').date.transform('size').to_numpy(float)
    def loss(theta):
        a,b=theta;z=a*x+b
        return np.sum(w*(np.logaddexp(0,z)-y*z))+.5*a*a
    def gradient(theta):
        a,b=theta;err=w*(expit(a*x+b)-y)
        return np.array([err@x+a,err.sum()])
    fit=minimize(loss,[1.,float(logit(np.clip(np.average(y,weights=w),1e-6,1-1e-6)))],
                 jac=gradient,bounds=[(0,None),(None,None)],method='L-BFGS-B')
    if not fit.success:raise ValueError('Pooled calibration did not converge: '+fit.message)
    return dict(slope=float(fit.x[0]),intercept=float(fit.x[1]),rows=len(frame),
                dates=int(frame.date.nunique()),symbols=int(frame.symbol.nunique()),
                first_date=str(frame.date.min().date()),last_date=str(frame.date.max().date()),
                available_max=str(frame.available.max().date()),objective=float(fit.fun))


def quarter_split(panel,asof,calendar):
    """126 calendar sessions of mature labels; purge the fit/cal boundary."""
    before=calendar[calendar<pd.Timestamp(asof)]
    if len(before)<138:return panel.iloc[:0],panel.iloc[:0]
    cal_start=before[-137];cal_end=before[-12]
    good=panel[panel.long.notna()&panel.available.notna()]
    fit=good[good.date.lt(cal_start)&good.available.lt(cal_start)]
    cal=good[good.date.between(cal_start,cal_end)&good.available.lt(pd.Timestamp(asof))]
    return fit,cal


def fit_local(fit,cal,columns,seed):
    from lightgbm import LGBMClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.impute import SimpleImputer
    from modelFactory.oracle_path.directional_metrics import predict,classification_metrics
    if (len(fit)<756 or len(cal)<80 or fit.long.value_counts().reindex([0.,1.],fill_value=0).min()<40
            or cal.long.value_counts().reindex([0.,1.],fill_value=0).min()<15):return None,None
    lo,hi=fit[columns].quantile(.01),fit[columns].quantile(.99)
    x=fit[columns].replace([np.inf,-np.inf],np.nan).clip(lo,hi,axis=1)
    z=cal[columns].replace([np.inf,-np.inf],np.nan).clip(lo,hi,axis=1)
    model=make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True).set_output(transform='pandas'),
        LGBMClassifier(n_estimators=120,max_depth=3,num_leaves=7,learning_rate=.03,
            min_child_samples=60,reg_alpha=1.,reg_lambda=10.,verbosity=-1,n_jobs=1,random_state=seed))
    model.fit(x,fit.long.astype(int))
    weights=dict(model=model,lo=lo,hi=hi,features=columns)
    cp=raw_probability(weights,cal)
    if np.std(cp)<=1e-6:return None,None
    calibrator=LogisticRegression(C=1.,random_state=seed).fit(logit(cp).reshape(-1,1),cal.long.astype(int))
    weights['calibrator']=calibrator
    meta=dict(fit_rows=len(fit),calibration_rows=len(cal),fit_start=str(fit.date.min().date()),
              fit_end=str(fit.date.max().date()),fit_available_max=str(fit.available.max().date()),
              calibration_start=str(cal.date.min().date()),calibration_end=str(cal.date.max().date()),
              available=str(cal.available.max().date()),calibration=classification_metrics(cal.long,predict(weights,cal)))
    return weights,meta


def raw_probability(weights,frame):
    from modelFactory.oracle_path.named_prediction import predict_proba
    columns=weights['features']
    x=frame[columns].replace([np.inf,-np.inf],np.nan).clip(weights['lo'],weights['hi'],axis=1)
    return np.clip(predict_proba(weights['model'],x,columns)[:,1],1e-6,1-1e-6)


def prepare():
    if (ROOT/'protocol.json').exists():return
    old=base.read(ORIGINAL/'protocol.json');original=base.read(base.ORIGINAL/'protocol.json')
    ROOT.mkdir(parents=True,exist_ok=True);tasks=[];sources={};pools=[]
    for year in range(2021,2027):
        root=Path(original['models'][str(year)]['root'])
        future=(Path(original['models'][str(year+1)]['source_root']) if year<2026 else base.FEATURE_2026)
        lookup={}
        for path in sorted((future/'chunks').glob('*/bars.parquet')):
            for symbol in pd.read_parquet(path,columns=['symbol']).symbol.unique():lookup[symbol]=str(path)
        folder=ROOT/'years'/str(year);folder.mkdir(parents=True,exist_ok=True)
        for name in ['pool','oracle']:
            path=ORIGINAL/'years'/str(year)/(name+'.parquet');sources[str(path)]=digest(path)
            if name=='pool':pools.append(pd.read_parquet(path)[['date','symbol']])
        for path in sorted((root/'chunks').glob('*/bars.parquet')):
            symbols=sorted(pd.read_parquet(path,columns=['symbol']).symbol.unique())
            old_job=ORIGINAL/'jobs'/(str(year)+'-'+path.parent.name)
            tasks.append(dict(key=str(year)+'-'+path.parent.name,year=year,source=str(path),symbols=symbols,
                              future=sorted({lookup[s] for s in symbols if s in lookup}),old_job=str(old_job)))
            for name in ['B-probabilities.parquet','models.json']:
                path=old_job/name
                if path.exists():sources[str(path)]=digest(path)
        next_bench=(Path(original['models'][str(year+1)]['benchmark']) if year<2026 else base.FEATURE_2026/'directional/benchmark.parquet')
        for path in [Path(old['models'][str(year)]['benchmark']),next_bench]:sources[str(path)]=digest(path)
    # Fill pre-2021 membership with frozen OOF predictions, not in-sample Oracle scores.
    history_root=Path(original['models']['2022']['root'])
    history_path=history_root/'oof_predictions.parquet';history=pd.read_parquet(history_path,
        columns=['date','symbol','proba_path_extreme','fold_start'])
    history=history.loc[history.date.lt(min(x.date.min() for x in pools))].copy()
    for name in history.fold_start.unique():
        dates=history.loc[history.fold_start.eq(name),'date']
        path=history_root/'folds'/str(name)/'done.json';sources[str(path)]=digest(path)
        done=base.read(path)['metrics']
        if not (pd.Timestamp(done['train_available_max'])<dates.min()
                and pd.Timestamp(done['val_available_max'])<dates.min()):raise ValueError('Noncausal historical pool')
    history=history.sort_values(['date','proba_path_extreme','symbol'],ascending=[True,False,True]).groupby('date').head(179)
    pools.append(history[['date','symbol']]);pool=pd.concat(pools,ignore_index=True)
    if pool.duplicated(['date','symbol']).any():raise ValueError('Duplicate pool membership')
    pool.to_parquet(ROOT/'historical-pool.parquet',index=False)
    for path in [Path(__file__),Path('modelFactory/features.py'),Path('modelFactory/factor_features.py'),
                 Path('modelFactory/oracle_path/directional.py'),Path('backtesting/per_symbol_selection.py'),history_path,
                 ROOT/'historical-pool.parquet',ORIGINAL/'protocol.json']:
        sources[str(path)]=digest(path)
    for task in tasks:
        for name in [task['source'],*task['future']]:sources[name]=digest(Path(name))
    plan=dict(start='2021-01-01',end='2026-10-01',initial_equity=4000.,features=old['features']['B'],
              models=old['models'],tasks=tasks,sources=sources,variants=VARIANTS,
              quarter_calibration_sessions=126,quarter_minimum_calibration_rows=80,
              minimum_fit_rows=756,quarterly_refit='First calendar day of each quarter; only labels available strictly before it',
              annual_eligibility='Frozen annual calibration AUC>=.5, unchanged between annual local/pool',
              quarterly_eligibility='Quarter local calibration AUC>=.5, identical between quarter local/pool',
              pooled_calibration='Nonnegative logit slope, fixed slope penalty C=1, equal total weight per date',
              pool_calibration_universe='All eligible static-universe models, not only future test candidates',
              first_previous_year_signal='Keep archived annual baseline probabilities for all variants at year boundaries',
              selection='TOP179 frozen Oracle -> TOP10 LONG, probability>.5, calibration AUC>=.5; no refill',
              reference='Corrected B TOP10, SL5/open11, costs8bp/leg, equity4000 continuous, gross1x, no B4/GPT',
              production_changes=False,SQL_writes=0,provider_calls=0,GPT_calls=0,broker_orders=0,
              independent_holdout=False,all_years_previously_explored=True,
              created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json',plan)
    atomic_json(ROOT/'progress.json',dict(status='READY',total=len(tasks),completed=0))


def worker(key):
    from common.config_loader import replay_market_registry
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.oracle.security_continuity import load_security_discontinuities
    from modelFactory.oracle_path import directional as d
    from modelFactory.oracle_path.directional_metrics import predict
    plan=base.read(ROOT/'protocol.json');task=next(t for t in plan['tasks'] if t['key']==key)
    folder=ROOT/'jobs'/key;folder.mkdir(parents=True,exist_ok=True)
    if (folder/'done.json').exists():return
    for name in [task['source'],*task['future'],str(Path(__file__))]:
        if digest(Path(name))!=plan['sources'][name]:raise ValueError('Changed input '+name)
    year=task['year'];info=plan['models'][str(year)];end=pd.Timestamp(min(plan['end'],f'{year}-12-31'))
    pieces=[pd.read_parquet(task['source'])]
    for name in task['future']:
        f=pd.read_parquet(name);pieces.append(f[f.date.gt(pd.Timestamp(info['training_end']))&f.date.le(end)])
    bars=base.repair_bars(pd.concat(pieces,ignore_index=True).loc[lambda f:f.symbol.isin(task['symbols'])&f.date.le(end)])
    benchmark=pd.read_parquet(info['benchmark']);original=base.read(base.ORIGINAL/'protocol.json')
    next_bench=(Path(original['models'][str(year+1)]['benchmark']) if year<2026 else base.FEATURE_2026/'directional/benchmark.parquet')
    newer=pd.read_parquet(next_bench);benchmark=pd.concat([benchmark,newer[newer.date.gt(benchmark.date.max())]],ignore_index=True)
    pool=pd.read_parquet(ORIGINAL/'years'/str(year)/'pool.parquet')
    past_pool=pd.read_parquet(ROOT/'historical-pool.parquet');pool_keys=pd.MultiIndex.from_frame(past_pool[['date','symbol']])
    old_job=Path(task['old_job']);old_models={}
    if (old_job/'models.json').is_file():
        old_models={(r['symbol'],r['model_year']):r for r in base.read(old_job/'models.json')['models'] if r['variant']=='B'}
    old_probs=(pd.read_parquet(old_job/'B-probabilities.parquet') if (old_job/'B-probabilities.parquet').is_file() else pd.DataFrame())
    test_rows=[];cal_rows=[];targets=[];records=[];skips=[];checked=0
    registry=load_security_discontinuities()
    with replay_market_registry(base.shared.restore_registry(base.shared.ROOT)),patch.object(requests.Session,'request',base.no_http):
        calendar=nyse_sessions(pd.Timestamp(info['training_start']).date(),end.date())
        quarters=sorted(pool.loc[pool.date.dt.year.eq(year),'date'].dt.to_period('Q').unique())
        for i,(symbol,g) in enumerate(bars.groupby('symbol')):
            atomic_json(folder/'progress.json',dict(status='TRAINING',completed=i,total=len(task['symbols']),symbol=symbol))
            features=base.common_panel(g,benchmark,calendar)
            panel=features.merge(d.labels(g,calendar,d.Settings(horizon_sessions=10),registry.get(symbol,())),
                                 on='date',how='left',validate='one_to_one')
            wanted=pool.loc[pool.symbol.eq(symbol),['date','symbol']].merge(features,on=['date','symbol'],validate='one_to_one')
            targets.append(panel[panel.date.isin(wanted.date)][['date','symbol','available','long']])
            # Annual raw classifier is unchanged. Additional fits only supply the
            # historical calibration population for non-test symbols.
            fit,cal=d.split(panel,year,'long');old=old_models.get((symbol,year))
            if old:
                if digest(Path(old['file']))!=old['sha256']:raise ValueError('Changed annual weight')
                w=joblib.load(old['file']);meta=old
            else:
                with patch.object(base,'GROUPS',{'B':base.GROUPS['B']}):ws,meta=base.fit_variants(panel,year,info['seed'])
                w=ws.get('B')
                if w is not None:meta={**meta,'calibration':meta['metrics']['B']}
            if w is not None:
                vintage=f'A:{year}'
                mark_cal(cal,w,vintage,symbol,pool_keys,cal_rows)
                a=wanted.loc[wanted.date.dt.year.eq(year)]
                if not a.empty and old:
                    probabilities=predict(w,a);known=old_probs.loc[old_probs.symbol.eq(symbol)&old_probs.date.isin(a.date)]
                    comparison=a[['date','symbol']].assign(rebuilt=probabilities).merge(known,on=['date','symbol'],validate='one_to_one')
                    if len(comparison)!=len(a) or not np.allclose(comparison.rebuilt,comparison.long_probability,rtol=0,atol=2e-8):
                        raise ValueError(f'Annual feature/probability identity failed {year}/{symbol}')
                    checked+=len(a)
                    test_rows.append(test_frame(a,w,meta,vintage,'ANNUAL_POOL',old['sha256']))
            for quarter in quarters:
                asof=quarter.start_time;fit,cal=quarter_split(panel,asof,calendar)
                w,meta=fit_local(fit,cal,plan['features'],info['seed'])
                if w is None:
                    skips.append(dict(symbol=symbol,quarter=str(quarter),reason='INSUFFICIENT_PAST_HISTORY_OR_CLASSES'))
                    continue
                if not pd.Timestamp(meta['fit_available_max'])<pd.Timestamp(meta['calibration_start']):raise ValueError('Unpurged fit')
                if not pd.Timestamp(meta['available'])<asof:raise ValueError('Future quarter label')
                safe=hashlib.sha256(symbol.encode()).hexdigest()[:16]
                path=folder/'models'/safe/(str(quarter)+'.joblib');path.parent.mkdir(parents=True,exist_ok=True)
                joblib.dump(w,path,compress=3);h=digest(path);vintage='Q:'+str(quarter)
                records.append(dict(symbol=symbol,quarter=str(quarter),file=str(path),sha256=h,**meta))
                mark_cal(cal,w,vintage,symbol,pool_keys,cal_rows)
                a=wanted.loc[wanted.date.dt.to_period('Q').eq(quarter)]
                if not a.empty:test_rows.append(test_frame(a,w,meta,vintage,'QUARTER',h))
    for name,parts in [('test',test_rows),('calibration',cal_rows),('labels',targets)]:
        f=pd.concat(parts,ignore_index=True) if parts else pd.DataFrame()
        f.to_parquet(folder/(name+'.parquet'),index=False)
    atomic_json(folder/'models.json',dict(models=records,skipped=skips,annual_identity_checked_rows=checked))
    outputs={p.name:digest(p) for p in folder.iterdir() if p.is_file() and p.suffix in ('.parquet','.json') and p.name!='progress.json'}
    atomic_json(folder/'done.json',dict(status='PASS',outputs=outputs,quarter_models=len(records),annual_identity_rows=checked))
    atomic_json(folder/'progress.json',dict(status='COMPLETED',quarter_models=len(records)))


def mark_cal(cal,weights,vintage,symbol,pool_keys,parts):
    keys=pd.MultiIndex.from_arrays([cal.date,np.repeat(symbol,len(cal))])
    a=cal.loc[keys.isin(pool_keys)]
    if len(a):parts.append(a[['date','symbol','available']].assign(y=a.long.to_numpy(float),
                         logit=logit(raw_probability(weights,a)),vintage=vintage))


def test_frame(a,weights,meta,vintage,kind,checksum):
    from modelFactory.oracle_path.directional_metrics import predict
    return a[['date','symbol']].assign(raw_logit=logit(raw_probability(weights,a)),
            local_probability=predict(weights,a),vintage=vintage,kind=kind,long_auc=meta['calibration']['auc'],
            long_auc_available_date=meta['available'],long_model_sha256=checksum)


def assemble():
    from backtesting.per_symbol_selection import select_per_symbol,PerSymbolSelection
    from modelFactory.oracle_path.directional_metrics import classification_metrics
    plan=base.read(ROOT/'protocol.json');metrics=[];calibrators={};outputs={v:[] for v in VARIANTS}
    label_parts=[]
    for year in range(2021,2027):
        tasks=[t for t in plan['tasks'] if t['year']==year];parts=[];cals=[];labels=[]
        for task in tasks:
            f=ROOT/'jobs'/task['key'];done=base.read(f/'done.json')
            for name,h in done['outputs'].items():
                if digest(f/name)!=h:raise ValueError('Changed worker output')
            for name,target in [('test',parts),('calibration',cals),('labels',labels)]:
                frame=pd.read_parquet(f/(name+'.parquet'))
                if not frame.empty:target.append(frame)
        test=pd.concat(parts,ignore_index=True);cal=pd.concat(cals,ignore_index=True);labels=pd.concat(labels,ignore_index=True)
        label_parts.append(labels)
        for vintage,g in cal.groupby('vintage'):
            if g.duplicated(['date','symbol']).any():raise ValueError('Duplicate calibration pair')
            calibrators[str(year)+':'+vintage]=pooled_sigmoid(g)
        probs={v:[] for v in VARIANTS}
        for task in tasks:
            path=Path(task['old_job'])/'B-probabilities.parquet'
            if path.exists():probs['ANNUAL_CONTROL'].append(pd.read_parquet(path))
        baseline=pd.concat(probs['ANNUAL_CONTROL'],ignore_index=True)
        boundary=baseline.loc[baseline.date.dt.year.ne(year)]
        for variant in VARIANTS[1:]:
            a=test.loc[test.kind.eq('ANNUAL_POOL' if variant=='ANNUAL_POOL' else 'QUARTER')].copy()
            a['long_probability']=a.local_probability
            if variant!='QUARTER_LOCAL':
                a['long_probability']=np.nan
                for vintage,idx in a.groupby('vintage').groups.items():
                    c=calibrators.get(str(year)+':'+vintage)
                    if c is not None:
                        if pd.Timestamp(c['available_max'])>=a.loc[idx,'date'].min():raise ValueError('Future pooled calibration')
                        a.loc[idx,'long_probability']=expit(c['slope']*a.loc[idx,'raw_logit']+c['intercept'])
            a['long_auc_source']='calibration';a['long_auc_model_sha256']=a.long_model_sha256
            columns=baseline.columns
            if not set(columns)<=set(a):raise ValueError('Missing branch columns')
            probs[variant]=[pd.concat([a[columns],boundary],ignore_index=True)]
        scores=pd.read_parquet(ORIGINAL/'years'/str(year)/'oracle.parquet')
        for variant in VARIANTS:
            p=pd.concat(probs[variant],ignore_index=True)
            rank=scores.merge(p,on=['date','symbol'],how='left',validate='one_to_one');rank['short_probability']=np.nan
            ranked=select_per_symbol(rank,PerSymbolSelection(oracle_top_n=179,long_top_n=10,
                        min_long_probability=.5,min_long_auc=.5),apply_anti_sl=False)
            s=ranked[ranked.selected].rename(columns={'date':'trade_date'}).copy()
            s['rank']=s['rank'].astype(int);s['oracle_amplitude_rank']=s.oracle_rank;s['entry_year']=year
            s['oracle_batch_id']=plan['models'][str(year)]['oracle_batch'];s['source_run_id']='b-calibration-'+variant+'-'+str(year)
            outputs[variant].append(s)
            sample=ranked[ranked.oracle_rank.le(179)].merge(labels,on=['date','symbol'],how='left',validate='one_to_one')
            good=sample.long.notna()&sample.long_probability.notna()&pd.to_datetime(sample.available).le(pd.Timestamp(min(plan['end'],f'{year}-12-31')))
            for scope,mask in [('POOL',good),('TOP10',good&sample.selected)]:
                z=sample.loc[mask]
                metrics.append(dict(variant=variant,year=year,scope=scope,mean_probability=float(z.long_probability.mean()) if len(z) else None,
                                    **classification_metrics(z.long,z.long_probability)))
    for variant,parts in outputs.items():
        folder=ROOT/'variants'/variant;folder.mkdir(parents=True,exist_ok=True)
        signals=pd.concat(parts,ignore_index=True).sort_values(['trade_date','rank','symbol'])
        signals.to_parquet(folder/'signals.parquet',index=False)
        if variant=='ANNUAL_CONTROL':
            expected=pd.read_parquet(ORIGINAL/'variants/B/signals.parquet')
            pd.testing.assert_frame_equal(signals[['trade_date','symbol','rank','long_probability']].reset_index(drop=True),
                    expected.sort_values(['trade_date','rank','symbol'])[['trade_date','symbol','rank','long_probability']].reset_index(drop=True))
    atomic_json(ROOT/'pooled-calibrators.json',calibrators)
    pd.DataFrame(metrics).to_csv(ROOT/'classification-by-year.csv',index=False)
    pd.concat(label_parts,ignore_index=True).to_parquet(ROOT/'labels.parquet',index=False)
    atomic_json(ROOT/'selection-validation.json',dict(status='PASS',annual_control_identical=True,
                complete_pool_cohort=True,past_labels_only=True,variants=VARIANTS))


def run(workers):
    prepare();plan=base.read(ROOT/'protocol.json');pending=[t['key'] for t in plan['tasks'] if not (ROOT/'jobs'/t['key']/'done.json').exists()]
    active=[];failed=[];(ROOT/'logs').mkdir(exist_ok=True)
    while pending or active:
        while pending and len(active)<workers:
            key=pending.pop(0);stream=(ROOT/'logs'/(key+'.log')).open('ab')
            process=subprocess.Popen([sys.executable,'-X','utf8','-u','-m',__spec__.name,'--phase','worker','--key',key],
                stdout=stream,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            active.append((key,process,stream))
        for item in active[:]:
            key,process,stream=item
            if process.poll() is not None:
                active.remove(item);stream.close()
                if process.returncode:failed.append(key)
        atomic_json(ROOT/'progress.json',dict(status='TRAINING',total=len(plan['tasks']),
                completed=sum((ROOT/'jobs'/t['key']/'done.json').exists() for t in plan['tasks']),
                pending=len(pending),running=[k for k,_,_ in active],failed=failed,
                updated_at_utc=datetime.now(timezone.utc).isoformat()))
        if active:time.sleep(5)
        if failed and not active:raise ValueError('Failed training jobs: '+', '.join(failed))
        if failed:pending=[]
    assemble()
    atomic_json(ROOT/'progress.json',dict(status='MODELS_AND_SELECTIONS_COMPLETED',total=len(plan['tasks']),completed=len(plan['tasks'])))


def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['prepare','worker','assemble','all'],required=True)
    p.add_argument('--key');p.add_argument('--workers',type=int,default=2);a=p.parse_args()
    if a.phase=='prepare':prepare()
    elif a.phase=='worker':worker(a.key)
    elif a.phase=='assemble':assemble()
    else:run(a.workers)


if __name__=='__main__':main()
