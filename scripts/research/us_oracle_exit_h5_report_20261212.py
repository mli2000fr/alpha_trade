"""Reconcile P1 and distinguish the exit-price effect from later changes in allocation."""
from scripts.research.us_oracle_exit_h5_20261212 import (
    OUT, REF, CASES, STATE, read, pd, np, digest, atomic_json)
from scripts.research.us_c_ev_report_20261212 import dd,attribution

REASON='ORACLE_H5_OPEN6'
LABELS=['Témoin','Sortie hors TOP10 %','Sortie hors TOP20 %']
COLORS=['#2345A0','#007C62','#C55411']


def measure(case):
    p=OUT/case
    profile,threshold=CASES[case]
    meta=read(p/'verified.json')
    assert meta['status']=='PASS' and meta['profile']==profile and meta['rank_limit']==threshold
    assert meta['signals']==read(REF[profile]/'protocol.json')['signal_hash']
    if profile=='C':
        receipts=pd.read_csv(p/'budget.csv',parse_dates=['signal_date'])
        states=pd.read_parquet(STATE)
        assert receipts.target.eq(receipts.signal_date.map(states.target)).all()
        assert receipts.final_quantity.le(receipts.native_quantity).all()
    daily=pd.read_csv(p/'daily.csv',index_col=0,parse_dates=True).equity
    daily.index=pd.to_datetime(daily.index,utc=True).tz_localize(None)
    result=read(p/'report.json')
    curve=pd.read_parquet(p/'curve.parquet').set_index('timestamp')
    trades=pd.read_csv(p/'trades.csv')
    assert len(daily)==1443 and len(trades)==result['closed_lot_trades']
    np.testing.assert_allclose(daily.iloc[-1],result['final_equity'])
    trough=dd(curve.equity,4000).argmin()
    np.testing.assert_allclose(dd(curve.equity,4000)[trough],result['max_drawdown_pct'])
    row={k:result[k] for k in ['final_equity','return_pct','max_drawdown_pct','closed_lot_trades','win_pct',
        'winners','losers','costs','average_winning_pnl','average_losing_pnl','average_gross_capital']}
    row.update(case=case,exposure_pct=100*result['average_gross_equity_ratio'],close_dd=dd(daily,4000).min(),
               dd_trough=str(curve.index[trough].date()),coverage_gaps=len(result['coverage_gaps']),
               stops=int(trades.exit_reason.str.startswith('STOP').sum()),open_end=meta['balance']['latest_positions'],
               max_cash_error=meta['balance']['error_usd'],interest=meta['balance']['interest'])
    entry=daily.index.get_indexer(pd.to_datetime(trades.entry_date,utc=True).dt.tz_localize(None).dt.normalize())
    exit_=daily.index.get_indexer(pd.to_datetime(trades.exit_date,utc=True).dt.tz_localize(None).dt.normalize())
    assert (entry>=0).all() and (exit_>=entry).all()
    relevant=exit_-entry>=5
    h5=trades[relevant].copy()
    h5['day']=daily.index[entry[relevant]+4]
    matrix=pd.read_parquet(OUT/f'{profile}-ranks.parquet')
    h5['rank']=[matrix.at[d,s] for d,s in zip(h5.day,h5.symbol)]
    expected=(h5['rank']>threshold)&(threshold>0)
    assert h5.exit_reason.eq(REASON).eq(expected).all()
    assert expected.sum()==trades.exit_reason.eq(REASON).sum()
    row.update(early=int(expected.sum()),reviews=len(h5),missing=int(h5['rank'].isna().sum()),
               normal=int(trades.exit_reason.eq('HORIZON_OPEN').sum()),
               early_pnl=h5.loc[expected,'pnl'].sum(),early_wins=int((h5.loc[expected,'pnl']>0).sum()))
    period=daily.loc['2024-11-26':'2025-04-08']
    row.update(window_pct=100*(period.iloc[-1]/period.iloc[0]-1),
               window_closing_dd=dd(period,period.iloc[0]).min())
    assert row['stops']+row['normal']+row['early']==len(trades)
    years=[]
    start=4000.
    for year,series in daily.groupby(daily.index.year):
        during=curve[curve.index.year==year]
        closed=trades[pd.to_datetime(trades.exit_date,utc=True).dt.year==year]
        years.append(dict(case=case,year=year,start=start,end=series.iloc[-1],
            return_pct=100*(series.iloc[-1]/start-1),max_drawdown_pct=dd(during.equity,start).min(),
            closed=len(closed),win_pct=100*(closed.pnl>0).mean(),early=int(closed.exit_reason.eq(REASON).sum()),
            exposure_pct=100*(during.gross/during.equity).mean()))
        start=series.iloc[-1]
    return row,years,daily,trades.set_index(['symbol','entry_date'],verify_integrity=True)


def draw(prices):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.ticker import FuncFormatter
    fig,axes=plt.subplots(2,2,figsize=(14,8),sharex=True,sharey='row',gridspec_kw={'height_ratios':[1.8,1]})
    fig.subplots_adjust(left=.077,right=.977,bottom=.113,top=.76,hspace=.095,wspace=.065)
    fig.patch.set_facecolor('#f6f8fc')
    fig.text(.077,.94,'Faut-il vendre à H6 si le titre sort du haut du classement Oracle ?',size=18,weight='bold',color='#182D44')
    fig.text(.077,.895,'Janvier 2021 – 1er octobre 2026     •     4 000 $ au départ     •     Stop 5 %     •     Échéance normale à l’ouverture H11',size=11,color='#415772')
    for i,case in enumerate(CASES):
        top,bot=axes[:,i//3]
        s=prices[case]
        j=i%3
        opts=dict(color=COLORS[j],lw=1.6 if j else 2.15,alpha=.94)
        top.plot(s.index,s,**opts,label=LABELS[j])
        bot.plot(s.index,dd(s,4000),**opts)
    for ax in axes.ravel():
        ax.grid(axis='y',color='#e0e5eb')
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,pad=7,colors='#405570')
        ax.set_xlim(pd.Timestamp('2021-01-01'),prices.index[-1])
    for top,bot in axes.T:
        top.axhline(4000,color='#8799AE',ls=':',lw=1)
        top.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:,.0f} $'.replace(',',' ')))
        bot.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:.0f} %'))
        bot.xaxis.set_major_locator(mdates.YearLocator())
        bot.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    axes[0,0].set_title('B   /   TOP10 LONG',loc='left',pad=10,weight='bold',color='#223852')
    axes[0,1].set_title('C   /   Q051 avec budget de volatilité 25 % ou 20 %',loc='left',pad=10,weight='bold',color='#223852')
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.071,.879),ncol=3,frameon=False,fontsize=11)
    fig.text(.077,.03,'Capital et drawdown calculés aux clôtures. Le DD maximal du tableau inclut les observations intrajournalières disponibles. Couverture 5 min partielle.',size=10,color='#415772')
    fig.savefig(OUT/'comparison.png',dpi=140)
    plt.close(fig)


def main():
    rows=[]; annual=[]; curves={}; trades={}; effects={}
    for case,(profile,threshold) in CASES.items():
        row,years,curves[case],trades[case]=measure(case)
        rows.append(row)
        annual.extend(years)
        if threshold:
            ref='T0' if profile=='B' else 'T3'
            x=trades[case]
            first=pd.Timestamp(x.loc[x.exit_reason.eq(REASON),'exit_date'].min()).tz_localize(None).normalize()
            np.testing.assert_allclose(curves[case].loc[curves[case].index<first],curves[ref].loc[curves[ref].index<first],atol=1.e-8,rtol=0.)
            effects[case]=attribution(trades[ref],x)
            pair=x[x.exit_reason.eq(REASON)].join(trades[ref],how='inner',lsuffix='_early',rsuffix='_ref')
            pair.to_csv(OUT/f'{case}-matched.csv')
            effects[case].update(first=str(first.date()),early_common=len(pair),
                stops_if_kept=int(pair.exit_reason_ref.str.startswith('STOP').sum()),
                matched_earlier_better=int((pair.exit_price_early>pair.exit_price_ref).sum()))
    s=pd.DataFrame(rows).set_index('case')
    prices=pd.DataFrame(curves)
    assert prices.notna().all().all()
    prices.to_csv(OUT/'daily.csv')
    s.to_csv(OUT/'comparison.csv')
    effects=pd.DataFrame(effects).T
    effects.to_csv(OUT/'attribution.csv')
    years=pd.DataFrame(annual)
    years.to_csv(OUT/'annual.csv',index=False)
    print(s.round(3).to_string())
    print(years.pivot(index='year',columns='case',values='return_pct').round(2))
    print(effects.to_string())
    draw(prices)
    atomic_json(OUT/'validation.json',dict(status='PASS',cases=CASES,sessions=len(prices),
        max_cash_error=float(s.max_cash_error.max())))

if __name__=='__main__':main()
