"""Compare the continuous $5k E113 replay with the 30 original archived paths."""

from pathlib import Path

import pandas as pd
import streamlit as st

from ihm.components.pilot_performance import LABELS

ARCHIVES = Path(__file__).resolve().parents[2] / "doc/backtesting"


def curves():
    def read(name):
        return pd.read_csv(ARCHIVES / name, sep=";", decimal=",", parse_dates=["date"], index_col="date")

    all_books = read("us_virtual30_2021_2026/valeurs_quotidiennes.csv")
    corr = read("us_e113_correlation_20261231/courbes.csv")
    if (
        not all_books.index.equals(corr.index)
        or not corr.index.is_unique
        or not corr.index.is_monotonic_increasing
        or not (all_books["E28-B29"] - corr.B29).abs().le(0.000001).all()
    ):
        raise ValueError("Témoin B29 ou périodes incompatibles")
    combined = read("us_e114_correlation_20261231/courbes.csv")
    if not all_books.index.equals(combined.index) or not (all_books.E33 - combined.E33).abs().le(.000001).all():
        raise ValueError("Témoin E33 ou périodes incompatibles")
    result = all_books.assign(E113=corr.E113)
    result["E114-A"] = combined["E114-A"]
    if set(result) != set(LABELS) or not result.gt(0).all().all() or not result.iloc[0].eq(5000).all():
        raise ValueError("Archives incomplètes")
    return result


def render():
    try:
        nav = curves()
    except (OSError, ValueError, KeyError):
        st.warning("Comparaison à 5 000 $ indisponible. Vérifiez les archives des 30 comptes, d’E113 et d’E114.")
        return
    st.caption(
        "Rejeu historique du 04/01/2021 au 30/12/2026, frais inclus. Dernière sélection le 16/10/2026. "
        "Le suivi prospectif se consulte dans Portefeuilles virtuels."
    )
    choice = st.multiselect(
        "Portefeuilles à comparer",
        list(nav),
        default=["E113", "E28-B29", "E33", "E114-A"],
        format_func=LABELS.get,
        key="bt_e113_selection",
    )
    if not choice:
        return
    values = nav[choice]
    draw = 100 * (values / values.cummax() - 1)
    units = st.radio(
        "Mesure", ["Capital ($)", "Rendement (%)", "Baisse depuis le sommet (%)"], horizontal=True, key="bt_e113_units"
    )
    chart = values if units == "Capital ($)" else 100 * (values / 5000 - 1) if units == "Rendement (%)" else draw
    st.line_chart(chart, y_label=units)
    st.dataframe(
        pd.DataFrame(
            {
                "Portefeuille": [LABELS[k] for k in choice],
                "Capital final ($)": values.iloc[-1],
                "Rendement (%)": 100 * (values.iloc[-1] / 5000 - 1),
                "Repli maximal (%)": draw.min(),
                "2026 (%)": 100 * (values.iloc[-1] / values.loc["2025"].iloc[-1] - 1),
            }
        ).round(2),
        hide_index=True,
        width="stretch",
    )
