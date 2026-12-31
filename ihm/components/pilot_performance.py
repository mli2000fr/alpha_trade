"""Virtual portfolios, independent of Alpaca's account history."""
from datetime import date

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from common.virtual_portfolios import DEFAULT_CAPITAL, E74, E80, E83, E98, MIXED, P2_MODES, P4_MODES, TRACKED, settings
from ihm.services.pilot_performance import load_pilot_history, load_b_history, load_virtual_history
from ihm.services.pilot_performance import common_period, load_e28, load_e74, load_e80, load_e83, load_e98
from service.q051_paper import e28

T3 = "Pilote T3"
B = "B témoin sans GPT"
P2 = "P2 brut"
P4 = "P1-A + dégradation individuelle (P4)"
P1A_P3B = "P1-A + P3-B"
P2_P4 = "P2 brut + P4"
MIXED_LABEL = "P2 brut + P4 mixte 10/5/6/75"
LABELS = {"T3": T3, "B": B, "P1-A": "P1-A", "P1-B": "P1-B", "P2": P2, "P4": P4,
          "P1-A-P3B": P1A_P3B, "P2-P4": P2_P4, MIXED: MIXED_LABEL, **e28.LABELS, **TRACKED}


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
                       p1_a_p3_b=None, p2_p4=None, mixed=None, pair=None, e33=None, e37=None, e42=None, e43=None,
                       e53=None, e55=None, e56=None, e74=None, e80=None, e83=None, e113=None, e114_a=None, capital=DEFAULT_CAPITAL):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[.65, .35],
                        vertical_spacing=.09)
    label = "Capital ($)" if dollars else "Rendement cumulé (%)"
    series = [(history, T3, "#0d9488"), (witness, B, "#2563eb"),
                               (p1_a, "P1-A", "#d97706"), (p1_b, "P1-B", "#9333ea"),
                               (p2, P2, "#e11d48"), (p4, P4, "#0874a3"),
                               (p1_a_p3_b, P1A_P3B, "#7050bf"), (p2_p4, P2_P4, "#448304"),
                               (mixed, MIXED_LABEL, "#be185d")]
    if pair:
        series.extend((pair[m][0], name, color) for (m, name), color in
                      zip(e28.LABELS.items(), ("#334b69", "#008574"), strict=True))
    series.extend([(e33, TRACKED["E33"], "#b45309"), (e37, TRACKED["E37"], "#5145cd"),
                   (e42, TRACKED["E42"], "#006ea8"), (e43, TRACKED["E43"], "#bd491e"),
                   (e53, TRACKED["E53"], "#156349"), (e55, TRACKED["E55"], "#a32857"),
                   (e56, TRACKED["E56"], "#007c99"), (e113, TRACKED["E113"], "#096457"),
                   (e114_a, TRACKED["E114-A"], "#923280")])
    if e74:
        series.extend((e74.get(mode), name, color) for (mode, name), color in
                      zip(E74.items(), ("#6483a8", "#1844ae", "#c3854b", "#952848"), strict=True))
    if e83:
        series.extend((e83.get(mode), name, color) for (mode, name), color in
                      zip({**E83, **E98}.items(), ("#027aaf", "#d05b13", "#692a59", "#186336", "#375ea1", "#00776a"), strict=True))
    if e80:
        series.extend((e80.get(mode), name, color) for (mode, name), color in
                      zip(E80.items(), ("#00836d", "#6241b1"), strict=True))
    for frame, name, color in series:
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
        fig.add_hline(y=capital if dollars and r == 1 else 0,
                      line_color="#94a3b8", line_dash="dot", row=r, col=1)
    fig.update_xaxes(type="date", tickformat="%d/%m/%y", hoverformat="%d/%m/%Y")
    fig.update_layout(height=490, hovermode="x unified", legend=dict(orientation="h"), separators=", ",
                      margin=dict(l=12, r=12, t=12, b=12))
    return fig


def render_pilot_performance():
    with st.container(border=True):
        try:
            cfg = settings()
        except ValueError as exc:
            st.warning(str(exc))
            return
        active = list(cfg.enabled)
        if cfg.e28_enabled and "P2-P4" in active:
            active.extend(e28.LABELS)
        active.extend(cfg.followups)
        with st.expander("Profils suivis et règles de simulation"):
            st.caption("Simulations sans GPT ni anti-SL. B utilise le TOP10 LONG. "
                       "T3, P1-A et P1-B partagent les mêmes signaux et dimensionnent leurs achats séparément. "
                       "Les courbes P1-A et P1-B peuvent se superposer pendant les 60 premiers achats du pilote.")
            st.caption("P2 brut reclasse les candidats B avant les cinq places disponibles et ajuste les montants "
                       "de P1-A selon le risque de stop précoce et le potentiel de gain. Son pilote est indépendant.")
            st.caption("P4 reprend les cibles de P1-A. Il divise le montant du nouvel achat par deux si le score LONG "
                       "et le rang Oracle reculent depuis la dernière apparition du titre dans le TOP10 B sur cinq séances.")
            st.caption("P1-A + P3-B réduit la priorité des gains espérés quand la durée perdante estimée augmente. "
                       "P2 brut + P4 applique la réduction de moitié après le calcul du montant P2 brut.")
            if {"E33", "E37"}.intersection(cfg.followups):
                st.caption("E33 limite les montants E26 selon les ventes et les marges sur trois trimestres. "
                           "E37 classe séparément les LONG B29 selon la rareté du score de chaque titre.")
            if {"E42", "E43"}.intersection(cfg.followups):
                st.caption("E42 et E43 évaluent les mêmes achats B29. E42 conserve 100 %, 75 % ou 50 % du montant. "
                           "E43 ne réduit que les achats les plus risqués, à 50 %.")
            if "E113" in cfg.followups:
                st.caption("E113 suit le Top 10 B29. Si la corrélation moyenne des cinq dernières séances "
                           "ne dépasse pas celle des vingt précédentes, les nouveaux achats sont réduits "
                           "de moitié. Sans mesure suffisante, le budget normal est conservé.")
            if "E114-A" in cfg.followups:
                st.caption("E114-A applique la réduction d’E113 aux montants retenus par E33. "
                           "Le compte gère séparément ses positions, ses protections et ses liquidités.")
            if "E56" in cfg.followups:
                st.caption("E56 reprend les quatre pilotes d’E55. Ils démarrent à cinq séances d’intervalle. "
                           "L’accord mesure la part des votes obtenus sur tous les titres proposés, y compris "
                           "ceux qui ne seront pas achetés. E56 investit la moitié du montant prévu par E55 "
                           "sauf si cet accord atteint 75 % et progresse par rapport aux cinq séances précédentes.")
            if set(E83).intersection(active):
                st.caption("E83-A répartit le capital entre cinq pilotes. E83-D regroupe leurs propositions "
                           "selon leurs performances récentes. Après 20 séances de préparation, E87-B réduit "
                           "progressivement les achats des pilotes en retard, jusqu’à 25 %.")
                st.caption("E96-C démarre avec E87-B. Après dix séances d’observation, elle réduit les nouveaux "
                           "achats de 25 % si l’écart entre pilotes gagnants et perdants atteint cinq points "
                           "sur cinq séances et dépasse celui des cinq séances précédentes.")
            if set(E98).intersection(active):
                st.caption("E98-B et E105-B démarrent ensemble après les 20 séances de préparation des pilotes. "
                           "En cas d’alerte de dispersion, ils investissent 50 % du montant prévu pour une ou deux voix, "
                           "75 % pour trois et 100 % pour quatre ou cinq. E105-B relève le stop de −5 % à −2,5 % "
                           "dès la sixième séance si la cinquième clôture dépasse le prix d’achat.")
            if set(E80).intersection(active):
                st.caption("E80 · C utilise le modèle commun enrichi de l’historique de chaque titre. "
                           "D combine ses rangs avec Per Symbol selon les résultats connus sur 20 et 60 séances. "
                           "Chaque compte dispose de son propre pilote à cinq places.")
            if set(E74).intersection(active):
                st.caption("E74 · Deux pilotes à cinq places. C5 récompense la progression du rang Oracle "
                           "sur cinq séances. B5 pénalise aussi les dégradations. Chaque témoin partage les "
                           "propositions de sa variante. E68-C réduit les achats selon le recul du compte. "
                           "E71-D peut lever la réduction quand la probabilité LONG remonte pendant une baisse.")
            st.caption("Suivi activé pour " + (", ".join(LABELS[m] for m in active) or "aucun profil") +
                       " · config.yaml → us_pipeline.virtual_portfolios")
        books = {}
        for mode, name in LABELS.items():
            if mode in e28.LABELS or mode in TRACKED:
                continue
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
                books[mode] = (frame, latest)
            elif mode in cfg.enabled:
                st.caption(f"{name} activé · en attente de la première sélection de l’étape 10.")
        comparison = None
        if cfg.e28_enabled is not None:
            try:
                comparison = load_e28(capital=cfg.capital)
                pair = comparison[0]
                for mode, (frame, latest) in pair.items():
                    if not frame.empty:
                        books[mode] = (frame, latest)
                    elif mode in active:
                        st.caption(f"{LABELS[mode]} activé · en attente de la première sélection LONG.")
            except (OSError, ValueError, KeyError, TypeError, OverflowError):
                st.warning("Historique E28 indisponible ou incohérent. Les autres portefeuilles restent accessibles.")
        try:
            quartet = load_e74(cfg.capital)
        except (OSError, ValueError, KeyError, TypeError, OverflowError):
            quartet = {}
            st.warning("Journal E74 incohérent. Vérifiez le suivi de l’étape 10.")
        try:
            duo = load_e80(cfg.capital)
        except (OSError, ValueError, KeyError, TypeError, OverflowError):
            duo = {}
            st.warning("Journal E80 incohérent. Vérifiez le suivi de l’étape 10.")
        try:
            pilots = load_e83(cfg.capital)
        except (OSError, ValueError, KeyError, TypeError, OverflowError):
            pilots = {}
            st.warning("Journal E83, E87 et E96 incohérent. Vérifiez le suivi de l’étape 10.")
        try:
            consensus = load_e98(cfg.capital)
        except (OSError, ValueError, KeyError, TypeError, OverflowError):
            consensus = {}
            st.warning("Journal E98-B et E105-B incohérent. Vérifiez le suivi de l’étape 10.")
        for mode, name in TRACKED.items():
            try:
                group = quartet if mode in E74 else duo if mode in E80 else pilots if mode in E83 else consensus if mode in E98 else None
                if group == {}:
                    continue
                frame, latest = group[mode] if group is not None else load_virtual_history(mode, cfg.capital)
                if not frame.empty:
                    if mode in ("E87-B", "E96-C", *E98) and latest["preparation"]:
                        st.info(f"{name} · {_money(cfg.capital)} en liquidités · encore {latest['preparation']} séance(s) de préparation avant comparaison.")
                        continue
                    books[mode] = (frame, latest)
                    if mode in active and "P2-P4" in books and frame.day.iloc[-1] < books["P2-P4"][0].day.iloc[-1]:
                        st.warning(f"{name} en retard. Vérifiez le journal de l’étape 10.")
                elif group is not None and mode in active:
                    st.info(f"{name} activé · {_money(cfg.capital)} · en attente de la première sélection E49 à l’étape 10.")
                elif mode == "E53" and mode in active:
                    st.info(f"{name} activé · {_money(cfg.capital)} en attente de la première sélection E49 "
                            "à l’étape 10. Les quatre parts démarreront à cinq séances d’intervalle.")
                elif mode in ("E55", "E56") and mode in active:
                    st.info(f"{name} activé · {_money(cfg.capital)} en attente de la première sélection E49 "
                            "à l’étape 10. Premier achat possible au démarrage du troisième pilote, après dix séances.")
                elif mode in active:
                    st.caption(f"{name} activé · en attente de la première sélection LONG.")
            except (OSError, ValueError, KeyError, TypeError, OverflowError):
                st.warning(f"Historique indisponible pour {name}.")
        if not books:
            st.info("Aucune clôture enregistrée pour ce capital. " +
                    (f"L’étape 10 fixera le point de départ à {_money(cfg.capital)} par profil actif."
                     if active else "Le suivi virtuel est désactivé."))
            return
        try:
            shared = common_period(books)
        except (OSError, ValueError, TypeError, KeyError):
            st.warning("Impossible de vérifier les journaux à la dernière clôture commune.")
            return
        if not shared:
            st.info("Aucune clôture commune aux portefeuilles. Comparaison en attente de la prochaine valorisation.")
            return
        pair = {m: shared[m] for m in e28.LABELS if m in shared}
        sample = next(iter(shared.values()))[0]
        start, end = sample.day.iloc[0], sample.day.iloc[-1]
        dates = f"du {start:%d/%m/%Y} au {end:%d/%m/%Y}" if start != end else f"au {end:%d/%m/%Y}"
        st.markdown(f"**Période commune {dates} · {len(books)} portefeuille{'s' if len(books) > 1 else ''}**")
        st.caption(f"Capital initial par compte {_money(cfg.capital)}. Rendements et reculs repartent de zéro "
                   "à la première clôture commune. Les soldes en dollars conservent les opérations antérieures.")
        if len(sample) == 1 and len(books) > 1:
            st.caption("Une seule clôture commune. Les points à 0 % se superposent jusqu’à la prochaine clôture.")
        if len(shared) > 1:
            st.dataframe([{"Portefeuille": LABELS[m], "Capital au départ de la période ($)": round(f.nav.iloc[0], 2),
                           "Capital ($)": round(f.nav.iloc[-1], 2), "Rendement (%)": round(f.return_pct.iloc[-1], 2),
                           "Recul maximal (%)": round(f.dd_pct.min(), 2), "Positions": int(f.positions.iloc[-1])}
                          for m, (f, _) in shared.items()], hide_index=True, width="stretch")
        if len(sample) > 1 or len(shared) > 1:
            view = st.radio("Courbe du pilote", ["Rendement (%)", "Capital ($)"],
                            horizontal=True, key="paper_pilot_view")
            frames = {m: f for m, (f, _) in shared.items()}
            figure = build_pilot_figure(
                frames.get("T3"), witness=frames.get("B"), p1_a=frames.get("P1-A"),
                p1_b=frames.get("P1-B"), p2=frames.get("P2"), p4=frames.get("P4"),
                p1_a_p3_b=frames.get("P1-A-P3B"), p2_p4=frames.get("P2-P4"),
                mixed=frames.get(MIXED), pair=pair, e33=frames.get("E33"), e37=frames.get("E37"),
                e42=frames.get("E42"), e43=frames.get("E43"), e53=frames.get("E53"), e55=frames.get("E55"),
                e83={m: frames[m] for m in (*E83, *E98) if m in frames},
                e80={m: frames[m] for m in E80 if m in frames},
                e56=frames.get("E56"), e113=frames.get("E113"), e114_a=frames.get("E114-A"), e74={m: frames[m] for m in E74 if m in frames},
                dollars=view == "Capital ($)", capital=cfg.capital)
            st.plotly_chart(figure, key="paper_pilot_chart", width="stretch")
        for mode, name in LABELS.items():
            if mode not in shared:
                continue
            frame, latest = shared[mode]
            status = "" if mode in active else " · suivi désactivé, historique conservé"
            st.markdown(f"**{name}**{status}")
            try:
                _render_history(frame, latest, mode=mode)
                if mode == "E28-E26":
                    _render_decisions(cfg, pair, comparison, start, end)
            except (KeyError, ValueError, TypeError, OverflowError, OSError):
                st.warning(f"Détails de {name} incomplets pour la dernière clôture.")


def _render_decisions(cfg, pair, comparison, start, end):
    from ihm.services.pilot_performance import BASE
    from common.virtual_portfolios import journal
    source = max(journal(BASE, "P2-P4", cfg.capital).glob("????-??-??.json"), default=None)
    if cfg.e28_enabled and source and source.stem > comparison[2]["day"]:
        st.warning(f"E28 en retard sur le pilote du {source.stem}. Vérifiez le journal de l’étape 10.")
    b, e = (pair[m][0] for m in e28.LABELS)
    if comparison[2]["day"] != str(end) or comparison[0]["E28-B29"][0].day.iloc[0] != start:
        comparison = load_e28(capital=cfg.capital, period=(start, end))
    _, decisions, latest, (closed, avoided, sacrificed) = comparison
    scores = latest["decisions"]
    delta = (e.nav.iloc[-1]-e.nav.iloc[0]) - (b.nav.iloc[-1]-b.nav.iloc[0])
    st.caption(f"Écart de résultat E26 − B29 sur la période {_money(delta)}"
               f" · {sum(a['reason']=='SCORED' for a in scores.values())} corrections classées sur "
               f"{len(scores)} candidats · {b.proposals.iloc[-1]} achat(s) proposé(s) par le pilote.")
    with st.expander("Décisions de taille et candidats E26"):
        st.caption("Même pilote P2 brut + P4, sans GPT. Chaque compte gère sa protection mixte. "
                   "E26 conserve 25 %, 75 % ou 100 % du montant proposé.")
        if closed:
            st.caption(f"Sur {closed} achats B29 clôturés, pertes évitées estimées {_money(avoided)} "
                       f"et gains sacrifiés estimés {_money(sacrificed)}. Calcul proportionnel avant arrondis, "
                       "réinvestissement et différences de protection.")
        if not decisions.empty:
            st.dataframe(decisions.iloc[::-1], hide_index=True)
            st.download_button("Décisions E28 (CSV)", decisions.to_csv(index=False,sep=";",decimal=",").encode("utf-8-sig"),
                               file_name="e28_decisions.csv",key="e28_decisions_csv",on_click="ignore")
        if scores:
            from ihm.services.pilot_performance import E28_REASONS
            with st.container():
                st.caption("Le coefficient est théorique. Seules les propositions du pilote peuvent devenir des achats.")
                rows = [{"Titre": s, "État": E28_REASONS.get(a["reason"], a["reason"]),
                         "Repli (%)": round(a["drop"]*100,2) if a.get("drop") is not None else None,
                         "Dépôt SEC": a.get("filed"), "Rang relatif (%)": round(100*a["rank"],2) if "rank" in a else None,
                         "Taille conservée (%)": 100*a["factor"]}
                        for s,a in sorted(scores.items(), key=lambda item:item[1].get("rank", 2))]
                st.dataframe(rows, hide_index=True)


def _render_history(frame, latest, *, mode):
    witness = mode == "B"
    last = frame.iloc[-1]
    cols = st.columns(4)
    cols[0].metric("Capital virtuel", _money(last.nav))
    cols[1].metric("Rendement cumulé", f"{last.return_pct:+.2f} %".replace(".", ","))
    cols[2].metric("DD max aux clôtures", f"{frame.dd_pct.min():.2f} %".replace(".", ","))
    cols[3].metric("Positions à la clôture", f"{last.positions} / {25 if mode == 'E83-A' else 20 if witness or mode == 'E53' else 5}")
    if mode in ("E113", "E114-A"):
        indicator = latest["correlation"]
        base = "E33 avant protection du compte" if mode == "E114-A" else "B29"
        st.caption(f"Budget des nouveaux achats · {indicator['factor']:.0%} du montant {base}")
        if indicator["delta"] is not None:
            st.caption(f"Corrélation moyenne sur 5 séances · {indicator['recent']:.3f} "
                       f"contre {indicator['past']:.3f} sur les 20 précédentes.")
        elif latest["preparation"]:
            st.caption(f"Préparation de la corrélation · encore {latest['preparation']} séance(s).")
        else:
            st.caption("Corrélation indisponible sur la fenêtre récente.")
    if mode in ("E55", "E56"):
        started = sum(bool(g) for g in latest["guides"]) if mode == "E55" else latest["active_guides"]
        st.caption(f"{started} pilote(s) actif(s) sur 4 · Un seul compte. Un vote correspond à une proposition "
                   "d’achat du jour. Quatre votes donnent la taille entière, trois la moitié, moins de trois aucun achat.")
        if mode == "E56":
            a = latest["agreement"]
            score = "indisponible" if a["current"] is None else f'{a["current"]:.1%}'
            mean = "indisponible" if a["mean"] is None else f'{a["mean"]:.1%}'
            st.caption(f"Mêmes pilotes qu’E55 · Accord du jour {score} · Moyenne des cinq séances précédentes "
                       f"{mean} ({a['count']} valides) · Part conservée de la taille E55 {a['multiplier']:.0%}. "
                       "E56 conserve la moitié sauf si l’accord atteint 75 % et dépasse la moyenne "
                       "d’au moins deux séances valides. La protection du compte s’applique ensuite.")
        if started < 3:
            st.caption("Le compte reste en liquidités jusqu’à l’activation du troisième pilote.")
        if latest["ranking"]:
            weights = {t["symbol"]:t["weight"] for t in latest["targets"]}
            st.dataframe([{"Titre":s, "Pilotes proposant l’achat":", ".join(f"P{k}" for k in d["pilots"]),
                           "Votes":d["votes"], "Taille retenue (%)":100*d["factor"],
                           "Poids cible après protection (%)":round(100*weights.get(s,0),3)}
                          for s in latest["ranking"] for d in [latest["decisions"][s]]], hide_index=True)
    if mode == "E96-C":
        dispersion = latest["dispersion"]
        if dispersion["remaining"]:
            st.caption(f"Règle E91-C · encore {dispersion['remaining']} séance(s) avant le calcul de la dispersion.")
        else:
            state = "achats réduits de 25 %" if dispersion["alert"] else "aucune réduction liée à l’écart"
            st.caption(f"Écart entre pilotes sur 5 séances · {100*dispersion['spread']:.2f} points "
                       f"contre {100*dispersion['previous']:.2f} précédemment · {state}.")
            if dispersion["restored"]:
                st.caption("Réduction partiellement compensée par E91-C · " + ", ".join(dispersion["restored"]))
    if mode == "E105-B" and latest["reviews"]:
        st.dataframe([{"Titre": r["symbol"], "Décision": r["decision"], "Achat ($)": r["buy"],
                       "5e clôture ($)": r["close5"], "Ancien stop ($)": r["previous"], "Stop suivant ($)": r["level"]}
                      for r in latest["reviews"]], hide_index=True)
    if mode in ("E83-D", "E87-B", "E96-C", *E98):
        st.dataframe([{"Pilote": f"R{81+i}", "Voix (%)": round(100*v, 2),
                       "Réduction par pilote (%)": 6.25*latest["levels"][i]}
                      for i,v in enumerate(latest["voices"])], hide_index=True)
    if mode == "E83-A":
        st.caption("Cinq places par pilote. Un titre détenu par plusieurs pilotes compte une fois par part.")
        st.dataframe([{"Pilote": n, "Capital ($)": round(v, 2)} for n,v in latest["balances"].items()], hide_index=True)
    elif mode == "E53":
        st.caption("Sélection E49 avec les anciens modèles d’espérance et P2. Quatre pilotes indépendants, "
                   "cinq places par part. Les liquidités en attente sont incluses dans le capital.")
        st.dataframe([{"Part": k + 1, "Première ouverture": p["activated"] if p else f"En attente · J+{5*k}",
                       "Capital ($)": round(p["state"]["nav"], 2) if p else latest["inputs"]["capital"]/4,
                       "Positions": len(p["state"]["held"]) if p else 0,
                       "Protection mixte": ("Active" if p["state"]["mixed"]["active"] else "Inactive") if p else "—"}
                      for k,p in enumerate(latest["sleeves"])], hide_index=True)
    elif mode == MIXED or mode in e28.LABELS or mode in TRACKED:
        protection = latest["state"]["mixed"]
        status = "active : achats à 75 %" if protection["active"] else "inactive"
        st.caption(f"Protection mixte {status} · {sum(protection['stops'])} stops sur "
                   f"{len(protection['stops'])} dernières sorties. Allègement de 50 % des perdantes à l’activation.")
        if protection["pending"]:
            st.write("Ajustements prévus à la prochaine ouverture (quantités indicatives)", protection["pending"])
    st.caption(f"Du {frame.day.iloc[0]:%d/%m/%Y} au {last.day:%d/%m/%Y} · "
               f"{len(frame)} clôture(s) commune(s) · solde au début de la période {_money(frame.nav.iloc[0])}.")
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
        if mode == "E83-A":
            if latest["targets"]:
                st.dataframe([{"Pilote": t["leg"], "Titre": t["symbol"], "Poids dans la part (%)": 100*t["weight"],
                               "Montant indicatif ($)": latest["balances"][t["leg"]]*t["weight"]}
                              for t in latest["targets"]], hide_index=True)
            else:
                st.caption("Aucun achat proposé par les cinq pilotes.")
        elif mode in E80 or mode in E83 or mode in E98:
            if mode == "E80-D":
                st.caption(f"Poids du classement commun personnalisé {latest['weight_C']:.1%} "
                           f"· Per Symbol {1-latest['weight_C']:.1%}")
            if mode in E80:
                st.caption("Présélection LONG · " + (", ".join(latest["slate"]) or "Aucun titre"))
            if latest["targets"]:
                st.dataframe([{"Titre": t["symbol"], "Poids cible (%)": 100*t["weight"],
                               **({"Voix": t["votes"], "Consensus (%)": 100*t["consensus"]} if mode in E98 else {}),
                               "Montant indicatif ($)": last.nav*t["weight"]} for t in latest["targets"]],
                             hide_index=True, width="stretch")
            else:
                st.caption("Aucun achat proposé par le pilote.")
        elif mode in E74:
            if mode in ("E74-C5-D", "E74-B5-C"):
                risk = latest["risk"]
                st.caption(f"Montant conservé avant exception et protection mixte {1-risk['cut']/4:.0%} "
                           f"· Séances de confirmation restantes {risk['wait']}")
            if latest["targets"]:
                st.dataframe([{"Titre": t["symbol"], "Poids proposé (%)": 100*t["base"],
                               "Taille conservée (%)": 100*t["factor"], "Exception E71-D": t["exception"],
                               "Poids cible (%)": 100*t["weight"], "Montant indicatif ($)": last.nav*t["weight"]}
                              for t in latest["targets"]], hide_index=True)
            else:
                st.caption("Aucun achat proposé par le pilote.")
        elif latest["targets"] and mode == "E53":
            st.dataframe([{"Part":t["sleeve"],"Titre":t["symbol"], "Poids dans la part (%)":100*t["weight"],
                           "Montant indicatif ($)":latest["sleeves"][t["sleeve"]-1]["state"]["nav"]*t["weight"]}
                          for t in latest["targets"]], hide_index=True)
        elif latest["targets"] and witness:
            st.dataframe([{"Titre": t["symbol"], "Quantité maximale": t["shares"],
                           "Clôture ($)": t["close"], "Montant indicatif ($)": t["close"]*t["shares"]}
                          for t in latest["targets"]], hide_index=True)
            st.caption("Achats simulés à l’ouverture suivante, en actions entières et sous réserve du capital disponible.")
        elif latest["targets"] and mode == "E114-A":
            st.dataframe([{"Titre": t["symbol"], "Taille E33 (%)": 100*a["e33"],
                           "Facteur E113 (%)": 100*a["e113"], "Taille retenue (%)": 100*t["factor"],
                           "Poids cible (%)": 100*t["weight"], "Montant indicatif ($)": last.nav*t["weight"]}
                          for t in latest["targets"] for a in [latest["decisions"][t["symbol"]]]], hide_index=True)
        elif latest["targets"] and mode == "E33":
            st.dataframe([{"Titre": t["symbol"], "Taille E26 (%)": 100*a["e26"],
                           "Plafond E33 (%)": 100*a["cap"] if "cap" in a else None,
                           "Taille retenue (%)": 100*t["factor"], "Poids cible (%)": 100*t["weight"],
                           "Dépôt SEC": a.get("filed"), "Motif": _e33_reason(a)}
                          for t in latest["targets"] for a in [latest["decisions"][t["symbol"]]]], hide_index=True)
        elif latest["targets"] and (mode in e28.LABELS or mode in ("E42", "E43", "E55", "E56", "E113")):
            st.dataframe([{"Titre":t["symbol"], "Taille conservée (%)":100*t["factor"],
                           "Poids cible (%)":100*t["weight"],"Montant indicatif ($)":last.nav*t["weight"]}
                          for t in latest["targets"]], hide_index=True)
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
        if mode in ("E42", "E43") and latest.get("decisions"):
            model = latest["model"]
            st.write(f"**Décisions {mode} sur la sélection LONG**")
            st.caption(f"Modèle {model['quarter']} · {model['training']} exemples. "
                       "Plus le score de risque est élevé, plus la taille peut être réduite. "
                       "Le pilote choisit les achats selon les places disponibles.")
            targets = {t["symbol"] for t in latest["targets"]}
            st.dataframe([{"Titre": s, "Score de risque": round(a["risk"], 4),
                           "Variables disponibles sur 43": a["available"], "Taille retenue (%)": 100*a["factor"],
                           "Achat proposé": s in targets}
                          for s, a in latest["decisions"].items()], hide_index=True)
            st.caption("Les variables manquantes sont signalées au modèle et remplacées par leur médiane "
                       "d’apprentissage. Les historiques de rangs et de résultats se constituent au fil des séances.")
        if mode == "E37" and latest.get("decisions"):
            st.write("**Classement E37 avant attribution des places**")
            st.dataframe([{"Titre": s, "Rang E37": i, "Rang pilote B29": latest["reference_ranking"].index(s)+1,
                           "Score LONG (%)": round(a["score"]*100,2), "Observations": a["observations"],
                           "Percentile": round(a["percentile"]*100,2) if a["percentile"] is not None else None,
                           "Proposé": any(t["symbol"] == s for t in latest["targets"])}
                          for i,s in enumerate(latest["ranking"],1) for a in [latest["decisions"][s]]], hide_index=True)
            st.caption("Un percentile de 90 indique un score supérieur à environ 90 % des scores antérieurs "
                       "du même modèle. Sans historique suffisant, le rang du pilote est conservé.")
            if any(a["reason"] == "MISMATCH" for a in latest["decisions"].values()):
                st.warning("Certains scores LONG n’ont pas pu être reproduits. Leur priorité est inchangée.")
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
            st.dataframe([{"Date": t["day"], **({"Part":t["sleeve"]} if mode=="E53" else {"Pilote":t["leg"]} if mode=="E83-A" else {}), "Titre": t["symbol"],
                           "Opération": "Achat" if t["side"] == "buy" else "Vente",
                           "Quantité": t["qty"], "Prix ($)": t["price"], "Motif": t["reason"],
                           "Résultat net ($)": t.get("pnl")}
                          for t in reversed(frame.attrs["transactions"])], hide_index=True)
        daily = frame.drop(columns="index").rename(columns={
            "day": "Clôture", "nav": "Capital ($)", "cash": "Liquidités ($)", "positions": "Positions",
            "proposals": "Propositions J+1", "return_pct": "Rendement (%)", "dd_pct": "Drawdown (%)"})
        daily.attrs.clear()
        st.dataframe(daily.iloc[::-1], hide_index=True)
        st.download_button(f"Télécharger l’historique {mode} (CSV)",
                           daily.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                           file_name=f"{mode.lower()}_virtuel.csv", mime="text/csv",
                           key=f"paper_virtual_csv_{mode}", on_click="ignore")


def _e33_reason(a):
    from ihm.services.pilot_performance import E28_REASONS
    if "cap" in a:
        return {1.: "Trajectoires stables ou en reprise", .75: "Recul récent", .5: "Recul double ou persistant"}[a["cap"]]
    return "Hausse insuffisante" if a["reason"] == "NOT_RISING" else E28_REASONS.get(a["reason"], a["reason"])
