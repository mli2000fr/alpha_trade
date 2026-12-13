"""Verify the annual ranking, identical size limits and four historical portfolios."""
from scripts.research.us_b2_ev_20261212 import (
    CASES, OUT, EV, inputs, gap, atomic_json, digest, verify_sizing)
from scripts.research.us_b_results_20261212 import summary, validate_fills
from scripts.research.us_c_ev_report_20261212 import attribution
from scripts.research.us_drawdown_screen_20261212 import stats
from scripts.research.us_b_scores_20261212 import ranked
import numpy as np
import pandas as pd


def verify_ranks():
    file,table,cmp=inputs()
    protocol=gap.read(OUT/'protocol.json')
    assert protocol['signals']==digest(file)
    assert protocol['caps']==digest(CASES['B2']/'ex_ante.parquet')
    for year in range(2021,2027):
        folder=EV/str(year)
        info=gap.read(folder/'done.json')
        assert pd.Timestamp(info['known'])<pd.Timestamp(info['check_start'])
        assert pd.Timestamp(info['check_known'])<pd.Timestamp(info['test_start'])
        assert digest(folder/'scores.parquet')==info['scores']
        assert digest(folder/'models.joblib')==info['models']
        f=pd.read_parquet(folder/'scores.parquet')
        np.testing.assert_allclose(f.ev,f.prob*f.gain-(1-f.prob)*f.loss)
        order=ranked(f[f.keep_B],'ev').rename(columns={'date':'trade_date'})
        active=cmp[(cmp.trade_date.dt.year==year)&(cmp.entry.dt.year==year)]
        j=active.merge(order,on=['trade_date','symbol'],validate='one_to_one')
        assert len(j)==len(order)==len(active) and j['rank'].eq(j.rank_ev).all()
    boundary=cmp[cmp.entry.dt.year!=cmp.trade_date.dt.year]
    assert boundary.rank_b.eq(boundary.rank_ev).all()
    return table,cmp


def measure(key,table):
    p=CASES[key]
    proto=gap.read(p/'protocol.json')
    reference=gap.read(CASES['B']/'protocol.json')
    assert all(proto[k]==reference[k] for k in ['config','inputs','target','driver'])
    signal=EV/'RERANK.parquet' if 'EV' in key else gap.signals('B')
    assert proto['signal_hash']==digest(signal)
    assert gap.read(p/'validated.json')['status']=='PASS'
    assert gap.read(p/'isolation.json')['status']=='COMPLETED'
    if key=='EV':
        cash=next(x for x in gap.read(EV/'reconciliation.json')['checks'] if x['case']=='RERANK')
    else:
        receipt=gap.read(p/'verified.json')
        assert receipt['status']=='PASS'
        cash=receipt['balance']
    assert cash['error_usd']<1.e-6
    c=pd.read_parquet(p/'curve.parquet').set_index('timestamp')
    t=pd.read_csv(p/'trades.csv',parse_dates=['exit_date'])
    daily=pd.read_csv(p/'daily.csv',index_col=0,parse_dates=True).equity
    e=pd.read_csv(p/'events.csv')
    assert len(daily)==1443 and set(t.exit_reason)<={'HORIZON_OPEN','STOP','STOP_GAP'}
    if key.startswith('B2'):
        verify_sizing(p,'B','uniform',table,e)
    fills=e[e.event.isin(['BUY_FILL','SELL_FILL'])].copy()
    fills.time=pd.to_datetime(fills.time,utc=True)
    audit=OUT/('checks-'+key)
    audit.mkdir(exist_ok=True)
    validate_fills(fills,audit)
    assert np.allclose(fills.price*fills.quantity*.0008,fills.costs)
    bought=fills[fills.event=='BUY_FILL'].copy()
    bought['entry']=bought.time.dt.tz_localize(None).dt.normalize()
    assert len(bought.merge(table,on=['entry','symbol'],validate='one_to_one'))==len(bought)
    closes=~c.index.normalize().duplicated(keep='last')
    np.testing.assert_allclose(c.loc[closes,'equity']-e[e.event=='FINANCING'].costs.values,daily,rtol=0,atol=.00001)
    c.loc[closes,'equity']=daily.to_numpy()
    result=summary(key,c,t,4000)
    r=gap.read(p/'report.json')
    np.testing.assert_allclose([result['final'],result['dd_pct'],result['win_pct']],
        [r['final_equity'],r['max_drawdown_pct'],r['win_pct']],atol=1.e-5)
    daily=pd.concat([pd.Series([4000.],index=[pd.Timestamp('2021-01-01')]),daily])
    window=daily.loc['2024-11-26':'2025-04-08']
    result.update(worst5pct_63=stats(daily)['bad_63'],fees=r['costs'],open_end=cash['latest_positions'],
        window_pct=100*(window.iloc[-1]/window.iloc[0]-1),cash_error=cash['error_usd'],
        stops=int(t.exit_reason.str.startswith('STOP').sum()),fallback=len(r['coverage_gaps']))
    initial=4000
    years=[]
    for year,curve in c.groupby(c.index.year):
        years.append(dict(year=year,**summary(key,curve,t[t.exit_date.dt.year==year],initial)))
        initial=curve.equity.iloc[-1]
    return result,years,daily,t.set_index(['symbol','entry_date'],verify_integrity=True)


def draw(prices):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter
    fig,(ax,bot)=plt.subplots(2,1,sharex=True,figsize=(12,7.6),
                                gridspec_kw={'height_ratios':[1.8,1]})
    fig.patch.set_facecolor('#f6f8fc')
    fig.subplots_adjust(left=.09,right=.965,top=.79,bottom=.115,hspace=.10)
    fig.text(.09,.933,'B2 et reclassement par espérance de gain',weight='bold',size=19,color='#142e46')
    fig.text(.09,.887,'4 000 $ au départ    •    Janvier 2021 – 1er octobre 2026    •    Même sélection LONG    •    SL 5 % et sortie à l’ouverture H11',size=10.4,color='#415772')
    labels=['B témoin','B2','B reclassé','B2 reclassé']
    for i,(name,col) in enumerate(zip(CASES,['#7b869a','#2e56ad','#c05308','#007558'])):
        s=prices[name]
        opts=dict(color=col,lw=[1.25,1.55,1.65,2.1][i])
        ax.plot(s.index,s,label=labels[i],**opts)
        bot.plot(s.index,100*(s/s.cummax()-1),**opts)
    for a in (ax,bot):
        a.set_xlim(prices.index[0],prices.index[-1])
        a.grid(axis='y',color='#dfe6ef')
        a.spines[:].set_visible(False)
        a.tick_params(length=0,pad=7,colors='#405570')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:,.0f} $'.replace(',',' ')))
    bot.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:.0f} %'))
    ax.axhline(4000,color='#8698af',ls=':',lw=1)
    fig.legend(*ax.get_legend_handles_labels(),loc='upper left',bbox_to_anchor=(.08,.87),ncol=4,frameon=False,fontsize=11)
    fig.text(.09,.028,'Capital et drawdown aux clôtures. Le DD maximal du tableau inclut les observations intrajournalières disponibles. Couverture 5 min partielle.',size=9.6,color='#415772')
    fig.savefig(OUT/'comparison.png',dpi=135)
    plt.close(fig)


def main():
    table,cmp=verify_ranks()
    rows=[]; annual=[]; curves={}; trades={}
    for key in CASES:
        row,years,curves[key],trades[key]=measure(key,table)
        rows.append(row)
        annual.extend(years)
    daily=pd.DataFrame(curves)
    assert len(daily)==1444 and daily.notna().all().all()
    first=cmp.loc[cmp.rank_b.ne(cmp.rank_ev),'entry'].min()
    np.testing.assert_allclose(daily.B2[daily.index<first],daily.B2_EV[daily.index<first])
    effects={k:attribution(trades[k],trades['B2_EV']) for k in ('B','B2','EV')}
    s=pd.DataFrame(rows).set_index('case')
    years=pd.DataFrame(annual)
    s.to_csv(OUT/'comparison.csv')
    years.to_csv(OUT/'annual.csv',index=False)
    daily.to_csv(OUT/'daily.csv')
    pd.DataFrame(effects).T.to_csv(OUT/'attribution.csv')
    draw(daily)
    print(s.round(3).to_string())
    print(years.pivot(index='year',columns='case',values='return_pct').round(2))
    print(pd.DataFrame(effects).T.round(2).to_string())
    atomic_json(OUT/'validation.json',dict(status='PASS',sessions=1443,max_cash_error=float(s.cash_error.max())))


if __name__=='__main__':
    main()
