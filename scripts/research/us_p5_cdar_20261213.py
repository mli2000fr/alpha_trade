"""Isolated CDaR research. Frozen inputs, no database, broker or training."""
from scripts.research.us_p5_cdar_20261213_plan import (CAPITALS, RULES, OUT, PLAN, replay,
    folder,p3,digest,atomic_json,Path)
from scripts.research.us_b_allocation_20261213 import SymbolTradeTracker,ConsecutiveLossTracker,STEP,FEE
from math import floor,isfinite
import pandas as pd
import numpy as np
import sys

def cdar(path):
    """Additive portfolio returns already accumulated, ending at J. Initial NAV change zero."""
    peaks=np.maximum(0.,np.maximum.accumulate(path,axis=-1))
    tail=PLAN['tail_count']
    return np.partition(peaks-path,-tail,axis=-1)[...,-tail:].mean(axis=-1)

def decide(port,stock,unit,low,high,ev,rule,budget):
    before=float(cdar(port))
    best=0
    best_value=0.
    best_risk=before
    maximize=rule in ('C','D') and isfinite(ev)
    if maximize and ev<=0:return 0,before,before
    # Finite search over admissible whole shares, including abstention.
    # Convexity ensures no need to test smaller orders if the largest fits A.
    if not maximize:
        full=float(cdar(port+stock*(unit*high)))
        if full<=budget:return high,before,full
    for start in range(low,high+1,1024):
        qty=np.arange(start,min(start+1024,high+1))
        weights=qty*unit
        risk=cdar(port[None,:]+weights[:,None]*stock[None,:])
        objective=weights*ev-PLAN['penalty']*np.maximum(0.,risk-before) if maximize else weights
        objective[risk>budget]=-np.inf
        idx=int(objective.argmax())
        if objective[idx]>best_value:
            best_value=objective[idx]
            best=int(qty[idx])
            best_risk=float(risk[idx])
    assert not best or (low<=best<=high and best_risk<=budget)
    return best,before,best_risk

def history(m,i,syms):
    prior=m.ret[i-PLAN['lookback']:i,[m.cols[s] for s in syms]]
    assert prior.shape==(60,len(syms)) and np.isfinite(prior).all()
    return dict(zip(syms,prior.cumsum(axis=0).T))

def book_path(paths,held,marks,eq):
    out=np.zeros(60)
    for s,lot in held.items():
        out+=paths[s]*(marks[s]*lot['qty']/eq)
    return out

def rerank(m,i,paths,held,eq,order,estimates):
    positive=[s for s in order if estimates[s]>0]
    if len(positive)<2:return order
    closes={s:m.close[i-1,m.cols[s]] for s in held}
    port=book_path(paths,held,closes,eq)
    risk=cdar(port+np.array([paths[s] for s in positive])*.20)-cdar(port)
    risk_order=np.argsort(np.argsort(risk,kind='stable'))
    ranking=np.argsort(np.arange(len(positive))+risk_order,kind='stable')
    return [positive[k] for k in ranking]+[s for s in order if s not in positive]

def market_checks(m):
    assert len(m.days)==PLAN['sessions'] and sum(len(r[5]) for r in m.days)==PLAN['signals']
    assert [str(m.days[t][0]) for t in (0,-1)]==[PLAN['start'],PLAN['end']]
    assert sum(np.isnan(r[6]).sum() for r in m.days if r[5])==44
    assert all(not r[5] or np.isnan(r[6]).all() or np.isfinite(r[6]).all() for r in m.days)
    # Independent peak/tail and enumeration checks on small examples.
    rng=np.random.default_rng(20261213)
    for _ in range(50):
        a,b=rng.normal(size=(2,60)).cumsum(axis=1)*.025
        def brute(path):
            dd=[max(0.,max(path[:j+1]))-p for j,p in enumerate(path)]
            return sum(sorted(dd)[-3:])/3.
        before=brute(a)
        assert abs(float(cdar(a))-before)<1e-12
        for rule in ('A','C','D'):
            budget=.17 if rule=='D' else .2
            q,_,_=decide(a,b,.01,3,20,.005,rule,budget)
            scores={0:0.}
            for h in range(3,21):
                risk=brute(a+b*(h*.01))
                if risk<=budget:
                    scores[h]=h*.01 if rule=='A' else h*.01*.005-.05*max(0.,risk-before)
            assert q==max(scores,key=scores.get)

# Preserve the order lifecycle and cash accounting of the archived P4 research
# simulator. Restrict changes to the admission and quantity of new positions.
def simulate(m,case,k,rule):
    audit=[]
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
        estimates=dict(zip(syms,ev)) if syms else {}
        if rule in ('A','B','C','D') and syms:
            hist=history(m,i,list(set(held).union(syms)))
            if rule=='B':
                order=rerank(m,i,hist,held,nav,order,estimates)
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
        reserve=0.
        if rule=='D':
            reserve=sum(lot['qty']*max(0.,marks[s]-lot['stop']) for s,lot in held.items())/equity()
        budget=max(0.,PLAN['cap']-reserve)
        for s in eligible:
            if len(held)>=20:break
            p=prices[s]
            eq=equity()
            buying_power=cash+unpaid+(eq if eq>=2000 else 0.)
            limit=min(eq*.20,cash+unpaid,buying_power/1.0025)
            if limit<50:continue
            qty=floor(limit/p)
            if qty*p<50:continue
            base=qty
            risk_before=risk_after=np.nan
            e=estimates[s]
            if rule=='positive' and e<=0:qty=0
            if rule in ('A','C','D'):
                port=book_path(hist,held,marks,eq)
                minimum=max(1,int(np.ceil(50/p)))
                if minimum*p<50:minimum+=1
                qty,risk_before,risk_after=decide(port,hist[s],p/eq,minimum,qty,e,rule,budget)
            audit.append((day,s,base,qty,e,risk_before,risk_after,reserve,budget))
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
    return info,tr,bu,curve,d,pd.DataFrame(audit,columns=["date","symbol","native","final","ev","before","after","reserve","budget"])


def run():
    plan=p3.read(OUT/'plan.json')
    assert plan['plan']==PLAN
    for f,h in plan['hashes'].items():assert digest(f)==h,f
    m=replay.Market()
    market_checks(m)
    records=[]
    for rule in RULES:
        for k in (4000,2000,6000,8000,10000):
            for case in PLAN['cases']:
                info,tr,bu,curve,d,audit=simulate(m,case,k,rule)
                if rule=='base':
                    replay.verify(folder(k,case),tr,bu,curve,d)
                accepted=audit[audit.final>0]
                assert (audit.final<=audit.native).all() and len(accepted)==len(bu)
                assert (bu.quantity*bu.price>=50).all() and (bu.quantity%1==0).all()
                if rule in ('C','D','positive'):assert not (accepted.ev<=0).any()
                if rule in ('A','C','D'):assert (accepted.after<=accepted.budget).all()
                path=OUT/str(k)/case/rule
                path.mkdir(exist_ok=True,parents=True)
                tr.to_csv(path/'trades.csv',index=False)
                bu.to_csv(path/'buys.csv',index=False)
                audit.to_csv(path/'sizing.csv',index=False)
                curve.to_parquet(path/'curve.parquet',index=False)
                d.to_csv(path/'daily.csv',index=False)
                records.append(info)
                print(len(records),case,k,rule,round(info['return_pct'],2),round(info['dd_pct'],2),flush=True)
                atomic_json(OUT/'progress.json',dict(done=len(records),total=60,last=[case,k,rule]))
    assert len(records)==60
    pd.DataFrame(records).to_csv(OUT/'results.csv',index=False)
    atomic_json(OUT/'verified.json',dict(status='PASS',controls=10,simulations=60,
        files={str(f):digest(f) for f in [OUT/'plan.json',Path(__file__),OUT/'results.csv']}))
if __name__=='__main__':run()
