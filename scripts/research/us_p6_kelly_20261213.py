"""P6 research. Explicit risk constraint, fixed annual forecasts, no broker/SQL."""
from scripts.research.us_hold_exit_20261213 import (replay,p3,folder,CAPITALS,digest,atomic_json,
    Path,np,pd,YEARS)
from scripts.research.us_b_allocation_20261213 import SymbolTradeTracker,ConsecutiveLossTracker,STEP,FEE
from scipy.special import expit,logit
from math import floor,isfinite,log
from functools import lru_cache

OUT=Path('artifacts/research/us_p6_kelly/20261213-v1')
ALPHA=.75
BETA=.10
LAMBDA=log(BETA)/log(ALPHA)
LEVELS=('raw','adjusted')
RULES=('base',)+tuple(f'{x}-{k}' for x in LEVELS for k in ('gate','quarter','risk','jointFree','joint'))
SPLIT=Path('doc/ml/oracle_split_quarantine_20260930.csv')

def estimates(m):
    scores=[]
    for y in YEARS:
        meta=p3.read(OUT/f'calibration-{y}.json')
        source=p3.EV/str(y)/'scores.parquet'
        assert digest(source)==meta['score_hash'] and meta['splits']==digest(SPLIT)
        s=pd.read_parquet(source).query('keep_B').copy()
        assert pd.Timestamp(meta['through'])<s.date.min()
        s['p_adj']=expit(logit(s.prob)+meta['offset'])
        s['g_adj']=s.gain*meta['gain_factor']
        s['l_adj']=s.loss*meta['loss_factor']
        scores.append(s[['date','symbol','prob','gain','loss','p_adj','g_adj','l_adj']])
    df=pd.concat(scores,ignore_index=True).rename(columns={'date':'trade_date'})
    slate=p3.load_expectations().merge(df,on=['trade_date','symbol'],how='left',validate='1:1')
    np.testing.assert_allclose(slate.prob*slate.gain-(1-slate.prob)*slate.loss,slate.ev,equal_nan=True)
    assert len(slate)==10492 and slate.prob.isna().sum()==44
    assert (slate.loc[slate.prob.notna(),['gain','loss','g_adj','l_adj']]>0).all().all()
    return {(r.trade_date,r.symbol):((r.prob,r.gain,r.loss),(r.p_adj,r.g_adj,r.l_adj))
           for r in slate.itertuples() if isfinite(r.prob)}

class Window:
    """116 aligned open-to-open scenarios ending no later than signal day J."""
    def __init__(self,m):
        op,lo=[pd.read_parquet(replay.DATA/(f+'.parquet')) for f in ('open','low')]
        assert op.index.equals(lo.index) and op.columns.equals(lo.columns)
        assert list(op.columns)==list(m.cols)
        self.op=op.to_numpy(copy=True)
        self.lo=lo.to_numpy(copy=True)
        self.clock=op.index
        self.cols=m.cols
        for r in pd.read_csv(SPLIT).drop_duplicates(['symbol','event_ex_date']).itertuples():
            if r.symbol not in m.cols:continue
            u=self.clock.get_loc(r.event_ex_date)
            v=m.cols[r.symbol]
            if abs(self.op[u,v]*r.split_ratio/m.close[u-1,v]-1)<.15:
                self.op[:u,v]/=r.split_ratio
                self.lo[:u,v]/=r.split_ratio
        self.shock=self.clock.get_loc('2026-07-13')
    def paths(self,i,s,h,stop):
        assert 1<=h<=10
        idx=(i-126)+np.arange(116)[:,None]+np.arange(h+1)
        assert idx.max()<i
        o=self.op[idx,self.cols[s]]
        lo=self.lo[idx[:,:h],self.cols[s]]
        valid=(np.isfinite(o)&(o>0)).all(1)&(np.isfinite(lo)&(lo>0)).all(1)
        if s in ('AVB','SFBS','MNST','TOELY'):
            valid &= ~((idx[:,0]<self.shock)&(idx[:,-1]>=self.shock))
        level=o[:,0]*stop
        hit=lo<=level[:,None]
        first=hit.argmax(1)
        px=np.where(hit.any(1),np.minimum(level,o[np.arange(len(o)),first]),o[:,-1])
        with np.errstate(divide='ignore',invalid='ignore'):
            return np.where(valid,px/o[:,0]-1,np.nan)
    @lru_cache(maxsize=14000)
    def candidate(self,i,s):
        return self.paths(i,s,10,.95)

def probability_mass(x,p):
    # Same probability for equal returns, including multiple stops at exactly -5%.
    x=x.round(10)
    pivot=np.partition(x,int((1-p)*len(x)))[int((1-p)*len(x))]
    hi=x>pivot
    tie=x==pivot
    a=hi.astype(float)
    a[tie]=(len(x)*p-hi.sum())/tie.sum()
    assert abs(a.mean()-p)<1.e-10 and a.min()>=-1.e-10 and a.max()<=1+1.e-10
    return a

def constrain(wealth,payoff,probability,unit,low,high,risk):
    # Discrete log utility; no purchase if the current holdings leave no feasible improvement.
    start=probability@np.log(wealth)
    best=0
    selected=0.
    ceiling=1.+1.e-12
    for top in range(high,low-1,-512):
        q=np.arange(max(low,top-511),top+1)
        m=wealth[None,:]+payoff[None,:]*(q*unit)[:,None]
        assert m.min()>0
        score=np.log(m)@probability-start
        if risk:
            cost=(m**(-LAMBDA))@probability
            score[cost>ceiling]=-np.inf
        idx=score.argmax()
        if score[idx]>selected:
            best,selected=int(q[idx]),float(score[idx])
        if idx>0 and score[idx]>0:break
    return best

def joint(m,history,i,j,s,held,marks,eq,estimate):
    p,g,l=estimate
    asset=history.candidate(i,s)
    port=np.ones(len(asset))
    for ticker,lot in held.items():
        age=j-lot['day']
        mark=marks[ticker]
        if age:
            path=history.paths(i,ticker,10-age,lot['stop']/mark)
            r=(1+path)*(1-FEE)-1
        else:
            r=lot['projected']
        port+=r*(mark*lot['qty']/eq)
    good=np.isfinite(asset)&np.isfinite(port)&(port>0)
    if good.sum()<60:return None
    a=probability_mass(asset[good],p)
    mass=np.r_[a,1-a]/len(a)
    scenario=np.full(len(asset),np.nan)
    scenario[good]=a*g-(1-a)*l
    return np.tile(port[good],2),np.repeat([g,-l],len(a)),mass,scenario

def choose(rule,estimate,unit,low,high,book=None):
    if estimate is None:return 0
    p,g,l=estimate
    edge=p*g-(1-p)*l
    if edge<=0:return 0
    if rule=='gate':return high
    if rule=='quarter':
        x=min(high,floor(.25*edge/(g*l)/unit))
        return x if x>=low else 0
    if rule=='risk':
        book=(np.ones(2),np.array([g,-l]),np.array([p,1-p]))
    if book is None:return 0
    return constrain(*book[:3],unit,low,high,rule!='jointFree')

def simulate(m,case,k,rule,forecast,history,retain=False):
    level,method=rule.split('-') if rule!='base' else ('raw','base')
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
        date=history.clock[i-1]
        assert pd.Timestamp(day)==history.clock[i]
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
            pair=forecast.get((date,s))
            est=None if pair is None else pair[level=='adjusted']
            edge=est[0]*est[1]-(1-est[0])*est[2] if est else np.nan
            book=None
            risk_after=np.nan
            if method!='base' and not (retain and pair is None):
                minimum=int(np.ceil(50/p))
                if minimum*p<50:minimum+=1
                if edge>0 and method.startswith('joint'):
                    book=joint(m,history,i,j,s,held,marks,eq,est)
                qty=choose(method,est,p/eq,minimum,qty,book)
                if qty and method in ('joint','risk'):
                    if method=='joint':
                        wealth,payoff,prob=book[:3]
                        risk_after=prob@((wealth+payoff*(qty*p/eq))**(-LAMBDA))
                    else:
                        win,g,l=est
                        risk_after=win*(1+g*qty*p/eq)**(-LAMBDA)+(1-win)*(1-l*qty*p/eq)**(-LAMBDA)
                    assert risk_after<=1+1.e-10
            audit.append((day,s,base,qty,edge,risk_after,method.startswith('joint') and edge>0 and book is None))
            value=qty*p
            if value<50:continue
            assert value<=limit+1e-8
            marks[s]=float(data[s][1][0,0])
            # Mirror WinnerCampaignRuntime reconciliation before tick rounding.
            held[s]=dict(qty=qty,price=p,day=j,time=stamp,stop=round((value/qty)*.95,2),div=0.)
            if book is not None:held[s]['projected']=book[3]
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
        fallback=fallbacks,open_end=len(held),stops=(tr.exit_reason!='HORIZON_OPEN').sum(),
        stress_pct=100*(d.set_index('date').equity.loc[pd.Timestamp('2025-04-08').date()]/
                        d.set_index('date').equity.loc[pd.Timestamp('2024-11-26').date()]-1))
    return info,tr,bu,curve,d,pd.DataFrame(audit,columns=["date","symbol","native","final","ev","risk_moment","insufficient"])



def validate():
    rng=np.random.default_rng(42)
    for _ in range(80):
        w=rng.uniform(.85,1.15,30)
        r=rng.uniform(-.2,.24,30)
        prob=np.ones(30)/30
        for risk in (False,True):
            high=int(rng.integers(10,1300))
            unit=.20/high
            q=constrain(w,r,prob,unit,5,high,risk)
            paths=w+np.arange(5,high+1)[:,None]*unit*r
            utility=np.log(paths).mean(1)-np.log(w).mean()
            if risk:utility[(paths**(-LAMBDA)).mean(1)>1+1.e-12]=-np.inf
            expected=utility.argmax()+5 if utility.max()>0 else 0
            assert q==expected,(q,expected)
    assert choose('quarter',(.25,.1,.05),.001,1,200)==0
    assert choose('quarter',(.35,.1,.05),.001,1,200) in (124,125)
    assert choose('risk',None,.02,1,10)==0
    np.testing.assert_allclose(probability_mass(np.ones(12),.31),.31)

def run(retain=False):
    dest=OUT/'boundary_native' if retain else OUT
    dest.mkdir(exist_ok=True,parents=True)
    validate()
    m=replay.Market()
    history=Window(m)
    forecast=estimates(m)
    assert len(forecast)==10448
    plan=dict(alpha=ALPHA,beta=BETA,exponent=LAMBDA,capitals=list(CAPITALS),cases=['T0','T3'],
        rules=list(RULES),signals=10492,unscored='44 at native size' if retain else '44 skipped outside controls',sessions=len(m.days),
        history=126,min_paths=60,quarter=.25,script=digest(__file__),engine=digest(replay.__file__),
        hashes={str(y):digest(OUT/f'calibration-{y}.json') for y in YEARS})
    atomic_json(dest/'protocol.json',plan)
    records=[]
    annual=[]
    for rule in RULES:
        for k in (4000,2000,6000,8000,10000):
            for case in plan['cases']:
                info,tr,bu,curve,d,audit=simulate(m,case,k,rule,forecast,history,retain)
                if rule=='base':
                    replay.verify(folder(k,case),tr,bu,curve,d)
                if retain and rule=='raw-gate':
                    ref=Path('artifacts/research/us_p5_cdar/20261213-v1')/str(k)/case/'positive'
                    pd.testing.assert_frame_equal(curve,pd.read_parquet(ref/'curve.parquet'),atol=1.e-7,rtol=0.)
                accepted=audit[audit.final>0]
                assert (audit.final<=audit.native).all() and len(accepted)==len(bu)
                assert (bu.quantity*bu.price>=50).all() and (bu.quantity%1==0).all()
                if not retain and rule!='base':assert accepted.ev.notna().all()
                if rule!='base':assert (accepted.ev.dropna()>0).all()
                if rule.endswith(('risk','joint')):assert accepted[accepted.ev.notna()].risk_moment.le(1.+1.e-10).all()
                info.update(boundary_buys=int(accepted.ev.isna().sum()),cuts=int((accepted.final<accepted.native).sum()),
                            insufficient=int(audit.insufficient.sum()),buys=len(bu))
                path=dest/str(k)/case/rule
                path.mkdir(exist_ok=True,parents=True)
                tr.to_csv(path/'trades.csv',index=False)
                bu.to_csv(path/'buys.csv',index=False)
                audit.to_csv(path/'sizing.csv',index=False)
                curve.to_parquet(path/'curve.parquet',index=False)
                d.to_csv(path/'daily.csv',index=False)
                records.append(info)
                start=k
                for year,g in curve.groupby(curve.timestamp.dt.year):
                    end=g.equity.iloc[-1]
                    closed=tr[tr.exit_date.dt.year.eq(year)]
                    annual.append(dict(case=case,initial=k,rule=rule,year=year,
                        return_pct=100*(end/start-1),dd_pct=100*(g.equity/np.maximum(start,g.equity.cummax())-1).min(),
                        exposure=100*(g.gross/g.equity).mean(),win_pct=100*(closed.pnl>0).mean(),trades=len(closed)))
                    start=end
                if k==4000:print(len(records),case,k,rule,round(info['return_pct'],2),round(info['dd_pct'],2),info['n'],flush=True)
                atomic_json(dest/'progress.json',dict(done=len(records),total=len(RULES)*10,last=[case,k,rule]))
    assert len(records)==110
    pd.DataFrame(records).to_csv(dest/'results.csv',index=False)
    pd.DataFrame(annual).to_csv(dest/'annual.csv',index=False)
    atomic_json(dest/'verified.json',dict(status='PASS',controls=10,simulations=110,
        files={str(f):digest(f) for f in [dest/'protocol.json',Path(__file__),dest/'results.csv',dest/'annual.csv']}))

if __name__=='__main__':
    import sys
    run('--retain' in sys.argv)
