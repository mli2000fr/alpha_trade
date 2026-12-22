"""Prospective comparison on the current B29 sealed virtual targets, SIP only."""
from datetime import UTC, date, datetime, timedelta
import hashlib
import json
import logging
from math import isfinite
from pathlib import Path

import pandas as pd

from backtesting import winner_pilot_book, winner_mixed
from common import mixed_protection
from common.market_calendar import get_market_calendar
from common.virtual_portfolios import DEFAULT_CAPITAL, journal
from service.q051_paper import pilot_journal
from scripts.research import us_p5_inputs as prices, us_p5_forward as legacy, us_p4_observe
from scripts.research.us_news_embedding_cache import exclusive


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'artifacts/research/us_p5_forward/20261223-v2/forward'
SELECTIONS = ROOT / 'artifacts/q051_paper'
START = date(2026, 12, 23)
END = date(2027, 3, 22)
BATCH = 'model-factory-20261213163023-2320eb'
PROFILE = 'q051_p2_p4_v1'
MODES = ('P1-A', 'P2-P4', 'P2-P4-MIXED')
CAPITAL = 4000.
FEE = .0008
LOG = logging.getLogger(__name__)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def plan(root):
    modules = (Path(__file__), Path(prices.__file__), Path(legacy.__file__),
               Path(winner_pilot_book.__file__), Path(winner_mixed.__file__),
               Path(mixed_protection.__file__), Path(pilot_journal.__file__), Path(us_p4_observe.__file__))
    # Canonical LF hashes for the new protocol. Windows checkout does not alter them.
    code = {p.name: hashlib.sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
            for p in modules}
    spec = dict(version=2, start=str(START), end=str(END), sessions=60, batch=BATCH,
                profile=PROFILE, profiles=list(MODES), initial_capital=CAPITAL,
                source_capital=DEFAULT_CAPITAL, fee_per_leg=FEE, financing=.065,
                source='sealed_virtual_P1-A_and_P2-P4_targets',
                primary='P2-P4-MIXED vs P2-P4', feed='sip', timeframe='5Min',
                stop=.05, exit_open=11, code=code)
    path = root / 'protocol.json'
    if not path.exists():
        legacy.freeze(path, spec)
    if json.loads(path.read_bytes()) != spec:
        raise ValueError('Protocole prospectif P5 v2 modifié')


def stamp(*paths):
    return datetime.fromtimestamp(max(p.stat().st_mtime for p in paths), UTC)


def load_targets(previous, session, selections=SELECTIONS):
    """Only a complete step 10 and matching independently sealed virtual journals."""
    day = str(previous.session_date)
    opening = session.open_at_utc
    found = []
    for path in selections.glob('q051-*/selection.json'):
        report = json.loads(path.read_bytes())
        if (report.get('trade_date') != day or report.get('status') != 'COMPLETED'
                or report.get('batch_id') != BATCH or report.get('strategy_profile') != PROFILE):
            continue
        seal, parquet = path.with_name('seal.json'), path.with_name('selection.parquet')
        if not seal.is_file() or not parquet.is_file():
            continue
        published = stamp(path, seal, parquet)
        cutoff = datetime.fromisoformat(report['cutoff'])
        if not previous.close_at_utc <= cutoff <= published < opening:
            continue
        if (report['run_id'] != path.parent.name or sha(path) != json.loads(seal.read_bytes())['report_sha256']
                or sha(parquet) != report['selection_sha256']):
            raise ValueError('Sélection P5 v2 non vérifiable')
        found.append((published, path, report, parquet))
    if not found:
        return None
    published, path, report, parquet = max(found, key=lambda x: (x[0], x[1].parent.name))
    frame = pd.read_parquet(parquet, columns=['symbol', 'selected_before_pilot'])
    eligible = set(frame.loc[frame.selected_before_pilot.eq(True), 'symbol'])
    if len(eligible) > 10:
        raise ValueError('Candidats P5 v2 incohérents')
    weights, receipts = {}, {}
    for mode, source_name in [('P1-A', 'virtual-signals-v1'), ('P2-P4', 'p2-signals-v1')]:
        follower = journal(selections, mode, DEFAULT_CAPITAL) / (day + '.json')
        source = selections / source_name / (day + '.json')
        if not follower.is_file() or not source.is_file():
            return None
        if not previous.close_at_utc <= stamp(follower, source) < opening:
            return None
        rec, src = pilot_journal.read_record(follower), pilot_journal.read_record(source)
        data, signal = rec['data'], src['data']
        contract = data['inputs']
        for item in (data, signal):
            if (item['entry'] != str(session.session_date)
                    or item['inputs']['batch'] != BATCH
                    or item['inputs']['protocol_sha256'] != report['protocol_sha256']):
                raise ValueError('Journal B29 incompatible avec la sélection P5')
        candidates = {row['symbol'] for row in json.loads(contract['candidates'])}
        if (contract['mode'] != mode or contract['capital'] != DEFAULT_CAPITAL
                or contract['source_sha256'] != src['sha256'] or candidates != eligible
                or contract['ev_sha256'] != signal['inputs']['ev_sha256']):
            raise ValueError('Filiation des cibles virtuelles P5 invalide')
        if mode == 'P2-P4' and contract['p2_sha256'] != report['p2_sha256']:
            raise ValueError('Poids P2 différents du profil PAPER')
        targets = data['targets']
        allowed = {t['symbol'] for t in signal['targets']}
        if (len(targets) > 5 or len({t['symbol'] for t in targets}) != len(targets)
                or any(t['symbol'] not in eligible & allowed or not 0 < t['weight'] <= .2 for t in targets)):
            raise ValueError('Cibles P5 virtuelles non qualifiées')
        weights[mode] = [[t['symbol'], t['weight']] for t in targets]
        receipts[mode] = dict(follower=rec['sha256'], source=src['sha256'],
                              ev=contract['ev_sha256'], p2=contract.get('p2_sha256'))
    return dict(run_id=report['run_id'], report_sha256=sha(path), selection_sha256=report['selection_sha256'],
                weights=weights, receipts=receipts)


def decision(root, previous, session, *, now=None, loader=load_targets):
    path = root / f'{session.session_date}.signal.json'
    if path.exists():
        record = json.loads(path.read_bytes())
        if (record['day'] != str(session.session_date) or record['batch'] != BATCH
                or (record['status'] != 'NO_PREOPEN_SNAPSHOT'
                    and datetime.fromisoformat(record['at']) >= session.open_at_utc)):
            raise ValueError('Décision prospective P5 v2 invalide')
        return record
    at = now or datetime.now(UTC)
    if at < previous.close_at_utc:
        return None
    payload = loader(previous, session) if at < session.open_at_utc else None
    at = now or datetime.now(UTC)
    if at >= session.open_at_utc:
        payload = dict(status='NO_PREOPEN_SNAPSHOT', weights={'P1-A': [], 'P2-P4': []})
    elif payload is None:
        return None
    else:
        payload['status'] = 'FROZEN' if any(payload['weights'].values()) else 'EMPTY_SELECTION'
    return legacy.freeze(path, dict(day=str(session.session_date), batch=BATCH, at=at.isoformat(), **payload))


def books():
    return {mode: winner_pilot_book.Book(mode, winner_pilot_book.PilotSettings(
        sizing='P1-A' if mode == 'P1-A' else 'P2-P4', mixed_protection=mode.endswith('MIXED')),
        CAPITAL, FEE, .065) for mode in MODES}


def summary(book):
    return dict(profile=book.name, capital=book.nav, return_pct=100*(book.nav/CAPITAL-1),
                max_dd_pct=100*book.dd, closed=book.closed, stops=book.stops,
                win_pct=100*book.wins/book.closed if book.closed else None,
                fees=book.fees, financing=book.interest, positions=len(book.held),
                exposure_pct=100*book.exposure/book.bars if book.bars else 0.,
                mixed_active=book.mixed.active if book.mixed else False)


def settle(root, session, index, record, accounts, previous_marks):
    day = session.session_date
    path = root / f'{day}.sip.json'
    held = set().union(*(book.held for book in accounts.values()))
    symbols = held | {s for targets in record['weights'].values() for s, _ in targets} | {'SPY'}
    fingerprint = sha(root / f'{day}.signal.json')
    if not path.exists():
        feed = prices.fetch(session, symbols)
        prices.quote_grid(session, feed, held)
        legacy.freeze(path, dict(signal=fingerprint, observed=datetime.now(UTC).isoformat(), **feed))
    payload = json.loads(path.read_bytes())
    if payload['signal'] != fingerprint or set(payload['bars']) != symbols:
        raise ValueError('Ensemble SIP P5 v2 non compatible')
    n, tape, missing = prices.quote_grid(session, payload, held)
    opening = {s: float(x[0, 0]) for s, x in tape.items()}
    for symbol in held:
        if abs(opening[symbol] / previous_marks[symbol] - 1) > .45:
            raise ValueError(f'Discontinuité SIP P5 {day} {symbol}')
    dividends = []
    for kind, event in payload['events']:
        symbol = event.get('symbol')
        if symbol not in held:
            continue
        if kind != 'cash_dividends' or event.get('foreign') or not event.get('payable_date'):
            raise ValueError(f'Opération sur titres P5 à qualifier {day} {symbol}')
        amount = float(event['rate'])
        pay = date.fromisoformat(event['payable_date'])
        if not isfinite(amount) or amount <= 0 or pay < day:
            raise ValueError(f'Dividende P5 invalide {day} {symbol}')
        dividends.append((symbol, amount, pay))
    marks = {s: float(x[-1, 2]) for s, x in tape.items()}
    for mode, book in accounts.items():
        targets = dict(record['weights']['P1-A' if mode == 'P1-A' else 'P2-P4'])
        if book.mixed:
            targets = {s: w*book.mixed.factor for s, w in targets.items()}
        book.settle(day, index, opening, tape, n, dividends, targets)
        if book.mixed:
            book.mixed.observe(book, marks['SPY'], {s: marks[s] for s in book.held})
    previous_marks.update(marks)
    return dict(day=str(day), status=record['status'], run=record.get('run_id'),
                candidates=sum(len(v) for v in record['weights'].values()),
                missing_bars=missing, missing_open=sorted(symbols-set(tape)), spy_open=opening['SPY'],
                spy_close=marks['SPY'], signal_sha256=fingerprint, sip_sha256=sha(path))


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=OUT/'run.log', level=logging.INFO, encoding='utf-8',
                        format='%(asctime)s %(levelname)s %(message)s')
    with exclusive(OUT/'run.lock'):
        accounts = books()
        details, daily, marks = [], [], {}
        status, focus = 'FINISHED', None
        try:
            plan(OUT)
            cal = get_market_calendar('US_EQ', allow_us_weekday_fallback=False)
            grid = [s for s in cal.sessions(START-timedelta(days=14), END) if s.is_open]
            if sum(s.session_date >= START for s in grid) != 60:
                raise ValueError('Calendrier P5 v2 différent des 60 séances figées')
            for i, session in enumerate(grid):
                if session.session_date < START:
                    continue
                focus = str(session.session_date)
                record = decision(OUT, grid[i-1], session)
                if record is None:
                    status = 'WAITING_FOR_SELECTION'
                    break
                if datetime.now(UTC) < session.close_at_utc+timedelta(minutes=30):
                    status = 'WAITING_FOR_CLOSE'
                    break
                details.append(settle(OUT, session, len(details), record, accounts, marks))
                daily.extend(dict(day=focus, **summary(book)) for book in accounts.values())
            if details:
                legacy.csv(OUT, 'daily', daily)
                legacy.csv(OUT, 'sessions', details)
                orders = [dict(profile=mode, **order) for mode, book in accounts.items() for order in book.orders]
                if orders:
                    legacy.csv(OUT, 'orders', orders)
            result = dict(status=status, focus=focus, batch=BATCH, protocol_version=2,
                          updated=datetime.now(UTC).isoformat(), sessions=len(details),
                          through=details[-1]['day'] if details else None,
                          missed=sum(d['status']=='NO_PREOPEN_SNAPSHOT' for d in details),
                          empty=sum(d['status']=='EMPTY_SELECTION' for d in details),
                          incomplete=sum(bool(d['missing_bars']) for d in details),
                          spy_price_pct=100*(details[-1]['spy_close']/details[0]['spy_open']-1) if details else None,
                          accounts=[summary(b) for b in accounts.values()])
            legacy.save(OUT/'summary.json', result)
            LOG.info('P5 v2 %s, %d séances valorisées', status, len(details))
            print(json.dumps(result, ensure_ascii=False))
        except Exception as exc:
            LOG.exception('P5 v2 interrompu %s', focus)
            legacy.save(OUT/'summary.json', dict(status='BLOCKED', focus=focus, batch=BATCH,
                updated=datetime.now(UTC).isoformat(), reason=type(exc).__name__, sessions=len(details)))
            raise
