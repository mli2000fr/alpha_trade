"""Prospective recalibration of the economic forecast, keeping B and T0/T3 priorities frozen."""
from scripts.research import us_p6_kelly_20261213 as p6
from scripts.research.us_p6_kelly_20261213 import (replay,p3,folder,CAPITALS,digest,atomic_json,
    Path,np,pd,YEARS)
import sys

OUT=Path('artifacts/research/us_ev_online/20261213-v1')
SRC=p6.OUT/'outcomes.parquet'
METHODS=('C1','C2','C3')
HORIZON=10
PRIOR=126
POOL=504
RECENT=126

def build(m,history):
    y=pd.read_parquet(SRC).query("level=='raw'")[['entry','symbol','net']]
    assert len(y)==10342
    estimates=p6.estimates(m)
    records=[]
    for j,(day,i,stamp,n,path,syms,ev,*_) in enumerate(m.days):
        signal=history.clock[i-1]
        assert pd.Timestamp(day)==history.clock[i]
        for s,e in zip(syms,ev if syms else []):
            if (signal,s) not in estimates:
                assert not np.isfinite(e) and signal.year!=day.year
                continue
            (p,g,l),(ap,ag,al)=estimates[signal,s]
            assert abs(e-(p*g-(1-p)*l))<1.e-10
            records.append((j,signal,day,s,day.year,p,g,l,e,ap,ag,al,ap*ag-(1-ap)*al))
    z=pd.DataFrame(records,columns=['j','signal','entry','symbol','year','p','g','l','raw','ap','ag','al','annual'])
    z=z.merge(y,how='left',on=['entry','symbol'],validate='1:1')
    assert z.j.is_monotonic_increasing and len(z)==10448 and z.net.count()==10342
    return z

def online(z):
    # Slates are always predicted whole. Incomplete paths are excluded only from historical labels.
    j=z.j.to_numpy()
    year=z.year.to_numpy()
    y=z.net.to_numpy()
    raw=z.raw.to_numpy()
    p,g,l=[z[k].to_numpy() for k in ('p','g','l')]
    result=np.empty((len(j),len(METHODS)*3+2))
    receipts=[]
    for t,first,size in zip(*np.unique(j,return_index=True,return_counts=True)):
        sl=slice(first,first+size)
        # Last date allowed to enter is t-11, so open11 has occurred by signal close t-1.
        end=np.searchsorted(j,t-HORIZON)
        past=np.arange(np.searchsorted(j,t-HORIZON-POOL),end)
        past=past[np.isfinite(y[past])]
        if len(past):assert j[past[-1]]+HORIZON<t
        current=past[(j[past]>=t-HORIZON-RECENT)&(year[past]==year[first])]
        n=len(np.unique(j[current]))
        days=len(np.unique(j[past]))
        w=days/(days+PRIOR)
        # C1. Correct a share of the recent error of this vintage, preserving raw G,L.
        bias=(y[current]-raw[current]).mean()*n/(n+PRIOR) if n else 0.
        ev1=raw[sl]+bias
        prob1=np.clip((ev1+l[sl])/(g[sl]+l[sl]),.001,.999)
        # C2. Pool each predicted component with the empirical B outcomes, not the Oracle pool.
        win=past[y[past]>0]
        loss=past[y[past]<=0]
        prob2=p[sl]*(1-w)+w*len(win)/len(past) if days else p[sl]
        gain2=g[sl]*(1-w)+w*y[win].mean() if len(win) else g[sl]
        loss2=l[sl]*(1-w)-w*y[loss].mean() if len(loss) else l[sl]
        # C3. Split common drift and within-date spread. Anchor the drift on zero
        # and shrink the fitted slope toward 0.5. Never invert the original order.
        center=w*y[past].mean() if days else 0.
        slope=.5
        if days:
            dates,start,count=np.unique(j[past],return_index=True,return_counts=True)
            means=np.add.reduceat(raw[past],start)/count
            spread=raw[past]-np.repeat(means,count)
            variance=spread@spread
            if variance>1.e-12:
                slope=np.clip(.5*(1-w)+w*(spread@y[past])/variance,0.,1.)
        ev3=center+slope*(raw[sl]-raw[sl].mean())
        prob3=np.clip((ev3+l[sl])/(g[sl]+l[sl]),.001,.999)
        result[sl]=np.column_stack([prob1,g[sl],l[sl],prob2,gain2,loss2,prob3,g[sl],l[sl],
                                    np.full(size,center),np.full(size,y[past].mean() if days else 0.)])
        receipts.append((t,days,n,len(past),j[past[-1]]+HORIZON if days else -1,bias,center,slope))
    assert np.isfinite(result).all()
    out=z.copy()
    for i,method in enumerate(METHODS):
        p0,g0,l0=result[:,3*i:3*i+3].T
        out[method]=p0*g0-(1-p0)*l0
        out[method+'_p']=p0
        out[method+'_g']=g0
        out[method+'_l']=l0
    out['center']=result[:,-2]
    out['mean']=result[:,-1]
    out['zero']=0.
    return out,pd.DataFrame(receipts,columns=['j','days','vintage_days','rows','last_maturity','bias','center','slope'])

def prepare(m,history):
    OUT.mkdir(exist_ok=True,parents=True)
    spec=dict(script=digest(__file__),engine=digest(p6.__file__),labels=digest(SRC),
       source=digest(p6.OUT/'protocol.json'),prior=PRIOR,pool=POOL,recent=RECENT,primary='C2',
       objective='MSE vs raw, annual, zero and rolling mean. Annual bias, sign, economic replay.',
       rules=['gate','joint'],capital=list(CAPITALS),priorities=['T0','T3'],retain=[False,True])
    atomic_json(OUT/'protocol.json',spec)
    z=build(m,history)
    out,audit=online(z)
    assert (audit.last_maturity<audit.j).all()
    for cutoff in [165,505,885,1210]:
        test=z[z.j<=cutoff].copy()
        test.loc[test.j+HORIZON>=cutoff,'net']=1.5
        check,_=online(test)
        cols=[*METHODS,'center','mean']
        pd.testing.assert_frame_equal(check[cols],out.loc[out.j<=cutoff,cols],check_exact=True)
    out.to_parquet(OUT/'forecasts.parquet',index=False)
    audit.to_csv(OUT/'chronology.csv',index=False)
    print('PASS chronology',len(z),len(audit),flush=True)
    return out

def run():
    m=replay.Market()
    history=p6.Window(m)
    z=prepare(m,history)
    previous=pd.read_csv(p6.OUT/'comparison.csv')
    records=[]
    annual=[]
    # Freshly replayed controls verify original T3 ordering and P6 gate/portfolio.
    original=p6.estimates(m)
    for case in ('T0','T3'):
        for rule in ('base','adjusted-gate','adjusted-joint'):
            info,tr,bu,curve,d,audit=p6.simulate(m,case,4000,rule,original,history)
            if rule=='base':replay.verify(folder(4000,case),tr,bu,curve,d)
            old=pd.read_parquet(p6.OUT/'4000'/case/rule/'curve.parquet')
            pd.testing.assert_frame_equal(curve,old,rtol=0,atol=1.e-7)
    for method in METHODS:
        blocks=z[[method+'_'+c for c in 'pgl']].to_numpy()
        dictionary={(date,s):(tuple(x),None) for date,s,x in zip(z.signal,z.symbol,blocks)}
        for rule in ('gate','joint'):
            for keep in (False,True):
                for k in (4000,2000,6000,8000,10000):
                    for case in ('T0','T3'):
                        path=OUT/('retain' if keep else 'strict')/str(k)/case/(method+'-'+rule)
                        path.mkdir(exist_ok=True,parents=True)
                        info,tr,bu,curve,d,audit=p6.simulate(m,case,k,'raw-'+rule,dictionary,history,keep)
                        accepted=audit[audit.final>0]
                        assert len(accepted)==len(bu) and (accepted.ev.dropna()>0).all()
                        assert keep or accepted.ev.notna().all()
                        if rule=='joint':
                            assert accepted[accepted.ev.notna()].risk_moment.le(1.+1.e-10).all()
                        info.update(rule=method+'-'+rule,retain=keep,boundary_buys=int(accepted.ev.isna().sum()),
                            cuts=int((accepted.final<accepted.native).sum()),insufficient=int(audit.insufficient.sum()),buys=len(bu))
                        records.append(info)
                        tr.to_csv(path/'trades.csv',index=False)
                        bu.to_csv(path/'buys.csv',index=False)
                        d.to_csv(path/'daily.csv',index=False)
                        curve.to_parquet(path/'curve.parquet',index=False)
                        audit.to_parquet(path/'sizing.parquet',index=False)
                        start=k
                        for year,g in curve.groupby(curve.timestamp.dt.year):
                            end=g.equity.iloc[-1]
                            closed=tr[tr.exit_date.dt.year.eq(year)]
                            annual.append(dict(case=case,initial=k,rule=info['rule'],year=year,retain=keep,
                                return_pct=100*(end/start-1),dd_pct=100*(g.equity/np.maximum(start,g.equity.cummax())-1).min(),
                                exposure=100*(g.gross/g.equity).mean(),win_pct=100*(closed.pnl>0).mean(),trades=len(closed)))
                            start=end
                        if k==4000:print(len(records),case,info['rule'],keep,round(info['return_pct'],2),round(info['dd_pct'],2),flush=True)
                        atomic_json(OUT/'progress.json',dict(done=len(records),total=120,last=info['rule']))
    assert len(records)==120
    selected=['base','raw-gate','adjusted-gate','raw-joint','adjusted-joint']
    pd.concat([previous[previous.rule.isin(selected)],pd.DataFrame(records)]).to_csv(OUT/'comparison.csv',index=False)
    old=pd.read_csv(p6.OUT/'comparison_annual.csv')
    pd.concat([old[old.rule.isin(selected)],pd.DataFrame(annual)]).to_csv(OUT/'annual.csv',index=False)
    atomic_json(OUT/'validated.json',dict(status='PASS',controls=6,simulations=120,
        hashes={f:digest(OUT/f) for f in ('comparison.csv','annual.csv','protocol.json','forecasts.parquet','chronology.csv')}))

if __name__=='__main__':run()
