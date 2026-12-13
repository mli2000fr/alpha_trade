"""Audit P4 predictive power and complete portfolio outcomes."""
from scripts.research import us_p4_overnight_20261213 as fit
from scripts.research.us_p4_overnight_20261213 import OUT, p3, digest, atomic_json, np, pd
from sklearn.metrics import roc_auc_score,average_precision_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter

LABEL={'base':'Témoin','A':'A · Achat réduit','B':'B · Achat exclu','C':'C · Vente ciblée','D':'D · Vente globale'}
COLORS={'base':'#142f5f','A':'#147d80','B':'#da7734','C':'#8d4ba6','D':'#b42d4c'}

def predictive(z,group,year=0):
    a=z.dropna(subset=['gap','score'])
    f=a[a.flag]
    u=a[~a.flag]
    return dict(group=group,year=year,n=len(a),events=a['drop'].sum(),missing=len(z)-len(a),
        auc=roc_auc_score(a['drop'],a.score),ap=average_precision_score(a['drop'],a.score),
        average_pct=a.score.mean()*100,rate_pct=100*a['drop'].mean(),alerts=len(f),
        hits=int(f['drop'].sum()),alert_pct=100*f['drop'].mean(),normal_pct=100*u['drop'].mean(),
        recall_pct=100*f['drop'].sum()/a['drop'].sum(),flag_gap_pct=100*f.gap.mean(),rest_gap_pct=100*u.gap.mean(),
        brier=((a.score-a['drop'].astype(float))**2).mean())

def audit():
    verify=p3.read(OUT/'validation.json')
    assert verify['status']=='PASS' and verify['results']==digest(OUT/'results.csv')
    assert verify['predictions']==digest(OUT/'predictions.parquet')
    rs=pd.read_csv(OUT/'results.csv')
    assert len(rs)==50 and rs.groupby(['initial','case','rule']).size().eq(1).all()
    z=pd.read_parquet(OUT/'predictions.parquet')
    assert abs(z.loc[(z.symbol=='NVDA')&(z.day=='2024-06-07'),'gap'].item())<.01
    assert (z.loc[z.gap.notna(),'drop']==(z.loc[z.gap.notna(),'gap']<-.05)).all()
    pd.DataFrame([p3.read(OUT/f'train-{y}.json') for y in fit.YEARS]).to_csv(OUT/'models.csv',index=False)
    checks=[]
    for group,g in [('panel',z),('candidates',z[z.candidate])]:
        checks.append(predictive(g,group))
        for year,a in g.groupby('year'):checks.append(predictive(a,group,year))
    for case in ('T0','T3'):
        g=pd.read_parquet(OUT/'4000'/case/'base/checks.parquet')
        joined=g.merge(z,on=['session','symbol'],validate='1:1')
        assert len(g)==len(joined) and joined.flag.eq(joined.alarm).all()
        checks.append(predictive(joined,case))
        for year,a in joined.groupby('year'):checks.append(predictive(a,case,year))
    checks=pd.DataFrame(checks)
    checks.to_csv(OUT/'diagnostic.csv',index=False)
    print(checks[(checks.year==0)|(checks.group=='candidates')].round(4).to_string(index=False))
    paired=[]
    for (case,rule),a in rs[rs.rule!='base'].groupby(['case','rule']):
        df=a.set_index('initial')
        b=rs[(rs.case==case)&(rs.rule=='base')].set_index('initial').loc[df.index]
        gain=df.return_pct>b.return_pct
        lower=df.dd_pct>b.dd_pct+1.e-7
        paired.append(dict(case=case,rule=rule,higher_return=int(gain.sum()),lower_dd=int(lower.sum()),
            both=int((gain&lower).sum()),median_return=df.return_pct.median(),median_dd=df.dd_pct.median(),
            median_return_base=b.return_pct.median(),median_dd_base=b.dd_pct.median()))
    print(pd.DataFrame(paired).round(2).to_string(index=False))
    pd.DataFrame(paired).to_csv(OUT/'paired.csv',index=False)
    return rs

def plot(rs):
    fig,axes=plt.subplots(2,2,figsize=(14.5,8),sharex=True,sharey='row',height_ratios=[2,1])
    fig.subplots_adjust(left=.085,right=.98,bottom=.13,top=.76,wspace=.07,hspace=.095)
    ink='#172e44'
    fig.text(.035,.937,'Risque de chute nocturne  /  Quatre protections comparées aux témoins',
             weight='bold',size=18,color=ink)
    fig.text(.036,.89,'4 000 $ au départ  •  4 janvier 2021 – 1ᵉʳ octobre 2026  •  positions valorisées à chaque clôture  •  frais inclus',size=12,color='#435971')
    for j,c in enumerate(('T0','T3')):
        ax,bx=axes[:,j]
        ax.set_title(('T0   /   Espérance nette','T3   /   Espérance et risque de baisse')[j],loc='left',pad=13,fontsize=13,color=ink,weight='bold')
        for rule,color in COLORS.items():
            f=pd.read_csv(OUT/'4000'/c/rule/'daily.csv',parse_dates=['date'])
            r=rs[(rs.initial==4000)&(rs.case==c)&(rs.rule==rule)].iloc[0]
            text=f"{LABEL[rule]}   {r.return_pct:+.1f} %".replace('.',',')
            ax.plot(f.date,f.equity,lw=1.9 if rule=='base' else 1.15,label=text,color=color,zorder=4 if rule=='base' else 3)
            bx.plot(f.date,(f.equity/np.maximum(4000,f.equity.cummax())-1)*100,lw=1.22 if rule=='base' else .88,color=color)
        for a in (ax,bx):
            a.spines[:].set_visible(False)
            a.tick_params(length=0,pad=6,colors='#405975')
            a.grid(axis='y',color='#d9e3eb')
            a.set_xlim(pd.Timestamp('2021-01-01'),pd.Timestamp('2026-10-12'))
            a.xaxis.set_major_locator(mdates.YearLocator())
            a.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
        ax.legend(loc='upper left',frameon=True,facecolor='white',edgecolor='white',fontsize=10,labelcolor='linecolor')
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:,.0f} $'.replace(',',' ')))
        bx.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:.0f} %'))
    axes[0,0].set_ylabel('Capital',color=ink,labelpad=9)
    axes[1,0].set_ylabel('Repli depuis le sommet',color=ink,labelpad=9)
    fig.text(.036,.035,'Simulations historiques. Le tableau du rapport mesure le drawdown intraday. Les courbes utilisent les clôtures.',color='#435971',size=10)
    fig.savefig(OUT/'comparison.png',dpi=112)
    plt.close(fig)

if __name__=='__main__':plot(audit())

