"""Vol25 core / Vol20 alert. Frozen research-only policies, native limits kept."""
import numpy as np

from backtesting.winner_portfolio_budget import PortfolioRiskPolicy
from scripts.research.q051_adaptive_budget_20261130 import (
    AdaptiveBudget, market_states as original_states,
)


CASES = {
    'A_VOL25': 'A — Vol25 permanent',
    'B_VOL25_20': 'B — Vol25 normal, Vol20 en alerte',
    'C_VOL25_20_RECOVERY': 'C — Vol25/20, bascule sans contradiction',
}


def market_states(spy, case):
    if case not in CASES:
        raise ValueError('Unknown frozen modulation case')
    frame = original_states(spy, 'SWITCH_TREND')
    frame['raw_danger'] = frame.danger
    frame['activation_condition'] = frame.danger
    frame['conflict_suppressed'] = False
    if case == 'A_VOL25':
        frame['active'] = False
        frame['previous_active'] = False
        frame['transition'] = ''
        frame['danger_count'] = 0
        frame['recovery_count'] = 0
    elif case == 'C_VOL25_20_RECOVERY':
        # A short-term recovery vote has priority over raw long-term danger.
        # It prevents a new ON while the same close satisfies the OFF input.
        # Exit still needs three consecutive recovery closes, exactly as B.
        active = False
        bad = good = 0
        for day, row in frame.iterrows():
            previous = active
            transition = ''
            danger = bool(row.raw_danger and not row.recovery)
            frame.at[day, 'activation_condition'] = danger
            frame.at[day, 'conflict_suppressed'] = bool(row.raw_danger and row.recovery)
            if bool(row.qualified):
                if not active:
                    bad = bad+1 if danger else 0
                    good = 0
                    if bad >= 2:
                        active = True
                        transition = 'ON'
                        bad = good = 0
                else:
                    good = good+1 if row.recovery else 0
                    bad = 0
                    if good >= 3:
                        active = False
                        transition = 'OFF'
                        bad = good = 0
            frame.loc[day, ['active', 'previous_active', 'transition', 'danger_count', 'recovery_count']] = (
                active, previous, transition, bad, good)
    frame['target'] = np.where(frame.active, .20, .25)
    return frame


class ModulatedBudget(AdaptiveBudget):
    def __init__(self, close, states):
        if not states.target.isin([.20, .25]).all():
            raise ValueError('All states require a permanent .20 or .25 budget')
        super().__init__(close, states)
        self.policies = {target: PortfolioRiskPolicy(close, target=target, lookback=60)
                         for target in [.20, .25]}
