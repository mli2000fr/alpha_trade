"""Paired duration ranking on the archived annual pilots. No online data or model writes."""
import json
from unittest.mock import patch
import pandas as pd
import numpy as np
from scripts.research import us_p4_signal_decay_20261214 as p4
from scripts.research.us_p3_holding_time_20261214 import OUT, PLAN, YEARS
from scripts.research import us_p5_execution_costs_20261214 as costs

runner=p4.runner
st=runner.st


def load():
    assert json.loads((OUT/'plan.json').read_text())==PLAN
    records=[]
    for year in YEARS:
        path=OUT/str(year)
        meta=json.loads((path/'done.json').read_text())
        assert runner.p1.digest(path/'predictions.parquet')==meta['scores']
        assert runner.p1.digest(path/'models.joblib')==meta['model']
        assert pd.Timestamp(meta['known'])<pd.Timestamp(meta['check_end'])<pd.Timestamp(meta['start'])
        part=pd.read_parquet(path/'predictions.parquet')
        assert part.date.dt.year.eq(year).all() and len(part)==meta['selected']
        records.append(part)
    pred=pd.concat(records,ignore_index=True)
    signals=p4.read('signals')
    f=signals.merge(pred,on=['date','symbol'],how='left',validate='1:1',suffixes=('','_copy'))
    neutral=f.date.dt.year!=pd.to_datetime(f.day).dt.year
    assert len(pred)==10448 and len(f)==10492 and neutral.sum()==44
    assert f.duration.isna().eq(neutral).all() and f.lost.isna().eq(neutral).all()
    for c in ('B','oracle_rank'):
        np.testing.assert_allclose(f[c],f[c+'_copy'],atol=1.e-9,equal_nan=True)
    return f


def evaluate(m,signals):
    # Outcomes are joined here for audit only, never provided to the pilot.
    truth=[]
    indices={d[0]:j for j,d in enumerate(m.days)}
    for t in signals.itertuples():
        j=indices[t.day]
        if j+10>=len(m.days):
            continue
        entry=m.days[j][8][t.symbol]
        stop=round(entry*.95,2)
        age=10
        for a in range(10):
            bars=m.days[j+a][4][t.symbol][1]
            if np.any(bars[:,1]<=stop):
                age=a+1
                break
        truth.append((t.day,t.symbol,age))
    f=signals.merge(pd.DataFrame(truth,columns=['day','symbol','actual']),on=['day','symbol'],validate='1:1')
    y=pd.read_parquet(p4.OUT/'cohorts.parquet')
    f=f.merge(y[['day','symbol','ret']],on=['day','symbol'],validate='1:1').dropna(subset=['duration','ret'])
    f['actual_lost']=f.actual.where(f.ret<=0,0)
    assert f.loc[f.ret>0,'actual'].eq(10).all()
    rows=[]
    for year,g in [('all',f),*f.groupby(f.date.dt.year)]:
        for target,col in [('duration','actual'),('lost','actual_lost')]:
            err=g[col]-g[target]
            null=g[col]-g[target+'_mean']
            rows.append(dict(year=year,target=target,n=len(g),forecast=g[target].mean(),actual=g[col].mean(),
                 mae=err.abs().mean(),rmse=(err.pow(2).mean())**.5,baseline_rmse=(null.pow(2).mean())**.5,
                 r2_vs_past=1-err.pow(2).sum()/null.pow(2).sum(),spearman=g[col].corr(g[target],method='spearman')))
    pd.DataFrame(rows).to_csv(OUT/'accuracy.csv',index=False)
    for key in ('duration','lost'):
        f['group']=pd.qcut(f[key],5,labels=False)+1
        stats=f.assign(win=f.ret>0,early=f.actual<=2).groupby('group').agg(
            n=('symbol','size'),estimated=(key,'mean'),days=('actual','mean'),
            unprofitable_days=('actual_lost','mean'),early=('early','mean'),win=('win','mean'),ret=('ret','mean'))
        stats.to_csv(OUT/(key+'-buckets.csv'))
    print(pd.DataFrame(rows[:2]).round(4).to_string(index=False),flush=True)


def adjust(ev,forecast):
    """Do not promote negative EV by dividing it by a large duration."""
    if not np.isfinite(forecast).all() or np.min(forecast)<1:
        raise ValueError('Durée absente ou invalide')
    return np.where(ev>0,ev/forecast,ev)


def pilot(m,signals,rule,is_p2):
    original=m.order
    values=signals.set_index(['i','symbol'])
    score=values.score.to_dict()
    denominator=(values.duration if rule=='duration' else 1+values.lost).to_dict()
    def ranking(case,i,syms,ev,ranks,held,nav):
        if not syms or np.isnan(ev).all():
            return original(case,i,syms,ev,ranks,held,nav)
        if rule!='base':
            ev=adjust(ev,np.array([denominator[i,s] for s in syms]))
        base=original(case,i,syms,ev,ranks,held,nav)
        if not is_p2 or len(base)<=1:
            return base
        q=pd.Series([score[i,s] for s in base],index=base)
        rank=q.rank(ascending=False,method='average')+np.arange(len(base))
        return list(rank.sort_values(kind='stable').index)
    with patch.object(m,'order',ranking):
        choices=st.simulate(m,'T3',100000,'pilot5')[-1]
    sel=pd.DataFrame([(pd.Timestamp(m.days[j][0]),s,w) for j,d in enumerate(choices) for s,w in d.items()],
                     columns=['day','symbol','weight'])
    g=runner.p1.features(m,sel)
    g['a']=(1-2*(1-85/100)*g.pct_low20).fillna(.75)
    g['score']=[score[m.days[j][1],s] for j,s in zip(g.session,g.symbol)]
    g['joint']=(g.a*(1+.2*g.score)).clip(upper=1)
    if rule=='base':
        ref=p4.read('ranked' if is_p2 else 'original')
        pd.testing.assert_frame_equal(g[ref.columns],ref,rtol=0,atol=1e-12)
    return g


def orderbook(m,g,profile):
    if profile=='P4':
        flags=pd.read_parquet(p4.OUT/'cohorts.parquet',columns=['session','symbol','stock'])
        g=g.merge(flags,on=['session','symbol'],how='left',validate='1:1')
        assert g.stock.notna().all()
        g.loc[g.stock,'a']*=.5
    return runner.guide(m,g,profile=='P2')


def metrics(tr, index):
    age=(tr.exit_date.dt.date.map(index)-tr.entry_date.dt.date.map(index)+1).clip(upper=10)
    assert age.between(1,10).all()
    w=tr.pnl>0
    return dict(mean_duration=age.mean(),mean_winner=age[w].mean(),mean_loser=age[~w].mean(),
                lost_sessions=age[~w].sum(),early=int((age<=2).sum()),winners=int(w.sum()),
                mean_gain=tr.pnl[w].mean(),mean_loss=tr.pnl[~w].mean(),net_per_slot_day=tr.pnl.sum()/age.sum())

def run():
    signals=load()
    m=runner.load_market()
    evaluate(m,signals)
    ref=pd.read_csv(p4.OUT/'results.csv')
    index={d[0]:j for j,d in enumerate(m.days)}
    out=[]
    annual=[]
    curves=pd.DataFrame(index=list(index))
    books={}
    for rule in ('base','duration','lost'):
        for p2 in (False,True):
            g=pilot(m,signals,rule,p2)
            for profile in (['P2'] if p2 else ['P1A','P4']):
                targets=orderbook(m,g,profile)
                name=profile+'_'+rule
                books[name]=targets
                pd.DataFrame([(m.days[j][0],j,s,w) for j,d in enumerate(targets) for s,w in d.items()],
                    columns=['day','session','symbol','weight']).to_parquet(OUT/(name+'-targets.parquet'),index=False)
                for bp in PLAN['fees_bp']:
                    with patch.object(st,'FEE',bp/10000):
                        for k in PLAN['capital']:
                            v,tr,bu,curve,daily,_=st.simulate(m,'T3',k,'mirror5',targets)
                            assert len(bu)+v['misses']==len(g) and daily.held.max()<=5
                            orig,=ref.loc[(ref.initial==k)&(ref.fee_bp==bp)&
                              (ref.profile==('P2' if p2 else 'P1A'))&
                              (ref.rule==('stock' if profile=='P4' else 'base'))].itertuples()
                            if rule=='base':
                                for c in ('final','fees','dd_pct','win_pct','n','exposure_pct'):
                                    assert abs(v[c]-getattr(orig,c))<1e-6,(name,k,bp,c)
                            v.update(profile=profile,rule=rule,fee_bp=bp,delta_dd=v['dd_pct']-orig.dd_pct,
                                     delta_ret=v['return_pct']-orig.return_pct,**metrics(tr,index))
                            v['pass_pair']=v['delta_dd']>=-1.e-8 and v['delta_ret']>1.e-8
                            out.append(v)
                            if k==4000 and bp==8:
                                print(name,round(v['return_pct'],2),round(v['dd_pct'],2),v['n'],flush=True)
                                tr.to_parquet(OUT/(name+'-trades.parquet'),index=False)
                                curves[name]=daily.equity.values
                                start=k
                                for year,f in curve.groupby(curve.timestamp.dt.year):
                                    eq=f.equity
                                    annual.append(dict(profile=profile,rule=rule,year=year,
                                      ret=100*(eq.iloc[-1]/start-1),dd=100*(eq/eq.cummax().clip(lower=start)-1).min()))
                                    start=eq.iloc[-1]
                pd.DataFrame(out).to_csv(OUT/'results.csv',index=False)
                curves.to_csv(OUT/'curves.csv',index_label='date')
                pd.DataFrame(annual).to_csv(OUT/'annual.csv',index=False)
    assert len(out)==90
    instruments=sorted({s for ts in books.values() for g in ts for s in g})
    pricing=costs.market_costs(m,instruments)
    audit=[]
    for name,targets in books.items():
        profile,rule=name.split('_')
        for k in PLAN['capital']:
            r=costs.simulate(m,targets,pricing,k,'all')[0]
            audit.append(dict(profile=profile,rule=rule,**r))
    pd.DataFrame(audit).to_csv(OUT/'variable-costs.csv',index=False)
    print('30 archived controls, 60 duration tests, 45 P5 sensitivity replays',flush=True)


if __name__=='__main__':
    run()

