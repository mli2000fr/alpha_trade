"""The per-symbol B option is independent of Oracle amplitude inputs."""
import streamlit as st


def render_expected_value(bundle, feature_mode, horizon):
    eligible = bool(bundle and feature_mode == 'compact_volatility' and horizon == 10)
    key = 'pipeline_ml_path_expected_value'
    # Keep an explicit opt-out when the user temporarily changes horizon.
    preference = key + '_preference'
    def remember():
        st.session_state[preference] = st.session_state[key]
    st.session_state[key] = eligible and st.session_state.get(preference, True)
    active = st.checkbox('Entraîner le reclassement par espérance de gain', key=key,
        disabled=not eligible, on_change=remember,
        help='Oracle H10 et per-symbol B requis. Les trois modèles communs apprennent sur le TOP 10 % '
             'historique Oracle hors échantillon, avant la sélection LONG. SL 5 %, sortie open11 et frais de 0,08 % par côté.')
    if active and eligible:
        st.caption('Trois modèles supplémentaires par année estiment la probabilité de gain, le gain moyen '
                   'et la perte moyenne. Entraînement uniquement. Le classement utilisé pour les achats reste inchangé.')
    elif not eligible:
        st.caption('Pour entraîner le reclassement, sélectionner Oracle parcours H10, le bundle per-symbol et la volatilité inhabituelle B.')
    return bool(eligible and active)


def render_p2(expected_value):
    key = 'pipeline_ml_path_p2'
    preference = key + '_preference'

    def remember():
        st.session_state[preference] = st.session_state[key]

    st.session_state[key] = expected_value and st.session_state.get(preference, False)
    active = st.checkbox('Entraîner les modèles supplémentaires P2 brut', key=key,
        disabled=not expected_value, on_change=remember,
        help='Trois modèles communs aux titres, par année, sur les 29 variables B et le rang Oracle. '
             'Le portefeuille virtuel P2 utilise ces modèles lorsque ce batch est sélectionné.')
    if not expected_value:
        st.caption('Pour activer P2, choisir Oracle H10, le bundle per-symbol B et le reclassement par espérance de gain.')
    elif active:
        st.caption('P2 estime le risque de toucher le SL pendant les deux premières séances, '
                   'la probabilité de gain net et celle d’un gain net supérieur à 20 %. '
                   'Le profil PAPER P2 brut + P4 peut utiliser ces modèles. L’entraînement seul ne l’active pas.')
    return bool(expected_value and active)


def render_volatility_features(enabled):
    active=st.checkbox('Volatilité inhabituelle — per-symbol (B)',value=True,
        key='pipeline_ml_path_directional_volatility',disabled=not enabled,
        help='Ajoute aux 24 variables par titre la volatilité sur 60/120 séances et les écarts '
             'de volatilité 20/60/120 séances à leur niveau habituel : 29 variables LONG/SHORT. '
             'Concerne le bundle Oracle parcours ; les variables de l’Oracle restent inchangées.')
    if enabled:
        st.caption('Variables par titre : '+('29 — groupe B (24 existantes + 5 de volatilité).' if active
            else '24 — configuration compacte historique.'))
    return 'compact_volatility' if enabled and active else 'compact'


def render_anti_sl_features(bundle,feature_mode,horizon):
    eligible=bool(bundle and feature_mode=='compact_volatility' and horizon==10)
    key='pipeline_ml_path_anti_sl'
    preference=key+'_preference'
    def remember():
        st.session_state[preference]=st.session_state[key]
    st.session_state[key]=eligible and st.session_state.get(preference,False)
    active=st.checkbox('Ajouter le filtre anti-SL — trajectoire dix séances',key=key,disabled=not eligible,on_change=remember,
        help='Bundle H10/B29 : entraîne une tête commune à 44 variables pour le risque de SL durant la première séance. '
             'Le veto est appliqué automatiquement après le TOP LONG si le batch contient cette tête, sans remplacement.')
    if active and eligible:
        st.caption('Même batch : Oracle H10 + per-symbol B + anti-SL. Validation OOF causale ; seuil fixé sur la calibration. '
                   'Les dix séances décrivent les données passées, pas dix séances protégées contre les stops.')
    return bool(eligible and active)
