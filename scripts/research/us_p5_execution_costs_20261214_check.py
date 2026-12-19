"""Read the sealed runs and separate later SIP observations from the historical test."""
from scripts.research.us_p5_execution_costs_20261214 import OUT, factors, pd, np
from common.market_calendar import get_market_calendar
from datetime import date


def post():
    bars=pd.read_parquet(OUT/'post-bars.parquet')
    q=pd.read_parquet(OUT/'post-quotes.parquet')
    cal=get_market_calendar('US_EQ',allow_us_weekday_fallback=False)
    times={s.session_date:pd.Timestamp(s.close_at_utc).tz_convert('UTC').tz_localize(None)
           for s in cal.sessions(date(2026,10,12),date(2026,12,10)) if s.is_open}
    assert min(q.date)>date(2026,10,1)
    age=(q.date.map(times)-q.stamp).dt.total_seconds()
    q=q.loc[age.between(0,900)].copy()
    q['observed_half_bp']=10000*(q.ask-q.bid)/(q.ask+q.bid)
    def wide(key):
        return bars.pivot(index='date',columns='symbol',values=key).reindex(sorted(times))
    half,imp=factors(wide('open'),wide('close'),wide('volume'))
    # Require the full calendar window for comparison with the historic replay.
    half.iloc[:20]=np.nan
    pred=half.stack().rename('forecast_half_bp').reset_index()
    pred=pred.merge(imp.stack().rename('impact').reset_index(),on=['date','symbol'],validate='1:1')
    obs=q.merge(pred,on=['date','symbol'],validate='1:1')
    obs['all_in_600']=np.maximum(8.,obs.forecast_half_bp+obs.impact*np.sqrt(600))
    obs.to_parquet(OUT/'sip-check.parquet',index=False)
    corr=obs.groupby('date')[['forecast_half_bp','observed_half_bp']].corr(method='spearman').iloc[::2,1]
    byname=obs.groupby('symbol').agg(n=('date','size'),price=('ask','median'),
          estimate=('forecast_half_bp','median'),observed=('observed_half_bp','median'))
    byname=byname[byname.n>=10].copy()
    byname['quintile']=pd.qcut(byname.estimate,5,labels=False)+1
    byname.to_csv(OUT/'sip-by-symbol.csv')
    print(len(obs),obs.date.min(),obs.date.max(),obs.date.nunique(),obs.symbol.nunique(),len(byname),
          'daily correlation median',corr.median(),'symbol correlation',byname.estimate.corr(byname.observed,method='spearman'),
          'price alone',(-byname.price).corr(byname.observed,method='spearman'))
    print(byname.groupby('quintile')[['estimate','observed']].median())
    print(obs.groupby(obs.all_in_600>=16).observed_half_bp.agg(['median','size']))


def summary():
    r=pd.read_csv(OUT/'results.csv')
    assert len(r)==120 and not r.duplicated(['profile','initial','case']).any()
    assert not r.missing.any()
    pairs=[]
    for suffix in ('','_stress'):
        def select(name):
            return r[r.case.eq(name+suffix)].set_index(['profile','initial'])[['ret','dd','exposure','fees']]
        d=select('half')-select('variable')
        d['pass_pair']=(d.ret>0)&(d.dd>0)
        d['stress_bp']=10 if suffix else 0
        pairs.append(d)
    d=pd.concat(pairs)
    d.to_csv(OUT/'pair-deltas.csv')
    print('improved',d.pass_pair.sum(),'DD only or both',(d.dd>0).sum(),'out of',len(d))
    for p in ['P1A','P4','P2']:
        log=pd.read_parquet(OUT/(p+'_variable-costs.parquet'))
        print(p,'above floor',sum(log.bps>8),'of',len(log),'bp percentiles',log.bps.quantile([.50,.95,.99,1]).round(2).values)
        tr=pd.read_parquet(OUT/(p+'_variable-trades.parquet'))
        buys=log.loc[log.kind=='BUY'].copy()
        buys['entry_date']=pd.to_datetime(pd.read_csv(OUT/'curves.csv').date).iloc[buys.session].values
        tr.entry_date=tr.entry_date.dt.tz_localize(None).dt.normalize()
        closed=tr.merge(buys,on=['symbol','entry_date'],validate='1:1')
        assert len(closed)==len(tr)
        closed[closed.bps>=16].to_csv(OUT/(p+'-costly-entries.csv'),index=False)
        print('avg cost by side',log.groupby('kind').bps.mean().round(2).to_dict(),'stops',sum(tr.exit_reason!='HORIZON_OPEN'))
        log.groupby('symbol').agg(legs=('cost','size'),fees=('cost','sum'),avg_bp=('bps','mean'),
            max_bp=('bps','max')).sort_values('avg_bp',ascending=False).to_csv(OUT/(p+'-costs-by-symbol.csv'))
        assert abs(r.loc[(r.initial==4000)&(r.profile==p)&(r.case=='variable'),'fees'].item()-log.cost.sum())<1.e-6


if __name__=='__main__':
    summary()
    post()
