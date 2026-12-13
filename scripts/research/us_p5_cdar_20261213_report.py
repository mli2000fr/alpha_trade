"""Paired P5 checks and diagnostics. All drawdowns are negative percentages."""
from scripts.research.us_p5_cdar_20261213_plan import OUT, PLAN, RULES, CAPITALS, p3, replay, digest, atomic_json,Path
import pandas as pd
import numpy as np
from itertools import groupby
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter,FuncFormatter
from math import ceil

def dd(x,initial):
    return 100*(x/np.maximum(initial,np.maximum.accumulate(x))-1)

def stats(x,initial):
    z=dd(x,initial)
    windows=np.lib.stride_tricks.sliding_window_view(np.r_[initial,x],64)
    drops=100*(windows/np.maximum.accumulate(windows,axis=1)-1).min(axis=1)
    assert len(drops)==1381
    return dict(realized_tail_pct=np.sort(z)[:ceil(.05*len(z))].mean(),
        bad63_pct=np.sort(drops)[:70].mean(),underwater=max(len(list(g)) for flag,g in groupby(z<0) if flag))

def report():
    receipt=p3.read(OUT/'verified.json')
    for f,h in receipt['files'].items():assert digest(f)==h
    t=pd.read_csv(OUT/'results.csv')
    assert set(zip(t.initial,t.case,t.rule))=={(k,c,r) for k in CAPITALS for c in PLAN['cases'] for r in RULES}
    assert len(t)==60
    extra=[];annual=[];curves={};reference={}
    for r in t.itertuples():
        f=OUT/str(r.initial)/r.case/r.rule
        d=pd.read_csv(f/'daily.csv',parse_dates=['date']).set_index('date')
        x=pd.read_parquet(f/'curve.parquet')
        tr=pd.read_csv(f/'trades.csv',parse_dates=['entry_date','exit_date'])
        bu=pd.read_csv(f/'buys.csv',parse_dates=['time'])
        sizes=pd.read_csv(f/'sizing.csv')
        if r.initial==4000 and r.case=='T0' and r.rule=='positive':
            replay.verify(p3.EV/'GATE',tr,bu,x,d.reset_index())
        assert len(d)==1443 and len(tr)==r.n and len(bu)==r.n+r.open_end
        assert d.held.max()<=20 and (sizes.final<=sizes.native).all()
        assert len(sizes[sizes.final>0])==len(bu)
        assert not bu.duplicated(['time','symbol']).any()
        assert not tr.duplicated(['entry_date','symbol']).any()
        assert (tr.exit_date>=tr.entry_date).all()
        np.testing.assert_allclose(tr.pnl,tr.quantity*(tr.exit_price*.9992-tr.entry_price*1.0008)+tr.dividends,atol=1e-7)
        np.testing.assert_allclose(r.fees,.0008*((bu.price*bu.quantity).sum()+(tr.exit_price*tr.quantity).sum()),atol=1e-7)
        assert np.isclose(r.dd_pct,dd(x.equity.values,r.initial).min()) and np.isclose(d.equity.iloc[-1],r.final)
        if r.rule=='base':reference[r.case,r.initial]=bu
        same=bu.merge(reference[r.case,r.initial],on=['time','symbol'],validate='one_to_one')
        intradays=x.timestamp.dt.tz_localize(None).dt.normalize()
        z=dd(x.equity.values,r.initial)
        e=dict(**stats(d.equity.values,r.initial),trough=str(intradays.iloc[z.argmin()].date()),
            buys=len(bu),common_buys=len(same),reduced=((sizes.final>0)&(sizes.final<sizes.native)).sum(),
            blocked=sizes.final.eq(0).sum(),winter_pct=100*(d.at[pd.Timestamp('2025-04-08'),'equity']/d.at[pd.Timestamp('2024-11-26'),'equity']-1))
        if r.initial==4000:curves[r.case,r.rule]=d.equity
        start=r.initial
        for year,g in d.groupby(d.index.year):
            y=x.equity[intradays.dt.year==year].to_numpy()
            ret=100*(g.equity.iloc[-1]/start-1)
            draw=dd(y,start).min()
            annual.append((r.case,r.initial,r.rule,year,ret,draw,dd(g.equity.values,start).min()))
            if year in (2022,2025):e['dd'+str(year)]=draw
            start=g.equity.iloc[-1]
        extra.append(e)
    t=pd.concat([t,pd.DataFrame(extra)],axis=1)
    t['both_targets']=(t.return_pct>250)&(t.dd_pct>-25)
    b=t[t.rule=='base'].set_index(['initial','case'])
    for c in ['return_pct','dd_pct','bad63_pct','dd2022','dd2025','winter_pct']:
        t['delta_'+c]=t[c]-b[c].reindex(pd.MultiIndex.from_frame(t[['initial','case']])).values
    t['both_better']=(t.delta_return_pct>0)&(t.delta_dd_pct>0)
    t.to_csv(OUT/'comparison.csv',index=False)
    pd.DataFrame(annual,columns=['case','initial','rule','year','return_pct','dd_pct','dd_close_pct']).to_csv(OUT/'annual.csv',index=False)
    s=t.groupby(['case','rule'],sort=False).agg(ret=('return_pct','median'),worst_ret=('return_pct','min'),
        best_ret=('return_pct','max'),dd=('dd_pct','median'),worst_dd=('dd_pct','min'),bad63=('bad63_pct','median'),
        both=('both_better','sum'),target=('both_targets','sum'),underwater=('underwater','median'),
        dd22_improves=('delta_dd2022',lambda g:(g>0).sum()),dd25_improves=('delta_dd2025',lambda g:(g>0).sum()))
    s.to_csv(OUT/'medians.csv')
    print(s.round(2).to_string())
    print(t[t.initial==4000][['case','rule','return_pct','dd_pct','dd2022','dd2025','winter_pct','bad63_pct','win_pct','exposure_pct','reduced','blocked','trough']].round(2).to_string(index=False))
    print(t[t.both_better][['case','rule','initial','return_pct','dd_pct']].round(2))
    plot(curves,t)
    atomic_json(OUT/'validation.json',dict(status='PASS',controls=11,variants=40,
        files={str(f):digest(f) for f in [Path(__file__),OUT/'comparison.csv',OUT/'annual.csv',OUT/'medians.csv',OUT/'curves.png',OUT/'sensitivity.png']}))

def plot(curves,t):
    names=['Témoin','A · Taille','B · Rang','C · Gain et risque','D · Avec réserve']
    colors=['#153852','#268673','#d86720','#735198','#bd3d5d']
    for sens in [False,True]:
        fig,ax=plt.subplots(2,2,figsize=(13.5,8),sharex=True,sharey='row')
        fig.subplots_adjust(left=.085,right=.97,bottom=.115,top=.795,wspace=.07,hspace=.15)
        for j,c in enumerate(['T0','T3']):
            top,bot=ax[:,j]
            top.set_title(['T0    Espérance nette','T3    Espérance ajustée du risque de baisse'][j],weight='bold',loc='left',pad=10)
            for i,r in enumerate(['base','A','B','C','D']):
                opts=dict(color=colors[i],label=names[i],lw=(2.0 if sens or not i else 1.3),zorder=8 if not i else i+1)
                if sens:
                    rows=t[(t.case==c)&(t.rule==r)].sort_values('initial')
                    top.plot(rows.initial,rows.return_pct,marker='o',**opts)
                    bot.plot(rows.initial,rows.dd_pct,marker='o',**opts)
                else:
                    z=curves[c,r]
                    top.plot(z.index,z,**opts)
                    bot.plot(z.index,dd(z.values,4000),**opts)
            if sens:
                bot.set_xticks(CAPITALS,[f'{k//1000} 000 $' for k in CAPITALS])
                top.axhline(250,ls='--',color='#8c9aaa',lw=1)
                bot.axhline(-25,ls='--',color='#8c9aaa',lw=1)
                top.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
            else:
                top.yaxis.set_major_formatter(FuncFormatter(lambda n,_:f'{n/1000:g} k$'))
                top.set_xlim(z.index[0]-pd.Timedelta(days=6),z.index[-1]+pd.Timedelta(days=10))
            for a in [top,bot]:
                a.grid(axis='y',color='#dfe6ee');a.spines[:].set_visible(False);a.tick_params(length=0,pad=6)
            bot.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
        ax[0,0].set_ylabel('Rendement cumulé' if sens else 'Capital à la clôture',labelpad=9)
        ax[1,0].set_ylabel('DD maximal intraday' if sens else 'Baisse depuis le sommet',labelpad=9)
        fig.legend(*ax[0,0].get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.057,.914),ncol=5,frameon=False,fontsize=11)
        fig.suptitle('P5   |   Effet du capital initial sur les résultats' if sens else 'P5   |   Évolution du capital avec 4 000 $ au départ',x=.065,y=.965,ha='left',fontsize=18,weight='bold',color='#12324b')
        fig.text(.065,.032,'4 janvier 2021 – 1er octobre 2026   •   Frais inclus   •   '+('Les pointillés indiquent les objectifs de +250 % de rendement et −25 % de drawdown.' if sens else 'Les baisses sont mesurées aux clôtures. Le DD intraday peut être plus profond.'),color='#435b75')
        fig.savefig(OUT/('sensitivity.png' if sens else 'curves.png'),dpi=115)
        plt.close(fig)
if __name__=='__main__':report()
