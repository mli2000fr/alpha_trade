"""Report P2, conditioning on identical signals, years and position rules."""
from scripts.research.us_p2_random_ranks_20261213 import (OUT,PLAN,SEED,N,RULES,CAPITALS,p3,folder,replay,
    Path,np,pd,YEARS,METRICS,prepare,simulate,shuffle,check,digest,atomic_json)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter,FuncFormatter
from scipy.stats import binomtest

def crosscheck(t,paths):
    # Verify a tail and a central draw via the independent Python research replay.
    m=replay.Market()
    tape,signs=prepare(m)
    for idx,rule in enumerate(RULES):
        a=t[(t.initial==4000)&(t.rule==rule)].sort_values('return_pct')
        for r in (a.iloc[-1],a.iloc[N//2]):
            order=shuffle(signs,int(r.draw))[idx]
            class Basket:
                def __init__(self):self.days=m.days;self.clock=m.clock;self.j=-1
                def order(self,case,i,syms,*_):
                    self.j+=1
                    return [syms[x] for x in order[self.j,:len(syms)]]
            info,tr,bu,curve,d=replay.simulate(Basket(),'T0',4000,'base')
            check(simulate(tape,order,4000,True),m,tr,bu,curve,d)
            np.testing.assert_allclose(paths[int(r.draw),idx],d.equity,rtol=0,atol=1e-7)
            for key in ('return_pct','dd_pct','win_pct','exposure_pct','fees','interest'):
                assert abs(info[key]-r[key])<1e-7
    return pd.to_datetime([d[0] for d in m.days])

def compare(t,c):
    ranks=[]
    summaries=[]
    for rule,group in t.groupby('rule'):
        for k in [*CAPITALS,0]:
            g=group[group.initial==k] if k else group.groupby('draw')[METRICS+YEARS].median()
            ref=c[c.initial==k].set_index('profile') if k else c.groupby('profile')[METRICS+YEARS].median()
            assert len(g)==N and len(ref)==3
            for metric in ['return_pct','dd_pct','win_pct','exposure_pct','closed',*YEARS]:
                vals=g[metric]
                summaries.append([rule,k,metric,*np.percentile(vals,[0,5,50,95,100])])
                for name,r in ref.iterrows():
                    hits=int((vals>=r[metric]-1e-10).sum())
                    ci=binomtest(hits,N).proportion_ci(method='wilson')
                    ranks.append([rule,k,name,metric,r[metric],hits,hits/N,(hits+1)/(N+1),ci.low,ci.high])
            for name,r in ref.iterrows():
                hits=int(((g.return_pct>=r.return_pct-1e-10)&(g.dd_pct>=r.dd_pct-1e-10)).sum())
                ci=binomtest(hits,N).proportion_ci(method='wilson')
                ranks.append([rule,k,name,'both',np.nan,hits,hits/N,(hits+1)/(N+1),ci.low,ci.high])
    s=pd.DataFrame(summaries,columns=['rule','initial','metric','min','p05','median','p95','max'])
    a=pd.DataFrame(ranks,columns=['rule','initial','profile','metric','observed','count_ge','rate_ge','corrected_rate','mc_low','mc_high'])
    a.to_csv(OUT/'comparison.csv',index=False)
    s.to_csv(OUT/'distributions.csv',index=False)
    print(a[(a.initial==4000)&a.metric.isin(['return_pct','both'])].round(4).to_string(index=False))
    return a

def plot(c,t,dates,paths,a):
    labels=['Tous les candidats mélangés','Seuls les titres à espérance positive mélangés']
    fig,ax=plt.subplots(2,2,figsize=(13.8,8.5),sharey='row')
    fig.subplots_adjust(left=.085,right=.97,bottom=.15,top=.79,wspace=.10,hspace=.43)
    colors={'T0':'#1955a5','T3':'#bb511a','B':'#61717a'}
    for idx,rule in enumerate(RULES):
        top,bot=ax[:,idx]
        low,med,high=np.percentile(paths[:,idx,:],[5,50,95],axis=0)
        top.fill_between(dates,low,high,color='#dfe6ee',label='5ᵉ – 95ᵉ centiles')
        top.plot(dates,med,color='#314155',lw=1.5,ls='--',label='Médiane aléatoire')
        for name in ('B','T0','T3'):
            f=folder(4000,name) if name!='B' else p3.EV/'B'
            z=pd.read_csv(f/'daily.csv',index_col=0)
            assert pd.to_datetime(z.index).equals(dates)
            top.plot(dates,z.equity,color=colors[name],label=name,lw=1.25,alpha=.94)
        top.set_title(labels[idx],loc='left',weight='bold',pad=10,fontsize=12)
        top.set_xlim(dates[0]-pd.Timedelta(days=6),dates[-1]+pd.Timedelta(days=10))
        top.yaxis.set_major_formatter(FuncFormatter(lambda n,_:f'{n/1000:g} k$'))
        for offset,name in enumerate(('T0','T3')):
            z=a[(a.rule==rule)&(a.metric=='return_pct')&(a.profile==name)&(a.initial!=0)].sort_values('initial')
            yy=z.rate_ge.values*100
            bars=bot.bar(np.arange(5)+(.18 if offset else -.18),yy,.35,color=colors[name])
            bot.bar_label(bars,labels=[f'{v:.1f}'.replace('.',',') for v in yy],padding=4,fontsize=10,color=colors[name])
        bot.set_title('Tirages qui atteignent ou dépassent le rendement du profil',weight='bold',loc='left',fontsize=11,pad=10)
        bot.set_xticks(np.arange(5),[f'{k//1000} 000 $' for k in CAPITALS])
        bot.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
        bot.set_ylim(0,80)
        for part in (top,bot):
            part.set_axisbelow(True)
            part.grid(axis='y',color='#dfe6ee');part.spines[:].set_visible(False);part.tick_params(length=0,pad=7)
    ax[0,0].set_ylabel('Capital à la clôture pour 4 000 $ au départ',labelpad=9)
    ax[1,0].set_ylabel('Part des 1 000 tirages',labelpad=9)
    fig.legend(*ax[0,0].get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.058,.926),ncol=5,frameon=False,fontsize=11)
    fig.suptitle('P2    |    L’ordre d’achat apporte-t-il un avantage ?',x=.065,y=.97,ha='left',fontsize=19,weight='bold',color='#12324b')
    fig.text(.065,.057,'4 janvier 2021 – 1er octobre 2026   •   Chaque tirage conserve les mêmes candidats et rejoue les achats, les sorties et les frais.',color='#435b75')
    fig.text(.065,.03,'Une barre basse indique que peu de classements aléatoires atteignent le rendement observé. La bande grise est calculée séparément à chaque date.',color='#435b75',fontsize=9.5)
    fig.savefig(OUT/'comparison.png',dpi=116)
    plt.close(fig)

def main():
    receipt=p3.read(OUT/'verified.json')
    for f,h in receipt['hashes'].items():assert digest(f)==h
    t=pd.read_parquet(OUT/'trials.parquet')
    c=pd.read_csv(OUT/'controls.csv')
    paths=np.load(OUT/'daily4000.npy',allow_pickle=False)
    assert paths.shape==(N,2,1443) and np.isfinite(paths).all()
    assert t.return_pct.notna().all() and t.closed.add(t.ending_positions).eq(t.buys).all()
    np.testing.assert_allclose((1+t[YEARS].to_numpy()/100).prod(axis=1),1+t.return_pct/100,atol=1e-10,rtol=0)
    for i,rule in enumerate(RULES):
        d=t[(t.initial==4000)&(t.rule==rule)].sort_values('draw')
        np.testing.assert_allclose(paths[:,i,-1],d.final)
        assert d.return_pct.nunique()==N
    dates=crosscheck(t,paths)
    a=compare(t,c)
    plot(c,t,dates,paths,a)
    t.to_csv(OUT/'trials.csv',index=False)
    atomic_json(OUT/'validation.json',dict(status='PASS',runs=len(t),controls=len(c),extra_checks=4,
        hashes={str(f):digest(f) for f in [Path(__file__),OUT/'comparison.png',OUT/'comparison.csv',OUT/'distributions.csv',OUT/'trials.csv']}))

if __name__=='__main__':main()
