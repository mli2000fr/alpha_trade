"""Independent P3 replay. Accounting mirrors us_b_allocation_20261213.simulate(base)."""
from scripts.research import us_hold_exit_20261213 as fit
from scripts.research.us_hold_exit_20261213 import OUT, RANK, p3, replay, FEE, folder, atomic_json, digest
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
    out=[]
    for year in fit.YEARS:
        model=OUT/f'hold-{year}.txt'
        meta=p3.read(OUT/f'train-{year}.json')
        assert meta['model']==digest(model) and meta['script']==spec['training_script']
        booster=fit.lgb.Booster(model_file=str(model))
        z=pd.DataFrame([(j,i-1,s,m.cols[s]) for j,(day,i,_,_,_,symbols,*_) in enumerate(m.days)
                        if day.year==year for s in symbols],columns=['entry','signal','symbol','col'])
        assert pd.Timestamp(meta['last_label'])<close.index[z.signal.min()]
        assert (ranks[z.signal,z.col]<=179).all()
        for h in range(1,10):
            sub=z[z.entry+h<len(m.days)]
            i=sub.signal.to_numpy()
            c=sub.col.to_numpy()
            w=a[:,i[:,None]+np.arange(-20,h+1),c[:,None]]
            valid=fit.valid(w)
            with np.errstate(divide='ignore',invalid='ignore'):
                x=fit.features(w,ranks[i,c],ranks[i+h,c],h)
            assert x.columns.tolist()==booster.feature_name()
            scores=np.full(len(sub),np.nan)
            scores[valid]=booster.predict(x.loc[valid],validate_features=True,num_threads=2)
            out.append(sub[['entry','symbol']].assign(age=h,score=scores,year=year,
                close=close.index[i+h],execution=close.index[i+h+1]))
    pred=pd.concat(out,ignore_index=True)
    assert (pred.close<pred.execution).all()
    pred.to_parquet(OUT/'predictions.parquet',index=False)
    mapping=pred.set_index(['entry','symbol','age']).score.to_dict()
    assert len(mapping)==len(pred)
    return mapping

def simulate(m,case,k,rule,predictions):
    checks=[]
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
        loss.record(s,gross,day,'buy')
        net=gross-fee-lot['price']*q*FEE+lot['div']
        trades.append((s,q,lot['time'],t,lot['price'],price,net,why,lot['div']))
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
            elif lot.get('exit'):sell(s,stamp,marks[s],'MODEL_OPEN')
        def equity():
            return cash+unpaid+sum(marks[s]*lot['qty'] for s,lot in held.items())
        eligible=[s for s in order if s not in prior and isfinite(prices[s]) and prices[s]>0
                  and count.allow_entry(s,day,'buy') and not loss.is_blacklisted(s,day,'buy')]
        for s in eligible:
            if len(held)>=20:break
            p=prices[s]
            eq=equity()
            buying_power=cash+unpaid+(eq if eq>=2000 else 0.)
            limit=min(eq*.20,cash+unpaid,buying_power/1.0025)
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
        paths.append(np.column_stack((gross+balance,gross)))
        if j+1<len(m.days):
            for s,lot in held.items():
                age=j-lot['day']+1
                if age>9 or (rule=='h5' and age!=5):continue
                score=predictions.get((lot['day'],s,age),np.nan)
                flag=bool(np.isfinite(score) and score<0)
                checks.append((lot['time'],day,s,age,score,flag))
                if rule!='base' and flag:lot['exit']=True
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
    assert len(bu)==len(tr)+len(held) and abs(nav-k-tr.pnl.sum()-floating+interest)<1e-6
    def dd(a):
        return 100*(a/np.maximum(k,a.cummax())-1).min()
    info=dict(case=case,initial=k,rule=rule,final=nav,return_pct=100*(nav/k-1),
        dd_pct=dd(curve.equity),close_dd_pct=dd(d.equity),n=len(tr),win_pct=100*(tr.pnl>0).mean(),
        exposure_pct=100*(curve.gross/curve.equity).mean(),fees=fees,interest=interest,
        fallback=fallbacks,open_end=len(held),stops=tr.exit_reason.str.startswith('STOP').sum(),
        model_sales=tr.exit_reason.eq('MODEL_OPEN').sum(),checks=len(checks),
        missing=sum(not np.isfinite(row[4]) for row in checks))
    log=pd.DataFrame(checks,columns=['entry_date','date','symbol','age','score','flag'])
    return info,tr,bu,curve,d,log


def diagnose(m,log,tr,case,k):
    # Conditional counterfactual on original completed positions, before any reinvestment.
    ix={day:j for j,(day,*_) in enumerate(m.days)}
    rows=log.merge(tr,on=['entry_date','symbol'],validate='m:1').dropna(subset=['score'])
    def outcome(r):
        j=ix[r.date]
        nxt=m.days[j+1]
        assert nxt[2]<=r.exit_date
        entry=ix[r.entry_date.date()]
        credited=sum(t.amount_per_share for l in range(entry+1,j+2)
                     for t in m.days[l][-1] if t.symbol==r.symbol)
        price=float(nxt[4][r.symbol][1][0,0])
        delta=(r.exit_price-price)*(1-FEE)+r.dividends/r.quantity-credited
        return delta/m.close[m.days[j][1],m.cols[r.symbol]],delta*r.quantity
    rows[['edge','dollars']]=[outcome(r) for r in rows.itertuples()]
    rows['edge']=rows.edge.mask(rows.edge.abs()<1e-10,0.)
    rows.to_parquet(OUT/str(k)/case/'comparison.parquet',index=False)
    metrics=[]
    for rule in ['daily','h5']:
        sub=rows if rule=='daily' else rows.loc[rows.age.eq(5)]
        q=sub.loc[sub.edge.ne(0)]
        a=sub.loc[sub.flag].drop_duplicates(['entry_date','symbol'])
        metrics.append(dict(case=case,initial=k,rule=rule,decisions=len(sub),ties=len(sub)-len(q),
            auc=roc_auc_score(q.edge>0,q.score),alerts=len(a),helpful=(a.edge<0).sum(),
            harmful=(a.edge>0).sum(),neutral=(a.edge==0).sum(),exit_gain_pct=-100*a.edge.mean(),
            exit_dollars=-a.dollars.sum(),alert_stops=a.exit_reason.str.startswith('STOP').sum()))
    return metrics

def main():
    m=replay.Market()
    predictions=predict(m)
    stats=[]
    diag=[]
    annual=[]
    for k in (4000,2000,6000,8000,10000):
        for case in ('T0','T3'):
            for rule in ('base','daily','h5'):
                info,tr,bu,curve,d,log=simulate(m,case,k,rule,predictions)
                dest=OUT/str(k)/case/rule
                dest.mkdir(parents=True,exist_ok=True)
                if rule=='base':
                    replay.verify(folder(k,case),tr,bu,curve,d)
                    diag.extend(diagnose(m,log,tr,case,k))
                else:
                    alerts=log[log.flag].merge(tr,on=['entry_date','symbol'],validate='1:1')
                    assert len(alerts)==log.flag.sum()
                    assert alerts.exit_reason.isin(['MODEL_OPEN','STOP_GAP']).all()
                    clocks={day:m.days[j+1][2] for j,(day,*_) in enumerate(m.days[:-1])}
                    assert alerts.date.map(clocks).eq(alerts.exit_date).all()
                    assert info['model_sales']==alerts.exit_reason.eq('MODEL_OPEN').sum()
                tr.to_csv(dest/'trades.csv',index=False)
                d.to_csv(dest/'daily.csv',index=False)
                log.to_parquet(dest/'checks.parquet',index=False)
                bu.to_csv(dest/'buys.csv',index=False)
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
                print(k,case,rule,round(info['return_pct'],2),round(info['dd_pct'],2),info['model_sales'],info['missing'],flush=True)
    for name,data in [('results',stats),('diagnostic',diag),('annual',annual)]:
        pd.DataFrame(data).to_csv(OUT/(name+'.csv'),index=False)
    atomic_json(OUT/'validation.json',dict(status='PASS',controls=10,variants=20,decisions=len(predictions),
        replay=digest(__file__),engine=digest(replay.__file__),rank=digest(RANK),results=digest(OUT/'results.csv'),
        volume=digest(replay.DATA/'volume.parquet'),predictions=digest(OUT/'predictions.parquet')))

if __name__=='__main__':main()
