"""Paired score diagnostics and synchronous sleeve accounting for the December study."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from scripts.research.us_b_qualification_20261212 import ROOT, CASES, archive, atomic_json

KEY = ['date','symbol']
GROUPS = {'B':['B'],'V':['V'],'25/75':['B25','V75'],'50/50':['B50','V50'],
          'RAW':['RAW'],'MONO':['MONO'],'QUAL':['QUAL'],'POOL':['POOL'],
          'VOL25':['VOL25'],'BAND':['BAND']}
LABEL = {'B':'B témoin','V':'Q051 Vol20 + régime','25/75':'25 % B + 75 % Q051 protégé',
         '50/50':'50 % B + 50 % Q051 protégé','RAW':'Score brut','MONO':'Calibration monotone',
         'QUAL':'Monotone + AUC indépendante','POOL':'Modèle commun',
         'VOL25':'B avec budget de volatilité de 25 %','BAND':'B avec budget de 25 % et réduction au-delà de 30 %',
         'SPY':'SPY au comptant, hors dividendes et frais'}

def price_diagnostic(frame):
    data = archive.ROOT/'inputs'
    opens = pd.read_parquet(data/'open.parquet')
    lows = pd.read_parquet(data/'low.parquet').reindex_like(opens)
    i = opens.index.get_indexer(frame.date)
    j = opens.columns.get_indexer(frame.symbol)
    if min(i.min(),j.min())<0:
        raise ValueError('Panel outside price archive')
    valid = (i+11<len(opens))
    entry = opens.to_numpy()[i+1,j]
    exit_price = opens.to_numpy()[np.minimum(i+11,len(opens)-1),j]
    low = np.minimum.reduce([lows.to_numpy()[np.minimum(i+k,len(opens)-1),j] for k in range(1,11)])
    valid &= np.isfinite(entry+exit_price+low)&frame.long.notna().to_numpy()
    correct = (low>entry*.95)&(exit_price*(1-.0008)>entry*(1+.0008))
    mismatches = valid & (correct!=frame.long.to_numpy())
    rows = frame.loc[mismatches,KEY+['long']].copy()
    rows['reconstructed'] = correct[mismatches]
    rows.to_csv(ROOT/'price-label-deltas.csv',index=False)
    atomic_json(ROOT/'price-label-check.json',dict(available_labels=int(frame.long.notna().sum()),
        checked=int(valid.sum()),differences=int(mismatches.sum()),affected_symbols=int(rows.symbol.nunique())))
    frame['verified_outcome'] = np.where(valid,correct.astype(float),np.nan)
    # Daily single-signal proxy. Ignore dividends, financing and stop tick rounding.
    prices = opens.to_numpy()
    lows = lows.to_numpy()
    exit_px = exit_price.copy()
    for k in range(10,0,-1):
        sessions = np.minimum(i+k,len(opens)-1)
        this_open = prices[sessions,j]
        exit_px = np.where(lows[sessions,j]<=entry*.95, np.minimum(entry*.95,this_open),exit_px)
    frame['proxy_pct'] = np.where(valid,100*(exit_px*(1-.0008)/(entry*(1+.0008))-1),np.nan)
    high = pd.read_parquet(data/'high.parquet').reindex_like(opens).to_numpy()
    high10 = np.maximum.reduce([high[np.minimum(i+k,len(opens)-1),j] for k in range(1,11)])
    frame['peak_pct'] = np.where(valid,100*(high10/entry-1),np.nan)
    frame['stop'] = np.where(valid,(low<=entry*.95).astype(float),np.nan)
    frame['amplitude_pct'] = np.where(valid,100*np.maximum(high10/entry-1,1-low/entry),np.nan)
    frame['oracle_bin'] = pd.cut(frame.oracle_rank,[0,10,50,100,179])
    if frame.oracle_bin.isna().any():
        raise ValueError('Oracle rank')
    frame.groupby('oracle_bin',observed=True).agg(n=('long','count'),success=('long','mean'),
        stop=('stop','mean'),amplitude_pct=('amplitude_pct','mean'),peak_pct=('peak_pct','mean'),
        proxy_pct=('proxy_pct','mean')).to_csv(ROOT/'oracle-bands.csv')

def uncertainty(frame,chosen,method):
    units = pd.DataFrame({'wins':frame.long.where(chosen,0).fillna(0),
                          'count':(chosen&frame.long.notna()).astype(int),
                          'base_wins':frame.long.where(frame.keep_B,0).fillna(0),
                          'base_count':(frame.keep_B&frame.long.notna()).astype(int)})
    rng = np.random.default_rng(20261212)
    out = {'method':method}
    for key,width in [('date',22),('symbol',1)]:
        records = units.groupby(frame[key]).sum().to_numpy()
        n = len(records)
        delta = []
        for _ in range(20):
            start = rng.integers(0,n,(100,(n+width-1)//width))
            idx = (start[:,:,None]+np.arange(width)).reshape(100,-1)[:,:n]%n
            w,c,b,k = records[idx].sum(axis=1).T
            use = (c>0)&(k>0)
            delta.extend((100*(w[use]/c[use]-b[use]/k[use])).tolist())
        out[key+'_lo'],out[key+'_hi'] = np.quantile(delta,[.025,.975])
    return out

def evaluate_scores():
    frame = pd.read_parquet(ROOT/'paired.parquet')
    pooled = pd.read_parquet(ROOT/'pooled/scores.parquet')
    frame = frame.merge(pooled[KEY+['POOL','pooled_logit','keep_POOL']],on=KEY,validate='1:1',how='left')
    if not frame.POOL.notna().all():
        raise ValueError('Incomplete scores')
    price_diagnostic(frame)
    rows, phases, intervals, bins, ranks, swaps = [],[],[],[],[],[]
    phase = pd.read_parquet(archive.ROOT/'inputs/open.parquet').index.get_indexer(frame.date)%11
    for method in ['B','RAW','MONO','QUAL','POOL']:
        score = method if method!='QUAL' else 'MONO'
        rank_by = 'pooled_logit' if method=='POOL' else score
        chosen = frame['keep_'+method]
        intervals.append(uncertainty(frame,chosen,method))
        keep = frame.loc[chosen&frame.long.notna()].copy()
        for side,mask in [('added',chosen&~frame.keep_B),('removed',~chosen&frame.keep_B),('common',chosen&frame.keep_B)]:
            subset = frame[mask&frame.long.notna()]
            swaps.append(dict(method=method,set=side,n=len(subset),wins=subset.long.sum(),
                stops=subset.stop.sum(),success=subset.long.mean(),proxy_pct=subset.proxy_pct.mean(),
                mean_win_pct=subset.loc[subset.long.eq(1),'proxy_pct'].mean(),
                mean_loss_pct=subset.loc[subset.long.eq(0),'proxy_pct'].mean()))
        keep['bin'] = pd.cut(keep[score],np.arange(11)/10,include_lowest=True)
        keep['rank'] = frame.loc[chosen].sort_values(['date',rank_by,'oracle_rank','symbol'],
            ascending=[True,False,True,True]).groupby('date').cumcount()+1
        for key,dst in [('bin',bins),('rank',ranks)]:
            dst.append(keep.groupby(key,observed=True).agg(n=('long','size'),hit=('long','mean'),
                mean_score=(score,'mean'),proxy_pct=('proxy_pct','mean')).reset_index().assign(method=method))
        for k in range(11):
            a = frame[chosen&(phase==k)]
            phases.append(dict(method=method,phase=k,usable=a.long.count(),success=a.long.mean()))
        for year in ['all',*range(2021,2027)]:
            p = frame if year=='all' else frame.loc[frame.date.dt.year.eq(year)]
            good = p.dropna(subset=['long'])
            a = good.loc[good['keep_'+method]]
            ranked = good.assign(r=good.groupby('date')[rank_by].rank())
            by_date = ranked.groupby('date').agg(pos=('long','sum'),n=('long','size'))
            positive_ranks = ranked[ranked.long.eq(1)].groupby('date').r.sum()
            daily_auc = (positive_ranks-by_date.pos*(by_date.pos+1)/2)/(by_date.pos*(by_date.n-by_date.pos))
            rows.append(dict(method=method,year=year,total=p['keep_'+method].sum(),evaluated=len(a),
                symbols=a.symbol.nunique(),success=a.long.mean(),mean_score=a[score].mean(),
                brier=((a.long-a[score])**2).mean(),rechecked=a.verified_outcome.mean(),proxy_pct=a.proxy_pct.mean(),
                brier_full=((good.long-good[score])**2).mean(),
                pool_auc=roc_auc_score(good.long,good[rank_by]),mean_daily_pool_auc=daily_auc.mean()))
    pd.DataFrame(rows).to_csv(ROOT/'scores.csv',index=False)
    pd.DataFrame(phases).to_csv(ROOT/'non-overlap.csv',index=False)
    pd.DataFrame(intervals).to_csv(ROOT/'uncertainty.csv',index=False)
    pd.concat(bins).to_csv(ROOT/'bands.csv',index=False)
    pd.concat(ranks).to_csv(ROOT/'ranks.csv',index=False)
    pd.DataFrame(swaps).to_csv(ROOT/'swaps.csv',index=False)
    print(pd.DataFrame(rows).query("year=='all'").to_string(index=False))
    print(pd.DataFrame(intervals).to_string(index=False))

def read_case(case):
    path = ROOT/case
    report = archive.read(path/'report.json')
    curve = pd.read_parquet(path/'curve.parquet').set_index('timestamp')
    daily = pd.read_csv(path/'daily.csv',index_col=0,parse_dates=True).equity
    trades = pd.read_csv(path/'trades.csv')
    trades['exit_date'] = pd.to_datetime(trades.exit_date,utc=True)
    events = pd.read_csv(path/'events.csv')
    fills = events[events.event.isin(['BUY_FILL','SELL_FILL'])].copy()
    fills['time'] = pd.to_datetime(fills.time,utc=True)
    if archive.read(path/'validated.json')['status']!='PASS' or archive.read(path/'isolation.json')['status']!='COMPLETED':
        raise ValueError(case)
    if len(daily)!=1443 or not curve.index.is_unique or not curve.index.is_monotonic_increasing:
        raise ValueError('Clock')
    end_curve = curve.groupby(curve.index.date).equity.last()
    finance = events.loc[events.event.eq('FINANCING'),'costs'].to_numpy()
    if len(finance)!=len(daily) or not np.allclose(end_curve-finance,daily,rtol=0,atol=.00001):
        raise ValueError('Closing NAV '+case)
    curve.loc[~curve.index.normalize().duplicated(keep='last'),'equity'] = daily.values
    report['budget_exclusions'] = int(events.reason.str.contains('BUDGET|CAPACITY',na=False).sum())
    report['num_buys'] = int(fills.event.eq('BUY_FILL').sum())
    validate_fills(fills,path)
    if case=='BAND':
        # Count a partial sale and its final stop/time exit as one campaign.
        open_qty = fills.quantity.where(fills.event.eq('BUY_FILL'),-fills.quantity).groupby(fills.symbol).sum()
        key = ['symbol','entry_date']
        trades = trades.groupby(key,as_index=False).agg(pnl=('pnl','sum'),quantity=('quantity','sum'),
            exit_date=('exit_date','max'))
        buys = fills.loc[fills.event.eq('BUY_FILL'),['symbol','time','quantity']].rename(
            columns={'time':'entry_date','quantity':'bought'})
        trades['entry_date'] = pd.to_datetime(trades.entry_date,utc=True)
        trades = trades.merge(buys,on=key,validate='1:1')
        trades = trades[trades.quantity.eq(trades.bought)]
        if len(trades)+open_qty.gt(0).sum()!=len(buys):
            raise ValueError('Partial exits')
    if abs(report['final_equity']-daily.iloc[-1])>.00001:
        raise ValueError('Final NAV')
    return curve[['equity','gross','daily_fallback_positions']],trades,fills,report

def validate_fills(fills,path):
    clock = fills.time.dt.tz_convert('America/New_York').dt.tz_localize(None)
    fields = {}
    for col in ['open','high','low']:
        p = pd.read_parquet(archive.ROOT/'inputs'/f'{col}.parquet')
        i,j = p.index.get_indexer(clock.dt.normalize()),p.columns.get_indexer(fills.symbol)
        if min(i.min(),j.min())<0:
            raise ValueError('Missing fill prices')
        fields[col] = p.to_numpy()[i,j]
    opening = clock.dt.hour.eq(9)&clock.dt.minute.eq(30)
    valid = (fills.price.ge(fields['low']*.99-.02)&fills.price.le(fields['high']*1.01+.02)&
        (~opening|(fills.price/fields['open']-1).abs().le(.0100000001)))
    if not valid.all():
        fills.loc[~valid].to_csv(path/'bad-prices.csv',index=False)
        raise ValueError('Price mismatch '+str(path))
    atomic_json(path/'price-check.json',dict(fills=len(fills),status='PASS'))

def summary(name,curve,trades,initial):
    values = curve.equity
    daily = values.groupby(values.index.normalize()).last()
    dd = values/values.cummax().clip(lower=initial)-1
    close_dd = daily/daily.cummax().clip(lower=initial)-1
    return dict(case=name,initial=initial,final=values.iloc[-1],return_pct=100*(values.iloc[-1]/initial-1),
        dd_pct=100*dd.min(),trough=str(dd.idxmin().date()),close_dd_pct=100*close_dd.min(),
        n=len(trades),wins=int(trades.pnl.gt(0).sum()),win_pct=100*trades.pnl.gt(0).mean(),
        avg_win=trades.loc[trades.pnl.gt(0),'pnl'].mean(),avg_loss=trades.loc[trades.pnl.lt(0),'pnl'].mean(),
        exposure_pct=100*(curve.gross/curve.equity).mean(),average_gross=curve.gross.mean(),
        worst10_pct=100*daily.pct_change(10).min(),worst20_pct=100*daily.pct_change(20).min(),
        longest_underwater=int(close_dd.lt(0).groupby(close_dd.ge(0).cumsum()).sum().max()),
        best5_pnl=trades.nlargest(5,'pnl').pnl.sum())

def chart(daily,cases,filename):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,(top,bottom) = plt.subplots(2,1,figsize=(13,8),sharex=True,gridspec_kw={'height_ratios':[2.2,1]})
    for key,color in zip(cases,['#2459bd','#098365','#d77c03','#8c44ae','#a33b55']):
        value = daily[key]
        if key=='SPY':
            color='#555e6f'
        ls='--' if key=='SPY' else '-'
        top.plot(value.index,value,lw=1.6,color=color,ls=ls,label=LABEL[key])
        bottom.plot(value.index,100*(value/value.cummax().clip(lower=4000)-1),color=color,lw=1.3,ls=ls)
    top.set_ylabel('Capital ($)')
    top.set_title('Capital initial de 4 000 $  •  2021 au 1er octobre 2026  •  sans remise à zéro annuelle',loc='left',pad=14)
    top.legend(frameon=False,ncol=2,fontsize=9)
    bottom.set_ylabel('Perte depuis le sommet (%)')
    for axis in (top,bottom):
        axis.grid(alpha=.22)
        axis.spines[['right','top']].set_visible(False)
    fig.text(.07,.012,'Valorisations aux clôtures. Prix corrigés, couverture 5 min partielle. Les pertes intrajournalières figurent dans le tableau.',fontsize=9)
    fig.tight_layout(rect=(0,.038,1,1))
    fig.savefig(ROOT/filename,dpi=135)
    plt.close(fig)

def portfolios():
    rows,annual,daily,attribution,matched,crises = [],[],{},{},[],[]
    pockets,standalone = [],{}
    for name,cases in GROUPS.items():
        components = [read_case(case) for case in cases]
        for key,(leg,executed,ledger,info) in zip(cases,components):
            if key[0] not in ('B','V') or key not in ('B','V','B25','V75','B50','V50'):
                continue
            capital0 = CASES[key][1]
            legs = ledger[ledger.event.eq('BUY_FILL')].set_index(['time','symbol']).quantity
            if key in ['B','V']:
                standalone[key] = (legs,leg.equity.iloc[-1])
            ref,ref_end = standalone[key[0]]
            union = ref.index.intersection(legs.index)
            pockets.append(dict(sleeve=key,initial=capital0,final=leg.equity.iloc[-1],
                proportional_benchmark=ref_end*capital0/4000,matched=len(union),
                absent=len(ref)-len(union),added=len(legs)-len(union),
                budget_exclusions=info['budget_exclusions'],purchases=len(legs),
                avg_size=ledger.loc[ledger.event.eq('BUY_FILL')].eval('price*quantity').mean()))
        curve = components[0][0].copy()
        for other,*_ in components[1:]:
            if not other.index.equals(curve.index):
                raise ValueError('Different clocks')
            curve += other
        trades = pd.concat([part[1].assign(sleeve=key) for key,part in zip(cases,components)],ignore_index=True)
        attribution[name] = trades.groupby('symbol').pnl.sum().sort_values(ascending=False)
        if len(cases)==1:
            closed = trades.assign(entry=pd.to_datetime(trades.entry_date,utc=True).dt.normalize()).set_index(['symbol','entry'])
            if not closed.index.is_unique:
                raise ValueError('Multiple campaigns at same open')
            if name=='B':
                base = closed
            for kind,f in [('new',closed.loc[~closed.index.isin(base.index)]),('missed',base.loc[~base.index.isin(closed.index)]),
                           ('shared',closed.loc[closed.index.isin(base.index)])]:
                matched.append(dict(case=name,kind=kind,trades=len(f),wins=f.pnl.gt(0).sum(),
                    win_amount=f.pnl.clip(lower=0).sum(),loss_amount=f.pnl.clip(upper=0).sum(),net=f.pnl.sum()))
        fills = pd.concat([part[2] for part in components],ignore_index=True)
        fills['signed'] = np.where(fills.event.eq('BUY_FILL'),fills.quantity,-fills.quantity)
        net = fills.groupby(['time','symbol']).signed.sum().unstack(fill_value=0).cumsum()
        positions = net.gt(0).sum(axis=1)
        if net.min().min()<0 or positions.max()>20 or sum(CASES[c][1] for c in cases)!=4000:
            raise ValueError('Consolidated holdings')
        if len(cases)>1:
            net.stack().loc[lambda s:s.gt(0)].rename('quantity').to_csv(ROOT/('holdings-'+cases[0]+'.csv'))
        row = summary(name,curve,trades,4000)
        row.update(positions_max=positions.max(),fees=sum(c[-1]['costs'] for c in components),
            top5_stocks_pnl=attribution[name].head(5).sum(),
            closed_pnl=trades.pnl.sum(),unique_stocks=len(attribution[name]),
            budget_exclusions=sum(c[-1]['budget_exclusions'] for c in components),
            purchases=sum(c[-1]['num_buys'] for c in components),
            interest=sum(c[-1]['margin_interest'] for c in components),
            fallback_sessions=int(curve.daily_fallback_positions.gt(0).groupby(curve.index.date).any().sum()),
            fallback_symbol_days=sum(c[-1]['protection_resolution']['fallback_symbol_sessions'] for c in components))
        rows.append(row)
        daily[name] = curve.equity.groupby(curve.index.normalize()).last()
        for start,end in [('2021-12-31','2022-12-30'),('2024-11-26','2025-04-08')]:
            before,after = daily[name].loc[start],daily[name].loc[end]
            crises.append(dict(case=name,start=start,end=end,window_pct=100*(after/before-1),
                average_exposure_pct=100*(curve.gross/curve.equity).loc[start:end].mean()))
        initial = 4000
        for year,g in curve.groupby(curve.index.year):
            annual.append(dict(year=year,**summary(name,g,trades[trades.exit_date.dt.year.eq(year)],initial)))
            initial = g.equity.iloc[-1]
    result = pd.DataFrame(rows)
    result.to_csv(ROOT/'comparison.csv',index=False)
    pd.DataFrame(annual).to_csv(ROOT/'annual.csv',index=False)
    pd.DataFrame(attribution).to_csv(ROOT/'by-stock.csv')
    pd.DataFrame(matched).to_csv(ROOT/'matched.csv',index=False)
    pd.DataFrame(crises).to_csv(ROOT/'stress.csv',index=False)
    pd.DataFrame(pockets).to_csv(ROOT/'sleeves.csv',index=False)
    capital = pd.DataFrame(daily)
    dates = capital.index.tz_localize(None)
    spy = pd.read_parquet(archive.ROOT/'inputs/close.parquet',columns=['SPY']).loc[dates,'SPY']
    first = pd.read_parquet(archive.ROOT/'inputs/open.parquet',columns=['SPY']).at[dates[0],'SPY']
    if not np.isfinite(spy).all() or first<=0:
        raise ValueError('Benchmark')
    capital['SPY'] = 4000*spy.to_numpy()/first
    capital.to_csv(ROOT/'daily.csv')
    chart(capital,['B','V','25/75','50/50','SPY'],'pockets.png')
    chart(capital,['B','RAW','MONO','QUAL','POOL'],'models.png')
    chart(capital,['B','VOL25','BAND'],'corridor.png')
    print(result.round(3).to_string(index=False))

if __name__=='__main__':
    if 'scores' in sys.argv:
        evaluate_scores()
    if 'portfolios' in sys.argv:
        portfolios()
