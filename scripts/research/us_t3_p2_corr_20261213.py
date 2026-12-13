"""T3 & P1-A. Isolated experiments on allocation by pairwise correlations."""
from scripts.research import us_t3_p1_risk_20261213 as p1
from scripts.research.us_t3_p1_risk_20261213 import (
    pd,np,st,Path,atomic_json,digest,json,stress,ProcessPoolExecutor,CAPS,MAIN,FEES)
from scripts.research.us_capital_stability_20261213 import (
    STEP,SymbolTradeTracker,ConsecutiveLossTracker,floor,isfinite)

OUT=Path('artifacts/research/us_t3_p2_corr/20261213-v1')
PROFILES={'T3':'reference','P1A':'low20_85'}
MODES=('base','linear','down','group')
RULES=tuple((p,mode) for p in PROFILES for mode in MODES)
WINDOW=60

def prices():
    root=st.replay.DATA
    close=pd.read_parquet(root/'close.parquet')
    op=pd.read_parquet(root/'open.parquet')
    assert op.index.equals(close.index) and op.columns.equals(close.columns)
    r=close.pct_change(fill_method=None)
    for t in pd.read_csv(p1.SPLITS).drop_duplicates(['symbol','event_ex_date']).itertuples():
        d=pd.Timestamp(t.event_ex_date)
        if t.symbol not in close or d not in close.index:
            continue
        i,j=close.index.get_loc(d),close.columns.get_loc(t.symbol)
        if i and abs(op.iat[i,j]*t.split_ratio/close.iat[i-1,j]-1)<.15:
            r.iat[i,j]=close.iat[i,j]*t.split_ratio/close.iat[i-1,j]-1
    return r.clip(-.20,.20)

def pairwise(x):
    assert x.shape[0]==WINDOW and np.isfinite(x).all()
    def corr(y):
        z=y-y.mean(axis=0)
        norm=np.linalg.norm(z,axis=0)
        assert np.all(norm>1.e-12)
        z=z/norm
        return np.clip(z[:,0]@z[:,1:],-1.,1.)
    return corr(x),corr(np.minimum(x,0))

def prepare():
    p1.read_inputs()
    OUT.mkdir(exist_ok=True,parents=True)
    for root in (p1.OUT,p1.OUT/'supplement'):
        v=json.loads((root/'validated.json').read_text())
        assert all(digest(root/f)==h for f,h in v['hashes'].items())
    spec=dict(script=digest(__file__),profiles=PROFILES,modes=MODES,inputs=digest(p1.OUT/'supplement/inputs.parquet'),
              seats=5,window=WINDOW,clip=.2,min_corr=.50,half_at=.80,group_threshold=.60,group_cap=.30,
              capitals=CAPS,main=MAIN,fees=FEES,splits=digest(p1.SPLITS),pilot=digest(p1.GUIDE),
              objective='Worst DD improved and median cumulative gain retained >=95% vs own base. Also check 30% DD, costs and paired returns.')
    if (OUT/'plan.json').exists():
        assert json.loads((OUT/'plan.json').read_text())==json.loads(json.dumps(spec))
    else:
        atomic_json(OUT/'plan.json',spec)
    r=prices()
    g=pd.read_parquet(p1.OUT/'supplement/inputs.parquet')
    hist=[]
    pairs=[]
    for y in g.itertuples():
        hist=[(j,s) for j,s in hist if y.session-j<10]
        names=list(dict.fromkeys(s for _,s in hist if s!=y.symbol))
        i=r.index.get_loc(y.day)
        assert r.index[i-1]==y.last_price_day<y.day and i>=WINDOW
        if names:
            x=r.iloc[i-WINDOW:i][[y.symbol,*names]].to_numpy()
            a,b=pairwise(x)
            pairs.extend((y.session,y.symbol,s,u,v) for s,u,v in zip(names,a,b))
        hist.append((y.session,y.symbol))
    pd.DataFrame(pairs,columns=['session','candidate','held','corr','down']).to_parquet(
        OUT/'correlations.parquet',index=False)
    print('Potential pairs',len(pairs),flush=True)

def adjust(mode,target,eq,held,marks,corr,j,s):
    if mode=='base' or not held:
        return target,0.,0.
    rs=[corr[j,s,h][int(mode=='down')] for h in held]
    rho=max(rs)
    if mode=='group':
        weight=sum(held[h]['qty']*marks[h] for h,c in zip(held,rs) if c>=.60)/eq
        return min(target,max(0.,.30-weight)),rho,weight
    assert mode in ('linear','down')
    factor=1-.5*min(1.,max(0.,(rho-.50)/.30))
    return target*factor,rho,0.

# Follower-only specialization of the immutable capital-stability simulator.
# P2 is applied after known opening exits, before the cash and whole-share constraints.
def simulate(m,profile,k,mode,guide,corr,FEE,save):
    cap=5
    reductions=blocked=0
    changes=[]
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
        before=len(buys)
        for s in eligible:
            if len(held)>=cap:break
            p=prices[s]
            eq=equity()
            buying_power=cash+unpaid+(eq if eq>=2000 else 0.)
            limit=min(eq*.20,cash+unpaid,buying_power/1.0025)
            target=guide[j][s]
            revised,rho,weight=adjust(mode,target,eq,held,marks,corr,j,s)
            assert 0<=revised<=target
            if revised<target-1.e-12:
                reductions+=1
                blocked+=int(revised==0)
            if save:
                changes.append((day,s,','.join(held),rho,weight,target,revised))
            limit=min(limit,revised*eq)
            minimum=50.
            if limit<minimum:continue
            qty=floor(limit/p)
            value=qty*p
            if value+1.e-9<minimum:continue
            assert value<=limit+1e-8 and value<=eq*.20+1e-8 and value>=50-1.e-8
            marks[s]=float(data[s][1][0,0])
            # Mirror WinnerCampaignRuntime reconciliation before tick rounding.
            held[s]=dict(qty=qty,price=p,day=j,time=stamp,stop=round((value/qty)*.95,2),div=0.)
            fallbacks+=data[s][0]
            count.record(s,day,'buy')
            buys.append((stamp,s,qty,p))
            cash-=value*(1+FEE)
            fees+=value*FEE
        misses+=len(order)-(len(buys)-before)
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
    info=dict(case="T3",initial=k,rule=profile+'_'+mode,final=nav,return_pct=100*(nav/k-1),
        dd_pct=dd(curve.equity),close_dd_pct=dd(d.equity),n=len(tr),win_pct=100*(tr.pnl>0).mean(),
        exposure_pct=100*(curve.gross/curve.equity).mean(),fees=fees,interest=interest,
        fallback=fallbacks,open_end=len(held),stops=(tr.exit_reason!='HORIZON_OPEN').sum())
    info.update(profile=profile,misses=misses,buys=len(bu),stress_pct=100*(
        d.set_index('date').equity.loc[pd.Timestamp('2025-04-08').date()]/
        d.set_index('date').equity.loc[pd.Timestamp('2024-11-26').date()]-1))
    info.update(mode=mode,reductions=reductions,blocked=blocked)
    return info,tr,bu,curve,d,changes

def worker(task):
    profile,mode=task
    m=st.market()
    corr={(j,s,h):(c,d) for j,s,h,c,d in pd.read_parquet(OUT/'correlations.parquet').itertuples(index=False,name=None)}
    root=p1.OUT if profile=='T3' else p1.OUT/'supplement'
    guide=[{} for _ in m.days]
    g=pd.read_parquet(p1.OUT/'supplement/inputs.parquet')
    for j,s,w,q,day in zip(g.session,g.symbol,g.weight,g[PROFILES[profile]],g.day):
        assert m.days[j][0]==day.date()
        guide[j][s]=w*q
    archive=pd.read_csv(root/(PROFILES[profile]+'.csv')).set_index(['initial','fee_bp'])
    rows=[]
    years=[]
    seats={}
    label=profile+'_'+mode
    for bp in FEES:
        for k in CAPS:
            save=bp==8 and k in st.CENTERS
            v,tr,bu,curve,daily,changes=simulate(m,profile,k,mode,guide,corr,bp/10000,save)
            assert len(bu)+v['misses']==1066 and bu.quantity.mod(1).eq(0).all() and daily.held.max()<=5
            lows=stress.audit(m,bu,tr,daily,curve,k)
            assert abs(v['dd_pct']-lows['observed'])<1.e-7
            if mode=='base':
                old=archive.loc[k,bp]
                for name in ('final','observed','bar_low','day_low','win_pct','exposure_pct','misses'):
                    assert abs(old[name]-(lows[name] if name in lows else v[name]))<1.e-6, (label,k,bp,name)
                if save:
                    for key,x in [('trades',tr),('buys',bu),('curve',curve),('daily',daily)]:
                        pd.testing.assert_frame_equal(x,pd.read_parquet(root/PROFILES[profile]/str(k)/(key+'.parquet')),rtol=0,atol=1.e-7)
            eq=curve.equity
            bottom=(eq/np.maximum(k,eq.cummax())-1).idxmin()
            v.update(fee_bp=bp,**lows,pass30=v['dd_pct']>-30,
                    stress30=lows['day_low']>-30,main=k in MAIN,trough=curve.timestamp[bottom].date())
            rows.append(v)
            if bp==8:
                seats[k]=set(zip(bu.time,bu.symbol))
                start=k
                for y,frame in curve.groupby(curve.timestamp.dt.year):
                    end=frame.equity.iloc[-1]
                    years.append(dict(rule=label,initial=k,year=y,return_pct=100*(end/start-1),
                        dd_pct=100*(frame.equity/np.maximum(start,frame.equity.cummax())-1).min()))
                    start=end
                assert abs(start-v['final'])<1.e-6
            if save:
                dest=OUT/label/str(k)
                dest.mkdir(exist_ok=True,parents=True)
                for name,frame in [('trades',tr),('buys',bu),('daily',daily),('curve',curve)]:
                    frame.to_parquet(dest/(name+'.parquet'),index=False)
                pd.DataFrame(changes,columns=['day','symbol','held','max_corr','linked_weight','before','after']).to_csv(
                    dest/'decisions.csv',index=False)
                if k==4000:print(label,k,round(v['return_pct'],2),round(v['dd_pct'],2),v['reductions'],flush=True)
    pairs=[]
    for c in st.CENTERS:
        for k in st.grid(c)[1:]:
            pairs.append(dict(rule=label,center=c,initial=k,overlap=100*len(seats[c]&seats[k])/len(seats[c]|seats[k])))
    pd.DataFrame(rows).to_csv(OUT/(label+'.csv'),index=False)
    print('Completed',label,flush=True)
    return rows,years,pairs

def run():
    prepare()
    with ProcessPoolExecutor(max_workers=4) as pool:
        parts=list(pool.map(worker,RULES))
    r,a,p=[pd.DataFrame([el for part in parts for el in part[j]]) for j in range(3)]
    assert len(r)==len(RULES)*147 and not r.duplicated(['rule','initial','fee_bp']).any()
    assert len(a)==len(RULES)*49*6 and len(p)==len(RULES)*40
    base=r[r.main&(r.fee_bp==8)]
    rates=base.set_index(['rule','initial']).return_pct
    p['gap']=[abs(rates[t.rule,t.center]-rates[t.rule,t.initial]) for t in p.itertuples()]
    s=p1.ref.summary(base).join(p.groupby('rule').agg(gap=('gap','median'),overlap=('overlap','median')))
    check=r.groupby(['rule','fee_bp']).agg(ret=('return_pct','median'),dd=('dd_pct','min'),
          passed=('pass30','sum'),low=('day_low','min'),stress_pass=('stress30','sum'))
    paired=[]
    for prof,mode in RULES:
        b=base[base.rule==prof+'_base'].set_index('initial')
        z=base[base.rule==prof+'_'+mode].set_index('initial')
        better=z.dd_pct>b.dd_pct
        gains=z.return_pct>b.return_pct
        assert len(b)==len(z)==45
        paired.append(dict(rule=prof+'_'+mode,retained=100*z.return_pct.median()/b.return_pct.median(),
             med_delta=(z.return_pct-b.return_pct).median(),dd_delta=(z.dd_pct-b.dd_pct).median(),
             better_dd=better.sum(),better_both=(better&gains).sum(),changes=z.reductions.median(),
             blocked=z.blocked.median()))
    for name,frame in [('results',r),('annual',a),('pairs',p),('comparison',s.reset_index()),
                       ('stress',check.reset_index()),('paired',pd.DataFrame(paired))]:
        frame.to_csv(OUT/(name+'.csv'),index=False)
    atomic_json(OUT/'validated.json',dict(status='PASS',runs=len(r),controls=2*147,
        hashes={f.name:digest(f) for f in [OUT/'plan.json',OUT/'correlations.parquet',*OUT.glob('*.csv')]}))
    print(s.round(2).to_string())
    print(check.xs(18,level=1).round(2).to_string())
if __name__=='__main__':
    run()

