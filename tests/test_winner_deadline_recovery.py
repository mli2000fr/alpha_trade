"""Resume due-open exits across async cancellations; never duplicate a sell."""
from datetime import datetime, timedelta

import pytest

from tests.test_winner_runtime import setup, tick


def held():
    cfg, store, repo, broker = setup()
    tick(cfg, store, repo, broker)
    state = store.rows()[0]['state']
    due = datetime.fromisoformat(state['due_open'])
    return cfg, store, repo, broker, state, due


@pytest.mark.parametrize('raced_fill', [0, 4, 10])
def test_async_cancel_restart_accounts_for_raced_fills_and_submits_once(raced_fill):
    cfg, store, repo, broker, state, due = held()
    stop_id = state['lots'][0]['stop_order_id']
    original_cancel = broker.cancel
    def cancel(identifier):
        persisted = store.get(state['campaign_id'])['state']
        assert persisted['deadline_cancel_started_at']
        raw = broker.orders[identifier]
        raw.update(status='pending_cancel', filled_qty=str(raced_fill), filled_avg_price='95')
        broker.position_quantity -= raced_fill
        return raw
    broker.cancel = cancel
    result = tick(cfg, store, repo, broker, now=due+timedelta(seconds=5))
    assert result['winner_failures'] == 1 and len(broker.calls) == 1
    assert store.rows()[0]['state']['lots'][0]['remaining'] == 10-raced_fill
    broker.orders[stop_id]['status'] = 'filled' if raced_fill == 10 else 'canceled'
    broker.cancel = original_cancel
    tick(cfg, store, repo, broker, now=due+timedelta(seconds=35))
    exits = [c for c in broker.calls if c.intent_role == 'exit']
    assert len(exits) == (0 if raced_fill == 10 else 1)
    if exits:
        assert exits[0].qty == 10-raced_fill
    tick(cfg, store, repo, broker, now=due+timedelta(seconds=65))
    assert broker.position_quantity == 0 and not store.rows()
    assert len([c for c in broker.calls if c.intent_role == 'exit']) == len(exits)


def test_legacy_canceled_stop_at_overdue_regular_session_can_close_without_fake_history():
    cfg, store, repo, broker, state, due = held()
    broker.orders[state['lots'][0]['stop_order_id']]['status'] = 'canceled'
    # Models the old interrupted campaign: no transition metadata existed.
    assert 'deadline_cancel_started_at' not in state
    result = tick(cfg, store, repo, broker, now=due+timedelta(minutes=1))
    assert result['winner_exits_submitted'] == 1 and broker.calls[-1].qty == 10


@pytest.mark.parametrize('fault', ['before_due', 'after_close', 'rejected', 'expired', 'holding_mismatch'])
def test_recovery_keeps_protection_time_and_quantity_guards(fault):
    cfg, store, repo, broker, state, due = held()
    broker.orders[state['lots'][0]['stop_order_id']]['status'] = fault if fault in ('rejected', 'expired') else 'canceled'
    when = due+timedelta(minutes=1)
    if fault == 'before_due':
        when = due-timedelta(days=1)
    elif fault == 'after_close':
        when = due+timedelta(hours=12)
    elif fault == 'holding_mismatch':
        broker.position_quantity = 9
    result = tick(cfg, store, repo, broker, now=when)
    assert result['winner_failures'] == 1
    assert not [c for c in broker.calls if c.intent_role == 'exit']


def test_one_confirmed_cancel_does_not_authorize_sale_while_second_leg_is_pending():
    cfg, store, repo, broker, state, due = held()
    row = store.get(state['campaign_id'])
    row['state']['lots'][0]['tp_order_id'] = 'test-tp'
    store.save(row['state'], row['version'])
    broker.orders['test-tp'] = dict(id='test-tp', status='new', filled_qty='0')
    original_cancel = broker.cancel
    def cancel(identifier):
        if identifier == 'test-tp':
            broker.orders[identifier]['status'] = 'pending_cancel'
            return broker.orders[identifier]
        return original_cancel(identifier)
    broker.cancel = cancel
    tick(cfg, store, repo, broker, now=due+timedelta(seconds=5))
    tick(cfg, store, repo, broker, now=due+timedelta(seconds=35))
    assert len(broker.calls) == 1
    broker.orders['test-tp']['status'] = 'canceled'
    broker.cancel = original_cancel
    result = tick(cfg, store, repo, broker, now=due+timedelta(seconds=65))
    assert result['winner_exits_submitted'] == 1 and len(broker.calls) == 2


def test_lost_exit_response_reconciles_exact_order_without_second_sell():
    cfg, store, repo, broker, state, due = held()
    broker.orders[state['lots'][0]['stop_order_id']]['status'] = 'canceled'
    broker.fail_post = True
    tick(cfg, store, repo, broker, now=due+timedelta(minutes=1))
    tick(cfg, store, repo, broker, now=due+timedelta(minutes=2))
    assert not store.rows() and broker.position_quantity == 0
    assert len([c for c in broker.calls if c.intent_role == 'exit']) == 1
