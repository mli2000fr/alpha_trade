"""Descriptive control only, ex-post scale matched to each P2 median exposure."""
from scripts.research.us_t3_p2_corr_20261213 import (
    p1, OUT, PROFILES, RULES, ProcessPoolExecutor, pd,np,st,json,digest,atomic_json,MAIN,adjust)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter

def linear_control(args):
    profile,rule,q=args
    m=st.market()
    t=pd.read_parquet(p1.OUT/'supplement/inputs.parquet')
    g=[{} for _ in m.days]
    for j,s,w,v in zip(t.session,t.symbol,t.weight,t[PROFILES[profile]]):
        g[j][s]=w*v*q
    return [dict(st.simulate(m,'T3',k,'mirror5',g)[0],rule=rule,multiplier=q) for k in MAIN]

def validate():
    v=json.loads((OUT/'validated.json').read_text())
    assert all(digest(OUT/f)==h for f,h in v['hashes'].items())
    assert st.FEE==.0008
    for mode in ('linear','down','group'):
        assert adjust(mode,.20,100,{}, {},{},0,'a')[0]==.20
        def weight(c,n=1):
            book={s:{'qty':1} for s in range(n)}
            correlations={(0,'x',s):(c,c) for s in book}
            return adjust(mode,.2,100,book,{s:20 for s in book},correlations,0,'x')[0]
        assert weight(-1)==weight(0)==weight(.5)==.20
        assert np.isclose(weight(.8),.1)
        if mode=='group':
            assert weight(.61,2)==0.
        else:
            assert np.isclose(weight(.65),.15)
    r=pd.read_csv(OUT/'results.csv')
    a=pd.read_csv(OUT/'annual.csv')
    comp=pd.read_csv(OUT/'comparison.csv').set_index('rule')
    yearly=a.assign(f=1+a.return_pct/100).groupby(['rule','initial']).f.prod()
    m=r[r.fee_bp==8].set_index(['rule','initial']).sort_index()
    np.testing.assert_allclose(yearly,m.final/m.index.get_level_values(1),rtol=0,atol=1.e-6)
    return comp,m

def compare(comp):
    jobs=[]
    for profile,mode in RULES:
        if mode=='base':
            continue
        name=profile+'_'+mode
        q=comp.at[name,'exposure']/comp.at[profile+'_base','exposure']
        assert 0<q<1
        jobs.append((profile,name,q))
    with ProcessPoolExecutor(max_workers=3) as pool:
        x=pd.DataFrame([v for rows in pool.map(linear_control,jobs) for v in rows])
    assert len(x)==270
    x.to_csv(OUT/'size_only.csv',index=False)
    y=x.groupby('rule').agg(size=('multiplier','first'),control_ret=('return_pct','median'),
        control_dd=('dd_pct','min'),control_ex=('exposure_pct','median')).join(comp[['ret','worst','exposure']])
    y.to_csv(OUT/'size_comparison.csv')
    print(y.round(3).to_string())

def chart(m):
    fig,axes=plt.subplots(2,2,figsize=(13,7.8),sharex=True,sharey='row',gridspec_kw={'height_ratios':[1.45,1]})
    fig.subplots_adjust(left=.08,right=.975,bottom=.12,top=.785,hspace=.18,wspace=.07)
    fig.text(.045,.941,"P2   |   La corrélation entre positions et la taille des achats",fontsize=19,weight='bold',color='#142f4b')
    fig.text(.046,.89,"4 000 $ au départ    •    Du 4 janvier 2021 au 1ᵉʳ octobre 2026    •    Frais de 0,08 % à l’achat et à la vente",fontsize=11,color='#405875')
    for col,(profile,title) in enumerate([('T3','Pilote T3'),('P1A','Pilote T3 avec P1-A')]):
        ax,bx=axes[:,col]
        ax.set_title(title,fontsize=12,weight='bold',color='#153750',pad=8)
        bx.axhline(-30,ls='--',color='#bc3344',lw=1.3)
        for mode,txt,color in [('base','Témoin','#182b54'),('linear','Corrélation classique','#d17b08'),
              ('down','Corrélation des baisses','#078b6b'),('group','Plafond de groupe','#8959be')]:
            label=profile+'_'+mode
            path=OUT/label/'4000'
            df=pd.read_parquet(path/'daily.parquet')
            c=pd.read_parquet(path/'curve.parquet')
            dd=(100*(c.equity/np.maximum(4000,c.equity.cummax())-1)).groupby(c.timestamp.dt.date).min()
            assert list(dd.index)==list(df.date) and abs(dd.min()-m.at[(label,4000),'dd_pct'])<1.e-6
            z=4 if mode=='base' else 2
            ax.plot(df.date,df.equity,label=txt,color=color,lw=1.6 if mode=='base' else 1.15,zorder=z)
            bx.plot(dd.index,dd,color=color,lw=1.2,zorder=z)
        for a,u in ((ax,'$'),(bx,'%')):
            a.grid(color='#e2e8ee')
            a.margins(x=.01)
            a.spines[:].set_visible(False)
            a.tick_params(length=0,pad=6,colors='#405775')
            a.yaxis.set_major_formatter(FuncFormatter(lambda x,pos,unit=u:f'{x:,.0f} {unit}'.replace(',',' ')))
        bx.xaxis.set_major_locator(mdates.YearLocator())
        bx.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    axes[0,0].set_ylabel('Capital à la clôture',color='#405875')
    axes[1,0].set_ylabel('Drawdown en séance',color='#405875')
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.52,.865),frameon=False,ncol=4,fontsize=10)
    fig.text(.046,.034,'Chaque point du bas indique le pire recul observé dans la séance depuis un sommet. Seuil de −30 % en rouge. Couverture à 5 minutes partielle.',color='#405875',fontsize=10)
    fig.savefig(OUT/'comparison.png',dpi=115)
    plt.close(fig)

if __name__=='__main__':
    comp,m=validate()
    chart(m)
    compare(comp)

