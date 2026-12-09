from dataclasses import asdict,replace
import pytest

from scripts.research.resume_us_b_model_refresh_20261207 import simulation_config


def test_adapter_keeps_economics_and_allows_native_closing_reconciliation():
    from common.q051_paper import profile_scope,execution_config
    with profile_scope('q051_b_witness_v1'):
        original=replace(execution_config('default'),dry_run=True)
    with pytest.raises(ValueError,match='profil PAPER figé'):
        replace(original,winner_pyramiding=replace(original.winner_pyramiding,enabled=False))
    adapted=simulation_config(original)
    before=asdict(original);after=asdict(adapted)
    before.pop('paper_strategy_profile');after.pop('paper_strategy_profile')
    assert before==after
    closed=replace(adapted,winner_pyramiding=replace(adapted.winner_pyramiding,enabled=False))
    assert not closed.winner_pyramiding.enabled
    assert closed.winner_pyramiding.stop_loss_pct==.05
    assert closed.winner_pyramiding.horizon_sessions==10
    assert original.paper_strategy_profile is not None


def test_adapter_cannot_be_applied_to_an_actual_paper_execution():
    from common.q051_paper import profile_scope,execution_config
    with profile_scope('q051_b_witness_v1'):cfg=execution_config('default')
    assert cfg.dry_run is False
    with pytest.raises(ValueError,match='simulation only'):simulation_config(cfg)


def test_adapter_runs_real_winner_engine_without_changing_trades():
    import pandas as pd
    from tests.test_winner_intraday import fixture
    from backtesting.simulator import BacktestEngine
    cfg,args,_=fixture(confirmation_bars=0,initial_position_fraction=1.)
    expected=BacktestEngine(cfg).run(**args)
    # Applying the replay-only adapter to an existing replay is an identity.
    cfg.exec_config=simulation_config(replace(cfg.exec_config,broker_mode='paper',dry_run=True))
    actual=BacktestEngine(cfg).run(**args)
    pd.testing.assert_series_equal(expected.equity_curve,actual.equity_curve)
    pd.testing.assert_frame_equal(expected.closed_trades_df,actual.closed_trades_df)
