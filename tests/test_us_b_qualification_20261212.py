import numpy as np
import pandas as pd
import pytest

from scripts.research.us_b_corridor_20261212 import plan
from scripts.research.us_b_scores_20261212 import coefficients, ranked


def scenario(vol):
    a = np.tile([1.,-1.],30)
    a = a*vol/(a.std(ddof=1)*np.sqrt(252))
    data = pd.DataFrame({'ABC':a},index=pd.bdate_range('2024-01-01',periods=60))
    return data,[dict(symbol='ABC',side='long',qty=10,quantity=10,mark=100.)]


def test_corridor_no_turnover_between_target_and_trigger():
    history,positions = scenario(.29)
    vol,sales = plan(history,history.index[-1],positions,1000.)
    assert vol==pytest.approx(.29) and not sales


def test_corridor_past_only_round_retained_shares_down():
    history,positions = scenario(.40)
    prior = history.index[-1]
    history.loc[prior+pd.Timedelta(days=1)] = 100.
    vol,sales = plan(history,prior,positions,1000.)
    assert vol==pytest.approx(.40) and sales=={'ABC':4}
    history.iloc[2,0] = np.nan
    with pytest.raises(ValueError,match='60 complete'):
        plan(history,prior,positions,1000.)


def test_nonnegative_calibration_may_be_flat():
    examples = pd.DataFrame({'logit':[-2.,-1.,1.,2.],'y':[1.,1.,0.,0.]})
    slope,_ = coefficients(examples,np.array([0.,0.]),1.)
    assert slope==0.


def test_ties_use_oracle_and_symbol_only():
    data = pd.DataFrame(dict(symbol=['Z','U','T'],oracle_rank=[2,1,1],
        date=['2026-01-07']*3,score=[.5]*3,long=[1,1,0]))
    assert ranked(data,'score').symbol.tolist()==['T','U','Z']
