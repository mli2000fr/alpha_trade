"""Q051 C + annual EV, offline research, never modify the original inputs."""
import os
for v in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v]='1'
import sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd
from scripts.research import us_b_qualification_20261212 as driver
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest
from scripts.research.q051_modulated_budget_20261130 import ModulatedBudget

R=Path('artifacts/research')
OUT=R/'us_c_ev/20261212-v1'
OUT.mkdir(exist_ok=True,parents=True)
C=R/'us_q051_modulated_budget/20261130-v1'
PROFILE='C_VOL25_20_RECOVERY'
REF=C/'variants'/PROFILE/'cases/Q051_TOP10/result'
STATE=C/f'inputs/{PROFILE}-states.parquet'
SOURCE=driver.archive.ROOT/'inputs/signals-Q051_TOP10.parquet'
EV=R/'us_b_expected_value/20261212-v1'
read=driver.archive.read
CASES=['T0','T1','T2','T3']

def replay(case):
    import backtesting.winner_portfolio_budget as wp
    states=pd.read_parquet(STATE)
    path=OUT/case
    signals=SOURCE if case=='T0' else OUT/f'{case}.parquet'
    assert case in CASES and not (path/'verified.json').exists()
    if case!='T0':
        driver.archive.verify(read(OUT/'selection.json')['inputs'])
    assert read(C/'validation.json')['status']=='PASS'
    assert (states.active==(states.target==.2)).all()
    policies=[]
    def policy(close,*,target,regime,daily_entry):
        assert target is None and not regime and daily_entry
        policies.append(ModulatedBudget(close,states))
        return policies[-1],None
    with patch.dict(driver.CASES,{'B':('Q051_TOP10',4000,20)}),patch.object(wp,'replay_protections',policy):
        driver.run('B',signal_file=signals,output_folder=path)
    assert len(policies)==1
    receipts=pd.DataFrame(policies[0].receipts)
    receipts.to_csv(path/'budget.csv',index=False)
    assert read(path/'protocol.json')['config']==read(REF/'configuration.json')['portfolio']
    if case=='T0':
        pd.testing.assert_frame_equal(pd.read_csv(REF/'trades.csv'),pd.read_csv(path/'trades.csv'))
        pd.testing.assert_frame_equal(pd.read_parquet(REF/'equity-5m.parquet').reset_index(drop=True),
                                      pd.read_parquet(path/'curve.parquet').reset_index(drop=True))
    assert read(path/'progress.json')['done']==1443
    atomic_json(path/'verified.json',dict(case=case,states=digest(STATE),signals=digest(signals),
                policy='C Vol25/20 recovery priority',result='PASS',decisions=len(receipts)))

if __name__=='__main__' and sys.argv[1] in CASES:
    replay(sys.argv[1])

KEY=['date','symbol']
ARCH=R/'us_q051_b_early_sl/20261116-v1'

def year_scores(year):
    import joblib
    from scripts.research import us_q051_feature_groups_20261116 as base
    from common.config_loader import replay_market_registry
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.oracle_path.expected_value import INPUTS,score
    plan=read(ARCH/'protocol.json')
    item=plan['models'][str(year)]
    end=pd.Timestamp(min(plan['end'],f'{year}-12-31'))
    folder=EV/str(year)
    record=read(folder/'done.json')
    assert digest(folder/'models.joblib')==record['models']
    assert INPUTS==read(EV/'plan.json')['features']
    models=joblib.load(folder/'models.joblib')
    assert all(list(m.feature_name_)==INPUTS for m in models.values())
    raw=pd.read_parquet(SOURCE).rename(columns={'trade_date':'date'})
    raw=raw[raw.entry_year==year][KEY+['oracle_rank']].copy()
    assert pd.Timestamp(record['check_known'])<raw.date.min()
    old=read(base.ORIGINAL/'protocol.json')
    bench=pd.read_parquet(item['benchmark'])
    nxt=Path(old['models'][str(year+1)]['benchmark']) if year<2026 else base.FEATURE_2026/'directional/benchmark.parquet'
    add=pd.read_parquet(nxt)
    bench=pd.concat([bench,add[add.date.gt(bench.date.max())]],ignore_index=True)
    cols=INPUTS[:-1]
    with replay_market_registry(base.shared.restore_registry(base.shared.ROOT)):
        calendar=nyse_sessions(pd.Timestamp(item['training_start']).date(),end.date())
        parts=[]
        for task in plan['tasks']:
            if task['year']!=year:continue
            batch=raw[raw.symbol.isin(task['symbols'])]
            if batch.empty:continue
            file=ARCH/'jobs'/task['key']/'testing.parquet'
            assert digest(file)==read(file.parent/'done.json')['outputs'][file.name]
            f=pd.read_parquet(file,columns=KEY+cols)
            match=batch.merge(f,on=KEY,how='left',indicator=True,validate='1:1')
            missing=match.loc[match._merge=='left_only','symbol'].unique()
            parts.append(match[match._merge=='both'].drop(columns='_merge').assign(rebuilt=False))
            if not len(missing):continue
            pieces=[]
            for i,p in enumerate([task['source']]+task['future']):
                assert digest(Path(p))==plan['sources'][p]
                b=pd.read_parquet(p)
                if i:b=b[b.date.gt(item['training_end'])]
                pieces.append(b[b.symbol.isin(missing)&b.date.le(end)])
            bars=base.repair_bars(pd.concat(pieces,ignore_index=True))
            for symbol,g in bars.groupby('symbol'):
                panel=base.common_panel(g,bench,calendar)
                want=match[(match.symbol==symbol)&(match._merge=='left_only')][KEY+['oracle_rank']]
                add=want.merge(panel[KEY+cols],on=KEY,validate='1:1')
                if len(add)!=len(want):
                    print('Incomplete',year,symbol,len(want)-len(add),flush=True)
                parts.append(add.assign(rebuilt=True))
    data=pd.concat(parts,ignore_index=True)
    assert not data.duplicated(KEY).any()
    original=pd.read_parquet(folder/'scores.parquet')
    check=data.drop(columns='oracle_rank').merge(original[KEY+['oracle_rank','ev']],on=KEY,validate='1:1')
    np.testing.assert_allclose(score(models,check).ev,check.ev,atol=1e-10,rtol=0)
    result=pd.concat([data,score(models,data)],axis=1)
    result.to_parquet(OUT/f'scores-{year}.parquet',index=False)
    print(year,len(raw),len(result),len(check),int(data.rebuilt.sum()),flush=True)

def assemble():
    files=[SOURCE,STATE]+[OUT/f'scores-{y}.parquet' for y in range(2021,2027)]
    scores=pd.concat([pd.read_parquet(f) for f in files[2:]],ignore_index=True)
    raw=pd.read_parquet(SOURCE)
    dates=pd.read_parquet(STATE)
    a=raw.merge(scores[KEY+['oracle_rank','ev']].rename(columns={'date':'trade_date'}),
                on=['trade_date','symbol','oracle_rank'],how='left',validate='1:1')
    a['alert']=a.trade_date.map(dates.active)
    if a.ev.isna().any():
        a[a.ev.isna()].to_csv(OUT/'missing.csv',index=False)
        raise ValueError(f'{a.ev.isna().sum()} missing predictions')
    assert a.alert.notna().all() and len(a)==9890
    assert a.trade_date.map(dates.qualified).all()
    a['order']=a.sort_values(['trade_date','ev','oracle_rank','symbol'],ascending=[True,False,True,True]).groupby('trade_date').cumcount()+1
    a.to_parquet(OUT/'audit.parquet',index=False)
    methods={}
    for case in CASES[1:]:
        sel=a[a.ev>=0].copy() if case=='T2' else a.copy()
        change=sel.alert if case=='T3' else np.ones(len(sel),bool)
        sel.loc[change,'rank']=sel.loc[change,'order']
        assert not sel.duplicated(['trade_date','rank']).any()
        methods[case]=dict(count=len(sel),changed=int((sel['rank']!=a.loc[sel.index,'rank']).sum()),
                           dates=sel.trade_date.nunique(),active_signals=int(sel.alert.sum()))
        path=OUT/f'{case}.parquet'
        sel[raw.columns].sort_values(['trade_date','rank']).to_parquet(path,index=False)
        files.append(path)
    atomic_json(OUT/'selection.json',dict(methods=methods,inputs={str(f):digest(f) for f in files},
        original=len(raw),policy='C TOP10 long. T1 EV order, T2 EV nonnegative no refill, T3 EV only in C alert at J.'))
    print(methods)

if __name__=='__main__' and sys.argv[1]=='prepare':
    for y in range(2021,2027):
        if not (OUT/f'scores-{y}.parquet').exists():year_scores(y)
    assemble()
