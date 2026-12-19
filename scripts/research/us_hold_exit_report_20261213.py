"""Audit P3 decisions separately from portfolio effects, then report."""
from scripts.research import us_hold_exit_20261213 as fit
from scripts.research.us_hold_exit_20261213 import OUT, p3, digest, atomic_json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter

LABEL={'base':'Témoin','daily':'P3 quotidien','h5':'P3 à H5'}
COLORS={'base':'#194a92','daily':'#b94124','h5':'#008277'}

def check_labels():
    w=np.ones((5,4,32))*100
    w[2,0,21]=95
    w[2,1,30]=94
    w[0,2,24]=90
    w[2,2,24]=88
    w[0,3,31]=118
    w[2,3,31]=80
    first,sale=fit.sale_prices(w)
    np.testing.assert_array_equal(first,[1,10,4,11])
    np.testing.assert_allclose(sale,[95,95,90,118])
    assert sale[2]==w[0,2,24]
    for h in range(1,10):
        sample=w[:,:,:21+h]
        assert fit.features(sample,1,2,h).shape==(4,19)

def audit():
    check_labels()
    verify=p3.read(OUT/'validation.json')
    assert verify['status']=='PASS' and verify['results']==digest(OUT/'results.csv')
    assert verify['predictions']==digest(OUT/'predictions.parquet')
    rs=pd.read_csv(OUT/'results.csv')
    diag=pd.read_csv(OUT/'diagnostic.csv')
    pd.DataFrame([p3.read(OUT/f'train-{y}.json') for y in fit.YEARS]).to_csv(OUT/'models.csv',index=False)
    extra=[]
    for row in rs.itertuples():
        path=OUT/str(row.initial)/row.case/row.rule
        t=pd.read_csv(path/'trades.csv')
        ret=100*t.pnl/(t.quantity*t.entry_price)
        d=pd.read_csv(path/'daily.csv')
        assert len(d)==1443 and np.isclose(d.equity.iloc[-1],row.final)
        p=d.set_index('date').equity
        extra.append(dict(avg_gain=ret[ret>0].mean(),avg_loss=ret[ret<0].mean(),
            stress_pct=100*(p['2025-04-08']/p['2024-11-26']-1)))
    rs=rs.join(pd.DataFrame(extra))
    rs.to_csv(OUT/'summary.csv',index=False)
    print(rs.query('initial==4000')[['case','rule','avg_gain','avg_loss','stress_pct']].round(2))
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
    # First alert per completed reference position. Resample whole 20-session
    # calendar blocks to retain overlapping alerts and common market shocks.
    rng=np.random.default_rng(42)
    uncertainty=[]
    for record in diag[diag.initial==4000].itertuples():
        root=OUT/'4000'/record.case
        rows=pd.read_parquet(root/'comparison.parquet')
        rows=rows[rows.flag]
        if record.rule=='h5':rows=rows[rows.age==5]
        rows=rows.drop_duplicates(['entry_date','symbol'])
        dates=pd.to_datetime(pd.read_csv(root/'base/daily.csv').date)
        alerts=rows.assign(date=pd.to_datetime(rows.date)).groupby('date').edge.agg(['count','sum']).reindex(dates,fill_value=0)
        blocks=alerts.groupby(np.arange(len(alerts))//20).sum().to_numpy()
        total=blocks[rng.integers(len(blocks),size=(10000,len(blocks)))].sum(1)
        low,high=np.quantile(-100*total[:,1]/total[:,0],[.025,.975])
        assert len(rows)==record.alerts and np.isclose(record.exit_gain_pct,-100*rows.edge.mean())
        uncertainty.append(dict(case=record.case,rule=record.rule,low=low,high=high,
             helpful_mean=-100*rows[rows.edge<0].edge.mean(),harmful_mean=-100*rows[rows.edge>0].edge.mean()))
    print(pd.DataFrame(uncertainty).round(3))
    pd.DataFrame(uncertainty).to_csv(OUT/'uncertainty.csv',index=False)
    return rs

def plot(rs):
    fig,axes=plt.subplots(2,2,figsize=(14,7.6),sharex=True,sharey='row',height_ratios=[2,1])
    fig.subplots_adjust(left=.085,right=.98,bottom=.13,top=.79,wspace=.065,hspace=.095)
    ink='#172e44'
    fig.text(.035,.937,'Sortir plus tôt améliore le taux gagnant, mais réduit le capital final en suivi quotidien',
             weight='bold',size=17,color=ink)
    fig.text(.036,.89,'4 000 $ au départ  •  4 janvier 2021 – 1ᵉʳ octobre 2026  •  positions valorisées à chaque clôture  •  frais inclus',size=12,color='#435971')
    for j,c in enumerate(('T0','T3')):
        ax,bx=axes[:,j]
        ax.set_title(('T0   /   Espérance nette','T3   /   Espérance et risque de baisse')[j],loc='left',pad=13,fontsize=13,color=ink,weight='bold')
        for rule,color in COLORS.items():
            f=pd.read_csv(OUT/'4000'/c/rule/'daily.csv',parse_dates=['date'])
            r=rs[(rs.initial==4000)&(rs.case==c)&(rs.rule==rule)].iloc[0]
            text=f"{LABEL[rule]}   {r.return_pct:+.1f} %".replace('.',',')
            ax.plot(f.date,f.equity,lw=1.55,label=text,color=color)
            bx.plot(f.date,(f.equity/np.maximum(4000,f.equity.cummax())-1)*100,lw=1.12,color=color)
        for a in (ax,bx):
            a.spines[:].set_visible(False)
            a.tick_params(length=0,pad=6,colors='#405975')
            a.grid(axis='y',color='#d9e3eb')
            a.set_xlim(pd.Timestamp('2021-01-01'),pd.Timestamp('2026-10-12'))
            a.xaxis.set_major_locator(mdates.YearLocator())
            a.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
        ax.legend(loc='upper left',frameon=False,fontsize=10,labelcolor='linecolor')
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:,.0f} $'.replace(',',' ')))
        bx.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:.0f} %'))
    axes[0,0].set_ylabel('Capital',color=ink,labelpad=9)
    axes[1,0].set_ylabel('Repli depuis le sommet',color=ink,labelpad=9)
    fig.text(.036,.035,'Simulations historiques. Le tableau du rapport mesure le drawdown intraday. Les courbes utilisent les clôtures.',color='#435971',size=10)
    fig.savefig(OUT/'comparison.png',dpi=123)
    plt.close(fig)

if __name__=='__main__':
    plot(audit())

