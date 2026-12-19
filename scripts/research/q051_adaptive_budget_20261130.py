"""Frozen research policies: prior-close signals, changes to new entries only."""
import numpy as np
import pandas as pd

from backtesting.winner_portfolio_budget import PortfolioRiskPolicy


CASES = {
    'VOL30': 'Budget de volatilité 30 % permanent',
    'SWITCH_VOL': 'Bascule Vol20 selon volatilité SPY',
    'SWITCH_TREND': 'Bascule Vol20 selon tendance SPY',
}


def market_states(spy, case):
    if case not in CASES:
        raise ValueError('Unknown frozen policy')
    s = spy.astype(float).sort_index()
    if (not isinstance(s.index, pd.DatetimeIndex) or s.index.tz is not None
            or s.index.has_duplicates or s.index.hasnans
            or not np.isfinite(s).all() or not s.gt(0).all()):
        raise ValueError('Unique complete positive SPY daily closes required')
    vol = s.pct_change(fill_method=None).rolling(20, min_periods=20).std() * np.sqrt(252.)
    sma = s.rolling(200, min_periods=200).mean()
    ema = s.ewm(span=20, adjust=False, min_periods=20).mean()
    ret20 = s / s.shift(20) - 1.
    ret5 = s / s.shift(5) - 1.
    active = False
    bad = good = 0
    rows = []
    for day in s.index:
        qualified = bool(np.isfinite([vol.loc[day], sma.loc[day], ema.loc[day], ret20.loc[day], ret5.loc[day]]).all())
        danger = recovery = False
        if qualified:
            if case == 'SWITCH_VOL':
                danger = bool(vol.loc[day] > .25)
                recovery = bool(vol.loc[day] < .20)
            elif case == 'SWITCH_TREND':
                danger = bool(s.loc[day] < .98 * sma.loc[day] and ret20.loc[day] < 0)
                recovery = bool(s.loc[day] > ema.loc[day] and ret5.loc[day] > 0)
        previous = active
        transition = ''
        if case == 'VOL30':
            active = qualified
        elif qualified:
            if not active:
                bad = bad + 1 if danger else 0
                good = 0
                if bad >= 2:
                    active = True
                    transition = 'ON'
                    bad = good = 0
            else:
                good = good + 1 if recovery else 0
                bad = 0
                if good >= 3:
                    active = False
                    transition = 'OFF'
                    bad = good = 0
        rows.append(dict(signal_date=day, qualified=qualified, active=active,
            previous_active=previous, transition=transition,
            target=.30 if case == 'VOL30' else (.20 if active else np.nan),
            spy_close=s.loc[day], spy_vol20=vol.loc[day], spy_sma200=sma.loc[day],
            spy_ema20=ema.loc[day], spy_return20=ret20.loc[day], spy_return5=ret5.loc[day],
            danger=danger, recovery=recovery, danger_count=bad, recovery_count=good))
    return pd.DataFrame(rows).set_index('signal_date')


def previous_state(states, opening):
    stamp = pd.Timestamp(opening)
    if stamp.tzinfo is None:
        raise ValueError('Timezone-aware entry required')
    entry = pd.Timestamp(stamp.tz_convert('America/New_York').date())
    before = states.index[states.index < entry]
    if not len(before):
        raise ValueError('Prior decision session missing')
    day = before[-1]
    row = states.loc[day]
    if not bool(row.qualified):
        raise ValueError('Prior market state unqualified')
    return day, row


class AdaptiveBudget:
    def __init__(self, close, states):
        self.states = states
        self.receipts = []
        self.policies = {target: PortfolioRiskPolicy(close, target=target, lookback=60)
                         for target in [.20, .30]}

    def wrap(self, native):
        protected = {target: policy.wrap(native) for target, policy in self.policies.items()}

        def approve(state, version, proposed, snapshot, now, *, context):
            day, row = previous_state(self.states, snapshot['opening_at'])
            target = float(row.target)
            base = native(state, version, proposed, snapshot, now, context=context)
            details = []
            if np.isfinite(target):
                if target not in protected:
                    raise ValueError('Target outside frozen protocol')
                policy = self.policies[target]
                start = len(policy.receipts)
                # Native sizing is deterministic; the common wrapper rechecks
                # its existing budget, caps and minimum notional after shrinking.
                result = protected[target](state, version, proposed, snapshot, now, context=context)
                details = policy.receipts[start:]
            else:
                result = base
            if int(result['max_quantity']) > int(base['max_quantity']):
                raise ValueError('Protection increased native quantity')
            self.receipts.append(dict(time=str(now), signal_date=str(day.date()),
                symbol=state['symbol'], active=bool(row.active), target=target,
                native_quantity=int(base['max_quantity']), final_quantity=int(result['max_quantity']),
                budget_called=bool(details), reason=details[-1].get('reason') if details else 'NATIVE',
                covariance_end=details[-1].get('history_end') if details else None,
                current_vol=details[-1].get('current_vol') if details else None,
                approved_vol=details[-1].get('approved_vol') if details else None))
            return result

        return approve
