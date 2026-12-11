"""Read-only, common-period Alpaca equity and SPY percentage curves.

Account values are exact regular-session opening/closing observations. Never
substitute live marks, extended-hours daily values or filled missing points.
External/ambiguous flows suppress that account rather than fabricate a return.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, time, timedelta
import hashlib
import math
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

from common.verified_http import verified_session
from service._http_retry import request_with_retry, RetryPolicy
from service.alpaca.accounts import AccountRegistry
from service.alpaca.daily_history import fetch_daily_history
from service.alpaca.trading_client import PAPER_BASE, LIVE_BASE

NY = ZoneInfo('America/New_York')
DEFAULT_START = date(2026, 11, 17)
READ_PATHS = frozenset({'/v2/calendar', '/v2/account/portfolio/history', '/v2/account/activities'})
INCOME_OR_COST = frozenset({'FEE', 'DIV', 'DIVNRA', 'DIVFEE', 'INT', 'INTNRA', 'INTTW', 'PTC', 'PTR', 'CFEE', 'CGD'})


class PerformanceUnavailable(ValueError):
    pass


def _scope(account_id: str) -> str:
    account = AccountRegistry.get().resolve(account_id)
    # Distinguish replaced accounts/modes without putting credentials in keys.
    return account.mode + ':' + hashlib.sha256(account.api_key.encode()).hexdigest()[:20]


def _broker_get(account_id: str, path: str, params: dict):
    if path not in READ_PATHS:
        raise ValueError('Endpoint non autorisé pour la comparaison en lecture seule')
    account = AccountRegistry.get().resolve(account_id)
    base = PAPER_BASE if account.mode == 'paper' else LIVE_BASE
    with verified_session() as http:
        response = request_with_retry(http, 'GET', base + path, params=params,
            headers={'APCA-API-KEY-ID': account.api_key, 'APCA-API-SECRET-KEY': account.secret_key},
            policy=RetryPolicy(max_attempts=2, timeout_seconds=15))
        return response.json()


def session_stamp(session: dict, field: str) -> datetime:
    return datetime.combine(date.fromisoformat(session['date']), time.fromisoformat(session[field]), tzinfo=NY)


@st.cache_data(ttl=3600, show_spinner=False, max_entries=64)
def _calendar(account_id: str, scope: str, start: date, end: date) -> list[dict]:
    rows = _broker_get(account_id, '/v2/calendar', {'start': start.isoformat(), 'end': end.isoformat()})
    if not isinstance(rows, list) or len({r['date'] for r in rows}) != len(rows):
        raise PerformanceUnavailable('Calendrier US absent ou ambigu.')
    return sorted(rows, key=lambda r: r['date'])


def exact_equity(payload: dict, stamp: datetime) -> float:
    stamps, values = payload.get('timestamp'), payload.get('equity')
    if not isinstance(stamps, list) or not isinstance(values, list) or len(stamps) != len(values):
        raise PerformanceUnavailable('Historique de valorisation incomplet.')
    if len(set(stamps)) != len(stamps):
        raise PerformanceUnavailable('Horodatages de valorisation dupliqués.')
    matches = [v for t, v in zip(stamps, values) if t == stamp.timestamp()]
    if len(matches) != 1 or matches[0] is None or not math.isfinite(float(matches[0])):
        raise PerformanceUnavailable('Valorisation exacte indisponible le ' + stamp.astimezone(NY).strftime('%d/%m/%Y à %H:%M') + '.')
    return float(matches[0])


@st.cache_data(ttl=3600, show_spinner=False, max_entries=4000)
def _equity_point(account_id: str, scope: str, stamp: datetime) -> float:
    payload = _broker_get(account_id, '/v2/account/portfolio/history', dict(
        start=(stamp - timedelta(minutes=1)).isoformat(), end=(stamp + timedelta(minutes=1)).isoformat(),
        timeframe='1Min', intraday_reporting='market_hours', pnl_reset='no_reset', cashflow_types='ALL'))
    if not isinstance(payload, dict):
        raise PerformanceUnavailable('Historique broker indisponible.')
    return exact_equity(payload, stamp)


def check_flows(rows: list[dict], start: datetime, end: datetime) -> None:
    for row in rows:
        kind = row.get('activity_type')
        if kind == 'FILL':
            continue
        raw = row.get('transaction_time')
        if raw:
            when = datetime.fromisoformat(str(raw).replace('Z', '+00:00'))
            if when.tzinfo is None:
                raise PerformanceUnavailable('Mouvement de compte sans fuseau horaire.')
            if not start <= when <= end:
                continue
        else:
            try:
                day = date.fromisoformat(str(row['date'])[:10])
            except (KeyError, ValueError):
                raise PerformanceUnavailable('Mouvement de compte non daté.') from None
            # Date-only prior-day journals can be returned despite "after".
            if not start.astimezone(NY).date() <= day <= end.astimezone(NY).date():
                continue
        if kind not in INCOME_OR_COST:
            raise PerformanceUnavailable('Apport, retrait ou mouvement non qualifié sur la période : courbe non affichée pour éviter un faux rendement.')


@st.cache_data(ttl=300, show_spinner=False, max_entries=100)
def _qualified_flows(account_id: str, scope: str, start: datetime, end: datetime) -> None:
    params = dict(after=start.isoformat(), until=end.isoformat(), direction='asc', page_size='100')
    rows, seen = [], set()
    for _ in range(200):
        page = _broker_get(account_id, '/v2/account/activities', params.copy())
        if not isinstance(page, list):
            raise PerformanceUnavailable('Historique des mouvements indisponible.')
        for row in page:
            if not row.get('id') or row['id'] in seen:
                raise PerformanceUnavailable('Historique des mouvements dupliqué ou incomplet.')
            seen.add(row['id']); rows.append(row)
        if len(page) < 100:
            check_flows(rows, start, end)
            return
        params['page_token'] = page[-1]['id']
    raise PerformanceUnavailable('Historique des mouvements tronqué.')


def percentage_series(points: list[tuple[datetime, float]]) -> pd.Series:
    series = pd.Series({pd.Timestamp(t): float(v) for t, v in points}, dtype=float).sort_index()
    if len(series) != len(points) or series.empty or series.iloc[0] <= 0 or not series.map(math.isfinite).all():
        raise PerformanceUnavailable('Capital de départ absent, nul ou historique ambigu.')
    return 100 * (series / series.iloc[0] - 1)


def _account_curve(account_id: str, scope: str, sessions: list[dict]) -> pd.Series:
    opening = session_stamp(sessions[0], 'open')
    closing = session_stamp(sessions[-1], 'close')
    _qualified_flows(account_id, scope, opening, closing)
    points = [(opening, _equity_point(account_id, scope, opening))]
    points.extend((stamp, _equity_point(account_id, scope, stamp))
        for stamp in (session_stamp(s, 'close') for s in sessions))
    return percentage_series(points)


@st.cache_data(ttl=300, show_spinner=False, max_entries=100)
def _spy_curve(account_id: str, scope: str, sessions: tuple[tuple[str, str, str], ...]) -> pd.Series:
    records = [dict(date=d, open=o, close=c) for d, o, c in sessions]
    bars = fetch_daily_history('SPY', start=records[0]['date'], end=records[-1]['date'], account_id=account_id)
    by_day = {}
    for row in bars:
        stamp = datetime.fromisoformat(str(row['t']).replace('Z', '+00:00'))
        if stamp.tzinfo is None:
            raise PerformanceUnavailable('Cours SPY sans fuseau horaire.')
        day = stamp.astimezone(NY).date().isoformat()
        if day in by_day:
            raise PerformanceUnavailable('Cours SPY dupliqués.')
        by_day[day] = row
    if set(by_day) != {s['date'] for s in records}:
        raise PerformanceUnavailable('Clôtures SPY SIP manquantes : aucune valeur substituée.')
    opening_price = float(by_day[records[0]['date']]['o'])
    points = [(session_stamp(records[0], 'open'), opening_price)]
    points.extend((session_stamp(s, 'close'), float(by_day[s['date']]['c'])) for s in records)
    if any(v <= 0 for _, v in points):
        raise PerformanceUnavailable('Cours SPY invalide.')
    return percentage_series(points)


def _message(exc: Exception) -> str:
    if isinstance(exc, PerformanceUnavailable):
        return str(exc)
    return 'Lecture Alpaca indisponible (' + type(exc).__name__ + '). Réessayez avec « Actualiser les courbes ».'


def collect_comparison(account_ids: tuple[str, ...], start: date, *, now: datetime | None = None) -> dict:
    now = now or datetime.now(UTC)
    if now.tzinfo is None:
        raise ValueError('Date courante avec fuseau requise')
    if not account_ids or len(set(account_ids)) != len(account_ids):
        raise ValueError('Comptes uniques requis')
    if start > now.astimezone(NY).date():
        return dict(curves=pd.DataFrame(), errors={}, session_count=0, start=None, end=None)
    scopes = {a: _scope(a) for a in account_ids}
    sessions = [s for s in _calendar(account_ids[0], scopes[account_ids[0]], start, now.astimezone(NY).date())
        if date.fromisoformat(s['date']) >= start and session_stamp(s, 'close') <= now]
    if not sessions:
        return dict(curves=pd.DataFrame(), errors={}, session_count=0, start=None, end=None)
    curves, errors = {}, {}
    def account_result(a):
        try:
            return a, _account_curve(a, scopes[a], sessions), None
        except Exception as exc:
            return a, None, _message(exc)
    with ThreadPoolExecutor(max_workers=min(3, len(account_ids))) as pool:
        for account, curve, error in pool.map(account_result, account_ids):
            if error: errors[account] = error
            else: curves[account] = curve
    try:
        curves['SPY'] = _spy_curve(account_ids[0], scopes[account_ids[0]],
            tuple((s['date'], s['open'], s['close']) for s in sessions))
    except Exception as exc:
        errors['SPY'] = _message(exc)
    frame = pd.DataFrame(curves).sort_index()
    if not frame.empty and frame.isna().any().any():
        raise PerformanceUnavailable('Les périodes des courbes ne correspondent pas.')
    return dict(curves=frame, errors=errors, session_count=len(sessions),
        start=sessions[0]['date'], end=sessions[-1]['date'])


@st.cache_data(ttl=60, show_spinner=False, max_entries=64)
def _comparison(account_ids: tuple[str, ...], scopes: tuple[str, ...], start: date) -> dict:
    return collect_comparison(account_ids, start)


def load_comparison(account_ids: tuple[str, ...], start: date) -> dict:
    return _comparison(account_ids, tuple(_scope(a) for a in account_ids), start)


def clear_comparison_cache() -> None:
    for cached in [_calendar, _equity_point, _qualified_flows, _spy_curve, _comparison]:
        cached.clear()
