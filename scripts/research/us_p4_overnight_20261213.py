"""Research P4. At J close estimate the risk between J+1 close and J+2 open."""
from scripts.research.us_hold_exit_20261213 import (ROOT,RANK,FIELDS,YEARS,CAPITALS,
    valid,digest,atomic_json,p3,replay,np,pd,Path,lgb,FEE)
from sklearn.linear_model import LogisticRegression
from scipy.special import expit
import gc

OUT=Path('artifacts/research/us_p4_overnight/20261213-v2')
SPLITS=Path('doc/ml/oracle_split_quarantine_20260930.csv')

def align_prices(values,dates,cols):
    """Rebase OHLC only where the documented split ratio matches the observed break.
    All stock price features are scale invariant. Do not change execution units.
    """
    for r in pd.read_csv(SPLITS).drop_duplicates(['symbol','event_ex_date']).itertuples():
        event=pd.Timestamp(r.event_ex_date)
        if r.symbol not in cols or event not in dates:continue
        k,j=dates.get_loc(event),cols.get_loc(r.symbol)
        if not k:continue
        ratio=values[k,j,0]/values[k-1,j,3]
        if abs(ratio*r.split_ratio-1)<.15:
            values[:k,j,:4]/=r.split_ratio
PARAM=dict(objective='binary',num_leaves=8,max_depth=3,learning_rate=.045,
           min_data_in_leaf=500,lambda_l2=3.,verbosity=-1,num_threads=4,
           deterministic=True,force_col_wise=True,seed=42)
ROUNDS=100

def features(w,r,spy,clock,ix):
    """Inputs strictly through J. Future calendar contains no prices."""
    o,hi,lo,c,v=w
    assert w.shape[2]==61 and r.shape[1]==10
    gaps=o[:,1:]/c[:,:-1]-1
    ret=c[:,1:]/c[:,:-1]-1
    bench=spy[ix[:,None]+np.arange(-20,1)]
    sr=bench[:,1:]/bench[:,:-1]-1
    x=c[:,-1]
    d=clock[ix+1]
    return pd.DataFrame(dict(rank=r[:,-1],best10=r.min(1),occurrences=(r<=179).sum(1),
        gap=gaps[:,-1],sd_gap20=gaps[:,-20:].std(1),sd_gap60=gaps.std(1),
        worst_gap=gaps.min(1),worst3=np.partition(gaps,2,axis=1)[:,:3].mean(1),
        drops=(gaps<-.05).sum(1),tops=(gaps>.05).sum(1),
        intraday=x/o[:,-1]-1,amplitude=(hi[:,-1]-lo[:,-1])/c[:,-2],
        r1=ret[:,-1],r5=x/c[:,-6]-1,r20=x/c[:,-21]-1,r60=x/c[:,0]-1,
        sd5=ret[:,-5:].std(1),sd20=ret[:,-20:].std(1),sd60=ret.std(1),
        accel=ret[:,-5:].std(1)/(ret.std(1)+1.e-6),
        downside=np.mean(np.minimum(ret[:, -20:],0)**2,axis=1)**.5,
        dd=x/hi[:,-20:].max(1)-1,rv=v[:,-1]/v[:,-21:-1].mean(1),
        spy1=sr[:,-1],spy5=bench[:,-1]/bench[:,-6]-1,spy_sd=sr.std(1),
        rel20=x/c[:,-21]-bench[:,-1]/bench[:,0],weekday=d.weekday,
        nights=(clock[ix+2]-d).days),dtype='float32')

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
    path_spy=item['benchmark']
    assert digest(path_spy)==plan['sources'][path_spy]
    spy=pd.read_parquet(path_spy).set_index('date').reindex(dates).close.to_numpy(float)
    assert np.isfinite(spy).all() and (spy>0).all()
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
        align_prices(mat,dates,cols)
        rank=ranks[cols].to_numpy()
        # Include every stock in top 179 at least once within the last ten sessions.
        recent=(rank<180).astype(int).cumsum(0)
        recent[10:]=recent[10:]-recent[:-10]
        i,s=np.where(recent>0)
        ok=(i>=60)&(i+2<len(dates))
        for m,ticker in enumerate(cols):
            for b in breaks.get(ticker,()):
                ok &= ~((s==m)&(dates[np.maximum(0,i-60)]<=b.last_predecessor_date)&
                        (dates[np.minimum(len(dates)-1,i+2)]>=b.first_successor_date))
        i,s=i[ok],s[ok]
        z=mat[i[:,None]+np.arange(-60,3),s[:,None]]
        ok=valid(z[:,:,:5].transpose(2,0,1))&(z[:,:,5:]==z[:,:1,5:]).all((1,2))&(z[:,0,5:]>=0).all(1)
        if not ok.any():continue
        i,s,z=i[ok],s[ok],z[ok]
        frame=features(z[:,:61,:5].transpose(2,0,1),rank[i[:,None]+np.arange(-9,1),s[:,None]],spy,dates,i)
        frame['label']=z[:,62,0]<.95*z[:,61,3]
        frame['idx']=i
        chunks.append(frame)
    df=pd.concat(chunks,ignore_index=True)
    del chunks
    y=df.pop('label').to_numpy(int)
    ix=df.pop('idx').to_numpy()
    start=len(dates)-2-126
    learn=ix+2<start
    calib=ix>=start
    assert np.isfinite(df.to_numpy()).all() and dates[ix[learn].max()+2]<dates[ix[calib].min()]
    assert dates[ix.max()+2]<pd.Timestamp(year-1,12,25)
    model=lgb.train(PARAM,lgb.Dataset(df.loc[learn],label=y[learn]),num_boost_round=ROUNDS)
    dest=OUT/f'gap-{year}.txt'
    model.save_model(str(dest))
    scores=model.predict(df.loc[calib],raw_score=True,num_threads=3)
    cal=LogisticRegression(C=1.,max_iter=500).fit(scores[:,None],y[calib])
    scale,offset=map(float,(cal.coef_[0,0],cal.intercept_[0]))
    assert scale>0
    prob=expit(scale*scores+offset)
    cutoff=float(np.quantile(prob,.90))
    meta=dict(year=year,train=int(learn.sum()),events=int(y[learn].sum()),calibration=int(calib.sum()),
        calibration_events=int(y[calib].sum()),first=str(dates[ix.min()].date()),
        train_last=str(dates[ix[learn].max()+2].date()),cal_start=str(dates[start].date()),
        last_label=str(dates[ix.max()+2].date()),cutoff=cutoff,scale=scale,offset=offset,
        model=digest(dest),oof=digest(path),batch=item['oracle_batch'],script=digest(__file__),
        columns=model.feature_name())
    print(year,meta['train'],meta['events'],meta['calibration'],cutoff,flush=True)
    atomic_json(OUT/f'train-{year}.json',meta)

def main():
    OUT.mkdir(exist_ok=True,parents=True)
    spec=dict(training_script=digest(__file__),source=digest(ROOT/'protocol.json'),splits=digest(SPLITS),params=PARAM,
              rounds=ROUNDS,trigger='90th percentile, trailing 126 calibration sessions',
              target='open[J+2]/close[J+1] - 1 < -0.05',features_through='J close',
              rules=dict(base='unchanged',A='half entry budget',B='skip entry',
                         C='cut flagged holdings by half once at close',
                         D='cut all by half once at close if at least two flagged after opening fills'),
              cases=['T0','T3'],capital=list(CAPITALS),fee=FEE,stop=.05,horizon=10)
    path=OUT/'design.json'
    if path.exists():assert p3.read(path)==spec
    else:atomic_json(path,spec)
    plan=p3.read(ROOT/'protocol.json')
    for year in YEARS:
        if (OUT/f'train-{year}.json').exists():
            assert p3.read(OUT/f'train-{year}.json')['model']==digest(OUT/f'gap-{year}.txt')
            continue
        train_year(plan,year)
        gc.collect()

if __name__=='__main__':main()
