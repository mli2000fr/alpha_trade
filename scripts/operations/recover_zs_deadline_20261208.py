"""Explicit default PAPER ZS recovery after asynchronous horizon cancellation.

Keep the original H10 deadline. Outside RTH, restore its frozen stop through
native reserved REARM intent; the refreshed watcher closes at the next RTH.
No new entry and no manual sell submission are performed by this operation.
"""
import argparse
from datetime import UTC, datetime
import json
import os
from pathlib import Path
import threading
import uuid

from execution_engine.winner_campaign_store import WinnerCampaignStore
from execution_engine.winner_runtime import WinnerCampaignRuntime, LIVE
from execution_engine.winner_broker import NativeWinnerBroker, make_intent
from execution_engine.models import IntentRole, OrderIntent

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT/'artifacts/operations/zs_deadline_recovery_20261208'
CAMPAIGN = 'wp-cd042749ee6a8bd3d0eaac8515917333342dccc9'


def inspect_state(store, native):
    row = store.get(CAMPAIGN)
    if not row:
        raise ValueError('Exact campaign missing')
    s = row['state']
    if (s['account_id'] != 'default' or s['broker_mode'] != 'paper' or s['symbol'] != 'ZS'
            or s['status'] != 'OPEN' or s['due_open'] != '2026-12-07T14:30:00+00:00'
            or s['policy']['horizon_sessions'] != 10 or s.get('manual_review')
            or any(o['status'] in ('RESERVED', 'UNKNOWN', 'SUBMITTED') for o in s['operations'])
            or any(o['action'] in ('EXIT', 'REARM') for o in s['operations'])):
        raise ValueError('Campaign changed, unresolved or recovery already attempted')
    lots = [(i, l) for i, l in enumerate(s['lots']) if l['remaining']]
    if len(lots) != 1 or lots[0][1]['remaining'] != 1:
        raise ValueError('Expected exactly one remaining ZS share')
    index, lot = lots[0]
    positions = [p for p in native.positions() if p['symbol'] == 'ZS']
    if (len(positions) != 1 or positions[0]['side'] != 'long' or float(positions[0]['qty']) != 1
            or float(positions[0]['qty_available']) != 1):
        raise ValueError('Broker holding differs from the remaining lot')
    if native.open_orders('ZS'):
        raise ValueError('An open ZS order already exists; no duplicate protection')
    old = native.get(lot['stop_order_id'])
    if old['status'] not in ('canceled', 'cancelled') or float(old.get('filled_qty') or 0) != 0:
        raise ValueError('Original stop not confirmed canceled without fills')
    if float(positions[0]['current_price']) <= lot['stop']:
        raise ValueError('Frozen stop already breached; regular-hours close must be reviewed')
    return row, index, lot, old


def main(apply=False):
    from database.connection import get_sqlalchemy_engine
    from service.q051_paper.pipeline import make_broker
    from service.forward_pit.watcher_startup import restart_outdated_q051_service, ensure_watcher
    from ihm.services.pipeline_runner import pipeline_page_default_options
    from dataclasses import replace
    engine = get_sqlalchemy_engine(db_name='alpha_trade')
    if engine.url.database != 'alpha_trade':
        raise ValueError('US database required')
    repo, broker, cfg = make_broker(engine, 'default')
    if cfg.broker_mode != 'paper' or broker._client.base_url != 'https://paper-api.alpaca.markets':
        raise ValueError('Default PAPER broker required')
    if broker._client.is_market_open():
        raise ValueError('This overnight stop restoration is only for a closed market')
    store = WinnerCampaignStore(engine)
    native = NativeWinnerBroker(repo, broker, cfg)
    row, index, lot, old = inspect_state(store, native)
    print(json.dumps(dict(stage='PREVIEW', campaign=CAMPAIGN, account='default', symbol='ZS',
        quantity=1, frozen_stop=lot['stop'], due_open=row['state']['due_open'],
        broker_cancel_confirmed=old['canceled_at'], market_open=False)), flush=True)
    if not apply:
        return
    AUDIT.mkdir(parents=True, exist_ok=True)
    with (AUDIT/'claim.json').open('x', encoding='utf-8') as stream:
        json.dump(dict(started_at=datetime.now(UTC).isoformat(), campaign=CAMPAIGN), stream)
    restart_outdated_q051_service(repo, 'default', AUDIT)
    owner = 'zs-'+uuid.uuid4().hex[:29]
    if not repo.acquire_execution_lock(account_id='default', exec_run_id=owner):
        raise ValueError('Account operation active; no protection submission')
    try:
        row, index, lot, old = inspect_state(store, native)
        runtime = WinnerCampaignRuntime(store, repo, native, cfg, market=None, risk=None, lifecycle_only=True)
        runtime.state, runtime.version = row['state'], row['version']
        (AUDIT/'state-before.json').write_text(json.dumps(row, indent=2), encoding='utf-8')
        intent = make_intent(runtime.state, CAMPAIGN+'-deadline-stop-repair-20261208', quantity=1,
            side='sell', role=IntentRole.INITIAL_STOP, order_type='stop', stop=lot['stop'],
            parent=lot['parent_intent_id'])
        operation = runtime.reserve('REARM', intent, lot_index=index,
            reason='OVERNIGHT_PROTECTION_AFTER_INTERRUPTED_H10_CANCEL')
        # A lost response remains RESERVED for native exact-client-ID recovery.
        order = native.submit(runtime.state, intent)
        operation.update(status='SUBMITTED', broker_id=order.broker_order_id)
        runtime.save()
        runtime.reconcile()
        repaired = store.get(CAMPAIGN)
        raw = native.get(repaired['state']['lots'][index]['stop_order_id'])
        if raw['status'] not in LIVE or float(raw['qty']) != 1 or float(raw['stop_price']) != lot['stop']:
            raise ValueError('Restored protective stop not confirmed active')
        receipt = dict(stage='PROTECTION_RESTORED', at=datetime.now(UTC).isoformat(),
            campaign=CAMPAIGN, account='default', symbol='ZS', quantity=1,
            stop_price=lot['stop'], order_id=raw['id'], status=raw['status'],
            time_in_force=raw['time_in_force'], due_open_unchanged=repaired['state']['due_open'])
        (AUDIT/'restored.json').write_text(json.dumps(receipt, indent=2), encoding='utf-8')
        print(json.dumps(receipt), flush=True)
    finally:
        repo.release_execution_lock(account_id='default', exec_run_id=owner)
    options = replace(pipeline_page_default_options(trade_date=row['state']['signal_date']), account_id='default',
                      execution_mode='paper', q051_paper_enabled=True)
    result = ensure_watcher(engine, options, directory=AUDIT, stop_event=threading.Event())
    (AUDIT/'watcher.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result), flush=True)


def resume_observed_429():
    """One audited operator retry of the SAME broker key after actual HTTP429.

    This is not a generic UNKNOWN reset: preserve the reserved operation and
    look it up before considering any POST. A late server acceptance collides
    with the same client key, never creates a second protective order.
    """
    from database.connection import get_sqlalchemy_engine
    from service.q051_paper.pipeline import make_broker
    from service.forward_pit.watcher_startup import ensure_watcher
    from ihm.services.pipeline_runner import pipeline_page_default_options
    from dataclasses import replace
    engine = get_sqlalchemy_engine(db_name='alpha_trade')
    repo, broker, cfg = make_broker(engine, 'default')
    if engine.url.database != 'alpha_trade' or cfg.broker_mode != 'paper' or broker._client.is_market_open():
        raise ValueError('Closed-market default PAPER recovery only')
    native = NativeWinnerBroker(repo, broker, cfg)
    store = WinnerCampaignStore(engine)
    owner = 'zs-'+uuid.uuid4().hex[:29]
    if not repo.acquire_execution_lock(account_id='default', exec_run_id=owner):
        raise ValueError('Account operation active')
    try:
        row = store.get(CAMPAIGN)
        state = row['state']
        op = state['operations'][-1]
        if (state['account_id'] != 'default' or state['broker_mode'] != 'paper' or state['symbol'] != 'ZS'
                or state['due_open'] != '2026-12-07T14:30:00+00:00' or op['action'] != 'REARM'
                or op['status'] not in ('RESERVED', 'UNKNOWN') or op.get('broker_id')
                or op['intent']['submission_key'] != 'wp-f42212a112a51f8c8256d26e574028996d25'
                or any(o['action'] == 'EXIT' for o in state['operations'])):
            raise ValueError('Exact unconsumed HTTP429 recovery no longer applicable')
        intent = OrderIntent(**op['intent'])
        index = op['lot_index']
        lot = state['lots'][index]
        if lot['remaining'] != intent.qty or intent.qty != 1 or intent.stop_price != lot['stop'] or lot['stop'] != 193.09:
            raise ValueError('Frozen stop/quantity changed')
        raw = native.lookup(intent)
        if raw is None:
            holdings = [p for p in native.positions() if p['symbol'] == 'ZS']
            if (len(holdings) != 1 or holdings[0]['side'] != 'long' or float(holdings[0]['qty']) != 1
                    or float(holdings[0]['qty_available']) != 1 or native.open_orders('ZS')):
                raise ValueError('Holding or open-order state changed; do not repeat')
            proof = dict(at=datetime.now(UTC).isoformat(),previous_http_status=429,
                exact_client_order_id=intent.submission_key,lookup_absent=True,open_orders=0,
                quantity=1,stop_price=193.09,operation_history_preserved=True,
                authorization='User requested correction; single operator recovery of observed rate-limit rejection')
            with (AUDIT/'operator-429-retry.json').open('x',encoding='utf-8') as stream:
                json.dump(proof,stream,indent=2)
            order = native.submit(state, intent)
            op.update(status='SUBMITTED', broker_id=order.broker_order_id)
            store.save(state, row['version'])
        runtime = WinnerCampaignRuntime(store,repo,native,cfg,market=None,risk=None,lifecycle_only=True)
        current = store.get(CAMPAIGN)
        runtime.state,runtime.version = current['state'],current['version']
        runtime.reconcile()
        current = store.get(CAMPAIGN)
        raw = native.get(current['state']['lots'][index]['stop_order_id'])
        if raw['status'] not in LIVE or float(raw['qty']) != 1 or float(raw['stop_price']) != 193.09:
            raise ValueError('Protective stop not confirmed')
        receipt = dict(stage='PROTECTION_RESTORED',at=datetime.now(UTC).isoformat(),
            campaign=CAMPAIGN,symbol='ZS',quantity=1,stop_price=193.09,order_id=raw['id'],
            status=raw['status'],time_in_force=raw['time_in_force'],due_open_unchanged=current['state']['due_open'])
        (AUDIT/'restored.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
        print(json.dumps(receipt),flush=True)
    finally:
        repo.release_execution_lock(account_id='default',exec_run_id=owner)
    options = replace(pipeline_page_default_options(trade_date=state['signal_date']),
                      account_id='default',execution_mode='paper',q051_paper_enabled=True)
    result = ensure_watcher(engine,options,directory=AUDIT,stop_event=threading.Event())
    (AUDIT/'watcher.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result),flush=True)


if __name__ == '__main__':
    os.environ.pop('SSLKEYLOGFILE', None)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--apply', action='store_true')
    p.add_argument('--resume-observed-429', action='store_true')
    args = p.parse_args()
    if args.resume_observed_429:
        resume_observed_429()
    else:
        main(args.apply)
