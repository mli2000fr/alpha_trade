"""Read-only common-period account and SPY comparison, including Nov17 session."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone,date
from decimal import Decimal
import json
import logging
import os
from pathlib import Path
from unittest.mock import patch

from scripts.operations import audit_alpaca_last10_sessions_20261205 as prior
from common.verified_http import verified_session
from service._http_retry import request_with_retry,RetryPolicy
from service.alpaca.clientAlpaca import _build_headers

START=date(2026,11,17)


def client_for(account):
    return prior.transport.AlpacaTradingClient(broker_mode=account.mode,
        account_id=account.account_id,session=verified_session())


def audit(account,before,last,window):
    client=client_for(account)
    previous=prior.closing_value(client,before)
    opening=datetime.fromisoformat(START.isoformat()+'T09:30:00').replace(tzinfo=prior.NY)
    history=client._request('GET','/v2/account/portfolio/history',params=dict(
        start=(opening-timedelta(minutes=1)).isoformat(),end=(opening+timedelta(minutes=1)).isoformat(),
        timeframe='1Min',intraday_reporting='market_hours',pnl_reset='no_reset',cashflow_types='ALL'))
    if len(history.get('timestamp',[]))!=len(history.get('equity',[])):raise ValueError('Malformed opening history')
    points=[dict(utc=datetime.fromtimestamp(t,timezone.utc).isoformat(),equity=e)
        for t,e in zip(history['timestamp'],history['equity']) if e is not None
        and datetime.fromtimestamp(t,timezone.utc)==opening]
    if len(points)!=1 or Decimal(str(points[0]['equity']))<=0:raise ValueError('Exact pre-entry opening account value unavailable')
    ending=prior.closing_value(client,last)
    params=dict(after=opening.isoformat(),until=prior.closes_at(last).isoformat(),direction='asc',page_size='100')
    activities=[];seen=set()
    for _ in range(200):
        page=client._request('GET','/v2/account/activities',params=dict(params))
        if not isinstance(page,list):raise ValueError('Bad activities response')
        for row in page:
            if not row.get('id') or row['id'] in seen:raise ValueError('Missing or duplicated activity identity')
            seen.add(row['id']);activities.append(row)
        if len(page)<100:break
        params['page_token']=page[-1]['id']
    else:raise ValueError('Incomplete activities pagination')
    allowed={'FEE','DIV','DIVNRA','DIVFEE','INT','INTNRA','INTTW','PTC','PTR','CFEE','CGD'}
    nontrade=[];before_start=[]
    for row in activities:
        if row.get('activity_type')=='FILL':continue
        selected={k:row.get(k) for k in ['activity_type','date','transaction_time','net_amount','symbol']}
        day=date.fromisoformat(str(row.get('date') or row.get('transaction_time'))[:10])
        # Alpaca can include date-only journals from the prior date despite
        # an exact after timestamp. The Nov17 opening already contains them.
        if day<START:before_start.append(selected);continue
        if day>date.fromisoformat(last['date']):raise ValueError('Future nontrade activity')
        nontrade.append(selected)
    ambiguous=[r for r in nontrade if r['activity_type'] not in allowed]
    if ambiguous:raise ValueError('In-period external flows require adjusted return: '+str(ambiguous))
    first=Decimal(str(points[0]['equity']));final=Decimal(str(ending['selected']['equity']))
    return dict(account_id=account.account_id,broker_mode=account.mode,
        initial_equity_usd=str(first),final_equity_usd=str(final),pnl_usd=str(final-first),
        return_pct=str(100*(final/first-1)),external_flows=0,activity_count=len(activities),
        sessions=[s['date'] for s in window],starting_open=points[0],opening_history=history,
        previous_close=previous,ending_close=ending,checked_nontrade_activities=nontrade,
        prior_dated_journals_already_before_start=before_start)


def main():
    os.environ.pop('SSLKEYLOGFILE',None)
    logging.basicConfig(level=logging.ERROR);prior.transport._MAX_RETRIES=1
    now=datetime.now(timezone.utc);registry=prior.AccountRegistry.get()
    accounts=[registry.resolve(k) for k in ['default','test1','test2']]
    cal=client_for(accounts[0])._request('GET','/v2/calendar',params=dict(
        start=(START-timedelta(days=10)).isoformat(),end=now.astimezone(prior.NY).date().isoformat()))
    complete=sorted((s for s in cal if prior.closes_at(s)<=now),key=lambda s:s['date'])
    before=[s for s in complete if date.fromisoformat(s['date'])<START][-1]
    window=[s for s in complete if date.fromisoformat(s['date'])>=START]
    if not window or window[0]['date']!=START.isoformat():raise ValueError('Missing starting trading session')
    last=window[-1]
    with ThreadPoolExecutor(max_workers=3) as pool:
        reports=list(pool.map(lambda a:audit(a,before,last,window),accounts))
    with verified_session() as http:
        payload=request_with_retry(http,'GET','https://data.alpaca.markets/v2/stocks/bars',
            headers=_build_headers('default'),params=dict(symbols='SPY',timeframe='1Day',feed='sip',
                adjustment='raw',asof='-',sort='asc',limit=1000,
                start=before['date']+'T00:00:00-05:00',
                end=min(prior.closes_at(last)+timedelta(minutes=30),now-timedelta(minutes=20)).isoformat()),
            policy=RetryPolicy(max_attempts=3,timeout_seconds=30)).json()
    if payload.get('next_page_token'):raise ValueError('Incomplete SPY page')
    bars=payload.get('bars',{}).get('SPY',[])
    by_day={datetime.fromisoformat(x['t'].replace('Z','+00:00')).astimezone(prior.NY).date().isoformat():x for x in bars}
    required=[before['date'],*[s['date'] for s in window]]
    if len(by_day)!=len(bars) or set(required)!=set(by_day):raise ValueError('Missing/duplicated SPY dates')
    opening=float(by_day[START.isoformat()]['o']);ending=float(by_day[last['date']]['c'])
    if min(opening,ending)<=0:raise ValueError('Invalid SPY closes')
    benchmark=dict(symbol='SPY',feed='sip',start_open_date=START.isoformat(),end_close_date=last['date'],
        initial_price=opening,final_price=ending,return_pct=100*(ending/opening-1),
        comparison_capital=4000.,equivalent_final_capital=4000.*ending/opening,
        return_since_start_date_close_pct=100*(ending/float(by_day[START.isoformat()]['c'])-1),
        definition='SIP raw Nov17 OPEN to last completed CLOSE price return; no dividends or benchmark trading costs',raw_bars=payload)
    folder=Path('artifacts/operations/alpaca_since_20261117')/now.strftime('%Y%m%dT%H%M%SZ')
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(status='QUALIFIED_READ_ONLY',observed_at_utc=now.isoformat(),
        observed_at_paris=now.astimezone(__import__('zoneinfo').ZoneInfo('Europe/Paris')).isoformat(),
        start=START.isoformat(),baseline_session=before,final_session=last,session_count=len(window),
        accounts=reports,benchmark=benchmark,broker_mutations=0,SQL_writes=0,
        definition='Common-period equity from exact Nov17 09:30 opening snapshot to latest completed regular close; realized/unrealized PnL and charged fees/income included. Complete activity pagination, external flows must be zero.')
    (folder/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    for r in reports:print(json.dumps({k:r[k] for k in ['account_id','initial_equity_usd','final_equity_usd','pnl_usd','return_pct','external_flows']},ensure_ascii=False))
    print(json.dumps({k:v for k,v in benchmark.items() if k!='raw_bars'}))
    print('PERIOD',START.isoformat(),last['date'],'SESSIONS',len(window))
    print('REPORT',folder/'report.json')


if __name__=='__main__':main()
