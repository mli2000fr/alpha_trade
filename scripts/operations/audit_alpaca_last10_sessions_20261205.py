"""Read-only close-to-close account performance over ten completed US sessions."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time, timedelta, timezone
from decimal import Decimal
import json
import logging
import os
from pathlib import Path
from zoneinfo import ZoneInfo

os.environ.pop('SSLKEYLOGFILE', None)

import requests
from service.alpaca.accounts import AccountRegistry
import service.alpaca.trading_client as transport

NOW = datetime.now(timezone.utc)
NY = ZoneInfo('America/New_York')
CERTS = Path('artifacts/operations/alpaca_first_buys_nov2026/windows_and_certifi_ca.pem')


def client_for(account):
    session = requests.Session(); session.verify = str(CERTS.resolve())
    return transport.AlpacaTradingClient(broker_mode=account.mode, account_id=account.account_id, session=session)


def closes_at(session):
    return datetime.combine(datetime.fromisoformat(session['date']).date(), time.fromisoformat(session['close']), tzinfo=NY)


def closing_value(client, session):
    closing = closes_at(session)
    h = client._request('GET', '/v2/account/portfolio/history', params=dict(
        start=(closing-timedelta(minutes=5)).isoformat(), end=(closing+timedelta(minutes=1)).isoformat(),
        timeframe='1Min', intraday_reporting='market_hours', pnl_reset='no_reset', cashflow_types='ALL'))
    if not isinstance(h, dict) or len(h.get('timestamp', [])) != len(h.get('equity', [])):
        raise ValueError('Malformed account history')
    rows = [dict(utc=datetime.fromtimestamp(ts, timezone.utc).isoformat(), equity=e)
            for ts, e in zip(h['timestamp'], h['equity']) if e is not None
            and closing-timedelta(minutes=1) <= datetime.fromtimestamp(ts, timezone.utc) <= closing]
    if not rows:
        raise ValueError('No close-time account valuation for '+session['date'])
    selected = max(rows, key=lambda x: x['utc'])
    if Decimal(str(selected['equity'])) <= 0:
        raise ValueError('Nonpositive account value')
    return dict(session=session, session_close=closing.isoformat(), selected=selected, raw_history=h)


def audit(account, previous, last, window):
    client = client_for(account)
    opening = closing_value(client, previous)
    ending = closing_value(client, last)
    params = dict(after=closes_at(previous).isoformat(), until=closes_at(last).isoformat(),
                  direction='asc', page_size='100')
    activities, seen = [], set()
    for _ in range(200):
        page = client._request('GET', '/v2/account/activities', params=dict(params))
        if not isinstance(page, list):
            raise ValueError('Bad activities response')
        for r in page:
            if not r.get('id') or r['id'] in seen:
                raise ValueError('Missing/duplicated activity')
            seen.add(r['id']); activities.append(r)
        if len(page) < 100:
            break
        params['page_token'] = page[-1]['id']
    else:
        raise ValueError('Activities truncated')
    income_or_cost = {'FEE', 'DIV', 'DIVNRA', 'DIVFEE', 'INT', 'INTNRA', 'INTTW', 'PTC', 'PTR', 'CFEE', 'CGD'}
    nontrade = [{k: r.get(k) for k in ['activity_type', 'date', 'net_amount', 'symbol']}
                for r in activities if r['activity_type'] != 'FILL']
    ambiguous = [r for r in nontrade if r['activity_type'] not in income_or_cost]
    if ambiguous:
        raise ValueError('External/ambiguous movements need return adjustment: '+str(ambiguous))
    initial = Decimal(str(opening['selected']['equity']))
    final = Decimal(str(ending['selected']['equity']))
    return dict(account_id=account.account_id, broker_mode=account.mode,
        initial_equity_usd=str(initial), final_equity_usd=str(final), pnl_usd=str(final-initial),
        return_pct=str(100*(final/initial-1)), sessions=[s['date'] for s in window],
        starting_close=opening, ending_close=ending, external_flows=0,
        checked_nontrade_activities=nontrade, activity_count=len(activities))


def main():
    logging.basicConfig(level=logging.ERROR); transport._MAX_RETRIES = 1
    registry = AccountRegistry.get(); accounts = [registry.resolve(k) for k in ['default', 'test1', 'test2']]
    cal = client_for(accounts[0])._request('GET', '/v2/calendar', params=dict(
        start=(NOW.astimezone(NY).date()-timedelta(days=45)).isoformat(), end=NOW.astimezone(NY).date().isoformat()))
    completed = sorted((s for s in cal if closes_at(s) <= NOW), key=lambda s: s['date'])
    if len(completed) < 11:
        raise ValueError('Insufficient completed calendar sessions')
    window, previous, last = completed[-10:], completed[-11], completed[-1]
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda a: audit(a, previous, last, window), accounts))
    report = dict(status='QUALIFIED_READ_ONLY', observed_at=NOW.isoformat(), sessions=window,
        baseline_session=previous, session_count=10, accounts=results, broker_mutations=0, SQL_writes=0,
        definition='Close-to-close equity return; latest market-hours 1-minute valuation at each close boundary; fees/income and realized/unrealized PnL included; no external flows in period.')
    folder = Path('artifacts/operations/alpaca_last10_sessions')/NOW.strftime('%Y%m%dT%H%M%SZ')
    folder.mkdir(parents=True, exist_ok=False)
    (folder/'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    for r in results:
        print(json.dumps({k:r[k] for k in ['account_id', 'initial_equity_usd', 'final_equity_usd', 'pnl_usd', 'return_pct', 'sessions', 'external_flows']}, ensure_ascii=False))
        print('BOUNDARIES',r['starting_close']['selected'],r['ending_close']['selected'])
    print('REPORT', str(folder/'report.json'))


if __name__ == '__main__':
    main()
