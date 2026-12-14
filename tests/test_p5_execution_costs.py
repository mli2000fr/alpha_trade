"""P5 uses no information from the execution day to flag an expensive entry."""
import numpy as np
import pandas as pd
import pytest
from scripts.research.us_p5_execution_costs_20261214 import Cost, factors


def test_pretrade_estimate_ignores_entry_and_later_bars():
    op=pd.DataFrame({'a':[10.]*24,'b':[10.]*24})
    cl=op*1.04
    vol=op*1000
    vol['b']*=4
    a,b=factors(op,cl,vol)
    assert a.iloc[:15].isna().all().all()
    assert a.iloc[20,0] == pytest.approx(2*a.iloc[20,1])
    for x in (op,cl,vol):
        x.iloc[20:]=np.nan
    for initial,new in zip((a,b),factors(op,cl,vol)):
        pd.testing.assert_frame_equal(initial.iloc[:21],new.iloc[:21])


def test_cost_floor_and_missing_history_do_not_double_charge():
    assert Cost(2.,.001).estimate(1000)==8
    assert Cost(15.,.1).estimate(100)==16
    assert Cost(np.nan,np.nan).estimate(100)==18
    assert Cost(15.,.1).estimate(400)==17

