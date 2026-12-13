"""Paired slate comparison. Frozen annual B, first half fits, second half qualifies."""
import pandas as pd
import numpy as np
from scipy.special import expit, logit
from scipy.optimize import minimize
from sklearn.metrics import roc_auc_score
from scripts.research.us_b_qualification_20261212 import ROOT, archive, atomic_json, digest
from scripts.research.us_b_calibration_refresh_20261205 import ROOT as SOURCE, ORIGINAL

KEY = ['date','symbol']
METHODS = ['RAW','MONO','QUAL']
PLAN = dict(fit='Annual raw B29, through Y-2. Archived causal TOP179.',
            calibration='Y-1, labels mature before July 1. Nonnegative slope per stock, L2 penalty 10 toward pooled fit.',
            qualification='Y-1 July onward, OPEN11 mature before Y. Require n>=20, >=5 per class, AUC>=0.50. No promotion.',
            count='Use number admitted daily by B before portfolio. Unchanged first signal at each annual boundary.',
            methods=METHODS, audit='Annual holdout for evaluation only. No test label in admission.',
            source=digest(SOURCE/'protocol.json'))

def coefficients(group, prior, penalty):
    x = group.logit.to_numpy()
    y = group.y.to_numpy()
    def objective(theta):
        z = theta[0]*x + theta[1]
        delta = theta-prior
        residual = expit(z)-y
        loss = np.sum(np.logaddexp(0,z)-y*z) + .5*penalty*(delta@delta)
        return loss, np.array([x@residual, residual.sum()])+penalty*delta
    fit = minimize(objective, prior, jac=True, bounds=[(0,None),(None,None)],method='L-BFGS-B')
    if not fit.success:
        raise ValueError(fit.message)
    return fit.x

def augment(frame, calibration, year):
    split = pd.Timestamp(year-1,7,1)
    first = calibration[calibration.available.lt(split)]
    second = calibration[calibration.date.ge(split)].copy()
    if not (first.available.max()<second.date.min() and second.available.max()<frame.date.min()):
        raise ValueError('Overlap')
    prior = coefficients(first, np.array([1.,logit(first.y.mean())]),1)
    params = {symbol:coefficients(part, prior, 10.) for symbol,part in first.groupby('symbol')}
    slopes = {s:v[0] for s,v in params.items()}
    offsets = {s:v[1] for s,v in params.items()}
    def predict(data, raw):
        a = data.symbol.map(slopes).fillna(prior[0])
        b = data.symbol.map(offsets).fillna(prior[1])
        return expit(a*raw+b)
    second['score'] = predict(second,second.logit)
    checks = {}
    for symbol,g in second.groupby('symbol'):
        if len(g)>=20 and min(g.y.sum(),len(g)-g.y.sum())>=5 and g.score.nunique()>1:
            checks[symbol] = roc_auc_score(g.y,g.score)
    frame['RAW'] = expit(frame.raw_logit)
    frame['MONO'] = predict(frame,frame.raw_logit)
    frame['QUAL'] = frame.MONO
    frame['independent_auc'] = frame.symbol.map(checks)
    return dict(year=year,calibration_rows=len(first),qualification_rows=len(second),prior=prior.tolist(),
                through=str(second.available.max()),qualified=sum(x>=.5 for x in checks.values()),measured=len(checks))

def load_year(year, plan):
    parts = {k:[] for k in ('calibration','test','labels')}
    for task in plan['tasks']:
        if task['year']!=year:
            continue
        folder = SOURCE/'jobs'/task['key']
        receipt = archive.read(folder/'done.json')
        for name,rows in parts.items():
            path = folder/f'{name}.parquet'
            if receipt['status']!='PASS' or digest(path)!=receipt['outputs'][path.name]:
                raise ValueError(path)
            data = pd.read_parquet(path)
            if not data.empty:
                rows.append(data)
    cal, scores, labels = [pd.concat(v, ignore_index=True) for v in parts.values()]
    cal = cal[cal.vintage.eq(f'A:{year}')]
    scores = scores[scores.vintage.eq(f'A:{year}')]
    pool = ORIGINAL/'years'/str(year)/'pool.parquet'
    if digest(pool)!=plan['sources'][str(pool)]:
        raise ValueError(pool)
    frame = pd.read_parquet(pool).sort_values(['date','proba_extreme','symbol'],ascending=[True,False,True])
    frame['oracle_rank'] = frame.groupby('date').cumcount()+1
    frame = frame.merge(scores,on=KEY,validate='1:1')
    if not pd.to_datetime(frame.long_auc_available_date).lt(frame.date).all():
        raise ValueError('Score not available at decision')
    return frame,cal,labels

def ranked(frame,score):
    result = frame.sort_values(['date',score,'oracle_rank','symbol'],ascending=[True,False,True,True])
    return result.assign(rank=result.groupby('date').cumcount()+1)

def main():
    atomic_json(ROOT/'score-plan.json',PLAN)
    baseline = pd.read_parquet(archive.ROOT/'inputs/signals-B.parquet')
    plan = archive.read(SOURCE/'protocol.json')
    outputs = {method:[] for method in METHODS}
    diagnostics = []
    panels = []
    for year in range(2021,2027):
        frame,cal,labels = load_year(year,plan)
        old = baseline.loc[baseline.entry_year.eq(year)].copy()
        boundary = old[old.trade_date.dt.year.lt(year)]
        control = old[old.trade_date.dt.year.eq(year)]
        frame['B'] = frame.local_probability
        ordered = ranked(frame,'B')
        retained = ordered[ordered['rank'].le(10)&ordered.B.gt(.5)&ordered.long_auc.ge(.5)]
        if set(zip(retained.date,retained.symbol))!=set(zip(control.trade_date,control.symbol)):
            raise ValueError(f'Control mismatch {year}')
        diagnostics.append(augment(frame,cal,year))
        frame['n'] = frame.date.map(control.groupby('trade_date').size()).fillna(0)
        frame['keep_B'] = frame.index.isin(retained.index)
        for method in METHODS:
            candidate = ranked(frame,method)
            candidate = candidate[candidate['rank'].le(candidate.n)]
            if method=='QUAL':
                candidate = candidate[candidate.independent_auc.ge(.5)]
            frame['keep_'+method] = frame.index.isin(candidate.index)
            rows = candidate.rename(columns={'date':'trade_date'}).copy()
            rows['long_probability'] = rows[method]
            rows['side'] = 'long'
            rows['selected'] = True
            rows['selection_probability'] = rows[method]
            rows['entry_year'] = year
            rows['oracle_batch_id'] = plan['models'][str(year)]['oracle_batch']
            rows['source_run_id'] = f'paired-{method}-{year}'
            cols = ['trade_date','symbol','rank','proba_extreme','oracle_rank','long_probability','side','selected',
                    'selection_probability','entry_year','oracle_batch_id','source_run_id']
            outputs[method].extend([boundary[cols],rows[cols]])
        # Outcomes enter only after every slate is frozen.
        keys = KEY+['oracle_rank','B','RAW','MONO','independent_auc','long_auc','n','keep_B','keep_RAW','keep_MONO','keep_QUAL']
        panels.append(frame[keys].merge(labels,on=KEY,how='left',validate='1:1'))
        print(diagnostics[-1],flush=True)
    for method,frames in outputs.items():
        selection=pd.concat(frames,ignore_index=True)
        if selection.duplicated(['trade_date','symbol']).any():
            raise ValueError(method)
        selection.to_parquet(ROOT/f'{method}.parquet',index=False)
        print(method,len(selection))
    pd.concat(panels,ignore_index=True).to_parquet(ROOT/'paired.parquet',index=False)
    atomic_json(ROOT/'qualification.json',dict(years=diagnostics,control_verified=True))

if __name__=='__main__':
    main()
