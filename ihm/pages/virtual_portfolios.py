"""Comparaison des portefeuilles simulés à partir des journaux locaux."""

import streamlit as st
import yaml

from ihm.components.e110_observation import render as render_observation
from ihm.components.pilot_performance import render_pilot_performance
from ihm.pages import run_page_if_standalone
from service.q051_paper import virtual_reset


def _reset_controls():
    if notice := st.session_state.pop("virtual_reset_notice", None):
        st.success(notice)
    with st.expander("Réinitialiser tous les portefeuilles virtuels"):
        try:
            view = virtual_reset.preview()
            st.caption(
                f"{view.files} fichiers dans {view.folders} dossiers sous artifacts/q051_paper. "
                "Tous les anciens montants sont inclus."
            )
            amount = st.number_input(
                "Capital initial par portefeuille (USD)",
                min_value=1000.0,
                max_value=1_000_000_000.0,
                value=view.capital,
                step=1000.0,
                format="%.2f",
                key=f"virtual_amount_{view.capital}",
            )
            st.write(
                "Cette opération supprime définitivement les positions, transactions, signaux et historiques "
                "virtuels. Les comptes Alpaca, le pilote PAPER et les backtests restent intacts."
            )
            st.caption(
                "Les profils actifs repartiront à la prochaine étape 10. Les périodes de préparation "
                "recommenceront aussi."
            )
            label = f"{amount:,.2f}".replace(",", " ").replace(".", ",") + " $"
            key = f"{view.revision}_{amount}"
            confirmed = st.checkbox(
                f"Je confirme la suppression des historiques et le redémarrage à {label} par portefeuille.",
                key="confirm_virtual_" + key,
            )
            if st.button(
                "Réinitialiser tous les portefeuilles virtuels",
                type="primary",
                disabled=not confirmed,
                key="reset_virtual_" + key,
            ):
                count = virtual_reset.reset(amount, confirmed=confirmed, expected=view)
                st.session_state["virtual_reset_notice"] = (
                    f"{count} fichiers supprimés. Capital initial enregistré pour chaque portefeuille à {label}."
                )
                st.rerun()
        except (RuntimeError, ValueError) as exc:
            st.error(str(exc))
        except (OSError, yaml.YAMLError):
            st.error("Vérifiez les droits, la configuration et les journaux virtuels avant de recommencer.")


def render() -> None:
    st.header("💼 Portefeuilles virtuels")
    st.caption("Comparez les simulations sur leur période commune. Aucun ordre n’est envoyé à Alpaca.")
    _reset_controls()
    render_observation()
    render_pilot_performance()


run_page_if_standalone(__name__, render)
