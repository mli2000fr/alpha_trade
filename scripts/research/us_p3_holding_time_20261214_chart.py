"""Visual comparison of two duration rules and their archived controls."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from scripts.research.us_p3_holding_time_20261214_replay import OUT, pd


def chart():
    data=pd.read_csv(OUT/'curves.csv',parse_dates=['date'],index_col='date')
    r=pd.read_csv(OUT/'results.csv').query('initial==4000 and fee_bp==8').set_index(['profile','rule'])
    fig,axes=plt.subplots(2,3,figsize=(15,7.3),sharex=True,sharey='row',height_ratios=[2,1])
    fig.subplots_adjust(left=.066,right=.979,top=.75,bottom=.15,hspace=.08,wspace=.07)
    fig.patch.set_facecolor('#f6f8fc')
    fig.text(.064,.918,'P3   |   Faut-il privilégier les positions de courte durée ?',weight='bold',size=21,color='#102841')
    fig.text(.065,.864,'4 000 $ au départ    •    4 janvier 2021 – 1ᵉʳ octobre 2026    •    SL 5 % et sortie à l’ouverture de la 11ᵉ séance    •    Capital continu',size=12,color='#435c75')
    for i,(p,title) in enumerate([('P1A','P1-A'),('P4','P4 — Dégradation individuelle'),('P2','P2 brut')]):
        axes[0,i].set_title(title,pad=12,size=13,weight='bold',color='#102841')
        for k,label,color,style in [('base','Témoin','#1956ae','-'),('duration','Gain attendu par séance','#bf5418','-'),
                                     ('lost','Pénalité sur les séances perdantes prévues','#00816d','-')]:
            v=data[p+'_'+k]
            for a,x in enumerate([v,100*(v/v.cummax().clip(lower=4000)-1)]):
                ax=axes[a,i]
                ax.plot(v.index,x,style,color=color,lw=1.4,label=label)
                ax.grid(axis='y',color='#e3eaf1')
                ax.spines[:].set_visible(False)
                ax.tick_params(length=0,pad=6,colors='#405771')
                ax.xaxis.set_major_locator(mdates.YearLocator())
                ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
                ax.set_xlim(pd.Timestamp('2020-12-01'),pd.Timestamp('2026-11-01'))
            val=r.loc[(p,k),'return_pct']
            axes[0,i].text(.04,{'base':.91,'duration':.83,'lost':.75}[k], f'+{val:.2f} %'.replace('.',','),transform=axes[0,i].transAxes,color=color,weight='bold',size=12)
    axes[0,0].set_ylabel('Capital à la clôture ($)',labelpad=10)
    axes[1,0].set_ylabel('DD en clôture (%)',labelpad=10)
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.058,.847),frameon=False,ncol=3,fontsize=11)
    fig.text(.066,.046,'Frais de 0,08 % par achat et par vente. Les graphiques du bas montrent les baisses en clôture. Les DD maximaux du rapport incluent les mouvements intraday disponibles.',color='#435c75',size=10)
    fig.savefig(OUT/'comparaison.png',dpi=145)
    plt.close(fig)


if __name__=='__main__':
    chart()


