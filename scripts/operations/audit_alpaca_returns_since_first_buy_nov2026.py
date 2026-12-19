"""Read-only equity/activities audit from the first executed November buy."""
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

PREVIOUS = Path('artifacts/operations/alpaca_first_buys_nov2026/20261204T222642Z/report.json')
CERTS = Path('artifacts/operations/alpaca_first_buys_nov2026/windows_and_certifi_ca.pem')
NOW = datetime.now(timezone.utc)
NY = ZoneInfo('America/New_York')


def dt(value):
    value = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    if value.tzinfo is None:
        raise ValueError('Timezone missing')
    return value.astimezone(timezone.utc)


def audit(item):
    account = AccountRegistry.get().resolve(item['account_id'])
    session = requests.Session(); session.verify = str(CERTS.resolve())
    client = transport.AlpacaTradingClient(broker_mode=account.mode, account_id=account.account_id, session=session)
    first = dt(item['first_buy']['utc']); day = first.astimezone(NY).date()
    start = datetime(2026, 11, 1, tzinfo=NY)
    history = client._request('GET', '/v2/account/portfolio/history', params=dict(
        start=start.isoformat(), end=NOW.isoformat(), timeframe='1D', cashflow_types='ALL'))
    opening = datetime.combine(day, time(9, 30), tzinfo=NY)
    initial = client._request('GET', '/v2/account/portfolio/history', params=dict(
        start=opening.isoformat(), end=(opening+timedelta(minutes=5)).isoformat(),
        timeframe='1Min', intraday_reporting='market_hours', pnl_reset='no_reset', cashflow_types='ALL'))
    params = dict(after=start.isoformat(), until=NOW.isoformat(), direction='asc', page_size='100')
    activities, seen = [], set()
    for _ in range(200):
        page = client._request('GET', '/v2/account/activities', params=dict(params))
        if not isinstance(page, list):
            raise ValueError('Bad activities response')
        for row in page:
            if not row.get('id') or row['id'] in seen:
                raise ValueError('Activities identity missing/duplicated')
            seen.add(row['id']); activities.append(row)
        if len(page) < 100:
            break
        params['page_token'] = page[-1]['id']
    else:
        raise ValueError('Activities truncated')
    observed = datetime.now(timezone.utc)
    account_state = client.get_account()
    fields = ['equity', 'cash', 'long_market_value', 'short_market_value', 'portfolio_value',
              'last_equity', 'currency', 'accrued_fees']
    snapshot = {k: account_state.get(k) for k in fields}
    points = [dict(utc=datetime.fromtimestamp(ts, timezone.utc).isoformat(), equity=e,
                   pnl=history.get('profit_loss', [None]*len(history['timestamp']))[i])
              for i, (ts, e) in enumerate(zip(history['timestamp'], history['equity']))]
    prior = [p for p in points if dt(p['utc']).astimezone(NY).date() < day and p['equity'] is not None and float(p['equity']) > 0]
    if not prior:
        raise ValueError('No equity snapshot before first buy')
    previous_close = max(prior, key=lambda p: p['utc'])
    base = Decimal(str(previous_close['equity']))
    opening_base = initial.get('base_value')
    checked = opening_base is not None and abs(Decimal(str(opening_base))-base) <= Decimal('.02')
    first_buys = sorted([a for a in activities if a.get('activity_type') == 'FILL' and a.get('side') == 'buy'],
                        key=lambda a: dt(a['transaction_time']))
    if not first_buys or dt(first_buys[0]['transaction_time']) != first:
        raise ValueError('Broker first-buy history changed')
    nontrades = [{k: a.get(k) for k in ['activity_type', 'date', 'transaction_time', 'net_amount', 'symbol', 'qty', 'description']}
                 for a in activities if a.get('activity_type') != 'FILL']
    current = Decimal(str(snapshot['equity']))
    return dict(account_id=account.account_id, mode=account.mode,
        observed_at_paris=observed.astimezone(ZoneInfo('Europe/Paris')).isoformat(),
        first_buy=item['first_buy'], previous_close=previous_close,
        opening_history_base_value=opening_base, opening_base_matches_previous_close=checked,
        raw_equity_difference_usd=float(current-base), raw_equity_change_pct=float(100*(current/base-1)),
        current_account=snapshot, daily_history=history, opening_history=initial,
        nontrade_activities=nontrades, activity_count=len(activities),
        equity_baseline_usd=float(base), current_equity_usd=float(current))


def main():
    logging.basicConfig(level=logging.ERROR)
    transport._MAX_RETRIES = 1
    original = json.loads(PREVIOUS.read_text(encoding='utf-8'))
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(audit, original['accounts']))
    report = dict(status='READ_ONLY_DATA_COLLECTED', observed_until=NOW.isoformat(), accounts=results,
        first_buy_receipt=str(PREVIOUS), broker_mutations=0, SQL_writes=0)
    folder = Path('artifacts/operations/alpaca_returns_since_first_buy_nov2026')/NOW.strftime('%Y%m%dT%H%M%SZ')
    folder.mkdir(parents=True, exist_ok=False)
    (folder/'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    for r in results:
        print(json.dumps({k:v for k,v in r.items() if k not in ['daily_history', 'opening_history']}, ensure_ascii=False, indent=2))
    print('REPORT', str(folder/'report.json'))


if __name__ == '__main__':
    main()
