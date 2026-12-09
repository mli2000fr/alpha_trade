import pandas as pd
import pytest
from scripts.research.resume_us_b_dec04_retrospective_20261208 import qualify_transition


def prices():
    return pd.DataFrame(dict(symbol='A',date=pd.to_datetime(['2026-10-07','2026-10-15','2026-10-16']),
        open=[90.,70.,71.],high=[91.,71.,72.],low=[88.,69.,70.],close=[90.,70.,71.]))


def test_price_units_qualified_at_the_actual_feed_transition_and_all_differences_disclosed():
    a=prices();b=a.copy();b.loc[0,'open']*=.98
    r=qualify_transition(a,b,'A','2026-10-19')
    assert r['sessions']==2 and r['from_date']=='2026-10-15'
    assert r['all_overlap_max_relative_error']['open']>.019
    assert r['all_overlap_sessions']==3 and not r['price_rescaling']


def test_same_one_percent_threshold_still_rejects_bad_transition_and_future_anchors():
    a=prices();b=a.copy();b.loc[2,'open']*=.98
    with pytest.raises(ValueError,match='1% tolerance'):qualify_transition(a,b,'A','2026-10-19')
    with pytest.raises(ValueError,match='pre-gap'):qualify_transition(a,b,'A','2026-10-08')
