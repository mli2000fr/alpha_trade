import numpy as np
import pandas as pd
import pytest
from scripts.research.us_b_ev_20261212 import expected, outcome, selections


def test_entry_session_stop_and_first_gap_are_respected():
    o = np.full((4,11),100.)
    lo = o.copy()
    o[:,10] = 120.
    lo[:,10] = 75.
    lo[0,0] = 95.
    o[1,2] = lo[1,2] = 90.
    lo[1,5] = 83.
    lo[2,9] = 94.
    assert outcome(o,lo)==pytest.approx(np.array([95.,90.,95.,120.])*.9992/100.08-1)


def test_costs_apply_to_both_legs_and_probabilities_weight_both_outcomes():
    price = np.full((1,11),100.)
    assert outcome(price,price)[0]==pytest.approx(-.16/100.08)
    assert expected(.34,.10,.05)==pytest.approx(.001)
    assert expected(.5,.02,.05)==pytest.approx(-.015)


def test_only_ev_can_replace_b_and_veto_does_not_backfill():
    d = pd.DataFrame(dict(symbol=list('ABCDE'),date=['2022-01-03']*3+['2022-01-04']*2,
        oracle_rank=[1,2,3,1,2],ev=[-.01,.01,.05,0.,.04],
        keep_B=[True,True,False,True,False],n=[2,2,2,1,1]))
    batches = selections(d)
    assert batches['RERANK'].symbol.tolist()==['B','A','D']
    assert batches['GATE'].symbol.tolist()==['B']
    assert batches['EV'].symbol.tolist()==['C','B','E']
    for k,f in selections(d.iloc[:3]).items():
        pd.testing.assert_frame_equal(f,batches[k][batches[k].date.eq('2022-01-03')])
