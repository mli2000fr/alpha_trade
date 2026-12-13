"""Archive the unscaled research benchmark and plot T3 follower accounts."""
from scripts.research.us_t3_pilot_dd30_20261213 import OUT, REF, pd, np, Path, json, digest, st
import hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter

def archive():
    v=json.loads((OUT/'validated.json').read_text())
    assert all(digest(OUT/f)==h for f,h in v['hashes'].items())
    d=json.loads((OUT/'diagnostics/validation.json').read_text())
    assert digest(OUT/'diagnostics/lows.csv')==d['lows'] and digest(OUT/'validated.json')==d['main']
    ref=json.loads((OUT/'plan.json').read_text())['reference']
    assert digest(REF/'pilot5.csv')==ref['targets']
    t=(REF/'pilot5.csv').read_text(encoding='utf8')
    path=Path(__file__).parent/'references'
    path.mkdir(exist_ok=True)
    ref.update(status='experimental',start='2021-01-04',end='2026-10-01',sessions=1443,buys=1066,
               guide='t3_mirror5_v1.csv', guide_sha256_lf=hashlib.sha256(t.encode()).hexdigest(),
               multiplier=1,entry='open J+1',max_positions=5,commission_per_side=.0008,
               whole_shares=True,stop_loss=.05,exit='open 11',max_weight=.20,minimum_usd=50,
               description='T3, pilote à cinq positions. Aucun ajustement de taille supplémentaire.',
               comparison='doc/backtesting/us_t3_pilot_dd30_20261213.md')
    for ext,txt in [('csv',t),('json',json.dumps(ref,ensure_ascii=False,indent=2)+'\n')]:
        target=path/f't3_mirror5_v1.{ext}'
        if not target.exists():
            with target.open('x',encoding='utf8',newline='') as f:
                f.write(txt)
        assert target.read_text(encoding='utf8')==txt
    z=pd.read_csv(OUT/'diagnostics/lows.csv')
    s=z.groupby(['fee_bp','rule']).agg(median_return=('return_pct','median'),
        worst_dd=('observed','min'),pass30=('observed',lambda x:(x>-30).sum()),
        worst_bar=('bar_low','min'),worst_low=('day_low','min'),
        stress_pass=('day_low',lambda x:(x>-30).sum()))
    s.to_csv(OUT/'diagnostics/summary.csv')

def chart():
    fig,(ax,bx)=plt.subplots(2,1,figsize=(12,7.3),sharex=True,gridspec_kw={'height_ratios':[1.4,1]})
    fig.subplots_adjust(left=.095,right=.965,top=.79,bottom=.128,hspace=.22)
    fig.text(.055,.939,"T3   |   Réduire la taille des achats du pilote",fontsize=20,weight='bold',color='#142f4b')
    fig.text(.056,.889,"4 000 $ au départ    •    4 janvier 2021 – 1ᵉʳ octobre 2026    •    Cinq positions maximum    •    Frais de 0,08 % par côté",fontsize=11,color='#405875')
    bx.axhline(-30,ls='--',color='#b52c45',lw=1.5)
    for rule,label,color in [('reference','Référence','#47576c'),('fixed80','80 %','#be6005'),
                             ('fixed75','75 %','#4566cc'),('fixed70','70 %','#00836e')]:
        f=OUT/rule/'4000'
        d=pd.read_parquet(f/'daily.parquet')
        c=pd.read_parquet(f/'curve.parquet')
        dd=(100*(c.equity/np.maximum(4000,c.equity.cummax())-1)).groupby(c.timestamp.dt.date).min()
        assert list(dd.index)==list(d.date)
        legend=f"{label}   {100*(d.equity.iloc[-1]/4000-1):+.1f} %".replace('.',',')
        ax.plot(d.date,d.equity,color=color,lw=1.5,label=legend)
        bx.plot(dd.index,dd,color=color,lw=1.3)
    for a,title,unit in [(ax,'Capital à la clôture','$'),(bx,'Plus fort drawdown observé chaque séance','%')]:
        a.set_title(title,loc='left',pad=7,fontsize=11,weight='bold',color='#153750')
        a.grid(color='#e4e9ef')
        a.margins(x=.005)
        a.tick_params(length=0,pad=7,colors='#405775')
        a.spines[:].set_visible(False)
        a.yaxis.set_major_formatter(FuncFormatter(lambda x,pos,u=unit:f'{x:,.0f} {u}'.replace(',',' ')))
    bx.xaxis.set_major_locator(mdates.YearLocator())
    bx.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    ax.legend(loc='lower left',bbox_to_anchor=(-.01,1.10),frameon=False,ncol=4,fontsize=10)
    fig.text(.056,.038,"La ligne rouge marque −30 %. Les données intraday sont partielles. Les tailles s’appliquent aux montants avant arrondi.",color='#405875',fontsize=10)
    fig.savefig(OUT/'comparison.png',dpi=125)
    plt.close(fig)

if __name__=='__main__':
    archive()
    chart()

