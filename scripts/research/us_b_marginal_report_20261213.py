"""Reconcile P3 priorities against previous-day holdings and actual fills."""
from scripts.research import us_b_marginal_20261213 as test
from scripts.research import us_b_results_20261212 as metrics
from scripts.research.us_c_ev_report_20261212 import attribution
from scripts.research.us_drawdown_screen_20261212 import stats
from unittest.mock import patch
from pathlib import Path
import numpy as np
import pandas as pd

OUT=test.OUT
CASES=test.CASES


def verify(case,slates,prices,daily,fills,*,folder=None):
    p=OUT/case if folder is None else folder
    initial=test.read(p/'protocol.json')['config']['initial_equity']
    log=pd.read_csv(p/'priorities.csv',parse_dates=['signal','entry'])
    snapshots=test.read(p/'holdings.json')['rows']
    assert len(log)==len(slates) and len(snapshots)==len(daily)==1443
    log=log.merge(slates[['trade_date','symbol','ev','rank']],left_on=['signal','symbol'],
        right_on=['trade_date','symbol'],validate='one_to_one',how='left',suffixes=('','_orig'))
    assert (log['rank']==log.base).all()
    np.testing.assert_allclose(log.ev,log.ev_orig,equal_nan=True,atol=1.e-14)
    assert (log.signal<log.entry).all()
    fills=fills.copy()
    fills['entry']=fills.time.dt.tz_localize(None).dt.normalize()
    fills['delta']=fills.quantity.where(fills.event.eq('BUY_FILL'),-fills.quantity)
    inventory=fills.groupby(['entry','symbol']).delta.sum().unstack(fill_value=0)
    inventory=inventory.reindex(daily.index,fill_value=0).cumsum().shift(1,fill_value=0)
    buys=fills[fills.event=='BUY_FILL'].merge(log,on=['entry','symbol'],how='left',
                                            validate='one_to_one',sort=False)
    assert buys.priority.notna().all()
    assert buys.groupby('entry').priority.diff().dropna().gt(0).all()
    log_by_date={d:g for d,g in log.groupby('entry')}
    idx={s:i for i,s in enumerate(prices.columns)}
    for k,item in enumerate(snapshots):
        day=daily.index[k]
        assert pd.Timestamp(item['entry'])==day
        nav=daily.iloc[k-1] if k else initial
        assert abs(nav-item['equity'])<1.e-6
        actual=inventory.iloc[k]
        held=actual[actual>0].to_dict()
        assert held==item['positions']
        if day not in log_by_date:
            continue
        g=log_by_date[day].sort_values('base')
        signal=prices.index[prices.index.get_loc(day)-1]
        assert g.signal.eq(signal).all() and g.status.nunique()==1
        assert sorted(g.priority)==list(range(1,len(g)+1))
        symbols=g.symbol.tolist()+list(held)
        history=prices.loc[:signal].tail(61).to_numpy()[:,[idx[s] for s in symbols]]
        if signal.year!=day.year:
            assert g.status.eq('YEAR_BOUNDARY').all() and g.priority.eq(g.base).all()
            continue
        if not np.isfinite(history).all():
            assert g.status.eq('MISSING_HISTORY').all() and g.priority.eq(g.base).all()
            continue
        assert g.status.eq('OK').all()
        returns=history[1:]/history[:-1]-1
        w=history[-1,len(g):]*np.array(list(held.values()))/nav
        y=returns[:,len(g):]@w
        x=returns[:,:len(g)]
        if case=='T1':
            risk=x.std(axis=0,ddof=1)
        elif case=='T3':
            def downside(v):
                return np.linalg.norm(np.minimum(v,0),axis=0)/np.sqrt(len(v))
            risk=(downside(y[:,None]+.2*x)-downside(y))/.2
        else:
            # Independent calculation from component variances and covariance.
            vy=np.var(y,ddof=1)
            cov=(x-x.mean(axis=0)).T@(y-y.mean())/(len(y)-1)
            risk=(np.sqrt(vy+.4*cov+.04*np.var(x,axis=0,ddof=1))-np.sqrt(vy))/.2
        np.testing.assert_allclose(risk,g.risk,atol=1.e-10,rtol=0.)
        score=[v if v<=0 else (v/r if r>1.e-12 else np.inf) for v,r in zip(g.ev_orig,risk)]
        ranks=pd.Series(score).rank(method='first',ascending=False).to_numpy()
        if case=='T0':
            ranks=g.base.to_numpy()
        if case=='T4':
            ranks=pd.Series(ranks+g.base.to_numpy()).rank(method='first').to_numpy()
        np.testing.assert_array_equal(ranks,g.priority.to_numpy())
    return dict(changed_days=log.loc[log.base!=log.priority,'entry'].nunique(),
        changed_first=int((log.base.eq(1)&log.priority.ne(1)).sum()),
        changed_candidates=int(log.base.ne(log.priority).sum()),
        boundary=int(log.status.eq('YEAR_BOUNDARY').sum()),
        missing=int(log.status.eq('MISSING_HISTORY').sum()),
        nonincreasing=int((log.risk.le(1.e-12)&log.ev.gt(0)).sum()))


def measure(case,slates,prices):
    p=OUT/case
    design=test.read(p/'design.json')
    assert design['script']==test.digest(Path(test.__file__)) and design['prices']==test.digest(test.PRICES)
    assert design['signals']==test.digest(test.SIGNALS)
    status=test.read(p/'verified.json')
    assert status['status']=='PASS'
    with patch.object(metrics,'ROOT',OUT):
        c,t,fills,report=metrics.read_case(case)
    daily=c.equity.groupby(c.index.normalize()).last()
    daily.index=daily.index.tz_localize(None)
    controls=verify(case,slates,prices,daily,fills)
    s=pd.concat([pd.Series([4000.],index=[pd.Timestamp('2021-01-01')]),daily])
    window=s.loc['2024-11-26':'2025-04-08']
    row=metrics.summary(case,c,t,4000)
    np.testing.assert_allclose([row['final'],row['dd_pct'],row['win_pct']],
        [report['final_equity'],report['max_drawdown_pct'],report['win_pct']],rtol=0,atol=1.e-5)
    entered=daily.index.get_indexer(pd.to_datetime(t.entry_date,utc=True).dt.tz_localize(None).dt.normalize())
    exited=daily.index.get_indexer(t.exit_date.dt.tz_localize(None).dt.normalize())
    assert (entered>=0).all() and (exited>=entered).all() and (exited-entered<=10).all()
    assert (exited-entered)[t.exit_reason.eq('HORIZON_OPEN')].min()==10
    assert set(t.exit_reason)<={'HORIZON_OPEN','STOP','STOP_GAP'}
    row.update(**controls,worst5pct_63=stats(s)['bad_63'],fees=report['costs'],
        window_pct=100*(window.iloc[-1]/window.iloc[0]-1),cash_error=status['balance']['error_usd'],
        stops=int(t.exit_reason.str.startswith('STOP').sum()),fallback=len(report['coverage_gaps']),
        open_end=status['balance']['latest_positions'])
    years=[]
    start=4000.
    for year,curve in c.groupby(c.index.year):
        years.append(dict(year=year,**metrics.summary(case,curve,t[t.exit_date.dt.year==year],start)))
        start=curve.equity.iloc[-1]
    return row,years,s,t.set_index(['symbol','entry_date'],verify_integrity=True)


def draw(prices):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    fig,(ax,bot)=plt.subplots(2,1,sharex=True,figsize=(13.5,8.2),gridspec_kw={'height_ratios':[1.8,1]})
    fig.patch.set_facecolor('#f6f8fc')
    fig.subplots_adjust(left=.085,right=.97,top=.79,bottom=.115,hspace=.10)
    fig.text(.085,.935,'Faut-il tenir compte du risque pour classer les achats de B ?',weight='bold',size=19,color='#142e46')
    fig.text(.085,.89,'4 000 $ au départ    •    Janvier 2021 – 1er octobre 2026    •    Même sélection LONG    •    SL 5 % et sortie à l’ouverture H11',size=11,color='#415772')
    for i,(name,col) in enumerate(zip(CASES,['#182E53','#CC540E','#007C68','#803EB6','#2883C4'])):
        s=prices[name]
        opts=dict(color=col,lw=2.1 if i==0 else 1.55,alpha=.94,zorder=6 if i==0 else i+1)
        ax.plot(s.index,s,label=f'{name}   {test.LABELS[i]}',**opts)
        bot.plot(s.index,100*(s/s.cummax()-1),**opts)
    for a in (ax,bot):
        a.set_xlim(prices.index[0],prices.index[-1])
        a.grid(axis='y',color='#dfe6ef')
        a.spines[:].set_visible(False)
        a.tick_params(length=0,pad=7,colors='#405570')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:,.0f} $'.replace(',',' ')))
    bot.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:.0f} %'))
    ax.axhline(4000,color='#8698af',ls=':',lw=1)
    fig.legend(*ax.get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.075,.87),ncol=5,
               columnspacing=1.35,handlelength=1.8,frameon=False,fontsize=10)
    fig.text(.085,.028,'Capital et drawdown aux clôtures. Le DD maximal du tableau inclut les observations intrajournalières disponibles. Couverture 5 min partielle.',size=10,color='#415772')
    fig.savefig(OUT/'comparison.png',dpi=130)
    plt.close(fig)


def paired(curves,annual):
    """Descriptive resampling, aligned return blocks, not independent trial evidence."""
    daily=np.log(curves).diff().dropna()
    rel=daily.iloc[:,1:].sub(daily.T0,axis=0).to_numpy()
    n=len(rel)
    rng=np.random.default_rng(20261213)
    block=22
    offsets=np.arange(block)
    simulated=[]
    for _ in range(50):
        i=rng.integers(0,n,(100,(n+block-1)//block,1))
        take=((i+offsets)%n).reshape(100,-1)[:,:n]
        simulated.append(100*np.expm1(rel[take].mean(axis=1)*252))
    low,high=np.quantile(np.vstack(simulated),[.025,.975],axis=0)
    yearly=annual.pivot(index='year',columns='case',values='return_pct')
    yr_dd=annual.pivot(index='year',columns='case',values='dd_pct')
    annual_rel=100*np.expm1(rel.mean(axis=0)*252)
    return pd.DataFrame([dict(case=c,annual_relative_pct=annual_rel[i],low=low[i],high=high[i],
        better_periods=int((yearly[c]>yearly.T0).sum()),
        smaller_dd_periods=int((yr_dd[c]>yr_dd.T0).sum()),
        final_2025=curves.loc['2025-12-31',c]) for i,c in enumerate(CASES[1:])])


def main():
    slates=test.load_expectations()
    prices=pd.read_parquet(test.PRICES)
    rows=[]; years=[]; daily={}; effects={}; trades={}
    for case in CASES:
        row,annual,daily[case],trades[case]=measure(case,slates,prices)
        rows.append(row)
        years.extend(annual)
        if case!='T0':
            effects[case]=attribution(trades['T0'],trades[case])
        print(case,'validated',flush=True)
    s=pd.DataFrame(rows).set_index('case')
    annual=pd.DataFrame(years)
    curves=pd.DataFrame(daily)
    assert curves.notna().all().all() and curves.shape==(1444,5)
    curves.to_csv(OUT/'daily.csv')
    s.to_csv(OUT/'comparison.csv')
    annual.to_csv(OUT/'annual.csv',index=False)
    paired(curves,annual).to_csv(OUT/'paired.csv',index=False)
    pd.DataFrame(effects).T.to_csv(OUT/'attribution.csv')
    draw(curves)
    print(s.round(3).to_string())
    print(annual.pivot(index='year',columns='case',values='return_pct').round(2))
    print(pd.DataFrame(effects).T.round(2).to_string())
    test.atomic_json(OUT/'validation.json',dict(status='PASS',cases=CASES,sessions=1443,
        max_cash_error=float(s.cash_error.max()),slate_size=len(slates)))

if __name__=='__main__':
    main()
