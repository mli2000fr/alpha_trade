"""Passive comparison of SIP asks on sealed B candidates. Never submits orders."""
import argparse
import hashlib
from http.client import HTTPSConnection
import json
import logging
import math
import os
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
import re
from time import sleep
from urllib.parse import urlencode

import pandas as pd

from common.market_calendar import get_market_calendar
from service.alpaca.clientAlpaca import _build_headers

ROOT = Path(__file__).resolve().parents[2]
SELECTIONS = ROOT / 'artifacts/q051_paper'
OUT = ROOT / 'artifacts/research/us_p4_observe'
START, END = date(2026, 12, 14), date(2027, 3, 11)
LOG = logging.getLogger(__name__)


def save(path, data):
    tmp = path.with_suffix(f'.{os.getpid()}.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    tmp.replace(path)


def candidates(folder, previous, opening):
    """Use only the last valid B selection sealed before the next regular open."""
    found = []
    for path in folder.glob('q051-*/selection.json'):
        seal = path.with_name('seal.json')
        if not seal.is_file():
            continue
        raw = path.read_bytes()
        doc = json.loads(raw)
        if (doc.get('strategy_profile') != 'q051_b_witness_v1'
                or doc.get('trade_date') != str(previous.session_date)
                or doc.get('status') != 'COMPLETED'):
            continue
        parquet = path.with_name('selection.parquet')
        stamp = datetime.fromtimestamp(max(f.stat().st_mtime for f in (path,seal,parquet)), UTC)
        cutoff = datetime.fromisoformat(doc['cutoff'])
        if not previous.close_at_utc <= cutoff <= stamp < opening:
            continue
        if (doc['run_id'] != path.parent.name
                or json.loads(seal.read_bytes()).get('report_sha256') != hashlib.sha256(raw).hexdigest()
                or doc['selection_sha256'] != hashlib.sha256(parquet.read_bytes()).hexdigest()):
            raise ValueError(f'Sélection B non vérifiable {path.parent.name}')
        frame = pd.read_parquet(parquet)
        col = 'selected_before_llm' if 'selected_before_llm' in frame else 'selected'
        selected = frame.loc[frame[col].eq(True)].sort_values('long_rank')
        symbols = selected.symbol.tolist()
        if (len(symbols) > 10 or len(symbols) != len(set(symbols))
                or any(not re.fullmatch(r'[A-Z][A-Z0-9.-]{0,14}', s) for s in symbols)
                or (doc.get('llm_filter') and col != 'selected_before_llm')):
            raise ValueError('Liste de candidats B inattendue')
        found.append(dict(sealed=stamp.isoformat(), run_id=doc['run_id'], model=doc['batch_id'],
                          signal=doc['trade_date'], sha256=doc['selection_sha256'], symbols=symbols))
    return max(found, key=lambda x: (x['sealed'], x['run_id']), default=None)


def first_quote(rows, start):
    """First two-sided displayed market within [t, t+5s). No minimum-price selection."""
    start = pd.Timestamp(start)
    for row in rows:
        try:
            t = pd.Timestamp(row['t'])
            bid, ask = float(row['bp']), float(row['ap'])
            bs, size = int(row['bs']), int(row['as'])
            if (start <= t < start + pd.Timedelta(seconds=5)
                    and 0 < bid <= ask and math.isfinite(ask) and min(bs, size) > 0):
                return dict(t=row['t'], bid=bid, ask=ask, bid_size=bs, ask_size=size,
                            conditions=row.get('c'), spread_bps=(ask-bid)*20000/(ask+bid),
                            lag_ms=(t-start).value/1e6)
        except (ValueError, KeyError, TypeError, OverflowError):
            continue
    return None


def sip(symbol, start):
    # Use the machine's TLS trust store. HTTPSConnection never follows redirects.
    args = dict(start=start.isoformat(), end=(start+timedelta(seconds=5)).isoformat(),
                feed='sip', sort='asc', limit=10000, asof='-')
    conn = HTTPSConnection('data.alpaca.markets', timeout=12)
    try:
        for _ in range(5):
            sleep(.32)
            conn.request('GET', f'/v2/stocks/{symbol}/quotes?'+urlencode(args),
                         headers=_build_headers('default'))
            res = conn.getresponse()
            if res.status != 200:
                raise RuntimeError(f'Alpaca SIP HTTP {res.status}')
            data = json.load(res)
            if data.get('symbol') != symbol or not isinstance(data.get('quotes'), list):
                raise ValueError('Réponse SIP inattendue')
            quote = first_quote(data['quotes'], start)
            if quote or not data.get('next_page_token'):
                return quote
            args['page_token'] = data['next_page_token']
        raise RuntimeError('Lecture SIP incomplète')
    finally:
        conn.close()


def observe(root, previous, session, fetch=sip, selections=SELECTIONS):
    key = str(session.session_date)
    path = root / (key+'.json')
    if path.exists():
        record = json.loads(path.read_bytes())
        if record['day'] != key or record['feed'] != 'sip':
            raise ValueError('Observation incohérente')
    else:
        source = candidates(selections, previous, session.open_at_utc)
        record = dict(day=key, source=source, quotes={}, feed='sip', created=datetime.now(UTC).isoformat())
        save(path, record)
    if record['source'] is None:
        LOG.info('%s aucune sélection B scellée à temps', key)
        return
    for symbol in record['source']['symbols']:
        if not re.fullmatch(r'[A-Z][A-Z0-9.-]{0,14}', symbol):
            raise ValueError('Symbole invalide')
        pair = record['quotes'].setdefault(symbol, {})
        for minute, label in ((0, 'open'), (15, 'later')):
            if label in pair:
                continue
            pair[label] = fetch(symbol, session.open_at_utc + timedelta(minutes=minute))
            record['updated'] = datetime.now(UTC).isoformat()
            save(path, record)


def report(root):
    rows = []
    status = {}
    for path in sorted(root.glob('????-??-??.json')):
        record = json.loads(path.read_bytes())
        src = record['source']
        day = record['day']
        if not src or not src['symbols']:
            status[day] = 'NO_SELECTION' if not src else 'NO_CANDIDATES'
            continue
        status[day] = 'COMPLETE'
        for symbol in src['symbols']:
            pair = record['quotes'].get(symbol, {})
            row = dict(day=day, symbol=symbol, model=src['model'], run_id=src['run_id'])
            for label in ('open', 'later'):
                if pair.get(label):
                    row.update({label+'_'+k: v for k, v in pair[label].items()})
            if len(pair) < 2:
                status[day] = 'PENDING'
            if pair.get('open') and pair.get('later'):
                row['change_bps'] = 10000*(pair['later']['ask']/pair['open']['ask']-1)
            else:
                row['change_bps'] = None
                if status[day] != 'PENDING':
                    status[day] = 'MISSING_QUOTES'
            rows.append(row)
    summary = dict(sessions=status, candidates=len(rows), paired=0, feed='sip')
    if rows:
        data = pd.DataFrame(rows)
        quoted = data.change_bps.dropna().astype(float)
        if len(quoted):
            summary.update(paired=len(quoted), cheaper=int((quoted<0).sum()),
                           dearer=int((quoted>0).sum()), unchanged=int((quoted==0).sum()),
                           mean_bps=float(quoted.mean()), median_bps=float(quoted.median()))
        tmp = root / f'pairs-{os.getpid()}.tmp'
        data.to_csv(tmp, index=False)
        tmp.replace(root/'pairs.csv')
    save(root/'summary.json', summary)
    return summary


def run(check=False):
    first, last = (date(2026, 12, 10),)*2 if check else (START, END)
    root = OUT / ('control' if check else 'forward')
    root.mkdir(exist_ok=True, parents=True)
    logging.basicConfig(filename=root/'collect.log', level=logging.INFO,
                        format='%(asctime)s %(levelname)s %(message)s', encoding='utf-8')
    now = datetime.now(UTC)
    cal = get_market_calendar('US_EQ', allow_us_weekday_fallback=False)
    sessions = [s for s in cal.sessions(first-timedelta(days=14), last) if s.is_open]
    if not check and len([s for s in sessions if s.session_date>=first]) != 60:
        LOG.warning('Calendrier modifié, vérifier la durée du suivi')
    errors = []
    try:
        for prev, current in zip(sessions, sessions[1:]):
            if first <= current.session_date <= last and now >= current.open_at_utc+timedelta(minutes=35):
                try:
                    observe(root, prev, current)
                except (ValueError, KeyError, FileNotFoundError) as exc:
                    errors.append(str(current.session_date))
                    LOG.error('%s observation non qualifiée (%s)', current.session_date, type(exc).__name__)
        if errors:
            raise RuntimeError(f'Séances à vérifier {errors}')
    except Exception as exc:
        LOG.error('Collecte interrompue, reprise au prochain passage. %s',type(exc).__name__)
        raise
    finally:
        summary = report(root)
        LOG.info('Paires disponibles %d/%d', summary['paired'],summary['candidates'])
        print(json.dumps(summary))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true', help='Contrôle historique séparé du 10 décembre 2026')
    run(parser.parse_args().check)

