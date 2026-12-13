"""Audit paired capital neighbours and render the historical T3 comparison."""
import json
from scripts.research import us_capital_stability_20261213 as st
from scripts.research.us_capital_stability_20261213 import OUT, np, pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

def evaluate():
    v = json.loads((OUT/'validated.json').read_text())
    assert v['status']=='PASS' and all(st.digest(OUT/f)==h for f,h in v['hashes'].items())
    assert json.loads((OUT/'protocol.json').read_text()) == st.PLAN
    r = pd.read_csv(OUT/'results.csv')
    a = pd.read_csv(OUT/'annual.csv')
    keys = ['profile','rule','initial']
    assert len(r)==810 and not r.duplicated(keys).any() and a.groupby(keys).size().eq(6).all()
    annual = a.assign(factor=1+a.return_pct/100).groupby(keys).factor.prod()
    np.testing.assert_allclose(annual,1+r.set_index(keys).sort_index().return_pct/100, atol=1e-6, rtol=0)
    pairs=[]
    for (profile,rule,center),group in r.groupby(['profile','rule','center']):
        assert sorted(group.initial)==sorted(st.grid(center))
        def buys(k):
            b=pd.read_parquet(OUT/profile/rule/str(k)/'buys.parquet')
            basket=set(zip(b.time,b.symbol))
            assert len(basket)==len(b)
            return basket
        original=buys(center)
        c=group[group.offset==0].iloc[0]
        for x in group[group.offset!=0].itertuples():
            traded=buys(x.initial)
            pairs.append(dict(profile=profile,rule=rule,center=center,initial=x.initial,offset=x.offset,
                gap=abs(x.return_pct-c.return_pct),dd_gap=abs(x.dd_pct-c.dd_pct),
                overlap=100*len(traded&original)/len(traded|original),
                first_diff=min((t for t,s in traded^original),default=None)))
    p=pd.DataFrame(pairs)
    p.to_csv(OUT/'pairs.csv',index=False)
    g=['profile','rule']
    stats=r.groupby(g).agg(low=('return_pct','min'),high=('return_pct','max'),
        ret=('return_pct','median'),dd=('dd_pct','median'),worst=('dd_pct','min'),
        exposure=('exposure_pct','median'),win=('win_pct','median'),stress=('stress_pct','median'),
        missed=('misses','max')).join(p.groupby(g).agg(gap=('gap','median'),
        max_gap=('gap','max'),dd_gap=('dd_gap','median'),overlap=('overlap','median'))).join(
        p[p.offset.abs()==1].groupby(g).agg(dollar=('gap','median'),max_dollar=('gap','max')))
    stats.to_csv(OUT/'aggregate.csv')
    print(stats.round(2).to_string())
    return r

def chart(r):
    fig,axes=plt.subplots(2,1,figsize=(11.8,7.2),sharex=True)
    fig.subplots_adjust(left=.085,right=.97,bottom=.15,top=.80,hspace=.37)
    fig.text(.055,.939,"T3   |   Effet du capital de départ sur le résultat",fontsize=20,weight='bold',color='#122d48')
    fig.text(.056,.887,"Du 4 janvier 2021 au 1ᵉʳ octobre 2026    •    45 montants de départ    •    Achats en actions entières",fontsize=11,color='#425a74')
    cases=[('base','T3 initial','#b95322'),('mirror','Pilote, jusqu’à 20 positions','#3666b0'),
           ('mirror5','Pilote, jusqu’à 5 positions','#007760')]
    for ax,var,label in zip(axes,('return_pct','dd_pct'),('Rendement cumulé','Drawdown maximal intraday')):
        ax.set_title(label,loc='left',fontsize=12,weight='bold',color='#153659',pad=8)
        ax.set_axisbelow(True)
        ax.grid(axis='y',color='#e2e8ee')
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,pad=7,colors='#405775')
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:.0f} %'))
        ax.margins(y=.1)
        for t,(rule,name,cl) in enumerate(cases):
            f=r[(r.profile=='T3')&(r.rule==rule)].groupby('center')[var]
            x=np.arange(len(st.CENTERS))+.225*(t-1)
            ax.vlines(x,f.min(),f.max(),lw=4,color=cl,alpha=.55)
            for y in (f.min(),f.max()):
                ax.scatter(x,y,s=66,marker='_',color=cl)
            ax.scatter(x,f.median(),s=68,label=name,color=cl,edgecolors='white',linewidth=1,zorder=3)
    axes[1].set_yticks([-46,-43,-40,-37,-34,-31])
    axes[0].legend(loc='lower right',bbox_to_anchor=(1,1.04),frameon=False,ncol=3,fontsize=10,handletextpad=.3,columnspacing=1.1)
    axes[1].set_xticks(range(len(st.CENTERS)),[f'{k//1000} 000 $' for k in st.CENTERS],fontsize=11)
    fig.text(.056,.047,"Chaque groupe réunit neuf simulations autour du montant indiqué (±1 $, ±1 %, ±5 %, ±10 % et montant exact).",fontsize=10,color='#405775')
    fig.text(.056,.018,"Le point marque la médiane et le trait relie le minimum au maximum. Les mêmes séances sont rejouées dans tous les cas.",fontsize=10,color='#405775')
    fig.savefig(OUT/'comparison.png',dpi=135)
    plt.close(fig)

if __name__=='__main__':
    chart(evaluate())

