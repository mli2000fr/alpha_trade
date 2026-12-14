from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from backtesting.winner_pilot_book import Book, PilotSettings
from backtesting.winner_pilot_intraday import qualify
from backtesting.winner_pilot_sql import daily_tape


def fixture(n=78):
    t = pd.date_range('2021-01-05 14:30', periods=n, freq='5min', tz='UTC')
    return t, pd.DataFrame(dict(timestamp=t, symbol='A', open=100., high=102.,
                                low=99., close=100., volume=100.))


@pytest.mark.parametrize('scale',[1/3, .1, 5., 1.])
def test_consistent_units_only(scale):
    t,g = fixture()
    raw = g.copy()
    raw[['open','low','high','close']] /= scale
    result = qualify(raw,t,(100.,99.,102.,100.))
    assert not result.incomplete and result.scale == pytest.approx(scale)
    np.testing.assert_allclose(result.prices,g[['open','low','close']])
    raw.loc[5,'low'] *= .7
    if scale != 1.:
        assert qualify(raw,t,(100.,99.,102.,100.)).method == 'DAILY_BASIS'


def test_reject_arbitrary_scale_corruption_and_sparse_sessions():
    t,g = fixture()
    daily = (100.,99.,102.,100.)
    assert qualify(None,t,daily).method == 'DAILY_ABSENT'
    assert qualify(g.drop(range(1,5)),t,daily).method == 'DAILY_SPARSE'
    assert qualify(g.drop(range(1,17,2)),t,daily).method == 'DAILY_SPARSE'
    assert qualify(pd.concat([g,g.iloc[:1]]),t,daily).method == 'DAILY_INVALID_TIME'
    assert qualify(g.assign(volume=0),t,daily).method == 'DAILY_INVALID_BAR'
    assert qualify(g,t,np.array(daily)*.823).method == 'DAILY_BASIS'


def test_gap_can_fill_below_stop_without_interpolation():
    t,g = fixture()
    g.loc[6,['open','low','close']] = [93.,92.,96.]
    res = qualify(g.drop([4,5]),t,(100.,92.,102.,100.))
    assert res.incomplete and res.observed == 76
    np.testing.assert_array_equal(res.prices[4:6],100.)
    book = Book('account',PilotSettings(),4000,.0008,.065)
    book.settle(t[0].date(),0,{'A':100.},{'A':res.prices},len(t),[],{'A':.2})
    sale = book.orders[-1]
    assert (sale['reason'],sale['price'],sale['minute']) == ('STOP_GAP',93.,30)


def test_close_reconciliation_on_short_session_and_no_future_mark():
    t,g = fixture(42)
    res = qualify(g.drop([0,5,41]),t,(100.,94.,102.,101.))
    assert res.method == 'PARTIAL'
    assert res.prices[0,0] == 100
    assert min(res.prices[:-1,1]) == 99
    np.testing.assert_array_equal(res.prices[-1],[100.,94.,101.])
    book = Book('account',PilotSettings(),4000,.0008,.065)
    book.settle(t[0].date(),0,{'A':100.},{'A':res.prices},len(t),[],{'A':.2})
    assert book.orders[-1]['reason']=='STOP' and book.orders[-1]['price']==95.


def test_sql_replay_and_paper_are_isolated():
    t,g = fixture()
    def source(day,symbols):
        return g.drop([5]).assign(low=96.)
    s = SimpleNamespace(session_date=t[0].date(),open_at_utc=t[0],close_at_utc=t[-1]+pd.Timedelta(minutes=5))
    p = SimpleNamespace(cols={'A':0},open=np.array([[100.]]),low=np.array([[96.]]),close=np.array([[100.]]))
    args = (source,p,np.array([[102.]]),s,0,['A'])
    assert daily_tape(*args)['A'][1][0,1]==100.
    assert daily_tape(*args,repair_replay=True)['A'].prices[0,1]==96.

