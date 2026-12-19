import numpy as np
import pandas as pd
import pytest

from scripts.research.q051_adaptive_budget_20261130 import market_states as original_states
from scripts.research.q051_modulated_budget_20261130 import market_states, ModulatedBudget


def prices():
    idx = pd.bdate_range('2019-01-01', periods=750)
    returns = np.r_[np.full(250, .001), np.tile([-.04, .03], 80), np.full(340, .002)]
    return pd.Series(100*np.exp(np.cumsum(returns)), index=idx)


@pytest.mark.parametrize('case', ['A_VOL25', 'B_VOL25_20', 'C_VOL25_20_RECOVERY'])
def test_prefix_invariance_and_permanent_budget(case):
    s = prices()
    full = market_states(s, case)
    assert full.target.isin([.20, .25]).all()
    for n in [260, 320, 450, 650]:
        pd.testing.assert_frame_equal(full.iloc[:n], market_states(s.iloc[:n], case))


def test_a_is_always_vol25():
    states = market_states(prices(), 'A_VOL25')
    assert states.target.eq(.25).all()
    assert not states.active.any()
    assert states.transition.eq('').all()


def test_b_keeps_original_timing_exactly():
    s = prices()
    original = original_states(s, 'SWITCH_TREND')
    actual = market_states(s, 'B_VOL25_20')
    cols = ['active', 'previous_active', 'transition', 'danger_count', 'recovery_count']
    pd.testing.assert_frame_equal(actual[cols], original[cols])


def test_c_priority_and_confirmation_counts():
    states = market_states(prices(), 'C_VOL25_20_RECOVERY')
    assert not (states.activation_condition & states.recovery).any()
    assert states.conflict_suppressed.any()
    on = states.index[states.transition.eq('ON')]
    off = states.index[states.transition.eq('OFF')]
    assert len(on) and len(off)
    for day in on:
        n = states.index.get_loc(day)
        assert states.iloc[n-1:n+1].activation_condition.all()
    for day in off:
        n = states.index.get_loc(day)
        assert states.iloc[n-2:n+1].recovery.all()


@pytest.mark.parametrize('case', ['A_VOL25', 'B_VOL25_20', 'C_VOL25_20_RECOVERY'])
def test_native_veto_survives_all_states(case):
    close = prices().to_frame('SPY')
    states = market_states(close.SPY, case)
    policy = ModulatedBudget(close, states)
    for day in [close.index[300], close.index[400], close.index[600]]:
        stamp = day.tz_localize('America/New_York')+pd.Timedelta(hours=9, minutes=30)
        result = policy.wrap(lambda *a, **kw: dict(max_quantity=0))(
            {'symbol': 'SPY'}, 1, 100, {'opening_at': stamp}, stamp, context={})
        assert result['max_quantity'] == 0
        assert policy.receipts[-1]['target'] in [.20, .25]


def test_budget_never_silently_accepts_unprotected_state():
    close = prices().to_frame('SPY')
    states = market_states(close.SPY, 'A_VOL25')
    states.loc[states.index[300], 'target'] = np.nan
    with pytest.raises(ValueError, match='permanent'):
        ModulatedBudget(close, states)
