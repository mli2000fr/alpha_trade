"""P3. Historical-only incremental value of keeping a LONG position. No broker or SQL."""
from pathlib import Path
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import sys
import gc
import numpy as np
import pandas as pd
import lightgbm as lgb
from scripts.research import us_b_allocation_20261213 as replay
from scripts.research.us_b_marginal_capital_20261213 import folder,CAPITALS,p3,digest,atomic_json
from scripts.research.us_b_allocation_20261213 import FEE
OUT=Path('artifacts/research/us_hold_exit/20261213-v1')
ROOT=p3.driver.archive.ANTI
RANK=Path('artifacts/research/us_oracle_exit_h5/20261212-v1/B-ranks.parquet')
FIELDS=['open','high','low','close','volume']
YEARS=range(2021,2027)
PARAM=dict(objective='regression',num_leaves=8,max_depth=3,learning_rate=.04,
           min_data_in_leaf=1500,lambda_l2=2.,verbosity=-1,num_threads=4,
           deterministic=True,force_col_wise=True,seed=42)
ROUNDS=80

def features(w,r_initial,r_now,h):
    """Window from signal -20 through decision close, without future bars."""
    o,hi,lo,c,v=w
    assert c.shape[1]==21+h and 1<=h<=9
    entry=o[:,21]
    x=c[:,-1]
    prev=c[:,-2]
    peak=hi[:,21:].max(1)
    ret=c[:,-20:]/c[:,-21:-1]-1
    return pd.DataFrame(dict(age=np.full(len(x),h),initial_rank=r_initial,rank_now=r_now,
        pnl=x/entry-1,mfe=peak/entry-1,mae=lo[:,21:].min(1)/entry-1,from_peak=x/peak-1,
        gap=o[:,-1]/prev-1,session=x/o[:,-1]-1,spread=(hi[:,-1]-lo[:,-1])/prev,
        r1=x/prev-1,r3=x/c[:,-4]-1,r5=x/c[:,-6]-1,r10=x/c[:,-11]-1,r20=x/c[:,-21]-1,
        sd5=ret[:,-5:].std(1),sd20=ret.std(1),above_mean=x/c[:,-20:].mean(1)-1,
        rel_volume=v[:,-1]/v[:,-21:-1].mean(1)),dtype='float32')

def sale_prices(w):
    o,_,lo,_,_=w
    stop=.95*o[:,21]
    hit=lo[:,21:31]<=stop[:,None]
    first=np.where(hit.any(1),hit.argmax(1)+1,11)
    sale=np.where(first==11,o[:,31],np.minimum(stop,o[np.arange(len(o)),20+first]))
    return first,sale

def valid(w):
    o,hi,lo,c,v=w
    return (np.logical_and.reduce([np.isfinite(x).all(1)&(x>0).all(1) for x in w])&
            (hi>=np.maximum(o,c)).all(1)&(lo<=np.minimum(o,c)).all(1)&(hi>=lo).all(1)&
            (c[:,1:]<20*c[:,:-1]).all(1)&(c[:,1:]>.05*c[:,:-1]).all(1))

def train_year(plan,year):
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.oracle.security_continuity import load_security_discontinuities
    from common.config_loader import replay_market_registry
    from scripts.research import us_q051_feature_groups_20261116 as base
    item=plan['models'][str(year)]
    with replay_market_registry(base.shared.restore_registry(base.shared.ROOT)):
        calendar=pd.DatetimeIndex(nyse_sessions(pd.Timestamp(item['training_start']).date(),
                                               pd.Timestamp(item['training_end']).date()))
    breaks=load_security_discontinuities()
    path=ROOT/'years'/str(year)/'oof-pool.parquet'
    assert digest(path)==plan['sources'][str(path)]
    pool=pd.read_parquet(path).sort_values(['date','proba_extreme','symbol'],ascending=[True,False,True])
    pool['rank']=pool.groupby('date').cumcount()+1
    dates=pd.DatetimeIndex(pool.date.unique())
    assert dates.equals(calendar[(calendar>=dates.min())&(calendar<=dates.max())])
    assert pool['rank'].max()==179 and dates.max().year<year
    ranks=pool.pivot(index='date',columns='symbol',values='rank').fillna(180)
    chunks=[]
    for task in plan['tasks']:
        if task['year']!=year:continue
        source=task['source']
        assert digest(source)==plan['sources'][source]
        cols=ranks.columns.intersection(task['symbols'])
        if cols.empty:continue
        bars=base.repair_bars(pd.read_parquet(source))
        bars=bars[bars.symbol.isin(cols)&bars.date.isin(dates)].copy()
        idx=(dates.get_indexer(bars.date),cols.get_indexer(bars.symbol))
        mat=np.full((len(dates),len(cols),8),np.nan)
        vals=bars[FIELDS].to_numpy(float)
        vals[:,:4]*=(bars.adj_close.fillna(bars.close)/bars.close).to_numpy()[:,None]
        vals[bars.is_filled.ne(0).to_numpy()]=np.nan
        mat[idx[0],idx[1],:5]=vals
        for n,name in enumerate(['instrument_id','data_source','data_adjustment'],5):
            codes=pd.factorize(bars[name])[0]
            codes[bars[name].astype(str).str.upper().isin(['UNKNOWN',''])]=-1
            mat[idx[0],idx[1],n]=codes
        rank=ranks[cols].to_numpy()
        i,s=np.where(rank<180)
        ok=(i>=20)&(i+11<len(dates))
        for m,ticker in enumerate(cols):
            for b in breaks.get(ticker,()):
                ok &= ~((s==m)&(dates[np.maximum(0,i-20)]<=b.last_predecessor_date)&
                        (dates[np.minimum(len(dates)-1,i+11)]>=b.first_successor_date))
        i,s=i[ok],s[ok]
        z=mat[i[:,None]+np.arange(-20,12),s[:,None]]
        ok=valid(z[:,:,:5].transpose(2,0,1))&(z[:,:,5:]==z[:,:1,5:]).all((1,2))&(z[:,0,5:]>=0).all(1)
        if ok.any():
            chunks.append((z[ok,:,:5],rank[i[ok,None]+np.arange(10),s[ok,None]],i[ok]))
    w=np.concatenate([x[0] for x in chunks]).transpose(2,0,1)
    r=np.concatenate([x[1] for x in chunks])
    ix=np.concatenate([x[2] for x in chunks])
    del chunks
    first,sale=sale_prices(w)
    frames=[]
    for h in range(1,10):
        keep=first>h
        x=features(w[:,keep,:21+h],r[keep,0],r[keep,h],h)
        x['target']=((sale[keep]-w[0,keep,21+h])*(1-FEE)/w[3,keep,20+h]).astype('float32')
        frames.append(x)
    df=pd.concat(frames,ignore_index=True)
    del frames,w
    assert np.isfinite(df.to_numpy()).all() and dates[ix.max()+11]<pd.Timestamp(year,1,1)
    print(year,'entries',len(ix),'rows',len(df),'target',df.target.describe().round(4).to_dict(),flush=True)
    y=df.pop('target')
    dataset=lgb.Dataset(df,label=y)
    model=lgb.train(PARAM,dataset,num_boost_round=ROUNDS)
    dest=OUT/f'hold-{year}.txt'
    model.save_model(str(dest))
    report=dict(year=year,entries=len(ix),rows=len(y),universe=len(ranks.columns),signals=len(pool),
                start=str(dates[ix.min()].date()),end=str(dates[ix.max()].date()),
                last_label=str(dates[ix.max()+11].date()),features=model.feature_name(),model=digest(dest),
                oof=digest(path),batch=item['oracle_batch'],script=digest(__file__))
    atomic_json(OUT/f'train-{year}.json',report)

def train():
    OUT.mkdir(exist_ok=True,parents=True)
    spec=dict(training_script=digest(__file__),source=digest(ROOT/'protocol.json'),params=PARAM,
              rounds=ROUNDS,trigger='expected excess < 0',rules=['base','daily','h5'],
              cases=['T0','T3'],capital=list(CAPITALS),fee=FEE,stop=.05,horizon=10)
    path=OUT/'design.json'
    if path.exists():assert p3.read(path)==spec
    else:atomic_json(path,spec)
    plan=p3.read(ROOT/'protocol.json')
    for year in YEARS:
        if (OUT/f'train-{year}.json').exists():
            assert p3.read(OUT/f'train-{year}.json')['model']==digest(OUT/f'hold-{year}.txt')
            continue
        train_year(plan,year)
        gc.collect()

if __name__=='__main__':train()
