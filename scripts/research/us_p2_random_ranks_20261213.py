"""Offline randomization test of purchase priority. No broker or shared SQL access."""
from scripts.research.us_p2_random_ranks_20261213_plan import (PLAN, CAPITALS, N, OUT, RULES, SEED,
    p3, replay, folder, atomic_json, digest, BFILE, Path, pd, np)
from numba import njit
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
from math import floor
import sys

FEE=.0008
METRICS=['final','return_pct','dd_pct','close_dd_pct','win_pct','closed','buys','exposure_pct','fees','interest','stops','ending_positions']
YEARS=[str(y) for y in range(2021,2027)]
def prepare(m):
    # Raw tape is identical to allocation replay. Map each (session,symbol) to one block.
    n=len(m.days)
    names=list(m.cols)
    offsets=np.full((n,len(names)),-1,np.int32)
    signals=np.full((n,10),-1,np.int32)
    dates=np.zeros(n,np.int32)
    lengths=np.zeros(n,np.int32)
    price=np.zeros((n,10))
    signs=np.zeros_like(signals)
    years=np.zeros_like(dates)
    payouts=np.zeros((n,3))
    bars=[]
    # Python's half-cent stop rounding depends on fill quantity. Cache exact tied values.
    stop_tbl=[0.]
    ptr=np.zeros_like(signals)
    count=0
    for j,(day,i,stamp,size,data,syms,ev,ranks,prices,div) in enumerate(m.days):
        dates[j]=day.toordinal()
        years[j]=day.year
        lengths[j]=size
        for s,(_,path) in data.items():
            assert len(path)==size and np.isfinite(path).all()
            offsets[j,m.cols[s]]=count
            bars.append(path)
            count+=size
        assert len(div)<=1
        for action in div:
            if action.symbol not in data:
                # The tape contains the union of all possible holdings (H1-H11).
                assert all(action.symbol not in row[5] for row in m.days[max(0,j-10):j+1])
                continue
            assert action.currency=='USD' and action.ca_type in ('cash_dividend','special_dividend')
            payouts[j]=m.cols[action.symbol],pd.Timestamp(action.payable_date).date().toordinal(),action.amount_per_share
        for a,s in enumerate(syms):
            signals[j,a]=m.cols[s]
            assert ranks[a]==a+1 and offsets[j,m.cols[s]]>=0
            signs[j,a]=0 if np.isnan(ev[a]) else 2 if ev[a]>0 else 1
            p=price[j,a]=float(prices[s])
            assert p>0
            if abs(p*.95*100%1-.5)<1e-8:
                ptr[j,a]=len(stop_tbl)
                stop_tbl.extend(round((p*q/q)*.95,2) for q in range(1,2+int(100000/p)))
            else:
                ptr[j,a]=-len(stop_tbl)
                stop_tbl.append(round(p*.95,2))
    assert np.count_nonzero(signals>=0)==10492 and np.count_nonzero(signs)==10448
    assert np.all(np.diff(signs,axis=1)<=0)
    return (dates,years,lengths,offsets,np.concatenate(bars),signals,price,payouts,ptr,np.array(stop_tbl)),signs

@njit(nogil=True)
def simulate(tape,order,initial,trace):
    dates,years,lengths,offsets,bars,signals,price,payouts,ptr,stop_tbl=tape
    nd,ns=offsets.shape
    last=np.full(ns,-1)
    streak=np.zeros(ns,np.int32)
    black=np.zeros(ns,np.int32)
    recent=np.zeros((ns,10),np.int32)
    opened=np.zeros(ns,np.int32)
    held=np.empty(20,np.int32)
    qty=np.zeros(ns,np.int32)
    entry=np.zeros(ns)
    stops=np.zeros(ns)
    dividends=np.zeros(ns)
    scheduled=np.zeros(nd+1)
    claims=0.
    h=0
    cash=float(initial)
    peak=closepeak=previous=float(initial)
    worst=worstclose=fees=interest=exposure=profit=0.
    wins=closed=buys=nstops=points=0
    daily=np.empty(nd)
    annual=np.empty(6)
    marktrace=np.empty((lengths.sum() if trace else 0,2))
    log=np.zeros((nd*10 if trace else 0,7))
    owner=np.zeros(ns,np.int32)
    gross=np.empty(78)
    receipts=np.empty(78)
    for j in range(nd):
        day=dates[j]
        size=lengths[j]
        cash+=scheduled[j]
        claims-=scheduled[j]
        if payouts[j,2]>0:
            s=int(payouts[j,0])
            if qty[s]>0:
                v=payouts[j,2]*qty[s]
                dividends[s]+=v
                due=np.searchsorted(dates,payouts[j,1])
                assert due>=j
                if due==j:cash+=v
                else:
                    claims+=v
                    scheduled[due]+=v
        # First resolve exits known at the open. After the basket is filled,
        # resolve regular bars and daily fallback stops separately.
        for phase in range(2):
            if phase==0:
                market=0.
            else:
                gross[:size]=0.
                receipts[:size]=cash+claims
            keep=0
            for z in range(h):
                s=held[z]
                b=offsets[j,s]
                assert b>=0
                q=qty[s]
                stop=stops[s]
                reason=0
                end=0
                if phase==0:
                    last[s]=j
                    px=bars[b,0]
                    if j-opened[s]==10:reason=1
                    elif px<=stop:reason=2
                    else:market+=px*q
                else:
                    for tick in range(size):
                        if bars[b+tick,1]<=stop:
                            end=tick
                            if bars[b+tick,0]<=stop:
                                assert tick>0
                                px=bars[b+tick,0]
                                reason=2
                            else:
                                px=stop
                                reason=3
                            break
                        gross[tick]+=q*bars[b+tick,2]
                if not reason:
                    held[keep]=s
                    keep+=1
                    continue
                fee=q*px*FEE
                proceeds=q*px-fee
                cash+=proceeds
                fees+=fee
                if phase==1:
                    receipts[end:size]+=proceeds
                pnl=q*(px-entry[s])-fee-entry[s]*q*FEE+dividends[s]
                profit+=pnl
                closed+=1
                wins+=int(pnl>0)
                nstops+=int(reason>1)
                if trace:
                    ix=owner[s]
                    log[ix,4]=j
                    log[ix,5]=px
                    log[ix,6]=end+int(reason==3)
                if px>entry[s]:streak[s]=0
                else:
                    streak[s]+=1
                    if streak[s]>=3:
                        black[s]=day+90
                        streak[s]=0
                qty[s]=0
            h=keep
            if phase==0:
                for pos in range(10):
                    a=order[j,pos]
                    s=signals[j,a]
                    if s<0 or h==20:break
                    if last[s]==j or black[s]>=day or recent[s,0]>=day-90:continue
                    p=price[j,a]
                    eq=cash+claims+market
                    power=cash+claims+(eq if eq>=2000 else 0.)
                    limit=min(eq*.20,cash+claims,power/1.0025)
                    if limit<50:continue
                    q=floor(limit/p)
                    value=q*p
                    if value<50:continue
                    assert qty[s]==0 and offsets[j,s]>=0 and value<=100000
                    cash-=value*(1+FEE)
                    fees+=value*FEE
                    market+=q*bars[offsets[j,s],0]
                    entry[s]=p
                    qty[s]=q
                    dividends[s]=0.
                    opened[s]=j
                    held[h]=s
                    h+=1
                    for k in range(9):recent[s,k]=recent[s,k+1]
                    recent[s,9]=day
                    key=ptr[j,a]
                    stops[s]=stop_tbl[key+q-1 if key>0 else -key]
                    if trace:
                        log[buys,0]=j
                        log[buys,1]=s
                        log[buys,2]=q
                        log[buys,3]=p
                        log[buys,4]=-1
                        owner[s]=buys
                    buys+=1
        for t in range(size):
            nav=gross[t]+receipts[t]
            assert nav>0
            peak=max(peak,nav)
            worst=min(worst,nav/peak-1)
            exposure+=gross[t]/nav
            if trace:
                marktrace[points,0]=nav
                marktrace[points,1]=gross[t]
            points+=1
        charge=max(0.,-cash)*.065/252
        cash-=charge
        interest+=charge
        nav=cash+claims+gross[size-1]
        daily[j]=nav
        closepeak=max(closepeak,nav)
        worstclose=min(worstclose,nav/closepeak-1)
        if j==nd-1 or years[j]!=years[j+1]:
            annual[years[j]-2021]=100*(nav/previous-1)
            previous=nav
    floating=gross[size-1]
    for z in range(h):
        s=held[z]
        floating+=dividends[s]-entry[s]*qty[s]*(1+FEE)
    assert closed+h==buys and abs(nav-initial-profit-floating+interest)<1e-6
    stats=np.array([nav,100*(nav/initial-1),100*worst,100*worstclose,100*wins/closed,
        float(closed),float(buys),100*exposure/points,fees,interest,float(nstops),float(h)])
    return stats,annual,daily,marktrace,log[:buys]
def shuffle(signs,draw):
    keys=np.random.Generator(np.random.PCG64([SEED,draw])).random(signs.shape)
    fixed=np.arange(10)+1.
    return [np.argsort(np.where(signs>=threshold,keys,fixed),axis=1).astype(np.int32) for threshold in (1,2)]

def archived_order(m,c,k):
    if c=='T0':return np.tile(np.arange(10,dtype=np.int32),(1443,1))
    if c=='B':
        df=pd.read_parquet(BFILE)
        rank=df.set_index(['trade_date','symbol'])['rank'].to_dict()
    else:
        df=pd.read_csv(folder(k,'T3')/'priorities.csv',parse_dates=['signal'])
        rank=df.set_index(['signal','symbol']).priority.to_dict()
    dates=pd.read_parquet(p3.PRICES).index
    out=[]
    for day,i,_,_,_,syms,*_ in m.days:
        seq=[rank[dates[i-1],s] for s in syms]
        assert sorted(seq)==list(range(1,len(seq)+1))
        out.append(np.argsort(seq).tolist()+list(range(len(seq),10)))
    return np.array(out,dtype=np.int32)

def check(result,m,tr,bu,curve,d):
    stats,y,daily,marks,log=result
    np.testing.assert_allclose(daily,d.equity,rtol=0,atol=1e-7)
    np.testing.assert_allclose(marks,curve[['equity','gross']],rtol=0,atol=1e-7)
    symbols=list(m.cols)
    def stamp(j):return m.days[int(j)][2]
    bought=pd.DataFrame([(stamp(j),symbols[int(s)],q,p) for j,s,q,p,*rest in log],columns=['time','symbol','quantity','price'])
    pd.testing.assert_frame_equal(bought,bu[bought.columns].reset_index(drop=True),check_dtype=False,rtol=0,atol=1e-7)
    sold=pd.DataFrame([(stamp(j),symbols[int(s)],q,p,stamp(f)+int(t)*replay.STEP,v)
        for j,s,q,p,f,v,t in log if f>=0],columns=['entry_date','symbol','quantity','entry_price','exit_date','exit_price'])
    def clean(x):return x.sort_values(['entry_date','symbol']).reset_index(drop=True)
    pd.testing.assert_frame_equal(clean(sold),clean(tr[sold.columns]),check_dtype=False,rtol=0,atol=1e-7)
    assert np.isclose(stats[4],100*(tr.pnl>0).mean()) and np.isclose(stats[5],len(tr))
    assert np.isclose(np.prod(1+y/100),1+stats[1]/100)
    initial=daily[-1]/(1+stats[1]/100)
    assert np.isclose(stats[2],100*(marks[:,0]/np.maximum.accumulate(np.r_[initial,marks[:,0]])[1:]-1).min())

def verify(m,tape,signs):
    rows=[]
    for k in CAPITALS:
        for c in ('T0','T3','B'):
            order=archived_order(m,c,k)
            result=simulate(tape,order,k,True)
            if c=='B' and k!=4000:
                class Fixed:
                    def __init__(self):self.days=m.days;self.clock=m.clock;self.j=-1
                    def order(self,case,i,syms,*_):
                        self.j+=1
                        return [syms[x] for x in order[self.j,:len(syms)]]
                _,tr,bu,curve,d=replay.simulate(Fixed(),c,k,'base')
            else:
                f=folder(k,c) if c!='B' else p3.EV/'B'
                tr=pd.read_csv(f/'trades.csv',parse_dates=['entry_date','exit_date'])
                e=pd.read_csv(f/'events.csv')
                bu=e[e.event=='BUY_FILL'].copy()
                bu.time=pd.to_datetime(bu.time,utc=True)
                curve=pd.read_parquet(f/'curve.parquet')
                d=pd.read_csv(f/'daily.csv')
            check(result,m,tr,bu,curve,d)
            rows.append([c,k,*result[0],*result[1]])
            print('PASS',k,c,round(result[0][1],2),flush=True)
    for idx,order in enumerate(shuffle(signs,0)):
        class Random:
            def __init__(self):self.days=m.days;self.clock=m.clock;self.j=-1
            def order(self,case,i,syms,*_):
                self.j+=1
                return [syms[x] for x in order[self.j,:len(syms)]]
        for k in (2000,4000,10000):
            _,tr,bu,curve,d=replay.simulate(Random(),'T0',k,'base')
            check(simulate(tape,order,k,True),m,tr,bu,curve,d)
        print('PASS randomized',RULES[idx],flush=True)
    pd.DataFrame(rows,columns=['profile','initial']+METRICS+YEARS).to_csv(OUT/'controls.csv',index=False)

def batch(tape,signs,draw):
    metrics=[];curves=[]
    for rule,order in zip(RULES,shuffle(signs,draw)):
        assert np.array_equal(np.sort(order,axis=1),np.broadcast_to(np.arange(10),signs.shape))
        assert np.array_equal(np.take_along_axis(signs>=(1 if rule=='all' else 2),order,axis=1),signs>=(1 if rule=='all' else 2))
        for k in CAPITALS:
            a,y,daily,_,_=simulate(tape,order,k,False)
            metrics.append([draw,rule,k,*a,*y])
            if k==4000:curves.append(daily)
    return metrics,curves

def main():
    start=perf_counter()
    meta=p3.read(OUT/'plan.json')
    assert meta['plan']==PLAN
    for f,h in meta['hashes'].items():assert digest(f)==h,f
    m=replay.Market()
    tape,signs=prepare(m)
    print('Movable dates',[int(((signs>=i).sum(axis=1)>1).sum()) for i in [1,2]])
    verify(m,tape,signs)
    if 'check' in sys.argv:return
    stats=[];curves=[]
    with ThreadPoolExecutor(max_workers=5) as pool:
        for n,(rows,paths) in enumerate(pool.map(lambda i:batch(tape,signs,i),range(N)),1):
            stats.extend(rows);curves.append(paths)
            if n%50==0:
                t=round(perf_counter()-start,1)
                print(n,'/',N,t,flush=True)
                atomic_json(OUT/'progress.json',dict(draws=n,total=N,portfolios=len(stats),elapsed=t))
    x=pd.DataFrame(stats,columns=['draw','rule','initial']+METRICS+YEARS)
    assert len(x)==N*10 and not x.duplicated(['draw','rule','initial']).any()
    x.to_parquet(OUT/'trials.parquet',index=False)
    np.save(OUT/'daily4000.npy',np.array(curves))
    files=[Path(__file__),OUT/'plan.json',OUT/'controls.csv',OUT/'trials.parquet',OUT/'daily4000.npy']
    atomic_json(OUT/'verified.json',dict(status='PASS',runs=len(x),controlled=15,random_checks=6,
        movable={rule:int(((signs>=i).sum(axis=1)>1).sum()) for i,rule in enumerate(RULES,1)},
        hashes={str(f):digest(f) for f in files}))
if __name__=='__main__':main()
