"""A deployment changes defaults once, without disabling explicit archive replays."""

from datetime import date

import pytest
from streamlit.testing.v1 import AppTest

from ihm.components import winner_source


def test_predict_widget_deployment():
    from ihm.components.pipeline_batch_defaults import sync_model_default

    state = {"batch": "old"}
    sync_model_default(state, "batch", "new")
    assert state["batch"] == "new"
    state["batch"] = "historic"
    sync_model_default(state, "batch", "new")
    assert state["batch"] == "historic"
    sync_model_default(state, "batch", "next")
    assert state["batch"] == "next"


def app():
    from pathlib import Path

    import streamlit as st

    from ihm.components.winner_source import select_source

    result = select_source(
        Path("artifacts/models"),
        ["archive", "old", "new", "unused"],
        label="Modèle",
        key=st.session_state["key"],
        format_func=str,
    )
    st.success(result)


@pytest.mark.parametrize("key", ["bt_pilot_source", "bt_winner_batch"])
def test_new_deployment_overrides_stale_widget_once(monkeypatch, key):
    cfg = {"enabled": True, "model_batch_id": "old", "artifacts_dir": "artifacts/models"}
    monkeypatch.setattr(winner_source, "settings", lambda: cfg)
    at = AppTest.from_function(app)
    at.session_state["key"] = key
    at.session_state[key] = "archive"
    at.run()
    assert at.success[0].value == "old"
    cfg["model_batch_id"] = "new"
    at.run()
    assert at.success[0].value == "new"
    at.selectbox(key=key).select("archive").run()
    at.run()
    assert at.success[0].value == "archive"
    cfg["model_batch_id"] = "missing"
    at.run()
    assert at.warning and not at.success and not at.exception
    at.selectbox(key=key).select("old").run()
    assert at.success[0].value == "old"


def test_window_follows_the_scored_model_only(monkeypatch):
    conf = {"batch_diagnostics": {"winner_dates": {"new": ["2026-01-05", "2026-06-18"]}}}
    monkeypatch.setattr("common.config_loader.load_config", lambda: conf)
    other = date(2021, 1, 1), date(2026, 10, 1)
    assert winner_source.replay_dates("archive", *other) == other
    assert winner_source.replay_dates("new", *other) == (date(2026, 1, 5), date(2026, 6, 18))
