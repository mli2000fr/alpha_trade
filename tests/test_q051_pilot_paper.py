"""Paper pilot routing and causal sizing, with no external service calls."""
from copy import deepcopy
from dataclasses import replace
from datetime import date
import json

import numpy as np
import pandas as pd
import pytest

from common.q051_paper import (PILOT_IDS, PILOT_MODES, settings, profile_scope,
    execution_config, reference, risk_config, validate_frozen, pipeline_options)
from service.q051_paper import pilot, risk


def test_pilots_exclusive_and_disabled_by_default():
    for key in PILOT_IDS:
        assert not settings({'us_pipeline':{key:{}}})['enabled']
        with pytest.raises(ValueError,match='booléen'):
            settings({'us_pipeline':{key:dict(enabled='false')}})
        with pytest.raises(ValueError,match='seul profil'):
            settings({'us_pipeline':{key:dict(enabled=True),'b_anti_sl_reference':dict(enabled=True)}})
    with pytest.raises(ValueError,match='seul profil'):
        settings({'us_pipeline':{key:dict(enabled=True) for key in PILOT_IDS}})


@pytest.mark.parametrize('key',list(PILOT_IDS))
def test_pilot_reaches_all_stages_and_freezes_the_right_profile(monkeypatch,key):
    from ihm.services.pipeline_runner import PipelineLaunchOptions,build_pipeline_command
    monkeypatch.setattr('common.q051_paper.require_paper',lambda *a:None)
    policy = {key:dict(enabled=True,model_batch_id='test-model')}
    opts = pipeline_options(PipelineLaunchOptions(execution_mode='paper',account_id='default',
                            trade_date='2026-12-08'),policy)
    pid = PILOT_IDS[key]
    assert opts.q051_profile_id==pid
    assert settings({'us_pipeline':policy})['entry_time_in_force']=='day'
    for account in ('default','test1','test2'):
        for stage in ('ml_predict','risk_management','execution'):
            cmd = build_pipeline_command(stage,replace(opts,account_id=account))
            assert cmd[cmd.index('--profile-id')+1]==pid
            assert cmd[cmd.index('--run-id')+1]==opts.q051_run_id
    with profile_scope(pid):
        cfg = execution_config('default',entry_time_in_force='day',exit_time_in_force='day')
        ref = validate_frozen(cfg.paper_strategy_profile)
        assert ref['pilot']['sizing']==PILOT_MODES[key] and ref['pilot']['capital']==100000.
        assert ref['selection']['apply_anti_sl'] is False
        assert ref['winner']['confirmation_bars']==0 and ref['winner']['horizon_sessions']==10
        assert ref['winner']['stop_loss_pct']==.05
        assert risk_config(4000).max_positions==5 and risk_config(4000).max_long_positions==5
        with pytest.raises(ValueError,match='PAPER'):
            replace(cfg,broker_mode='live')
        bad = deepcopy(ref)
        bad['pilot']['weight']=1.
        with pytest.raises(ValueError,match='figé'):
            validate_frozen(bad)
    assert 'pilot' not in reference()


def test_quantity_applies_one_weight_and_caps_held_and_pending():
    c=dict(equity=4000.,available_buying_power=8000.,positions=[],pending_entries=[],sector_map={})
    with profile_scope(PILOT_IDS['p1_a']):
        def size(**kw):
            return risk.quantity(symbol='A',price=100.,proposed=20,context=c,**kw)['quantity']
        assert size()==0
        c['pilot_weight']=.15
        assert size()==6 and size(full_quantity=6,risk_budget=50.)==6
        c['positions']=[dict(symbol=s,mark=50.,quantity=1,side='long') for s in 'BCDE']
        c['pending_entries']=[dict(symbol='F',side='buy',notional=100.)]
        assert size()==0


def test_pilot_history_replay_and_weight_integrity(tmp_path):
    syms=list('ABCDEFG')
    frame=pd.DataFrame(100.,index=pd.bdate_range('2026-08-03',periods=90),columns=syms)
    prices=pilot.Prices(dict(open=frame,low=frame,close=frame))
    slate=pd.DataFrame(dict(symbol=syms,rank=range(1,8),ev=[.08,.07,.06,.05,.04,.03,.02],selected=True))
    book=pilot.restore()
    first=pilot.forecast(book,0,prices,date(2026,12,8),slate,[])
    assert not book.held
    assert [r['symbol'] for r in first['targets']]==list('ABCDE')
    assert all(r['coeff']=={'T3':1.,'P1-A':.75,'P1-B':.75} for r in first['targets'])
    record=dict(version=1,day='2026-12-07',inputs=dict(batch='B',protocol_sha256='abc'),
                state=pilot.snapshot(book),excluded={},**first)
    path=tmp_path/'pilot-v1'/'2026-12-07.json'
    path.parent.mkdir()
    sealed=pilot.publish(path,record)
    assert pilot.publish(path,record)==sealed
    with pytest.raises(ValueError):
        pilot.publish(path,{**record,'targets':[]})
    with profile_scope(PILOT_IDS['p1_b']):
        selection=pilot.apply(slate,sealed,'P1-B')
        report=dict(trade_date=record['day'],pilot_sha256=sealed['sha256'],selected=list('ABCDE'),
                    batch_id='B',protocol_sha256='abc')
        assert len(pilot.validate(tmp_path/'run',report,selection))==5
        selection.loc[0,'pilot_weight']=.20
        with pytest.raises(ValueError):
            pilot.validate(tmp_path/'run',report,selection)
    path.write_text(json.dumps({**sealed,'data':{**record,'targets':[]}}))
    with pytest.raises(ValueError,match='incohérent'):
        pilot.read_record(path)
    book.settle(date(2026,12,8),1,dict.fromkeys(syms,100.),{s:np.full((2,3),100.) for s in syms},
                2,[],dict.fromkeys(syms,.2))
    state=pilot.snapshot(book)
    rebuilt=pilot.restore(json.loads(json.dumps(state)))
    assert pilot.snapshot(rebuilt)==state
    assert not pilot.forecast(rebuilt,1,prices,date(2026,12,9),slate,[])['targets']
    # At open11 a sale can free capacity, without buying back the same name.
    next_open=pilot.forecast(rebuilt,10,prices,date(2026,12,22),slate,[])
    assert [r['symbol'] for r in next_open['targets']]==['F','G']


def test_p1_history_diverges_after_warmup():
    from backtesting.winner_pilot_book import sizes
    assert sizes([.1,.2],[(.2,.1)]*60)=={'T3':1.,'P1-A':1.,'P1-B':.5}


def test_missing_expected_value_year_is_blocking(monkeypatch):
    monkeypatch.setattr(pilot,'model_files',lambda *a:{2026:None})
    with pytest.raises(ValueError,match='2027'):
        pilot.weights_file(None,'b',date(2027,1,4))


@pytest.mark.parametrize('key,weight,shares',[('t3',.20,8),('p1_a',.15,6),('p1_b',.10,4),('p4',.075,3),('p2_p4',.075,3)])
def test_risk_execution_and_watcher_respect_the_same_approved_size(tmp_path,monkeypatch,key,weight,shares):
    from tests.test_q051_paper_profile import risk_fixture,context,NOW,ExecutionTarget,WinnerCampaignStore
    from execution_engine.winner_live_risk import NativeWinnerRisk
    from execution_engine.winner_plans import stage_targets
    from unittest.mock import MagicMock
    pid=PILOT_IDS[key]
    with profile_scope(pid):
        p,engine,repo,broker,folder,selection=risk_fixture(tmp_path,monkeypatch)
        day=NOW.date()
        mode=PILOT_MODES[key]
        targets=[dict(symbol='TEST',weight=.2,coeff={mode:weight/.2})]
        path=tmp_path/(pilot.PAPER_P2_JOURNAL if key=='p2_p4' else 'pilot-v1')/f'{day}.json'
        path.parent.mkdir()
        inputs=dict(batch='B',protocol_sha256='abc')
        extra={}
        if key=='p2_p4':
            inputs.update(paper_profile=pid,p4_window=5,p4_reduction=.5,p2_sha256='a'*64)
            selection['p2_sha256']='a'*64
            extra=dict(p2_scores={'TEST':{'score':0.}},ranking=['TEST'])
            targets[0].update(p4_factor=.5,coeff={'P1-A':.75,'P2':.75,'P2-P4':.375})
        if key=='p4':
            inputs.update(paper_profile=pid,p4_window=5,p4_reduction=.5)
            targets[0].update(p4_factor=.5,coeff={'P1-A':.75,'P4':.375})
        record=pilot.publish(path,dict(day=str(day),inputs=inputs,
                                      version=1,targets=targets,**extra))
        selection.update(batch_id='B',trade_date=str(day),selected=['TEST'],pilot_sha256=record['sha256'],
                         protocol_sha256='abc',entry_time_in_force='day',exit_time_in_force='day')
        f=pd.read_parquet(folder/'selection.parquet')
        f['pilot_weight']=.2*targets[0]['coeff'][mode]
        f.to_parquet(folder/'selection.parquet')
        cfg=execution_config('default',entry_time_in_force='day',exit_time_in_force='day')
        monkeypatch.setattr(p,'make_broker',lambda *a,**kw:(repo,broker,cfg))
        result=p.risk(engine,folder,selection,'default',day)
        d=result['decisions'][0]
        assert d['shares']==shares and d['target_weight']==pytest.approx(weight)
        repo.load_portfolio_targets.return_value=[ExecutionTarget(result['risk_run_id'],day,'TEST',shares,100.,
            d['target_weight'],'Technology',.7,d['sizing_method'],None,risk_budget_dollars=50.,side='long')]
        monkeypatch.setattr('execution_engine.winner_plans.require_campaign_watcher',lambda *a:None)
        monkeypatch.setattr('execution_engine.winner_plans.stage_targets',lambda *a:stage_targets(*a,now=NOW))
        submit=MagicMock(return_value=dict(winner_buys_submitted=1,requires_reconciliation=False))
        monkeypatch.setattr('execution_engine.winner_standard_entry.submit_standard_plans',submit)
        for _ in range(2):
            assert p.execute(engine,folder,selection,'default',day)['submitted']==1
        submit.assert_called_once()
        row=WinnerCampaignStore(engine).rows()[0]
        state=row['state']
        assert state['full_quantity']==shares and state['paper_strategy_profile']['profile_id']==pid
        ctx=context(vol=.005)
        ctx.update(captured_at=NOW,raw_account={},base_symbols=[])
        monkeypatch.setattr(risk,'capture',lambda *a,**k:deepcopy(ctx))
        monkeypatch.setattr('common.q051_paper.require_paper',lambda *a:None)
        monkeypatch.setattr('common.q051_paper.settings',lambda:dict(enabled=True,profile_id=pid))
        adapter=NativeWinnerRisk(repo,broker,cfg,clock=lambda:NOW)
        receipt=adapter(state,row['version'],shares,dict(prior_session=day),NOW,'ENTRY')
        assert receipt['max_quantity']==shares
