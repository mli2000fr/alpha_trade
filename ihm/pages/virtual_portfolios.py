"""Comparaison des portefeuilles simulés à partir des journaux locaux."""

import streamlit as st

from ihm.components.pilot_performance import render_pilot_performance
from ihm.pages import run_page_if_standalone


def render() -> None:
    st.header("💼 Portefeuilles virtuels")
    st.caption("Comparez les simulations sur leur période commune. Aucun ordre n’est envoyé à Alpaca.")
    render_pilot_performance()


run_page_if_standalone(__name__, render)
