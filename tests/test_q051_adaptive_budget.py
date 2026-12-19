import numpy as np
import pandas as pd
import pytest

from scripts.research.q051_adaptive_budget_20261130 import market_states, previous_state, AdaptiveBudget


def prices():
    idx = pd.bdate_range('2019-01-01', periods=750)
    returns = np.r_[np.full(250, .001), np.tile([-.04, .03], 80), np.full(340, .002)]
    return pd.Series(100 * np.exp(np.cumsum(returns)), index=idx)


@pytest.mark.parametrize('case', ['VOL30', 'SWITCH_VOL', 'SWITCH_TREND'])
def test_future_prices_cannot_change_past_state(case):
    s = prices()
    full = market_states(s, case)
    for n in [260, 320, 450, 650]:
        pd.testing.assert_frame_equal(full.iloc[:n], market_states(s.iloc[:n], case))


@pytest.mark.parametrize('case', ['SWITCH_VOL', 'SWITCH_TREND'])
def test_two_bad_closes_activate_three_recovery_closes_deactivate(case):
    states = market_states(prices(), case)
    on = states.index[states.transition.eq('ON')]
    off = states.index[states.transition.eq('OFF')]
    assert len(on) and len(off)
    for day in on:
        n = states.index.get_loc(day)
        assert states.iloc[n-1:n+1].danger.all()
    for day in off:
        n = states.index.get_loc(day)
        assert states.iloc[n-2:n+1].recovery.all()


def test_entry_uses_strictly_previous_session():
    s = market_states(prices(), 'SWITCH_VOL')
    day = s.index[320]
    signal, row = previous_state(s, pd.Timestamp(day.date()).tz_localize('America/New_York') + pd.Timedelta(hours=9, minutes=30))
    assert signal == s.index[319]
    with pytest.raises(ValueError, match='Timezone-aware'):
        previous_state(s, day)


def test_normal_mode_preserves_native_sizing_and_veto():
    close = prices().to_frame('SPY')
    states = market_states(close.SPY, 'SWITCH_VOL')
    index = states.index[(states.qualified & ~states.active)][0]
    entry = close.index[close.index.get_loc(index)+1]
    stamp = entry.tz_localize('America/New_York') + pd.Timedelta(hours=9, minutes=30)
    budget = AdaptiveBudget(close, states)
    for quantity in [0, 7]:
        result = budget.wrap(lambda *a, **k: dict(max_quantity=quantity))(
            {'symbol': 'SPY'}, 1, 100, {'opening_at': stamp}, stamp, context={})
        assert result['max_quantity'] == quantity
        assert budget.receipts[-1]['signal_date'] == str(index.date())


def test_permanent_policy_never_overrides_native_veto():
    close = prices().to_frame('SPY')
    states = market_states(close.SPY, 'VOL30')
    stamp = close.index[300].tz_localize('America/New_York') + pd.Timedelta(hours=9, minutes=30)
    budget = AdaptiveBudget(close, states)
    result = budget.wrap(lambda *a, **k: dict(max_quantity=0))(
        {'symbol': 'SPY'}, 1, 100, {'opening_at': stamp}, stamp, context={})
    assert result['max_quantity'] == 0
