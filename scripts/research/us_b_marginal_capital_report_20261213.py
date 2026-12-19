"""Reconcile like-for-like P3 T0 and T3 runs without modifying earlier archives."""
from scripts.research.us_b_marginal_capital_20261213 import (
    p3, refs, OUT, folder, CAPITALS, verify_inputs, atomic_json, digest)
from scripts.research import us_b_marginal_report_20261213 as report
from scripts.research.us_b_ev_capital_report_20261212 import compare
from unittest.mock import patch
import numpy as np
import pandas as pd
from itertools import combinations


def load(k,case,slate,prices):
    p=folder(k,case)
    verify_inputs(k,'RERANK')
    assert p3.read(p/'protocol.json')==p3.read(refs.folder(k,'RERANK')/'protocol.json')
    assert p3.read(p/'protocol.json')['config']['initial_equity']==k
    receipt=OUT/'checks'/str(k)/case
    receipt.mkdir(exist_ok=True,parents=True)
    validate=report.metrics.validate_fills
    with patch.object(report.metrics,'ROOT',p.parent), patch.object(report.metrics,'validate_fills',
            lambda fills,_:validate(fills,receipt)):
        curve,t,fills,info=report.metrics.read_case(p.name)
    balance=p3.read(p/'balance-check.json')
    assert balance['sessions']==1443 and balance['error_usd']<1.e-6
    np.testing.assert_allclose(fills.costs,fills.quantity*fills.price*.0008,rtol=0,atol=1.e-8)
    assert abs(balance['fees']-fills.costs.sum())<1.e-6
    assert abs(balance['interest']-info['margin_interest'])<1.e-6
    daily=curve.equity.groupby(curve.index.normalize()).last()
    daily.index=daily.index.tz_localize(None)
    assert daily.index.is_unique and len(daily)==1443 and len(curve)==112194
    orders=fills[fills.event=='BUY_FILL'].copy()
    orders['trade_date']=pd.to_datetime(orders.signal_date)
    assert len(orders.merge(slate,on=['trade_date','symbol'],validate='one_to_one'))==len(orders)
    np.testing.assert_array_equal(prices.index.get_indexer(orders.trade_date)+1,
        prices.index.get_indexer(orders.time.dt.tz_localize(None).dt.normalize()))
    if case=='T3' or k==4000:
        assert p3.read(p/'verified.json')['status']=='PASS'
        design=p3.read(p/'design.json')
        assert design==p3.read(p3.OUT/case/'design.json')
        controls=report.verify(case,slate,prices,daily,fills,folder=p)
        assert controls['boundary']==44 and not controls['missing']
        atomic_json(receipt/'rank-check.json',controls)
    else:
        ranked=orders.merge(slate[['trade_date','symbol','rank']],on=['trade_date','symbol'],sort=False)
        assert ranked.groupby('trade_date')['rank'].diff().dropna().gt(0).all()
    s=pd.concat([pd.Series([float(k)],index=[pd.Timestamp('2021-01-01')]),daily])
    window=s.loc['2024-11-26':'2025-04-08']
    row=report.metrics.summary(case,curve,t,k)
    row.update(worst5pct_63=report.stats(s)['bad_63'],fees=info['costs'],
        interest=info['margin_interest'],purchases=len(orders),open_end=balance['latest_positions'],
        stops=int(t.exit_reason.str.startswith('STOP').sum()),fallback=len(info['coverage_gaps']),
        window_pct=100*(window.iloc[-1]/window.iloc[0]-1),cash_error=balance['error_usd'])
    np.testing.assert_allclose([row['final'],row['dd_pct'],row['win_pct']],
        [info['final_equity'],info['max_drawdown_pct'],info['win_pct']],rtol=0,atol=1.e-5)
    if case=='T0':
        old=pd.read_csv(refs.ROOT/'comparison.csv').set_index(['initial','case']).loc[(k,'RERANK')]
        np.testing.assert_allclose([row[key] for key in ('return_pct','dd_pct','win_pct','n')],
            [old.return_pct,old.dd_pct,old.win_pct,old.n])
        series=pd.read_csv(refs.ROOT/'daily.csv',index_col=0,parse_dates=True)[f'{k}-RERANK']
        assert series.index.tz_localize(None).equals(daily.index)
        np.testing.assert_allclose(series,daily,atol=1.e-7,rtol=0)
    years=[]
    start=k
    for year,c in curve.groupby(curve.index.year):
        years.append(dict(capital=k,year=year,**report.metrics.summary(case,c,t[t.exit_date.dt.year.eq(year)],start)))
        start=c.equity.iloc[-1]
    return row,years,s,t.set_index(['symbol','entry_date'],verify_integrity=True)


def draw(table,curves):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    from matplotlib.dates import YearLocator,DateFormatter
    palette={'T0':'#244571','T3':'#00816d'}
    names={'T0':'T0   Espérance seule','T3':'T3   Espérance ajustée du risque baissier'}
    fig,axes=plt.subplots(2,1,figsize=(11.5,7.3),sharex=True)
    fig.patch.set_facecolor('#f6f8fc')
    fig.subplots_adjust(left=.085,right=.97,top=.785,bottom=.14,hspace=.22)
    fig.text(.085,.927,'T3 reste-t-il avantageux quand le capital de départ change ?',weight='bold',size=16,color='#142e46')
    fig.text(.085,.882,'Janvier 2021 – 1er octobre 2026     •     1 443 séances     •     Actions entières     •     Frais inclus',size=10.5,color='#445875')
    labels=[f'{v:,} $'.replace(',',' ') for v in CAPITALS]
    for ax,key,title in zip(axes,['return_pct','dd_pct'],['Rendement cumulé','Drawdown maximal intrajournalier']):
        for case,off in [('T0',-.192),('T3',.192)]:
            values=table[table.case==case].set_index('initial').loc[list(CAPITALS),key]
            bars=ax.bar(np.arange(5)+off,values,.36,label=names[case],color=palette[case])
            ax.bar_label(bars,labels=[f'{x:+.1f} %'.replace('.',',') for x in values],padding=4,size=9.7)
        ax.set_title(title,loc='left',size=11,weight='bold',color='#142e46',pad=8)
        ax.set_xticks(np.arange(5),labels)
        ax.margins(y=.21)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:.0f} %'))
        ax.set_axisbelow(True)
        ax.grid(axis='y',color='#dfe6ef')
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,pad=7,colors='#405570')
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.075,.869),frameon=False,ncol=2)
    fig.text(.085,.042,'Les cinq comparaisons portent sur le même historique. Couverture à 5 minutes partielle avec repli journalier.',size=10,color='#415772')
    fig.savefig(OUT/'comparison.png',dpi=145)
    plt.close(fig)
    fig,axes=plt.subplots(5,2,sharex=True,sharey='col',figsize=(14,11))
    fig.patch.set_facecolor('#f6f8fc')
    fig.subplots_adjust(left=.115,right=.965,top=.875,bottom=.09,hspace=.14,wspace=.145)
    fig.text(.065,.95,'Rendement et drawdown aux clôtures selon le capital initial',size=18,color='#142e46',weight='bold')
    for i,k in enumerate(CAPITALS):
        axes[i,0].set_ylabel(labels[i],rotation=0,ha='right',va='center',labelpad=10,weight='bold',color='#142e46')
        for case in palette:
            s=curves[f'{k}-{case}']
            for ax,line in zip(axes[i],[100*(s/k-1),100*(s/s.cummax()-1)]):
                ax.plot(line.index,line,lw=1.35,color=palette[case],label=names[case])
        for ax in axes[i]:
            ax.grid(axis='y',color='#dfe6ef')
            ax.spines[:].set_visible(False)
            ax.tick_params(length=0,pad=5,colors='#405570')
            ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:.0f} %'))
            ax.xaxis.set_major_locator(YearLocator())
            ax.xaxis.set_major_formatter(DateFormatter('%Y'))
            ax.set_xlim(curves.index[0],curves.index[-1])
    for ax,title in zip(axes[0],['Rendement cumulé','Perte depuis le sommet']):
        ax.set_title(title,loc='left',weight='bold',size=11,color='#142e46')
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.055,.938),ncol=2,frameon=False)
    fig.text(.065,.025,'Aucune remise à zéro annuelle. Le DD maximal du tableau comprend aussi les observations intrajournalières disponibles.',color='#415772')
    fig.savefig(OUT/'curves.png',dpi=125)
    plt.close(fig)


def overlap():
    """Compare actual entry identities and relative priorities across initial capitals."""
    data={}
    for k in CAPITALS:
        log=pd.read_csv(folder(k,'T3')/'priorities.csv')
        for case in ('T0','T3'):
            priority=log.set_index(['signal','symbol'],verify_integrity=True)['base' if case=='T0' else 'priority']
            first=priority[priority==1].reset_index().set_index('signal').symbol
            fills=pd.read_csv(folder(k,case)/'events.csv',usecols=['symbol','time','event'])
            buys=fills[fills.event=='BUY_FILL']
            entries=set(zip(buys.time,buys.symbol))
            assert len(entries)==len(buys)
            data[k,case]=(priority,first,entries)
    stats=[]
    for case in ('T0','T3'):
        for lo,hi in combinations(CAPITALS,2):
            a,x,low=data[lo,case]
            b,y,high=data[hi,case]
            changed=a.ne(b.reindex(a.index))
            changed_first=x.ne(y.reindex(x.index))
            if case=='T0':
                assert not changed.any()
            stats.append(dict(case=case,low=lo,high=hi,rank_changes=changed.sum(),
                different_first=changed_first.sum(),common=len(low&high),union=len(low|high),
                entry_overlap_pct=100*len(low&high)/len(low|high)))
    return pd.DataFrame(stats)


def main():
    refs.archive.verify(p3.read(OUT/'plan.json')['sources'])
    slate=p3.load_expectations()
    prices=pd.read_parquet(p3.PRICES)
    rows=[]; years=[]; deltas=[]; curves={}
    for k in CAPITALS:
        pair=[]
        for case in ('T0','T3'):
            r=load(k,case,slate,prices)
            pair.append(r)
            rows.append(r[0]);years.extend(r[1])
            curves[f'{k}-{case}']=r[2]
            print(k,case,'validated',flush=True)
        diff=compare(k,*pair)
        for key in ['worst5pct_63','longest_underwater']:
            diff[key+'_delta']=pair[1][0][key]-pair[0][0][key]
        deltas.append(diff)
    table=pd.DataFrame(rows)
    annual=pd.DataFrame(years)
    difference=pd.DataFrame(deltas)
    capital=pd.DataFrame(curves)
    assert capital.shape==(1444,10) and capital.notna().all().all()
    table.to_csv(OUT/'comparison.csv',index=False)
    difference.to_csv(OUT/'differences.csv',index=False)
    annual.to_csv(OUT/'annual.csv',index=False)
    capital.to_csv(OUT/'daily.csv')
    overlap().to_csv(OUT/'overlap.csv',index=False)
    a=annual.set_index(['capital','year','case'])
    contrasts=a.xs('T3',level='case').select_dtypes('number')-a.xs('T0',level='case').select_dtypes('number')
    contrasts.to_csv(OUT/'annual-differences.csv')
    print(table[['initial','case','final','return_pct','dd_pct','win_pct','n','exposure_pct','window_pct','worst5pct_63']].round(3).to_string(index=False))
    print(difference.round(3).to_string(index=False))
    print(contrasts.return_pct.unstack('year').round(2))
    print(contrasts.dd_pct.unstack('year').round(2))
    draw(table,capital)
    atomic_json(OUT/'validation.json',dict(status='PASS',cases=len(table),sessions=len(capital)-1,
        signal_count=len(slate),max_cash_error=float(table.cash_error.max()),comparisons=int(len(difference)),
        better_returns=int((difference.return_pct_delta_pp>0).sum()),
        smaller_dd=int((difference.dd_pct_delta_pp>0).sum()),both=int(difference.both_better.sum()),
        results=digest(OUT/'comparison.csv')))


if __name__=='__main__':
    main()
