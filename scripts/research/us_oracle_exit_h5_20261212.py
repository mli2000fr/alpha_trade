"""P1. Isolated B and C daily-entry replays with one optional exit at open6."""
import os
for v in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v]='1'
import sys
from pathlib import Path
from contextlib import ExitStack
from unittest.mock import patch
import numpy as np
import pandas as pd
from scripts.research import us_b_qualification_20261212 as driver
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest
from scripts.research.q051_modulated_budget_20261130 import ModulatedBudget
from scripts.research.us_b_reconcile_20261212 import check

R=Path('artifacts/research')
OUT=R/'us_oracle_exit_h5/20261212-v1'
OUT.mkdir(exist_ok=True,parents=True)
STATE=R/'us_q051_modulated_budget/20261130-v1/inputs/C_VOL25_20_RECOVERY-states.parquet'
INPUTS=driver.archive.ROOT/'inputs'
read=driver.archive.read
REF={'B': R/'us_b_expected_value/20261212-v1/B','C':R/'us_c_ev/20261212-v1/T0'}
CASES={f'T{i}':('BC'[i//3],(0,179,358)[i%3]) for i in range(6)}

def replay(case):
    import backtesting.winner_portfolio_budget as wp
    profile,threshold=CASES[case]
    source='B' if profile=='B' else 'Q051_TOP10'
    signal=INPUTS/f'signals-{source}.parquet'
    path=OUT/case
    assert not (path/'verified.json').exists()
    states=pd.read_parquet(STATE)
    policies=[]
    def policy(close,*,target,regime,daily_entry):
        assert target is None and not regime and daily_entry
        policies.append(ModulatedBudget(close,states))
        return policies[-1],None
    with ExitStack() as stack:
        stack.enter_context(patch.dict(driver.CASES,{'B':(source,4000,20)}))
        if profile=='C':
            stack.enter_context(patch.object(wp,'replay_protections',policy))
        if threshold:
            hook=install_exit(stack,profile,threshold,path)
        driver.run('B',signal_file=signal,output_folder=path)
    if profile=='C':
        assert len(policies)==1
        pd.DataFrame(policies[0].receipts).to_csv(path/'budget.csv',index=False)
    assert read(path/'protocol.json')['config']==read(REF[profile]/'protocol.json')['config']
    if not threshold:
        pd.testing.assert_frame_equal(pd.read_csv(REF[profile]/'trades.csv'),pd.read_csv(path/'trades.csv'))
        pd.testing.assert_frame_equal(pd.read_parquet(REF[profile]/'curve.parquet'),pd.read_parquet(path/'curve.parquet'))
    else:
        hook.validate()
    assert read(path/'progress.json')['done']==1443
    balance=check(path)
    atomic_json(path/'verified.json',dict(case=case,profile=profile,rank_limit=threshold,
        signals=digest(signal),balance=balance,status='PASS'))

def prepare(profile):
    b=profile=='B'
    base=R/'us_q051_feature_groups/20261116-lot1' if b else driver.archive.BASE
    hashes=read(base/'protocol.json')['sources'] if b else read(base/'inputs/manifest.json')['files']
    raw=pd.read_parquet(INPUTS/('signals-B.parquet' if b else 'signals-Q051_TOP10.parquet'))
    sources={}
    pieces=[]
    for year in range(2021,2027):
        file=base/'years'/str(year)/'oracle.parquet' if b else base/'inputs/rankings'/f'{year}.parquet'
        sources[str(file)]=digest(file)
        assert sources[str(file)]==hashes[str(file) if b else str(file.relative_to(base/'inputs'))]
        f=pd.read_parquet(file,columns=['date','symbol','proba_extreme','model_available_date','model_sha256']
                          +([] if b or year==2026 else ['oracle_rank']))
        assert not f.duplicated(['date','symbol']).any()
        assert np.isfinite(f.proba_extreme).all() and (pd.to_datetime(f.model_available_date)<f.date).all()
        assert f.groupby('date').size().between(358,1790).all()
        f=f.sort_values(['date','proba_extreme','symbol'],ascending=[True,False,True])
        ranks=f.groupby('date').cumcount()+1
        if 'oracle_rank' in f:assert f.oracle_rank.eq(ranks).all()
        f['oracle_rank']=ranks
        entries=raw.loc[raw.entry_year==year].rename(columns={'trade_date':'date'})
        joined=entries.merge(f,on=['date','symbol','model_sha256','oracle_rank'],validate='1:1')
        assert len(joined)==len(entries),(year,len(joined),len(entries))
        np.testing.assert_allclose(joined.proba_extreme_x,joined.proba_extreme_y,atol=1.e-10,rtol=0.)
        pieces.append(f.loc[f.symbol.isin(raw.symbol.unique()),['date','symbol','oracle_rank']])
        print(profile,year,len(entries),f.date.nunique(),flush=True)
    m=pd.concat(pieces).pivot(index='date',columns='symbol',values='oracle_rank')
    sessions=pd.read_parquet(STATE).index
    calendar=sessions[(sessions>=pd.Timestamp('2020-12-31'))&(sessions<pd.Timestamp('2026-10-01'))]
    assert m.index.equals(calendar) and len(m)==1443
    file=OUT/f'{profile}-ranks.parquet'
    m.to_parquet(file)
    atomic_json(OUT/f'{profile}-ranks.json',dict(archives=sources,sha256=digest(file),entries=len(raw)))

if __name__=='__main__' and sys.argv[1] in ('B','C'):
    prepare(sys.argv[1])

class H5Exit:
    def __init__(self,profile,threshold,path):
        ranks=OUT/f'{profile}-ranks.parquet'
        assert read(OUT/f'{profile}-ranks.json')['sha256']==digest(ranks)
        self.matrix=pd.read_parquet(ranks)
        self.calendar=self.matrix.index.append(pd.DatetimeIndex(['2026-10-01']))
        self.idx={x.date():i for i,x in enumerate(self.calendar)}
        self.threshold,self.path=threshold,path
        self.log={}
        self.orders=set()

    def at_close(self,run):
        from backtesting.winner_intraday import ReplayBroker,regular_bounds,aware
        state=run.state
        if not state.get('first_fill_at') or not any(x['remaining'] for x in state['lots']):
            return False
        day=run.now.date()
        entry=aware(state['first_fill_at']).date()
        pos=self.idx[day]
        if pos-self.idx[entry]!=4 or pos+1>=len(self.calendar):
            return False
        assert isinstance(run.broker,ReplayBroker) and run.now==regular_bounds(day)[1]
        cid=state['campaign_id']
        assert cid not in self.log and not run.pending()
        # Only the closing rank of this session. Missing is not a negative forecast.
        rank=self.matrix.at[pd.Timestamp(day),state['symbol']]
        sell=bool(pd.notna(rank) and rank>self.threshold)
        self.log[cid]=dict(campaign_id=cid,symbol=state['symbol'],entry=str(entry),
                           decision=str(run.now),rank=rank,sell=sell,cut=self.threshold)
        if not sell:return False
        submitted=run.submit_deadline_exit(validity='opg',timing='MOO')
        op=state['operations'][-1]
        assert submitted and op['action']=='EXIT' and op['status']=='SUBMITTED'
        self.orders.add(op['key'])
        return True

    def validate(self):
        log=pd.DataFrame(self.log.values())
        log.to_csv(self.path/'review.csv',index=False)
        t=pd.read_csv(self.path/'trades.csv')
        bought=pd.to_datetime(t.entry_date,utc=True).dt.date.map(self.idx)
        sold=pd.to_datetime(t.exit_date,utc=True).dt.date.map(self.idx)
        assert bought.notna().all() and sold.notna().all()
        due=t.exit_reason.eq('ORACLE_H5_OPEN6')
        assert set(t.loc[due,'campaign_id'])==set(log.loc[log.sell,'campaign_id'])==set(
            t.loc[(sold-bought==5)&t.exit_reason.str.contains('OPEN6'),'campaign_id'])
        assert due.sum()==log.sell.sum()==len(self.orders)
        assert (sold[due]-bought[due]==5).all()
        assert set(t.loc[sold-bought>=5,'campaign_id']).issubset(self.log)
        assert (sold[t.exit_reason.eq('HORIZON_OPEN')]-bought[t.exit_reason.eq('HORIZON_OPEN')]==10).all()
        from common.config_loader import replay_market_registry
        from common.winner_pyramiding import regular_bounds
        with replay_market_registry(driver.archive.witness.shared.restore_registry(driver.archive.BASE)):
            for ts in pd.to_datetime(t.loc[due,'exit_date'],utc=True).unique():
                assert ts==regular_bounds(ts.date())[0]
        print('H5 observed, exits, missing',len(log),int(due.sum()),int(log['rank'].isna().sum()))

def install_exit(stack,profile,threshold,path):
    import scripts.research.b_targeted_protection_20261210 as research
    import backtesting.winner_intraday as replay_engine
    rule=H5Exit(profile,threshold,path)
    fast=research.fast_deadline_runtime
    def runtime(native):
        class AtClose(fast(native)):
            def deadline(self):
                # The native replay disables new entries for the final reconciliation,
                # after processing stops including daily OHLC fallback. Queue for next open.
                if not self.config.winner_pyramiding.enabled and rule.at_close(self):
                    return True
                return super().deadline()
        return AtClose
    native_close=replay_engine.ReplayBroker.close
    def close(book,symbol,quantity,price,order_id,reason,*,parent=None):
        if order_id in rule.orders:
            assert reason=='HORIZON_OPEN'
            reason='ORACLE_H5_OPEN6'
        return native_close(book,symbol,quantity,price,order_id,reason,parent=parent)
    stack.enter_context(patch.object(research,'fast_deadline_runtime',runtime))
    stack.enter_context(patch.object(replay_engine.ReplayBroker,'close',close))
    return rule

if __name__=='__main__' and sys.argv[1] in ('T1','T2','T4','T5'):
    replay(sys.argv[1])
