"""Research-only mechanics: split time exit and downside co-loss budget. No I/O."""
from dataclasses import replace
from datetime import timedelta
from functools import lru_cache
import inspect
import math

import numpy as np
import pandas as pd


def calibration(close, end='2020-12-31', lookback=60):
    """Normalize downside target using pre-test equal-weight baskets only."""
    returns = close.loc[:end].pct_change(fill_method=None)
    rows = []
    for i in range(lookback, len(returns)):
        h = returns.iloc[i-lookback+1:i+1].dropna(axis=1)
        h = h.loc[:, h.std().gt(1e-10)]
        if h.shape[1] < 20:
            continue
        basket = h.mean(axis=1)
        ordinary = float(basket.std(ddof=1)*np.sqrt(252))
        # Sum of component negative returns, before aggregation: common losses.
        negative = h.clip(upper=0).mean(axis=1)
        downside = float(np.sqrt(np.mean(negative**2)*252))
        if ordinary > 0:
            rows.append(dict(date=str(h.index[-1].date()), names=h.shape[1],
                ordinary=ordinary, downside=downside, ratio=downside/ordinary))
    if len(rows) < 126:
        raise ValueError('Insufficient pre-2021 normalization history')
    frame = pd.DataFrame(rows)
    target = .20*float(frame.ratio.median())
    if not 0 < target < 1:
        raise ValueError('Invalid calibrated downside target')
    return target, frame


def downside_limit(returns, *, prior_day, positions, pending, symbol, price,
                   equity, proposed, target, lookback=60):
    from risk_management.portfolio_volatility import portfolio_limit
    # Native validation of dates, missing values, quantities, units and exposures.
    portfolio_limit(returns, prior_day=prior_day, positions=positions, pending=pending,
        symbol=symbol, price=price, equity=equity, proposed=proposed,
        target=target, lookback=lookback)
    weights = {symbol: 0.}
    for item in positions:
        weights[item['symbol']] = weights.get(item['symbol'], 0.)+float(item['quantity'])*float(item['mark'])/equity
    for item in pending:
        weights[item['symbol']] = weights.get(item['symbol'], 0.)+float(item['notional'])/equity
    names = sorted(weights)
    history = returns.loc[:pd.Timestamp(prior_day), names].tail(lookback)
    negative = np.minimum(history.to_numpy(float), 0.)
    matrix = negative.T@negative/len(negative)*252.
    w = np.array([weights[n] for n in names]); j = names.index(symbol)
    current = max(float(w@matrix@w), 0.)
    full = w.copy(); full[j] += proposed*price/equity
    predicted = max(float(full@matrix@full), 0.)
    if current >= target**2:
        quantity = 0
    elif predicted <= target**2:
        quantity = proposed
    else:
        a = float(matrix[j, j]); b = float(2*matrix[j]@w); c = current-target**2
        limit = (-b+math.sqrt(max(b*b-4*a*c, 0.)))/(2*a) if a > 1e-18 else (-c/b if b > 0 else proposed*price/equity)
        quantity = min(proposed, max(0, math.floor(limit*equity/price)))
    after = w.copy(); after[j] += quantity*price/equity
    risk = math.sqrt(max(float(after@matrix@after), 0.))
    if quantity and risk > target+1e-10:
        raise ValueError('Downside budget exceeded')
    return dict(quantity=quantity, reason='DOWNSIDE_COLOSS_BUDGET', prior_day=str(pd.Timestamp(prior_day).date()),
        history_start=str(history.index[0].date()), history_end=str(history.index[-1].date()),
        lookback=lookback, target=target, current_vol=math.sqrt(current),
        proposed_vol=math.sqrt(predicted), approved_vol=risk)


def split_runtime(native):
    class SplitRuntime(native):
        def deadline(self):
            if sum(l['quantity'] for l in self.state['lots']) >= 2:
                return False  # Research open6/open16 hook owns these exits.
            return super().deadline()
    return SplitRuntime


@lru_cache(maxsize=16384)
def research_due(first, horizon):
    from common.winner_pyramiding import due_open, WinnerPyramidingConfig
    return due_open(first, WinnerPyramidingConfig(horizon_sessions=horizon))


def split_at_open(store, repo, book, config, opening, bars):
    """After standing gap stops, before new buys. Same native lot/cash/fees."""
    from common.winner_pyramiding import aware, due_open, WinnerPyramidingConfig
    from execution_engine.winner_runtime import WinnerCampaignRuntime
    from execution_engine.winner_broker import make_intent
    from execution_engine.models import IntentRole
    for record in store.rows():
        state = record['state']
        if not state['lots'] or sum(l['quantity'] for l in state['lots']) < 2:
            continue
        runtime = WinnerCampaignRuntime(store, repo, book, config, market=lambda *_: {}, risk=lambda *_: {}, now=opening)
        runtime.state, runtime.version = state, record['version']
        runtime.reconcile(); runtime.reconcile_lots()
        if not any(l['remaining'] for l in state['lots']):
            continue
        early = research_due(state['first_fill_at'], 5)
        final = research_due(state['first_fill_at'], 15)
        kind = 'RESEARCH_H15' if opening >= final else 'RESEARCH_H5' if opening >= early else None
        if not kind or any(o['action'] == kind for o in state['operations']):
            continue
        symbol = state['symbol']
        if symbol not in bars:
            raise ValueError('Missing split exit opening '+symbol)
        remaining = sum(l['remaining'] for l in state['lots'])
        quantity = remaining if kind == 'RESEARCH_H15' else min(remaining, sum(l['quantity'] for l in state['lots'])//2)
        intent = make_intent(state, state['campaign_id']+'-'+kind, quantity=quantity, side='sell',
            role=IntentRole.EXIT, order_type='market', price=book.marks[symbol])
        key = intent.intent_id
        if key in book.orders:
            raise ValueError('Duplicate split exit')
        book.intents[key] = intent
        book.orders[key] = dict(id=key, status='new', type='market', side='sell', qty=str(quantity), filled_qty='0')
        book.close(symbol, quantity, book.marks[symbol], key, kind)
        operation = dict(key=key, action=kind, status='DONE', booked_quantity=0)
        runtime.book_sell(operation, book.orders[key])
        state['operations'].append(operation)
        for lot in state['lots']:
            for name in ('stop_order_id', 'tp_order_id'):
                oid = lot.get(name)
                if oid and book.orders[oid]['status'] == 'new':
                    if not lot['remaining']:
                        book.cancel(oid)
                    else:
                        book.orders[oid]['qty'] = str(lot['remaining'])
                        book.intents[oid] = replace(book.intents[oid], qty=lot['remaining'])
        if not any(l['remaining'] for l in state['lots']):
            state['status'] = 'CLOSED'
        runtime.save()


def adapted_split_replay():
    """Checked in-memory hook. No production source/config modification."""
    import backtesting.winner_intraday as native
    source = inspect.getsource(inspect.unwrap(native.run_winner_replay))
    anchor = '            book.resolve(bars, opening=True)'
    if source.count(anchor) != 1:
        raise ValueError('Native replay hook changed')
    source = source.replace(anchor, anchor+'\n            split_at_open(store,repo,book,exec_cfg,opening,bars) if offset==0 else None')
    namespace = dict(native.__dict__, split_at_open=split_at_open,
        WinnerCampaignRuntime=split_runtime(native.WinnerCampaignRuntime))
    exec(compile(source, '<research_split_exit>', 'exec'), namespace)
    return namespace['run_winner_replay']
