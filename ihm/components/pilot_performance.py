"""Virtual portfolios, independent of Alpaca's account history."""
from datetime import date

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from common.virtual_portfolios import DEFAULT_CAPITAL, MIXED, P2_MODES, P4_MODES, settings
from ihm.services.pilot_performance import load_pilot_history, load_b_history, load_virtual_history

T3 = "Pilote T3"
B = "B témoin sans GPT"
P2 = "P2 brut"
P4 = "P1-A + dégradation individuelle (P4)"
P1A_P3B = "P1-A + P3-B"
P2_P4 = "P2 brut + P4"
MIXED_LABEL = "P2 brut + P4 mixte 10/5/6/75"
LABELS = {"T3": T3, "B": B, "P1-A": "P1-A", "P1-B": "P1-B", "P2": P2, "P4": P4,
          "P1-A-P3B": P1A_P3B, "P2-P4": P2_P4, MIXED: MIXED_LABEL}


def _money(amount):
    return f"{amount:,.2f}".replace(",", " ").replace(".", ",") + " $"


def _series(history, dollars):
    # Break the line across unpublished sessions, even when the next journal
    # entry settles those sessions in one pass. No interpolated performance.
    x, returns, dd = [], [], []
    for row in history.itertuples():
        if x and row.index > previous + 1:
            x.append(None)
            returns.append(None)
            dd.append(None)
        x.append(row.day)
        returns.append(row.nav if dollars else row.return_pct)
        dd.append(row.dd_pct)
        previous = row.index
    return x, returns, dd


def build_pilot_figure(history, *, dollars=False, witness=None, p1_a=None, p1_b=None, p2=None, p4=None,
                       p1_a_p3_b=None, p2_p4=None, mixed=None):
    baseline = next(x for x in (history, witness, p1_a, p1_b, p2, p4, p1_a_p3_b, p2_p4, mixed) if x is not None)
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[.65, .35],
                        vertical_spacing=.09)
    label = "Capital ($)" if dollars else "Rendement cumulé (%)"
    for frame, name, color in [(history, T3, "#0d9488"), (witness, B, "#2563eb"),
                               (p1_a, "P1-A", "#d97706"), (p1_b, "P1-B", "#9333ea"),
                               (p2, P2, "#e11d48"), (p4, P4, "#0874a3"),
                               (p1_a_p3_b, P1A_P3B, "#7050bf"), (p2_p4, P2_P4, "#448304"),
                               (mixed, MIXED_LABEL, "#be185d")]:
        if frame is None:
            continue
        x, returns, dd = _series(frame, dollars)
        for r, values in enumerate((returns, dd), 1):
            unit = " $" if dollars and r == 1 else " %"
            fig.add_trace(go.Scatter(x=x, y=values, name=name, connectgaps=False,
                legendgroup=name, showlegend=r == 1,
                mode="lines+markers", line=dict(width=2.5, color=color), marker=dict(size=5),
                hovertemplate="%{y:,.2f}" + unit + "<extra>%{fullData.name}</extra>"), row=r, col=1)
    for r, title in enumerate((label, "Drawdown (%)"), 1):
        fig.update_yaxes(title_text=title, tickformat=",.1f", row=r, col=1)
        fig.add_hline(y=baseline.nav.iloc[0] if dollars and r == 1 else 0,
                      line_color="#94a3b8", line_dash="dot", row=r, col=1)
    fig.update_xaxes(type="date", tickformat="%d/%m/%y", hoverformat="%d/%m/%Y")
    fig.update_layout(height=490, hovermode="x unified", legend=dict(orientation="h"), separators=", ",
                      margin=dict(l=12, r=12, t=12, b=12))
    return fig


def render_pilot_performance():
    with st.container(border=True):
        st.subheader("Portefeuilles virtuels")
        try:
            cfg = settings()
        except ValueError as exc:
            st.warning(str(exc))
            return
        st.caption("Simulations sans GPT, anti-SL ni ordre Alpaca. B utilise le TOP10 LONG. "
                   "T3, P1-A et P1-B partagent les mêmes signaux et dimensionnent leurs achats séparément. "
                   "Les courbes P1-A et P1-B peuvent se superposer pendant les 60 premiers achats du pilote.")
        st.caption("P2 brut reclasse les candidats B avant les cinq places disponibles et ajuste les montants "
                   "de P1-A selon le risque de stop précoce et le potentiel de gain. Son pilote est indépendant.")
        st.caption("P4 reprend les cibles de P1-A. Il divise le montant du nouvel achat par deux si le score LONG "
                   "et le rang Oracle reculent depuis la dernière apparition du titre dans le TOP10 B sur cinq séances.")
        st.caption("P1-A + P3-B réduit la priorité des gains espérés quand la durée perdante estimée augmente. "
                   "P2 brut + P4 applique la réduction de moitié après le calcul du montant P2 brut.")
        st.caption("Suivi activé pour " + (", ".join(LABELS[m] for m in cfg.enabled) or "aucun profil") +
                   " · config.yaml → us_pipeline.virtual_portfolios")
        books = {}
        for mode, name in LABELS.items():
            try:
                if cfg.capital == DEFAULT_CAPITAL and mode in ("T3", "B"):
                    frame, latest = load_pilot_history() if mode == "T3" else load_b_history()
                else:
                    frame, latest = load_virtual_history(mode, cfg.capital)
            except (ValueError, KeyError, TypeError, OSError, OverflowError) as exc:
                detail = str(exc) if str(exc).startswith("Journal du pilote") else ""
                st.warning(f"{name} · historique indisponible. {detail}")
                continue
            if not frame.empty:
                books[name] = (frame, latest)
            elif mode in cfg.enabled:
                st.caption(f"{name} activé · en attente de la première sélection de l’étape 10.")
        if not books:
            st.info("Aucune clôture enregistrée pour ce capital. " +
                    (f"L’étape 10 fixera le point de départ à {_money(cfg.capital)} par profil actif."
                     if cfg.enabled else "Le suivi virtuel est désactivé."))
            return
        if len({tuple(pair[0].day) for pair in books.values()}) > 1:
            st.warning("Périodes différentes. Chaque rendement part de la première clôture de son portefeuille.")
        if max(len(pair[0]) for pair in books.values()) > 1:
            view = st.radio("Courbe du pilote", ["Rendement (%)", "Capital ($)"],
                            horizontal=True, key="paper_pilot_view")
            figure = build_pilot_figure(books[T3][0] if T3 in books else None,
                                        witness=books[B][0] if B in books else None,
                                        p1_a=books["P1-A"][0] if "P1-A" in books else None,
                                        p1_b=books["P1-B"][0] if "P1-B" in books else None,
                                        p2=books[P2][0] if P2 in books else None,
                                        p4=books[P4][0] if P4 in books else None,
                                        p1_a_p3_b=books[P1A_P3B][0] if P1A_P3B in books else None,
                                        p2_p4=books[P2_P4][0] if P2_P4 in books else None,
                                        mixed=books[MIXED_LABEL][0] if MIXED_LABEL in books else None,
                                        dollars=view == "Capital ($)")
            st.plotly_chart(figure, key="paper_pilot_chart", use_container_width=True)
        for mode, name in LABELS.items():
            if name not in books:
                continue
            frame, latest = books[name]
            status = "" if mode in cfg.enabled else " · suivi désactivé, historique conservé"
            st.markdown(f"**{name}**{status}")
            try:
                _render_history(frame, latest, mode=mode)
            except (KeyError, ValueError, TypeError, OverflowError):
                st.warning(f"Détails de {name} incomplets pour la dernière clôture.")


def _render_history(frame, latest, *, mode):
    witness = mode == "B"
    last = frame.iloc[-1]
    cols = st.columns(4)
    cols[0].metric("Capital virtuel", _money(last.nav))
    cols[1].metric("Rendement cumulé", f"{last.return_pct:+.2f} %".replace(".", ","))
    cols[2].metric("DD max aux clôtures", f"{frame.dd_pct.min():.2f} %".replace(".", ","))
    cols[3].metric("Positions à la clôture", f"{last.positions} / {20 if witness else 5}")
    if mode == MIXED:
        protection = latest["state"]["mixed"]
        status = "active : achats à 75 %" if protection["active"] else "inactive"
        st.caption(f"Protection mixte {status} · {sum(protection['stops'])} stops sur "
                   f"{len(protection['stops'])} dernières sorties. Allègement de 50 % des perdantes à l’activation.")
        if protection["pending"]:
            st.write("Ajustements prévus à la prochaine ouverture (quantités indicatives)", protection["pending"])
    st.caption(f"Du {frame.day.iloc[0]:%d/%m/%Y} au {last.day:%d/%m/%Y} · "
               f"{len(frame)} clôture(s) publiée(s) · capital initial de {_money(frame.nav.iloc[0])}.")
    if len(frame) == 1:
        st.info("Point de départ enregistré. La prochaine clôture permettra de mesurer la première variation.")
    else:
        missing = int(last['index']) + 1 - len(frame)
        if missing:
            st.warning(f"{missing} séance(s) sans valorisation publiée. Le DD maximal calculé sur les "
                       "seules clôtures disponibles peut sous-estimer les pertes.")
    with st.expander("Positions virtuelles, propositions et historique"):
        if latest.get("inputs", {}).get("batch"):
            st.caption(f"Modèle de la dernière sélection · {latest['inputs']['batch']}")
        st.write(f"**Positions au {last.day:%d/%m/%Y}** · liquidités {_money(last.cash)}")
        held = latest["state"]["held"]
        if held:
            st.dataframe([{"Titre": s, "Entrée": date.fromisoformat(lot["entry"]),
                           "Quantité virtuelle": lot["qty"], "Prix d’entrée ($)": lot["price"],
                           "Stop ($)": lot["stop"]} for s, lot in held.items()], hide_index=True)
        else:
            st.caption("Aucune position virtuelle ouverte.")
        st.write(f"**Propositions pour le {date.fromisoformat(latest['entry']):%d/%m/%Y}**")
        if latest["targets"] and witness:
            st.dataframe([{"Titre": t["symbol"], "Quantité maximale": t["shares"],
                           "Clôture ($)": t["close"], "Montant indicatif ($)": t["close"]*t["shares"]}
                          for t in latest["targets"]], hide_index=True)
            st.caption("Achats simulés à l’ouverture suivante, en actions entières et sous réserve du capital disponible.")
        elif latest["targets"] and mode in P4_MODES:
            st.dataframe([{"Titre": t["symbol"], "Signal précédent": t["p4_previous_date"],
                           "LONG précédent": t["p4_previous_long"], "LONG actuel": t["long_probability"],
                           "Rang précédent": t["p4_previous_rank"], "Rang actuel": t["oracle_rank"],
                           "Demi-achat": t["p4_factor"] == .5, "Poids cible (%)": round(100*t["weight"],3)}
                          for t in latest["targets"]], hide_index=True)
            st.caption("Sans signal comparable sur cinq séances, le montant initial est conservé.")
        elif latest["targets"] and "coefficient" in latest["targets"][0]:
            st.dataframe([{"Titre": t["symbol"], "Coefficient": t["coefficient"],
                           "Poids cible (%)": round(100*t["weight"], 3)}
                          for t in latest["targets"]], hide_index=True)
            st.caption("Achats simulés à l’ouverture suivante en actions entières.")
        elif latest["targets"]:
            st.dataframe([{"Titre": t["symbol"], **{f"Poids {mode} (%)": round(100*t["weight"]*t["coeff"][mode], 3)
                          for mode in ("T3", "P1-A", "P1-B")}} for t in latest["targets"]], hide_index=True)
            st.caption("Poids indicatifs avant validation et calcul des quantités par compte. "
                       "Les propositions n’entrent pas dans le capital de la clôture précédente.")
        else:
            st.caption("Aucun nouvel achat proposé.")
        if mode == "P1-A-P3B" and latest.get("p3b_scores"):
            st.write("**Classement après prise en compte de la durée perdante et du risque T3**")
            st.dataframe([{"Rang": i, "Titre": s, "Séances perdantes estimées": round(v["lost"], 2),
                           "Espérance (%)": round(100*v["raw_ev"], 3),
                           "Score ajusté (×100)": round(100*v["adjusted_ev"], 3),
                           "Proposé": any(t["symbol"] == s for t in latest["targets"])}
                          for i, s in enumerate(latest["ranking"], 1)
                          for v in [latest["p3b_scores"][s]]], hide_index=True)
        if mode in P2_MODES and latest.get("p2_scores"):
            st.write("**Classement P2 brut avant allocation**")
            st.dataframe([{"Rang combiné": i, "Titre": s, "Score P2": round(latest["p2_scores"][s]["score"], 4),
                           "Proposé": any(t["symbol"] == s for t in latest["targets"])}
                          for i, s in enumerate(latest["ranking"], 1)], hide_index=True)
            st.caption("Le score P2 varie de −1 à +1 parmi les candidats du jour. "
                       "Le rang combiné tient aussi compte de la priorité T3.")
        if frame.attrs.get("transactions"):
            st.write("**Transactions virtuelles**")
            st.dataframe([{"Date": t["day"], "Titre": t["symbol"],
                           "Opération": "Achat" if t["side"] == "buy" else "Vente",
                           "Quantité": t["qty"], "Prix ($)": t["price"], "Motif": t["reason"],
                           "Résultat net ($)": t.get("pnl")}
                          for t in reversed(frame.attrs["transactions"])], hide_index=True)
        daily = frame.drop(columns="index").rename(columns={
            "day": "Clôture", "nav": "Capital ($)", "cash": "Liquidités ($)", "positions": "Positions",
            "proposals": "Propositions J+1", "return_pct": "Rendement (%)", "dd_pct": "Drawdown (%)"})
        st.dataframe(daily.iloc[::-1], hide_index=True)
        st.download_button(f"Télécharger l’historique {mode} (CSV)",
                           daily.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                           file_name=f"{mode.lower()}_virtuel.csv", mime="text/csv",
                           key=f"paper_virtual_csv_{mode}", on_click="ignore")
