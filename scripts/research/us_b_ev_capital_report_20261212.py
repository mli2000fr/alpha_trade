"""Reconcile each run, report capital sensitivity and matched trade effects."""
from copy import deepcopy
from unittest.mock import patch
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scripts.research import us_b_results_20261212 as metrics
from scripts.research.us_b_reconcile_20261212 import check
from scripts.research.us_b_ev_capital_20261212 import ROOT, ORIGINAL, CAPITALS, SIGNALS, folder, archive, atomic_json, digest


def verify_inputs(k,case):
    p = folder(k,case)
    expected = deepcopy(archive.read(ORIGINAL/'B/protocol.json'))
    expected['config']['initial_equity'] = k
    expected['config']['risk_config']['account_equity'] = k
    expected['config']['exec_config']['simulated_account_equity'] = k
    expected['signal_hash'] = digest(SIGNALS[case])
    if archive.read(p/'protocol.json')!=expected:
        raise ValueError(f'Unexpected setting {k} {case}')


def load(k,case):
    verify_inputs(k,case)
    path = folder(k,case)
    if k==4000:
        balance = archive.read(path/'balance-check.json')
    else:
        balance = check(path)
    # Keep prior archives read-only, save all price receipts beside this report.
    def receipt(_,data):
        atomic_json(ROOT/f'prices-{k}-{case}.json',data)
    with patch.object(metrics,'ROOT',path.parent),patch.object(metrics,'atomic_json',receipt):
        curve,trades,fills,report = metrics.read_case(case)
    if balance['sessions']!=1443 or balance['error_usd']>1e-6 or len(curve)!=112194:
        raise ValueError('Coverage or ledger')
    if not np.allclose(fills.price*fills.quantity*.0008,fills.costs,rtol=0,atol=1.e-8):
        raise ValueError('Costs')
    row = metrics.summary(case,curve,trades,k)
    if not np.isclose(row['dd_pct'],report['max_drawdown_pct'],atol=.00001,rtol=0):
        raise ValueError('DD mismatch')
    daily = curve.equity.groupby(curve.index.normalize()).last()
    row.update(window_pct=100*(daily.loc['2025-04-08']/daily.loc['2024-11-26']-1),
        fees=report['costs'],interest=report['margin_interest'],purchases=report['num_buys'],
        fallback=report['protection_resolution']['fallback_symbol_sessions'],
        budget_exclusions=report['budget_exclusions'],stops=int(trades.exit_reason.str.startswith('STOP').sum()),
        symbols=trades.symbol.nunique(),cash_error_usd=balance['error_usd'])
    years = []
    initial = k
    for year,c in curve.groupby(curve.index.year):
        t = trades.loc[trades.exit_date.dt.year.eq(year)]
        years.append(dict(capital=k,year=year,**metrics.summary(case,c,t,initial)))
        initial = c.equity.iloc[-1]
    return row,years,daily,trades.set_index(['symbol','entry_date'],verify_integrity=True)


def compare(k,base,other):
    row,_,daily,b = base
    alt,_,daily_alt,r = other
    if not daily.index.equals(daily_alt.index):
        raise ValueError('Clocks differ')
    common = b.join(r,how='inner',lsuffix='_B',rsuffix='_R')
    per_b = common.pnl_B/common.quantity_B
    per_r = common.pnl_R/common.quantity_R
    size = ((common.quantity_R-common.quantity_B)*(per_r+per_b)/2).sum()
    price = ((per_r-per_b)*(common.quantity_R+common.quantity_B)/2).sum()
    unique = r.loc[~r.index.isin(b.index),'pnl'].sum()-b.loc[~b.index.isin(r.index),'pnl'].sum()
    closed = r.pnl.sum()-b.pnl.sum()
    if not np.isclose(closed,size+price+unique,atol=1.e-7,rtol=0):
        raise ValueError('Attribution')
    delta = dict(capital=k,final_delta=alt['final']-row['final'],common=len(common),
        different_qty=int(common.quantity_R.ne(common.quantity_B).sum()),closed_delta=closed,
        size_effect=size,price_effect=price,unshared=unique,
        open_and_interest=alt['final']-row['final']-closed,
        both_better=bool(alt['return_pct']>row['return_pct'] and alt['dd_pct']>row['dd_pct']))
    for key in ['return_pct','dd_pct','close_dd_pct','win_pct','exposure_pct','window_pct','worst20_pct']:
        delta[key+'_delta_pp']=alt[key]-row[key]
    return delta


def charts(table,capital):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    palette = {'B':'#2454AC','RERANK':'#007965'}
    names = {'B':'B témoin','RERANK':'B reclassé par espérance'}
    fig,axes = plt.subplots(2,1,figsize=(11.5,7.5),sharex=True)
    idx = np.arange(len(CAPITALS))
    for i,(axis,key,label) in enumerate(zip(axes,['return_pct','dd_pct'],['Rendement cumulé','Drawdown maximal intrajournalier'])):
        for case,off in [('B',-.19),('RERANK',.19)]:
            values = table[table.case.eq(case)].set_index('initial').loc[list(CAPITALS),key]
            bars = axis.bar(idx+off,values,.36,label=names[case],color=palette[case])
            labels = [f'{z:+.1f} %'.replace('.',',').replace('-','−') for z in values]
            axis.bar_label(bars,labels,padding=4,fontsize=9)
        axis.set_title(label,loc='left',fontsize=12,fontweight='bold',pad=10)
        axis.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:g} %'))
        axis.set_axisbelow(True)
        axis.grid(axis='y',alpha=.2)
        axis.spines[['right','top','left']].set_visible(False)
        axis.margins(y=.19)
    axes[-1].set_xticks(idx,[f'{n:,} $'.replace(',',' ') for n in CAPITALS])
    axes[-1].set_xlabel('Capital de départ',labelpad=9)
    fig.suptitle('Effet du capital sur les deux classements de B',x=.065,ha='left',fontsize=17,fontweight='bold')
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.055,.94),frameon=False,ncol=2)
    fig.text(.064,.015,'4 janvier 2021 – 1er octobre 2026   •   Actions entières, mêmes signaux et frais   •   Couverture intrajournalière partielle',fontsize=9)
    fig.tight_layout(rect=(0,.04,1,.93),h_pad=2)
    fig.savefig(ROOT/'comparison.png',dpi=145)
    plt.close(fig)
    fig,axes = plt.subplots(3,2,figsize=(13,10),sharex=True)
    for ax,k in zip(axes.flat,CAPITALS):
        for case in SIGNALS:
            values = 100*(capital[f'{k}-{case}']/k-1)
            ax.plot(values.index,values,color=palette[case],label=names[case],lw=1.35)
        ax.axhline(0,color='#707985',lw=.8)
        ax.grid(alpha=.15)
        ax.spines[['top','right']].set_visible(False)
        ax.set_title(f'{k:,} $'.replace(',',' '),loc='left',fontweight='bold')
        ax.tick_params(labelbottom=True)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:g} %'))
    axes[-1,-1].axis('off')
    axes[-1,-1].legend(*axes[0,0].get_legend_handles_labels(),loc='center left',frameon=False,fontsize=13)
    fig.suptitle('Rendement cumulé aux clôtures selon le capital de départ',fontsize=17,fontweight='bold')
    fig.tight_layout()
    fig.savefig(ROOT/'curves.png',dpi=135)
    plt.close(fig)


def main(values=CAPITALS):
    archive.verify(archive.read(ROOT/'plan.json')['sources'])
    rows,years,dates,deltas = [],[],{},[]
    for k in values:
        pair = []
        for case in SIGNALS:
            result = load(k,case)
            pair.append(result)
            rows.append(result[0])
            years.extend(result[1])
            dates[f'{k}-{case}'] = result[2]
        deltas.append(compare(k,*pair))
    table = pd.DataFrame(rows)
    print(table[['initial','case','final','return_pct','dd_pct','win_pct','n','exposure_pct','window_pct']].round(3).to_string(index=False))
    if tuple(values)!=CAPITALS:
        return
    capital = pd.DataFrame(dates)
    table.to_csv(ROOT/'comparison.csv',index=False)
    pd.DataFrame(deltas).to_csv(ROOT/'differences.csv',index=False)
    pd.DataFrame(years).to_csv(ROOT/'annual.csv',index=False)
    capital.to_csv(ROOT/'daily.csv')
    charts(table,capital)
    atomic_json(ROOT/'validated.json',dict(status='PASS',cases=len(rows),sessions=len(capital),
        max_cash_error=table.cash_error_usd.max(),source=digest(ROOT/'plan.json'),
        output=digest(ROOT/'comparison.csv'),daily_sha256=digest(ROOT/'daily.csv')))


if __name__=='__main__':
    main(tuple(map(int,sys.argv[1:])) or CAPITALS)
