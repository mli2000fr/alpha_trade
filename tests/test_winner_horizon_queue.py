from datetime import timedelta
from dataclasses import replace
from types import SimpleNamespace

import pytest

from execution_engine import winner_horizon_queue as queue
from execution_engine.order_intents import intent_to_alpaca_payload
from tests.test_winner_runtime import setup,tick,Broker


class QueuedBroker(Broker):
    def submit(self,state,intent):
        if intent.intent_role=='initial_stop':
            self.calls.append(intent)
            self.orders[intent.intent_id]=dict(id=intent.intent_id,status='new',type='stop',
                side='sell',qty=str(intent.qty),filled_qty='0',stop_price=intent.stop_price)
            return SimpleNamespace(broker_order_id=intent.intent_id)
        if intent.intent_role!='exit':
            return super().submit(state,intent)
        self.calls.append(intent)
        self.orders[intent.intent_id]=dict(id=intent.intent_id,client_order_id=intent.submission_key,
            status='accepted',type='market',side='sell',qty=str(intent.qty),filled_qty='0',
            time_in_force='day',extended_hours=False)
        if self.fail_post:
            self.fail_post=False
            raise TimeoutError('Accepted but response lost')
        return SimpleNamespace(broker_order_id=intent.intent_id)

    def open_orders(self,symbol):
        return [r for r in self.orders.values() if r['status'] not in
            ('filled','canceled','cancelled','expired','rejected')]

    def positions(self):
        return [dict(symbol='TEST',side='long',qty=self.position_quantity,
            qty_available=self.position_quantity)] if self.position_quantity else []


def held(horizon=10):
    cfg,store,repo,original=setup(horizon_sessions=horizon)
    tick(cfg,store,repo,original)
    broker=QueuedBroker();broker.__dict__.update(original.__dict__)
    state=store.rows()[0]['state']
    for lot in state['lots']:
        broker.orders[lot['stop_order_id']].update(side='sell',qty=str(lot['remaining']))
    from datetime import datetime
    due=datetime.fromisoformat(state['due_open'])
    return cfg,store,repo,broker,due


def run(parts,*,opening=None,now=None,**kwargs):
    cfg,store,repo,broker,due=parts
    opening=opening or due
    now=now or opening-timedelta(hours=10)
    calendar=SimpleNamespace(sessions=lambda *a:[SimpleNamespace(is_open=True,
        open_at_utc=opening,close_at_utc=opening+timedelta(hours=6,minutes=30))])
    return queue.queue_account(store,repo,broker,cfg,now=now,calendar=calendar,
        source_run_id='batch-test',max_cancel_wait=0,**kwargs)


def test_closed_market_queues_one_day_sell_at_open11_without_a_watcher():
    parts=held();cfg,store,repo,broker,due=parts
    result=run(parts)
    assert result['submitted']==1 and result['failed']==0
    assert result['items'][0]['quantity']==10 and result['next_open']==due.isoformat()
    op=store.rows()[0]['state']['operations'][-1]
    assert op['action']=='EXIT' and op['status']=='SUBMITTED' and op['execution_timing']=='NEXT_OPEN_DAY'
    payload=intent_to_alpaca_payload(broker.calls[-1],cfg)
    assert payload['side']=='sell' and payload['type']=='market' and payload['time_in_force']=='day'
    assert payload['position_intent']=='sell_to_close'
    assert 'extended_hours' not in payload
    repo.is_watcher_healthy.assert_not_called()
    assert run(parts)['already_queued']==1 and len(broker.calls)==2
    # A running watcher sees the SAME accepted EXIT; it cannot send another.
    tick(cfg,store,repo,broker,now=due+timedelta(minutes=1))
    assert len(broker.calls)==2


def test_next_batch_reconciles_fill_and_releases_campaign_without_watcher():
    parts=held();_,store,_,broker,due=parts
    run(parts)
    op=store.rows()[0]['state']['operations'][-1]
    broker.orders[op['broker_id']].update(status='filled',filled_qty='10',filled_avg_price='105')
    broker.position_quantity=0
    assert run(parts)['submitted']==0 and not store.rows()
    assert store.rows(active_only=False)[0]['state']['status']=='CLOSED'


@pytest.mark.parametrize('horizon',[5,10,15,20])
def test_uses_frozen_horizon_and_never_queues_before_due(horizon):
    parts=held(horizon);due=parts[-1]
    result=run(parts,opening=due-timedelta(days=1))
    assert result['submitted']==0 and len(parts[3].calls)==1
    result=run(parts)
    assert result['items'][0]['horizon_sessions']==horizon


def test_open_market_is_skipped_instead_of_accidentally_selling_immediately():
    parts=held();result=run(parts,now=parts[-1]+timedelta(minutes=1))
    assert result['status']=='SKIPPED_MARKET_OPEN' and len(parts[3].calls)==1


def test_manual_sell_blocks_without_cancelling_existing_protection():
    parts=held();_,store,_,broker,_=parts
    stop=store.rows()[0]['state']['lots'][0]['stop_order_id']
    broker.orders['manual']=dict(id='manual',status='new',side='sell',type='limit',qty='1',filled_qty='0')
    result=run(parts)
    assert result['failed']==1 and result['submitted']==0
    assert broker.orders[stop]['status']=='new' and len(broker.calls)==1


def test_lost_response_never_reposts_the_same_sell():
    parts=held();broker=parts[3];broker.fail_post=True
    assert run(parts)['failed']==1
    assert run(parts)['already_queued']==1
    assert len(broker.calls)==2


def test_async_cancellation_is_not_permission_to_sell():
    parts=held();broker=parts[3]
    def cancel(identifier):
        broker.orders[identifier]['status']='pending_cancel'
        return broker.orders[identifier]
    broker.cancel=cancel
    result=run(parts)
    assert result['failed']==1 and len(broker.calls)==1
    # Confirmation arriving later allows the next batch to resume safely.
    broker.cancel=Broker.cancel.__get__(broker)
    assert run(parts)['submitted']==1


def test_recovery_does_not_repeat_uncertain_deadline_cancellation():
    parts=held()
    broker=parts[3]
    canceled=[]
    def cancel(identifier):
        canceled.append(identifier)
        broker.orders[identifier]['status']='pending_cancel'
        return broker.orders[identifier]
    broker.cancel=cancel
    assert run(parts)['failed']==1
    assert len(canceled)==1
    assert run(parts,recovery=True)['failed']==1
    assert len(canceled)==1 and len(broker.calls)==1


def test_account_lock_and_live_mode_prevent_any_submission():
    parts=held();parts[2].acquire_execution_lock.return_value=False
    assert run(parts)['status']=='BLOCKED_ACCOUNT_LOCK' and len(parts[3].calls)==1
    cfg,store,repo,broker,due=parts
    with pytest.raises(ValueError,match='PAPER'):
        run((replace(cfg,broker_mode='live'),store,repo,broker,due))


def test_queue_switch_requires_an_explicit_boolean():
    assert not queue.enabled({}) and queue.enabled({'horizon_exit_queue_enabled':True})
    for value in ('true',1,None):
        with pytest.raises(ValueError):queue.enabled({'horizon_exit_queue_enabled':value})


def test_failure_before_sell_restores_confirmed_canceled_stop(monkeypatch):
    parts=held();_,store,_,broker,_=parts
    original=broker.positions
    calls=[]
    def positions():
        calls.append(True)
        if len(calls)==1:raise OSError('Temporary broker read failure after cancel')
        return original()
    broker.positions=positions
    result=run(parts)
    assert result['failed']==1 and result['submitted']==0
    assert result['items'][0]['protection_recovery']=='STOPS_RESTORED:1'
    state=store.rows()[0]['state']
    assert broker.orders[state['lots'][0]['stop_order_id']]['status']=='new'
    assert not any(o['action']=='EXIT' for o in state['operations'])


@pytest.mark.parametrize('change',[dict(side='buy'),dict(broker_mode='live'),dict(qty=.5),dict(intent_role='entry')])
def test_queued_close_payload_cannot_open_another_position(change):
    parts=held();run(parts)
    with pytest.raises(ValueError):
        intent_to_alpaca_payload(replace(parts[3].calls[-1],**change),parts[0])


def test_opening_during_submission_records_fill_instead_of_another_exit():
    parts=held();_,store,_,broker,_=parts
    submit=broker.submit
    def immediate_fill(state,intent):
        order=submit(state,intent)
        if intent.intent_role=='exit':
            broker.orders[order.broker_order_id].update(status='filled',filled_qty=str(intent.qty),filled_avg_price='105')
            broker.position_quantity-=intent.qty
        return order
    broker.submit=immediate_fill
    result=run(parts)
    assert result['submitted']==1 and result['failed']==0 and result['items'][0]['status']=='FILLED'
    assert not store.rows() and len(broker.calls)==2
