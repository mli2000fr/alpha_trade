"""Use a post-split context for an already fetched, missing-key price recovery.

A split in the download warmup is not a split inside the missing holding
window. Preserve the raw response and scope a separate validation view to
post-split observations. An actual split in the gap still blocks recovery.
"""
from copy import deepcopy
from datetime import datetime,UTC
from hashlib import sha256
import json
import pandas as pd

from scripts.research import us_b_dec04_retrospective_20261208 as study


def post_split_context(payload,first_missing,last_missing):
    result=deepcopy(payload);r=result['chart']['result'][0]
    first=pd.Timestamp(first_missing).normalize();last=pd.Timestamp(last_missing).normalize()
    splits=r.get('events',{}).get('splits',{});past=[]
    for event in splits.values():
        day=pd.Timestamp(event['date'],unit='s',tz='UTC').tz_convert('America/New_York').tz_localize(None).normalize()
        if first<=day<=last:raise ValueError('Split inside missing-price interval: lifecycle qualification required')
        if day<first:past.append((day,event))
    if not past:return result,[]
    boundary=max(d for d,e in past)+pd.Timedelta(days=1)
    times=r['timestamp'];days=pd.to_datetime(times,unit='s',utc=True).tz_convert('America/New_York').tz_localize(None).normalize()
    keep=[i for i,d in enumerate(days) if d>=boundary]
    if len(keep)<3:raise ValueError('Insufficient post-split observations')
    r['timestamp']=[times[i] for i in keep]
    for groups in r['indicators'].values():
        for group in groups:
            for key,values in group.items():
                if not isinstance(values,list) or len(values)!=len(times):raise ValueError('Inconsistent Yahoo indicator lengths')
                group[key]=[values[i] for i in keep]
    r.get('events',{}).pop('splits',None)
    removed=[dict(date=str(d.date()),ratio=e.get('splitRatio')) for d,e in past]
    return result,removed


def main():
    from modelFactory.oracle_path.train import atomic_json,digest
    from scripts.research.repair_us_b_model_refresh_prices_20261207 import yahoo_frame
    from scripts.research.resume_us_b_dec04_retrospective_20261208 import qualify_transition,main as resume
    root=study.ROOT;plan=study.read(root/'protocol.json');study.verify(plan)
    with study.isolated():
        local=root/'prices'/('symbol-'+sha256(b'TKOMY').hexdigest()[:20])
        if not (local/'qualified.seal.json').exists():
            raw=study.read(local/'yahoo.json');gaps=pd.read_csv(root/'prices/initial-gaps.csv',parse_dates=['date'])
            days=gaps.loc[gaps.symbol.eq('TKOMY'),'date'];first=days.min();last=days.max()
            scoped,events=post_split_context(raw,first,last)
            recovered=yahoo_frame(scoped,'TKOMY')
            primary=pd.read_parquet(root/'prices/primary.parquet')
            evidence=qualify_transition(primary,recovered,'TKOMY',first)
            evidence.update(raw_response_sha256=digest(local/'yahoo.json'),context_splits_before_gap=events,
                price_rescaling=False,missing_interval_splits=[],adapter_sha256=digest(__file__))
            atomic_json(local/'scoped-yahoo.json',scoped);atomic_json(local/'validation.json',evidence)
            recovered.to_parquet(local/'qualified.parquet',index=False)
            atomic_json(local/'qualified.seal.json',dict(sha256=digest(local/'qualified.parquet')))
            atomic_json(root/'resume-split-context.json',evidence)
    resume(['all','--allow-in-sample-lookahead'])


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--allow-in-sample-lookahead',action='store_true')
    args=parser.parse_args()
    if not args.allow_in_sample_lookahead:raise ValueError('Explicit authorization required')
    try:main()
    except Exception as exc:
        from modelFactory.oracle_path.train import atomic_json
        failure=dict(status='FAILED',error_type=type(exc).__name__,error=str(exc),phase='split_context_resume',
            observed_at=datetime.now(UTC).isoformat(),evaluation_mode=study.MODE)
        atomic_json(study.ROOT/'progress.json',failure);atomic_json(study.ROOT/'split-context-failure.json',failure)
        raise
