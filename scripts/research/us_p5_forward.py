"""Forward-only P5 experiment. Files under control/ cannot enter the forward ledger."""
import argparse
from datetime import datetime, date, UTC, timedelta
import json
import logging
import os
from pathlib import Path

import pandas as pd

from common.market_calendar import get_market_calendar
from scripts.research import us_p5_inputs as inputs
from scripts.research.us_p4_observe import START, END, ROOT, save
from scripts.research.us_p5_book import Book, PROFILES, FEE

OUT = ROOT/'artifacts/research/us_p5_forward/20261213-v1'


def freeze(path, payload):
    """Exclusive publication, including under concurrent manual startup."""
    tmp = path.with_suffix(f'.{os.getpid()}.part')
    try:
        tmp.write_text(json.dumps(payload,allow_nan=False,ensure_ascii=False),encoding='utf-8')
        os.link(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)
    return json.loads(path.read_bytes())


def plan(root, check):
    spec = dict(start=str(START),end=str(END),control=check,capital=4000,pilot=100000,
                profiles=PROFILES,fee=FEE,sl=.05,open_exit=11,entry_delay=0,
                batch='model-factory-20261118172104-2f6a31',ev=inputs.EV_HASH,history=inputs.SEED_HASH,
                feed='sip',timeframe='5Min',spy='price only',primary='P1-A vs T3',
                code={p.name:inputs.sha(p) for p in [Path(__file__),Path(inputs.__file__),
                     Path(__file__).with_name('us_p5_book.py'),Path(__file__).with_name('us_p4_observe.py')]})
    path = root/'protocol.json'
    if not path.exists():
        freeze(path,spec)
    if json.loads(path.read_bytes())!=json.loads(json.dumps(spec)):
        raise ValueError('Protocole P5 modifié, vérifier avant toute reprise')


def prep(root, prev, session, pilot, history, first_day, check):
    path = root/f'{session.session_date}.signal.json'
    if path.exists():
        rec = json.loads(path.read_bytes())
        if (rec['day']!=str(session.session_date) or rec['control']!=check or
                (rec['status']=='FROZEN' and not check
                 and datetime.fromisoformat(rec['at'])>=session.open_at_utc)):
            raise ValueError('Gel de la décision invalide')
        return rec
    now = datetime.now(UTC)
    if now<prev.close_at_utc:
        return None
    data = None
    if check or now<session.open_at_utc:
        data = inputs.prepare(prev,session,pilot,history,first_day)
    now = datetime.now(UTC)
    if not check and now>=session.open_at_utc:
        data = dict(status='NO_PREOPEN_SNAPSHOT',ranking=[],features={})
    elif data is None:
        return None
    else:
        data['status'] = 'FROZEN' if data['ranking'] else 'EMPTY_SELECTION'
    return freeze(path,dict(day=str(session.session_date),control=check,at=now.isoformat(),**data))


def settle(root, session, day_index, decision, pilot, books, history):
    day = session.session_date
    path = root/f'{day}.sip.json'
    held = set().union(*(b.held for b in [pilot,*books]))
    symbols = held | set(decision['ranking']) | {'SPY'}
    fingerprint = inputs.sha(root/f'{day}.signal.json')
    if not path.exists():
        feed = inputs.fetch(session,symbols)
        inputs.quote_grid(session,feed,held)
        freeze(path,dict(signal=fingerprint,observed=datetime.now(UTC).isoformat(),**feed))
    payload = json.loads(path.read_bytes())
    if payload['signal']!=fingerprint or set(payload['bars'])!=symbols:
        raise ValueError('Sélection ou ensemble de prix différent')
    n,tape,missing = inputs.quote_grid(session,payload,held)
    prices = {s:float(x[0,0]) for s,x in tape.items()}
    div = []
    for kind,event in payload['events']:
        s = event.get('symbol')
        if s not in held:
            continue
        if kind!='cash_dividends' or event.get('foreign') or not event.get('payable_date'):
            raise ValueError(f'Opération à qualifier avant clôture {day} {s} {kind}')
        div.append((s,float(event['rate']),date.fromisoformat(event['payable_date'])))
    for book in [pilot,*books]:
        for s,lot in book.held.items():
            if abs(prices[s]/lot['last']-1)>.45:
                raise ValueError(f'Discontinuité à vérifier {day} {s}')
    args = (day,day_index,prices,tape,n,div)
    bought = pilot.settle(*args,dict.fromkeys(decision['ranking'],.2))
    for book in books:
        guide = {s:w*decision['features'][s]['coeff'][book.name] for s,w in bought.items()}
        book.settle(*args,guide)
    for book in [pilot,*books]:
        for s,lot in book.held.items():
            lot['last'] = float(tape[s][-1,2])
    history.extend((day,decision['features'][s]['raw']) for s in bought)
    return dict(day=str(day),status=decision['status'],candidates=len(decision['ranking']),
                run=(decision.get('source') or {}).get('run_id'),pilot_buys=list(bought),
                pilot_held=list(pilot.held),missing_bars=missing,missing_open=sorted(symbols-set(tape)),
                spy_open=prices['SPY'],spy_close=float(tape['SPY'][-1,2]),
                signal_hash=fingerprint,sip_hash=inputs.sha(path))


def csv(root, name, rows):
    tmp = root/f'{name}-{os.getpid()}.tmp'
    pd.DataFrame(rows).to_csv(tmp,index=False)
    tmp.replace(root/f'{name}.csv')


def run(check=False):
    first,last = (date(2026,12,9),date(2026,12,10)) if check else (START,END)
    root = OUT/('control' if check else 'forward')
    root.mkdir(exist_ok=True,parents=True)
    logging.basicConfig(filename=root/'run.log',level=logging.INFO,encoding='utf-8',
                        format='%(asctime)s %(levelname)s %(message)s')
    plan(root,check)
    clock = get_market_calendar('US_EQ',allow_us_weekday_fallback=False)
    sessions = [s for s in clock.sessions(first-timedelta(days=415),last) if s.is_open]
    pilot = Book('pilot')
    books = [Book(name) for name in PROFILES]
    history = inputs.bootstrap()
    details, daily = [], []
    status = 'FINISHED'
    current = None
    try:
        for i,s in enumerate(sessions):
            if s.session_date<first:
                continue
            current = str(s.session_date)
            d = prep(root,sessions[i-1],s,pilot,history,sessions[i-252].session_date,check)
            if d is None:
                status = 'WAITING_FOR_SELECTION'
                break
            if datetime.now(UTC)<s.close_at_utc+timedelta(minutes=30):
                status = 'WAITING_FOR_CLOSE'
                break
            info = settle(root,s,len(details),d,pilot,books,history)
            details.append(info)
            for b in books:
                daily.append(dict(day=current,**b.summary()))
        if details:
            csv(root,'daily',daily)
            orders = [dict(profile=b.name,**x) for b in [pilot,*books] for x in b.orders]
            if orders:
                csv(root,'orders',orders)
            csv(root,'sessions',details)
        summary = dict(status=status,control=check,through=details[-1]['day'] if details else None,
                       focus=current,updated=datetime.now(UTC).isoformat(),sessions=len(details),
                       missed=sum(d['status']=='NO_PREOPEN_SNAPSHOT' for d in details),
                       empty=sum(d['status']=='EMPTY_SELECTION' for d in details),
                       incomplete=sum(bool(d['missing_bars']) for d in details),
                       spy_price_pct=(100*(details[-1]['spy_close']/details[0]['spy_open']-1) if details else None),
                       accounts=[b.summary() for b in books] if details else [],
                       positions={b.name:b.held for b in books})
        save(root/'summary.json',summary)
        logging.info('Suivi P5 %s, %d séances valorisées',status,len(details))
        print(json.dumps({k:v for k,v in summary.items() if k!='positions'}))
    except Exception as exc:
        logging.exception('P5 interrompu %s',current)
        save(root/'summary.json',dict(status='BLOCKED',day=current,reason=type(exc).__name__,control=check,
                                     updated=datetime.now(UTC).isoformat()))
        raise


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true',help='Deux journées historiques hors validation')
    run(parser.parse_args().check)

