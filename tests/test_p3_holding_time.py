import numpy as np
import pandas as pd
import pytest

from scripts.research.us_p3_holding_time_20261214 import duration, labels
from scripts.research.us_p3_holding_time_20261214_replay import adjust, metrics


def test_duration_stops_at_first_hit_and_only_ten_sessions():
    low=np.full((4,10),98.)
    low[0,[0,3]]=95
    low[1,2]=94.99
    low[2,9]=94
    np.testing.assert_array_equal(duration(np.full(4,100.),low),[1,3,10,10])


def test_stop_label_waits_for_open11_and_ignores_low_on_exit_day():
    days=pd.bdate_range('2021-01-04',periods=12)
    bars=pd.DataFrame(dict(date=days,low=96.,open=100.,high=110.,close=100.,
                     adj_close=100.,volume=10000.,is_filled=0,instrument_id=1,
                     data_source='sip',data_adjustment='split'))
    bars.loc[11,['open','low']]=[102.,82.]
    r=labels(bars,days,[])
    assert r.available.iloc[0]==days[11] and r.duration.iloc[0]==10 and r.lost.iloc[0]==0
    bars.loc[1,'low']=95.
    r=labels(bars,days,[])
    assert r.available.iloc[0]==days[11] and r.duration.iloc[0]==1 and r.lost.iloc[0]==1
    bars.loc[8,'is_filled']=1
    assert labels(bars,days,[]).empty


def test_no_bonus_for_negative_ev():
    np.testing.assert_allclose(adjust(np.array([.03,-.01,0]),np.array([3,5,10])),[.01,-.01,0])
    with pytest.raises(ValueError):
        adjust(np.array([.02]),np.array([np.nan]))


def test_age_includes_entry_and_caps_open11():
    d=pd.bdate_range('2021-01-04',periods=11)
    r=metrics(pd.DataFrame(dict(entry_date=[d[0],d[0]],exit_date=[d[0],d[10]],pnl=[-1.,2.])),
              {v.date():i for i,v in enumerate(d)})
    assert r['mean_winner']==10 and r['mean_loser']==1 and r['lost_sessions']==1

