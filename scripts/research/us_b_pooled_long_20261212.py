"""One logistic model per year on the past Oracle OOF pool with the B29 feature set."""
from pathlib import Path
import joblib
import pandas as pd
import numpy as np
from threadpoolctl import threadpool_limits
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from scipy.special import expit
from scripts.research.us_b_scores_20261212 import ROOT, SOURCE, KEY, archive, atomic_json, digest, ranked, coefficients
from scripts.research import us_q051_feature_groups_20261116 as base
from common.config_loader import replay_market_registry
from modelFactory.oracle.build_labels import nyse_sessions
from modelFactory.oracle.security_continuity import load_security_discontinuities
from modelFactory.oracle_path.directional import labels, Settings

DATA = archive.ANTI
OUT = ROOT/'pooled'
FEATURES = archive.read(SOURCE/'protocol.json')['features']
INPUTS = FEATURES+['oracle_rank']

def load(plan, year):
    item = plan['models'][str(year)]
    with replay_market_registry(base.shared.restore_registry(base.shared.ROOT)):
        calendar = nyse_sessions(pd.Timestamp(item['training_start']).date(),pd.Timestamp(item['training_end']).date())
    breaks = load_security_discontinuities()
    past = []
    tests = []
    for task in plan['tasks']:
        if task['year']!=year:
            continue
        folder = DATA/'jobs'/task['key']
        done = archive.read(folder/'done.json')
        archive.verify({str(folder/f):done['outputs'][f] for f in ('training.parquet','testing.parquet')})
        archive.verify({task['source']:plan['sources'][task['source']]})
        train = pd.read_parquet(folder/'training.parquet',columns=KEY+FEATURES)
        tests.append(pd.read_parquet(folder/'testing.parquet',columns=KEY+FEATURES))
        if train.empty:
            continue
        bars = base.repair_bars(pd.read_parquet(task['source']))
        outcomes = []
        for symbol,g in bars[bars.symbol.isin(train.symbol.unique())].groupby('symbol'):
            y = labels(g,calendar,Settings(horizon_sessions=10),breaks.get(symbol,()))
            outcomes.append(y[['date','available','long']].assign(symbol=symbol))
        past.append(train.merge(pd.concat(outcomes),on=KEY,validate='1:1'))
    path = DATA/'years'/str(year)/'oof-pool.parquet'
    archive.verify({str(path):plan['sources'][str(path)]})
    pool = pd.read_parquet(path).sort_values(['date','proba_extreme','symbol'],ascending=[True,False,True])
    pool['oracle_rank'] = pool.groupby('date').cumcount()+1
    history = pd.concat(past,ignore_index=True).merge(pool,on=KEY,validate='1:1').dropna(subset=['long','available'])
    return history, pd.concat(tests,ignore_index=True)

def fit_year(plan, year, panel):
    history, features = load(plan,year)
    dates = sorted(history.date.unique())
    left, right = dates[-252],dates[-126]
    fit = history.loc[history.available.lt(left)]
    cal = history.loc[history.date.ge(left)&history.available.lt(right)].copy()
    check = history.loc[history.date.ge(right)].copy()
    test = panel[panel.date.dt.year.eq(year)].merge(features,on=KEY,validate='1:1',how='left',indicator=True)
    if not test._merge.eq('both').all() or not (fit.available.max()<cal.date.min() and
            cal.available.max()<check.date.min() and check.available.max()<test.date.min()):
        raise ValueError(f'Coverage or time overlap {year}')
    model = make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),
                          LogisticRegression(C=1.,max_iter=500))
    lo,hi = fit[INPUTS].quantile(.01),fit[INPUTS].quantile(.99)
    def x(data):
        return data[INPUTS].clip(lo,hi,axis=1)
    model.fit(x(fit),fit.long)
    cal['logit'] = model.decision_function(x(cal))
    cal['y'] = cal.long
    a,b = coefficients(cal,np.array([1.,0.]),1.)
    test['pooled_logit'] = model.decision_function(x(test))
    test['POOL'] = expit(a*test.pooled_logit+b)
    joblib.dump(dict(model=model,lo=lo,hi=hi,slope=a,intercept=b),OUT/f'{year}.joblib')
    result = dict(year=year,train=len(fit),calibrate=len(cal),check=len(check),test=len(test),
        fit_through=str(fit.available.max()),calibrate_through=str(cal.available.max()),checked_through=str(check.available.max()),
        slope=a,intercept=b,check_auc=roc_auc_score(check.long,model.decision_function(x(check))))
    atomic_json(OUT/f'{year}.json',result)
    print(result,flush=True)
    return test

def main():
    OUT.mkdir(exist_ok=True)
    plan = archive.read(DATA/'protocol.json')
    audit = archive.read(DATA/'oracle-oof-causality.json')
    if any(pd.Timestamp(r[k])>=pd.Timestamp(r['first']) for r in audit['folds'] for k in ('train_available_max','val_available_max')):
        raise ValueError('Oracle OOF chronology')
    atomic_json(OUT/'protocol.json',dict(inputs=INPUTS,model='Logistic C=1, standardized, training p1/p99 clip',
        split='OOF until last 252 dates, next 126 Platt monotone, last 126 independent diagnosis. Purge on open11.',
        selection='Common B candidate support, same daily count. Sort raw pooled logit. Boundary signals from B.',
        source_hash=digest(DATA/'protocol.json')))
    paired = pd.read_parquet(ROOT/'paired.parquet',columns=KEY+['oracle_rank','n'])
    baseline = pd.read_parquet(archive.ROOT/'inputs/signals-B.parquet')
    boundary = baseline[baseline.trade_date.dt.year.ne(baseline.entry_year)]
    frames = []
    for year in range(2021,2027):
        path = OUT/f'{year}.parquet'
        if not path.exists():
            batch = fit_year(plan,year,paired)
            batch[KEY+['oracle_rank','n','pooled_logit','POOL']].to_parquet(path,index=False)
        frames.append(pd.read_parquet(path))
    scores = pd.concat(frames,ignore_index=True)
    ordered = ranked(scores,'pooled_logit')
    rows = ordered[ordered['rank'].le(ordered.n)].rename(columns={'date':'trade_date'}).copy()
    rows['entry_year'] = rows.trade_date.dt.year
    rows['side'] = 'long'
    rows['selected'] = True
    rows['long_probability'] = rows.POOL
    rows['selection_probability'] = rows.POOL
    cols = ['trade_date','symbol','rank','long_probability','side','selected','selection_probability','entry_year']
    merged = pd.concat([rows[cols],boundary[cols]],ignore_index=True).sort_values(['trade_date','rank'])
    if len(merged)!=len(baseline) or merged.duplicated(['trade_date','symbol']).any():
        raise ValueError('Paired slate')
    scores['keep_POOL'] = scores.index.isin(rows.index)
    scores.to_parquet(OUT/'scores.parquet',index=False)
    merged.to_parquet(ROOT/'POOL.parquet',index=False)

if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
