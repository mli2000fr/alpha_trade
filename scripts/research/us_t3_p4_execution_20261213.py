"""Research-only execution scenarios for three frozen pilot followers."""
from scripts.research import us_t3_p4_tape_20261213 as tape
from scripts.research.us_capital_stability_20261213 import (
    pd,np,STEP,Path,digest,atomic_json,floor,isfinite,SymbolTradeTracker,ConsecutiveLossTracker,FEE)
from concurrent.futures import ProcessPoolExecutor
import json
st=tape.st
OUT=tape.OUT
PROFILES={'T3':'reference','P1A':'low20_85','P1B':'blend75'}
SEED=20261213
# scope, bars deferred, adverse fill per side in bp, random misses
CASES={'base':('all',0,0,False),'A':('all',0,10,False),'B':('all',0,25,False),
       'paired':('common',0,0,False),'C':('common',1,0,False),'D':('common',3,0,False),
       'strict0':('full',0,0,False),'strict5':('full',1,0,False),'strict15':('full',3,0,False),
       'available5':('five',1,0,False),'available15':('fifteen',3,0,False),
       'D_cost':('common',3,10,False),'E':('all',0,0,True),'F':('common',3,10,True)}
def freeze():
    src=json.loads((OUT/'sources.json').read_text())
    for name,file in [('script',tape.__file__),('targets',tape.INP),('cache',st.replay.OUT/'cache.json'),
                      ('coverage',OUT/'coverage.csv'),('bars',OUT/'entry.npy')]:
        assert digest(file)==src[name]
    spec=dict(script=digest(__file__),sources=src,fees=FEE,profiles=PROFILES,cases=CASES,
              seed=SEED,drop=.05,random_repeats={'4000':100,'other centers':10},
              primary='delay comparisons on common vs paired, strict tapes separately. Random E/F for 4000 primary.')
    path=OUT/'plan.json'
    if path.exists():assert json.loads(path.read_text())==json.loads(json.dumps(spec))
    else:atomic_json(path,spec)

def inputs():
    m=st.market()
    g=tape.load()
    c=pd.read_csv(OUT/'coverage.csv')
    raw=np.load(OUT/'entry.npy',allow_pickle=False)
    assert (c.symbol==g.symbol).all() and (c.session==g.session).all()
    books={k:[{} for _ in m.days] for k in PROFILES}
    scopes={k:set() for k in ['all','common','full','five','fifteen']}
    first={}
    for ix,r in enumerate(c.itertuples()):
        j,s=r.session,r.symbol
        for prof,key in PROFILES.items():
            books[prof][j][s]=(g.weight.iloc[ix]*g[key].iloc[ix],ix)
        scopes['all'].add(ix)
        if r.reason not in ('partial','full'):continue
        obs=raw[r.offset:r.offset+r.n]
        if np.isfinite(obs[1,0]):scopes['five'].add(ix)
        if np.isfinite(obs[3,0]):scopes['fifteen'].add(ix)
        if ix in scopes['five'] and ix in scopes['fifteen']:scopes['common'].add(ix)
        if r.reason=='full':
            scopes['full'].add(ix)
            assert np.array_equal(obs,m.days[j][4][s][1])
            continue
        # Missing bars never provide a fill or a low. Carry marks forward until a quote.
        # When the last bar is missing, use the historical close for the closing mark only.
        x=obs.copy()
        ok=np.isfinite(x[:,0])
        assert ok[0]
        if not ok[-1]:
            x[-1,2]=m.days[j][4][s][1][-1,2]
        x[:,2]=pd.Series(x[:,2]).ffill().to_numpy()
        assert np.isfinite(x[:,2]).all()
        first[j,s]=x
    assert [len(scopes[t]) for t in ('all','common','full','five','fifteen')]==[1066,948,755,961,968]
    return m,books,scopes,first

def simulate(m,profile,k,case,book,scopes,first,random_id=-1,save=False):
    scope,lag,bps,random=CASES[case]
    slip=bps/10000
    mask=scopes[scope]
    skip=np.random.default_rng(SEED+random_id).random(1066)<.05 if random else np.zeros(1066,dtype=bool)
    skipped=0
    slippage=0.
    n_partial=0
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
        nonlocal cash,fees,slippage
        lot=held.pop(s)
        q=lot['qty']
        slippage+=price*q*slip
        price*=1-slip
        fee=q*price*FEE
        proceeds=q*price-fee
        cash+=proceeds
        fees+=fee
        gross=(price-lot['price'])*q
        loss.record(s,gross,day,'buy')
        net=gross-fee-lot['price']*q*FEE+lot['div']
        assert t>=lot['time']
        trades.append((s,q,lot['time'],t,lot['price'],price,net,why,lot['div']))
        return proceeds

    for j,(day,i,stamp,n,data,syms,ev,ranks,prices,div) in enumerate(m.days):
        order=[s for s,(_,ix) in book[j].items() if ix in mask]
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
        gross=np.zeros(n)
        balance=np.empty(n)
        def bars(s):
            if scope!='all' and held[s]['day']==j and (j,s) in first:
                return first[j,s]
            return data[s][1]
        def period(a,b):
            balance[a:b]=cash+unpaid
            stops=[]
            for s,lot in held.items():
                x=bars(s)
                stop=lot['stop']
                hit=np.flatnonzero(x[a:b,1]<=stop)
                end=b
                if len(hit):
                    end=int(hit[0])+a
                    gap=x[end,0]<=stop
                    assert not gap or end>0
                    t=stamp+STEP*(end+int(not gap))
                    stops.append((t,s,float(x[end,0]) if gap else stop,'STOP_GAP' if gap else 'STOP',end))
                gross[a:end]+=x[a:end,2]*lot['qty']
            for t,s,price,why,end in sorted(stops,key=lambda x:x[0]):
                balance[end:b]+=sell(s,t,price,why)
        cut=lag if order else 0
        if cut:
            period(0,cut)
            for s,lot in list(held.items()):
                marks[s]=float(data[s][1][cut,0])
                if marks[s]<=lot['stop']:
                    sell(s,stamp+STEP*cut,marks[s],'STOP_GAP')
        def equity():
            return cash+unpaid+sum(marks[s]*lot['qty'] for s,lot in held.items())
        eligible=[s for s in order if s not in prior and isfinite(prices[s]) and prices[s]>0
                  and count.allow_entry(s,day,'buy') and not loss.is_blacklisted(s,day,'buy')]
        for s in eligible:
            if len(held)>=5:break
            w,ix=book[j][s]
            partial=scope!='all' and (j,s) in first
            x=first[j,s] if partial else data[s][1]
            quote=float(x[cut,0]) if cut else prices[s]
            assert isfinite(quote) and quote>0
            p=quote*(1+slip)
            eq=equity()
            buying_power=cash+unpaid+(eq if eq>=2000 else 0.)
            limit=min(eq*.20,cash+unpaid,buying_power/1.0025,w*eq)
            if limit<50:continue
            qty=floor(limit/p)
            value=qty*p
            if value+1.e-9<50:continue
            if skip[ix]:
                skipped+=1
                continue
            assert value<=limit+1e-8 and value<=eq*.20+1e-8
            marks[s]=float(x[cut,0])
            entry=stamp+STEP*cut
            held[s]=dict(qty=qty,price=p,day=j,time=entry,stop=round((value/qty)*.95,2),div=0.)
            fallbacks+=int(data[s][0] and not partial)
            n_partial+=int(partial)
            count.record(s,day,'buy')
            buys.append((entry,s,qty,p))
            slippage+=quote*qty*slip
            cash-=value*(1+FEE)
            fees+=value*FEE
        assert len(held)<=5
        period(cut,n)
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
    info=dict(case=case,initial=k,rule=case,final=nav,return_pct=100*(nav/k-1),
        dd_pct=dd(curve.equity),close_dd_pct=dd(d.equity),n=len(tr),win_pct=100*(tr.pnl>0).mean(),
        exposure_pct=100*(curve.gross/curve.equity).mean(),fees=fees,interest=interest,
        fallback=fallbacks,open_end=len(held),stops=(tr.exit_reason!='HORIZON_OPEN').sum())
    info.update(profile=profile,misses=len(mask)-len(bu),buys=len(bu),stress_pct=100*(
        d.set_index('date').equity.loc[pd.Timestamp('2025-04-08').date()]/
        d.set_index('date').equity.loc[pd.Timestamp('2024-11-26').date()]-1))
    info.update(skipped=skipped,slippage=slippage,partial=n_partial,signals=len(mask),random_id=random_id)
    if save:
        dest=OUT/profile/case/str(k)
        dest.mkdir(exist_ok=True,parents=True)
        for key,dframe in [('trades',tr),('buys',bu),('curve',curve),('daily',d)]:
            if case=='base':
                base=tape.p1.OUT/('supplement' if profile=='P1A' else '')/PROFILES[profile]/str(k)
                pd.testing.assert_frame_equal(pd.read_parquet(base/(key+'.parquet')),dframe,rtol=0,atol=1.e-7)
            dframe.to_parquet(dest/(key+'.parquet'),index=False)
    return info

def jobs_for(profile):
    for case,(_,_,_,random) in CASES.items():
        for k in (st.CENTERS if random else tape.p1.MAIN):
            for seed in (range(100 if k==4000 else 10) if random else [-1]):
                yield profile,k,case,seed

def worker(jobs):
    m,books,scopes,first=inputs()
    rows=[]
    for profile,k,case,seed in jobs:
        info=simulate(m,profile,k,case,books[profile],scopes,first,seed,seed==-1 and k in st.CENTERS)
        rows.append(info)
        if k==4000 and seed in (-1,0):
            print(profile,k,case,seed,round(info['return_pct'],2),round(info['dd_pct'],2),flush=True)
    return rows

def run():
    freeze()
    jobs=[j for p in PROFILES for j in jobs_for(p)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        parts=list(pool.map(worker,[jobs[i::4] for i in range(4)]))
    r=pd.DataFrame([row for part in parts for row in part])
    assert len(r)==2460 and not r.duplicated(['profile','initial','case','random_id']).any()
    for profile,name in PROFILES.items():
        base=tape.p1.OUT/('supplement' if profile=='P1A' else '')
        old=pd.read_csv(base/(name+'.csv')).query('fee_bp==8 and main').set_index('initial').sort_index()
        current=r[(r.profile==profile)&(r.case=='base')].set_index('initial').sort_index()
        assert len(old)==len(current)==45
        for field in ('final','dd_pct','win_pct','n','fees','exposure_pct','fallback'):
            np.testing.assert_allclose(old[field],current[field],atol=1.e-6,rtol=0)
    r.to_csv(OUT/'results.csv',index=False)
    table=r[r.random_id<0].groupby(['profile','case']).agg(median=('return_pct','median'),
        worst_dd=('dd_pct','min'),dd=('dd_pct','median'),passed=('dd_pct',lambda a:(a>-30).sum()),
        wins=('win_pct','median'),buys=('buys','median'))
    table.to_csv(OUT/'deterministic.csv')
    rd=r[r.random_id>=0].groupby(['profile','case','initial']).agg(draws=('random_id','size'),
        median=('return_pct','median'),p05=('return_pct',lambda a:a.quantile(.05)),
        p95=('return_pct',lambda a:a.quantile(.95)),dd=('dd_pct','median'),
        worst_dd=('dd_pct','min'),passed=('dd_pct',lambda a:(a>-30).sum()),skips=('skipped','mean'))
    rd.to_csv(OUT/'random.csv')
    atomic_json(OUT/'validated.json',dict(status='PASS',runs=len(r),controls=135,hashes={
        f:digest(OUT/f) for f in ('plan.json','sources.json','results.csv','deterministic.csv','random.csv')}))
    print(table.round(2).to_string())
    print(rd.xs(4000,level=2).round(2).to_string())

if __name__=='__main__':run()

