"""Reconcile C cash flows and compare annual performance, drawdowns and transaction sets."""
from scripts.research.us_c_ev_20261212 import (
    CASES, OUT, REF, SOURCE, STATE, read, pd, np, digest, driver, atomic_json)
from scripts.research.us_b_reconcile_20261212 import check

LABELS=['Profil C témoin','Reclassement permanent','Espérance positive','Reclassement en alerte']
COLORS=['#2546A2','#008265','#C35D0D','#8537A6']


def dd(series,initial):
    a=np.r_[initial,series.to_numpy()]
    return 100*(a/np.maximum.accumulate(a)-1)[1:]


def measure(case):
    path=OUT/case
    status=read(path/'verified.json')
    assert status['result']=='PASS' and status['states']==digest(STATE)
    assert status['signals']==digest(SOURCE if case=='T0' else OUT/f'{case}.parquet')
    budget=pd.read_csv(path/'budget.csv',parse_dates=['signal_date'])
    states=pd.read_parquet(STATE)
    assert (budget.target==budget.signal_date.map(states.target)).all()
    assert (budget.final_quantity<=budget.native_quantity).all()
    assert (budget.signal_date<pd.to_datetime(budget.time,utc=True).dt.tz_localize(None).dt.normalize()).all()
    balance=check(path)
    daily=pd.read_csv(path/'daily.csv',index_col=0,parse_dates=True).equity
    daily.index=pd.to_datetime(daily.index,utc=True).tz_localize(None)
    result=read(path/'report.json')
    curve=pd.read_parquet(path/'curve.parquet').set_index('timestamp')
    trades=pd.read_csv(path/'trades.csv')
    assert len(daily)==1443 and len(trades)==result['closed_lot_trades']
    np.testing.assert_allclose(daily.iloc[-1],result['final_equity'])
    trough=dd(curve.equity,4000).argmin()
    np.testing.assert_allclose(dd(curve.equity,4000)[trough],result['max_drawdown_pct'])
    row={k:result[k] for k in ['final_equity','return_pct','max_drawdown_pct','closed_lot_trades','win_pct',
        'winners','losers','costs','average_winning_pnl','average_losing_pnl','average_gross_capital']}
    row.update(case=case,exposure_pct=100*result['average_gross_equity_ratio'],close_dd=dd(daily,4000).min(),
               dd_trough=str(curve.index[trough].date()),coverage_gaps=len(result['coverage_gaps']),
               stops=int(trades.exit_reason.str.startswith('STOP').sum()),open_end=balance['latest_positions'],
               max_cash_error=balance['error_usd'],interest=balance['interest'])
    years=[]
    start=4000.
    for year,series in daily.groupby(daily.index.year):
        during=curve[curve.index.year==year]
        closed=trades[pd.to_datetime(trades.exit_date,utc=True).dt.year==year]
        years.append(dict(case=case,year=year,start=start,end=series.iloc[-1],
            return_pct=100*(series.iloc[-1]/start-1),max_drawdown_pct=dd(during.equity,start).min(),
            closed=len(closed),win_pct=100*(closed.pnl>0).mean(),
            exposure_pct=100*(during.gross/during.equity).mean()))
        start=series.iloc[-1]
    return row,years,daily,trades.set_index(['symbol','entry_date'],verify_integrity=True)


def attribution(ref,t):
    shared=ref.join(t,how='inner',lsuffix='_0',rsuffix='_v')
    qty=(shared.quantity_v-shared.quantity_0)*(shared.pnl_v/shared.quantity_v+shared.pnl_0/shared.quantity_0)/2
    unit=(shared.pnl_v/shared.quantity_v-shared.pnl_0/shared.quantity_0)*(shared.quantity_v+shared.quantity_0)/2
    unique=t.loc[~t.index.isin(ref.index)].pnl.sum()-ref.loc[~ref.index.isin(t.index)].pnl.sum()
    np.testing.assert_allclose(qty.sum()+unit.sum()+unique,t.pnl.sum()-ref.pnl.sum(),atol=1.e-6)
    return dict(common=len(shared),different_sizes=int((shared.quantity_v!=shared.quantity_0).sum()),
                size_usd=qty.sum(),unit_usd=unit.sum(),unique_delta_usd=unique,closed_delta=t.pnl.sum()-ref.pnl.sum())


def draw(daily):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.ticker import FuncFormatter
    fig,(top,bot)=plt.subplots(2,1,figsize=(13,7.7),sharex=True,gridspec_kw={'height_ratios':[2,1]})
    fig.subplots_adjust(left=.085,right=.97,bottom=.115,top=.81,hspace=.13)
    fig.patch.set_facecolor('#f6f8fc')
    fig.text(.085,.936,'Profil C   /   Reclassement par espérance de gain',size=19,weight='bold',color='#182D44')
    fig.text(.085,.889,'Janvier 2021 – 1er octobre 2026     •     4 000 $ au départ     •     SL 5 % et sortie à l’ouverture H11',size=11,color='#415772')
    for i,case in enumerate(CASES):
        s=daily[case]
        opts=dict(color=COLORS[i],lw=1.65 if i!=0 else 2.2,alpha=.94,ls='--' if i==3 else '-')
        top.plot(s.index,s,**opts,label=case+'    '+LABELS[i])
        bot.plot(s.index,dd(s,4000.),**opts)
    for ax in [top,bot]:
        ax.grid(axis='y',color='#e0e5eb')
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,pad=7,colors='#405570')
        ax.set_xlim(daily.index[0],daily.index[-1])
    top.axhline(4000,color='#8799AE',ls=':',lw=1)
    top.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:,.0f} $'.replace(',',' ')))
    bot.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:.0f} %'))
    bot.xaxis.set_major_locator(mdates.YearLocator())
    bot.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    top.legend(loc='lower left',bbox_to_anchor=(0,1.005,1,.08),ncol=4,mode='expand',frameon=False,fontsize=10)
    fig.text(.085,.031,'Capital et drawdown calculés aux clôtures. Le DD maximal intrajournalier du tableau peut être plus marqué. Couverture 5 min partielle.',size=10,color='#415772')
    fig.savefig(OUT/'comparison.png',dpi=150)
    plt.close(fig)


def main():
    driver.archive.verify(read(OUT/'selection.json')['inputs'])
    rows=[]; annual=[]; curves={}; trades={}
    for case in CASES:
        row,years,curves[case],trades[case]=measure(case)
        annual.extend(years)
        rows.append(row)
    s=pd.DataFrame(rows).set_index('case')
    prices=pd.DataFrame(curves)
    assert prices.notna().all().all()
    pd.testing.assert_series_equal(prices.T0,pd.read_csv(REF/'equity-daily.csv',index_col=0,parse_dates=True).equity,
                                   check_names=False,check_freq=False)
    first=pd.read_parquet(OUT/'audit.parquet').query('alert and order != rank').trade_date.min()
    assert np.allclose(prices.T0.loc[:first],prices.T3.loc[:first],rtol=0,atol=1e-8)
    effects=pd.DataFrame({c:attribution(trades['T0'],trades[c]) for c in CASES[1:]}).T
    prices.to_csv(OUT/'daily.csv')
    s.to_csv(OUT/'comparison.csv')
    effects.to_csv(OUT/'attribution.csv')
    years=pd.DataFrame(annual)
    years.to_csv(OUT/'annual.csv',index=False)
    print(s.round(3).to_string())
    print(years.pivot(index='year',columns='case',values='return_pct').round(2))
    print(effects.round(2))
    draw(prices)
    atomic_json(OUT/'validation.json',dict(status='PASS',cases=CASES,sessions=len(prices),
        same_before_first_alert=str(first.date()),max_cash_error=float(s.max_cash_error.max())))

if __name__=='__main__':main()
