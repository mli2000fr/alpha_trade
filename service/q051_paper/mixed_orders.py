"""Opening adjustments within the locked Winner lifecycle, never virtual fills."""
from datetime import date, timedelta
from math import floor, isfinite

from common.q051_paper import profile_scope, require_paper, risk_config, settings, validate_frozen
from common.winner_pyramiding import aware, known_risk, WinnerPyramidingConfig
from execution_engine.models import IntentRole, OrderIntent
from execution_engine.winner_broker import entry_limit, make_intent
from execution_engine.winner_runtime import TERMINAL
from service.alpaca.trading_client import BrokerApiError
from .mixed import PROFILE


def reconcile_release(rt, op, raw):
    """Split off only shares confirmed free. On restart protect any unsold slice."""
    lot = rt.state['lots'][op['lot_index']]
    if op['keep']:
        if raw['status'] in ('rejected', 'canceled', 'cancelled', 'expired'):
            op['status'] = 'DONE'
            return
        if raw['status'] not in ('new', 'accepted', 'filled', 'partially_filled'):
            return
        old = rt.broker.get(lot['stop_order_id'])
        if (old['status'] != 'replaced' or float(old['filled_qty']) != 0
                or float(raw['qty']) != op['keep'] or float(raw['stop_price']) != lot['stop']
                or raw['side'] != 'sell' or raw['type'] != 'stop' or raw['symbol'] != rt.state['symbol']):
            raise ValueError('Mixte : remplacement du stop non confirmé')
        lot['stop_order_id'] = raw['id']
    else:
        rt.apply_lot_sale(lot, raw)
        if raw['status'] not in TERMINAL:
            return
    released = lot['remaining'] - op['keep']
    if released:
        lot['quantity'] -= released
        lot['remaining'] -= released
        rt.state['lots'].append(dict(lot, parent_id=op['key']+'-slice-'+str(op['lot_index']),
            quantity=released, remaining=released, stop_order_id=None, sell_seen={}))
        op['slice'] = len(rt.state['lots']) - 1
    if op['keep']:
        rt.apply_lot_sale(lot, raw)
    op['status'] = 'DONE'


def _release(rt, index, qty, key):
    lot = rt.state['lots'][index]
    keep = lot['remaining'] - qty
    if keep:
        intent = make_intent(rt.state, key, quantity=keep, side='sell', role=IntentRole.INITIAL_STOP,
                             order_type='stop', stop=lot['stop'], parent=lot['parent_intent_id'])
        op = rt.reserve('MIXED_RELEASE', intent, lot_index=index, keep=keep)
        try:
            raw = rt.broker.reduce_stop(rt.state, lot, intent)
        except BrokerApiError as exc:
            if 400 <= exc.status_code < 500 and exc.status_code != 429 and 'client_order_id' not in str(exc.body):
                op.update(status='DONE', definitive_rejection=str(exc)[:300])
                rt.save()
            raise
    else:
        oid = lot['stop_order_id']
        original = next(o for o in rt.state['operations'] if o.get('broker_id') == oid)
        op = rt.reserve('MIXED_RELEASE', OrderIntent(**original['intent']), lot_index=index, keep=0, broker_id=oid)
        raw = rt.broker.cancel(oid)
    op.update(broker_id=raw['id'], status='SUBMITTED')
    rt.save()
    rt.reconcile()
    if 'slice' not in op or rt.state['lots'][op['slice']]['remaining'] != qty:
        raise ValueError('Mixte : libération incomplète, vente interdite')
    return op['slice']


def _holding(rt, held):
    symbol = rt.state['symbol']
    own = next((p for p in rt.broker.positions() if p['symbol'] == symbol), None)
    if not own or own['side'] != 'long' or float(own['qty']) != held:
        raise ValueError('Mixte : quantité broker différente de la campagne')
    expected = {l['stop_order_id']: l for l in rt.state['lots'] if l['remaining'] and l['stop_order_id']}
    orders = rt.broker.open_orders(symbol)
    if {o['id'] for o in orders} != set(expected):
        raise ValueError('Mixte : ordres concurrents ou protection manquante')
    for o in orders:
        lot = expected[o['id']]
        if (o['status'] not in ('new','accepted') or o['side'] != 'sell' or o['type'] != 'stop'
                or float(o['filled_qty']) or float(o['qty']) != lot['remaining']
                or float(o['stop_price']) != lot['stop']):
            raise ValueError('Mixte : stop non qualifié')
    return own


def _capacity(rt, plan, price, stop):
    from .risk import capture, check_concentration, complete_context, quantity
    state = rt.state
    symbol, held = state['symbol'], plan['held']
    with profile_scope(PROFILE):
        ctx = capture(rt.repo, rt.broker.broker, state['account_id'], date.fromisoformat(plan['day']),
                      rt.clock(), clock=rt.clock)
        ctx = complete_context(ctx, rt.repo.engine, [symbol])
        asset = rt.broker.client.get_asset(symbol)
        if asset['tradable'] is not True or asset['status'] != 'active':
            return 0
        position = next(p for p in ctx['positions'] if p['symbol'] == symbol)
        if position['side'] != 'long' or position['quantity'] != held:
            return 0
        # Recheck the entire projected line once, not a second position slot.
        ctx['positions'].remove(position)
        fee = WinnerPyramidingConfig(**state['policy']).fee
        cash = float(ctx['raw_account']['cash']) - sum(p['notional']*(1+fee) for p in ctx['pending_entries'])
        if asset.get('marginable') is not True:
            cash = min(cash, float(ctx['raw_account']['non_marginable_buying_power']))
        cash = min(cash, ctx['available_buying_power'])
        ctx['available_buying_power'] = cash + held*price*(1+fee)
        ctx['pilot_weight'] = .20
        ctx['concentration_allowed'] = check_concentration(rt.repo.engine, state['account_id'],
            symbol, rt.clock(), ctx['signal_day'], risk_config(ctx['equity']), 'ENTRY')
        total = quantity(symbol=symbol, price=price, proposed=held+plan['requested'], context=ctx,
                         risk_budget=state['risk_budget'], full_quantity=state['full_quantity'])['quantity']
        risk = min(state['risk_budget'], .0125*ctx['equity']) - known_risk(state, fee)
        if not 0 <= (rt.clock()-ctx['captured_at']).total_seconds() <= 60:
            raise ValueError('Mixte : capacité périmée')
        return min(total-held, state['mixed_sold'], floor(cash/(price*(1+fee))),
                   floor(risk/(price-stop+fee*(price+stop))))


def adjust(rt):
    state = rt.state
    plan = state['mixed_plan']
    opening = aware(plan['opening'])
    if rt.clock() < opening:
        return
    require_paper(state['account_id'], state['broker_mode'])
    if (rt.config.broker_mode != 'paper' or rt.config.resolved_account_id != state['account_id']
            or rt.broker.client.broker_mode != 'paper' or rt.broker.client.account_id != state['account_id']
            or validate_frozen(state['paper_strategy_profile'])['profile_id'] != PROFILE):
        raise ValueError('Mixte : routage PAPER incompatible')
    change = plan['change']
    plan.update(requested=abs(change), change=0, outcome='SKIPPED')
    rt.save()
    end = opening + timedelta(minutes=5)
    lots = [(i,l) for i,l in enumerate(state['lots']) if l['remaining']]
    if (not settings()['mixed_protection_enabled'] or rt.clock() >= end or not rt.broker.market_open()
            or state.get('manual_review') or state.get('deadline_cancel_started_at')
            or sum(l['remaining'] for _,l in lots) != plan['held']
            or any(not l['stop_order_id'] or l['tp'] for _,l in lots)):
        return
    trims = {o.get('broker_id') for o in state['operations'] if o['action'] == 'MIXED_TRIM'}
    if any(set(l['sell_seen']) - trims for l in state['lots']):
        return
    own = _holding(rt, plan['held'])
    stop = max(l['stop'] for _,l in lots)
    mark = float(own['current_price'])
    if not isfinite(mark) or mark <= stop or abs(change)*mark < 50:
        return
    key = state['campaign_id']+'-mixed-'+plan['risk_id']
    try:
        if change < 0:
            if not state['mixed_active'] or -change != plan['held']//2:
                raise ValueError('Mixte : allègement non conforme')
            left, indices = -change, []
            for i, lot in sorted(lots, key=lambda pair: -pair[1]['remaining']):
                qty = min(left, lot['remaining'])
                indices.append(_release(rt, i, qty, key+'-'+str(i)))
                left -= qty
                if not left:
                    break
            own = _holding(rt, plan['held'])
            if not float(own['qty_available']) >= -change or not float(own['current_price']) > stop:
                raise ValueError('Mixte : vente non couverte ou stop franchi')
            intent = make_intent(state, key, quantity=-change, side='sell', role=IntentRole.EXIT,
                                 order_type='market', price=mark)
            action, extra = 'MIXED_TRIM', dict(booked_quantity=0, lot_indices=indices)
        else:
            if state['mixed_active'] or not rt.entries_enabled():
                return
            quote = rt.market.with_quote(state, {})
            price = entry_limit(quote['ask'])
            if not stop < quote['bid'] <= price:
                return
            qty = _capacity(rt, plan, price, stop)
            if qty*price < 50 or not 0 <= (rt.clock()-quote['quote_time']).total_seconds() <= state['policy']['max_quote_age_seconds']:
                return
            _holding(rt, plan['held'])
            intent = make_intent(state, key, quantity=qty, price=price, tif='ioc')
            state['parents'][intent.intent_id] = dict(action='MIXED_RESTORE', booked_quantity=0, booked_notional=0.)
            action, extra = 'MIXED_RESTORE', dict(original_stop=stop)
        if rt.clock() >= end:
            return
        plan['outcome'] = 'RESERVED'
        op = rt.reserve(action, intent, **extra)
        try:
            order = rt.broker.submit(state, intent)
        except BrokerApiError as exc:
            if 400 <= exc.status_code < 500 and exc.status_code != 429 and 'client_order_id' not in str(exc.body):
                op.update(status='DONE', definitive_rejection=str(exc)[:300])
                plan['outcome'] = 'REJECTED'
                rt.save()
            raise
        op.update(status='SUBMITTED', broker_id=order.broker_order_id)
        plan['outcome'] = 'SUBMITTED'
        rt.save()
        rt.reconcile()
    finally:
        rt.protect()
