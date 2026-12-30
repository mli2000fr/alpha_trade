"""T3 / P1 form. No inherited production overrides or implicit model substitution."""
from dataclasses import asdict
from datetime import date
import json
from math import ceil
import subprocess
import uuid

import streamlit as st

from backtesting.winner_pilot_book import ARCHIVE, PilotSettings, RESEARCH_BATCH
from ihm.services.backtesting_runner import BacktestRunOptions, build_backtesting_command


def sources(root, ev, *, p2=False):
    choices = {ARCHIVE: ('Étude 2021–2026 • modèles annuels B et scores archivés',1790)}
    for path in sorted(root.glob('*/oracle_path/report.json'),reverse=True):
        try:
            r = json.loads(path.read_bytes())
            p = json.loads((path.parent/'protocol.json').read_bytes())
            batch = path.parent.parent.name
            if (r['status']!='completed' or not r['serving_ready'] or p['horizon']!=10 or
                    p['directional_contract']['feature_mode']!='compact_volatility'):
                continue
            suffix = 'B seul'
            if ev:
                if (path.parent/'expected_value/manifest.json').is_file():
                    suffix = 'espérance du batch'
                elif batch==RESEARCH_BATCH:
                    suffix = 'espérance de recherche 2026 uniquement'
                else:
                    continue
            if p2:
                if p.get('p2_contract'):
                    if (type(r.get('p2_virtual_only')) is not bool
                            or r['p2_virtual_only'] != p['p2_contract']['virtual_only']
                            or not (path.parent/'p2/manifest.json').is_file()):
                        continue
                    suffix = 'P2 du batch · ' + ', '.join(map(str, r['p2_years']))
                else:
                    suffix += ' · P2 externe 2026–2027'
            choices[batch] = (f'{batch} • {suffix}',len(p['universe']))
        except (OSError,ValueError,TypeError,KeyError):
            continue
    return choices


def p2_default_dates(root, batch, today):
    """Start at the second NYSE session so the first signal has a model in the same year."""
    from modelFactory.oracle.build_labels import nyse_sessions
    from service.q051_paper.virtual_p2 import HASHES

    folder = root/batch/'oracle_path'
    report = json.loads((folder/'report.json').read_bytes())
    years = set(report.get('p2_years', HASHES))
    if batch == RESEARCH_BATCH:
        years &= {2026}
    else:
        ev = json.loads((folder/'expected_value/manifest.json').read_bytes())
        years &= {m['year'] for m in ev['models']}
    if not years:
        raise ValueError('Aucune année commune aux modèles P2 et d’espérance.')
    year = max((y for y in years if y <= today.year),default=min(years))
    first = nyse_sessions(date(year,1,1),date(year,1,15))
    return first[1].date(), min(today,date(year,12,31))


def render_pilot(root):
    st.caption('Backtest isolé, sans ordre broker. Oracle H10 TOP10 % → B TOP10 LONG, score > 0,50 '
               'et AUC ≥ 0,50. Entrée à l’ouverture J+1, SL 5 %, sortie à l’ouverture de la 11ᵉ séance. '
               'Sans anti-SL, TP, trailing, B4 ni filtre de régime.')
    with st.container(border=True):
        ev = st.checkbox('Reclassement par espérance de gain net',key='bt_wp_pilot_ev')
        t3 = st.checkbox('Reclassement T3 selon le risque du portefeuille',disabled=not ev,
                         key='bt_wp_pilot_t3' if ev else 'bt_wp_pilot_t3_off') and ev
        if not ev:
            st.caption('T3 est inactif. Les achats suivent le classement LONG du modèle B.')
        pilot = st.checkbox('Portefeuille pilote',key='bt_wp_pilot_enabled')
        col1,col2,col3 = st.columns(3)
        capital = col1.number_input('Capital virtuel du pilote ($)',1000.,1e9,step=1000.,
                                    key='bt_wp_pilot_capital',disabled=not pilot)
        positions = col2.number_input('Positions simultanées du pilote' if pilot else 'Positions simultanées du compte',
                                      1,50,key='bt_wp_pilot_positions')
        weight = col3.number_input('Poids maximal par titre (%)',5.,100.,step=1.,key='bt_wp_pilot_weight')
        modes = {'P1-A':'P1-A — Recul intraday (70 à 100 %)', 'P1-B':'P1-B — Trois risques (50 à 100 %)',
                 'T3':'Taille intégrale (100 %)'}
        if pilot:
            if t3:
                modes['P2'] = 'P2 brut — Reclassement et modulation de P1-A'
            st.session_state.setdefault('bt_wp_pilot_sizing',st.session_state.get('bt_wp_last_size','P1-A'))
            if st.session_state['bt_wp_pilot_sizing'] not in modes:
                st.session_state['bt_wp_pilot_sizing'] = 'P1-A'
            sizing = st.selectbox('Gestion de la taille des positions',list(modes),
                                  format_func=modes.get,key='bt_wp_pilot_sizing')
            st.session_state['bt_wp_last_size'] = sizing
            if sizing in ('P1-A','P2') and t3 and st.checkbox(
                    'P4 — Réduire de moitié les nouveaux achats en cas de dégradation individuelle',
                    key='bt_wp_pilot_decay',
                    help='Comparer avec la dernière sélection B du titre dans les cinq séances précédentes. '
                         'Réduction uniquement si le score LONG baisse et le rang Oracle recule avec les mêmes modèles. '
                         'Le suivi commence au premier signal du backtest.'):
                sizing = 'P2-P4' if sizing=='P2' else 'P4'
            st.caption('Le pilote accepte les fractions. Le compte simulé suit ses achats en titres entiers. '
                       'Les deux respectent le même plafond de positions et de poids à l’entrée.')
            if sizing in ('P2','P2-P4'):
                st.caption('P2 combine ses rangs et ceux de T3 à parts égales. Il module la taille P1-A de ±20 % '
                           'dès le premier achat, sans dépasser le poids du pilote. P1-A démarre à 75 %.')
                if sizing=='P2-P4':
                    st.caption('P4 intervient après le calcul du montant P2 brut. Seuls les nouveaux achats sont concernés.')
            elif sizing!='T3':
                st.caption('Taille initiale de 75 % tant que les 252 séances précédentes comptent moins de 60 achats du pilote.')
        else:
            sizing = 'T3'
            st.caption('Le compte simulé achète directement en titres entiers, sans réduction P1.')
        st.session_state.setdefault('bt_wp_pilot_mixed', True)
        mixed = sizing == 'P2-P4' and st.checkbox(
            'Protection mixte 10/5/6/75 — alléger de 50 % les positions perdantes',
            key='bt_wp_pilot_mixed',
            help='Sur 10 séances : rendement négatif, retard ≥ 5 points sur SPY et au moins 6 stops '
                 'sur les 10 dernières sorties. Achats à 75 %. À l’activation, vente de la moitié des '
                 'positions en perte ; rachat possible à la désactivation. SL5 et H11 inchangés. '
                 'Décochez pour retrouver le témoin P2 brut + P4.')
    settings = PilotSettings(ev,t3,pilot,capital,positions,weight/100,sizing,mixed_protection=mixed)
    profile = st.session_state.get('bt_winner_profile_choice')
    if profile in ('p4','p2_p4') and not settings.uses_p4:
        st.caption('Réduction P4 désactivée pour ce backtest.')
    if profile in ('p2','p2_p4') and not settings.uses_p2:
        st.warning('P2 est inactif avec ces réglages. Pour le rétablir, cliquez sur « Réappliquer le profil choisi ».')
    choices = sources(root,ev,p2=settings.uses_p2)
    from ihm.components.winner_source import replay_dates, select_source
    batch = select_source(root, choices, label='Source des prédictions',
                          format_func=lambda x:choices[x][0], key='bt_pilot_source')
    archived = batch==ARCHIVE
    coverage = .93
    if archived:
        st.caption('Les ordres sont recalculés à partir des signaux et prix archivés. '
                   'Aux changements d’année sans espérance disponible, le rang B est conservé.')
        from backtesting.winner_pilot_data import CACHE, P2_SIGNALS
        if not (CACHE/'cache.json').is_file() or (settings.uses_p2 and not P2_SIGNALS.is_file()):
            st.error('Les données de l’étude ne sont pas installées sur ce PC. Choisir un batch B compatible.')
            st.stop()
    else:
        from modelFactory.oracle_path.predict import prediction_coverage_ratio
        coverage = st.number_input('Couverture minimale des prédictions dans l’univers (%)',
            min_value=1.,max_value=100.,value=float(100*prediction_coverage_ratio()),key='bt_wp_pilot_coverage')/100
        st.caption('Prédictions Oracle et B déjà enregistrées requises dès la séance précédant la première entrée. '
                   'Le modèle d’espérance est évalué sur les données du signal si le reclassement est coché.')
        if settings.uses_p2:
            st.caption('Les scores P2 sont vérifiés sur les mêmes candidats B. Chaque année de signal '
                       'nécessite ses propres modèles P2 et d’espérance, y compris pour la première entrée.')
    research = batch==RESEARCH_BATCH and ev
    if research:
        st.warning('Ce batch ne contient pas de modèle d’espérance. Cette source utilise les poids de recherche '
                   '2026 de P5 et exige des signaux datés de 2026.')
    default_start = date(2021 if archived else 2026,1,1)
    default_end = date(2026,10,1) if archived else date.today()
    if settings.uses_p2 and not archived:
        try:
            default_start,default_end = p2_default_dates(root,batch,date.today())
        except (OSError,ValueError,KeyError,RuntimeError,IndexError) as exc:
            st.error(f'Plage de prédiction P2 indisponible. {exc}')
            st.stop()
    default_start,default_end = replay_dates(batch,default_start,default_end)
    left,right = st.columns(2)
    start = left.date_input('Début du backtest',value=default_start,key=f'bt_pilot_start_{batch}')
    end = right.date_input('Fin du backtest',value=default_end,key=f'bt_pilot_end_{batch}')
    equity = left.number_input('Capital initial du compte simulé ($)',min_value=50.,step=100.,key='bt_winner_equity')
    cost = right.number_input('Frais par achat ou vente (points de base)',min_value=.01,max_value=1000.,
                              step=1.,key='bt_winner_costs')
    if end<start or (archived and (start<date(2021,1,1) or end>date(2026,10,1))):
        st.error('Vérifier la période. Les archives couvrent le 01/01/2021 au 01/10/2026 inclus.')
        st.stop()
    if ev and cost!=8.:
        st.caption('Les frais modifient la simulation. Les modèles restent entraînés avec 8 points de base par opération.')
    st.caption('Minimum 50 $ par achat, exposition à l’achat 1×. Les cours journaliers remplacent les séances '
               '5 minutes incomplètes. Le drawdown intraday peut être sous-estimé.')
    options = BacktestRunOptions(start=start.isoformat(),end=end.isoformat(),equity=equity,
        ml_mode='off',winner_enabled=True,winner_symbol_source='model-universe',
        winner_pilot_settings=asdict(settings),winner_top_n=ceil(.1*choices[batch][1]),
        winner_per_symbol_long_enabled=True,winner_per_symbol_top_long=10,
        winner_per_symbol_min_long_probability=.5,winner_per_symbol_min_long_auc=.5,
        winner_cost_per_leg_bps=cost,winner_research_assumptions=True,winner_daily_entry_enabled=True,
        winner_factor_model=False,winner_drawdown_controller_enabled=False,winner_options_filter_enabled=False,
        winner_min_oracle_coverage=coverage,oracle_batch_id=batch,max_positions=positions,account_type='margin',
        margin_interest_rate=.065,output_dir=f'artifacts/winner_replays/ihm-{uuid.uuid4().hex}')
    with st.expander('Commande de simulation'):
        st.code(subprocess.list2cmdline(build_backtesting_command('run',options)),language='text')
    return options
