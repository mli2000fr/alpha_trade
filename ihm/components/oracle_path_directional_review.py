"""Read-only review of the batch's archived per-symbol ranking."""
import streamlit as st


def render_p2(engine,root,protocol,batch,day,ranked):
    from modelFactory.oracle_path import p2_predictions as p2
    from sqlalchemy.exc import SQLAlchemyError

    if not p2.enabled(protocol):
        return
    st.markdown("#### P2 brut · candidats du portefeuille virtuel")
    try:
        selected = p2.candidates(root,ranked,len(protocol['universe']))
        if selected.empty:
            st.info("Aucun candidat B pour P2 à cette séance.")
            return
        with engine.connect() as conn:
            saved = p2.read(conn,batch,[day])
        p2.verify(root,selected,saved)
        st.caption("TOP 10 % Oracle → TOP10 LONG B avant anti-SL et GPT. Les scores bruts servent à classer "
                   "les titres. Le classement final dépend du risque T3 et des positions du portefeuille.")
        names = {'symbol':'Titre','oracle_rank':'Rang Oracle','long_probability':'Score LONG',
                 'p2_early':'SL séances 1–2','p2_win':'Gain net positif','p2_tail':'Gain net > 20 %',
                 'p2_score':'Score P2 (−1 à +1)'}
        display = saved.sort_values(['p2_score','oracle_rank'],ascending=[False,True])
        st.dataframe(display[list(names)].rename(columns=names),hide_index=True,use_container_width=True)
    except (OSError,ValueError,KeyError,SQLAlchemyError) as exc:
        st.warning('P2 indisponible. Relancer ML Predict avec un batch compatible.' if isinstance(exc,SQLAlchemyError)
                   else f'P2 indisponible. {exc}')


def render_daily_p2(base,record):
    """Show only the dated virtual decision linked to this model and session."""
    import pandas as pd
    from datetime import date
    from service.q051_paper.pilot_journal import read_record

    try:
        day = date.fromisoformat(record['trade_date'])
        path = base/'p2-signals-v1'/f'{day}.json'
        if not path.is_file():
            return
        data = read_record(path)['data']
        if (data['inputs']['batch'] != record['batch_id']
                or data['inputs']['protocol_sha256'] != record['protocol_sha256']):
            return
        st.markdown("#### P2 brut · classement virtuel de la séance")
        st.caption("Le rang combine T3 et P2 avant GPT. Les cibles sont indicatives et ne génèrent aucun ordre Alpaca.")
        targets = {t['symbol'] for t in data['targets']}
        rows = []
        for rank, symbol in enumerate(data['ranking'],1):
            values = data['p2_scores'][symbol]
            rows.append({'Rang T3 + P2':rank,'Titre':symbol,'SL séances 1–2':values['early'],
                         'Gain net positif':values['win'],'Gain net > 20 %':values['tail'],
                         'Score P2':values['score'],'Cible virtuelle':symbol in targets})
        if rows:
            st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
        else:
            st.info("Aucun candidat virtuel P2 pour cette séance.")
    except (OSError,ValueError,TypeError,KeyError):
        st.warning("Journal P2 virtuel indisponible ou incomplet pour cette séance.")


def render(options):
    from modelFactory.oracle_path.directional import requested,read_predictions
    from modelFactory.oracle_path.predict import load_contract
    from common.us_signal_date import resolve_us_signal_date
    from ihm.services.db import safe_query,get_engine
    batch=options.ml_live_predict_batch_id or options.ml_predict_batch_id
    if not batch or not requested(options.ml_artifacts_dir,batch):return False
    st.markdown('#### TOP Oracle → classement LONG par titre')
    st.caption('Les deux branches sont entraînées. Seul LONG est utilisé pour la sélection ; '
               'le score SHORT est affiché pour information. Aucun filtre options/GPT ne remplace ce classement.')
    try:
        root,protocol,_,_=load_contract(options.ml_artifacts_dir,batch)
        day=resolve_us_signal_date(options.trade_date or None)
        frame=safe_query('SELECT prediction_date AS date,symbol,proba_extreme FROM oracle_extreme_predictions '
            'WHERE batch_id=:batch AND prediction_date=:day',dict(batch=batch,day=day))
        if frame.empty:
            st.info(f'Aucune prédiction enregistrée pour ce batch et la séance {day}. Lancer l’étape 10.')
            return True
        ranked=read_predictions(get_engine(),root,frame,batch)
        full_ranking=ranked
        from modelFactory.oracle_path.anti_sl import enabled as anti_enabled
        has_anti=anti_enabled(protocol)
        if has_anti:
            st.info('Anti-SL du batch appliqué automatiquement après le TOP LONG ; aucun remplacement. '
                    'Une abstention faute de modèle causal/features est indiquée explicitement.')
        ranked=ranked[ranked.oracle_rank.le(protocol['directional_contract']['oracle_top_n'])].sort_values('oracle_rank')
        names={'symbol':'Symbole','oracle_rank':'Rang Oracle','proba_extreme':'Score amplitude',
               'long_probability':'Probabilité gain LONG','short_probability':'Probabilité gain SHORT — non utilisée',
               'long_rank':'Rang LONG','selected':'Retenu LONG','reason':'Motif'}
        if has_anti:names.update(anti_sl_probability='Risque SL première séance',anti_sl_threshold='Seuil anti-SL',
            anti_sl_rejected='Exclu anti-SL',anti_sl_status='Statut anti-SL')
        st.caption(f'Séance {day} · batch {batch} · Oracle et modèles par titre H{protocol["directional_contract"]["horizon_sessions"]} · '
                   f'TOP{protocol["directional_contract"]["selected_n"]} LONG au maximum. '
                   'Le risque peut ensuite refuser une entrée ; un titre déjà détenu n’est pas remplacé.')
        st.dataframe(ranked[list(names)].rename(columns=names),hide_index=True,use_container_width=True)
        render_p2(get_engine(),root,protocol,batch,day,full_ranking)
    except (OSError,ValueError,KeyError) as exc:
        st.warning(f'Classement de ce batch indisponible ou non qualifié : {exc}')
    return True
