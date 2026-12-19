"""Economic ranking after Oracle. No live model or trading state is updated."""
from pathlib import Path
import sys
import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from scripts.research import us_b_qualification_20261212 as driver
from scripts.research.us_b_scores_20261212 import ranked, KEY, digest, atomic_json, archive

ROOT = Path('artifacts/research/us_b_expected_value/20261212-v1')
DATA = archive.ANTI
PANEL = driver.ROOT/'paired.parquet'
BASE = archive.ROOT/'inputs/signals-B.parquet'
INPUTS = archive.read(driver.ROOT/'pooled/protocol.json')['inputs']
VARIANTS = ('RERANK','GATE','EV')
OPTIONS = dict(n_estimators=80,max_depth=3,num_leaves=8,learning_rate=.04,
               min_child_samples=500,reg_lambda=2.,verbosity=-1,random_state=42,
               n_jobs=1,deterministic=True,force_col_wise=True)


def outcome(opens,lows,sl=.05,fee=.0008):
    """Rows run from entry open to open11 inclusive. Low of exit day is unused."""
    entry = opens[:,0]
    stop = entry*(1-sl)
    hit = lows[:,:10]<=stop[:,None]
    first = hit.argmax(axis=1)
    sale = np.where(hit.any(axis=1),np.minimum(stop,opens[np.arange(len(entry)),first]),opens[:,10])
    return (sale*(1-fee)-entry*(1+fee))/(entry*(1+fee))


def labels(g,calendar,breaks):
    from modelFactory.oracle_path.directional import labels as native, Settings
    contract = Settings(horizon_sessions=10)
    if contract.stop_loss_pct!=.05 or contract.fee_per_leg!=.0008:
        raise ValueError('Different fee/stop contract')
    y = native(g,calendar,contract,breaks)
    z = g.set_index('date').reindex(calendar)
    adjustment = z.adj_close.fillna(z.close)/z.close
    def windows(field):
        return np.lib.stride_tricks.sliding_window_view((z[field]*adjustment).to_numpy(float)[1:],11)
    with np.errstate(divide='ignore',invalid='ignore'):
        values = outcome(windows('open'),windows('low'))
    ok = y.long.notna().to_numpy()
    if not np.isfinite(values[ok]).all() or not np.array_equal(values[ok]>0,y.long.to_numpy()[ok]):
        raise ValueError('Inconsistent economic label')
    return y.assign(net=values).loc[ok,['date','available','net','long']]


def prepare(year):
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.oracle.security_continuity import load_security_discontinuities
    from common.config_loader import replay_market_registry
    from scripts.research import us_q051_feature_groups_20261116 as base
    plan = archive.read(DATA/'protocol.json')
    item = plan['models'][str(year)]
    with replay_market_registry(base.shared.restore_registry(base.shared.ROOT)):
        calendar = nyse_sessions(pd.Timestamp(item['training_start']).date(),pd.Timestamp(item['training_end']).date())
    breaks = load_security_discontinuities()
    past,tests = [],[]
    for task in plan['tasks']:
        if task['year']!=year:
            continue
        folder = DATA/'jobs'/task['key']
        done = archive.read(folder/'done.json')
        archive.verify({str(folder/f):done['outputs'][f] for f in ('training.parquet','testing.parquet')})
        archive.verify({task['source']:plan['sources'][task['source']]})
        train = pd.read_parquet(folder/'training.parquet',columns=KEY+INPUTS[:-1])
        tests.append(pd.read_parquet(folder/'testing.parquet',columns=KEY+INPUTS[:-1]))
        if train.empty:
            continue
        bars = base.repair_bars(pd.read_parquet(task['source']))
        parts = [labels(g,calendar,breaks.get(s,())).assign(symbol=s)
                 for s,g in bars[bars.symbol.isin(train.symbol.unique())].groupby('symbol')]
        past.append(train.merge(pd.concat(parts),on=KEY,validate='1:1'))
    path = DATA/'years'/str(year)/'oof-pool.parquet'
    archive.verify({str(path):plan['sources'][str(path)]})
    pool = pd.read_parquet(path).sort_values(['date','proba_extreme','symbol'],ascending=[True,False,True])
    pool['oracle_rank'] = pool.groupby('date').cumcount()+1
    history = pd.concat(past,ignore_index=True).merge(pool,on=KEY,validate='1:1')
    a = pd.read_parquet(PANEL,columns=KEY+['oracle_rank','n','keep_B','B'])
    a = a[a.date.dt.year.eq(year)].copy()
    test = a.merge(pd.concat(tests,ignore_index=True),on=KEY,validate='1:1')
    if len(test)!=len(a) or history.oracle_rank.max()>179 or history.available.max()>=test.date.min():
        raise ValueError('Chronology or common universe')
    return history,test


def expected(prob,gain,loss):
    return prob*gain-(1-prob)*loss


def fit_year(year):
    from lightgbm import LGBMClassifier,LGBMRegressor
    from sklearn.metrics import roc_auc_score
    history,test = prepare(year)
    holdout = sorted(history.date.unique())[-126]
    fit = history.loc[history.available.lt(holdout)]
    check = history.loc[history.date.ge(holdout)]
    if fit.available.max()>=check.date.min():
        raise ValueError('Unpurged fit')
    models = {}
    for name,obj,part in [('prob',LGBMClassifier,fit),('gain',LGBMRegressor,fit[fit.net.gt(0)]),
                          ('loss',LGBMRegressor,fit[fit.net.le(0)])]:
        target = part.long if name=='prob' else part.net.abs()
        models[name] = obj(**OPTIONS).fit(part[INPUTS],target)
    def predict(x):
        cols = x[INPUTS]
        prob = models['prob'].predict_proba(cols)[:,1]
        gain,loss = [models[k].predict(cols).clip(min=0.) for k in ('gain','loss')]
        return x.assign(prob=prob,gain=gain,loss=loss,ev=expected(prob,gain,loss))
    valid = predict(check)
    scored = predict(test)
    if not np.isfinite(scored[['prob','gain','loss','ev']]).all().all():
        raise ValueError('Nonfinite predictions')
    folder = ROOT/str(year)
    folder.mkdir(exist_ok=True,parents=True)
    joblib.dump(models,folder/'models.joblib')
    scored[KEY+['oracle_rank','n','keep_B','B','prob','gain','loss','ev']].to_parquet(folder/'scores.parquet',index=False)
    receipt = dict(year=year,train=len(fit),wins=int(fit.long.sum()),check=len(check),test=len(scored),
        first=str(fit.date.min()),known=str(fit.available.max()),check_start=str(check.date.min()),
        check_known=str(check.available.max()),test_start=str(test.date.min()),
        auc=roc_auc_score(valid.long,valid.prob),ev_ic=valid.ev.corr(valid.net,method='spearman'),
        check_mean=valid.net.mean(),check_prediction=valid.ev.mean(),
        scores=digest(folder/'scores.parquet'),models=digest(folder/'models.joblib'))
    atomic_json(folder/'done.json',receipt)
    print(year,len(fit),len(test),receipt['ev_ic'],flush=True)


def selections(frame):
    b = ranked(frame[frame.keep_B].copy(),'ev')
    all_names = ranked(frame,'ev')
    return {'RERANK':b,'GATE':b[b.ev.gt(0)],'EV':all_names[all_names['rank'].le(all_names.n)]}


def assemble():
    plan = archive.read(ROOT/'plan.json')
    archive.verify(plan['sources'])
    frames = []
    for year in range(2021,2027):
        folder = ROOT/str(year)
        done = archive.read(folder/'done.json')
        archive.verify({str(folder/'scores.parquet'):done['scores'],str(folder/'models.joblib'):done['models']})
        frames.append(pd.read_parquet(folder/'scores.parquet'))
    frame = pd.concat(frames,ignore_index=True)
    baseline = pd.read_parquet(BASE)
    boundary = baseline[baseline.trade_date.dt.year.ne(baseline.entry_year)]
    for name,rows in selections(frame).items():
        frame['keep_'+name] = frame.index.isin(rows.index)
        selected = rows.rename(columns={'date':'trade_date','B':'long_probability'}).copy()
        selected['side'] = 'long'
        selected['selected'] = True
        selected['entry_year'] = selected.trade_date.dt.year
        selected['selection_probability'] = selected.prob
        cols = ['trade_date','symbol','rank','long_probability','side','selected','selection_probability','entry_year']
        full = pd.concat([selected[cols],boundary[cols]],ignore_index=True).sort_values(['trade_date','rank'])
        if full.duplicated(['trade_date','symbol']).any():
            raise ValueError('Duplicate')
        if name!='GATE':
            pd.testing.assert_series_equal(full.groupby('trade_date').size(),baseline.groupby('trade_date').size())
        if name=='RERANK' and set(zip(full.trade_date,full.symbol))!=set(zip(baseline.trade_date,baseline.symbol)):
            raise ValueError('Different B')
        full.to_parquet(ROOT/f'{name}.parquet',index=False)
        print(name,len(full),flush=True)
    frame.to_parquet(ROOT/'panel.parquet',index=False)


def freeze():
    ROOT.mkdir(exist_ok=True,parents=True)
    audit = archive.read(DATA/'oracle-oof-causality.json')
    if any(pd.Timestamp(r[k])>=pd.Timestamp(r['first']) for r in audit['folds'] for k in ('train_available_max','val_available_max')):
        raise ValueError('Oracle OOF chronology')
    sources = [PANEL,BASE,DATA/'protocol.json',DATA/'oracle-oof-causality.json',Path(__file__),Path(driver.__file__)]
    plan = dict(features=INPUTS,options=OPTIONS,protocol='Three annual heads, Y holdout. Last 126 historical dates for diagnosis only. Open11 purged.',
        primary='RERANK: same B admissions, order by net expectation. No other change.',
        diagnostics=['GATE: RERANK plus ev>0, no refill','EV: replace B by EV on common candidates, daily count fixed'],
        boundary='Carry first annual slate from B, no score on boundary.',
        sources={str(f):digest(f) for f in sources})
    if (ROOT/'plan.json').exists() and archive.read(ROOT/'plan.json')!=plan:
        raise ValueError('Protocol changed')
    atomic_json(ROOT/'plan.json',plan)


def replay(case):
    if case not in VARIANTS:
        raise ValueError(case)
    # Native B config and archived quotes. Only replace the selection input.
    archive.verify(archive.read(ROOT/'plan.json')['sources'])
    if (ROOT/case/'validated.json').exists():
        raise ValueError('Already published')
    driver.run('B',signal_file=ROOT/f'{case}.parquet',output_folder=ROOT/case)


if __name__=='__main__':
    with threadpool_limits(limits=1):
        for arg in sys.argv[1:]:
            if arg=='freeze': freeze()
            elif arg=='assemble': assemble()
            elif arg in VARIANTS: replay(arg)
            else:
                archive.verify(archive.read(ROOT/'plan.json')['sources'])
                fit_year(int(arg))
