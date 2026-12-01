"""Read-only holding ages for the selected Alpaca account and broker mode."""
from __future__ import annotations

import json
import logging
import math

import pandas as pd
import streamlit as st
from sqlalchemy import inspect, text

LOGGER = logging.getLogger(__name__)
LOT_COLUMNS = ['account_id', 'broker_mode', 'symbol', 'quantity', 'opened_at', 'due_open', 'source']


@st.cache_data(ttl=60, show_spinner=False)
def get_position_holding_lots(account_id: str, broker_mode: str) -> pd.DataFrame:
    """Use actual still-open fills, never a signal or submitted order date.

    No broker request, schema creation or trading-state mutation is performed.
    Winner lots are mode-scoped. The legacy canonical lot ledger is LONG-only.
    """
    from ihm.services.db import get_engine
    rows = []
    try:
        engine = get_engine()
        if engine is None:
            return pd.DataFrame(columns=LOT_COLUMNS)
        with engine.connect() as conn:
            tables = set(inspect(conn).get_table_names())
            if 'execution_winner_campaigns' in tables:
                result = conn.execute(text('''
                    SELECT account_id, broker_mode, symbol, state_json
                    FROM execution_winner_campaigns
                    WHERE account_id=:account_id AND broker_mode=:broker_mode
                      AND active_key IS NOT NULL
                '''), dict(account_id=account_id, broker_mode=broker_mode)).mappings()
                for row in result:
                    try:
                        state = json.loads(row['state_json'])
                        if (state.get('account_id') != account_id or state.get('broker_mode') != broker_mode
                                or state.get('symbol') != row['symbol']):
                            continue
                        if state.get('status') in ('CLOSED', 'CANCELED', 'EXPIRED'):
                            continue
                        for lot in state.get('lots', []):
                            quantity = float(lot.get('remaining') or 0.)
                            if math.isfinite(quantity) and quantity > 0:
                                rows.append(dict(account_id=account_id, broker_mode=broker_mode,
                                    symbol=row['symbol'], quantity=quantity, opened_at=state.get('first_fill_at'),
                                    due_open=state.get('due_open'), source='winner'))
                    except (ValueError, TypeError, AttributeError):
                        LOGGER.warning('Date de détention Winner illisible | account=%s symbol=%s', account_id, row['symbol'])
            if {'execution_position_lots', 'execution_positions'} <= tables:
                result = conn.execute(text('''
                    SELECT lot.account_id, lot.symbol, lot.remaining_qty, lot.opened_at,
                           pos.broker_mode
                    FROM execution_position_lots lot
                    JOIN execution_positions pos
                      ON pos.account_id=lot.account_id AND pos.symbol=lot.symbol
                    WHERE lot.account_id=:account_id AND pos.broker_mode=:broker_mode
                      AND lot.remaining_qty>0 AND lot.lot_status='OPEN'
                      AND pos.net_qty>0
                '''), dict(account_id=account_id, broker_mode=broker_mode)).mappings()
                rows.extend(dict(account_id=r['account_id'], broker_mode=r['broker_mode'], symbol=r['symbol'],
                    quantity=r['remaining_qty'], opened_at=r['opened_at'], due_open=None, source='canonical') for r in result)
    except Exception:
        # A missing/unavailable date must not hide positions or broker actions.
        LOGGER.warning('Dates de détention indisponibles | account=%s mode=%s', account_id, broker_mode)
    return pd.DataFrame(rows, columns=LOT_COLUMNS)


def with_holding_period(positions: pd.DataFrame, lots: pd.DataFrame, *, account_id: str,
                        broker_mode: str, as_of=None, calendar=None) -> pd.DataFrame:
    """Official US sessions elapsed, entry included, and frozen Winner due open.

    Reconcile the complete lot quantity with the broker before exposing an age.
    Winner uses its first_fill_at clock, including after partial exits/additions.
    Canonical-only positions use the oldest remaining fill and have no inferred
    scheduled exit. Missing/ambiguous dates and calendars stay nullable.
    """
    result = positions.drop(columns=['holding_days', 'holding_sessions', 'exit_due_at'], errors='ignore').copy()
    ages = pd.Series(pd.NA, index=result.index, dtype='Int64')
    exits = pd.Series(pd.NaT, index=result.index, dtype='datetime64[ns, UTC]')
    now = pd.Timestamp.now(tz='UTC') if as_of is None else pd.Timestamp(as_of)
    now = now.tz_localize('UTC') if now.tzinfo is None else now.tz_convert('UTC')
    today = now.tz_convert('America/New_York').date()
    if not result.empty and set(LOT_COLUMNS) <= set(lots) and {'symbol', 'qty'} <= set(result):
        qualified = lots.loc[lots.account_id.eq(account_id) & lots.broker_mode.eq(broker_mode)].copy()
        qualified['quantity'] = pd.to_numeric(qualified.quantity, errors='coerce')
        qualified['opened_at'] = pd.to_datetime(qualified.opened_at, utc=True, errors='coerce', format='mixed')
        qualified['symbol'] = qualified.symbol.astype(str).str.strip().str.upper()
        for idx, position in result.iterrows():
            # These two durable sources record LONG lots only. Do not assign a
            # previous LONG's age to a broker SHORT position.
            if str(position.get('side', '')).lower() != 'long':
                continue
            try:
                quantity = abs(float(position['qty']))
            except (TypeError, ValueError):
                continue
            if not math.isfinite(quantity) or quantity <= 0:
                continue
            symbol = str(position['symbol']).strip().upper()
            for source in ['winner', 'canonical']:
                group = qualified.loc[qualified.symbol.eq(symbol) & qualified.source.eq(source)]
                if (group.empty or not group.quantity.map(lambda v: pd.notna(v) and math.isfinite(v) and v > 0).all()
                        or group.opened_at.isna().any() or group.opened_at.gt(now).any()
                        or not math.isclose(float(group.quantity.sum()), quantity, rel_tol=1e-8, abs_tol=1e-7)):
                    continue
                opened = group.opened_at.min().tz_convert('America/New_York').date()
                due = pd.to_datetime(group.due_open, utc=True, errors='coerce', format='mixed')
                if source == 'winner' and due.notna().all() and due.nunique() == 1:
                    exits.loc[idx] = due.iloc[0]
                try:
                    if calendar is None:
                        from common.market_calendar import get_market_calendar
                        calendar = get_market_calendar('US_EQ', allow_us_weekday_fallback=False)
                    sessions = [s for s in calendar.sessions(opened, today) if s.is_open]
                    if sessions and sessions[0].session_date == opened:
                        ages.loc[idx] = sum(pd.Timestamp(s.open_at_utc) <= now for s in sessions)
                except Exception:
                    LOGGER.warning('Calendrier de détention indisponible | account=%s symbol=%s', account_id, symbol)
                break
    column = result.columns.get_loc('qty')+1 if 'qty' in result else len(result.columns)
    result.insert(column, 'holding_sessions', ages)
    result.insert(column+1, 'exit_due_at', exits)
    return result
