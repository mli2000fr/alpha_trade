"""Reconcile P2, check sizing against the actual fills and compare to verified P1 controls."""
from scripts.research.us_gap_size_20261212 import (
    BASE, OUT, MODES, STATE, read, pd, np, atomic_json, prepare, digest, signals)
from scripts.research.us_drawdown_screen_20261212 import stats
from scripts.research.us_c_ev_report_20261212 import dd, attribution

LABELS=['Témoin','Plafond adapté au titre','Plafond uniforme du jour']
COLORS=['#15459B','#008567','#BE510F']


def verify_sizing(path,profile,mode,table,events):
    log=pd.read_csv(path/'sizing.csv',parse_dates=['entry'])
    log=log.merge(table,on=['entry','symbol'],validate='one_to_one',how='left')
    assert log.observations.eq(60).all()
    np.testing.assert_allclose(log.scale,log[mode],atol=1.e-12)
    assert (log.trade_date<log.entry).all()
    assert (log.final<=log.before).all() and (log.final<=log.cap).all()
    cap=log.equity*.2*log.scale/log.price
    assert (cap-log.cap).between(-1.e-8,1+1.e-8).all()
    assert (log.final[log.before<=log.cap]==log.before[log.before<=log.cap]).all()
    fills=events[events.event=='BUY_FILL'].copy()
    fills['entry']=pd.to_datetime(fills.time,utc=True).dt.tz_localize(None).dt.normalize()
    actual=fills.merge(log[log.final>0],how='outer',on=['entry','symbol'],validate='one_to_one')
    assert (actual.quantity==actual.final).all()
    np.testing.assert_allclose(actual.price_x,actual.price_y)
    assert (pd.to_datetime(actual.signal_date)==actual.trade_date).all()
    if profile=='C':
        budget=pd.read_csv(path/'budget.csv',parse_dates=['signal_date'])
        states=pd.read_parquet(STATE)
        assert budget.target.eq(budget.signal_date.map(states.target)).all()
        assert budget.final_quantity.le(budget.native_quantity).all()
        chk=budget[budget.final_quantity>0].merge(log,how='outer',left_on=['signal_date','symbol'],
                 right_on=['trade_date','symbol'],validate='one_to_one')
        assert chk.final_quantity.eq(chk.before).all()
    return dict(reduced=int((log.before>log.final).sum()),cancelled=int(log.final.eq(0).sum()),
                calls=len(log),first_cut=log.loc[log.final<log.before,'entry'].min())


def measure(case,table):
    profile=case[0]
    mode=MODES[int(case[1])]
    path=BASE[profile] if mode=='baseline' else OUT/case
    meta=read(path/'verified.json')
    assert meta['status']=='PASS' and meta['signals']==digest(signals(profile))
    assert meta['balance']['error_usd']<1.e-6
    assert read(path/'protocol.json')['config']==read(BASE[profile]/'protocol.json')['config']
    daily=pd.read_csv(path/'daily.csv',index_col=0,parse_dates=True).equity
    daily.index=pd.to_datetime(daily.index,utc=True).tz_localize(None)
    curve=pd.read_parquet(path/'curve.parquet').set_index('timestamp')
    result=read(path/'report.json')
    t=pd.read_csv(path/'trades.csv')
    e=pd.read_csv(path/'events.csv')
    assert len(daily)==1443 and len(t)==result['closed_lot_trades']
    assert set(t.exit_reason)<={'STOP','STOP_GAP','HORIZON_OPEN'}
    np.testing.assert_allclose(daily.iloc[-1],result['final_equity'])
    drawdown=dd(curve.equity,4000)
    np.testing.assert_allclose(drawdown.min(),result['max_drawdown_pct'])
    s=pd.concat([pd.Series([4000.],index=[pd.Timestamp('2021-01-01')]),daily])
    risk=stats(s)
    assert risk['windows']==1381 and risk['tail_windows']==70
    ii=daily.index.get_indexer(pd.to_datetime(t.entry_date,utc=True).dt.tz_localize(None).dt.normalize())
    jj=daily.index.get_indexer(pd.to_datetime(t.exit_date,utc=True).dt.tz_localize(None).dt.normalize())
    assert min(ii)>=0 and min(jj-ii)>=0 and (jj-ii<=10).all()
    assert ((jj-ii)[t.exit_reason=='HORIZON_OPEN']==10).all()
    g=t.exit_reason.eq('STOP_GAP')
    excess=(.95*t.entry_price-t.exit_price).clip(lower=0)*t.quantity
    notional=t.entry_price*t.quantity
    at_open=pd.to_datetime(t.exit_date,utc=True).dt.tz_convert('America/New_York').dt.strftime('%H:%M').eq('09:30')
    overnight=g & at_open & (jj>ii)
    tagged=t.assign(entry=daily.index[ii],extra=excess,at_session_open=overnight,notional=notional)
    tagged=tagged.merge(table[['entry','symbol','tail','individual']],on=['entry','symbol'],
                        how='left',validate='one_to_one')
    assert tagged.individual.notna().all()
    tagged.to_csv(OUT/f'{case}-trades.csv',index=False)
    by_risk=tagged.groupby(tagged.individual.lt(1)).apply(
        lambda x:pd.Series(dict(trades=len(x),gaps=x.at_session_open.sum(),
            extra=x.extra[x.at_session_open].sum(),excess_bp=1.e4*x.extra[x.at_session_open].sum()/x.notional.sum(),
            net=x.pnl.sum(),win_rate=100*x.pnl.gt(0).mean())))
    by_risk.to_csv(OUT/f'{case}-groups.csv',index_label='flagged')
    w=daily.loc['2024-11-26':'2025-04-08']
    underwater=s.lt(s.cummax()-1.e-8)
    row={k:result[k] for k in ['final_equity','return_pct','max_drawdown_pct','closed_lot_trades','win_pct',
        'winners','losers','costs','average_winning_pnl','average_losing_pnl','average_gross_capital']}
    row.update(case=case,exposure_pct=100*result['average_gross_equity_ratio'],close_dd=risk['dd'],
        worst5pct_63=risk['bad_63'],underwater_sessions=int(underwater.groupby((~underwater).cumsum()).sum().max()),
        dd_trough=str(curve.index[drawdown.argmin()].date()),coverage_gaps=len(result['coverage_gaps']),
        open_end=meta['balance']['latest_positions'],max_cash_error=meta['balance']['error_usd'],
        stops=int(t.exit_reason.str.startswith('STOP').sum()),gap_stops=int(g.sum()),
        gap_rate=100*g.mean(),excess_usd=excess[g].sum(),excess_bp=1.e4*excess[g].sum()/notional.sum(),
        night_stops=int(overnight.sum()),night_rate=100*overnight.mean(),night_usd=excess[overnight].sum(),
        night_bp=1.e4*excess[overnight].sum()/notional.sum(),
        gap_pnl=t.pnl[g].sum(),window_pct=100*(w.iloc[-1]/w.iloc[0]-1),
        reduced=0,cancelled=0,buy_count=int(e.event.eq('BUY_FILL').sum()))
    if mode!='baseline':
        pd.testing.assert_frame_equal(table,pd.read_parquet(path/'ex_ante.parquet'))
        row.update(verify_sizing(path,profile,mode,table,e))
    years=[]
    start=4000.
    for year,series in daily.groupby(daily.index.year):
        during=curve[curve.index.year==year]
        closed=pd.to_datetime(t.exit_date,utc=True).dt.year==year
        years.append(dict(case=case,year=year,start=start,end=series.iloc[-1],
            return_pct=100*(series.iloc[-1]/start-1),max_drawdown_pct=dd(during.equity,start).min(),
            closed=int(closed.sum()),win_pct=100*(t.pnl[closed]>0).mean(),gap_stops=int((closed&g).sum()),
            excess_usd=excess[closed&g].sum(),exposure_pct=100*(during.gross/during.equity).mean()))
        start=series.iloc[-1]
    return row,years,s,t.set_index(['symbol','entry_date'],verify_integrity=True)


def draw(prices):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.ticker import FuncFormatter
    fig,axes=plt.subplots(2,2,figsize=(14,8),sharex=True,sharey='row',gridspec_kw={'height_ratios':[1.8,1]})
    fig.subplots_adjust(left=.077,right=.977,bottom=.113,top=.76,hspace=.095,wspace=.065)
    fig.patch.set_facecolor('#f6f8fc')
    fig.text(.077,.94,'Faut-il réduire les achats après de fortes baisses nocturnes ?',size=18,weight='bold',color='#182D44')
    fig.text(.077,.895,'Janvier 2021 – 1er octobre 2026     •     4 000 $ au départ     •     Stop 5 %     •     Vente à l’ouverture H11',size=11,color='#415772')
    for i,case in enumerate(prices):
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
    for profile in BASE:
        table=prepare(profile)
        for i in range(3):
            case=f'{profile}{i}'
            row,years,curves[case],trades[case]=measure(case,table)
            rows.append(row)
            annual.extend(years)
            if i:
                ref=profile+'0'
                mask=curves[case].index<row['first_cut']
                np.testing.assert_allclose(curves[case][mask],curves[ref][mask],atol=1.e-8,rtol=0.)
                effects[case]=attribution(trades[ref],trades[case])
    s=pd.DataFrame(rows).set_index('case')
    prices=pd.DataFrame(curves)
    assert prices.notna().all().all()
    prices.to_csv(OUT/'daily.csv')
    s.to_csv(OUT/'comparison.csv')
    pd.DataFrame(effects).T.to_csv(OUT/'attribution.csv')
    years=pd.DataFrame(annual)
    years.to_csv(OUT/'annual.csv',index=False)
    print(s[['return_pct','max_drawdown_pct','win_pct','exposure_pct','gap_stops','excess_bp','worst5pct_63']].round(3))
    print(years.pivot(index='year',columns='case',values='return_pct').round(2))
    draw(prices)
    atomic_json(OUT/'validation.json',dict(status='PASS',cases=list(curves),sessions=len(prices)-1,
        max_cash_error=float(s.max_cash_error.max())))


if __name__=='__main__':
    main()
