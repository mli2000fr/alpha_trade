"""P5: paired all-in execution cost sensitivity. Offline, independent of production."""
from scripts.research import us_p4_signal_decay_20261214 as p4
from scripts.research.us_capital_stability_20261213 import (
    SymbolTradeTracker, ConsecutiveLossTracker, STEP, floor, isfinite, np, pd, Path)
from dataclasses import dataclass
from math import sqrt
import json

OUT=Path('artifacts/research/us_p5_execution_costs/20261214-v1')
PLAN=dict(
    profiles=['P1A','P4','P2'], capital=[4000,2000,6000,8000,10000],
    primary='halve new follower weight when estimated one-way all-in >=16bp at prior NAV; no replacement',
    scores='20 prior sessions, >=15 usable. Half-cent or 0.5 sigma sqrt(10000/ADV) plus 0.5 sigma sqrt(order/ADV). 8bp minimum. 18bp missing.',
    execution='debit all-in costs from cash at actual traded value on either side. Keep gross fills/stops unchanged.',
    sensitivity='add 10bp to each execution, same decision. Compare with a fixed, turnover-matched charge ex post for attribution only.',
    success='higher return AND lower intraday drawdown at $4000 and >=4/5 capitals, both scenarios, vs variable cost without filter',
    data='Only archived bars to 2026-10-01. Later SIP quotes for cross-sectional validation only. No fitted parameters.')
st=p4.runner.st


@dataclass(frozen=True)
class Cost:
    half: float
    impact: float

    def estimate(self, notional):
        if not isfinite(self.half):
            return 18.
        return max(8.,self.half+self.impact*sqrt(notional))


def factors(op,cl,vol):
    """Previous 20 sessions only. Intraday return avoids overnight gaps and split jumps."""
    good=(op>0)&(cl>0)&(vol>0)
    sigma=((cl/op-1).where(good).pow(2).rolling(20,min_periods=15).mean().pow(.5)*10000).shift()
    adv=(cl*vol).where(good).rolling(20,min_periods=15).median().shift()
    impact=.5*sigma/np.sqrt(adv)
    half=np.maximum(50./cl.where(cl>0).shift(),impact*100)
    return half,impact


def market_costs(m,symbols):
    root=st.replay.DATA
    op,cl,vol=[pd.read_parquet(root/(f+'.parquet'),columns=symbols) for f in ('open','close','volume')]
    assert op.index.equals(vol.index) and op.index.equals(cl.index) and cl.index.is_monotonic_increasing
    half,impact=factors(op,cl,vol)
    idx=[x[1] for x in m.days]
    assert list(cl.index[idx].date)==[x[0] for x in m.days]
    a,b=half.values[idx],impact.values[idx]
    return {(j,s):Cost(a[j,k],b[j,k]) for j in range(len(idx)) for k,s in enumerate(symbols)}


def targets(m,profile):
    is_p2=profile=='P2'
    g=p4.read('ranked' if is_p2 else 'original')
    if profile=='P4':
        flags=pd.read_parquet(p4.OUT/'cohorts.parquet')
        g=g.merge(flags[['session','symbol','stock']],on=['session','symbol'],validate='1:1',how='left')
        assert not g.stock.isna().any() and g.stock.sum()==142
        g.loc[g.stock,'a']*=.5
    return p4.runner.guide(m,g,is_p2)


def simulate(m,guide,costs,k,policy,stress=0.,flat=None,*,reprice=False):
    """Mirror5 accounting from us_capital_stability_20261213, with an explicit debit per execution."""
    legs=[]
    reduced=0
    def charge_leg(j,s,notional,kind):
        cost=costs[j,s]
        bp=flat if flat is not None else cost.estimate(notional)+stress
        fee=notional*(bp/10000)
        legs.append((j,s,kind,notional,bp,fee,cost.half,cost.impact*sqrt(notional)))
        return fee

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
        fee=charge_leg(j,s,q*price,why)
        proceeds=q*price-fee
        cash+=proceeds
        fees+=fee
        gross=(price-lot['price'])*q
        # Cash already contains the full debit. Use only the excess over 8 bp
        # to move the fill and the stop, never subtract it from cash twice.
        slip=max(0.,fee-q*price*.0008) if reprice else 0.
        loss.record(s,gross-slip-lot['slip'],day,'buy')
        net=gross-fee-lot['fee']+lot['div']
        trades.append((s,q,lot['time'],t,lot['price']+lot['slip']/q,price-slip/q,net,why,lot['div']))
        return proceeds

    for j,(day,i,stamp,n,data,syms,ev,ranks,prices,div) in enumerate(m.days):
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
        caps={}
        for s in eligible:
            w=guide[j][s]
            if policy=='half' and costs[j,s].estimate(w*nav)>=16:
                reduced+=1
                w*=.5
            caps[s]=w
        before=len(buys)
        for s in eligible:
            if len(held)>=5:break
            p=prices[s]
            eq=equity()
            buying_power=cash+unpaid+(eq if eq>=2000 else 0.)
            limit=min(eq*.20,cash+unpaid,buying_power/1.0025)
            limit=min(limit,caps[s]*eq)
            minimum=50.
            if limit<minimum:continue
            qty=floor(limit/p)
            value=qty*p
            if value+1.e-9<minimum:continue
            assert value<=limit+1e-8 and value<=eq*.20+1e-8 and value>=50-1.e-8
            fee=charge_leg(j,s,value,'BUY')
            marks[s]=float(data[s][1][0,0])
            # Mirror WinnerCampaignRuntime reconciliation before tick rounding.
            slip=max(0.,fee-value*.0008) if reprice else 0.
            stop=round((value+slip)/qty*.95,2)
            held[s]=dict(qty=qty,price=p,day=j,time=stamp,stop=stop,div=0.,fee=fee,slip=slip)
            fallbacks+=data[s][0]
            count.record(s,day,'buy')
            buys.append((stamp,s,qty,p+slip/qty))
            cash-=value+fee
            fees+=fee
        misses+=len(order)-(len(buys)-before)
        assert len(held)<=5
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
    floating=sum((float(data[s][1][-1,2])-lot['price'])*lot['qty']-lot['fee']+lot['div'] for s,lot in held.items())
    assert len(bu)==len(tr)+len(held) and abs(nav-k-tr.pnl.sum()-floating+interest)<1e-6
    def dd(a):
        return 100*(a/np.maximum(k,a.cummax())-1).min()

    log=pd.DataFrame(legs,columns=['session','symbol','kind','value','bps','cost','half','impact'])
    assert abs(log.cost.sum()-fees)<1e-7 and len(log)==len(bu)+len(tr)
    assert len(bu)+misses==sum(map(len,guide))
    info=dict(initial=k,final=nav,ret=100*(nav/k-1),dd=dd(curve.equity),close_dd=dd(d.equity),
              win=100*(tr.pnl>0).mean(),closed=len(tr),opened=len(held),exposure=100*(curve.gross/curve.equity).mean(),
              turnover=log.value.sum(),fees=fees,avg_bp=10000*fees/log.value.sum(),fallback=fallbacks,
              missing=int(log.half.isna().sum()),halved=reduced,misses=misses)
    return info,log,tr,curve,d


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    spec=OUT/'plan.json'
    if spec.exists():
        assert json.loads(spec.read_text())==PLAN
    else:
        spec.write_text(json.dumps(PLAN,indent=2))
    m=p4.runner.load_market()
    guides={p:targets(m,p) for p in PLAN['profiles']}
    names=sorted({s for guide in guides.values() for g in guide for s in g})
    costs=market_costs(m,names)
    results,annual=[],[]
    curves=pd.DataFrame(index=[d[0] for d in m.days])
    ref=pd.read_csv(p4.OUT/'results.csv')
    for profile,guide in guides.items():
        for k in PLAN['capital']:
            def run(label,policy='all',stress=0.,flat=None):
                v,log,tr,curve,d=simulate(m,guide,costs,k,policy,stress,flat)
                results.append(dict(profile=profile,case=label,**v))
                if k==4000:
                    name=profile+'_'+label
                    curves[name]=d.equity.to_numpy()
                    log.to_parquet(OUT/(name+'-costs.parquet'),index=False)
                    tr.to_parquet(OUT/(name+'-trades.parquet'),index=False)
                    capital=k
                    for year,f in curve.groupby(curve.timestamp.dt.year):
                        nav=f.equity
                        annual.append(dict(profile=profile,case=label,year=year,
                            ret=100*(nav.iloc[-1]/capital-1),dd=100*(nav/nav.cummax().clip(lower=capital)-1).min()))
                        capital=nav.iloc[-1]
                    print(name,round(v['ret'],2),round(v['dd'],2),round(v['avg_bp'],2),v['halved'],flush=True)
                return v
            for stress in [0,10]:
                suffix='' if not stress else '_stress'
                base=run('fixed'+suffix,flat=8+stress)
                row,=ref.loc[(ref.initial==k)&(ref.fee_bp==8+stress)&
                             (ref.profile==('P2' if profile=='P2' else 'P1A'))&
                             (ref.rule==('stock' if profile=='P4' else 'base'))].itertuples()
                for a,b in [('final','final'),('dd','dd_pct'),('fees','fees'),('closed','n'),('win','win_pct')]:
                    assert abs(base[a]-getattr(row,b))<1e-6,(profile,k,a,base[a],getattr(row,b))
                v=run('variable'+suffix,stress=stress)
                run('half'+suffix,'half',stress)
                run('matched'+suffix,flat=v['avg_bp'])
            pd.DataFrame(results).to_csv(OUT/'results.csv',index=False)
            pd.DataFrame(annual).to_csv(OUT/'annual.csv',index=False)
            curves.to_csv(OUT/'curves.csv',index_label='date')
    assert len(results)==120
    print('30 archived references reproduced, 90 comparisons completed',flush=True)


if __name__=='__main__':
    main()

