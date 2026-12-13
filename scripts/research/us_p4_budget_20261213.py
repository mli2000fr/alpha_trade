"""Compare annual historical models under C's identical 25/20 entry budget.
Research only. Integer accounting adapted from the frozen us_b_allocation_20261213
engine so legacy code and its signed controls stay intact.
"""
from scripts.research.us_p4_budget_20261213_inputs import (OUT,PROTECTED_B,CASES,replay,gap,market,
    folder,CAPITALS,p3,atomic_json,digest,Path,np,pd)
from scripts.research.us_b_allocation_20261213 import SymbolTradeTracker,ConsecutiveLossTracker,STEP,FEE
from scripts.research.q051_modulated_budget_20261130 import market_states
from math import floor,isfinite,sqrt
import sys

def vol_limit(m,i,s,held,marks,p,eq,qty,target):
    # Equivalent quadratic test to risk_management.portfolio_volatility.portfolio_limit.
    # Only the last 60 returns, ending on i-1. Recompute after each purchase.
    syms=list(held)+[s]
    x=m.ret[i-60:i,[m.cols[a] for a in syms]]
    assert len(x)==60 and np.isfinite(x).all() and target in (.20,.25)
    w=np.array([v['qty']*marks[a]/eq for a,v in held.items()]+[0.])
    x=x-x.mean(axis=0)
    cov=(x.T@x)*(252/59)
    c=w@cov@w-target**2
    if c>=0:return 0
    a=cov[-1,-1]
    b=2*(cov[-1]@w)
    z=qty*p/eq
    if a*z*z+b*z+c<=0:return qty
    limit=(-b+sqrt(max(0,b*b-4*a*c)))/(2*a) if a>1e-18 else -c/b
    q=max(0,min(qty,floor(limit*eq/p)))
    z=q*p/eq
    assert a*z*z+b*z+c<1e-10
    return q

def simulate(m,case,k,rule,targets,scales):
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
            if rule=='common':
                qty=vol_limit(m,i,s,held,marks,p,eq,qty,targets[i-1])
            if case=='B2':
                qty=min(qty,floor(eq*.20*scales[day]/p))
            if qty*p<50:qty=0
            audit.append((day,s,base,qty,targets[i-1] if rule=='common' else None))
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
    return info,tr,bu,curve,d,pd.DataFrame(audit,columns=["date","symbol","native","final","target"])


def verify_b(tr,curve):
    orig=pd.read_parquet(PROTECTED_B/'equity-5m.parquet')
    pd.testing.assert_frame_equal(orig[curve.columns].reset_index(drop=True),curve,rtol=0,atol=1e-7)
    t=pd.read_csv(PROTECTED_B/'trades.csv')[tr.columns]
    for c in ('entry_date','exit_date'):t[c]=pd.to_datetime(t[c],utc=True)
    def clean(x):return x.sort_values(['entry_date','symbol']).reset_index(drop=True)
    pd.testing.assert_frame_equal(clean(t),clean(tr),check_dtype=False,rtol=0,atol=1e-7)

def run():
    states=pd.read_parquet(gap.STATE)
    close=pd.read_parquet(p3.PRICES)
    pd.testing.assert_frame_equal(states,market_states(close.SPY,'C_VOL25_20_RECOVERY'))
    targets=states.target.reindex(close.index).to_numpy()
    uniform=gap.prepare('B').groupby('entry').uniform.first()
    scales={t.date():x for t,x in uniform.items()}
    models={p:market(p) for p in ['C','B','T0']}
    assert all(len(m.days)==1443 for m in models.values())
    for d1,d2 in zip(models['B'].days,models['T0'].days):
        assert d1[0]==d2[0] and set(d1[5])==set(d2[5])
    records=[]
    checks=[]
    for k in (4000,2000,6000,8000,10000):
        for case in CASES:
            m=models[{'B2':'B','T3':'T0'}.get(case,case)]
            for rule in ('base','common'):
                info,tr,bu,curve,d,audit=simulate(m,case,k,rule,targets,scales)
                print(k,case,rule,round(info['return_pct'],2),round(info['dd_pct'],2),len(tr),flush=True)
                ref=None
                if rule=='base' and case in ('T0','T3'):ref=folder(k,case)
                if k==4000:
                    if case=='C' and rule=='common':ref=gap.BASE['C']
                    if case=='B' and rule=='base':ref=gap.BASE['B']
                    if case=='B2' and rule=='base':ref=gap.OUT/'B2'
                    if case=='B' and rule=='common':
                        verify_b(tr,curve)
                        checks.append(str(PROTECTED_B))
                if ref:
                    replay.verify(ref,tr,bu,curve,d)
                    checks.append(str(ref))
                path=OUT/str(k)/case/rule
                path.mkdir(exist_ok=True,parents=True)
                tr.to_csv(path/'trades.csv',index=False)
                bu.to_csv(path/'buys.csv',index=False)
                audit.to_csv(path/'sizing.csv',index=False)
                curve.to_parquet(path/'curve.parquet',index=False)
                d.to_csv(path/'daily.csv',index=False)
                records.append(info)
        if 'pilot' in sys.argv:return
    assert len(records)==50 and len(checks)==14
    pd.DataFrame(records).to_csv(OUT/'results.csv',index=False)
    atomic_json(OUT/'reproduction.json',dict(controls=checks,status='PASS',hashes={str(f):digest(f) for f in [
        Path(__file__),Path(__file__).with_name('us_p4_budget_20261213_inputs.py'),OUT/'results.csv',gap.STATE,
        p3.SIGNALS,gap.signals('B'),gap.signals('C'),p3.PRICES,OUT/'q051/cache.json',replay.OUT/'cache.json']}))
if __name__=='__main__':run()
