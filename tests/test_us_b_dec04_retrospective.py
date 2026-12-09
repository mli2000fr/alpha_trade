from datetime import date
import pandas as pd
import pytest

from scripts.research.us_b_dec04_retrospective_20261208 import heads,rank,configuration,qualified_prices,MODE


def test_fixed_latest_heads_are_used_not_fabricated_annual_heads():
    m=dict(models=[dict(symbol='A',side='long',year=2026,available='2025-12-31'),
        dict(symbol='A',side='long',year=2027,available='2026-12-04'),
        dict(symbol='A',side='short',year=2027,available='2026-12-04')])
    assert heads(m)=={'A':m['models'][1]}


def scores():
    return pd.DataFrame(dict(date=pd.Timestamp('2021-01-04'),symbol=[f'S{i:02}' for i in range(120)],
        proba_extreme=[1-i/120 for i in range(120)],long_probability=[.9-i/1000 for i in range(120)],
        long_auc=[.49]+[.6]*119,long_model_available_date='2026-12-04'))


def test_top10_and_auc_score_gates_never_refill_or_falsify_future_dates():
    frame=scores();frame.loc[1,'long_probability']=.5
    out=rank(frame,120)
    # Rank 1 fails AUC, next ranked candidates fill the fixed TOP10 BEFORE gating.
    assert out[out.selected].symbol.tolist()==[f'S{i:02}' for i in range(2,11)]
    assert not out.set_index('symbol').loc['S11','selected']
    assert out.long_model_available_date.eq('2026-12-04').all()
    assert out.evaluation_mode.eq(MODE).all()
    frame.loc[2,'long_probability']=1.1
    with pytest.raises(ValueError,match='probability'):rank(frame,120)


def test_b_profile_economics_are_preserved_and_live_binding_is_absent():
    cfg=configuration(dict(start='2021-01-01',end='2026-12-07',profile_id='q051_b_witness_v1'))
    risk=cfg.risk_config;policy=cfg.exec_config.winner_pyramiding
    assert cfg.initial_equity==4000. and cfg.start_date==date(2021,1,1)
    assert risk.risk_per_trade_pct==.0125 and risk.max_position_weight==.2 and risk.max_gross_exposure==1.
    assert risk.max_positions==20 and risk.min_position_notional==50.
    assert not risk.enable_factor_model and not risk.correlation_check_enabled
    assert not cfg.winner_drawdown_controller_enabled and cfg.winner_daily_entry_enabled
    assert not cfg.risk_overlay.regime_filter.enabled
    assert policy.initial_position_fraction==1. and policy.confirmation_bars==0
    assert policy.stop_loss_pct==.05 and policy.horizon_sessions==10
    assert policy.take_profit_pct is None and policy.trailing_stop_pct is None and not policy.reinforcement_enabled
    assert cfg.exec_config.dry_run and cfg.exec_config.paper_strategy_profile is None
    assert cfg.exec_config.leverage.max_leverage==2. and cfg.cost_round_trip_bps==16.


def test_recovered_prices_must_be_real_complete_ohlc_not_forward_filled():
    f=pd.DataFrame(dict(date=pd.to_datetime(['2026-10-19','2026-10-20']),symbol='A',
        open=[10.,None],high=[11.,11.],low=[9.,9.],close=[10.,10.],volume=0.))
    assert len(qualified_prices(f))==1
    f.loc[0,'high']=8.
    assert qualified_prices(f).empty
    with pytest.raises(ValueError,match='Duplicate'):qualified_prices(pd.concat([f,f]))
