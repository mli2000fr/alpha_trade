"""Read-only E110 checkpoints for the virtual portfolio dashboard."""

from datetime import date

import pandas as pd
import streamlit as st

from common.virtual_portfolios import journal, settings
from ihm.services import pilot_performance
from service.q051_paper import e110, e110_panel


def _date(value):
    return date.fromisoformat(value).strftime("%d/%m/%Y")


def _checkpoint(report, scope):
    count = report["sessions"]
    with st.expander(f"Bilan des {count} séances · {_date(report['start'])} au {_date(report['end'])}"):
        rows = []
        for mode, stats in report["results"].items():
            rows.append(
                {
                    "Portefeuille": mode,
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
            if scope == "general":
                rows[-1].update(
                    {"Séances de baisse": stats["down_count"], "Rendement en baisse (%)": stats["down_pct"]}
                )
        frame = pd.DataFrame(rows)
        st.dataframe(frame.round(2), hide_index=True, width="stretch")
        st.caption(
            "Le recul est mesuré aux clôtures communes. Une entrée différente est un achat présent dans un seul des deux comptes pour un titre et une date. Les écarts de quantité concernent les achats communs. La concentration rapporte les trois meilleurs gains réalisés à tous les gains positifs."
        )
        st.caption(
            "Le taux de réussite porte sur les positions clôturées. Le Sharpe annualisé utilise les variations entre deux séances consécutives, avec un taux sans risque nul. Une case vide indique une mesure indisponible."
        )
        if scope == "general":
            st.caption(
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


def _track(base, capital, scope):
    general = scope == "general"
    records = (e110_panel if general else e110).history(base, capital)
    _progress(records, scope)
    if records and records[-1]["sessions"] >= e110.MILESTONES[-1]:
        return
    folders = (
        e110_panel.sources(base, capital)
        if general
        else {journal(base, m, capital): [m] for m in ("E87-B", e110.REFERENCE, "P2-P4")}
    )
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
    if not set(e110.MODES).issubset(cfg.followups):
        return
    with st.container(border=True):
        st.markdown("**Suivi prospectif E110 · E98-B comme référence**")
        st.caption(
            "Chaque portefeuille gère ses liquidités, ses positions et ses ordres simulés. Des signaux peuvent être partagés. Bilans à 60 et 120 séances communes après préparation."
        )
        tracks = [
            (
                "principal",
                "Validation principale · 4 portefeuilles",
                "E98-B, E105-B, E96-C et E87-B. Ce bilan continue même si un autre profil manque une clôture.",
            )
        ]
        if e110_panel.enabled(cfg):
            tracks.append(
                (
                    "general",
                    f"Comparaison · {len(e110_panel.MEMBERS)} portefeuilles",
                    "Toutes les stratégies actives sur la même période. Aucun changement automatique de stratégie selon le classement.",
                )
            )
        for scope, title, description in tracks:
            st.markdown(f"**{title}**")
            st.caption(description)
            try:
                _track(pilot_performance.BASE, cfg.capital, scope)
            except (OSError, ValueError, TypeError, KeyError):
                st.warning("Suivi E110 indisponible. Vérifiez les clôtures et le journal de l’étape 10.")
