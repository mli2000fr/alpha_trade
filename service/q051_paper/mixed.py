"""Per-account P2-P4 PAPER decisions, sealed at risk and armed under the execution lock."""
from datetime import UTC, datetime, timedelta
from math import isfinite
from zoneinfo import ZoneInfo

import pandas as pd
from sqlalchemy import bindparam, text

from common.daily_bar_sources import load_daily_close_series
from common.market_calendar import get_market_calendar
from common.mixed_protection import mixed_active
from common.q051_paper import PILOT_IDS, require_paper, validate_frozen
from common.winner_pyramiding import aware
from execution_engine.winner_campaign_store import WinnerCampaignStore

PROFILE = PILOT_IDS['p2_p4']


def _exits(engine, account, states, cutoff):
    # A partial sale is not a closed position. Classify only the last confirmed
    # sell of each closed campaign, not each lot or each partial fill.
    orders = {}
    for state in states:
        if state['status'] != 'CLOSED':
            continue
        actions = {op['broker_id']: op['action'] for op in state['operations'] if op.get('broker_id')}
        for lot in state['lots']:
            for order_id, qty in lot['sell_seen'].items():
                if qty and actions.get(order_id) != 'MIXED_TRIM':
                    action = actions.get(order_id)
                    if action not in ('EXIT','STOP_EXIT','PROTECT','REARM','TIGHTEN','MIXED_RELEASE'):
                        raise ValueError('Mixte PAPER : vente définitive non identifiée')
                    orders[order_id] = (state['campaign_id'], action != 'EXIT')
    if not orders:
        return []
    query = text('SELECT f.broker_order_id, MAX(f.fill_timestamp) AS stamp FROM execution_broker_fills f '
                 'JOIN execution_runs e ON e.exec_run_id=f.exec_run_id '
                 "WHERE f.account_id=:account AND e.broker_mode='paper' AND f.fill_timestamp<=:cutoff "
                 'AND f.broker_order_id IN :ids GROUP BY f.broker_order_id '
                 'ORDER BY stamp DESC, f.broker_order_id').bindparams(bindparam('ids', expanding=True))
    closed = {}
    with engine.connect() as conn:
        for oid, stamp in conn.execute(query, dict(account=account, cutoff=cutoff, ids=list(orders))):
            campaign, stop = orders[oid]
            closed.setdefault(campaign, stop)
            if len(closed) == 10:
                break
    if len(closed) < min(10, len({v[0] for v in orders.values()})):
        raise ValueError('Mixte PAPER : sorties non rapprochées des exécutions')
    return list(closed.values())


def _signal(engine, broker, days, stops):
    if len(stops) < 10 or sum(stops) < 6:
        return False, {}
    raw = broker._client.get_portfolio_history(period='1M', timeframe='1D')
    ny = ZoneInfo('America/New_York')
    equity = {datetime.fromtimestamp(ts, UTC).astimezone(ny).date(): value
              for ts, value in zip(raw['timestamp'], raw['equity'], strict=True)}
    if equity and min(equity) > days[0] and all(d in equity for d in days if d >= min(equity)):
        return False, dict(warmup=True)
    if any(not equity.get(day) or not isfinite(float(equity[day])) or float(equity[day]) <= 0 for day in days):
        raise ValueError('Mixte PAPER : 11 clôtures du compte requises')
    spy = load_daily_close_series(engine, 'SPY', days[-1]).reindex(pd.DatetimeIndex(days))
    if not all(isfinite(v) and v > 0 for v in spy):
        raise ValueError('Mixte PAPER : historique SPY incomplet')
    values = dict(nav0=float(equity[days[0]]), nav=float(equity[days[-1]]),
                  spy0=float(spy.iloc[0]), spy=float(spy.iloc[-1]))
    return mixed_active(**values, stops=stops), values


def decision(engine, broker, context):
    account, day = context['account_id'], context['signal_day']
    require_paper(account, context['broker_mode'])
    calendar = get_market_calendar('US_EQ', allow_us_weekday_fallback=False)
    sessions = [s for s in calendar.sessions(day-timedelta(days=40), day+timedelta(days=14)) if s.is_open]
    i = [s.session_date for s in sessions].index(day)
    upcoming = sessions[i+1].open_at_utc
    if i < 10 or not sessions[i].close_at_utc < aware(context['captured_at']) < upcoming:
        raise ValueError('Mixte PAPER : décision requise entre clôture et ouverture suivante')
    states = [r['state'] for r in WinnerCampaignStore(engine).rows(account, 'paper', active_only=False)
              if (r['state'].get('paper_strategy_profile') or {}).get('profile_id') == PROFILE]
    stops = _exits(engine, account, states, sessions[i].close_at_utc)
    active, evidence = _signal(engine, broker, [s.session_date for s in sessions[i-10:i+1]], stops)
    changes = []
    for state in states:
        if (state['status'] != 'OPEN' or not state['due_open'] or aware(state['due_open']) <= upcoming
                or state.get('manual_review') or state.get('deadline_cancel_started_at')):
            continue
        validate_frozen(state['paper_strategy_profile'])
        if state.get('mixed_active', False) == active:
            continue
        symbol = state['symbol']
        price = float(context['reference_closes'][symbol])
        if not isfinite(price) or price <= 0:
            raise ValueError(f'Mixte PAPER : clôture absente pour {symbol}')
        entry = state['initial_filled_notional'] / state['initial_filled_quantity']
        held = sum(l['remaining'] for l in state['lots'])
        change = 0
        if active and price < entry:
            change = -(held // 2)
        elif not active:
            change = min(state.get('mixed_sold', 0), state['initial_filled_quantity']-held)
        changes.append(dict(campaign_id=state['campaign_id'], symbol=symbol, held=held, close=price,
                            change=change))
    return dict(day=str(day), active=active, stops=sum(stops), exits=len(stops), evidence=evidence,
                opening=upcoming.isoformat(), changes=changes)


def arm(store, account, plan, risk_id, entries):
    """Never arm an unrelated holding or replay an old transition."""
    require_paper(account)
    changes = {c['campaign_id']: c for c in plan['changes']}
    if plan['active']:
        for entry in entries:
            if entry['outcome'] == 'PLAN_ARMED':
                changes[entry['campaign_id']] = dict(symbol=entry['symbol'], change=0, held=0)
    for key, change in changes.items():
        row = store.get(key)
        state = row['state']
        if (state['account_id'] != account or state['broker_mode'] != 'paper'
                or state['symbol'] != change['symbol']
                or validate_frozen(state['paper_strategy_profile'])['profile_id'] != PROFILE):
            raise ValueError('Mixte PAPER : campagne incompatible')
        if state.get('mixed_active', False) == plan['active']:
            continue
        if state['status'] not in ('OPEN','PENDING') or sum(l['remaining'] for l in state['lots']) != change['held']:
            raise ValueError('Mixte PAPER : position modifiée depuis le risque')
        state['mixed_active'] = plan['active']
        state['mixed_plan'] = dict(change, risk_id=risk_id, opening=plan['opening'], day=plan['day'])
        store.save(state, row['version'])
