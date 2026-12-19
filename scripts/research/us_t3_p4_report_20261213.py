"""Audit paired 5-minute entries and exits and construct P4 comparisons."""
from scripts.research import us_t3_p4_paired_20261213 as pair
from scripts.research.us_t3_p4_execution_20261213 import (inputs,OUT,pd,np,STEP,FEE,PROFILES,CASES,json,digest,atomic_json)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter

def evaluate():
    v=json.loads((OUT/'validated.json').read_text())
    assert all(digest(OUT/f)==h for f,h in v['hashes'].items())
    assert json.loads((OUT/'matched_validation.json').read_text())['records']==digest(OUT/'matched_execution.csv')
    r=pd.concat([pd.read_csv(OUT/f) for f in ('results.csv','matched_execution.csv')],ignore_index=True)
    assert len(r)==3330 and not r.duplicated(['profile','initial','case','random_id']).any()
    a=r[(r.initial==4000)&(r.random_id==-1)]
    a.to_csv(OUT/'account4000.csv',index=False)
    years=[]
    for row in a.itertuples():
        d=pd.read_parquet(OUT/row.profile/row.case/'4000/daily.parquet')
        start=4000
        for year,x in d.groupby(pd.DatetimeIndex(d.date).year):
            end=x.equity.iloc[-1]
            years.append(dict(profile=row.profile,case=row.case,year=year,return_pct=100*(end/start-1)))
            start=end
        assert abs(start-row.final)<1.e-6
    pd.DataFrame(years).to_csv(OUT/'annual4000.csv',index=False)
    compared=[]
    for profile in PROFILES:
        for base,new in [('paired','C'),('paired','D'),('strict0','strict15'),('cost0','D_cost'),('F0','F')]:
            random=new=='F'
            b=r[(r.profile==profile)&r.case.isin([base,new])]
            if random:b=b[b.initial==4000]
            key='random_id' if random else 'initial'
            left=b[b.case==base].set_index(key)
            right=b[b.case==new].set_index(key)
            assert len(left)==len(right)==(100 if random else 45)
            dr=right.return_pct-left.return_pct
            dd=right.dd_pct-left.dd_pct
            compared.append(dict(profile=profile,baseline=base,case=new,n=len(dr),gain=dr.median(),
                dd_change=dd.median(),more=(dr>0).sum(),safer=(dd>0).sum(),both=((dr>0)&(dd>0)).sum()))
    comp=pd.DataFrame(compared)
    print(comp.round(2).to_string(index=False))
    comp.to_csv(OUT/'contrasts.csv',index=False)
    random=r[(r.random_id>=0)&(r.initial==4000)]
    random.groupby(['profile','case']).agg(median=('return_pct','median'),low=('return_pct',lambda a:a.quantile(.05)),
        high=('return_pct',lambda a:a.quantile(.95)),dd=('dd_pct','median'),passed=('dd_pct',lambda a:(a>-30).sum()),
        skipped=('skipped','mean')).to_csv(OUT/'uncertainty4000.csv')
    return a

def indiv():
    m,books,scopes,first=inputs()
    records=[]
    times={day:j for j,(day,*_) in enumerate(m.days)}
    for j,g in enumerate(books['P1A']):
        for s,(_,ix) in g.items():
            if ix not in scopes['common']:continue
            day,_,ts,_,data,_,_,_,prices,_=m.days[j]
            x0=first.get((j,s),data[s][1])
            for lag in (0,1,3):
                for bp in (0,10):
                    slip=bp/10000
                    price=float(x0[lag,0]) if lag else prices[s]
                    value=price*(1+slip)
                    record=dict(day=day,symbol=s,lag=lag,bp=bp,entry=value,entry_ts=ts+lag*STEP,
                        full=ix in scopes['full'],available=j+10<len(m.days))
                    # Per-share shadow trade. Ignore portfolio capacity, use round-to-cent stop.
                    stop=round(value*.95,2)
                    dividend=0.
                    for k in range(j,min(j+11,len(m.days))):
                        _,_,stamp,_,data,*rest=m.days[k]
                        if k>j:
                            dividend+=sum(t.amount_per_share for t in rest[-1] if t.symbol==s)
                        x=x0 if k==j else data[s][1]
                        start=lag if k==j else 0
                        hits=np.flatnonzero(x[start:,1]<=stop)
                        if k==j+10:
                            out=x[0,0]
                            stamp_out=stamp
                        elif len(hits):
                            bar=start+int(hits[0])
                            is_gap=x[bar,0]<=stop
                            out=x[bar,0] if is_gap else stop
                            stamp_out=stamp+(bar+int(not is_gap))*STEP
                        else:continue
                        fill=out*(1-slip)
                        net=(fill*(1-FEE)+dividend-value*(1+FEE))/value*100
                        record.update(exit=fill,exit_ts=stamp_out,net=net,hit=k<j+10,win=net>0)
                        break
                    records.append(record)
    df=pd.DataFrame(records)
    assert len(df)==948*6
    df.to_csv(OUT/'unit_trades.csv',index=False)
    # Check every P1-A trade time and execution against a standalone reconstruction.
    for case in ('paired','C','D','cost0','cost5','D_cost'):
        folder=OUT/'P1A'/case/'4000'
        tr=pd.read_parquet(folder/'trades.parquet')
        bu=pd.read_parquet(folder/'buys.parquet')
        _,lag,bp,_={**CASES,**pair.ADDITIONS}[case]
        u=df[(df.lag==lag)&(df.bp==bp)]
        y=bu.merge(u,left_on=['time','symbol'],right_on=['entry_ts','symbol'],validate='one_to_one')
        assert len(y)==len(bu)
        np.testing.assert_allclose(y.price,y.entry,atol=1.e-10,rtol=0)
        z=tr.merge(u,left_on=['entry_date','symbol'],right_on=['entry_ts','symbol'],validate='one_to_one')
        assert len(z)==len(tr) and (z.exit_date>=z.entry_date).all()
        # Some exact half-cent stops round differently after actual quantity reconciliation.
        bad=z[(z.exit_date!=z.exit_ts)|((z.exit_price-z.exit).abs()>1.e-7)]
        for t in bad.itertuples():
            actual_stop=round(t.quantity*t.entry/t.quantity*.95,2)
            assert round(t.entry*.95,2)!=actual_stop
            assert abs(actual_stop*(1-bp/10000)-t.exit_price)<1.e-7 and t.exit_date==t.exit_ts
        print(case,'buys',len(y),'checked exits',len(z),'half-cent',len(bad))
    f=df[df.available].copy()
    assert f.net.notna().all()
    f['win']=(f.net>0).astype(int)
    f['hit']=f.hit.astype(int)
    agg=f.groupby(['bp','lag']).agg(n=('net','size'),mean=('net','mean'),win=('win','mean'),stop=('hit','mean'))
    agg.to_csv(OUT/'unit_summary.csv')
    print(agg.round(4).to_string())
    intervals=[]
    for bp in (0,10):
        d=f[f.bp==bp].pivot(index=['day','symbol'],columns='lag',values='net')
        gap=d[3]-d[0]
        per_session=gap.groupby(level=0).agg(['sum','size']).reindex(list(times),fill_value=0)
        rng=np.random.default_rng(20261213)
        n=len(per_session)
        blocks=rng.integers(0,n,(3000,(n+21)//22))
        sample=((blocks[:,:,None]+np.arange(22))%n).reshape(len(blocks),-1)[:,:n]
        total=per_session['sum'].to_numpy()[sample].sum(axis=1)
        count=per_session['size'].to_numpy()[sample].sum(axis=1)
        low,high=np.quantile(total/count,[.025,.975])
        intervals.append(dict(bp=bp,delta=gap.mean(),low=low,high=high))
    pd.DataFrame(intervals).to_csv(OUT/'intervals.csv',index=False)
    print(intervals)

def chart(a):
    fig,axes=plt.subplots(2,2,figsize=(13,7.8),sharex=True,sharey='row',gridspec_kw={'height_ratios':[1.45,1]})
    fig.subplots_adjust(left=.085,right=.97,bottom=.12,top=.785,hspace=.18,wspace=.07)
    fig.text(.047,.941,"P4   |   À quelle heure entrer sur les signaux du pilote ?",fontsize=19,weight='bold',color='#142f4b')
    fig.text(.047,.89,"4 000 $ au départ    •    4 janvier 2021 – 1ᵉʳ octobre 2026    •    948 signaux communs    •    Frais 0,08 % et glissement 0,10 % par côté",fontsize=10.6,color='#405875')
    for col,(profile,title) in enumerate([('P1A','P1-A   ·   Recul intraday'),('P1B','P1-B   ·   Trois risques')]):
        ax,bx=axes[:,col]
        ax.set_title(title,fontsize=12,weight='bold',color='#153750',pad=8)
        bx.axhline(-30,ls='--',color='#bc3344',lw=1.3)
        for label,txt,color in [('cost0','9 h 30   ·   Ouverture','#182b54'),('cost5','9 h 35   ·   +5 minutes','#d17b08'),
              ('D_cost','9 h 45   ·   +15 minutes','#078b6b')]:
            path=OUT/profile/label/'4000'
            df=pd.read_parquet(path/'daily.parquet')
            c=pd.read_parquet(path/'curve.parquet')
            dd=(100*(c.equity/np.maximum(4000,c.equity.cummax())-1)).groupby(c.timestamp.dt.date).min()
            assert list(dd.index)==list(df.date)
            row=a[(a.profile==profile)&(a.case==label)].iloc[0]
            assert abs(dd.min()-row.dd_pct)<1.e-6 and abs(df.equity.iloc[-1]-row.final)<1.e-6
            ax.plot(df.date,df.equity,label=txt,color=color,lw=1.45)
            bx.plot(dd.index,dd,color=color,lw=1.22)
        for panel,u in ((ax,'$'),(bx,'%')):
            panel.grid(color='#e2e8ee')
            panel.margins(x=.01)
            panel.spines[:].set_visible(False)
            panel.tick_params(length=0,pad=6,colors='#405775')
            panel.yaxis.set_major_formatter(FuncFormatter(lambda x,pos,unit=u:f'{x:,.0f} {unit}'.replace(',',' ')))
        bx.xaxis.set_major_locator(mdates.YearLocator())
        bx.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    axes[0,0].set_ylabel('Capital à la clôture',color='#405875')
    axes[1,0].set_ylabel('Drawdown en séance',color='#405875')
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.52,.865),frameon=False,ncol=3,fontsize=10)
    fig.text(.046,.034,'Heure de New York. La ligne rouge marque −30 %. Couverture à 5 minutes partielle. Aucun achat manqué aléatoire sur ces courbes.',color='#405875',fontsize=10)
    fig.savefig(OUT/'comparison.png',dpi=110)
    plt.close(fig)

if __name__=='__main__':
    a=evaluate()
    indiv()
    chart(a)


