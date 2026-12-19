"""P3. Research replays, one static priority order per slate using the previous close."""
import os
for v in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v]='1'
import sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pandas as pd
from scripts.research import us_b_qualification_20261212 as driver
from scripts.research.us_concentrated_historical_tapes import digest,atomic_json
from scripts.research.us_b_reconcile_20261212 import check

OUT=Path('artifacts/research/us_b_marginal/20261213-v1')
EV=Path('artifacts/research/us_b_expected_value/20261212-v1')
SIGNALS=EV/'RERANK.parquet'
PRICES=driver.archive.ROOT/'inputs/close.parquet'
read=driver.archive.read
LABELS=['Espérance seule','Volatilité du titre','Risque marginal','Risque marginal baissier','Rangs mixtes 50/50']
CASES=['T'+str(i) for i in range(len(LABELS))]


def load_expectations():
    assert digest(SIGNALS)==read(EV/'RERANK/protocol.json')['signal_hash']
    frames=[]
    for year in range(2021,2027):
        source=EV/str(year)
        info=read(source/'done.json')
        assert info['scores']==digest(source/'scores.parquet')
        assert pd.Timestamp(info['known'])<pd.Timestamp(info['check_start'])
        assert pd.Timestamp(info['check_known'])<pd.Timestamp(info['test_start'])
        f=pd.read_parquet(source/'scores.parquet')
        f=f.loc[f.keep_B].sort_values(['date','ev','oracle_rank','symbol'],ascending=[True,False,True,True])
        np.testing.assert_allclose(f.ev,f.prob*f.gain-(1-f.prob)*f.loss)
        frames.append(f.assign(expected_rank=f.groupby('date').cumcount()+1)[['date','symbol','expected_rank','ev']])
    x=pd.concat(frames,ignore_index=True).rename(columns={'date':'trade_date'})
    s=pd.read_parquet(SIGNALS)
    m=s.merge(x,on=['trade_date','symbol'],how='left',validate='one_to_one')
    assert len(m)==10492 and len(x)==m.ev.notna().sum()==10448
    boundary=m.trade_date.dt.year!=m.entry_year
    assert m.ev.isna().eq(boundary).all()
    assert m['rank'][~boundary].eq(m.expected_rank[~boundary]).all()
    assert m.groupby('trade_date').ev.count().isin(range(11)).all()
    return m


def priorities(case,ev,original,returns,portfolio):
    """Finite risk difference for adding the same 20% position to the same book."""
    w=.20
    if case=='T1':
        risk=returns.std(axis=0,ddof=1)
    elif case=='T3':
        def downside(r):
            return np.sqrt(np.mean(np.minimum(r,0.)**2,axis=0))
        risk=(downside(portfolio[:,None]+w*returns)-downside(portfolio))/w
    else:
        risk=((portfolio[:,None]+w*returns).std(axis=0,ddof=1)-portfolio.std(ddof=1))/w
    assert np.isfinite(risk).all()
    # A non-increasing risk gets priority among profitable names. No incentive to
    # raise risk for negative EV. Ties are resolved by the original EV ranking.
    score=np.where(ev>0,ev/np.where(risk>1.e-12,risk,1.),ev)
    score[(ev>0)&(risk<=1.e-12)]=np.inf
    ranked=np.argsort(np.lexsort((original,-score)))+1
    if case=='T4':
        ranked=np.argsort(np.lexsort((original,original+ranked)))+1
    return (original if case=='T0' else ranked),risk


class PriorDay:
    def __init__(self,case,slate):
        self.case=case
        self.ev=slate.set_index(['trade_date','symbol']).ev.to_dict()
        self.close=pd.read_parquet(PRICES)
        self.returns=self.close.pct_change(fill_method=None).to_numpy()
        self.idx={s:i for i,s in enumerate(self.close.columns)}
        self.days={d.date():i for i,d in enumerate(self.close.index)}
        self.day=None
        self.logs=[]
        self.holdings=[]

    def snapshot(self,book,day):
        # Called before any prices, corporate actions or fills of the new session.
        if self.day==day:
            return
        self.day=day
        self.equity=book.equity()
        self.held={p['symbol']:p['quantity'] for p in book.positions()}
        self.holdings.append(dict(entry=str(day),equity=self.equity,positions=self.held))

    def order(self,rows,signal_day,day):
        assert self.day==day and self.days[day]==self.days[signal_day]+1
        if rows.empty:
            return rows
        end=self.days[signal_day]
        assert end>=60
        symbols=rows.symbol.tolist()
        ev=np.array([self.ev[pd.Timestamp(signal_day),s] for s in symbols])
        original=rows['rank'].to_numpy(int)
        assert sorted(original)==list(range(1,len(rows)+1))
        held=list(self.held)
        a=[self.idx[s] for s in held]
        b=[self.idx[s] for s in symbols]
        window=self.returns[end-59:end+1]
        weights=self.close.iloc[end,a].to_numpy()*np.array(list(self.held.values()),dtype=float)/self.equity
        port=window[:,a]@weights
        x=window[:,b]
        status='OK'
        if np.isnan(ev).all():
            assert signal_day.year!=day.year
            status='YEAR_BOUNDARY'
        elif not np.isfinite(port).all() or not np.isfinite(x).all():
            status='MISSING_HISTORY'
        if status=='OK':
            assert np.isfinite(ev).all()
            ranks,risk=priorities(self.case,ev,original,x,port)
        else:
            ranks,risk=original,np.full(len(rows),np.nan)
        for i,s in enumerate(symbols):
            self.logs.append((signal_day,day,s,ev[i],original[i],ranks[i],risk[i],status))
        return rows.assign(rank=ranks)


def run(case):
    assert case in CASES
    import backtesting.winner_intraday as replay
    import backtesting.winner_daily_entry as entry
    slate=load_expectations()
    model=PriorDay(case,slate)
    folder=OUT/case
    folder.mkdir(exist_ok=False,parents=True)
    atomic_json(folder/'design.json',dict(case=case,script=digest(Path(__file__)),window=60,
        hypothetical_weight=.20,prices=digest(PRICES),signals=digest(SIGNALS),
        policy='Prior close. EV<=0 original order. Nonpositive incremental risk first for EV>0.'))
    settle=replay.ReplayBroker.settle
    enter=entry.enter_daily_candidates
    def snapshot(book,day):
        model.snapshot(book,day)
        return settle(book,day)
    def reorder(rows,**kw):
        assert kw.get('_scheduled') is None
        return enter(model.order(rows,kw['signal_day'],kw['day']),**kw)
    print(case,'validated',len(slate),flush=True)
    with patch.object(replay.ReplayBroker,'settle',snapshot),patch.object(entry,'enter_daily_candidates',reorder):
        driver.run('B',signal_file=SIGNALS,output_folder=folder)
    log=pd.DataFrame(model.logs,columns=['signal','entry','symbol','ev','base','priority','risk','status'])
    log.to_csv(folder/'priorities.csv',index=False)
    atomic_json(folder/'holdings.json',dict(rows=model.holdings))
    assert len(log)==len(slate) and len(model.holdings)==1443
    assert read(folder/'protocol.json')['config']==read(EV/'RERANK/protocol.json')['config']
    if case=='T0':
        pd.testing.assert_frame_equal(pd.read_csv(folder/'trades.csv'),pd.read_csv(EV/'RERANK/trades.csv'),check_exact=True)
        pd.testing.assert_frame_equal(pd.read_parquet(folder/'curve.parquet'),pd.read_parquet(EV/'RERANK/curve.parquet'),check_exact=True)
    atomic_json(folder/'verified.json',dict(status='PASS',case=case,balance=check(folder)))
    print(case,log.status.value_counts().to_dict(),flush=True)


if __name__=='__main__':
    run(sys.argv[1])
