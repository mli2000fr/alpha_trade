"""Isolated simulation for the frozen B portfolio only, validated against native runs."""
from scripts.research.us_b_marginal_capital_20261213 import folder,CAPITALS,p3,digest,atomic_json,OUT as ORIGINAL
from scripts.research.us_b_allocation_20261213_prices import OUT,DATA
from risk_management.concentration import SymbolTradeTracker,ConsecutiveLossTracker
from pathlib import Path
from math import floor,ceil,isfinite
from collections import defaultdict
import pandas as pd
import numpy as np
import sys

FEE=.0008
RULES=('base','fraction','proportional','daily')
STEP=pd.Timedelta(minutes=5)

class Market:
    def __init__(self):
        for f,h in p3.read(OUT/'cache.json').items():
            assert digest(f)==h,f
        self.days=[]
        tape=np.load(OUT/'series.npy',allow_pickle=False)
        paths=defaultdict(dict)
        start=0
        for j,s,fb,n in pd.read_parquet(OUT/'index.parquet').itertuples(index=False,name=None):
            paths[j][s]=(fb,tape[start:start+n])
            start+=n
        assert start==len(tape)
        slate=p3.load_expectations()
        slates={d:(g.symbol.tolist(),g.ev.to_numpy(),g['rank'].to_numpy(int)) for d,g in slate.sort_values(['trade_date','rank']).groupby('trade_date')}
        close=pd.read_parquet(p3.PRICES)
        self.close=close.to_numpy()
        self.ret=close.pct_change(fill_method=None).to_numpy()
        self.cols={s:i for i,s in enumerate(close.columns)}
        op=pd.read_parquet(DATA/'open.parquet').to_numpy()
        div=defaultdict(list)
        for t in pd.read_parquet(DATA/'actions.parquet').itertuples():
            div[pd.Timestamp(t.ex_date).date()].append(t)
        frame=pd.read_parquet(folder(4000,'T0')/'curve.parquet')
        self.clock=frame.timestamp
        for j,(day,r) in enumerate(frame.groupby(frame.timestamp.dt.date)):
            i=close.index.get_loc(pd.Timestamp(day))
            syms,ev,ranks=slates.get(close.index[i-1],([],None,None))
            prices={s:float(op[i,self.cols[s]]) for s in syms}
            self.days.append((day,i,r.timestamp.iloc[0]-STEP,len(r),paths[j],syms,ev,ranks,prices,div[day]))
        assert len(self.days)==1443 and sum(len(x[5]) for x in self.days)==len(slate)

    def order(self,case,i,syms,ev,ranks,held,nav):
        if not syms or case=='T0' or np.isnan(ev).all():return syms
        h=[self.cols[s] for s in held]
        w=self.close[i-1,h]*np.array([lot['qty'] for lot in held.values()])/nav
        window=self.ret[i-60:i]
        port=window[:,h]@w
        x=window[:,[self.cols[s] for s in syms]]
        if not np.isfinite(port).all() or not np.isfinite(x).all():return syms
        rank,_=p3.priorities(case,ev,ranks,x,port)
        return [syms[k] for k in np.argsort(rank)]

def proportional(eligible,prices,available,equity,slots):
    # Keep the highest ranked affordable set, reserve minimum tickets first.
    # Split the rest in proportion to remaining demand, then largest remainders.
    qty={}
    for s in eligible:
        p=prices[s]
        lo=ceil(50/p)
        if len(qty)<slots and lo*p<=min(.20*equity,available):
            qty[s]=lo
            available-=lo*p
    need={s:floor(.20*equity/prices[s])-q for s,q in qty.items()}
    cost=sum(prices[s]*n for s,n in need.items())
    scale=min(1.,available/cost) if cost else 0.
    for s,n in need.items():
        add=floor(scale*n)
        qty[s]+=add
        available-=add*prices[s]
    for s in sorted(qty,key=lambda s:-(need[s]*scale%1)):
        if available>=prices[s] and (qty[s]+1)*prices[s]<=.2*equity:
            qty[s]+=1
            available-=prices[s]
    return qty

def simulate(m,case,k,rule):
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
        def equity():
            return cash+unpaid+sum(marks[s]*lot['qty'] for s,lot in held.items())
        eligible=[s for s in order if s not in prior and isfinite(prices[s]) and prices[s]>0
                  and count.allow_entry(s,day,'buy') and not loss.is_blacklisted(s,day,'buy')]
        reserve=.10*equity() if rule=='daily' else np.inf
        plan=proportional(eligible,prices,max(cash+unpaid,0.),equity(),20-len(held)) if rule=='proportional' else {}
        for s in eligible:
            if len(held)>=20:break
            p=prices[s]
            eq=equity()
            buying_power=cash+unpaid+(eq if eq>=2000 else 0.)
            limit=min(eq*.20,cash+unpaid,reserve,buying_power/1.0025)
            if limit<50:continue
            if rule=='fraction':
                qty=floor(limit/p*1e6)/1e6
            else:
                qty=floor(limit/p)
                if rule=='proportional':qty=min(qty,plan.get(s,0))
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
            reserve-=value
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
    return info,tr,bu,curve,d

def verify(a,tr,bu,curve,d):
    e=pd.read_csv(a/'events.csv')
    b=e[e.event=='BUY_FILL'][bu.columns].reset_index(drop=True)
    b.time=pd.to_datetime(b.time,utc=True)
    original=pd.read_parquet(a/'curve.parquet')
    diff=np.flatnonzero(abs(curve.equity-original.equity)>1e-6)
    if len(diff):
        i=diff[0]
        print('First different mark',curve.iloc[i].to_dict(),original.iloc[i].to_dict())
    for i,(r,t) in enumerate(zip(b.values,bu.values)):
        if not (r[:2]==t[:2]).all() or not np.allclose(r[2:].astype(float),t[2:].astype(float)):
            print('Different buys',i,b.iloc[i:i+4],bu.iloc[i:i+4])
            break
    pd.testing.assert_frame_equal(b,bu,check_dtype=False,rtol=0,atol=1e-7)
    t=pd.read_csv(a/'trades.csv')[tr.columns]
    for c in ('entry_date','exit_date'):t[c]=pd.to_datetime(t[c],utc=True)
    def clean(x):return x.sort_values(['entry_date','symbol']).reset_index(drop=True)
    pd.testing.assert_frame_equal(clean(t),clean(tr),check_dtype=False,rtol=0,atol=1e-7)
    pd.testing.assert_frame_equal(original[curve.columns],curve,rtol=0,atol=1e-7)
    np.testing.assert_allclose(d.equity,pd.read_csv(a/'daily.csv').equity,atol=1e-7,rtol=0)

def main():
    m=Market()
    results=[]
    for rule in RULES:
        for k in (4000,2000,6000,8000,10000):
            for case in ('T0','T3'):
                info,tr,bu,curve,d=simulate(m,case,k,rule)
                print(rule,k,case,round(info['return_pct'],2),round(info['dd_pct'],2),len(tr),flush=True)
                if rule=='base':verify(folder(k,case),tr,bu,curve,d)
                path=OUT/rule/str(k)/case
                path.mkdir(exist_ok=True,parents=True)
                tr.to_csv(path/'trades.csv',index=False)
                bu.to_csv(path/'buys.csv',index=False)
                curve.to_parquet(path/'curve.parquet',index=False)
                d.to_csv(path/'daily.csv',index=False)
                results.append(info)
        if 'controls' in sys.argv:break
    if len(results)==40:
        pd.DataFrame(results).to_csv(OUT/'comparison.csv',index=False)
        atomic_json(OUT/'verified.json',dict(controls=10,variants=30,script=digest(Path(__file__)),results=digest(OUT/'comparison.csv')))
if __name__=='__main__':main()
