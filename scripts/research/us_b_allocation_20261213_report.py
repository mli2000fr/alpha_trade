"""Paired diagnostics, preserving the original dates and locked signal universe."""
from scripts.research.us_b_allocation_20261213 import OUT,DATA,ORIGINAL,p3,digest,atomic_json,RULES,CAPITALS
import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter,FuncFormatter

def report():
    hashfile=p3.read(OUT/'verified.json')
    assert hashfile['results']==digest(OUT/'comparison.csv')
    assert hashfile['script']==digest(Path(__file__).with_name('us_b_allocation_20261213.py'))
    assert p3.read(ORIGINAL/'validation.json')['status']=='PASS'
    slate=p3.load_expectations()
    for v in ('open','low','high','close','volume'):
        p=pd.read_parquet(DATA/(v+'.parquet'))
        i=p.index.get_indexer(slate.trade_date)
        a=p.columns.get_indexer(slate.symbol)
        assert i.min()>=60 and a.min()>=0
        z=p.to_numpy()[i[:,None]-np.arange(61),a[:,None]]
        assert (np.isfinite(z)&(z>0)).all()
    assert not pd.read_parquet(DATA/'sectors.parquet').set_index('symbol').sector.reindex(slate.symbol).fillna('unknown').str.lower().eq('unknown').any()
    x=pd.read_csv(OUT/'comparison.csv')
    ref=pd.read_csv(ORIGINAL/'comparison.csv')
    cols='final return_pct dd_pct close_dd_pct win_pct exposure_pct fees interest fallback n open_end stops'.split()
    def controls(df):return df.set_index(['initial','case']).sort_index()[cols]
    np.testing.assert_allclose(controls(x[x.rule=='base']),controls(ref),rtol=0,atol=1e-7)
    assert len(x)==40 and not x.duplicated(['case','initial','rule']).any()
    annual=[]
    example=[]
    for r in x.itertuples():
        path=OUT/r.rule/str(r.initial)/r.case
        d=pd.read_csv(path/'daily.csv',parse_dates=['date']).set_index('date')
        u=pd.read_csv(path/'buys.csv',parse_dates=['time'])
        assert (u.quantity*u.price>=50-1e-8).all() and d.held.max()<=20
        if r.rule!='fraction':assert u.quantity.mod(1).eq(0).all()
        previous=r.initial
        for year,g in d.groupby(d.index.year):
            annual.append((r.case,r.initial,r.rule,year,100*(g.equity.iloc[-1]/previous-1),100*(g.equity/np.maximum(previous,g.equity.cummax())-1).min()))
            previous=g.equity.iloc[-1]
        if r.rule=='fraction':
            c=pd.read_parquet(path/'curve.parquet')
            row=c[c.timestamp==pd.Timestamp('2021-02-19 14:35',tz='UTC')].iloc[0]
            a=u[u.time==pd.Timestamp('2021-02-19 14:30',tz='UTC')]
            example.append((r.case,r.initial,','.join(a.symbol),row.equity-row.gross))
    print(example)
    pd.DataFrame(annual,columns=['case','initial','rule','year','return_pct','dd_close_pct']).to_csv(OUT/'annual.csv',index=False)
    y=x.merge(ref[['initial','case','return_pct','dd_pct']],on=['initial','case'],suffixes=['','_ref'],validate='many_to_one')
    for col in ['return_pct','dd_pct']:y['delta_'+col]=y[col]-y[col+'_ref']
    y['both']=(y.delta_dd_pct>1e-7)&(y.delta_return_pct>1e-7)
    y.to_csv(OUT/'pairs.csv',index=False)
    print(y[y.both][['case','initial','rule']])
    colors=['#15497c','#ba5520','#764e9d','#008275']
    labels=['Témoin','Fractions','Proportionnel','Budget quotidien de 10 %']
    for curves in (False,True):
        fig,axes=plt.subplots(2,2,figsize=(13,7.6),sharex=True,sharey='row')
        fig.subplots_adjust(left=.085,right=.98,bottom=.115,top=.79,wspace=.065,hspace=.13)
        for j,case in enumerate(['T0','T3']):
            top,bot=axes[:,j]
            top.set_title(['T0    Espérance nette','T3    Espérance ajustée du risque de baisse'][j],weight='bold',loc='left',pad=10)
            for i,rule in enumerate(RULES):
                args=dict(color=colors[i],label=labels[i],lw=1.35 if curves else 2.2)
                if curves:
                    d=pd.read_csv(OUT/rule/'4000'/case/'daily.csv',parse_dates=['date']).set_index('date')
                    top.plot(d.index,d.equity,**args)
                    bot.plot(d.index,100*(d.equity/np.maximum(4000,d.equity.cummax())-1),**args)
                else:
                    g=x[(x.case==case)&(x.rule==rule)].sort_values('initial')
                    top.plot(g.initial,g.return_pct,marker='o',**args)
                    bot.plot(g.initial,g.dd_pct,marker='o',**args)
                    bot.set_xticks(CAPITALS,[f'{k//1000} 000 $' for k in CAPITALS])
            for ax in (top,bot):
                ax.grid(axis='y',color='#dfe6ee')
                ax.spines[:].set_visible(False)
                ax.tick_params(length=0,pad=7)
                ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
            if curves:top.yaxis.set_major_formatter(FuncFormatter(lambda n,_:f'{n/1000:g} k$'))
        axes[0,0].set_ylabel('Capital à la clôture' if curves else 'Rendement cumulé',labelpad=10)
        axes[1,0].set_ylabel('Baisse depuis le sommet' if curves else 'DD maximal intraday',labelpad=10)
        fig.suptitle('Évolution des portefeuilles avec 4 000 $ au départ' if curves else 'Effet des règles d’achat selon le capital initial',x=.065,y=.965,ha='left',fontsize=19,weight='bold',color='#12324b')
        fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.058,.916),ncol=4,frameon=False,fontsize=11)
        fig.text(.065,.032,'4 janvier 2021 – 1er octobre 2026   •   Frais inclus   •   '+('Pertes calculées aux clôtures uniquement.' if curves else 'Chaque point représente une simulation. Un DD plus proche de zéro indique une perte moindre.'),color='#435b75')
        fig.savefig(OUT/('curves.png' if curves else 'comparison.png'),dpi=135)
        plt.close(fig)
    atomic_json(OUT/'validation.json',dict(status='PASS',controls=10,trials=30,signals=len(slate),hashes={p.name:digest(p) for p in (OUT/'comparison.csv',OUT/'annual.csv',OUT/'pairs.csv',Path(__file__))}))

if __name__=='__main__':report()
