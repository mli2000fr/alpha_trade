import numpy as np
import pandas as pd
import pytest
from scripts.research.b_stabilized_budget_20261205 import portfolio_limit


def inputs():
    rng=np.random.default_rng(42);market=rng.normal(0,.04,90)
    return pd.DataFrame({'A':market,'B':market+rng.normal(0,.01,90)},index=pd.bdate_range('2020-01-01',periods=90))


def test_stabilized_budget_is_past_only_and_respects_integer_limit():
    r=inputs();day=r.index[65]
    kw=dict(prior_day=day,positions=[dict(symbol='A',side='long',quantity=20,mark=100.)],pending=[],
            symbol='B',price=100.,equity=10000.,proposed=30,target=.2,lookback=60)
    first=portfolio_limit(r,**kw)
    r.loc[r.index>day,:]=500.
    assert portfolio_limit(r,**kw)==first
    assert 0<=first['quantity']<=30
    assert isinstance(first['quantity'],int)
    assert first['quantity']==0 or first['approved_vol']<=.2+1e-10
    assert 0<=first['shrinkage']<=1


def test_unknown_history_fails_instead_of_imputing_future_returns():
    r=inputs();r.iloc[40,0]=np.nan
    with pytest.raises(ValueError,match='complete prior'):
        portfolio_limit(r,prior_day=r.index[65],positions=[],pending=[],symbol='A',price=100.,
                        equity=4000.,proposed=10,target=.2)
