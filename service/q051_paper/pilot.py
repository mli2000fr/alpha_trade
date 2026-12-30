"""Shared virtual pilot for PAPER. A journal entry freezes J, never a broker order."""
from copy import deepcopy
from dataclasses import asdict
from datetime import date, datetime, timedelta, UTC
import hashlib
import json
import logging
import math
import os
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd
from sqlalchemy import bindparam, text

from backtesting.winner_data import daily_bars
from backtesting.winner_pilot_book import Book, PilotSettings, priority, sizes
from backtesting.winner_pilot_data import Prices, STEP, checked
from backtesting.winner_pilot_sql import daily_tape, model_files, rescore
from backtesting.winner_campaign_replay import SqlIntradaySource
from common.market_calendar import get_market_calendar
from common.q051_paper import reference
from common.virtual_portfolios import DEFAULT_CAPITAL, MIXED, MODES, P2_MODES, P4_MODES, journal
from .pilot_journal import fingerprint, read_record

LOG = logging.getLogger(__name__)


def weights_file(root,batch,day):
    files = model_files(root,batch)
    if day.year not in files:
        raise ValueError(f'Pilote T3 : aucun reclassement causal pour les signaux {day.year} de {batch}')
    path,sha = files[day.year]
    checked(path,sha)
    return sha


def publish(path,data):
    # Publish atomically without replacing a competing selection. No lock is kept over a run.
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as stream:
        tmp = Path(stream.name)
        stream.write(json.dumps(dict(data=data,sha256=fingerprint(data)),allow_nan=False).encode())
        stream.flush()
        os.fsync(stream.fileno())
    try:
        try:
            if os.name=='nt':
                os.rename(tmp,path)  # Windows refuses to overwrite an existing destination.
            else:
                os.link(tmp,path)
        except FileExistsError:
            if read_record(path)['sha256']!=fingerprint(data):
                raise ValueError('Pilote déjà figé avec une autre décision pour cette séance')
    finally:
        tmp.unlink(missing_ok=True)
    return read_record(path)


def restore(state=None, *, witness=False, simulation=None, capital=DEFAULT_CAPITAL):
    if witness:
        cfg = PilotSettings(expected_value=False, t3=False, pilot=False, sizing='T3',
                            positions=reference()['risk']['max_positions'])
        book = Book('B',cfg,capital,.0008,.065)
    elif simulation:
        # P2 and P4 settle the adjusted weights frozen at the previous close.
        if simulation == MIXED:
            cfg = PilotSettings(sizing='P2-P4', mixed_protection=True)
        else:
            sizing = 'P1-A' if simulation in (*P2_MODES, 'P4', 'P1-A-P3B') else simulation
            cfg = PilotSettings(sizing=sizing)
        book = Book(simulation,cfg,capital,.0008,.065)
    else:
        book = Book('pilot',PilotSettings(sizing='T3'),100000.,.0008,.065)
    if state:
        book.nav,book.cash,book.held = state['nav'],state['cash'],deepcopy(state['held'])
        book.claims = [(date.fromisoformat(d),v) for d,v in state['claims']]
        book.count = type(book.count).from_dict(state['count'])
        book.loss = type(book.loss).from_dict(state['loss'])
        if book.mixed:
            book.mixed = type(book.mixed)(**deepcopy(state['mixed']))
    return book


def snapshot(book):
    return dict(nav=float(book.nav),cash=float(book.cash),held=deepcopy(book.held),
                claims=[[str(d),float(v)] for d,v in book.claims],
                count=book.count.to_dict(),loss=book.loss.to_dict(),
                **({'mixed': asdict(book.mixed)} if book.mixed else {}))


def dividends(conn,day,held):
    if not held:
        return []
    query = text('SELECT symbol,ca_type,amount_per_share,currency,payable_date FROM corporate_actions_events '
                 'WHERE ex_date=:day AND symbol IN :symbols').bindparams(bindparam('symbols',expanding=True))
    out = []
    for r in conn.execute(query,dict(day=day,symbols=list(held))).mappings():
        amount = float(r['amount_per_share'] or 0)
        if (r['ca_type'] not in ('cash_dividend','special_dividend') or r['currency']!='USD'
                or not math.isfinite(amount) or amount<=0 or not r['payable_date']
                or pd.Timestamp(r['payable_date']).date()<day):
            raise ValueError(f'Opération sur titres non qualifiée dans le pilote le {day}')
        out.append((r['symbol'],amount,pd.Timestamp(r['payable_date']).date()))
    return out


def advance(conn,previous,sessions,prices,high,*,witness=False,simulation=None,capital=DEFAULT_CAPITAL,on_close=None,after_settle=None):
    """Settle only completed sessions. Missing launches never create synthetic buy signals."""
    book = restore(previous['state'] if previous else None,witness=witness,
                   simulation=simulation,capital=capital)
    if not previous:
        if book.mixed:
            book.mixed.observe(book, prices.close[-1,prices.cols['SPY']], {})
        return book,0,[],[]
    index = previous['index']
    history = [] if witness or simulation else list(previous['history'])
    trace = []
    source = SqlIntradaySource(conn,discard_unqualified=True,allow_daily_fallback=True)
    for step,session in enumerate(sessions):
        day = session.session_date
        index += 1
        orders = previous['targets'] if step==0 else []
        if step==0 and str(day)!=previous['entry']:
            raise ValueError('Rupture du calendrier du pilote')
        symbols = sorted(set(book.held)|{o['symbol'] for o in orders})
        i = prices.dates.get_loc(pd.Timestamp(day))
        if not symbols and not book.claims:
            if book.mixed:
                book.mixed.observe(book, prices.close[i,prices.cols['SPY']], {}, decide=step==len(sessions)-1)
            if on_close is not None:
                on_close(i, book.nav)
            continue
        n = int((session.close_at_utc-session.open_at_utc)/STEP)
        data = daily_tape(source,prices,high,session,i,symbols)
        px = {s:float(prices.open[i,prices.cols[s]]) for s in symbols}
        for s in symbols:
            prior = prices.close[i-1,prices.cols[s]]
            if not np.isfinite(prior) or prior<=0 or abs(px[s]/prior-1)>.45:
                raise ValueError(f'Discontinuité du cours à qualifier le {day} pour {s}')
        bought = book.settle(day,index,px,{s:v[1] for s,v in data.items()},n,
            dividends(conn,day,book.held),{o['symbol']:o['weight'] for o in orders},
            share_caps={o['symbol']:o['shares'] for o in orders} if witness else None)
        if after_settle is not None:
            after_settle(book, index, i)
        if book.mixed:
            book.mixed.observe(book, prices.close[i,prices.cols['SPY']],
                               {s:data[s][1][-1,2] for s in book.held}, decide=step==len(sessions)-1)
        if on_close is not None:
            on_close(i, book.nav)
        if not witness and not simulation:
            history.extend([str(day),o['raw']] for o in orders if o['symbol'] in bought)
        trace.append(dict(date=str(day),bought=list(bought),daily_fallback=[s for s,v in data.items() if v[0]]))
    return book,index,history,trace


def forecast(book,index,prices,entry,scored,history,*,p2_scores=None,rarity=None):
    """Estimate the next open with J closes. P1 never changes the pilot itself."""
    names = scored.sort_values('rank').symbol.tolist()
    ev = dict(zip(names,scored.sort_values('rank').ev))
    weights,returns,px,raw = {},{},{},{}
    for s in sorted(set(names)|set(book.held)):
        k = prices.cols[s]
        values = prices.ret[-60:,k]
        if len(values)!=60 or not np.isfinite(values).all() or np.max(np.abs(values))>.45:
            raise ValueError(f'Pilote : contrôler les 60 rendements de {s}')
        returns[s] = values
        px[s] = float(prices.close[-1,k])
        if s in book.held:
            weights[s] = px[s]*book.held[s]['qty']/book.nav
        if s in ev:
            raw[s] = prices.risk(len(prices.dates),s)
    ordered = priority(names,ev,returns,weights)
    if p2_scores is not None:
        from .virtual_p2 import order
        ordered = order(ordered, p2_scores)
    if rarity is not None:
        from .e37 import prioritize
        ordered = prioritize(ordered, rarity)
    indicative = {s:np.array([[v,v,v]]) for s,v in px.items()}
    buys = deepcopy(book).settle(entry,index+1,px,indicative,1,[],dict.fromkeys(ordered,.2))
    past = [v for _,v in history]
    targets = [dict(symbol=s,weight=float(min(.20,w)),raw=list(raw[s]),coeff=sizes(raw[s],past),
                    close=px[s]) for s,w in buys.items()]
    return dict(ranking=ordered,expected_value=ev,targets=targets)


PAPER_P2_JOURNAL = 'pilot-p2-p4-v1'


def _apply_decay(decision, slate, prior, index, day, batch, *, paper, combined=False):
    """Keep the T3 book untouched. Only the account following its targets is scaled."""
    from common.p4_signal_decay import evaluate
    previous = prior['p4_history'] if prior and 'p4_window' in prior['inputs'] else {}
    memory, checks = evaluate(slate, previous, index, day, batch)
    decision['p4_history'] = memory
    for target in decision['targets']:
        s = target['symbol']
        check = checks[s]
        target.update(check, long_probability=memory[s]['score'], oracle_rank=memory[s]['rank'])
        if paper:
            mode, base = ('P2-P4', 'P2') if combined else ('P4', 'P1-A')
            target['coeff'][mode] = target['coeff'][base] * check['p4_factor']
        else:
            target['coefficient'] *= check['p4_factor']
            target['weight'] *= check['p4_factor']


def prepare(engine,folder,ranked,root,batch,day,now=None,*,witness_eligible=None,
            simulation=None,capital=DEFAULT_CAPITAL,signals=None,shadow_source=False,p2_source=False,
            p3b_source=False):
    """Freeze a signal pilot or settle an independent account at the next open."""
    witness = witness_eligible is not None
    paper_mode = None if witness or simulation or shadow_source else reference().get('pilot', {}).get('sizing')
    paper_p4 = paper_mode in P4_MODES
    paper_p2 = paper_mode == 'P2-P4'
    score_p2 = paper_p2 or p2_source
    if p3b_source and (not shadow_source or witness or simulation or p2_source):
        raise ValueError('Le pilote P3-B est exclusivement virtuel et indépendant')
    if p2_source and (not shadow_source or witness or simulation):
        raise ValueError('Le pilote P2 est exclusivement virtuel')
    if witness and reference()['profile_id'] != 'q051_b_witness_v1':
        raise ValueError('Le témoin virtuel exige le profil B sans anti-SL')
    if simulation:
        if witness or shadow_source or simulation == 'B' or simulation not in MODES.values():
            raise ValueError('Profil virtuel invalide')
        source = signals['data']
        if (('p2_sha256' in source['inputs']) != (simulation in P2_MODES)
                or ('p3b_sha256' in source['inputs']) != (simulation == 'P1-A-P3B')
                or 'mode' in source['inputs']
                or signals['sha256'] != fingerprint(source) or source['day'] != str(day)
                or source['inputs']['batch'] != batch):
            raise ValueError('Décision source incompatible avec le portefeuille virtuel')
    if witness or simulation:
        base = journal(folder.parent, 'B' if witness else simulation, capital)
    elif paper_p2:
        base = folder.parent/PAPER_P2_JOURNAL
    elif p3b_source:
        base = folder.parent/'p3b-signals-v1'
    elif p2_source:
        base = folder.parent/'p2-signals-v1'
    else:
        base = folder.parent/('virtual-signals-v1' if shadow_source else 'pilot-v1')
    base.mkdir(exist_ok=True)
    path = base/f'{day}.json'
    latest = max(base.glob('????-??-??.json'),default=None)
    previous = read_record(latest) if latest else None
    if latest and latest>path:
        raise ValueError('Le pilote ne peut pas reculer dans le temps')
    prior = previous['data'] if previous else None
    start = date.fromisoformat(prior['day']) if prior else day
    cal = get_market_calendar('US_EQ',allow_us_weekday_fallback=False)
    grid = [s for s in cal.sessions(min(day-timedelta(days=415),start-timedelta(days=14)),day+timedelta(days=15))
            if s.is_open]
    days = [s.session_date for s in grid]
    i = days.index(day)
    entry = grid[i+1]
    def guard():
        stamp = now or datetime.now(UTC)
        if not grid[i].close_at_utc<stamp<entry.open_at_utc:
            raise ValueError('Pilote : décision requise après clôture J et avant ouverture J+1')
    guard()
    candidates = ranked.loc[ranked.selected,['date','symbol','rank','long_probability','oracle_rank']].copy()
    candidates.rename(columns={'date':'trade_date'},inplace=True)
    candidates.trade_date = pd.to_datetime(candidates.trade_date)
    if (len(candidates)>10 or candidates.symbol.duplicated().any()
            or not candidates.trade_date.dt.date.eq(day).all()):
        raise ValueError('Sélection B incohérente pour le pilote')
    contract = dict(batch=batch,ev_sha256=(None if witness else
                    source['inputs']['ev_sha256'] if simulation else weights_file(root,batch,day)),
                    protocol_sha256=hashlib.sha256((root/'protocol.json').read_bytes()).hexdigest(),
                    candidates=candidates.sort_values('rank').to_json(orient='records',double_precision=15))
    if p3b_source or simulation == 'P1-A-P3B':
        from . import virtual_p3b
        contract.update(p3b_sha256=virtual_p3b.model_id(day))
    if score_p2 or simulation in P2_MODES:
        from . import virtual_p2
        p2_weights = (virtual_p2.paper_model(root,batch,day) if paper_p2
                      else virtual_p2.resolve_model(root,day))
        contract.update(p2_sha256=p2_weights[1])
    if witness:
        contract.update(profile_sha256=reference()['sha256'],
                        eligible=sorted(set(candidates.symbol) & set(witness_eligible)))
    if simulation:
        if (source['entry'] != str(entry.session_date)
                or any(contract[k] != source['inputs'][k] for k in contract)):
            raise ValueError('Classement source incompatible avec le portefeuille virtuel')
        contract.update(mode=simulation,capital=capital,source_sha256=signals['sha256'])
    if paper_p4 or simulation in P4_MODES:
        from common.p4_signal_decay import WINDOW, REDUCTION
        slate = ranked.loc[ranked.selected].sort_values('rank')
        if not {'fold_start','long_model_sha256'} <= set(slate.columns):
            raise ValueError('P4 : identité Oracle ou modèle LONG absente')
        contract.update(p4_window=WINDOW,p4_reduction=REDUCTION,
            p4_models=[[t.symbol,str(t.fold_start)[:10],str(t.long_model_sha256)] for t in slate.itertuples()])
        if paper_p4:
            contract['paper_profile'] = reference()['profile_id']
    if path==latest:
        if prior['inputs']!=contract:
            raise ValueError('Pilote déjà figé avec un autre batch ou classement B')
        return previous
    symbols = set(candidates.symbol)
    if simulation == MIXED:
        symbols.add('SPY')
    if prior:
        symbols.update(prior['state']['held'])
        symbols.update(o['symbol'] for o in prior['targets'])
    with engine.connect() as conn:
        bars = daily_bars(conn,sorted(symbols) or ['SPY'],days[0],day)
        daily = {k:bars.pivot(index='date',columns='symbol',values=k).astype(float).reindex(
            index=pd.DatetimeIndex(days[:i+1]),columns=sorted(symbols)) for k in ('open','low','high','close')}
        prices = Prices(daily)
        book,index,history,trace = advance(conn,prior,grid[days.index(start)+1:i+1],prices,daily['high'].values,
                                          witness=witness,simulation=simulation,capital=capital)
    if witness or simulation:
        if witness:
            from .virtual_b import proposals
            decision = proposals(book, prices, candidates, contract['eligible'], day)
        else:
            # One frozen signal book, independent cash, lots, risk history and fills.
            sizing = 'P2' if simulation in P2_MODES else 'P1-A' if simulation in ('P4','P1-A-P3B') else simulation
            targets = [dict(symbol=t['symbol'], close=t['close'], coefficient=t['coeff'][sizing],
                            weight=t['weight'] * t['coeff'][sizing]) for t in source['targets']]
            decision = dict(ranking=source['ranking'],targets=targets,excluded=source['excluded'])
            if simulation in P2_MODES:
                decision['p2_scores'] = source['p2_scores']
            if simulation == 'P1-A-P3B':
                decision['p3b_scores'] = source['p3b_scores']
            if simulation in P4_MODES:
                _apply_decay(decision, slate, prior, index, day, batch, paper=False)
            if book.mixed:
                for target in targets:
                    target['coefficient'] *= book.mixed.factor
                    target['weight'] *= book.mixed.factor
        data = dict(version=1,day=str(day),entry=str(entry.session_date),inputs=contract,
                    parent=previous['sha256'] if previous else None,index=index,state=snapshot(book),
                    settlements=trace,transactions=book.orders,**decision)
        guard()
        return publish(path,data)
    history = [[d,v] for d,v in history if str(days[i-251])<=d<=str(day)]
    excluded = {}
    for symbol in candidates.symbol:
        if symbol in book.held:
            continue
        r = prices.ret[-60:,prices.cols[symbol]]
        if not np.isfinite(r).all() or len(r)!=60:
            excluded[symbol] = 'PILOT_HISTORY_INCOMPLETE'
        elif np.max(np.abs(r))>.45:
            excluded[symbol] = 'PILOT_PRICE_DISCONTINUITY'
    if excluded:
        LOG.warning('Candidats exclus du pilote sans remplacement le %s : %s',day,excluded)
        candidates = candidates.loc[~candidates.symbol.isin(excluded)].copy()
    if not candidates.empty:
        candidates = rescore(engine,root,batch,candidates,{},None,
                             **({'return_inputs': True} if score_p2 or p3b_source else {}))
        if weights_file(root,batch,day)!=contract['ev_sha256']:
            raise ValueError('Modèle d’espérance modifié en cours de calcul')
    else:
        candidates['ev'] = np.nan
    p2_scores = virtual_p2.predict(candidates,day,weights=p2_weights) if score_p2 else None
    if p3b_source:
        candidates, p3b_scores = virtual_p3b.adjust(candidates, day)
    decision = forecast(book,index,prices,entry.session_date,candidates,history,p2_scores=p2_scores)
    if p3b_source:
        decision['p3b_scores'] = p3b_scores
    if score_p2:
        virtual_p2.adjust(decision,p2_scores)
    if paper_p4:
        _apply_decay(decision, slate, prior, index, day, batch, paper=True, combined=paper_p2)
    data = dict(version=1,day=str(day),entry=str(entry.session_date),inputs=contract,
                parent=previous['sha256'] if previous else None,index=index,state=snapshot(book),
                history=history,settlements=trace,excluded=excluded,**decision)
    guard()
    return publish(path,data)


def _paper_weights(data, mode):
    inputs = data.get('inputs', {})
    if inputs.get('mode') == 'P4':
        raise ValueError('Journal P4 de simulation réservé au portefeuille virtuel')
    if 'p3b_sha256' in inputs:
        raise ValueError('P3-B est réservé au portefeuille virtuel')
    if 'p2_sha256' in inputs and mode != 'P2-P4':
        raise ValueError('P2 brut est réservé au portefeuille virtuel')
    if 'mode' in inputs:
        raise ValueError('Journal réservé au portefeuille virtuel')
    if mode in P4_MODES or 'paper_profile' in inputs:
        profile = reference()
        cfg = profile.get('pilot', {})
        if (mode not in P4_MODES or cfg.get('sizing') != mode or inputs.get('paper_profile') != profile['profile_id']
                or inputs.get('p4_window') != cfg['p4_window'] or inputs.get('p4_reduction') != cfg['p4_reduction']):
            raise ValueError('Profil PAPER P4 différent du journal du pilote')
        if mode == 'P2-P4':
            from .virtual_p2 import coefficient
            if (not inputs.get('p2_sha256') or set(data.get('p2_scores', {})) != set(data['ranking'])
                    or len(data['ranking']) != len(data['p2_scores'])):
                raise ValueError('Classement P2 brut absent ou incomplet')
        for t in data['targets']:
            factor = t.get('p4_factor')
            base = t['coeff']['P1-A']
            if mode == 'P2-P4':
                base = coefficient(base, data['p2_scores'][t['symbol']]['score'])
                if t['coeff'].get('P2') != base:
                    raise ValueError('Coefficient P2 brut incohérent pour le compte PAPER')
            if (factor not in (1.,cfg['p4_reduction'])
                    or t['coeff'].get(mode) != base * factor):
                raise ValueError('Coefficient P4 incohérent pour le compte PAPER')
    return {t['symbol']:t['weight']*t['coeff'][mode] for t in data['targets']}


def apply(frame,record,mode):
    weights = _paper_weights(record['data'], mode)
    result = frame.copy()
    targets = record['data']['targets']
    order = {row['symbol']:i for i,row in enumerate(targets,1)}
    result['b_rank'] = result['rank']
    result['selected_before_pilot'] = result.selected
    if not set(order)<=set(result.loc[result.selected,'symbol']):
        raise ValueError('Le pilote ne peut pas ajouter un titre hors sélection')
    result['selected'] = result.symbol.isin(order)
    result['rank'] = result.symbol.map(order)
    result['pilot_weight'] = result.symbol.map(weights)
    result.loc[result.selected_before_pilot & ~result.selected,'reason'] = 'PILOT_NOT_SELECTED'
    for symbol,reason in record['data']['excluded'].items():
        result.loc[result.symbol.eq(symbol),'reason'] = reason
    LOG.info('%s : %d candidats B qualifiés, %d achats proposés par le pilote, %d positions à la clôture',
             mode,len(record['data']['ranking']),len(order),len(record['data']['state']['held']))
    return result


def validate(folder,report,frame):
    day = date.fromisoformat(report['trade_date'])
    mode = reference()['pilot']['sizing']
    directory = PAPER_P2_JOURNAL if mode == 'P2-P4' else 'pilot-v1'
    record = read_record(folder.parent/directory/f'{day}.json')
    data = record['data']
    if mode == 'P2-P4' and report.get('p2_sha256') != data['inputs'].get('p2_sha256'):
        raise ValueError('Modèle P2 différent de la sélection de l’étape 10')
    if (report.get('pilot_sha256')!=record['sha256'] or data['inputs']['batch']!=report['batch_id']
            or data['inputs']['protocol_sha256']!=report['protocol_sha256']):
        raise ValueError('Pilote différent de la sélection de l’étape 10')
    allowed = _paper_weights(data, mode)
    selected = frame[frame.selected]
    if (len(allowed)>5 or not set(selected.symbol)<=set(allowed)
            or not set(report['selected'])<=set(allowed)
            or any(not 0<allowed[r.symbol]<=.2 or r.pilot_weight!=allowed[r.symbol] for r in selected.itertuples())):
        raise ValueError('Sélection ou poids du pilote incohérent')
    return allowed
