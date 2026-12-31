"""Read-only E110 checkpoints for the virtual portfolio dashboard."""

from datetime import date

import pandas as pd
import streamlit as st

from common.virtual_portfolios import settings
from ihm.services import pilot_performance
from service.q051_paper import e110, e110_panel


def _date(value):
    return date.fromisoformat(value).strftime("%d/%m/%Y")


def _checkpoint(report, scope):
    count = report["sessions"]
    validation = report.get("stage")
    title = {"final": "Validation", "interim": "Bilan intermédiaire"}.get(validation, "Archive")
    with st.expander(f"{title} · {count} séances · {_date(report['start'])} au {_date(report['end'])}"):
        if validation == "final":
            st.caption(
                f"Le test de Romano-Wolf compare {len(report['results']) - 1} stratégies à E98-B. "
                "Une valeur p ajustée ≤ 0,05 indique un avantage statistique sur la période. "
                "Un écart constant ne permet pas de conclure. Aucune mise en production automatique."
            )
        elif validation:
            st.caption("Bilan descriptif. Le test statistique est réservé aux 120 séances.")
        rows = []
        for mode, stats in report["results"].items():
            rows.append(
                {
                    "Portefeuille": mode,
                    **({"Conclusion": stats["verdict"]} if validation else {}),
                    **({"p ajustée": stats["p_adjusted"]} if validation == "final" else {}),
                    "Gain net ($)": stats["gain"],
                    "Rendement (%)": stats["return_pct"],
                    "Écart avec E98-B (points)": stats["gap_pct"],
                    "Recul maximal (%)": stats["dd_pct"],
                    "Frais ($)": stats["fees"],
                    "Écart de frais ($)": stats["fee_gap"],
                    "Sharpe annualisé": stats.get("sharpe"),
                    "Taux de réussite (%)": stats.get("win_pct"),
                    "Transactions": stats.get("fills"),
                    "Positions clôturées": stats.get("closed"),
                    "Achats (date et titre)": stats["buys"],
                    "Solde initial ($)": stats["start"],
                    "Solde final ($)": stats["end"],
                    "Entrées différentes": stats["different_entries"],
                    "Quantités différentes": stats["different_qty"],
                    "Ventes gagnantes": stats["winners"],
                    "Part des 3 meilleurs gains (%)": stats["top3_pct"],
                    "Jours avec cours quotidiens de secours": stats["fallback_days"],
                }
            )
            if validation:
                rows[-1].update(
                    {
                        "Mois positifs": stats["positive_months"],
                        "Mois observés": stats["months"],
                        "Séances de baisse": stats["down_count"],
                        "Rendement en baisse (%)": stats["down_pct"],
                    }
                )
        frame = pd.DataFrame(rows)
        st.dataframe(frame.round({c: 4 if c == "p ajustée" else 2 for c in frame}), hide_index=True, width="stretch")
        st.caption(
            "Le recul est mesuré aux clôtures communes. Une entrée différente est un achat présent dans un seul des deux comptes pour un titre et une date. Les écarts de quantité concernent les achats communs. La concentration rapporte les trois meilleurs gains réalisés à tous les gains positifs."
        )
        st.caption(
            "Le taux de réussite porte sur les positions clôturées. Le Sharpe annualisé utilise les variations entre deux séances consécutives, avec un taux sans risque nul. Une case vide indique une mesure indisponible."
        )
        if validation:
            st.caption(
                "La régularité mensuelle exclut le premier et le dernier mois. "
                "Le rendement en baisse cumule les variations des jours où SPY avait perdu plus de 2 % sur les 20 séances précédentes. Les ordres exécutés par plusieurs sous-comptes sont comptés séparément, leurs quantités sont additionnées par date et titre."
            )
        if report["unpublished"]:
            st.caption(
                f"{report['unpublished']} séance(s) sans clôture commune publiée. Les variations intermédiaires ne sont pas observées."
            )
        st.download_button(
            "Télécharger le bilan CSV",
            frame.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
            f"E110_{scope}_{count}_seances_{report['end']}.csv",
            "text/csv",
            key=f"e110_csv_{scope}_{count}",
        )


def _progress(history, scope):
    if not history:
        st.caption("En attente de la première clôture commune à l’étape 10.")
        return
    last = history[-1]
    n = last["sessions"]
    if last["remaining"]:
        unit = "séance restante" if last["remaining"] == 1 else "séances restantes"
        st.caption(f"Préparation en cours · {last['remaining']} {unit} au {_date(last['day'])}.")
    else:
        start = next(x for x in history if not x["remaining"])
        st.caption(f"Période observée du {_date(start['day'])} au {_date(last['day'])}.")
    milestone = next((m for m in e110.MILESTONES if m > n), None)
    label = (
        f"{n} / 120 séances communes · prochain bilan à {milestone} séances"
        if milestone
        else "120 séances communes · deux bilans disponibles"
    )
    st.progress(n / e110.MILESTONES[-1], text=label)
    for row in reversed(history):
        if "report" in row:
            _checkpoint(row["report"], scope)


def _track(base, capital):
    records = e110_panel.history(base, capital)
    _progress(records, "validation")
    if records and records[-1]["sessions"] >= e110.MILESTONES[-1]:
        return
    folders = e110_panel.sources(base, capital)
    dates = {path: max((p.stem for p in path.glob("????-??-??.json")), default="") for path in folders}
    latest = max(dates.values())
    if not latest:
        return
    missing = [mode for path, modes in folders.items() if dates[path] != latest for mode in modes]
    if missing:
        st.caption(f"Clôture du {_date(latest)} en attente pour " + ", ".join(missing) + ".")
    elif not records or records[-1]["day"] != latest:
        st.warning("Suivi E110 décalé par rapport aux publications. Vérifiez le journal de l’étape 10.")


def render():
    try:
        cfg = settings()
    except ValueError:
        return
    if not cfg.followups:
        return
    with st.container(border=True):
        st.markdown("**E110 · Validation prospective des 32 portefeuilles**")
        st.caption(
            "Chaque portefeuille conserve ses ordres simulés. E98-B sert de référence aux 31 autres. "
            "E113 et E114-A partagent la mesure de corrélation préparée sur 25 clôtures. "
            "Après préparation, bilan intermédiaire à 60 séances communes et test de Romano-Wolf à 120 séances. "
            "Le classement ne modifie aucune stratégie."
        )
        try:
            previous = e110_panel.history_31(pilot_performance.BASE, cfg.capital)
            if previous:
                with st.expander("Ancienne validation à 31 · archives"):
                    _progress(previous, "legacy31")
            legacy = e110_panel.legacy_history(pilot_performance.BASE, cfg.capital)
            if legacy:
                with st.expander("Ancienne validation à 30 · archives"):
                    _progress(legacy, "legacy30")
            if not e110_panel.enabled(cfg):
                st.info("Validation suspendue. Les 32 portefeuilles doivent être actifs.")
                archived = e110.history(pilot_performance.BASE, cfg.capital)
                if archived:
                    with st.expander("Ancien suivi à quatre · archives"):
                        _progress(archived, "archive")
                return
            _track(pilot_performance.BASE, cfg.capital)
        except (OSError, ValueError, TypeError, KeyError):
            st.warning("Suivi E110 indisponible. Vérifiez les clôtures et le journal de l’étape 10.")
