"""Frozen video-inspired three-factor audit and one combined B filter.

Historical SIP downloads stay in this research folder. No SQL, model refit,
production configuration changes, notification, or order submission.
"""
import argparse
from datetime import datetime,timezone
import gzip
import json
import os
from pathlib import Path
import time

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
from scripts.research import us_q051_price_repair_20261129 as reference
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest

ROOT=Path('artifacts/research/us_video_price_volume/20261205-v1')
POOL=Path('artifacts/research/us_pipeline_improvements/20261205-v1/models/historical-pool.parquet')
FACTORS=['vwap_dislocation','amount_instability','downside_impact_relative']


def prepare():
    ROOT.mkdir(parents=True,exist_ok=True)
    if (ROOT/'protocol.json').exists():return
    prices=pd.read_parquet(reference.ROOT/'inputs/close.parquet')
    pool=pd.read_parquet(POOL);pool=pool[pool.date.between('2020-01-01','2026-09-30')]
    missing=sorted(set(pool.symbol)-set(prices.columns))
    names=sorted(set(pool.symbol)&set(prices.columns))
    batches=[names[i:i+40] for i in range(0,len(names),40)]
    paths=[Path(__file__),POOL,reference.ROOT/'protocol.json',reference.ROOT/'cases/B/validation.json',
           reference.ROOT/'inputs/signals-B.parquet',Path('service/eodhd/adapters.py')]
    paths += [reference.ROOT/'inputs'/(x+'.parquet') for x in ['open','high','low','close','volume']]
    plan=dict(start='2021-01-01',end='2026-10-01',calibration_year=2020,
              download_start='2019-03-22',download_end='2026-10-01',symbols=names,batches=batches,
              historical_pool_missing_canonical_symbols=missing,source_files={str(p):digest(p) for p in paths},
              feed='sip',adjustment='split',asof='-',timeframe='1Day',account_id='default',
              sources='Alpaca provider daily VWAP, not EODHD typical-price proxy',
              session_scope='Provider daily aggregation; not certified RTH-only VWAP',
              decision='08:00 America/New_York J+1, only provider dates<=J; enter regular open J+1',
              factors=FACTORS,factor_windows=dict(amount_cv=6,downside=20,usual_downside=120),
              neutralization='At J inside Oracle pool: rank factor regressed on intercept/rank return5/rank vol20/rank dollar-volume20; no target in this regression',
              direction='Sign fixed from mean daily AUC in 2020, labels mature before 2021; no sign choice from 2021-2026',
              combined='Equal mean of oriented daily ranks of all three neutral factors; require all three',
              filter='After B TOP10, remove bottom20% combined ranks within observed TOP179; no refill; missing/unqualified retained',
              minimum_daily_feature_coverage=.8,other_rules='Unchanged B SL5/open11, costs8bp/leg, equity4000 continuous',
              historical_data_revision_bias=True,strict_pit=False,independent_research_holdout=False,
              production_changes=False,SQL_writes=0,broker_orders=0,GPT_calls=0,
              created_at_utc=datetime.now(timezone.utc).isoformat())
    atomic_json(ROOT/'protocol.json',plan)
    atomic_json(ROOT/'progress.json',dict(status='READY',total_batches=len(batches),completed=0))


def collect():
    os.environ.pop('SSLKEYLOGFILE',None)
    from common.verified_http import verified_session
    from service.alpaca.clientAlpaca import _build_headers
    from service._http_retry import request_with_retry,RetryPolicy
    prepare();plan=reference.read(ROOT/'protocol.json');http=verified_session();headers=_build_headers('default')
    started=time.monotonic();meter=dict(api_calls=0,last_call=0.)
    original=http.request
    def counted(*args,**kwargs):
        time.sleep(max(0.,1.-(time.monotonic()-meter['last_call'])))
        meter['last_call']=time.monotonic();meter['api_calls']+=1
        return original(*args,**kwargs)
    http.request=counted
    start=pd.Timestamp(plan['download_start'],tz='America/New_York').isoformat()
    end=(pd.Timestamp(plan['download_end'],tz='America/New_York')+pd.Timedelta(days=1)-pd.Timedelta(microseconds=1)).isoformat()
    all_files=[]
    def batch(symbols,folder):
        folder.mkdir(parents=True,exist_ok=True)
        marker=folder/'done.json'
        if marker.exists():
            data=reference.read(marker)
            for file,h in data['files'].items():
                if digest(Path(file))!=h:raise ValueError('Changed SIP research page')
            return data['files']
        state=reference.read(folder/'checkpoint.json') if (folder/'checkpoint.json').exists() else dict(token=None,pages=[],seen=[])
        # A final page can have been checkpointed just before a process stopped.
        if state['pages'] and state['token'] is None:
            files={p:digest(Path(p)) for p in state['pages']}
            atomic_json(marker,dict(files=files));return files
        while True:
            params=dict(symbols=','.join(symbols),timeframe='1Day',feed='sip',adjustment='split',
                        asof='-',start=start,end=end,sort='asc',limit=10000)
            if state['token']:params['page_token']=state['token']
            try:
                response=request_with_retry(http,'GET','https://data.alpaca.markets/v2/stocks/bars',params=params,
                        headers=headers,policy=RetryPolicy(max_attempts=3,timeout_seconds=45))
            except Exception as exc:
                status=getattr(getattr(exc,'response',None),'status_code',None)
                if status in (400,404,422):
                    if len(symbols)==1:
                        atomic_json(folder/'unavailable.json',dict(symbol=symbols[0],http_status=status))
                        files={};atomic_json(marker,dict(files=files,unavailable=symbols));return files
                    middle=len(symbols)//2
                    files={**batch(symbols[:middle],folder/'left'),**batch(symbols[middle:],folder/'right')}
                    atomic_json(marker,dict(files=files,split_after_http=status));return files
                raise
            data=response.json()
            if not isinstance(data.get('bars'),dict) or set(data['bars'])-set(symbols):raise ValueError('Unexpected SIP symbols')
            path=folder/(f"{len(state['pages']):04d}.json.gz")
            with gzip.open(path,'wt',encoding='utf-8') as stream:json.dump(data,stream)
            state['pages'].append(str(path));token=data.get('next_page_token')
            if token and token in state['seen']:raise ValueError('Repeated page token')
            if token:state['seen'].append(token)
            state['token']=token;atomic_json(folder/'checkpoint.json',state)
            if not token:
                files={p:digest(Path(p)) for p in state['pages']};atomic_json(marker,dict(files=files));return files
    try:
        for i,symbols in enumerate(plan['batches']):
            files=batch(symbols,ROOT/'raw'/f'{i:03d}');all_files.append(files)
            atomic_json(ROOT/'progress.json',dict(status='COLLECTING_HISTORICAL_SIP',completed=i+1,
                        total=len(plan['batches']),api_calls_this_attempt=meter['api_calls'],
                        elapsed_seconds=round(time.monotonic()-started,1)))
        files={k:v for d in all_files for k,v in d.items()};rows=[]
        for name,h in files.items():
            if digest(Path(name))!=h:raise ValueError('Changed frozen SIP payload')
            with gzip.open(name,'rt',encoding='utf-8') as stream:data=json.load(stream)
            for symbol,bars in data['bars'].items():
                for b in bars:
                    day=pd.Timestamp(b['t']).tz_convert('America/New_York').tz_localize(None).normalize()
                    if pd.Timestamp(plan['download_start'])<=day<=pd.Timestamp(plan['download_end']):
                        rows.append(dict(symbol=symbol,date=day,open=b['o'],high=b['h'],low=b['l'],close=b['c'],
                                         volume=b['v'],vwap=b.get('vw'),trade_count=b.get('n')))
        if not rows:raise ValueError('No historical SIP bars received')
        frame=pd.DataFrame(rows)
        if frame.duplicated(['date','symbol']).any():raise ValueError('Duplicate provider daily bars')
        frame.to_parquet(ROOT/'sip-daily.parquet',index=False)
        atomic_json(ROOT/'collection.json',dict(status='PASS',files=files,rows=len(frame),
                    symbols=int(frame.symbol.nunique()),daily_sha256=digest(ROOT/'sip-daily.parquet'),
                    api_calls_this_attempt=meter['api_calls'],elapsed_seconds=round(time.monotonic()-started,1),
                    no_fallback=True,SQL_writes=0))
    except Exception as exc:
        atomic_json(ROOT/'progress.json',dict(status='COLLECTION_FAILED',error=type(exc).__name__,
                    api_calls_this_attempt=meter['api_calls'],elapsed_seconds=round(time.monotonic()-started,1)))
        raise
    finally:http.close()


def factors(frame):
    """One stock reindexed to the frozen market calendar; never fill missing bars."""
    a=frame.copy();good=(a[['open','high','low','close','volume','vwap']].gt(0).all(axis=1)
        &a.high.ge(a[['open','close','low']].max(axis=1))&a.low.le(a[['open','close','high']].min(axis=1))
        &a.vwap.between(a.low*.99,a.high*1.01))
    c=a.close.where(good);amount=(c*a.volume).where(good);r=c.pct_change(fill_method=None)
    full=lambda n:good.rolling(n,min_periods=n).sum().eq(n)
    down=(r.abs()/amount).where(r<0)
    recent=down.rolling(20,min_periods=3).mean().where(full(20))
    usual=down.rolling(120,min_periods=10).median().where(full(120))
    out=pd.DataFrame(index=a.index)
    out['vwap_dislocation']=(a.vwap-c)/a.vwap
    out['amount_instability']=(amount.rolling(6).std()/amount.rolling(6).mean()).where(full(6))
    out['downside_impact_relative']=np.log(recent/usual).replace([np.inf,-np.inf],np.nan)
    out['return5']=c/c.shift(5)-1
    out['vol20']=r.rolling(20,min_periods=20).std().where(full(21))
    out['log_amount20']=np.log(amount.rolling(20,min_periods=20).mean())
    out['provider_close']=c
    return out


def labels(open_,high,low,close,horizon=10,fee=.0008):
    from numpy.lib.stride_tricks import sliding_window_view as windows
    n=len(open_)-horizon-1
    o=windows(np.asarray(open_,float),horizon+2);l=windows(np.asarray(low,float),horizon+2)
    h=windows(np.asarray(high,float),horizon+2);c=windows(np.asarray(close,float),horizon+2)
    valid=np.isfinite(o).all(axis=1)&np.isfinite(l).all(axis=1)&np.isfinite(h).all(axis=1)&np.isfinite(c).all(axis=1)
    valid&=(o>0).all(axis=1)&(l>0).all(axis=1)&(h>=o).all(axis=1)&(l<=o).all(axis=1)
    entry=o[:,1];stop=np.array([round(float(x)*.95,2) for x in entry]);hits=l[:,1:horizon+1]<=stop[:,None]
    first=hits.argmax(axis=1)+1;gap=o[np.arange(n),first]
    exit_=np.where(hits.any(axis=1),np.minimum(stop,gap),o[:,horizon+1])
    net=exit_*(1-fee)/(entry*(1+fee))-1
    return pd.DataFrame(dict(date=open_.index[:n],available=open_.index[horizon+1:],
                             net_return=np.where(valid,net,np.nan),profitable=np.where(valid,(net>0).astype(float),np.nan)))


def daily_metrics(frame,score):
    records=[]
    for day,g in frame.groupby('date'):
        g=g.dropna(subset=[score,'profitable','net_return'])
        if len(g)<5:continue
        auc=float(roc_auc_score(g.profitable,g[score])) if g.profitable.nunique()==2 else None
        ic=float(spearmanr(g[score],g.net_return).statistic) if g[score].nunique()>1 and g.net_return.nunique()>1 else None
        records.append(dict(date=day,n=len(g),auc=auc,rank_ic=ic))
    return pd.DataFrame(records)


def month_interval(metrics):
    """Block bootstrap of complete months; overlapping targets are not iid rows."""
    z=metrics.dropna(subset=['auc']).copy()
    if z.empty:return [None,None]
    z['month']=z.date.dt.to_period('M')
    groups=[a.auc.to_numpy() for _,a in z.groupby('month')]
    rng=np.random.default_rng(20261205);means=[]
    for _ in range(1000):
        sample=rng.integers(len(groups),size=len(groups))
        means.append(float(np.concatenate([groups[i] for i in sample]).mean()))
    return np.quantile(means,[.025,.975]).tolist()


def audit():
    plan=reference.read(ROOT/'protocol.json')
    if digest(ROOT/'sip-daily.parquet')!=reference.read(ROOT/'collection.json')['daily_sha256']:raise ValueError('Changed downloaded daily bars')
    for name,h in plan['source_files'].items():
        if digest(Path(name))!=h:raise ValueError('Changed frozen source '+name)
    price={x:pd.read_parquet(reference.ROOT/'inputs'/(x+'.parquet')) for x in ['open','high','low','close']}
    calendar=price['close'].index;raw=pd.read_parquet(ROOT/'sip-daily.parquet');pool=pd.read_parquet(POOL)
    pool=pool[pool.date.between('2020-01-01','2026-09-30')&pool.symbol.isin(plan['symbols'])]
    pieces=[];targets=[]
    for symbol,g in raw.groupby('symbol'):
        a=g.set_index('date').reindex(calendar);f=factors(a).rename_axis('date').reset_index();f['symbol']=symbol
        f['canonical_close']=f.date.map(price['close'][symbol]);agree=(f.provider_close/f.canonical_close-1).abs().le(.01)
        f.loc[~agree,FACTORS]=np.nan;f['price_agreement']=agree;pieces.append(f)
        target=labels(*(price[x][symbol] for x in ['open','high','low','close']));target['symbol']=symbol;targets.append(target)
    features=pd.concat(pieces,ignore_index=True);target=pd.concat(targets,ignore_index=True)
    panel=pool.merge(features,on=['date','symbol'],how='left',validate='one_to_one').merge(target,on=['date','symbol'],how='left',validate='one_to_one')
    controls=['return5','vol20','log_amount20']
    for factor in FACTORS:panel[factor+'_neutral']=np.nan
    for day,idx in panel.groupby('date').groups.items():
        g=panel.loc[idx];eligible=g[controls].notna().all(axis=1)
        for factor in FACTORS:
            good=eligible&g[factor].notna()
            if good.sum()<50:continue
            a=g.loc[good];x=np.column_stack([np.ones(len(a)),a[controls].rank(pct=True).to_numpy()])
            y=a[factor].rank(pct=True).to_numpy();coef=np.linalg.lstsq(x,y,rcond=None)[0]
            panel.loc[a.index,factor+'_neutral']=y-x@coef
    calibration=panel[panel.date.dt.year.eq(2020)&panel.available.lt(pd.Timestamp('2021-01-01'))]
    orientations={};audits=[];daily_audits=[]
    for factor in FACTORS:
        score=factor+'_neutral';m=daily_metrics(calibration,score)
        if len(m)<60 or m.auc.notna().sum()<40:raise ValueError('Insufficient past-only direction sample for '+factor)
        sign=1 if m.auc.mean()>=.5 else -1
        orientations[factor]=dict(sign=sign,calibration_mean_daily_auc=float(m.auc.mean()),dates=len(m))
        panel[factor+'_score']=sign*panel[score]
        panel[factor+'_rank']=panel.groupby('date')[factor+'_score'].rank(pct=True)
    panel['combined_score']=panel[[x+'_rank' for x in FACTORS]].mean(axis=1,skipna=False)
    panel['combined_rank']=panel.groupby('date').combined_score.rank(pct=True)
    coverage=panel.groupby('date').combined_score.transform('count')/panel.groupby('date').symbol.transform('size')
    panel['filter_qualified']=coverage.ge(.8)&panel.combined_rank.notna()
    panel['exclude']=panel.filter_qualified&panel.combined_rank.le(.2)
    witness=pd.read_parquet(reference.ROOT/'inputs/signals-B.parquet').rename(columns={'trade_date':'date'})
    b=panel.merge(witness[['date','symbol','long_probability']],on=['date','symbol'],how='left',validate='one_to_one')
    b['B_selected']=b.long_probability.notna()
    for scope,frame in [('ORACLE_TOP179',b),('B_TOP10',b[b.B_selected])]:
        for name in FACTORS+['combined']:
            score=name+'_score'
            for period,mask in [('2021_2024',frame.date.between('2021-01-01','2024-12-31')),
                                ('2025_2026',frame.date.between('2025-01-01','2026-09-30'))]:
                z=frame.loc[mask&frame.available.le(pd.Timestamp('2026-10-01'))];m=daily_metrics(z,score)
                interval=month_interval(m) if len(m) else [None,None]
                if len(m):daily_audits.append(m.assign(scope=scope,factor=name,period=period))
                audits.append(dict(scope=scope,factor=name,period=period,rows=len(z.dropna(subset=[score,'net_return','profitable'])),
                        informative_auc_dates=int(m.auc.notna().sum()) if len(m) else 0,
                        mean_daily_auc=float(m.auc.mean()) if len(m) else None,
                        monthly_block_auc_low=interval[0],monthly_block_auc_high=interval[1],
                        mean_daily_rank_ic=float(m.rank_ic.mean()) if len(m) else None))
    original=pd.read_parquet(reference.ROOT/'inputs/signals-B.parquet')
    selection=original.merge(panel[['date','symbol','filter_qualified','exclude','combined_rank']],
                    left_on=['trade_date','symbol'],right_on=['date','symbol'],how='left',validate='one_to_one')
    remove=selection.exclude.fillna(False).astype(bool);kept=selection.loc[~remove,original.columns]
    kept.to_parquet(ROOT/'signals-COMBINED.parquet',index=False)
    selection.to_parquet(ROOT/'selection-audit.parquet',index=False);b.to_parquet(ROOT/'factor-panel.parquet',index=False)
    pd.DataFrame(audits).to_csv(ROOT/'factor-audit.csv',index=False)
    pd.concat(daily_audits,ignore_index=True).to_parquet(ROOT/'daily-factor-metrics.parquet',index=False)
    atomic_json(ROOT/'orientations.json',orientations)
    atomic_json(ROOT/'audit-validation.json',dict(status='PASS',baseline_signals=len(original),
                retained_signals=len(kept),excluded_signals=int(remove.sum()),
                unknown_features_kept=int(selection.filter_qualified.fillna(False).eq(False).sum()),
                no_refill=True,direction_from_2020_only=True,signals_sha256=digest(ROOT/'signals-COMBINED.parquet'),
                missingness_not_based_on_future_labels=True,production_changes=False))
    atomic_json(ROOT/'progress.json',dict(status='AUDIT_COMPLETED',baseline_signals=len(original),retained=len(kept)))
    print(json.dumps(audits,ensure_ascii=False),flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['prepare','collect','audit'],required=True);a=p.parse_args()
    if a.phase=='prepare':prepare()
    elif a.phase=='collect':collect()
    else:audit()


if __name__=='__main__':main()
