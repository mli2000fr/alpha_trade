from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock

import pandas as pd
import pytest
from sqlalchemy import create_engine

from common.q051_paper import execution_config, profile_scope, settings
from common.winner_pyramiding import add_fill
from execution_engine.winner_broker import make_intent
from execution_engine.winner_campaign_store import WinnerCampaignStore
from execution_engine.winner_plans import stage_targets
from execution_engine.winner_runtime import WinnerCampaignRuntime
from service.q051_paper import mixed, mixed_orders
from tests.test_q051_paper_profile import NOW, ExecutionTarget, context, risk_fixture
from tests.test_winner_runtime import Broker


def test_switch_is_independent_and_strict():
    profile = dict(enabled=True)
    raw = dict(us_pipeline=dict(p2_p4=profile, virtual_portfolios=dict(p2_p4_mixed_enabled=False)))
    assert settings(raw)['mixed_protection_enabled']
    profile['mixed_protection_enabled'] = False
    assert not settings(raw)['mixed_protection_enabled']
    profile['mixed_protection_enabled'] = 'false'
    with pytest.raises(ValueError):
        settings(raw)
    assert not settings(dict(us_pipeline=dict(p4=dict(enabled=True))))['mixed_protection_enabled']


def test_history_ignores_future_and_incomplete_stops(monkeypatch):
    days = pd.bdate_range('2026-10-05', periods=12)
    broker = MagicMock()
    broker._client.get_portfolio_history.return_value = dict(
        timestamp=[int(d.timestamp()) for d in days.tz_localize('America/New_York')],
        equity=[100]*10+[95, 120])
    monkeypatch.setattr(mixed, 'load_daily_close_series', lambda *a: pd.Series(100., index=days))
    dates = list(days.date[:-1])
    assert not mixed._signal(None, broker, dates, [True]*9)[0]
    assert mixed._signal(None, broker, dates, [True]*6+[False]*4)[0]


def test_risk_scales_only_the_selected_accounts_weights(tmp_path, monkeypatch):
    with profile_scope(mixed.PROFILE):
        pipeline, engine, repo, broker, folder, selection = risk_fixture(tmp_path, monkeypatch)
        selection.update(mixed_protection_enabled=True, pilot_sha256='abc')
        monkeypatch.setattr('service.q051_paper.pilot.validate', lambda *a: {'TEST': .2})
        monkeypatch.setattr(mixed, 'decision', lambda *a: dict(active=True, changes=[]))
        result = pipeline.risk(engine, folder, selection, 'default', NOW.date())
        assert result['decisions'][0]['shares'] == 6
        selection['mixed_protection_enabled'] = False
        assert pipeline.risk(engine, folder, selection, 'other', NOW.date())['decisions'][0]['shares'] == 8


def test_exits_use_final_fills_once_per_account(tmp_path, monkeypatch):
    _, engine, *_ = risk_fixture(tmp_path, monkeypatch)
    with engine.begin() as conn:
        conn.exec_driver_sql('ALTER TABLE execution_broker_fills ADD COLUMN broker_order_id TEXT')
        conn.exec_driver_sql('ALTER TABLE execution_broker_fills ADD COLUMN exec_run_id TEXT')
        conn.exec_driver_sql("INSERT INTO execution_runs VALUES ('a','paper')")
        for oid, hour in [('stop',12), ('stop',13), ('exit',14), ('trim',15)]:
            conn.exec_driver_sql("INSERT INTO execution_broker_fills (exec_run_id,account_id,broker_order_id,fill_timestamp) "
                                 "VALUES ('a','default',?,?)", (oid, f'2026-10-16 {hour}:00:00'))
    state = dict(status='CLOSED', campaign_id='one', lots=[dict(sell_seen=dict(stop=2,exit=2,trim=4))],
                 operations=[dict(broker_id='stop',action='PROTECT'), dict(broker_id='exit',action='EXIT'),
                             dict(broker_id='trim',action='MIXED_TRIM')])
    assert mixed._exits(engine, 'default', [state], NOW) == [False]
    with pytest.raises(ValueError, match='rapprochées'):
        mixed._exits(engine, 'other', [state], NOW)


class Paper(Broker):
    def market_open(self):
        return True

    def open_orders(self, symbol):
        return [o for o in self.orders.values() if o['status'] == 'new']

    def positions(self):
        reserved = sum(o['qty'] for o in self.open_orders('TEST'))
        return [dict(symbol='TEST', side='long', qty=self.position_quantity,
                     current_price=self.price, qty_available=self.position_quantity-reserved)]

    def protect(self, state, lot, parent, *, tp_intent, stop_intent):
        result = super().protect(state, lot, parent, tp_intent=tp_intent, stop_intent=stop_intent)
        self.orders[stop_intent.intent_id].update(side='sell', symbol='TEST', qty=stop_intent.qty)
        return result

    def reduce_stop(self, state, lot, intent):
        old = self.orders[lot['stop_order_id']]
        self.orders[intent.intent_id] = dict(old, qty=intent.qty, id=intent.intent_id)
        old.update(status='replaced')
        return self.orders[intent.intent_id]


@pytest.fixture
def campaign(monkeypatch):
    monkeypatch.setattr(mixed, 'require_paper', lambda *a: None)
    monkeypatch.setattr(mixed_orders, 'require_paper', lambda *a: None)
    monkeypatch.setattr(mixed_orders, 'settings', lambda: dict(mixed_protection_enabled=True))
    monkeypatch.setattr('common.q051_paper.settings', lambda: dict(enabled=True))
    cfg = execution_config('default', mixed.PROFILE, entry_time_in_force='day', exit_time_in_force='day')
    store = WinnerCampaignStore(create_engine('sqlite://'))
    target = ExecutionTarget('risk', NOW.date(), 'TEST', 8, 100., .2, 'Technology',
                             .7, 'pilot', None, risk_budget_dollars=50., side='long')
    stage_targets(store, [target], cfg, 'exec', now=NOW)
    broker = Paper()
    broker.position_quantity, broker.price = 8, 98.
    broker.client = MagicMock(account_id='default', broker_mode='paper')
    broker.broker = MagicMock()
    broker.client.get_asset.return_value = dict(tradable=True, status='active', marginable=True)
    opening = datetime(2026,10,20,13,30,tzinfo=UTC)
    rt = WinnerCampaignRuntime(store, MagicMock(), broker, cfg, market=MagicMock(), risk=None, now=opening)
    row = store.rows()[0]
    rt.state, rt.version = row['state'], row['version']
    intent = make_intent(rt.state, 'parent', quantity=8, price=100.)
    rt.reserve('ENTRY', intent)['status'] = 'DONE'
    add_fill(rt.state, parent_id='fragment', quantity=8, price=100., filled_at=opening-timedelta(days=1))
    rt.state['lots'][0].update(parent_intent_id=intent.intent_id, sell_seen={}, last_bar_end=None)
    rt.protect()
    return rt


def transition(rt, monkeypatch, active):
    monkeypatch.setattr(mixed, '_signal', lambda *a: (active, {}))
    ctx = dict(account_id='default', broker_mode='paper', signal_day=rt.now.date()-timedelta(days=1),
               captured_at=rt.now-timedelta(hours=10), reference_closes={'TEST':98.})
    plan = mixed.decision(rt.store.engine, rt.broker, ctx)
    mixed.arm(rt.store, 'default', plan, str(rt.now.date()), [])
    return plan


def test_trim_restore_restart_and_protection(campaign, monkeypatch):
    rt = campaign
    due = rt.state['due_open']
    assert transition(rt, monkeypatch, True)['changes'][0]['change'] == -4
    assert transition(rt, monkeypatch, True)['changes'] == []
    for _ in range(2):
        assert not rt.run(rt.store.rows())['winner_failures']
    assert rt.broker.position_quantity == 4 and rt.state['mixed_sold'] == 4
    assert rt.broker.positions()[0]['qty_available'] == 0
    rt.now += timedelta(days=1)
    rt.clock = lambda: rt.now
    assert transition(rt, monkeypatch, False)['changes'][0]['change'] == 4
    rt.market.with_quote.return_value = dict(ask=98.,bid=97.99,quote_time=rt.now)
    ctx = context(positions=[dict(symbol='TEST', side='long', quantity=4, mark=98.)])
    ctx.update(raw_account=dict(cash=300.), captured_at=rt.now)
    monkeypatch.setattr('service.q051_paper.risk.capture',lambda *a,**kw: ctx)
    monkeypatch.setattr('service.q051_paper.risk.complete_context',lambda c,*a:c)
    for _ in range(2):
        assert not rt.run(rt.store.rows())['winner_failures']
    assert rt.broker.position_quantity == 7 and rt.state['mixed_sold'] == 1
    assert rt.state['due_open'] == due and rt.state['initial_filled_quantity'] == 8
    assert [o['stop_price'] for o in rt.broker.open_orders('TEST')] == [95.,95.]
    assert rt.broker.positions()[0]['qty_available'] == 0


def test_lost_sale_response_never_reposts(campaign, monkeypatch):
    rt = campaign
    transition(rt, monkeypatch, True)
    rt.broker.fail_post = True
    assert rt.run(rt.store.rows())['winner_failures'] == 1
    resumed = WinnerCampaignRuntime(rt.store, rt.repo, rt.broker, rt.config, market=rt.market, risk=None, now=rt.now)
    assert not resumed.run(rt.store.rows())['winner_failures']
    assert resumed.state['mixed_sold'] == 4 and len(rt.broker.calls) == 1


@pytest.mark.parametrize('field,value', [('broker_mode','live'), ('account_id','other')])
def test_mismatched_client_never_releases_stop(campaign, monkeypatch, field, value):
    rt = campaign
    transition(rt, monkeypatch, True)
    setattr(rt.broker.client, field, value)
    assert rt.run(rt.store.rows())['winner_failures'] == 1
    assert rt.broker.open_orders('TEST')[0]['qty'] == 8 and not rt.broker.calls


def test_opening_stop_has_priority(campaign, monkeypatch):
    rt = campaign
    transition(rt, monkeypatch, True)
    rt.broker.open_orders('TEST')[0].update(status='filled', filled_qty='8', filled_avg_price='94')
    assert not rt.run(rt.store.rows())['winner_failures']
    assert rt.state['status'] == 'CLOSED' and not rt.broker.calls


def test_partial_sale_reprotects_unsold_shares(campaign, monkeypatch):
    rt = campaign
    transition(rt, monkeypatch, True)
    submit = rt.broker.submit
    def partial(state, intent):
        order = submit(state, intent)
        rt.broker.orders[intent.intent_id].update(status='canceled', filled_qty='2')
        rt.broker.position_quantity += 2
        return order
    monkeypatch.setattr(rt.broker, 'submit', partial)
    assert not rt.run(rt.store.rows())['winner_failures']
    assert rt.state['mixed_sold'] == 2 and rt.broker.position_quantity == 6
    assert rt.broker.positions()[0]['qty_available'] == 0


def test_no_targets_still_arms_existing_campaign(campaign, tmp_path, monkeypatch):
    rt = campaign
    with profile_scope(mixed.PROFILE):
        p, engine, repo, broker, folder, selection = risk_fixture(tmp_path, monkeypatch)
        selection.update(mixed_protection_enabled=True, pilot_sha256='abc', selected=[])
        frame = pd.read_parquet(folder/'selection.parquet')
        frame['selected'] = False
        frame.to_parquet(folder/'selection.parquet')
        monkeypatch.setattr('service.q051_paper.pilot.validate', lambda *a: {})
        monkeypatch.setattr('execution_engine.winner_plans.require_campaign_watcher',lambda *a:None)
        monkeypatch.setattr('execution_engine.winner_campaign_store.WinnerCampaignStore', lambda e:rt.store)
        change = dict(campaign_id=rt.state['campaign_id'], symbol='TEST', held=8, change=-4)
        plan = dict(day='2026-10-19', active=True, opening=rt.now.isoformat(), changes=[change])
        monkeypatch.setattr(mixed, 'decision', lambda *a: plan)
        assert p.risk(engine, folder, selection, 'default', NOW.date())['targets'] == 0
        report = p.execute(engine, folder, selection, 'default', NOW.date())
        assert report['submitted'] == 0 and rt.store.rows()[0]['state']['mixed_plan']['change'] == -4
