from dataclasses import asdict
from types import SimpleNamespace

import joblib
import numpy as np
import pandas as pd
import pytest

from modelFactory.oracle_path import SCORE, directional as d, expected_value as ev
from modelFactory.oracle_path.train import digest, atomic_json


def test_training_checkbox_default_opt_out_horizon_and_cli():
    from streamlit.testing.v1 import AppTest
    from modelFactory.cli import build_arg_parser
    def app():
        import streamlit as st
        from ihm.components.oracle_path_training_features import render_expected_value
        from ihm.services.pipeline_runner import PipelineLaunchOptions, build_pipeline_command
        horizon = st.selectbox('Horizon', [10, 15, 20], key='h')
        enabled = render_expected_value(True, 'compact_volatility', horizon)
        opts = PipelineLaunchOptions(ml_oracle_path_model_only=True, ml_oracle_path_directional_enabled=True,
            ml_oracle_path_directional_feature_mode='compact_volatility', ml_oracle_horizon=horizon,
            ml_oracle_path_anti_sl_enabled=horizon==10, ml_oracle_path_expected_value_enabled=enabled,
            ml_training_start_date='2016-01-01', ml_training_end_date='2023-12-31')
        st.session_state['command'] = build_pipeline_command('ml_train', opts)
    at = AppTest.from_function(app).run(timeout=30)
    assert not at.exception and at.checkbox[0].value
    parsed = build_arg_parser().parse_args(at.session_state['command'][4:])
    assert parsed.oracle_path_expected_value and parsed.oracle_path_anti_sl
    at.checkbox[0].uncheck().run()
    assert '--oracle-path-expected-value' not in at.session_state['command']
    for horizon in (15, 20):
        at.selectbox[0].select(horizon).run()
        assert not at.exception and at.checkbox[0].disabled and not at.checkbox[0].value
        assert '--oracle-path-expected-value' not in at.session_state['command']
    at.selectbox[0].select(10).run()
    assert not at.checkbox[0].value and not at.checkbox[0].disabled
    at.checkbox[0].check().run()
    assert '--oracle-path-expected-value' in at.session_state['command']


def test_expected_value_incompatible_config():
    from modelFactory.config import TrainingConfig
    with pytest.raises(ValueError, match='B29'):
        TrainingConfig(oracle_path_expected_value_enabled=True)
    with pytest.raises(ValueError, match='SL5'):
        ev.contract_for(dict(horizon=10, directional_contract=asdict(
            d.Settings(feature_mode='compact_volatility', stop_loss_pct=.07))))


def test_net_matches_research_with_gap_and_maturity():
    from tests.test_oracle_path_volatility_b import market
    from scripts.research.us_b_ev_20261212 import labels, OPTIONS, INPUTS
    assert ev.OPTIONS == OPTIONS and ev.INPUTS == INPUTS
    days, bars, _ = market()
    actual = d.labels(bars, days, d.Settings(), include_net=True)
    expected = labels(bars, days, ())
    pd.testing.assert_frame_equal(actual.loc[actual.net.notna(),expected.columns], expected)
    assert 'net' not in d.labels(bars, days, d.Settings())


def test_train_real_b_then_ev_and_resume(tmp_path):
    from tests.test_oracle_path_volatility_b import market
    _, bars, bench = market()
    folder = tmp_path/'chunks/0000'
    folder.mkdir(parents=True)
    bars = bars[bars.date.lt('2024-01-01')]
    data = pd.concat([bars.assign(symbol=s) for s in ('AA', 'BB', 'CC', 'DD')], ignore_index=True)
    data.to_parquet(folder/'bars.parquet', index=False)
    cfg = SimpleNamespace(data=SimpleNamespace(training_start_date='2016-01-01',
            training_end_date='2023-12-31', benchmark_symbol='SPY'), reproducibility=SimpleNamespace(seed=42))
    protocol = dict(universe=['AA','BB','CC','DD']+[f'X{i}' for i in range(26)], horizon=10,
        directional_contract=asdict(d.Settings(feature_mode='compact_volatility')),
        training_config=dict(oracle_path_expected_value_enabled=True, oracle_path_directional_enabled=True))
    protocol['expected_value_contract'] = ev.contract_for(protocol)
    atomic_json(tmp_path/'protocol.json', protocol)
    fold = tmp_path/'folds/fixture'
    fold.mkdir(parents=True)
    pool = data[['date','symbol']].copy()
    pool[SCORE] = .7
    pool.to_parquet(fold/'oof.parquet', index=False)
    (fold/'weights').write_text('fixture')
    atomic_json(fold/'done.json',dict(champion=dict(model_file='weights'),
        metrics=dict(train_available_max='2014-12-31',val_available_max='2015-12-31'),
        files={n:digest(fold/n) for n in ('oof.parquet','weights')}))
    quiet = lambda *args: None
    d.train(cfg, None, tmp_path, quiet, benchmark=bench[bench.date.lt('2024-01-01')], years=[2024])
    panel = pd.read_parquet(tmp_path/'expected_value/training-panel.parquet')
    assert panel.groupby('symbol').oracle_rank.first().to_dict()=={'AA':1,'BB':2,'CC':3}
    fit, check = ev.split(panel, 2024)
    assert fit.available.max() < check.date.min() and check.date.nunique()==126
    result = ev.train(tmp_path, quiet)
    record, = result['models']
    assert record['year']==2024 and record['fit_rows']==len(fit)
    assert ev.train(tmp_path, quiet)==result
    weights = tmp_path/record['file']
    models = joblib.load(weights)
    assert all(m.n_features_in_==30 for m in models.values())
    scored = ev.score(models, check)
    np.testing.assert_allclose(scored.ev, scored.prob*scored.gain-(1-scored.prob)*scored.loss)
    weights.write_bytes(b'changed')
    with pytest.raises(ValueError, match='Poids'):
        ev.load_manifest(tmp_path)
