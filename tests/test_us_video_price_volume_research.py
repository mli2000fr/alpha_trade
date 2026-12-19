import numpy as np
import pandas as pd
from scripts.research.us_video_price_volume_20261205 import factors,labels,FACTORS


def fixture(n=160):
    idx=pd.bdate_range('2020-01-01',periods=n)
    c=100+np.sin(np.arange(n)*.8)*3+np.arange(n)*.02
    return pd.DataFrame(dict(open=c,high=c+2,low=c-2,close=c,volume=10000+np.arange(n)*10,vwap=c+.2),index=idx)


def test_factors_are_prefix_causal_and_do_not_fill_missing_vwap():
    a=fixture();pd.testing.assert_frame_equal(factors(a).iloc[:140],factors(a.iloc[:140]))
    a.loc[a.index[-1],'vwap']=np.nan
    assert factors(a).iloc[-1][FACTORS].isna().all()


def test_relative_factors_do_not_select_nominal_price_or_volume_scale():
    a=fixture();b=a.copy()
    b[['open','high','low','close','vwap']]*=10;b.volume*=5
    np.testing.assert_allclose(factors(a)[FACTORS],factors(b)[FACTORS],equal_nan=True,atol=1e-10)


def test_labels_open11_stop_and_gap_with_commissions():
    idx=pd.bdate_range('2020-01-01',periods=12)
    o=pd.Series(100.,index=idx);h=o+2;l=o-2;c=o.copy()
    o.iloc[11]=110;h.iloc[11]=112;l.iloc[11]=108;c.iloc[11]=110
    a=labels(o,h,l,c);assert len(a)==1
    assert np.isclose(a.net_return.iloc[0],110*.9992/(100*1.0008)-1)
    assert a.available.iloc[0]==idx[11]
    l.iloc[3]=94
    assert np.isclose(labels(o,h,l,c).net_return.iloc[0],95*.9992/(100*1.0008)-1)
    o.iloc[3]=90;l.iloc[3]=89;c.iloc[3]=91
    assert np.isclose(labels(o,h,l,c).net_return.iloc[0],90*.9992/(100*1.0008)-1)


def test_missing_future_prices_make_label_unknown_not_loser():
    a=fixture(20);a.iloc[5,a.columns.get_loc('low')]=np.nan
    assert np.isnan(labels(a.open,a.high,a.low,a.close).net_return.iloc[0])
