"""Paired risk diagnostics on P4 replays. No fitting or trading calls."""
from scripts.research.us_p4_budget_20261213_inputs import OUT,CASES,CAPITALS,p3,digest,atomic_json,Path,np,pd,signals
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter,FuncFormatter
from itertools import groupby

def risk(nav):
    dd=nav/np.maximum.accumulate(nav)-1
    w=np.lib.stride_tricks.sliding_window_view(nav,64)
    loss=(w/np.maximum.accumulate(w,axis=1)-1).min(axis=1)
    assert len(loss)==1381
    days=max([0]+[len(list(v)) for flag,v in groupby(dd<0) if flag])
    return dict(bad63_pct=np.sort(loss)[:70].mean()*100,underwater=days,
        vol_pct=(nav[1:]/nav[:-1]-1).std(ddof=1)*np.sqrt(252)*100)

def verify():
    receipt=p3.read(OUT/'reproduction.json')
    assert receipt['status']=='PASS' and len(receipt['controls'])==14
    for f,h in receipt['hashes'].items():assert digest(f)==h
    a=p3.PRICES.parent.parent/'cases/Q051_TOP10/result'
    b=OUT/'4000/C/base'
    pd.testing.assert_frame_equal(pd.read_parquet(a/'equity-5m.parquet')[['timestamp','gross','equity']].reset_index(drop=True),
        pd.read_parquet(b/'curve.parquet')[['timestamp','gross','equity']],rtol=0,atol=1e-7)
    t=pd.read_csv(b/'trades.csv')
    clean=lambda x:x.sort_values(['entry_date','symbol']).reset_index(drop=True)
    pd.testing.assert_frame_equal(clean(t),clean(pd.read_csv(a/'trades.csv')[t.columns]),check_dtype=False,rtol=0,atol=1e-7)
    # Verify the full history and sector eligibility of both universes.
    slate=pd.concat([signals('C'),signals('B')],ignore_index=True)
    for k in ('open','close','low','high','volume'):
        p=pd.read_parquet(p3.PRICES.parent/(k+'.parquet'))
        i=p.index.get_indexer(slate.trade_date)
        j=p.columns.get_indexer(slate.symbol)
        assert i.min()>=60 and j.min()>=0
        z=p.to_numpy()[i[:,None]-np.arange(61),j[:,None]]
        assert (np.isfinite(z)&(z>0)).all()
    assert not pd.read_parquet(p3.PRICES.parent/'sectors.parquet').set_index('symbol').sector.reindex(slate.symbol).fillna('unknown').str.lower().eq('unknown').any()

def report():
    verify()
    x=pd.read_csv(OUT/'results.csv')
    assert len(x)==50 and not x.duplicated(['initial','rule','case']).any()
    extra=[];years=[];curves={};matched=[]
    for r in x.itertuples():
        path=OUT/str(r.initial)/r.case/r.rule
        d=pd.read_csv(path/'daily.csv',parse_dates=['date']).set_index('date')
        nav=np.r_[r.initial,d.equity.values]
        assert len(nav)==1444 and (nav>0).all() and np.isclose(nav[-1],r.final)
        assert d.held.max()<=20 and d.held.min()>=0
        buys=pd.read_csv(path/'buys.csv')
        assert (buys.quantity*buys.price>=50-1e-9).all() and (buys.quantity%1==0).all()
        audit=pd.read_csv(path/'sizing.csv')
        assert audit.final.le(audit.native).all() and audit.final.gt(0).sum()==len(buys)
        if r.rule=='common':assert audit.target.isin([.25,.20]).all()
        extra.append(dict(**risk(nav),blocked=int(audit.final.eq(0).sum()),
            reduced=int((audit.final.gt(0)&audit.final.lt(audit.native)).sum()),
            end_underwater=100*(nav[-1]/nav.max()-1)))
        prev=r.initial
        for year,g in d.groupby(d.index.year):
            z=np.r_[prev,g.equity.values]
            years.append((r.case,r.initial,r.rule,year,100*(z[-1]/prev-1),100*(z/np.maximum.accumulate(z)-1).min()))
            prev=z[-1]
        if r.initial==4000:curves[r.case,r.rule]=d.equity
        if r.rule=='common':
            a=pd.read_csv(path.parent/'base'/'buys.csv')
            b=buys.merge(a,on=['time','symbol'],validate='one_to_one',suffixes=['','_base'])
            matched.append([r.case,r.initial,len(a),len(buys),len(b),len(a)-len(b),len(buys)-len(b)])
    pd.DataFrame(matched,columns=['case','initial','base_buys','budget_buys','same','base_only','budget_only']).to_csv(OUT/'overlap.csv',index=False)
    pd.DataFrame(years,columns=['case','initial','rule','year','return_pct','dd_close_pct']).to_csv(OUT/'annual.csv',index=False)
    tab=pd.concat([x,pd.DataFrame(extra)],axis=1)
    tab.to_csv(OUT/'comparison.csv',index=False)
    common=tab[tab.rule=='common']
    med=common.groupby('case')[['return_pct','dd_pct','bad63_pct','underwater','vol_pct','exposure_pct','win_pct']].median()
    print(tab[tab.initial==4000][['case','rule','return_pct','dd_pct','bad63_pct','underwater','vol_pct','blocked','reduced']].round(2).to_string(index=False))
    print(med.round(2))
    print(matched[:5])
    med.to_csv(OUT/'medians.csv')
    fig,ax=plt.subplots(2,2,figsize=(13.2,8.0),sharex='col')
    fig.subplots_adjust(left=.085,right=.97,bottom=.12,top=.79,wspace=.20,hspace=.23)
    colors=['#086782','#9f709c','#a55b26','#5e7298','#0a905d']
    names=['C sur Q051','B','B2','T0','T3']
    for case,color,label in zip(CASES,colors,names):
        z=curves[case,'common']
        opts=dict(color=color,label=label,lw=2.1 if case=='C' else 1.3)
        ax[0,0].plot(z.index,z,**opts)
        ax[1,0].plot(z.index,100*(z/np.maximum(4000,z.cummax())-1),**opts)
        g=common[common.case==case].sort_values('initial')
        for r,col in enumerate(('return_pct','dd_pct')):
            ax[r,1].plot(g.initial,g[col],marker='o',**opts)
    ax[1,1].set_xticks(CAPITALS,[f'{k//1000} 000 $' for k in CAPITALS])
    for a,title in zip(ax.flat,['Capital à la clôture pour 4 000 $ au départ','Rendement cumulé par capital initial','Baisse depuis le sommet aux clôtures','DD maximal intraday par capital initial']):
        a.set_title(title,fontsize=12,weight='bold',loc='left',pad=10)
        a.grid(axis='y',color='#dfe6ee');a.spines[:].set_visible(False);a.tick_params(length=0,pad=6)
        a.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    ax[0,0].yaxis.set_major_formatter(FuncFormatter(lambda n,_:f'{n/1000:g} k$'))
    ax[0,0].set_xlim(z.index[0]-pd.Timedelta(days=5),z.index[-1]+pd.Timedelta(days=10))
    fig.legend(*ax[0,0].get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.063,.915),ncol=5,frameon=False,fontsize=11)
    fig.suptitle('Cinq stratégies avec le même budget de volatilité de 25 % ou 20 %',x=.07,y=.964,ha='left',fontsize=18,weight='bold',color='#12324b')
    fig.text(.07,.035,'4 janvier 2021 – 1er octobre 2026   •   Actions entières et frais inclus   •   La cible limite les achats. La volatilité réalisée peut la dépasser.',color='#435b75')
    fig.savefig(OUT/'comparison.png',dpi=122)
    plt.close(fig)
    atomic_json(OUT/'validation.json',dict(status='PASS',controls=15,simulations=50,hashes={str(f):digest(f) for f in [Path(__file__),OUT/'comparison.csv',OUT/'overlap.csv',OUT/'annual.csv',OUT/'medians.csv',OUT/'comparison.png']}))

if __name__=='__main__':report()
