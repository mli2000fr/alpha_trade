"""Paired comparisons and historical drawdown chart for the P1 study."""
from scripts.research.us_t3_p1_risk_20261213 import OUT, pd, np, digest, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter

def report():
    roots=[OUT,OUT/'supplement']
    for path in roots:
        v=json.loads((path/'validated.json').read_text())
        assert v['status']=='PASS' and all(digest(path/f)==h for f,h in v['hashes'].items())
    def data(name):
        return pd.concat([pd.read_csv(x/(name+'.csv')) for x in roots],ignore_index=True)
    r=data('results')
    assert not r.duplicated(['rule','fee_bp','initial']).any() and len(r)==2352
    annual=data('annual')
    product=annual.assign(f=1+annual.return_pct/100).groupby(['rule','initial']).f.prod()
    target=r[r.fee_bp==8].set_index(['rule','initial']).sort_index()
    np.testing.assert_allclose(product,target.final/target.index.get_level_values(1),rtol=0,atol=1.e-6)
    main=r[r.main & (r.fee_bp==8)]
    details=[]
    for rule in main.rule.unique():
        if rule.startswith('fixed') or rule=='reference':
            continue
        base='fixed625' if rule=='levels' else 'fixed'+(rule[-2:] if rule.endswith(('80','85')) else '75')
        x=main[main.rule==rule].set_index('initial')
        y=main[main.rule==base].set_index('initial')
        more=x.return_pct>y.return_pct
        safer=x.dd_pct>y.dd_pct
        details.append(dict(rule=rule,base=base,n=len(x),more=more.sum(),safer=safer.sum(),
            both=(more&safer).sum(),median_return_gap=(x.return_pct-y.return_pct).median(),
            median_dd_gap=(x.dd_pct-y.dd_pct).median()))
    pd.DataFrame(details).to_csv(OUT/'paired_controls.csv',index=False)
    data('comparison').merge(data('stress').query('fee_bp==18'),on='rule',suffixes=('','_18')).to_csv(
        OUT/'overview.csv',index=False)
    fig,(ax,bx)=plt.subplots(2,1,figsize=(12,7.3),sharex=True,gridspec_kw={'height_ratios':[1.4,1]})
    fig.subplots_adjust(left=.095,right=.965,top=.79,bottom=.128,hspace=.22)
    fig.text(.055,.939,"P1   |   Adapter la taille de chaque achat au risque du titre",fontsize=19,weight='bold',color='#142f4b')
    fig.text(.056,.889,"Pilote T3    •    4 000 $ au départ    •    4 janvier 2021 – 1ᵉʳ octobre 2026    •    Frais de 0,08 % par côté",fontsize=11,color='#405875')
    bx.axhline(-30,ls='--',color='#b52c45',lw=1.5)
    for rule,label,color in [('reference','Référence','#47576c'),('fixed85','Fixe 85 %','#cb6505'),
                             ('low20_85','Recul intraday','#006dba'),('blend75','Trois risques','#00836e')]:
        root=next(x for x in roots if (x/rule).exists())
        f=root/rule/'4000'
        d=pd.read_parquet(f/'daily.parquet')
        c=pd.read_parquet(f/'curve.parquet')
        dd=(100*(c.equity/np.maximum(4000,c.equity.cummax())-1)).groupby(c.timestamp.dt.date).min()
        assert list(dd.index)==list(d.date)
        assert abs(dd.min()-target.at[(rule,4000),'dd_pct'])<1.e-6
        legend=f"{label}   {100*(d.equity.iloc[-1]/4000-1):+.1f} %".replace('.',',')
        ax.plot(d.date,d.equity,color=color,lw=1.4,label=legend)
        bx.plot(dd.index,dd,color=color,lw=1.3)
    for axis,title,unit in [(ax,'Capital à la clôture','$'),(bx,'Plus fort drawdown observé chaque séance','%')]:
        axis.set_title(title,loc='left',pad=7,fontsize=11,weight='bold',color='#153750')
        axis.grid(color='#e4e9ef')
        axis.margins(x=.005)
        axis.tick_params(length=0,pad=7,colors='#405775')
        axis.spines[:].set_visible(False)
        axis.yaxis.set_major_formatter(FuncFormatter(lambda x,pos,u=unit:f'{x:,.0f} {u}'.replace(',',' ')))
    bx.xaxis.set_major_locator(mdates.YearLocator())
    bx.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax.legend(loc='lower left',bbox_to_anchor=(-.01,1.10),frameon=False,ncol=4,fontsize=10,columnspacing=1.3)
    fig.text(.056,.038,"La ligne rouge marque −30 %. Le recul intraday est mesuré sur les 20 séances précédant l’achat. Couverture à 5 minutes partielle.",color='#405875',fontsize=10)
    fig.savefig(OUT/'comparison.png',dpi=115)
    plt.close(fig)
if __name__=='__main__':
    report()

