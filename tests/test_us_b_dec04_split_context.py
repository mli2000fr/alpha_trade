from copy import deepcopy
import pandas as pd
import pytest
from scripts.research.resume_us_b_dec04_split_context_20261208 import post_split_context


def payload(split_date):
    days=pd.date_range('2026-10-05',periods=20,freq='D',tz='America/New_York')+pd.Timedelta(hours=9,minutes=30)
    epoch=int(pd.Timestamp(split_date+' 09:30',tz='America/New_York').timestamp())
    return dict(chart=dict(result=[dict(timestamp=[int(t.timestamp()) for t in days],
        indicators=dict(quote=[dict(open=list(range(20)),close=list(range(20)))],adjclose=[dict(adjclose=list(range(20)))]),
        events=dict(splits={str(epoch):dict(date=epoch,splitRatio='15:1')}))]))


def test_pre_gap_split_scopes_observations_without_rewriting_prices_or_raw_response():
    raw=payload('2026-10-07');copy=deepcopy(raw)
    scoped,events=post_split_context(raw,'2026-10-19','2026-11-02')
    assert raw==copy
    assert events==[dict(date='2026-10-07',ratio='15:1')]
    r=scoped['chart']['result'][0]
    assert 'splits' not in r['events']
    assert r['indicators']['quote'][0]['open']==list(range(3,20))
    assert len(r['timestamp'])==17


def test_split_during_the_held_missing_interval_remains_fatal():
    with pytest.raises(ValueError,match='inside missing-price'):
        post_split_context(payload('2026-10-20'),'2026-10-19','2026-11-02')
