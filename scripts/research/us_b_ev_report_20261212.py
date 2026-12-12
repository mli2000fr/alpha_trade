"""Verify the frozen portfolios and evaluate forecasts after the fact."""
import sys
from unittest.mock import patch
import numpy as np
import pandas as pd
from scripts.research import us_b_results_20261212 as metrics
from scripts.research.us_b_reconcile_20261212 import check
from scripts.research.us_b_ev_20261212 import (ROOT,driver,PANEL,KEY,VARIANTS,BASE,archive,
                                              atomic_json,digest,expected)


NAMES = dict(B='B témoin',RERANK='B reclassé par espérance',GATE='B reclassé, espérance positive',
             EV='Espérance sur les candidats Oracle')


def paired_days(data):
    """Descriptive uncertainty on paired signal returns, not a portfolio interval."""
    rng = np.random.default_rng(20261212)
    stats = []
    for lhs,rhs in [('Efirst','Bfirst'),('GATE','REMOVED'),('EV','B')]:
        daily = pd.concat({k:data.loc[data['keep_'+k]].groupby('date').proxy_pct.mean()
                           for k in (lhs,rhs)},axis=1).dropna()
        delta = (daily[lhs]-daily[rhs]).to_numpy()
        n = len(delta)
        samples = []
        for _ in range(20):
            starts = rng.integers(0,n,(100,(n+21)//22))
            idx = (starts[:,:,None]+np.arange(22)).reshape(100,-1)[:,:n]%n
            samples.extend(delta[idx].mean(axis=1))
        low,high = np.quantile(samples,[.025,.975])
        stats.append(dict(case=lhs,reference=rhs,dates=n,delta_pp=delta.mean(),
            lower=low,upper=high,better_days=(delta>0).sum(),equal_days=(delta==0).sum()))
    pd.DataFrame(stats).to_csv(ROOT/'paired-days.csv',index=False)


def signals():
    archive.verify(archive.read(ROOT/'plan.json')['sources'])
    panel = pd.read_parquet(ROOT/'panel.parquet')
    labels = pd.read_parquet(PANEL,columns=KEY+['long','available'])
    data = panel.merge(labels,on=KEY,validate='1:1')
    if len(data)!=len(labels) or not np.allclose(expected(data.prob,data.gain,data.loss),data.ev):
        raise ValueError('Score panel')
    with patch.object(metrics,'ROOT',ROOT):
        metrics.price_diagnostic(data)
    if archive.read(ROOT/'price-label-check.json')['differences']:
        raise ValueError('Inconsistent labels')
    data['keep_REMOVED'] = data.keep_B&~data.keep_GATE
    data['keep_NEW'] = data.keep_EV&~data.keep_B
    data['keep_OUT'] = data.keep_B&~data.keep_EV
    data['keep_ALL'] = True
    data['Bfirst'] = data.B.where(data.keep_B).groupby(data.date).rank(method='first',ascending=False)
    data['Efirst'] = data.ev.where(data.keep_B).groupby(data.date).rank(method='first',ascending=False)
    data['keep_Bfirst'] = data.Bfirst.eq(1)
    data['keep_Efirst'] = data.Efirst.eq(1)
    stats = []
    for arm in [*NAMES,'REMOVED','NEW','OUT','ALL','Bfirst','Efirst']:
        chosen = data[data['keep_'+arm]]
        for year in ['all',*range(2021,2027)]:
            a = chosen if year=='all' else chosen[chosen.date.dt.year.eq(year)]
            good = a.dropna(subset=['proxy_pct'])
            stats.append(dict(case=arm,year=year,n=len(a),observed=len(good),dates=good.date.nunique(),
                win=100*good.long.mean(),stop=100*good.stop.mean(),net_pct=good.proxy_pct.mean(),
                pred_pct=100*good.ev.mean(),median=good.proxy_pct.median(),wins=good.long.sum(),
                avg_win=good[good.long.eq(1)].proxy_pct.mean(),avg_loss=good[good.long.eq(0)].proxy_pct.mean(),
                gain_20_count=int(good.proxy_pct.ge(20).sum())))
    table = pd.DataFrame(stats)
    table.to_csv(ROOT/'signals.csv',index=False)
    print(table[table.year.eq('all')].round(3).to_string(index=False))
    data['ev_band'] = pd.cut(data.ev,[-np.inf,-.01,0,.01,.02,np.inf])
    data = data.dropna(subset=['proxy_pct'])
    paired_days(data)
    data.groupby('ev_band',observed=True).agg(n=('ev','size'),mean_ev=('ev','mean'),actual_pct=('proxy_pct','mean'),
        win=('long','mean'),stop=('stop','mean')).to_csv(ROOT/'bands.csv')
    for key,d in [('pool',data),('B',data[data.keep_B])]:
        r = d.groupby('date')[['ev','proxy_pct']].rank()
        r = r-r.groupby(d.date).transform('mean')
        v = (r**2).groupby(d.date).sum()
        ic = (r.ev*r.proxy_pct).groupby(d.date).sum()/np.sqrt(v.ev*v.proxy_pct)
        ic.rename('rank_correlation').to_csv(ROOT/f'ic-{key}.csv')
        print(key,ic.count(),ic.mean(),ic.groupby(ic.index.year).mean().round(4).to_dict())


def attribution(capital):
    trades = {k:pd.read_csv(ROOT/k/'trades.csv').set_index(['symbol','entry_date'],verify_integrity=True)
              for k in NAMES}
    pnl = pd.DataFrame({k:t.groupby(level='symbol').pnl.sum() for k,t in trades.items()}).fillna(0.)
    pnl['delta'] = pnl.RERANK-pnl.B
    pnl.sort_values('delta',ascending=False).to_csv(ROOT/'by-stock.csv')
    common = trades['B'].join(trades['RERANK'],how='inner',lsuffix='_B',rsuffix='_R')
    # Symmetric decomposition, share quantities and signed net dollars/share.
    b = common.pnl_B/common.quantity_B
    r = common.pnl_R/common.quantity_R
    qty = (common.quantity_R-common.quantity_B)*(b+r)/2
    unit = (r-b)*(common.quantity_R+common.quantity_B)/2
    gain = common.pnl_R-common.pnl_B
    if not np.allclose(qty+unit,gain):
        raise ValueError('PnL decomposition')
    common.assign(size_part=qty,price_part=unit).to_csv(ROOT/'shared-trades.csv')
    # Paired circular block bootstrap of realized daily log returns, no portfolio refit.
    daily = np.log(capital/capital.shift(1,fill_value=4000.))
    spread = (daily.RERANK-daily.B).to_numpy()
    rng = np.random.default_rng(20261212)
    sample = []
    for _ in range(50):
        starts = rng.integers(0,len(spread),(100,(len(spread)+21)//22))
        idx = (starts[:,:,None]+np.arange(22)).reshape(100,-1)[:,:len(spread)]%len(spread)
        sample.extend(100*np.expm1(spread[idx].mean(axis=1)*252))
    atomic_json(ROOT/'attribution.json',dict(shared=len(common),shared_B=float(common.pnl_B.sum()),
        shared_reordered=float(common.pnl_R.sum()),size_effect=float(qty.sum()),price_effect=float(unit.sum()),
        different_quantities=int(common.quantity_R.ne(common.quantity_B).sum()),
        different_exit_dates=int(common.exit_date_R.ne(common.exit_date_B).sum()),
        unshared_delta=float(pnl.delta.sum()-gain.sum()),annual_relative=100*np.expm1(spread.mean()*252),
        relative_interval=np.quantile(sample,[.025,.975]).tolist()))


def portfolios():
    archive.verify(archive.read(ROOT/'plan.json')['sources'])
    baseline = archive.read(driver.ROOT/'B/protocol.json')
    if digest(BASE)!=baseline['signal_hash']:
        raise ValueError('B inputs')
    rows,years,dates,matched,review = [],[],{},[],[]
    ref = pd.read_csv(driver.ROOT/'comparison.csv').set_index('case').loc['B']
    for name in NAMES:
        folder = ROOT
        path = folder/name
        protocol = archive.read(path/'protocol.json')
        signal = BASE if name=='B' else ROOT/f'{name}.parquet'
        if protocol['signal_hash']!=digest(signal) or any(
                protocol[k]!=baseline.get(k) for k in ['config','inputs','target','driver']):
            raise ValueError('Unmatched replay '+name)
        review.append(check(path))
        with patch.object(metrics,'ROOT',folder):
            curve,trades,fills,report = metrics.read_case(name)
        quantities = fills.quantity.where(fills.event.eq('BUY_FILL'),-fills.quantity)
        held = quantities.groupby(fills.symbol).cumsum()
        if held.min()<0 or not np.isclose((fills.price*fills.quantity*.0008).sum(),report['costs']):
            raise ValueError('Trade reconciliation')
        daily = curve.equity.groupby(curve.index.normalize()).last()
        if name=='B':
            clock = curve.index
        if not clock.equals(curve.index):
            raise ValueError('Clock changed')
        dates[name] = daily
        row = metrics.summary(name,curve,trades,4000)
        row.update(interest=report['margin_interest'],fees=report['costs'],buys=report['num_buys'],
            stops=trades.exit_reason.str.startswith('STOP').sum(),
            window_pct=100*(daily.loc['2025-04-08']/daily.loc['2024-11-26']-1),
            fallback=report['protection_resolution']['fallback_symbol_sessions'])
        if name=='B' and not all(np.isclose(row[k],ref[k]) for k in ['final','n','dd_pct','win_pct']):
            raise ValueError('B mismatch')
        rows.append(row)
        initial = 4000
        for y,c in curve.groupby(curve.index.year):
            years.append(dict(year=y,**metrics.summary(name,c,trades[trades.exit_date.dt.year.eq(y)],initial)))
            initial = c.equity.iloc[-1]
        t = trades.set_index(['entry_date','symbol'],verify_integrity=True)
        if name=='B':
            control = t
        for event,sub in [('missed_B',control.loc[~control.index.isin(t.index)]),
                          ('added',t.loc[~t.index.isin(control.index)]),
                          ('same',t.loc[t.index.isin(control.index)])]:
            matched.append(dict(case=name,group=event,count=len(sub),wins=int(sub.pnl.gt(0).sum()),
                stops=int(sub.exit_reason.str.startswith('STOP').sum()),gain20=int(sub.return_pct.ge(.2).sum()),
                net=sub.pnl.sum(),mean_pct=sub.return_pct.mean()*100))
    atomic_json(ROOT/'reconciliation.json',dict(checks=review))
    table = pd.DataFrame(rows)
    table.to_csv(ROOT/'comparison.csv',index=False)
    pd.DataFrame(years).to_csv(ROOT/'annual.csv',index=False)
    pd.DataFrame(matched).to_csv(ROOT/'matched.csv',index=False)
    capital = pd.DataFrame(dates)
    attribution(capital)
    capital.to_csv(ROOT/'daily.csv')
    with patch.object(metrics,'ROOT',ROOT),patch.dict(metrics.LABEL,NAMES):
        metrics.chart(capital,list(NAMES),'comparison.png')
    print(table.round(3).to_string(index=False))


if __name__=='__main__':
    if 'signals' in sys.argv:
        signals()
    if 'portfolios' in sys.argv:
        portfolios()
