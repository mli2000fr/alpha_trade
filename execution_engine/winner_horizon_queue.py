"""Broker-resident next-session exits after the US batch, PAPER only.

Uses each Winner campaign's actual-fill due_open, canonical account lock and
the SAME durable EXIT intent as the watcher. No new buy, no live account and
no blind POST retry. Missing/unresolved state never authorizes another sell.
"""
from datetime import UTC, datetime, timedelta
import json
import logging
from pathlib import Path
import time
import uuid
from zoneinfo import ZoneInfo

from common.winner_pyramiding import aware
from execution_engine.winner_runtime import WinnerCampaignRuntime, LIVE
from execution_engine.winner_broker import make_intent
from execution_engine.models import IntentRole

LOG=logging.getLogger(__name__)


def enabled(policy):
    value=policy.get('horizon_exit_queue_enabled',False)
    if type(value) is not bool:
        raise ValueError('us_pipeline.horizon_exit_queue_enabled : booléen requis')
    return value


def next_regular_open(calendar,now):
    today=now.astimezone(ZoneInfo('America/New_York')).date()
    sessions=[s for s in calendar.sessions(today,today+timedelta(days=14)) if s.is_open]
    if any(s.open_at_utc<=now<s.close_at_utc for s in sessions):
        return None  # DAY market would execute immediately during RTH.
    openings=[s.open_at_utc for s in sessions if s.open_at_utc>now]
    if not openings:
        raise ValueError('Prochaine ouverture US officielle introuvable')
    return min(openings)


def flatten_orders(rows):
    result=[]
    for row in rows:
        result.append(row)
        result.extend(flatten_orders(row.get('legs') or []))
    return result


def require_no_other_sells(runtime):
    known={lot.get(key) for lot in runtime.state['lots'] for key in ('stop_order_id','tp_order_id') if lot.get(key)}
    for order in flatten_orders(runtime.broker.open_orders(runtime.state['symbol'])):
        if (order.get('side')=='sell' and order.get('status') not in ('filled','canceled','cancelled','expired','rejected')
                and order.get('id') not in known):
            raise ValueError('Ordre de vente déjà présent chez Alpaca : '+str(order.get('id')))


def restore_confirmed_cancels(runtime):
    """Keep canceled lots protected if failure occurred BEFORE a sell intent.

    Never add a stop against a possibly accepted sell or unresolved operation.
    Native REARM reserves its identity before POST and handles lost responses.
    """
    if runtime.pending() or any(o['action']=='EXIT' for o in runtime.state['operations']):
        return 'BROKER_RECONCILIATION_REQUIRED'
    restored=0
    for index,lot in enumerate(runtime.state['lots']):
        if not lot['remaining'] or not lot.get('stop_order_id'):
            continue
        raw=runtime.broker.get(lot['stop_order_id'])
        runtime.apply_lot_sale(lot,raw)
        runtime.save()
        if not lot['remaining'] or raw.get('status') not in ('canceled','cancelled'):
            continue
        require_no_other_sells(runtime)
        own=next((p for p in runtime.broker.positions() if p['symbol']==runtime.state['symbol']),None)
        if (own is None or own['side']!='long' or float(own.get('qty_available',0))<lot['remaining']):
            raise ValueError('Quantité disponible insuffisante pour rétablir le stop')
        stop=make_intent(runtime.state,runtime.state['campaign_id']+'-queue-rearm-'+str(len(runtime.state['operations'])),
            quantity=lot['remaining'],side='sell',role=IntentRole.INITIAL_STOP,order_type='stop',
            stop=lot['stop'],parent=lot['parent_intent_id'])
        operation=runtime.reserve('REARM',stop,lot_index=index,reason='QUEUE_FAILED_BEFORE_SELL')
        submitted=runtime.broker.submit(runtime.state,stop)
        operation.update(status='SUBMITTED',broker_id=submitted.broker_order_id)
        runtime.save()
        runtime.reconcile()
        confirmed=runtime.broker.get(lot['stop_order_id'])
        if confirmed.get('status') not in LIVE:
            raise ValueError('Rétablissement du stop non confirmé')
        restored+=1
    return 'STOPS_RESTORED:'+str(restored)


def queue_account(store,repo,broker,config,*,now,calendar,source_run_id,max_cancel_wait=30,sleep=time.sleep,
                  recovery=False):
    """Ports are explicit for offline race/idempotency tests."""
    now=aware(now)
    if config.broker_mode!='paper' or config.market_code!='US_EQ':
        raise ValueError('Sorties différées réservées au PAPER US')
    account=config.resolved_account_id
    result=dict(account_id=account,status='COMPLETED',submitted=0,already_queued=0,failed=0,items=[])
    upcoming=next_regular_open(calendar,now)
    if upcoming is None:
        return dict(result,status='SKIPPED_MARKET_OPEN')
    result['next_open']=upcoming.isoformat()
    owner='hq-'+uuid.uuid4().hex[:29]
    if not repo.acquire_execution_lock(account_id=account,exec_run_id=owner):
        return dict(result,status='BLOCKED_ACCOUNT_LOCK',failed=1)
    try:
        for candidate in store.rows(account,'paper'):
            state=candidate['state']
            if state['status'] in ('CLOSED','EXPIRED','CANCELED'):
                continue
            runtime=WinnerCampaignRuntime(store,repo,broker,config,market=None,risk=None,now=now,lifecycle_only=True)
            row=store.get(state['campaign_id'])
            runtime.state,runtime.version=row['state'],row['version']
            item=dict(symbol=state['symbol'],campaign_id=state['campaign_id'])
            cancellation_started=False
            try:
                if runtime.state['account_id']!=account or runtime.state['broker_mode']!='paper':
                    raise ValueError('Identité compte/campagne incohérente')
                runtime.reconcile()  # Confirm actual fills/existing EXIT before acting.
                state=runtime.state
                if state['lots'] and not any(l['remaining'] for l in state['lots']) and not runtime.pending():
                    state['status']='CLOSED'
                    runtime.save()
                    continue
                if not state.get('due_open') or not any(l['remaining'] for l in state['lots']):
                    continue
                if aware(state['due_open'])>upcoming:
                    continue
                item.update(due_open=state['due_open'],horizon_sessions=state['policy']['horizon_sessions'])
                exits=[o for o in state['operations'] if o['action']=='EXIT']
                if exits:
                    operation=exits[-1]
                    if operation['status']=='SUBMITTED':
                        item.update(status='ALREADY_QUEUED',order_id=operation.get('broker_id'))
                        result['already_queued']+=1
                        result['items'].append(item)
                        continue
                    raise ValueError('Sortie déjà tentée ou ambiguë ; aucun second ordre automatique')
                if runtime.pending() or state.get('manual_review'):
                    raise ValueError('Opération non résolue ; rapprochement broker requis avant sortie')
                if recovery and (state.get('deadline_queue_request') or state.get('deadline_cancel_started_at')):
                    raise ValueError('Annulation échéance déjà engagée ; rapprochement requis pour cette campagne')
                require_no_other_sells(runtime)  # Includes manual/external sells.
                # Save the reason before any cancellation; keep original due_open.
                state['deadline_queue_request']=dict(source_run_id=source_run_id,
                    requested_at=now.isoformat(),next_open=upcoming.isoformat())
                runtime.save()
                cancellation_started=True
                deadline=time.monotonic()+max_cancel_wait
                while True:
                    try:
                        runtime.submit_deadline_exit(validity=None,timing='NEXT_OPEN_DAY',queued_open=upcoming)
                        break
                    except ValueError as exc:
                        if str(exc) not in ('Deadline cancel unconfirmed; selling forbidden',
                            'Available broker quantity does not cover queued horizon exit') or time.monotonic()>=deadline:
                            raise
                        sleep(1)
                exits=[o for o in runtime.state['operations'] if o['action']=='EXIT']
                if not exits:
                    if not any(l['remaining'] for l in runtime.state['lots']) and not runtime.pending():
                        runtime.state['status']='CLOSED'
                        runtime.save()
                    item.update(status='CLOSED_DURING_CANCEL',quantity=0)
                else:
                    operation=exits[-1]
                    raw=broker.get(operation['broker_id'])
                    if (raw.get('status') not in LIVE|{'filled'} or raw.get('side')!='sell'
                            or raw.get('type')!='market' or raw.get('time_in_force')!='day'
                            or raw.get('extended_hours') not in (False,None)):
                        raise ValueError('Alpaca n’a pas confirmé la vente DAY pour la prochaine séance')
                    if raw.get('status')=='filled':
                        runtime.reconcile()
                        if not any(l['remaining'] for l in runtime.state['lots']) and not runtime.pending():
                            runtime.state['status']='CLOSED'
                            runtime.save()
                    item.update(status='FILLED' if raw.get('status')=='filled' else 'QUEUED',quantity=operation['intent']['qty'],
                        order_id=operation['broker_id'],next_open=upcoming.isoformat())
                    result['submitted']+=1
                result['items'].append(item)
            except Exception as exc:
                result['failed']+=1
                item.update(status='BLOCKED',reason=str(exc)[:400])
                if cancellation_started:
                    try:
                        item['protection_recovery']=restore_confirmed_cancels(runtime)
                    except Exception as recovery_error:
                        item['protection_recovery']='FAILED: '+str(recovery_error)[:300]
                result['items'].append(item)
                LOG.exception('Sortie échéance non confirmée account=%s symbol=%s',account,item['symbol'])
    finally:
        repo.release_execution_lock(account_id=account,exec_run_id=owner)
    if result['failed']:
        result['status']='COMPLETED_WITH_WARNINGS'
    return result


def run(engine,account_id,*,source_run_id,directory,dry_run=False,recovery=False):
    if engine.dialect.name=='mysql' and engine.url.database!='alpha_trade':
        raise ValueError('Sorties différées réservées à alpha_trade US')
    from service.forward_pit.us_pipeline import require_paper_account
    require_paper_account(account_id)
    from execution_engine.winner_campaign_store import WinnerCampaignStore
    store=WinnerCampaignStore(engine)
    if not store.exists():
        return dict(status='NO_CAMPAIGN_TABLE',account_id=account_id,submitted=0,failed=0)
    if dry_run:
        return dict(status='DRY_RUN',account_id=account_id,submitted=0,failed=0)
    from service.q051_paper.pipeline import make_broker
    from execution_engine.winner_broker import NativeWinnerBroker
    from common.market_calendar import get_market_calendar
    repo,adapter,config=make_broker(engine,account_id)
    native=NativeWinnerBroker(repo,adapter,config)
    if native.market_open():
        return dict(status='SKIPPED_MARKET_OPEN',account_id=account_id,submitted=0,failed=0)
    result=queue_account(store,repo,native,config,now=datetime.now(UTC),
        calendar=get_market_calendar('US_EQ',allow_us_weekday_fallback=False),source_run_id=source_run_id,
        recovery=recovery)
    target=Path(directory)/'horizon_exits'
    target.mkdir(parents=True,exist_ok=True)
    path=target/(account_id+'-'+uuid.uuid4().hex[:8]+'.json')
    path.write_text(json.dumps(result,indent=2),encoding='utf-8')
    LOG.info('Après étape12 — sorties échéance compte=%s statut=%s envoyés=%s déjà_en_attente=%s échecs=%s journal=%s',
             account_id,result['status'],result['submitted'],result.get('already_queued',0),result['failed'],path)
    for item in result.get('items',[]):
        LOG.info('Sortie échéance %s %s quantité=%s ordre=%s motif=%s',item['symbol'],item['status'],
                 item.get('quantity'),item.get('order_id'),item.get('reason',''))
    return result
