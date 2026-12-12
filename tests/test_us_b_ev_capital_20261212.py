import pandas as pd
import pytest
from scripts.research.us_b_ev_capital_report_20261212 import compare
from scripts.research.us_b_ev_capital_20261212 import CAPITALS, ORIGINAL, folder, run


def fixture_result(trades,ending,dd):
    row=dict(final=ending,return_pct=100*(ending/2000-1),dd_pct=dd,close_dd_pct=dd,
             win_pct=50.,exposure_pct=80.,window_pct=-10.,worst20_pct=-20.)
    ledger=pd.DataFrame(trades,columns=['symbol','entry_date','quantity','pnl'])
    return row,[],pd.Series([ending]),ledger.set_index(['symbol','entry_date'])


def test_attribution_separates_quantities_and_replaced_operations():
    a=fixture_result([('A',1,5,50),('X',1,1,-10)],2040,-20)
    b=fixture_result([('A',1,7,70),('X',2,1,-5)],2064,-18)
    d=compare(2000,a,b)
    assert (d['common'],d['different_qty'])==(1,1)
    assert (d['size_effect'],d['price_effect'],d['unshared'])==(20.,0.,5.)
    assert d['open_and_interest']==-1
    assert d['both_better'] and d['dd_pct_delta_pp']==2.


def test_higher_return_but_deeper_drawdown_is_not_joint_improvement():
    a=fixture_result([('A',1,5,50)],2050,-10.)
    b=fixture_result([('A',1,5,80)],2080,-20.)
    d=compare(2000,a,b)
    assert not d['both_better'] and d['price_effect']==30.
    b[2].index=[1]
    with pytest.raises(ValueError,match='Clock'):
        compare(2000,a,b)


def test_reference_cannot_be_overwritten_and_scenarios_are_separate():
    assert len({folder(k,c) for k in CAPITALS for c in ('B','RERANK')})==10
    assert folder(4000,'RERANK')==ORIGINAL/'RERANK'
    with pytest.raises(ValueError,match='read-only'):
        run(4000,'B')
    with pytest.raises(ValueError):
        folder(2000,'EV')
