"""Consultation des sélections et performances du détecteur expérimental."""

import json
import logging
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from ihm.pages import run_page_if_standalone
from service.long_us import monitor

PROJECT_ROOT = Path(__file__).resolve().parents[2]
logger = logging.getLogger(__name__)
ARMS = {
    "detector": "Détecteur",
    "iv": "IV seule",
    "dip_iv": "IV + repli",
    "universe": "Univers",
}


def _show_follow(root: Path, mode: str) -> None:
    path = root / "suivi.csv"
    if not path.exists():
        return
    try:
        history = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return
    if history.empty:
        return
    history = history[history["mode"].eq(mode)].sort_values("session")
    if history.empty:
        return
    st.subheader("Suivi à dix séances")
    returns = {arm + "_net": label for arm, label in ARMS.items() if arm + "_net" in history}
    measured = history.dropna(subset=list(returns), how="all") if returns else history.iloc[:0]
    if not measured.empty:
        cols = st.columns(4)
        for col, (name, label) in zip(cols, returns.items(), strict=False):
            col.metric(label, f"{measured[name].mean():+.2f} %")
        figure = go.Figure()
        for name, label in returns.items():
            figure.add_trace(go.Scatter(x=measured.session, y=measured[name], mode="lines+markers", name=label))
        figure.update_layout(yaxis_title="Rendement net (%)", height=330, margin={"t": 15, "b": 15})
        st.plotly_chart(figure, width="stretch")
    st.caption("Rendements nets en %, frais simulés de 0,20 %. Les paniers successifs peuvent se chevaucher.")
    display = ["session", "exit_day", "selected", "status", *returns]
    st.dataframe(
        history[display].rename(
            columns={"session": "Séance", "exit_day": "Échéance", "selected": "Retenus", "status": "État", **returns}
        ),
        hide_index=True,
        width="stretch",
    )
    st.download_button("Télécharger le suivi", history.to_csv(index=False), "suivi_long_us.csv", "text/csv")


def _show_selection(key: Path) -> None:
    report, scores = monitor.read(key)
    st.caption(f"Décision UTC {report['cutoff_utc']} · sortie simulée le {report['exit_day']}")
    cols = st.columns(4)
    for col, label, value in zip(
        cols,
        ["Titres liquides", "IV sur 3 séances", "Sélectionnés", "Fondamentaux qualifiés"],
        [report["liquid"], report["eligible"], report["selected"], report["quality"]],
        strict=True,
    ):
        col.metric(label, value)
    if report["status"] == "ABSTENTION_COUVERTURE":
        st.warning("Abstention — couverture insuffisante des trois séances d’IV.")
    elif report["status"] == "ABSTENTION_SCORE":
        st.warning("Abstention — aucun titre n’atteint 60/100.")
    if report["eligible"] and report["quality"] < report["eligible"]:
        st.info("Les fondamentaux indisponibles contribuent de manière neutre au score.")
    coverage = pd.DataFrame.from_dict(report["coverage_iv"], orient="index", columns=["Titres"])
    coverage.index.name = "Séance"
    with st.expander("Couverture et contexte"):
        st.dataframe(coverage, width="stretch")
        st.write(
            {
                "Titres liquides en hausse à 5 séances (%)": None
                if report["breadth"] is None
                else round(report["breadth"] * 100, 2),
                "Variation du taux US 10 ans (pb)": report["rate_change_bp"],
                "Couverture secteur": report["sectors"],
                "Couverture première heure": report["opening"],
            }
        )
        st.json(report["warnings"])
    if scores.empty:
        return
    selection = scores[scores["selected"]].copy()
    st.subheader("Classement")
    full = st.checkbox("Afficher tous les titres admissibles", key=f"long_us_all_{key.parent.name}_{key.name}")
    shown = (scores if full else selection).copy()
    shown["ret5"] *= 100
    shown["iv3"] *= 100
    labels = {
        "score_rank": "Rang",
        "score": "Score",
        "quality": "Qualité",
        "rebound": "Rebond",
        "risk": "Risque (maîtrise)",
        "context": "Contexte",
        "ret5": "Cours 5 j (%)",
        "iv3": "IV 3 j (%)",
        "price_day": "Dernier cours",
        "sector": "Secteur",
    }
    st.dataframe(shown[list(labels)].rename(columns=labels), width="stretch")
    st.download_button("Télécharger la sélection", selection.to_csv(), f"long_us_{key.name}.csv", "text/csv")
    st.download_button("Télécharger tous les scores", scores.to_csv(), f"scores_long_us_{key.name}.csv", "text/csv")
    if (key / "outcomes.csv").exists():
        with st.expander("Résultats titre par titre"):
            results = pd.read_csv(key / "outcomes.csv").set_index("symbol")
            st.dataframe(results[results.detector], width="stretch")


def _show_e6_forward() -> None:
    root = PROJECT_ROOT / "artifacts/research/us_e6_forward/20261223-v1"
    if not (root / "protocol.json").is_file():
        return
    with st.expander("E6 — Fusion B29 + IV · suivi prospectif", expanded=False):
        try:
            status_path = root / "status.json"
            status = json.loads(status_path.read_text(encoding="utf-8")) if status_path.exists() else {}
            path = root / "summary.json"
            if not path.exists():
                st.info(f"État {status.get('status', 'EN ATTENTE')} · première séance en attente.")
                return
            summary = json.loads(path.read_text(encoding="utf-8"))
            if status.get("status") == "BLOCKED":
                st.warning(f"Valorisation suspendue à la séance {status.get('focus')} ({status.get('reason')}).")
            st.caption(
                f"Du {summary['start']} au {summary['end']} · {summary['sessions']}/{summary['total_sessions']} "
                f"séances valorisées · {summary['status']} · actualisé {summary['updated']} UTC"
            )
            cols = st.columns(3)
            cols[0].metric("Séances communes éligibles", summary["common_eligible_days"])
            cols[1].metric("Abstentions IV", summary["iv_abstentions"])
            cols[2].metric("Sources manquées", sum(summary["missing_sources"].values()))
            bp = st.radio("Frais par côté (pb)", [8, 18], horizontal=True, key="e6_forward_fee")
            accounts = pd.DataFrame(summary["accounts"])
            accounts = accounts.loc[accounts.bp.eq(bp), ["profile", "capital", "return_pct", "max_dd_pct",
                                                       "closed", "stops", "positions", "mixed_active"]]
            st.dataframe(accounts.rename(columns={"profile": "Portefeuille", "capital": "Capital USD",
                         "return_pct": "Rendement (%)", "max_dd_pct": "Drawdown (%)", "closed": "Clôturés",
                         "stops": "Stops", "positions": "Positions", "mixed_active": "Protection active"}),
                         hide_index=True, width="stretch")
            daily_path = root / "daily.csv"
            if daily_path.is_file():
                daily = pd.read_csv(daily_path)
                selected = daily[daily.bp.eq(bp)]
                chart = go.Figure()
                for mode, group in selected.groupby("profile"):
                    chart.add_trace(go.Scatter(x=group.day, y=group.capital, mode="lines+markers", name=mode))
                chart.update_layout(yaxis_title="Capital USD", height=350, margin={"t": 15, "b": 15})
                st.plotly_chart(chart, width="stretch")
                st.download_button("Télécharger le suivi E6", daily.to_csv(index=False), "suivi_e6.csv", "text/csv")
            st.caption("Comptes virtuels de 4 000 USD. Cibles B29 du pilote P2-P4, top20 IV + repli et cinq places partagées.")
        except (OSError, ValueError, KeyError) as exc:
            logger.exception("Lecture du suivi E6 impossible")
            st.error(f"Suivi E6 indisponible ({type(exc).__name__}).")


def render() -> None:
    st.title("Détecteur LONG US")
    st.caption("Simulation à dix séances · Qualité 15 % · Rebond 35 % · Maîtrise du risque 35 % · Contexte 15 %")
    cols = st.columns([3, 1, 1])
    profile = cols[0].selectbox("Profil de décision", ["Matin · 06:10 Paris", "Initial · 13:00 UTC"])
    if cols[1].button("Actualiser", width="stretch"):
        st.rerun()
    if cols[2].button("Gérer le batch", width="stretch"):
        st.session_state["fr14_batch_market"] = "US_EQ"
        st.session_state["ihm_navigation_target_page"] = "batches"
        st.rerun()
    root = PROJECT_ROOT / (monitor.MORNING_ROOT if profile.startswith("Matin") else monitor.ROOT)
    mode = st.radio(
        "Historique",
        ["prospectif", "rejeu"],
        horizontal=True,
        format_func={"prospectif": "Prospectif", "rejeu": "Rejeu historique"}.get,
    )
    sessions = sorted((p.parent for p in (root / mode).glob("*/manifest.json")), reverse=True)
    if sessions:
        key = st.selectbox("Séance", sessions, format_func=lambda path: path.name)
        try:
            _show_selection(key)
            _show_follow(root, mode)
        except (OSError, ValueError, KeyError) as exc:
            logger.exception("Lecture du rapport LONG US impossible")
            st.error(f"Lecture du rapport impossible ({type(exc).__name__}).")
    else:
        st.info("Aucune séance archivée pour ce profil et cet historique.")
    if profile.startswith("Initial") and (root / "audit.csv").exists():
        st.subheader("Audit historique initial · comparaison à dix séances")
        audit = pd.read_csv(root / "audit.csv")
        valid = audit[audit.selected.gt(0)]
        if not valid.empty:
            rows = [
                {
                    "Classement": label,
                    "Net moyen (%)": valid[f"{arm}_net"].mean(),
                    "Gagnants (%)": valid[f"{arm}_win"].mean(),
                }
                for arm, label in ARMS.items()
            ]
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
            st.caption(f"{len(valid)} dates avec sélection. Étude exploratoire sur les données du 20 décembre 2026.")
    _show_e6_forward()


run_page_if_standalone(__name__, render)
