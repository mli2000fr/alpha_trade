"""Audit of incremental Oracle inputs. Offline. Never touches the production registry."""
import os
for var in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[var]='1'
import sys
from pathlib import Path
import pandas as pd,numpy as np,json,os
def read(p):return json.loads(Path(p).read_text(encoding="utf-8"))
R=Path('artifacts/research')
O=R/'us_q051_features173/20261116-v2'
B=R/'us_q051_feature_groups/20261116-lot1'
D=R/'us_q051_b_early_sl/20261116-v1'
E=R/'us_b_expected_value/20261212-v1'
Q=R/'us_b_qualification/20261212-v1'
M=Path('artifacts/models/model-factory-20261118172104-2f6a31/oracle_path')

from hashlib import sha256
OUT=R/'us_b_incremental_features/20261212-v1'
OUT.mkdir(exist_ok=True,parents=True)
K=['date','symbol']
PLAN=read(O/'protocol.json')['models']
COLS=read(M/'feature_profile.json')['feature_columns']
B29=read(B/'protocol.json')['features']['B']
EXTRA=[c for c in COLS if c not in B29]
def digest(p):
    return sha256(p.read_bytes()).hexdigest()
def write(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,default=str,allow_nan=False),encoding='utf-8')
def assemble():
    src=R/'us_q051_price_repair/20261129-v1/inputs'
    a=pd.read_parquet(E/'panel.parquet').merge(pd.read_parquet(Q/'paired.parquet',columns=K+['long','available','long_auc']),on=K,validate='1:1')
    op=pd.read_parquet(src/'open.parquet')
    lo=pd.read_parquet(src/'low.parquet').reindex_like(op).to_numpy()
    i=op.index.get_indexer(a.date)
    j=op.columns.get_indexer(a.symbol)
    assert min(i.min(),j.min())>=0
    price=op.to_numpy()
    entry=price[i+1,j]
    end=price[np.minimum(i+11,len(op)-1),j].copy()
    valid=(i+11<len(op))&np.isfinite(end+entry)&a.long.notna().to_numpy()
    for k in range(10,0,-1):
        m=np.minimum(i+k,len(op)-1)
        valid &= np.isfinite(lo[m,j]+price[m,j])
        end=np.where(lo[m,j]<=.95*entry,np.minimum(.95*entry,price[m,j]),end)
    a['net']=np.where(valid,end*.9992/(entry*1.0008)-1,np.nan)
    assert ((a.loc[valid,'net']>0)==a.loc[valid,'long']).all()
    print('panel',len(a),valid.sum(),len(COLS),len(EXTRA),flush=True)
    for year in range(2021,2027):
        sample=a.loc[a.date.dt.year==year].copy()
        if year<2026:
            root=Path(PLAN[str(year+1)]['root'])
            paths=sorted((root/'directional_inputs').glob('*.parquet'))
            cols=COLS
        else:
            root=Path('artifacts/models/model-factory-20261114122842-c59bed/oracle_path')
            paths=sorted((root/'chunks').glob('*/features.parquet'))
            cols=[c for c in COLS if not c.endswith('_xs_rank')]
        assert read(root/'feature_profile.json')['feature_columns']==COLS and len(paths)==72
        frames=[]
        for path in paths:
            f=pd.read_parquet(path,columns=K+cols,filters=[('date','>=',pd.Timestamp(year,1,1)),('date','<=',sample.date.max())],use_threads=False)
            frames.append(f)
        f=pd.concat(frames,ignore_index=True)
        if year==2026:
            base=[c[:-8] for c in COLS if c.endswith('_xs_rank')]
            ranks=f.groupby('date')[base].rank(pct=True).astype('float32').add_suffix('_xs_rank')
            f=pd.concat([f,ranks],axis=1)
        data=sample.merge(f[K+COLS],on=K,how='left',validate='1:1',indicator=True)
        print(year,len(data),data.net.notna().sum(),data._merge.value_counts().to_dict(),flush=True)
        data.drop(columns='_merge').to_parquet(OUT/f'test-{year}.parquet',index=False)
        del f,frames,data
    write('inventory.json',dict(oracle=COLS,shared=sorted(set(COLS)&set(B29)),extra=EXTRA,branches=B29))
if __name__=='__main__' and sys.argv[1]=='assemble':assemble()

ALIASES=['momentum_5','momentum_10','momentum_20','ema20_distance','ema50_distance']
EXCLUDE=ALIASES+['is_filled','selector_short_score']
def audit(years):
    frames=[]
    for year in years:
        a=pd.read_parquet(OUT/f'test-{year}.parquet')
        a=a.loc[a.net.notna()&a.available.lt(pd.Timestamp(year+1,1,1))]
        for branch in ['B','EV']:
            z=a if branch=='B' else a[a.keep_B]
            z=z[z.groupby('date').symbol.transform('size')>=3]
            # Partial rank correlation. Remove trading-day effects in both arms
            # and stable symbol effects in the per-stock arm.
            cols=EXTRA+['B','oracle_rank','ev']
            f=z[cols].replace([np.inf,-np.inf],np.nan)
            coverage=f.notna().mean()
            x=f.groupby(z.date).rank(pct=True)
            x['outcome']=z.long if branch=='B' else z.net.clip(-.15,.30)
            x=x-x.groupby(z.date).transform('mean')
            if branch=='B':
                x=x-x.groupby(z.symbol).transform('mean')
            x=x.fillna(0.)
            controls=x[['B','oracle_rank']+(['ev'] if branch=='EV' else [])].to_numpy()
            y=x[EXTRA+['outcome']].to_numpy()
            r=y-controls@np.linalg.lstsq(controls,y,rcond=None)[0]
            m=pd.DataFrame(r,columns=EXTRA+['outcome'])
            ic=m[EXTRA].corrwith(m.outcome)
            frames.append(pd.DataFrame(dict(year=year,branch=branch,feature=EXTRA,n=len(z),
                coverage=coverage[EXTRA].values,ic=ic.values,spread=m[EXTRA].std().values)))
    return pd.concat(frames,ignore_index=True)
def screen():
    sample=audit(range(2021,2024))
    sample.to_csv(OUT/'discovery.csv',index=False)
    frozen={}
    for branch in ['B','EV']:
        data=sample[sample.branch==branch].copy()
        counts=data.groupby('feature').agg({'spread':'min','coverage':'min'})
        table=data.pivot(index='feature',columns='year',values='ic').join(counts)
        table=table[(table.spread>.015)&(table.coverage>.95)&~table.index.isin(EXCLUDE)]
        table=table[(table[[2021,2022,2023]].min(axis=1)>0)|(table[[2021,2022,2023]].max(axis=1)<0)]
        table['strength']=table[[2021,2022,2023]].abs().mean(axis=1)
        table=table.sort_values('strength',ascending=False)
        print(branch,len(table),table.head(7).round(4).to_string())
        f=pd.concat([pd.read_parquet(OUT/f'test-{y}.parquet',columns=['date','keep_B']+list(table.index)) for y in range(2021,2024)])
        if branch=='EV':f=f[f.keep_B]
        corr=f.groupby('date')[list(table.index)].rank(pct=True).corr().abs()
        chosen=[]
        for item in table.index:
            if len(chosen)==3:break
            if chosen and corr.loc[item,chosen].max()>=.7:continue
            chosen.append(item)
        frozen[branch]=chosen
    print(frozen)
    write('selection.json',dict(features=frozen,discovery=[2021,2022,2023],evaluation=[2024,2025,2026],
          criteria='Same sign partial IC; min 95% presence; top 3 |mean IC|; daily rank corr < .70',
          exclusions=EXCLUDE, outcomes='B: positive net on Oracle pool; EV: net clipped [-15%,30%] among B picks',
          validation='fixed additions, annual refits vs B and EV. No threshold tuning.'))
if __name__=='__main__' and sys.argv[1]=='screen':screen()

from functools import lru_cache
@lru_cache(maxsize=3)
def settings(year):
    from scripts.research import us_q051_feature_groups_20261116 as base
    from common.config_loader import replay_market_registry
    from modelFactory.oracle.build_labels import nyse_sessions
    from modelFactory.oracle.security_continuity import load_security_discontinuities
    plan=read(D/'protocol.json')
    item=plan['models'][str(year)]
    with replay_market_registry(base.shared.restore_registry(base.shared.ROOT)):
        calendar=nyse_sessions(pd.Timestamp(item['training_start']).date(),pd.Timestamp(item['training_end']).date())
    x=read(OUT/'selection.json')['features']
    test=pd.read_parquet(OUT/f'test-{year}.parquet',columns=K+['B','ev','long_auc']+x['B']+x['EV'])
    return calendar,load_security_discontinuities(),pd.read_parquet(item['benchmark']),test,plan,x

def job(key):
    path=OUT/'jobs'/key
    if (path/'done.json').exists():return key
    path.mkdir(exist_ok=True,parents=True)
    from scripts.research import us_q051_feature_groups_20261116 as base
    from modelFactory.oracle_path import directional as d
    from modelFactory.oracle_path.directional_metrics import predict
    from unittest.mock import patch
    year=int(key[:4])
    calendar,registry,benchmark,test,plan,x=settings(year)
    task=next(t for t in plan['tasks'] if t['key']==key)
    file=Path(task['source'])
    assert digest(file)==plan['sources'][task['source']]
    bars=base.repair_bars(pd.read_parquet(file))
    inputs=D/'jobs'/key
    receipt=read(inputs/'done.json')
    def part(name):
        p=inputs/name
        assert digest(p)==receipt['outputs'][name]
        return pd.read_parquet(p,columns=K+B29)
    f=part('training.parquet')
    z=part('testing.parquet').merge(test,on=K,validate='1:1')
    extra=Path(PLAN[str(year)]['root'])/'directional_inputs'/(file.parent.name+'.parquet')
    cols=x['B']+x['EV']
    allcols=pd.read_parquet(extra,columns=K+cols)
    f=f.merge(allcols[K+x['EV']],on=K,how='left',validate='1:1')
    targets=[];preds=[];meta=[]
    for symbol,g in bars.groupby('symbol'):
        y=d.labels(g,calendar,d.Settings(horizon_sessions=10),registry.get(symbol,()),include_net=True)
        targets.append(y.assign(symbol=symbol))
        t=z[z.symbol==symbol].copy()
        if t.empty:continue
        p=base.common_panel(g,benchmark,calendar).merge(y,on='date',validate='1:1')
        p=p.merge(allcols[K+x['B']],on=K,how='left',validate='1:1')
        assert p[x['B']].notna().mean().min()>.90, (key,symbol,p[x['B']].notna().mean())
        with patch.object(base,'GROUPS',{'B':B29[24:],'PLUS':B29[24:]+x['B']}):
            w,m=base.fit_variants(p,year,42)
        if not w:
            raise ValueError((key,symbol,m))
        t['refit']=predict(w['B'],t)
        t['plus']=predict(w['PLUS'],t)
        t['plus_auc']=m['metrics']['PLUS']['auc']
        t['refit_auc']=m['metrics']['B']['auc']
        preds.append(t)
        meta.append(dict(symbol=symbol,year=year,train=m['fit_rows'],check=m['calibration_rows'],known=m['available']))
    f=f.merge(pd.concat(targets,ignore_index=True).dropna(subset=['net'])[K+['net','available','long']],on=K,validate='1:1')
    f.to_parquet(path/'evtrain.parquet',index=False)
    if preds:pd.concat(preds,ignore_index=True).to_parquet(path/'scores.parquet',index=False)
    write(f'jobs/{key}/done.json',dict(models=meta,ev_train=len(f),test=len(z)))
    return key

def runjobs(n):
    from concurrent.futures import ProcessPoolExecutor
    tasks=[t['key'] for t in read(D/'protocol.json')['tasks'] if t['year']>=2024]
    with ProcessPoolExecutor(max_workers=n) as pool:
        for i,k in enumerate(pool.map(job,tasks)):
            if (i+1)%10==0 or i+1==len(tasks):print(i+1,len(tasks),k,flush=True)

def estimate(year,single=False):
    from modelFactory.oracle_path import expected_value as ev
    from unittest.mock import patch
    from threadpoolctl import threadpool_limits
    jobs=sorted((OUT/'jobs').glob(f'{year}-*'))
    assert len(jobs)==72 and all((p/'pathdone.json').exists() for p in jobs)
    def gather(file):
        return pd.concat([pd.read_parquet(p/file) for p in jobs if (p/file).exists()],ignore_index=True)
    history=gather('evtrain.parquet').merge(gather('evpaths.parquet'),how='left',on=K,validate='1:1')
    pool=pd.read_parquet(D/'years'/str(year)/'oof-pool.parquet').sort_values(['date','proba_extreme','symbol'],ascending=[True,False,True])
    pool['oracle_rank']=pool.groupby('date').cumcount()+1
    history=history.merge(pool[K+['oracle_rank']],on=K,validate='1:1')
    raw=pd.read_parquet(OUT/f'test-{year}.parquet',columns=K+['oracle_rank','keep_B','net','long','available','prob','gain','loss'])
    source=gather('pathpred.parquet')
    test=raw.merge(source,on=K,validate='1:1')
    reference=read(E/str(year)/'done.json')
    assert len(raw)==len(test)==reference['test']
    assert np.allclose(test.refit,test.B,atol=1e-10,rtol=0) and np.allclose(test.refit_auc,test.long_auc,atol=1e-10,rtol=0)
    fit,check=ev.split(history,year)
    assert len(fit)==reference['train'] and len(check)==reference['check'] and fit.available.max()<check.date.min() and history.available.max()<test.date.min()
    fixed=read(OUT/'selection.json')['features']['EV']
    trajectories=read(OUT/'path-selection.json')['features']['EV']
    variants={'refit':[],'plus':fixed,**{f'path{h}':[f'{c}{h}' for c in trajectories] for h in WINDOWS}}
    if single:
        variants={f'volume{h}':[f'{trajectories[0]}{h}'] for h in WINDOWS}
    cols=ev.INPUTS
    with threadpool_limits(limits=1):
        for name,extra in variants.items():
            with patch.object(ev,'INPUTS',cols+extra):
                models=ev.fit_models(fit)
                pred=ev.score(models,test)
            if name=='refit':
                print(year, 'max EV difference', (pred.ev-test.ev).abs().max(),flush=True)
                assert np.allclose(pred.ev,test.ev,atol=1.e-10,rtol=0)
            test['ev_'+name]=pred.ev
            test['prob_'+name]=pred.prob
            print(year,name,'ok',flush=True)
    if single:
        test[K+[v+'_'+m for v in ('ev','prob') for m in variants]].to_parquet(OUT/f'volume-{year}.parquet',index=False)
    else:
        test.to_parquet(OUT/f'scored-{year}.parquet',index=False)

def validate_features():
    import warnings
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='invalid value encountered in divide',category=RuntimeWarning)
        raw=pd.concat([pd.read_csv(OUT/'discovery.csv'),audit(range(2024,2027))],ignore_index=True)
    raw['candidate']=~raw.feature.isin(EXCLUDE)
    raw.to_csv(OUT/'day-screen.csv',index=False)
    for yr in range(2024,2027):trajectory_audit(yr)
    moves=pd.concat([pd.read_csv(OUT/f'trajectory-{y}.csv') for y in range(2021,2027)])
    moves.to_csv(OUT/'trajectories.csv',index=False)
    src=read(OUT/'path-selection.json')['features']
    daily=read(OUT/'selection.json')['features']
    rows=[]
    for arm in ['B','EV']:
        for c in daily[arm]:
            sub=raw[(raw.branch==arm)&(raw.feature==c)]
            rows.append(dict(branch=arm,feature=c,window=0,**{str(int(t.year)):t.ic for t in sub.itertuples()}))
        for c in src[arm]:
            name,kind=c.split('__')
            for h in WINDOWS:
                sub=moves[(moves.branch==arm)&(moves.feature==name)&(moves.kind==kind)&(moves.h==h)]
                rows.append(dict(branch=arm,feature=c,window=h,**{str(int(t.year)):t.ic for t in sub.itertuples()}))
    t=pd.DataFrame(rows)
    t.to_csv(OUT/'confirmed.csv',index=False)
    print(t.round(3).to_string(index=False))
if __name__=='__main__' and sys.argv[1]=='jobs':runjobs(int(sys.argv[2]))

WINDOWS=[20,30,50]
TRANSFORMS=['delta','bend','z']
PATH_BASE=[c for c in COLS if c not in EXCLUDE]
def paths(frame,calendar,cols,dates):
    """Use actual session offsets. Discard paths containing any missing observation."""
    grid=frame.set_index(['symbol','date']).reindex(pd.MultiIndex.from_product(
        [dates.symbol.unique(),calendar],names=['symbol','date']))
    loc=grid.index.get_indexer(pd.MultiIndex.from_frame(dates[['symbol','date']]))
    if (loc<0).any():raise ValueError('Missing date')
    a=grid[cols].to_numpy(dtype=np.float64)
    good=np.isfinite(a)
    a[~good]=0.
    idx=loc%len(calendar)
    def cs(v):return np.vstack([np.zeros((1,len(cols))),np.cumsum(v,axis=0)])
    count=cs(good)
    s=cs(a)
    q=cs(a*a)
    result=[]
    for h in WINDOWS:
        end=loc+1
        start=np.maximum(loc-h,0)
        valid=(idx[:,None]>=h)&(count[end]-count[start]==h+1)
        mu=(s[loc]-s[start])/h
        var=np.maximum((q[loc]-q[start])/h-mu*mu,0.)
        std=np.sqrt(var)
        z=np.divide(a[loc]-mu,std,out=np.zeros_like(std),where=std>1e-6*(1+np.abs(mu)))
        for key,x in zip(TRANSFORMS,[a[loc]-a[start],a[loc]-2*a[np.maximum(loc-h//2,0)]+a[start],z]):
            result.append(pd.DataFrame(np.where(valid,x,np.nan).astype('float32'),
                 columns=[f'{c}__{key}{h}' for c in cols]))
    return pd.concat([dates[K].reset_index(drop=True),*result],axis=1)
def pathdata(year):
    if (OUT/f'paths-{year}.parquet').exists():return
    calendar=pd.read_parquet(R/'us_q051_price_repair/20261129-v1/inputs/open.parquet',columns=[]).index
    test=pd.read_parquet(OUT/f'test-{year}.parquet',columns=K)
    calendar=calendar[calendar<=test.date.max()]
    calendar=calendar[calendar.searchsorted(test.date.min())-50:]
    limits=[('date','>=',calendar[0]),('date','<=',calendar[-1])]
    result=[]
    if year<2026:
        root=Path(PLAN[str(year+1)]['root'])
        for path in sorted((root/'directional_inputs').glob('*.parquet')):
            f=pd.read_parquet(path,columns=K+PATH_BASE,filters=limits,use_threads=False)
            subset=test[test.symbol.isin(f.symbol.unique())]
            if len(subset):result.append(paths(f,calendar,PATH_BASE,subset))
    else:
        root=Path('artifacts/models/model-factory-20261114122842-c59bed/oracle_path')
        base=[c[:-8] for c in PATH_BASE if c.endswith('_xs_rank')]
        files=sorted((root/'chunks').glob('*/features.parquet'))
        src=pd.concat([pd.read_parquet(p,columns=K+base,filters=limits,use_threads=False) for p in files],ignore_index=True)
        ranks=src.groupby('date')[base].rank(pct=True).astype('float32').add_suffix('_xs_rank')
        full=pd.concat([src[K],ranks],axis=1)
        del src,ranks
        groups=full.groupby('symbol').indices
        for path in files:
            cols=[c for c in PATH_BASE if not c.endswith('_xs_rank')]
            f=pd.read_parquet(path,columns=K+cols,filters=limits,use_threads=False)
            subset=test[test.symbol.isin(f.symbol.unique())]
            if len(subset):
                xs=full.iloc[np.concatenate([groups[s] for s in subset.symbol.unique()])]
                result.append(paths(f.merge(xs,on=K,validate='1:1'),calendar,PATH_BASE,subset))
    allrows=pd.concat(result,ignore_index=True)
    assert len(allrows)==len(test) and not allrows.duplicated(K).any()
    allrows.to_parquet(OUT/f'paths-{year}.parquet',index=False)
    print('paths',year,allrows.shape,flush=True)
if __name__=='__main__' and sys.argv[1]=='paths':
    for yr in range(2021,2027):pathdata(yr)

def trajectory_audit(year):
    data=pd.read_parquet(OUT/f'test-{year}.parquet',columns=K+['B','net','ev','long','oracle_rank','keep_B','available'])
    data=data.loc[data.net.notna()&data.available.lt(pd.Timestamp(year+1,1,1))]
    res=[]
    for h in WINDOWS:
        for kind in TRANSFORMS:
            cols=[c+'__'+kind+str(h) for c in PATH_BASE]
            a=data.merge(pd.read_parquet(OUT/f'paths-{year}.parquet',columns=K+cols),on=K,validate='1:1')
            for branch in ['B','EV']:
                z=a if branch=='B' else a[a.keep_B]
                z=z[z.groupby('date').symbol.transform('size')>=3]
                controls=['B','oracle_rank']+(['ev'] if branch=='EV' else [])
                f=z[cols+controls]
                coverage=f.notna().mean()
                x=f.groupby(z.date).rank(pct=True)
                x['outcome']=z.long if branch=='B' else z.net.clip(-.15,.30)
                x=x-x.groupby(z.date).transform('mean')
                if branch=='B':x=x-x.groupby(z.symbol).transform('mean')
                x=x.fillna(0.)
                v=x[controls].to_numpy()
                y=x[cols+['outcome']].to_numpy()
                r=y-v@np.linalg.lstsq(v,y,rcond=None)[0]
                r-=r.mean(axis=0)
                spread=r.std(axis=0)
                with np.errstate(divide='ignore',invalid='ignore'):
                    ic=(r[:,:-1].T@r[:,-1])/(len(r)*spread[:-1]*spread[-1])
                res.append(pd.DataFrame(dict(year=year,branch=branch,feature=PATH_BASE,kind=kind,h=h,n=len(z),
                                       coverage=coverage[cols].values,ic=ic,spread=spread[:-1])))
    result=pd.concat(res,ignore_index=True)
    result.to_csv(OUT/f'trajectory-{year}.csv',index=False)
    print(year,len(result),flush=True)
def trajectory_screen():
    for yr in range(2021,2024):trajectory_audit(yr)
    sample=pd.concat([pd.read_csv(OUT/f'trajectory-{y}.csv') for y in range(2021,2024)])
    frozen={}
    for branch in ['B','EV']:
        data=sample[sample.branch==branch].copy()
        t=data.groupby(['feature','kind']).agg(coverage=('coverage','min'),spread=('spread','min'),low=('ic','min'),high=('ic','max'),signal=('ic','mean'),count=('ic','count')).reset_index()
        t=t[(t['count']==9)&(t.coverage>.95)&(t.spread>.015)&((t.low>0)|(t.high<0))]
        t=t.sort_values('signal',key=lambda a:a.abs(),ascending=False)
        t['name']=t.feature+'__'+t.kind
        t=t.drop_duplicates('feature')
        print(branch,len(t),t.head(5).round(4).to_string(index=False),flush=True)
        cols=[name+'30' for name in t.name]
        f=pd.concat([pd.read_parquet(OUT/f'paths-{y}.parquet',columns=K+cols) for y in range(2021,2024)])
        if branch=='EV':
            b=pd.read_parquet(E/'panel.parquet',columns=K+['keep_B'])
            f=f.merge(b[b.keep_B][K],on=K,validate='1:1')
        corr=f.groupby('date')[cols].rank(pct=True).corr().abs()
        chosen=[]
        for item in cols:
            if len(chosen)==3:break
            if chosen and corr.loc[item,chosen].max()>=.7:continue
            if any(item.split('__')[0].removesuffix('_xs_rank')==c.split('__')[0].removesuffix('_xs_rank') for c in chosen):continue
            chosen.append(item)
        frozen[branch]=[c[:-2] for c in chosen]
    print(frozen,flush=True)
    write('path-selection.json',dict(features=frozen,discovery=[2021,2022,2023],evaluation=[2024,2025,2026],
          criteria='All nine IC signs agree across 3 years x 3 horizons; coverage >95%, top 3 |mean|; rank correlation below .70 at horizon 30. One transformation per input.',
          windows=WINDOWS,transforms=TRANSFORMS,base=PATH_BASE))
if __name__=='__main__' and sys.argv[1]=='trajectory':trajectory_screen()

def daily_ic(frame,key,target):
    ranks=frame.groupby('date')[[key,target]].rank()
    ranks-=ranks.groupby(frame.date).transform('mean')
    cov=(ranks[key]*ranks[target]).groupby(frame.date).sum()
    return cov/(ranks.pow(2).groupby(frame.date).sum().prod(axis=1)**.5)
def paired(sample):
    x=sample.dropna().to_numpy()
    rng=np.random.default_rng(20261212)
    n=len(x)
    bs=[]
    for _ in range(20):
        base=rng.integers(0,n,(100,(n+21)//22))
        idx=(base[:,:,None]+np.arange(22)).reshape(100,-1)[:,:n]%n
        bs.extend(x[idx].mean(axis=1))
    return dict(days=n,delta=float(x.mean()),lower=np.quantile(bs,.025),upper=np.quantile(bs,.975))
def mark_breaks(a):
    sessions=pd.read_parquet(R/'us_q051_price_repair/20261129-v1/inputs/open.parquet',columns=[]).index
    invalid=pd.Series(False,index=a.index)
    for symbol,event in [('NVDA','2024-06-10'),('TOELY','2026-07-13')]:
        i=sessions.get_loc(event)
        invalid |= a.symbol.eq(symbol)&a.date.isin(sessions[i-11:i-1])
    return invalid

def measure(single=False,clean=False):
    from sklearn.metrics import roc_auc_score
    a=pd.concat([pd.read_parquet(OUT/f'scored-{y}.parquet') for y in range(2024,2027)],ignore_index=True)
    if single:
        extra=pd.concat([pd.read_parquet(p) for p in (OUT/'jobs').glob('*/isolated.parquet')],ignore_index=True)
        volumes=pd.concat([pd.read_parquet(OUT/f'volume-{y}.parquet') for y in range(2024,2027)],ignore_index=True)
        n=len(a)
        a=a.merge(extra,on=K,validate='1:1').merge(volumes,on=K,validate='1:1')
        assert len(a)==n
    a=a.sort_values(K).reset_index(drop=True)
    assert a.duplicated(K).sum()==0
    if clean:
        invalid=mark_breaks(a)
        a.loc[invalid,K+['keep_B','net','long']].to_csv(OUT/'price-reserves.csv',index=False)
        a.loc[invalid,['net','long']]=np.nan
    variants=['refit','plus','path20','path30','path50']
    report=[];daily={};rankings=[]
    for arm in ['B','EV']:
        data=a if arm=='B' else a[a.keep_B]
        if single:
            variants=['refit']+(list(SINGLE) if arm=='B' else [f'volume{h}' for h in WINDOWS])
        for variant in variants:
            score=variant if arm=='B' else 'ev_'+variant
            p=variant if arm=='B' else 'prob_'+variant
            temp=data.sort_values(['date',score,'oracle_rank','symbol'],ascending=[True,False,True,True]).copy()
            temp['priority']=temp.groupby('date').cumcount()+1
            if arm=='B':
                first=(temp.priority<=10)&(temp[score]>.50)&(temp[variant+'_auc']>=.50)
                if variant=='refit':assert first.equals(temp.keep_B)
            else:
                first=temp.priority==1
            selections=temp.loc[first].copy()
            rankings.append(selections[K+['priority','net','long']].assign(arm=arm,method=variant))
            actual=temp.dropna(subset=['net'])
            daily[(arm,variant,'ic')]=daily_ic(actual,score,'long' if arm=='B' else 'net')
            for metric in ['net','long']:
                daily[(arm,variant,metric)]=100*selections.groupby('date')[metric].mean()
            daily[(arm,variant,'brier')]=((actual[p]-actual.long)**2).groupby(actual.date).mean()
            for year in [0,2024,2025,2026]:
                allrows=actual if year==0 else actual[actual.date.dt.year==year]
                top=selections if year==0 else selections[selections.date.dt.year==year]
                known=top.dropna(subset=['net'])
                ic=daily[(arm,variant,'ic')]
                if year:ic=ic[ic.index.year==year]
                report.append(dict(branch=arm,variant=variant,year=year,n=len(allrows),picks=len(top),observed=len(known),
                    symbols=known.symbol.nunique(),auc=roc_auc_score(allrows.long,allrows[p]),ic=ic.mean(),
                    brier=((allrows[p]-allrows.long)**2).mean(),win=100*known.long.mean(),net=100*known.net.mean(),
                    daily_net=100*known.groupby('date').net.mean().mean()))
    table=pd.DataFrame(report)
    target=OUT/'exploratory' if single else OUT
    if clean:target=target/'checked'
    target.mkdir(exist_ok=True)
    table.to_csv(target/'evaluation.csv',index=False)
    pd.concat(rankings,ignore_index=True).to_parquet(target/'picks.parquet',index=False)
    s=pd.DataFrame(daily).sort_index()
    s.to_csv(target/'paired-days.csv')
    deltas=pd.DataFrame([dict(branch=arm,variant=method,metric=metric,**paired(s[arm,method,metric]-s[arm,'refit',metric])) for arm,method,metric in daily if method!='refit'])
    deltas.to_csv(target/'intervals.csv',index=False)
    print(table[table.year==0].round(5).to_string(index=False))
    print(deltas[deltas.metric.isin(['ic','net'])].round(5).to_string(index=False))
if __name__=='__main__' and sys.argv[1]=='measure':measure()

@lru_cache(maxsize=3)
def trajectory_inputs(year):
    selection=read(OUT/'path-selection.json')['features']
    cols=list(dict.fromkeys(v.split('__')[0] for group in selection.values() for v in group))
    by_h={b:{h:[c+str(h) for c in group] for h in WINDOWS} for b,group in selection.items()}
    names=[c for group in by_h.values() for values in group.values() for c in values]
    daily=pd.read_parquet(OUT/f'paths-{year}.parquet',columns=K+names)
    return cols,by_h,names,daily
SINGLE={'sma250':['sma250_distance'],'rank20':['momentum_250_xs_rank__delta20'],'vol50':['rolling_volatility_60__z50']}
def pathjob(key):
    from scripts.research import us_q051_feature_groups_20261116 as base
    from modelFactory.oracle_path import directional as d
    from modelFactory.oracle_path.directional_metrics import predict
    from unittest.mock import patch
    folder=OUT/'jobs'/key
    single=sys.argv[1]=='single'
    if single and (not (folder/'scores.parquet').exists() or (folder/'isolated.parquet').exists()):return key
    if not single and (folder/'pathdone.json').exists():return key
    year=int(key[:4])
    calendar,registry,benchmark,test,plan,x=settings(year)
    cols,by_h,names,daily=trajectory_inputs(year)
    source=Path(PLAN[str(year)]['root'])/'directional_inputs'/(key[-4:]+'.parquet')
    f=pd.read_parquet(source,columns=K+cols+(['sma250_distance'] if single else []))
    train=pd.read_parquet(folder/'evtrain.parquet')
    ids=f.loc[f.date.isin(calendar),K]
    a=paths(f,calendar,cols,ids)[K+names]
    evcols=sum(by_h['EV'].values(),[])
    hist=train[K].merge(a[K+evcols],on=K,how='left',validate='1:1')
    if single:
        a=a.merge(f[K+['sma250_distance']],on=K,validate='1:1')
    else:hist.to_parquet(folder/'evpaths.parquet',index=False)
    if not (folder/'scores.parquet').exists():
        write(f'jobs/{key}/pathdone.json',dict(n=0));return key
    z=pd.read_parquet(folder/'scores.parquet').merge(daily,on=K,validate='1:1')
    task=next(t for t in plan['tasks'] if t['key']==key)
    bars=base.repair_bars(pd.read_parquet(task['source']))
    preds=[]
    for symbol,g in bars[bars.symbol.isin(z.symbol.unique())].groupby('symbol'):
        t=z[z.symbol==symbol].copy()
        y=d.labels(g,calendar,d.Settings(horizon_sessions=10),registry.get(symbol,()))
        panel=base.common_panel(g,benchmark,calendar).merge(y,on='date',validate='1:1')
        panel=panel.merge(a,on=K,how='left',validate='1:1')
        groups={str(h):B29[24:]+by_h['B'][h] for h in WINDOWS}
        if single:groups={name:B29[24:]+v for name,v in SINGLE.items()}
        with patch.object(base,'GROUPS',groups):
            weights,meta=base.fit_variants(panel,year,42)
        if not weights:raise ValueError((key,symbol,meta))
        if not pd.Timestamp(meta['available'])<t.date.min():raise ValueError('Timing')
        for key_name,w in weights.items():
            label=key_name if single else 'path'+key_name
            t[label]=predict(w,t)
            t[label+'_auc']=meta['metrics'][key_name]['auc']
        preds.append(t)
    pred=pd.concat(preds,ignore_index=True)
    assert len(pred)==len(z)
    if single:
        pred[K+[c+suffix for c in SINGLE for suffix in ('','_auc')]].to_parquet(folder/'isolated.parquet',index=False)
        return key
    pred.to_parquet(folder/'pathpred.parquet',index=False)
    write(f'jobs/{key}/pathdone.json',dict(n=len(pred)))
    return key
if __name__=='__main__' and sys.argv[1]=='estimate':
    for yr in map(int,sys.argv[2:]):estimate(yr)
if __name__=='__main__' and sys.argv[1]=='validate_features':validate_features()
if __name__=='__main__' and sys.argv[1]=='volumes':
    for yr in [2024,2025,2026]:estimate(yr,True)
if __name__=='__main__' and sys.argv[1]=='final':measure(True)
if __name__=='__main__' and sys.argv[1]=='checked':
    measure(clean=True)
    measure(True,True)
if __name__=='__main__' and sys.argv[1] in ('pathjobs','single'):
    from concurrent.futures import ProcessPoolExecutor
    tasks=[t['key'] for t in read(D/'protocol.json')['tasks'] if t['year']>=2024]
    with ProcessPoolExecutor(max_workers=int(sys.argv[2])) as pool:
        for i,k in enumerate(pool.map(pathjob,tasks)):
            if (i+1)%10==0 or i+1==len(tasks):print(i+1,len(tasks),k,flush=True)

def compare_priority():
    """Keep the original B candidates. Mask unknown outcomes only after ranking."""
    data=pd.concat([pd.read_parquet(OUT/f'scored-{y}.parquet') for y in range(2024,2027)],ignore_index=True)
    data=data.loc[data.keep_B].copy()
    data.loc[mark_breaks(data),['net','long']]=np.nan
    result=[]
    for k in (1,3,5,10):
        baseline={}
        for score in ['B','ev_refit','ev_plus','ev_path20','ev_path30','ev_path50']:
            assert data[score].notna().all()
            ordered=data.sort_values(['date',score,'oracle_rank','symbol'],ascending=[True,False,True,True])
            chosen=ordered.groupby('date').head(k)
            for year in (0,2024,2025,2026):
                group=chosen if year==0 else chosen[chosen.date.dt.year==year]
                daily=group.groupby('date').net.mean()*100
                if score=='ev_refit':
                    baseline[year]=daily
                result.append(dict(top=k,year=year,method=score,observed=group.net.count(),
                    win=100*group.long.mean(),net=100*group.net.mean(),
                    **(paired(daily-baseline[year]) if year in baseline else {})))
                if k==10 and year in baseline:
                    np.testing.assert_allclose(daily,baseline[year],atol=1e-10,equal_nan=True)
    out=pd.DataFrame(result)
    out.to_csv(OUT/'checked'/'priority.csv',index=False)
    print(out.query("year==0 and top<10").round(4).to_string(index=False))

if __name__=='__main__' and sys.argv[1]=='priority':compare_priority()

def verify_windows():
    calendar=pd.bdate_range('2026-01-02',periods=65)
    grid=pd.MultiIndex.from_product([['A','B'],calendar], names=['symbol','date']).to_frame(index=False)
    grid['v']=np.tile(np.arange(65,dtype=float),2)
    grid.loc[grid.symbol=='B','v']=3.
    dates=grid.loc[grid.date==calendar[51],K]
    original=paths(grid,calendar,['v'],dates)
    for h in WINDOWS:
        assert original.loc[0,f'v__delta{h}']==h
        assert original.loc[0,f'v__bend{h}']==0
        assert original.loc[1,f'v__z{h}']==0
        np.testing.assert_allclose(original.loc[0,f'v__z{h}'],(h+1)/2/np.arange(h).std(),rtol=1e-6)
    grid.loc[grid.date>calendar[51],'v']=1.e9
    pd.testing.assert_frame_equal(original,paths(grid,calendar,['v'],dates))
    missing=paths(grid.drop(index=21),calendar,['v'],dates)
    assert missing.loc[0,'v__delta20']==20
    assert missing.loc[0,['v__delta30','v__bend50','v__z30']].isna().all()
    pd.testing.assert_series_equal(missing.loc[1],original.loc[1])
    short=paths(grid.iloc[:5],calendar[:5],['v'],grid.iloc[:5])
    assert short.filter(like='v__').isna().all().all()
    print('OK: delta, bend, z, constant, short, missing, future, separate symbols')

if __name__=='__main__' and sys.argv[1]=='verify':verify_windows()

