import numpy as np
import pytest


def test_p2_checkbox_and_cli():
    from streamlit.testing.v1 import AppTest

    from modelFactory.cli import build_arg_parser

    def app():
        import streamlit as st

        from ihm.components.oracle_path_training_features import render_expected_value, render_p2
        from ihm.services.pipeline_runner import PipelineLaunchOptions, build_pipeline_command

        horizon = st.selectbox("Horizon", [10, 15, 20], key="h")
        ev = render_expected_value(True, "compact_volatility", horizon)
        opts = PipelineLaunchOptions(
            ml_oracle_path_model_only=True,
            ml_oracle_path_directional_enabled=True,
            ml_oracle_path_directional_feature_mode="compact_volatility",
            ml_oracle_horizon=horizon,
            ml_oracle_path_expected_value_enabled=ev,
            ml_oracle_path_p2_enabled=render_p2(ev),
            ml_training_start_date="2016-01-01",
            ml_training_end_date="2023-12-31",
        )
        st.session_state["command"] = build_pipeline_command("ml_train", opts)

    at = AppTest.from_function(app).run(timeout=30)
    assert not at.exception and not at.checkbox[1].value
    assert "--oracle-path-p2" not in at.session_state["command"]
    at.checkbox[1].check().run()
    parsed = build_arg_parser().parse_args(at.session_state["command"][4:])
    assert parsed.oracle_path_p2 and parsed.oracle_path_expected_value
    at.checkbox[0].uncheck().run()
    assert at.checkbox[1].disabled and "--oracle-path-p2" not in at.session_state["command"]
    at.checkbox[0].check().run()
    assert at.checkbox[1].value
    for h in (15, 20):
        at.selectbox[0].select(h).run()
        assert at.checkbox[1].disabled and "--oracle-path-p2" not in at.session_state["command"]
    at.selectbox[0].select(10).run()
    assert not at.exception and at.checkbox[1].value
    at.checkbox[1].uncheck().run()
    assert "--oracle-path-p2" not in at.session_state["command"]


def test_p2_requires_ev():
    from ihm.services.pipeline_runner import PipelineLaunchOptions, build_pipeline_command
    from modelFactory.config import TrainingConfig

    with pytest.raises(ValueError, match="P2"):
        TrainingConfig(oracle_path_p2_enabled=True)
    with pytest.raises(ValueError, match="P2"):
        build_pipeline_command("ml_train", PipelineLaunchOptions(ml_oracle_path_p2_enabled=True))


def test_early_requires_both_initial_sessions_and_full_maturity():
    from modelFactory.oracle_path import directional as d
    from tests.test_oracle_path_volatility_b import market

    days, bars, _ = market()
    days = days[:16]
    bars = bars.iloc[:16].copy()
    bars[["open", "high", "low", "close", "adj_close"]] = 100.0
    bars.loc[2, "low"] = 95.0
    bars.loc[5, "low"] = 94.0
    outcomes = d.labels(bars, days, d.Settings(), include_net=True, include_early=True)
    assert outcomes.early.tolist() == [1, 1, 0, 1, 1]
    assert outcomes.available.iloc[0] == days[11]
    assert (outcomes.net < 0).all()
    bars.loc[11, "volume"] = 0
    invalid = d.labels(bars, days, d.Settings(), include_net=True, include_early=True)
    assert np.isnan(invalid.early.iloc[0]) and np.isnan(invalid.net.iloc[0])
