"""Read-only broker FILL audit: first actual November-or-later buy per account."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import logging
import os
from pathlib import Path
import ssl
from zoneinfo import ZoneInfo

os.environ.pop('SSLKEYLOGFILE', None)

from service.alpaca.accounts import AccountRegistry
from service.alpaca.trading_client import AlpacaTradingClient
import service.alpaca.trading_client as transport
import certifi
import requests


def stamp(value):
    result = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('Broker fill timestamp has no timezone')
    return result.astimezone(timezone.utc)


START = datetime(2026, 11, 1, tzinfo=ZoneInfo('America/New_York')).astimezone(timezone.utc)
END = datetime.now(timezone.utc)
CA_BUNDLE = Path('artifacts/operations/alpaca_first_buys_nov2026/windows_and_certifi_ca.pem')


def audit(account):
    session = requests.Session()
    session.verify = str(CA_BUNDLE.resolve())
    client = AlpacaTradingClient(broker_mode=account.mode, account_id=account.account_id, session=session)
    params = dict(activity_types='FILL', direction='asc', page_size='100',
                  after=START.isoformat(), until=END.isoformat())
    rows, seen, pages = [], set(), 0
    for _ in range(200):
        page = client._request('GET', '/v2/account/activities', params=dict(params))
        pages += 1
        if not isinstance(page, list):
            raise ValueError('Invalid activities response')
        for row in page:
            if not row.get('id') or row['id'] in seen:
                raise ValueError('Missing or duplicated activity identity')
            seen.add(row['id'])
            if row.get('activity_type') != 'FILL':
                raise ValueError('Unexpected non-FILL activity')
            when = stamp(row['transaction_time'])
            if START <= when <= END and float(row['qty']) > 0:
                rows.append(row)
        if len(page) < 100:
            break
        params['page_token'] = page[-1]['id']
    else:
        raise ValueError('Activities pagination truncated')
    buys = sorted((r for r in rows if str(r.get('side')).lower() == 'buy'),
                  key=lambda r: stamp(r['transaction_time']))
    first = buys[0] if buys else None
    result = dict(account_id=account.account_id, broker_mode=account.mode, status='OK',
                  pages=pages, fill_activities=len(rows), buy_fill_activities=len(buys), first_buy=None)
    if first:
        when = stamp(first['transaction_time'])
        result['first_buy'] = dict(symbol=first['symbol'], quantity=first['qty'], price=first['price'],
            utc=when.isoformat(), paris=when.astimezone(ZoneInfo('Europe/Paris')).isoformat(),
            new_york=when.astimezone(ZoneInfo('America/New_York')).isoformat())
        first_date = when.astimezone(ZoneInfo('America/New_York')).date()
        same_day = [r for r in buys if stamp(r['transaction_time']).astimezone(ZoneInfo('America/New_York')).date() == first_date]
        result['first_session_buys'] = [dict(symbol=r['symbol'], quantity=r['qty'], price=r['price'],
            transaction_time=r['transaction_time']) for r in same_day]
    return result


def main():
    logging.basicConfig(level=logging.ERROR)
    # Use roots already trusted for server authentication by Windows, in
    # addition to certifi. Never disable verification or trust a peer-supplied CA.
    context = ssl.create_default_context()
    roots = ''.join(ssl.DER_cert_to_PEM_cert(der) for der in context.get_ca_certs(binary_form=True))
    CA_BUNDLE.parent.mkdir(parents=True, exist_ok=True)
    CA_BUNDLE.write_text(Path(certifi.where()).read_text(encoding='ascii')+'\n'+roots, encoding='ascii')
    transport._MAX_RETRIES = 1  # Read-only audit: fail promptly if access remains unavailable.
    registry = AccountRegistry.get()
    accounts = [registry.resolve(name) for name in ['default', 'test1', 'test2']]
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(audit, accounts))
    report = dict(status='COMPLETED_READ_ONLY', since=START.isoformat(), until=END.isoformat(),
                  source='Alpaca Trading /v2/account/activities, FILL, complete ascending pagination',
                  accounts=results, broker_mutations=0, SQL_writes=0)
    folder = Path('artifacts/operations/alpaca_first_buys_nov2026')/END.strftime('%Y%m%dT%H%M%SZ')
    folder.mkdir(parents=True, exist_ok=False)
    (folder/'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print('REPORT', str(folder/'report.json'))


if __name__ == '__main__':
    main()
