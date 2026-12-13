"""Descriptive diagnostics for the frozen pilot. Never feeds decisions back to the replay."""
from scripts.research.us_t3_p3_confidence_20261213 import OUT, RULES, SCORES, json, np, pd, st, digest
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter

def outcomes():
    g=pd.read_parquet(OUT/'inputs.parquet')
    m=st.market()
    tr=st.simulate(m,'T3',100000,'pilot5')[1]
    tr['day']=tr.entry_date.dt.tz_localize(None).dt.normalize()
    tr['net_pct']=tr.pnl/tr.entry_price/tr.quantity*100
    tr['stop']=tr.exit_reason!='HORIZON_OPEN'
    tr['win']=tr.pnl>0
    a=g.merge(tr,on=['symbol','day'],how='inner',validate='one_to_one')
    assert len(a)==1061
    a=a[~a.warmup & a.ev.notna()]
    records=[]
    for key in SCORES:
        for name,part in [('lower',a[a['pct_'+key]<.5]),('upper',a[a['pct_'+key]>=.5])]:
            records.append(dict(metric=key,half=name,n=len(part),net=part.net_pct.mean(),
                         win=100*part.win.mean(),stop=100*part.stop.mean()))
    result=pd.DataFrame(records)
    result.to_csv(OUT/'signal_diagnostic.csv',index=False)
    print(result.round(3).to_string(index=False))

def uncertainty():
    def log_returns(rule):
        series=pd.read_parquet(OUT/rule/'4000/daily.parquet').set_index('date').equity
        assert len(series)==1443 and series.index.is_monotonic_increasing
        return np.log(series/series.shift(1,fill_value=4000))
    n=1443
    rng=np.random.default_rng(20261213)
    starts=rng.integers(0,n,size=(5000,(n+21)//22))
    idx=((starts[:,:,None]+np.arange(22))%n).reshape(5000,-1)[:,:n]
    rows=[]
    for rule in RULES[3:]:
        control='fixed85' if rule.startswith('T3') else 'low20_85'
        x=log_returns(rule)-log_returns(control)
        assert np.isfinite(x).all()
        relative=x.to_numpy()[idx].mean(axis=1)
        low,high=100*np.expm1(np.quantile(relative,[.025,.975])*252)
        rows.append(dict(rule=rule,control=control,relative=100*np.expm1(x.mean()*252),low=low,high=high,
                    positive_years=int((x.groupby(pd.DatetimeIndex(x.index).year).sum()>0).sum())))
    df=pd.DataFrame(rows)
    df.to_csv(OUT/'uncertainty.csv',index=False)
    print(df.round(2).to_string(index=False))

def chart():
    fig,axes=plt.subplots(2,2,figsize=(13,7.8),sharex=True,sharey='row',gridspec_kw={'height_ratios':[1.45,1]})
    fig.subplots_adjust(left=.085,right=.97,bottom=.12,top=.785,hspace=.18,wspace=.07)
    fig.text(.047,.941,"P3   |   Taille des achats selon les scores des modèles",fontsize=19,weight='bold',color='#142f4b')
    fig.text(.047,.89,"4 000 $ au départ    •    Du 4 janvier 2021 au 1ᵉʳ octobre 2026    •    Frais de 0,08 % à l’achat et à la vente",fontsize=11,color='#405875')
    for col,(profile,title,base) in enumerate([('T3','T3 face au témoin à taille fixe de 85 %','fixed85'),
                                             ('P1A','P1-A face à sa version non modifiée','low20_85')]):
        ax,bx=axes[:,col]
        ax.set_title(title,fontsize=12,weight='bold',color='#153750',pad=8)
        bx.axhline(-30,ls='--',color='#bc3344',lw=1.3)
        for mode,txt,color in [('base','Témoin','#182b54'),('combined','Trois indicateurs','#d17b08'),
              ('ev','Espérance nette','#078b6b'),('long','Score LONG','#8959be'),('auc','AUC','#6697b1')]:
            label=base if mode=='base' else profile+'_'+mode
            path=OUT/label/'4000'
            df=pd.read_parquet(path/'daily.parquet')
            c=pd.read_parquet(path/'curve.parquet')
            dd=(100*(c.equity/np.maximum(4000,c.equity.cummax())-1)).groupby(c.timestamp.dt.date).min()
            assert list(dd.index)==list(df.date)
            z=4 if mode=='base' else 2
            ax.plot(df.date,df.equity,label=txt,color=color,lw=1.6 if mode=='base' else 1.1,zorder=z)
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
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.52,.865),frameon=False,ncol=5,fontsize=10)
    fig.text(.046,.034,'Chaque point du bas indique le pire recul observé dans la séance depuis un sommet. Seuil de −30 % en rouge. Couverture à 5 minutes partielle.',color='#405875',fontsize=10)
    fig.savefig(OUT/'comparison.png',dpi=110)
    plt.close(fig)

if __name__=='__main__':
    v=json.loads((OUT/'validated.json').read_text())
    assert v['status']=='PASS' and all(digest(OUT/f)==h for f,h in v['hashes'].items())
    outcomes()
    uncertainty()
    chart()

