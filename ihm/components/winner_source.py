"""Default Winner to the deployed US model, including already open sessions."""

from datetime import date
from pathlib import Path

import streamlit as st

from common.q051_paper import settings


def replay_dates(batch, start, end):
    """Only reuse the tested window with the model that produced those scores."""
    from common.config_loader import load_config

    cfg = load_config().get("batch_diagnostics") or {}
    window = (cfg.get("winner_dates") or {}).get(batch)
    if not window:
        return start, end
    first, last = (date.fromisoformat(str(d)) for d in window)
    if first > last:
        raise ValueError("Période Winner inversée dans batch_diagnostics.winner_dates")
    return first, last


def select_source(root, choices, *, label, key, format_func):
    policy = settings()
    deployed = policy["model_batch_id"] if policy["enabled"] else None
    if not deployed or Path(root).resolve() != Path(policy["artifacts_dir"]).resolve():
        return st.selectbox(label, list(choices), format_func=format_func, key=key)

    # A deployment invalidates a stale widget once. An explicit replay of another
    # model must survive subsequent edits to dates, sizing or costs.
    marker = f"_{key}_deployment"
    available = deployed in choices
    version = (deployed, available)
    state = st.session_state
    if state.get(marker) != version or state.get(key) not in choices:
        state[key] = deployed if available else None
        state[marker] = version
    if not available:
        st.warning(
            f"Le modèle actif de us_pipeline ({deployed}) est absent ou incompatible. "
            "Choisissez explicitement une autre source pour un replay historique."
        )
    batch = st.selectbox(label, list(choices), index=None, format_func=format_func, key=key)
    if batch is None:
        st.stop()
    if batch != deployed:
        st.caption(f"Source différente du modèle actif de us_pipeline ({deployed}).")
    else:
        st.caption(f"Même modèle que us_pipeline · {deployed}")
    return batch
