"""Capital sensitivity, historical paper research only. No account or database access."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
from math import floor,isfinite
from concurrent.futures import ProcessPoolExecutor,as_completed
import pandas as pd
import numpy as np
from scripts.research import us_b_allocation_20261213 as replay
from scripts.research.us_b_allocation_20261213 import (SymbolTradeTracker,ConsecutiveLossTracker,
    STEP,FEE,p3,digest,folder,atomic_json)
OUT=Path('artifacts/research/us_capital_stability/20261213-v1')
C2=Path('artifacts/research/us_ev_online/20261213-v1')
CENTERS=(2000,4000,6000,8000,10000)
RULES=('base','fraction','slots','ticket','mirror','mirror5')
PROFILES=('T0','T3','C2')
def grid(k):
    return [k]+[k+sign*d for d in (1,k//100,k//20,k//10) for sign in (-1,1)]
PLAN=dict(centers=list(CENTERS),grids=[grid(k) for k in CENTERS],profiles=list(PROFILES),
          rules=list(RULES),primary='mirror',control='base',max_names_slots=5,min_relative=.05,
          virtual_capital=100000,comparison='paired +/- 1, 1%, 5%, 10%; absolute return and DD gaps, overlap on session and ticker',
          script=digest(__file__),engine=digest(replay.__file__),cache=digest(replay.OUT/'cache.json'),
          c2=digest(C2/'forecasts.parquet'))

def market():
    m=replay.Market()
    assert p3.read(C2/'validated.json')['hashes']['forecasts.parquet']==PLAN['c2']
    f=pd.read_parquet(C2/'forecasts.parquet')
    m.allowed={(d,s):e>0 for d,s,e in zip(f.entry,f.symbol,f.C2)}
    assert len(m.allowed)==10448
    assert sum((day,s) not in m.allowed for day,i,stamp,n,data,syms,*_ in m.days for s in syms)==44
    return m

def simulate(m,profile,k,rule,guide=None):
    case='T3' if profile=='C2' else profile
    cap=5 if rule in ('slots','pilot5','mirror5') else 20
    virtual=rule in ('pilot','pilot5')
    decisions=[]
    misses=0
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
        if guide is None:
            order=m.order(case,i,syms,ev,ranks,held,nav)
            if profile=='C2':order=[s for s in order if m.allowed.get((day,s),True)]
        else:
            assert rule in ('mirror','mirror5')
            order=list(guide[j])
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
        targets={}
        before=len(buys)
        for s in eligible:
            if len(held)>=cap:break
            p=prices[s]
            eq=equity()
            buying_power=cash+unpaid+(eq if eq>=2000 else 0.)
            limit=min(eq*.20,cash+unpaid,buying_power/1.0025)
            if guide is not None:limit=min(limit,guide[j][s]*eq)
            minimum=max(50.,.05*eq) if rule in ('ticket','pilot','pilot5') else 50.
            if limit<minimum:continue
            if virtual:qty=limit/p
            elif rule=='fraction':qty=floor(limit/p*1e6)/1e6
            else:qty=floor(limit/p)
            value=qty*p
            if value+1.e-9<minimum:continue
            assert value<=limit+1e-8 and value<=eq*.20+1e-8 and value>=50-1.e-8
            if virtual:
                assert value/eq>.00051
                targets[s]=value/eq
            marks[s]=float(data[s][1][0,0])
            # Mirror WinnerCampaignRuntime reconciliation before tick rounding.
            held[s]=dict(qty=qty,price=p,day=j,time=stamp,stop=round((p if virtual else value/qty)*.95,2),div=0.)
            fallbacks+=data[s][0]
            count.record(s,day,'buy')
            buys.append((stamp,s,qty,p))
            cash-=value*(1+FEE)
            fees+=value*FEE
        if guide is not None:
            misses+=len(order)-(len(buys)-before)
        decisions.append(targets)
        assert len(held)<=cap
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
        fallback=fallbacks,open_end=len(held),stops=(tr.exit_reason!='HORIZON_OPEN').sum())
    info.update(profile=profile,misses=misses,buys=len(bu),stress_pct=100*(
        d.set_index('date').equity.loc[pd.Timestamp('2025-04-08').date()]/
        d.set_index('date').equity.loc[pd.Timestamp('2024-11-26').date()]-1))
    return info,tr,bu,curve,d,decisions


def one(profile):
    m=market()
    root=OUT/profile
    root.mkdir(exist_ok=True,parents=True)
    results=[]
    annual=[]
    pilots={}
    for pilot,rule in [('pilot','mirror'),('pilot5','mirror5')]:
        info,tr,bu,curve,d,guide=simulate(m,profile,100000,pilot)
        # Recompute at a different scale. Targets must not depend on the pilot's notional.
        other=simulate(m,profile,200000,pilot)
        assert all(list(a)==list(b) for a,b in zip(guide,other[-1]))
        np.testing.assert_allclose(other[3].equity,2*curve.equity,rtol=0,atol=1.e-6)
        pilots[rule]=guide
        pd.DataFrame([(m.days[j][0],s,w) for j,g in enumerate(guide) for s,w in g.items()],
            columns=['day','symbol','weight']).to_csv(root/(pilot+'.csv'),index=False)
        pd.DataFrame([info]).to_csv(root/(pilot+'-stats.csv'),index=False)
    for rule in RULES:
        guide=pilots.get(rule)
        for center in CENTERS:
            for k in grid(center):
                info,tr,bu,curve,d,_=simulate(m,profile,k,rule,guide)
                if rule!='fraction':assert bu.quantity.mod(1).eq(0).all()
                if guide is not None:
                    assert len(bu)+info['misses']==sum(len(g) for g in guide)
                    ref={(m.days[j][2],s) for j,g in enumerate(guide) for s in g}
                    assert set(zip(bu.time,bu.symbol))<=ref
                if k==center:
                    if rule=='base' and profile!='C2':replay.verify(folder(k,profile),tr,bu,curve,d)
                    if rule=='fraction' and profile!='C2':
                        ref=replay.OUT/rule/str(k)/profile/'curve.parquet'
                        pd.testing.assert_frame_equal(pd.read_parquet(ref),curve,atol=1e-7,rtol=0)
                    if rule=='base' and profile=='C2':
                        ref=C2/'retain'/str(k)/'T3/C2-gate/curve.parquet'
                        pd.testing.assert_frame_equal(pd.read_parquet(ref),curve,atol=1e-7,rtol=0)
                path=root/rule/str(k)
                path.mkdir(exist_ok=True,parents=True)
                bu.to_parquet(path/'buys.parquet',index=False)
                tr.to_parquet(path/'trades.parquet',index=False)
                d.to_parquet(path/'daily.parquet',index=False)
                if k==center:curve.to_parquet(path/'curve.parquet',index=False)
                info.update(center=center,offset=k-center)
                results.append(info)
                start=k
                for year,g in curve.groupby(curve.timestamp.dt.year):
                    end=g.equity.iloc[-1]
                    annual.append(dict(profile=profile,rule=rule,initial=k,year=year,
                        return_pct=100*(end/start-1),dd_pct=100*(g.equity/np.maximum(start,g.equity.cummax())-1).min(),
                        exposure=100*(g.gross/g.equity).mean()))
                    start=end
                if k==center:
                    print(profile,rule,k,round(info['return_pct'],2),round(info['dd_pct'],2),flush=True)
            atomic_json(root/'progress.json',dict(done=len(results),total=270,rule=rule,center=center))
        pd.DataFrame(results).to_csv(root/'results.csv',index=False)
        pd.DataFrame(annual).to_csv(root/'annual.csv',index=False)
    assert len(results)==270
    return profile

def run():
    OUT.mkdir(exist_ok=True,parents=True)
    assert len({k for c in CENTERS for k in grid(c)})==45
    atomic_json(OUT/'protocol.json',PLAN)
    with ProcessPoolExecutor(max_workers=3) as pool:
        for future in as_completed([pool.submit(one,p) for p in PROFILES]):
            print('DONE',future.result(),flush=True)
    for name in ('results','annual'):
        df=pd.concat([pd.read_csv(OUT/p/(name+'.csv')) for p in PROFILES])
        assert len(df)==(810 if name=='results' else 4860)
        df.to_csv(OUT/(name+'.csv'),index=False)
    atomic_json(OUT/'validated.json',dict(status='PASS',controls=25,runs=810,
        hashes={f:digest(OUT/f) for f in ('protocol.json','results.csv','annual.csv')}))

if __name__=='__main__':run()
