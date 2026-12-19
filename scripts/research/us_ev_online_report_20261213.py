"""Paired validation of candidate EV, year and portfolio outcomes."""
from scripts.research.us_ev_online_20261213 import OUT, METHODS, pd, np, p3, digest, p6, SRC
from sklearn.metrics import roc_auc_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter

def evaluate():
    z=pd.read_parquet(OUT/'forecasts.parquet').dropna(subset=['net'])
    assert len(z)==10342
    rows=[]
    within=[]
    for name in ['raw','annual','zero','mean','center',*METHODS]:
        residual=z[name]-z.net
        common=residual.groupby(z.j).transform('mean')
        dispersion=residual-common
        mixed=z[name].gt(0).groupby(z.j).nunique().gt(1)
        within.append(dict(method=name,session_mse=10000*(common**2).mean(),
                           cross_section_mse=10000*(dispersion**2).mean(),mixed=mixed.sum(),dates=len(mixed)))
        for y in [0,*range(2021,2027)]:
            a=z if not y else z[z.year.eq(y)]
            d=a[name]-a.net
            pos=a[name]>0
            rows.append(dict(method=name,year=y,n=len(a),observed=a.net.mean()*100,ev_pct=a[name].mean()*100,
                bias=d.mean()*100,annual_mae=100*d.groupby(a.year).mean().abs().mean(),
                mse=(d**2).mean()*10000,rmse=np.sqrt((d**2).mean())*100,
                auc=roc_auc_score(a.net>0,a[name]),positive=pos.sum(),
                realized_positive=100*a.loc[pos,'net'].mean(),realized_nonpositive=100*a.loc[~pos,'net'].mean()))
    metrics=pd.DataFrame(rows)
    pd.DataFrame(within).to_csv(OUT/'within_day.csv',index=False)
    metrics.to_csv(OUT/'accuracy.csv',index=False)
    print(metrics[metrics.year==0].round(5).to_string(index=False))
    # Paired circular block bootstrap of the error difference. Include days without signals.
    rec=[]
    for name in METHODS:
        for ref in ('annual','raw','zero','mean','center'):
            diff=((z[name]-z.net)**2-(z[ref]-z.net)**2)*10000
            assert np.isfinite(diff).all()
            bydate=diff.groupby(z.j).agg(['sum','size']).reindex(range(1443),fill_value=0).to_numpy()
            for length in (22,63):
                rng=np.random.default_rng(20261213)
                estimates=[]
                for _ in range(50):
                    ind=(rng.integers(1443,size=(100,1+1443//length,1))+np.arange(length))%1443
                    s=bydate[ind.reshape(100,-1)[:,:1443]].sum(1)
                    estimates.extend(s[:,0]/s[:,1])
                lo,hi=np.quantile(estimates,[.025,.975])
                rec.append(dict(method=name,reference=ref,sessions=length,dmse=diff.mean(),low=lo,high=hi))
    intervals=pd.DataFrame(rec)
    intervals.to_csv(OUT/'uncertainty.csv',index=False)
    print(intervals[intervals.method=='C2'].round(4).to_string(index=False))
    return metrics

def compare():
    v=p3.read(OUT/'validated.json')
    assert v['status']=='PASS'
    for f,h in v['hashes'].items():assert digest(OUT/f)==h
    assert digest(SRC)==p3.read(OUT/'protocol.json')['labels']
    a=pd.read_csv(OUT/'comparison.csv')
    annual=pd.read_csv(OUT/'annual.csv')
    keys=['case','initial','rule','retain']
    assert len(a)==220 and len(annual)==1320 and not a.duplicated(keys).any()
    yearly=(1+annual.return_pct/100).groupby([annual[k] for k in keys]).prod()
    np.testing.assert_allclose(yearly.to_numpy(),1+a.set_index(keys).sort_index().return_pct.to_numpy()/100)
    z=a[a.rule.str.startswith('C')].copy()
    z['method']=z.rule.str.split('-').str[0]
    z['mode']=z.rule.str.split('-').str[1]
    groups=['case','initial','retain']
    for label in ('base','adjusted','raw'):
        ref=a[a.rule.eq('base') if label=='base' else a.rule.str.startswith(label)].copy()
        ids=groups.copy()
        if label!='base':
            ref['mode']=ref.rule.str.split('-').str[1]
            ids.append('mode')
        z=z.merge(ref[ids+['return_pct','dd_pct']],on=ids,suffixes=('','_'+label),validate='m:1')
        z['more_'+label]=z.return_pct>z['return_pct_'+label]+1.e-7
        z['milder_'+label]=z.dd_pct>z['dd_pct_'+label]+1.e-7
        z['both_'+label]=z['more_'+label]&z['milder_'+label]
    z['target']=(z.return_pct>=250)&(z.dd_pct>=-25)
    z.to_csv(OUT/'paired.csv',index=False)
    print(z.groupby(['method','mode'])[['more_adjusted','milder_adjusted','both_adjusted','both_base','target']].sum())
    print(z[z.initial==4000][['case','rule','retain','return_pct','dd_pct','win_pct','exposure_pct','stress_pct']].round(2).to_string(index=False))
    return a

def graph(metrics):
    fig=plt.figure(figsize=(14,9.3),layout='constrained')
    grid=fig.add_gridspec(2,2,height_ratios=[1,1.3])
    ax=fig.add_subplot(grid[0,:])
    text='#142d46'
    colors=['#142d46','#ba4a28','#098074']
    years=np.arange(2021,2027)
    for k,(label,method,key) in enumerate([('Observé','C2','observed'),('P6 · correction annuelle','annual','ev_pct'),
                                            ('C2 · correction progressive','C2','ev_pct')]):
        a=metrics[(metrics.year!=0)&metrics.method.eq(method)]
        rects=ax.bar(years+(k-1)*.25,a[key],.23,color=colors[k],label=label,zorder=3)
        ax.bar_label(rects,labels=[f'{v:+.2f}'.replace('.',',') for v in a[key]],padding=3,fontsize=9,color=colors[k])
    ax.set_ylim(-2.6,1.85)
    ax.set_xticks(years,['2021','2022','2023','2024','2025','2026*'])
    ax.axhline(0,color='#658290',lw=.8)
    ax.set_title('Gain net moyen par signal, en % du montant acheté',loc='left',size=14,weight='bold',color=text,pad=14)
    ax.legend(loc='lower right',fontsize=11,frameon=False)
    for i,c in enumerate(('T0','T3')):
        bx=fig.add_subplot(grid[1,i])
        bx.set_title(c+'   /   Capital valorisé à la clôture',loc='left',size=13,weight='bold',color=text,pad=13)
        for k,(label,rule,root) in enumerate([('Témoin','base',p6.OUT),('P6 annuel + Kelly','adjusted-joint',p6.OUT),
                                              ('C2 + Kelly','C2-joint',OUT/'strict'),('C2 filtre seul','C2-gate',OUT/'strict')]):
            d=pd.read_csv(root/'4000'/c/rule/'daily.csv',parse_dates=['date'])
            percent=(d.equity.iloc[-1]/4000-1)*100
            bx.plot(d.date,d.equity,label=f'{label}   {percent:+.1f} %'.replace('.',','),color=(colors+['#8460aa'])[k],lw=1.6)
        bx.set_ylim(0,21000)
        bx.set_xlim(pd.Timestamp('2021-01-01'),pd.Timestamp('2026-10-12'))
        bx.xaxis.set_major_locator(mdates.YearLocator())
        bx.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
        bx.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:,.0f} $'.replace(',',' ')))
        bx.legend(loc='upper left',frameon=False,fontsize=10,labelcolor='linecolor')
    for axis in fig.axes:
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0,pad=6,colors='#405975')
        axis.grid(axis='y',color='#d9e3eb')
    fig.supxlabel('Capital initial de 4 000 $  •  frais inclus  •  P6 et C2 écartent les 44 signaux sans score  •  * jusqu’au 1ᵉʳ octobre 2026',size=11,color='#435971')
    fig.savefig(OUT/'comparison.png',dpi=105)
    plt.close(fig)

def sensitivity():
    # Post-hoc diagnostic around one outlying starting balance. No tuning.
    m=p6.replay.Market()
    history=p6.Window(m)
    z=pd.read_parquet(OUT/'forecasts.parquet')
    dictionary={(r.signal,r.symbol):((r.C2_p,r.C2_g,r.C2_l),None) for r in z.itertuples()}
    records=[]
    for k in (5500,5900,5999,6000,6001,6100,6500):
        for rule in ('base','raw-gate'):
            info,tr,bu,curve,d,audit=p6.simulate(m,'T3',k,rule,dictionary,history,True)
            info['rule']='base' if rule=='base' else 'C2-gate'
            if k==6000 and rule!='base':
                pd.testing.assert_frame_equal(curve,pd.read_parquet(OUT/'retain/6000/T3/C2-gate/curve.parquet'))
            records.append(info)
    pd.DataFrame(records).to_csv(OUT/'local_sensitivity.csv',index=False)

if __name__=='__main__':
    metrics=evaluate()
    compare()
    graph(metrics)
    sensitivity()

