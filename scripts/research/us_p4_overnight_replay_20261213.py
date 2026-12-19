"""Independent P4 replay. Accounting mirrors us_b_allocation_20261213.simulate(base)."""
from scripts.research import us_p4_overnight_20261213 as fit
from scripts.research.us_p4_overnight_20261213 import OUT, RANK, p3, replay, FEE, atomic_json, digest
from scripts.research.us_b_marginal_capital_20261213 import folder
from scripts.research.us_b_allocation_20261213 import SymbolTradeTracker,ConsecutiveLossTracker,STEP
from math import floor,isfinite
import pandas as pd
import numpy as np
from sklearn.metrics import roc_auc_score


def predict(m):
    assert digest(RANK)==p3.read(RANK.with_suffix('.json'))['sha256']
    spec=p3.read(OUT/'design.json')
    assert digest(fit.__file__)==spec['training_script']
    prices=[pd.read_parquet(replay.DATA/(f+'.parquet')) for f in fit.FIELDS]
    close=prices[3]
    assert all(f.index.equals(close.index) and f.columns.equals(close.columns) for f in prices)
    ranks=pd.read_parquet(RANK).reindex(index=close.index,columns=close.columns).clip(upper=180).fillna(180).to_numpy()
    a=np.stack([f.to_numpy(float) for f in prices])
    assert digest(fit.SPLITS)==spec['splits']
    fit.align_prices(a.transpose(1,2,0),close.index,close.columns)
    assert close.index[-1]==pd.Timestamp('2026-10-01')
    # Known Friday following the final Thursday. Calendar only, no outcome appended.
    clock=close.index.append(pd.DatetimeIndex(['2026-10-02']))
    rows=[]
    for j,(day,i,_,_,_,symbols,*_) in enumerate(m.days):
        eligible=set().union(*(m.days[k][5] for k in range(max(0,j-9),j+1)))
        for s in sorted(eligible):
            rows.append((j,i-1,s,m.cols[s],day.year,s in symbols))
    frame=pd.DataFrame(rows,columns=['session','ix','symbol','col','year','candidate'])
    out=[]
    for year in fit.YEARS:
        model=OUT/f'gap-{year}.txt'
        meta=p3.read(OUT/f'train-{year}.json')
        assert meta['model']==digest(model) and meta['script']==spec['training_script']
        booster=fit.lgb.Booster(model_file=str(model))
        z=frame[frame.year==year].copy()
        i=z.ix.to_numpy()
        c=z.col.to_numpy()
        assert pd.Timestamp(meta['last_label'])<clock[i.min()]
        assert (ranks[i[z.candidate],c[z.candidate]]<=179).all()
        w=a[:,i[:,None]+np.arange(-60,1),c[:,None]]
        ok=fit.valid(w)
        # A concurrent price break in the panel lacks a certified conversion.
        # Quarantine only from the moment the gap is observed.
        split=clock.get_loc('2026-07-13')
        ok &= ~(z.symbol.isin(['AVB','SFBS','MNST','TOELY']).to_numpy()&(i>=split)&(i-60<split))
        with np.errstate(divide='ignore',invalid='ignore'):
            x=fit.features(w,ranks[i[:,None]+np.arange(-9,1),c[:,None]],close.SPY.to_numpy(),clock,i)
        assert x.columns.tolist()==booster.feature_name()
        ok &= np.isfinite(x.to_numpy()).all(1)
        prob=np.full(len(z),np.nan)
        raw=booster.predict(x.loc[ok],raw_score=True,validate_features=True,num_threads=2)
        prob[ok]=fit.expit(raw*meta['scale']+meta['offset'])
        z=z.assign(signal=clock[i],day=clock[i+1],following=clock[i+2],score=prob,
                   threshold=meta['cutoff'],flag=prob>=meta['cutoff'])
        # Independent outcome audit after probabilities are frozen.
        mature=(i+2<len(close))
        pos=np.flatnonzero(mature)
        gap=np.full(len(z),np.nan)
        prev=a[3,i[pos]+1,c[pos]]
        nxt=a[0,i[pos]+2,c[pos]]
        use=(prev>0)&(nxt>0)
        gap[pos[use]]=nxt[use]/prev[use]-1
        z['gap']=gap
        z['drop']=False
        z.loc[z.index[pos[use]],'drop']=nxt[use]<.95*prev[use]
        out.append(z)
    pred=pd.concat(out,ignore_index=True)
    assert (pred.signal<pred.day).all() and (pred.day<pred.following).all()
    assert pred.candidate.sum()==10492 and not pred.duplicated(['session','symbol']).any()
    pred.to_parquet(OUT/'predictions.parquet',index=False)
    return {j:dict(zip(g.symbol,g.flag)) for j,g in pred.groupby('session')}

def simulate(m,case,k,rule,predictions):
    checks=[]
    cuts=[]
    triggers=0
    cash=nav=float(k)
    fees=interest=0.
    held={}
    claims=[]
    trades=[]
    buys=[]
    daily=[]
    paths=[]
    count=SymbolTradeTracker(10,90)
    loss=ConsecutiveLossTracker(3,90)
    fallbacks=0
    def sell(s,t,price,why):
        nonlocal cash,fees
        lot=held.pop(s)
        q=lot['qty']
        fee=q*price*FEE
        proceeds=q*price-fee
        cash+=proceeds
        fees+=fee
        gross=(price-lot['price'])*q
        orig=lot.get('original',q)
        loss.record(s,gross+lot.get('split_gross',0.),day,'buy')
        net=gross-fee-lot['price']*q*FEE+lot['div']
        blended=(price*q+lot['split_value'])/orig if 'original' in lot else price
        trades.append((s,orig,lot['time'],t,lot['price'],blended,net+lot.get('split_net',0.),why,lot['div']))
        return proceeds

    for j,(day,i,stamp,n,data,syms,ev,ranks,prices,div) in enumerate(m.days):
        order=m.order(case,i,syms,ev,ranks,held,nav)
        for t in div:
            if t.symbol in held:
                assert t.ca_type in ('cash_dividend','special_dividend') and t.currency=='USD'
                v=t.amount_per_share*held[t.symbol]['qty']
                held[t.symbol]['div']+=v
                claims.append((pd.Timestamp(t.payable_date).date(),v))
        cash+=sum(v for d,v in claims if d<=day)
        claims=[(d,v) for d,v in claims if d>day]
        unpaid=sum(v for _,v in claims)
        prior=set(held)
        marks={s:float(data[s][1][0,0]) for s in prior}
        fallbacks+=sum(data[s][0] for s in prior)
        for s,lot in list(held.items()):
            if j-lot['day']==10:sell(s,stamp,marks[s],'HORIZON_OPEN')
            elif marks[s]<=lot['stop']:sell(s,stamp,marks[s],'STOP_GAP')

        def equity():
            return cash+unpaid+sum(marks[s]*lot['qty'] for s,lot in held.items())
        eligible=[s for s in order if s not in prior and isfinite(prices[s]) and prices[s]>0
                  and count.allow_entry(s,day,'buy') and not loss.is_blacklisted(s,day,'buy')]
        flags=predictions.get(j,{})
        for s in eligible:
            if rule=='B' and flags[s]:continue
            if len(held)>=20:break
            p=prices[s]
            eq=equity()
            buying_power=cash+unpaid+(eq if eq>=2000 else 0.)
            limit=min(eq*.20,cash+unpaid,buying_power/1.0025)
            if rule=='A' and flags[s]:limit*=.5
            if limit<50:continue
            qty=floor(limit/p)
            value=qty*p
            if value<50:continue
            assert value<=limit+1e-8
            marks[s]=float(data[s][1][0,0])
            # Mirror WinnerCampaignRuntime reconciliation before tick rounding.
            held[s]=dict(qty=qty,price=p,day=j,time=stamp,stop=round((value/qty)*.95,2),div=0.)
            fallbacks+=data[s][0]
            count.record(s,day,'buy')
            buys.append((stamp,s,qty,p))
            cash-=value*(1+FEE)
            fees+=value*FEE

        # Decide at open, using flags known the previous evening. No future stop or closing mark.
        alarm=rule=='D' and sum(flags[s] for s in held)>=2
        planned={s:lot['qty']//2 for s,lot in held.items() if 'original' not in lot
                 and lot['qty']>=2 and (alarm or (rule=='C' and flags[s]))}
        triggers+=int(alarm if rule=='D' else bool(planned))
        # Resolve all intraday movements only after filling the opening basket.
        gross=np.zeros(n)
        balance=np.full(n,cash+unpaid)
        stops=[]
        for s,lot in held.items():
            fb,x=data[s]
            stop=lot['stop']
            hit=np.flatnonzero(x[:,1]<=stop)
            end=n
            if len(hit):
                end=int(hit[0])
                gap=x[end,0]<=stop
                assert not gap or end>0
                t=stamp+STEP*(end+int(not gap))
                stops.append((t,s,float(x[end,0]) if gap else stop,'STOP_GAP' if gap else 'STOP',end))
            gross[:end]+=x[:end,2]*lot['qty']
        for t,s,price,why,end in sorted(stops,key=lambda x:x[0]):
            balance[end:]+=sell(s,t,price,why)
        # Stops precede close. A partial exit leaves at least one share and keeps the original stop.
        for s,q in planned.items():
            if s not in held:continue
            lot=held[s]
            price=float(data[s][1][-1,2])
            assert 0<q<lot['qty'] and price>0
            value=q*price
            fee=value*FEE
            proceeds=value-fee
            cash+=proceeds
            fees+=fee
            gross[-1]-=value
            balance[-1]+=proceeds
            lot.update(original=lot['qty'],split_gross=value-q*lot['price'],split_value=value,
                       split_net=value-fee-q*lot['price']*(1+FEE))
            lot['qty']-=q
            cuts.append((stamp+STEP*n,lot['time'],s,q,price,flags[s],data[s][0]))
        paths.append(np.column_stack((gross+balance,gross)))
        if j+1<len(m.days):
            for s,lot in held.items():
                checks.append((j,s,j-lot['day']+1,lot['qty'],flags[s],data[s][0]))
        charge=max(-cash,0.)*.065/252
        cash-=charge
        interest+=charge
        nav=cash+unpaid+gross[-1]
        assert nav>0 and abs(nav-(gross[-1]+balance[-1]-charge))<1e-7
        daily.append((day,nav,gross[-1],len(held)))
    tr=pd.DataFrame(trades,columns=['symbol','quantity','entry_date','exit_date','entry_price','exit_price','pnl','exit_reason','dividends'])
    bu=pd.DataFrame(buys,columns=['time','symbol','quantity','price'])
    curve=pd.DataFrame(np.concatenate(paths),columns=['equity','gross'])
    curve['timestamp']=m.clock
    d=pd.DataFrame(daily,columns=['date','equity','gross','held'])
    floating=sum((float(data[s][1][-1,2])-lot['price']*(1+FEE))*lot['qty']+lot['div'] for s,lot in held.items())
    floating+=sum(lot.get('split_net',0.) for lot in held.values())
    assert len(bu)==len(tr)+len(held) and abs(nav-k-tr.pnl.sum()-floating+interest)<1e-6
    def dd(a):
        return 100*(a/np.maximum(k,a.cummax())-1).min()
    info=dict(case=case,initial=k,rule=rule,final=nav,return_pct=100*(nav/k-1),
        dd_pct=dd(curve.equity),close_dd_pct=dd(d.equity),n=len(tr),win_pct=100*(tr.pnl>0).mean(),
        exposure_pct=100*(curve.gross/curve.equity).mean(),fees=fees,interest=interest,
        fallback=fallbacks,open_end=len(held),stops=tr.exit_reason.str.startswith('STOP').sum(),
        partial_sales=len(cuts),trigger_sessions=triggers,checks=len(checks),
        stress_pct=100*(d.set_index('date').equity.loc[pd.Timestamp('2025-04-08').date()]/
                        d.set_index('date').equity.loc[pd.Timestamp('2024-11-26').date()]-1))
    log=pd.DataFrame(checks,columns=['session','symbol','age','qty','alarm','fallback'])
    cut=pd.DataFrame(cuts,columns=['close','entry','symbol','qty','price','alarm','fallback'])
    assert not cut.duplicated(['entry','symbol']).any()
    assert abs(fees-FEE*((bu.price*bu.quantity).sum()+(tr.exit_price*tr.quantity).sum()+
                         sum(lot.get('split_value',0.) for lot in held.values())))<1.e-6
    return info,tr,bu,curve,d,log,cut


def main():
    m=replay.Market()
    predictions=predict(m)
    stats=[]
    annual=[]
    for k in (4000,2000,6000,8000,10000):
        for case in ('T0','T3'):
            for rule in ('base','A','B','C','D'):
                info,tr,bu,curve,d,log,cut=simulate(m,case,k,rule,predictions)
                dest=OUT/str(k)/case/rule
                dest.mkdir(parents=True,exist_ok=True)
                if rule=='base':
                    replay.verify(folder(k,case),tr,bu,curve,d)
                if rule=='B':
                    sessions={day:j for j,(day,*_) in enumerate(m.days)}
                    assert not any(predictions[sessions[r.time.date()]][r.symbol] for r in bu.itertuples())
                if rule=='C':assert cut.alarm.all()
                if rule not in ('C','D'):assert cut.empty
                tr.to_csv(dest/'trades.csv',index=False)
                d.to_csv(dest/'daily.csv',index=False)
                log.to_parquet(dest/'checks.parquet',index=False)
                bu.to_csv(dest/'buys.csv',index=False)
                cut.to_csv(dest/'reductions.csv',index=False)
                curve.to_parquet(dest/'curve.parquet',index=False)
                stats.append(info)
                start=k
                for year,g in curve.groupby(curve.timestamp.dt.year):
                    end=g.equity.iloc[-1]
                    closed=tr[tr.exit_date.dt.year.eq(year)]
                    annual.append(dict(case=case,initial=k,rule=rule,year=year,
                        return_pct=100*(end/start-1),dd_pct=100*(g.equity/np.maximum(start,g.equity.cummax())-1).min(),
                        exposure=100*(g.gross/g.equity).mean(),win_pct=100*(closed.pnl>0).mean(),trades=len(closed)))
                    start=end
                print(k,case,rule,round(info['return_pct'],2),round(info['dd_pct'],2),info['partial_sales'],flush=True)
    for name,data in [('results',stats),('annual',annual)]:
        pd.DataFrame(data).to_csv(OUT/(name+'.csv'),index=False)
    atomic_json(OUT/'validation.json',dict(status='PASS',controls=10,variants=40,
        replay=digest(__file__),engine=digest(replay.__file__),rank=digest(RANK),results=digest(OUT/'results.csv'),
        volume=digest(replay.DATA/'volume.parquet'),predictions=digest(OUT/'predictions.parquet')))

if __name__=='__main__':main()
