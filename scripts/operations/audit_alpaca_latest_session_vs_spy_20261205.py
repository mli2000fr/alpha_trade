"""Read-only close-to-close comparison of three accounts and historical SIP SPY."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone
import json
import logging
from pathlib import Path
from unittest.mock import patch

from scripts.operations import audit_alpaca_last10_sessions_20261205 as prior
from common.verified_http import verified_session
from service._http_retry import request_with_retry,RetryPolicy
from service.alpaca.clientAlpaca import _build_headers


def client_for(account):
    return prior.transport.AlpacaTradingClient(broker_mode=account.mode,
          account_id=account.account_id,session=verified_session())


def main():
    logging.basicConfig(level=logging.ERROR)
    now=datetime.now(timezone.utc);registry=prior.AccountRegistry.get()
    accounts=[registry.resolve(k) for k in ['default','test1','test2']]
    cal=client_for(accounts[0])._request('GET','/v2/calendar',params=dict(
          start=(now.astimezone(prior.NY).date()-timedelta(days=14)).isoformat(),
          end=now.astimezone(prior.NY).date().isoformat()))
    complete=sorted((s for s in cal if prior.closes_at(s)<=now),key=lambda s:s['date'])
    before,last=complete[-2:]
    with patch.object(prior,'client_for',client_for),ThreadPoolExecutor(max_workers=3) as pool:
        reports=list(pool.map(lambda a:prior.audit(a,before,last,[last]),accounts))
    with verified_session() as http:
        response=request_with_retry(http,'GET','https://data.alpaca.markets/v2/stocks/bars',
             headers=_build_headers('default'),params=dict(symbols='SPY',timeframe='1Day',feed='sip',
             adjustment='raw',asof='-',sort='asc',limit=100,
             start=before['date']+'T00:00:00-05:00',end=last['date']+'T23:59:59-05:00'),
             policy=RetryPolicy(max_attempts=3,timeout_seconds=30))
        payload=response.json()
    if payload.get('next_page_token'):raise ValueError('Unexpected incomplete SPY page')
    bars=payload.get('bars',{}).get('SPY',[])
    by_day={datetime.fromisoformat(x['t'].replace('Z','+00:00')).astimezone(prior.NY).date().isoformat():x for x in bars}
    if len(by_day)!=len(bars) or not all(d in by_day for d in [before['date'],last['date']]):
        raise ValueError('Missing or duplicated completed SPY dates')
    start=float(by_day[before['date']]['c']);end=float(by_day[last['date']]['c'])
    if min(start,end)<=0:raise ValueError('Invalid SPY closes')
    benchmark=dict(symbol='SPY',feed='sip',previous_session=before['date'],session=last['date'],
                   previous_close=start,close=end,return_pct=100*(end/start-1),raw_bars=payload,
                   definition='Provider SIP daily close-to-close price return; dividends excluded')
    folder=Path('artifacts/operations/alpaca_latest_session_vs_spy')/now.strftime('%Y%m%dT%H%M%SZ')
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(status='QUALIFIED_READ_ONLY',observed_at=now.isoformat(),previous_session=before,
                session=last,accounts=reports,benchmark=benchmark,broker_mutations=0,SQL_writes=0)
    (folder/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    for r in reports:
        print(json.dumps({k:r[k] for k in ['account_id','initial_equity_usd','final_equity_usd','pnl_usd','return_pct','external_flows']}))
    print(json.dumps({k:v for k,v in benchmark.items() if k!='raw_bars'}))
    print('REPORT',folder/'report.json')


if __name__=='__main__':main()
