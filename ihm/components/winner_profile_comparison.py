"""Show the archived reference, independently of the current form's edits."""
import json
import hashlib
from io import BytesIO
import zipfile
from pathlib import Path

import pandas as pd
import streamlit as st
from service.q051_paper.e28 import LABELS as E28_LABELS
from common.virtual_portfolios import FOLLOWUPS

PROJECT=Path(__file__).resolve().parents[2]
STUDY=PROJECT/'artifacts/research/us_winner_q051_risk_budget/20261109-v1'
BASE=PROJECT/'artifacts/research/us_winner_continuous_q051_q088/20261108-v2'
VARIANTS=PROJECT/'artifacts/research/us_q051_selection_variants/20261115-v1'
CLASSIC=PROJECT/'artifacts/research/us_q051_classic_top10/20261115-v1'
FEATURE_GROUPS=PROJECT/'artifacts/research/us_q051_feature_groups/20261116-lot1'
ANTI_SL=PROJECT/'artifacts/research/us_q051_b_early_sl/20261116-v1'
ENTRY_CEILING=PROJECT/'artifacts/research/us_q051_entry_ceiling/20261127-v1'
PRICE_REPAIR=PROJECT/'artifacts/research/us_q051_price_repair/20261129-v1'
REALISM_AUDIT=PROJECT/'doc/backtesting/audit_realisme_comparaison_q051_20261129.md'
REPAIR_REPORT=PROJECT/'doc/backtesting/q051_prix_corriges_20261129.md'
VOL20_ONLY=PROJECT/'artifacts/research/us_q051_vol20_only/20261129-v1'
VOL20_ONLY_LABEL='Vol20 seul, sans régime — TOP10'
C_BUDGET=PROJECT/'artifacts/research/us_q051_modulated_budget/20261130-v1'
C_LABEL='C — Vol25/20, bascule corrigée — TOP10'
C_GUIDE=PROJECT/'doc/backtesting/q051_budget_module_20261130.md'
EV_STUDY=PROJECT/'artifacts/research/us_b_ev_capital/20261212-v1'
EV_LABEL='B + reclassement par espérance de gain — TOP10'
PILOT_LABELS={'T3':'T3 — Portefeuille pilote','P1A':'P1-A — Recul intraday','P1B':'P1-B — Trois risques',
              'P2':'P2 brut — Reclassement et taille des positions',
              'P4':'P1-A + dégradation individuelle (P4)',
              'P1A_P3B':'P1-A + P3-B', 'P2_P4':'P2 brut + P4'}
EV_GUIDE=PROJECT/'doc/backtesting/us_b_ev_capital_20261212.md'
GUIDE=PROJECT/'doc/backtesting/guide_reconstruction_comparaison_q051.md'
GUIDE_ANNEX_FILES=('contrats_et_configurations.json','modeles_annuels.csv',
    'fenetres_per_symbol_long.csv','folds_oracle.csv','tetes_anti_sl.csv','variables.json',
    'univers_q051.txt','univers_b.txt','integrite_documentation.json')
CURVE_LABELS=('Q051 témoin — TOP5','Volatilité 20 % + régime — TOP5',
              'Volatilité 20 % + régime — TOP10','Q051 témoin — TOP10',
              'Témoin B — 24 variables, mêmes Oracle','B seul — 29 variables, TOP10',
              'B + anti-SL témoin — TOP10',
              'Q051 témoin TOP10 — plafond, attente deux séances','SPY')
CREDIBILITY_ORDER=(CURVE_LABELS[8],VOL20_ONLY_LABEL,CURVE_LABELS[2],CURVE_LABELS[1],C_LABEL,CURVE_LABELS[0],
                   CURVE_LABELS[5],CURVE_LABELS[3],EV_LABEL,*PILOT_LABELS.values(),
                   CURVE_LABELS[6],CURVE_LABELS[4],CURVE_LABELS[7],*E28_LABELS.values(),*FOLLOWUPS.values())
DISPLAY_LABELS={CURVE_LABELS[1]:'Vol20 + régime — TOP5',CURVE_LABELS[2]:'Vol20 + régime — TOP10'}
# Qualitative validation priorities, not estimated probabilities or fitted scores.
# Core data/execution limitations apply to all ML strategies, including the top five.
PROFILE_ASSESSMENTS={
    **{label:dict(credibility='Reproduction contrôlée des 1 443 clôtures historiques',
           feasibility='Suivi du pilote virtuel et achats en titres entiers',
           reliability='À confirmer sur de nouvelles séances. Couverture intraday partielle',
           reason={'T3':'Reclassement du TOP10 B avec le risque marginal baissier et un pilote de cinq positions.',
                   'P1A':'Même pilote T3, réduction des tailles selon le recul intraday sur 20 séances.',
                   'P1B':'Même pilote T3, trois mesures de baisse sur 20 et 60 séances.',
                   'P2':'Trois scores bruts modifient le rang T3 et la taille P1-A. Résultat sensible aux frais.',
                   'P1A_P3B':'Avant T3, la durée perdante estimée réduit les espérances positives. Taille P1-A.',
                   'P2_P4':'Rang et taille P2 brut, puis demi-achat en cas de dégradation individuelle du signal.',
                   'P4':'P1-A réduit de moitié un nouvel achat si le score LONG et le rang Oracle reculent sur cinq séances.'}[key])
       for key,label in PILOT_LABELS.items()},
    EV_LABEL:dict(credibility='Prix et trésorerie contrôlés sur cinq capitaux de départ',
        feasibility='Trois modèles supplémentaires par année pour trier les achats',
        reliability='À confirmer. Très sensible au capital initial et aux quantités entières',
        reason='Même sélection que B. Le reclassement améliore rendement et DD pour trois montants sur cinq, avec un taux gagnant plus faible.'),
    CURVE_LABELS[8]:dict(credibility='Référence simple ; dividendes et frais exclus',
        feasibility='La plus simple : achat conservé',reliability='Réplication simple ; rendement futur inconnu',
        reason='Point de comparaison le plus facile à reproduire, sans sélection ML ni sorties fréquentes.'),
    VOL20_ONLY_LABEL:dict(credibility='Prix et comparaison appariée contrôlés ; exploratoire',
        feasibility='Intermédiaire : modèles, covariance, SL et échéance',reliability='À confirmer ; risque historique réduit',
        reason='Priorité active : budget de risque conservé, moins de règles et de dépendances que la variante avec régime.'),
    CURVE_LABELS[2]:dict(credibility='Prix et comparaison appariée contrôlés ; exploratoire',
        feasibility='Intermédiaire : Vol20 et filtre SPY',reliability='À confirmer ; DD historique le plus faible de ces profils',
        reason='Priorité pour la prudence : DD simulé réduit, avec une règle SPY supplémentaire à valider.'),
    CURVE_LABELS[1]:dict(credibility='Prix et comparaison appariée contrôlés ; exploratoire',
        feasibility='Intermédiaire : mêmes dépendances que TOP10',reliability='À confirmer ; aucun avantage observé face au TOP10 protégé',
        reason='Alternative protégée, mais rendement et DD moins favorables que TOP10 sur la période étudiée.'),
    C_LABEL:dict(credibility='Prix, cibles et calendrier causal contrôlés ; règle issue des audits',
        feasibility='Plus complexe : budget permanent et état de protection quotidien',
        reliability='À confirmer ; années déjà utilisées pour définir les règles',
        reason='Compromis historique rendement/DD intéressant ; priorité derrière les protections permanentes plus simples.'),
    CURVE_LABELS[0]:dict(credibility='Prix réalisés contrôlés ; exploratoire',
        feasibility='Plus simple : entrée J+1, SL et échéance',reliability='À confirmer ; exposition élevée et DD important',
        reason='Témoin opérationnel simple pour mesurer les protections ; risque historique élevé sans Vol20.'),
    CURVE_LABELS[5]:dict(credibility='Prix réalisés contrôlés ; autre famille Oracle',
        feasibility='Plus simple : mêmes sorties, variables de modèle supplémentaires',reliability='À confirmer ; DD élevé malgré le rendement',
        reason='Candidat offensif à valider ; comparer B à son témoin apparié, pas directement aux seuls modèles Q051.'),
    CURVE_LABELS[3]:dict(credibility='Prix corrigés et réalisés contrôlés ; exploratoire',
        feasibility='Plus simple : mêmes opérations que le témoin TOP5',reliability='À confirmer ; davantage de risque sans avantage observé face à TOP5',
        reason='Exécution simple, mais priorité réduite face à TOP5 après correction des prix.'),
    CURVE_LABELS[6]:dict(credibility='Prix contrôlés ; réserve sur un label anti-SL',
        feasibility='Plus complexe : tête anti-SL et seuil supplémentaires',reliability='À confirmer ; effet variable selon les années',
        reason='Le rendement élevé ne lève pas la réserve de label ni le besoin de confirmer l’apport du filtre.'),
    CURVE_LABELS[4]:dict(credibility='Témoin apparié contrôlé ; exploratoire',
        feasibility='Plus simple : mêmes opérations quotidiennes',reliability='À confirmer ; sert surtout à mesurer l’apport de B',
        reason='Contrôle expérimental crédible, mais priorité faible pour un déploiement autonome.'),
    CURVE_LABELS[7]:dict(credibility='Réserve : couverture des données qualifiée après la séance',
        feasibility='La plus complexe : plafond, attente et suivi intraday',reliability='À confirmer ; hypothèses de remplissage et DD élevé',
        reason='Dernière priorité : restriction de données connue après coup et exécution plus difficile à reproduire.')}
for mode,label in E28_LABELS.items():
    PROFILE_ASSESSMENTS[label]=dict(
        credibility='Simulation historique E26, compte entier à 4 000 $',
        feasibility='Suivi virtuel à la clôture après la sélection LONG',
        reliability='À confirmer sur de nouvelles dates, historique déjà étudié',
        reason=('Référence B29 avec P2 brut, P4 et protection mixte.' if mode=='E28-B29' else
                'Même pilote que B29. Cinq indicateurs financiers modulent le montant des nouveaux achats.'))
for mode,label in FOLLOWUPS.items():
    PROFILE_ASSESSMENTS[label]=dict(
        credibility='Simulation historique à 4 000 $, variante exploratoire',
        feasibility='Suivi virtuel indépendant après la sélection LONG',
        reliability='À confirmer sur de nouvelles séances',
        reason={'E33':'Plafonds de taille E26 selon les ventes et les marges sur trois trimestres.',
                'E37':'Priorité des achats B29 selon la rareté du score LONG sur 126 séances.',
                'E42':'Risque LONG commun aux titres. Achats B29 à 100 %, 75 % ou 50 % depuis janvier 2023.',
                'E43':'Risque LONG commun aux titres. Achats B29 à 100 % ou 50 % depuis janvier 2023.'}[mode])
CREDIBILITY_REASONS={label:assessment['reason'] for label,assessment in PROFILE_ASSESSMENTS.items()}


def display_curve_label(label):
    return DISPLAY_LABELS.get(label,label)


def credibility_labels(labels):
    order={label:i for i,label in enumerate(CREDIBILITY_ORDER)}
    return sorted(labels,key=lambda label:order.get(label,len(order)))


def credibility_table(table):
    """One visible order for checkbox list, table and chart legend."""
    order={label:i+1 for i,label in enumerate(CREDIBILITY_ORDER)}
    result=table.copy()
    result['Priorité de validation']=result['Courbe'].map(order)
    return result.sort_values('Priorité de validation',kind='stable').reset_index(drop=True)


def display_comparison_table(table):
    result=credibility_table(table)
    result['Courbe']=result['Courbe'].map(display_curve_label)
    return result[['Priorité de validation',*[c for c in result if c!='Priorité de validation']]]


def profile_assessment_table(table):
    rows=[]
    for row in credibility_table(table).to_dict('records'):
        label=row['Courbe'];assessment=PROFILE_ASSESSMENTS[label]
        rows.append({'Priorité de validation':row['Priorité de validation'],'Profil':display_curve_label(label),
            'Crédibilité du test':assessment['credibility'],'Faisabilité opérationnelle':assessment['feasibility'],
            'Fiabilité':assessment['reliability'],'Pourquoi ce rang':assessment['reason']})
    return pd.DataFrame(rows)


def corrected_comparison_specs():
    """Publish the entire corrected set together, never partially completed runs."""
    path=PRICE_REPAIR/'published.json'
    if not path.is_file():return None
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
    manifest=read(path);validation=PROJECT/manifest['validation']
    if (manifest.get('status')!='PASS' or read(validation).get('status')!='PASS'
            or hashlib.sha256(validation.read_bytes()).hexdigest()!=manifest['validation_sha256']):
        raise ValueError('Publication corrigée non validée')
    specs=manifest['specifications']
    if set(specs)!=set(CURVE_LABELS[:-1]):raise ValueError('Comparaison corrigée incomplète')
    for label,spec in specs.items():
        folder=PROJECT/spec['folder'];proof=read(PROJECT/spec['validation'])
        if (proof.get('status')!='PASS' or proof.get('realized_price_scales') is not True
                or proof.get('pilot') is not False):raise ValueError('Prix réalisés non qualifiés : '+label)
        for file,key in [('report.json','report_sha256'),('equity-daily.csv','equity_sha256')]:
            if hashlib.sha256((folder/file).read_bytes()).hexdigest()!=spec[key]:
                raise ValueError('Archive corrigée modifiée : '+label)
    return specs


def standalone_vol20_spec():
    """Load only the requested Vol20-only case, with its complete archive proofs."""
    path=VOL20_ONLY/'comparison-publication.json'
    if not path.is_file():return None
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
    spec=read(path)
    if spec.get('status')!='PASS' or spec.get('vol20_enabled') is not True or spec.get('regime_enabled') is not False:
        raise ValueError('Publication Vol20 seul non qualifiée')
    for file,key in [('validation','validation_sha256'),('root_validation','root_validation_sha256')]:
        source=PROJECT/spec[file]
        if hashlib.sha256(source.read_bytes()).hexdigest()!=spec[key] or read(source).get('status')!='PASS':
            raise ValueError('Validation Vol20 seul modifiée')
    proof=read(PROJECT/spec['validation'])
    if proof.get('pilot') is not False or proof.get('realized_price_scales') is not True:
        raise ValueError('Prix réalisés Vol20 seul non qualifiés')
    folder=PROJECT/spec['folder']
    for file,key in [('report.json','report_sha256'),('equity-daily.csv','equity_sha256')]:
        if hashlib.sha256((folder/file).read_bytes()).hexdigest()!=spec[key]:
            raise ValueError('Archive Vol20 seul modifiée')
    report=read(folder/'report.json')
    if report.get('vol20_enabled') is not True or report.get('regime_enabled') is not False:
        raise ValueError('Contrat Vol20 seul incompatible')
    return spec


def standalone_c_spec():
    """Publish the completed C curve only after price and applied-budget proofs."""
    path=C_BUDGET/'comparison-publication.json'
    if not path.is_file():return None
    read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
    spec=read(path)
    if (spec.get('status')!='PASS' or spec.get('case')!='C_VOL25_20_RECOVERY'
            or spec.get('normal_target')!=.25 or spec.get('protected_target')!=.20):
        raise ValueError('Publication du profil C non qualifiée')
    for file in ('validation','root_validation','modulation_validation'):
        source=PROJECT/spec[file]
        if (hashlib.sha256(source.read_bytes()).hexdigest()!=spec[file+'_sha256']
                or read(source).get('status')!='PASS'):
            raise ValueError('Validation du profil C modifiée')
    proof=read(PROJECT/spec['validation'])
    modulation=read(PROJECT/spec['modulation_validation'])
    if (proof.get('pilot') is not False or proof.get('realized_price_scales') is not True
            or modulation.get('every_applied_target_checked') is not True
            or modulation.get('permanent_budget') is not True
            or modulation.get('case')!='C_VOL25_20_RECOVERY'):
        raise ValueError('Prix ou budget du profil C non qualifiés')
    folder=PROJECT/spec['folder']
    for file,key in [('report.json','report_sha256'),('equity-daily.csv','equity_sha256')]:
        if hashlib.sha256((folder/file).read_bytes()).hexdigest()!=spec[key]:
            raise ValueError('Archive du profil C modifiée')
    report=read(folder/'report.json')
    if (report.get('research_case')!='C_VOL25_20_RECOVERY' or report.get('permanent_budget') is not True
            or report.get('normal_target')!=.25 or report.get('protected_target')!=.20):
        raise ValueError('Contrat du profil C incompatible')
    return spec


def expected_value_archive():
    """Only the paired $4,000 case belongs on the common chart."""
    proof=EV_STUDY/'validated.json'
    if not proof.is_file():return None
    checks=json.loads(proof.read_text(encoding='utf-8'))
    summary=EV_STUDY/'comparison.csv'
    daily=EV_STUDY/'daily.csv'
    if (checks['status']!='PASS' or checks['cases']!=10 or checks['sessions']!=1443
            or not 0<=checks['max_cash_error']<1e-6
            or hashlib.sha256(summary.read_bytes()).hexdigest()!=checks['output']
            or hashlib.sha256(daily.read_bytes()).hexdigest()!=checks['daily_sha256']):
        raise ValueError('Comparaison par espérance de gain non validée')
    table=pd.read_csv(summary)
    row,=table[(table.initial==4000)&(table.case=='RERANK')].itertuples()
    equity=pd.read_csv(daily,index_col=0,parse_dates=True)['4000-RERANK'].tz_localize(None)
    if (len(equity)!=checks['sessions'] or equity.isna().any() or not (equity>0).all()
            or abs(100*(equity.iloc[-1]/4000-1)-row.return_pct)>1e-6
            or abs(closing_drawdowns(equity).min()-row.close_dd_pct)>1e-6):
        raise ValueError('Courbe du reclassement incompatible avec le bilan')
    return equity,dict(final_equity=row.final,return_pct=row.return_pct,max_drawdown_pct=row.dd_pct,
                       closed_lot_trades=row.n,win_pct=row.win_pct)


def e28_archive():
    path=PROJECT/'doc/backtesting/us_e28_virtuel_20261226/backtest.csv'
    if not path.is_file():
        return {}
    raw=path.read_bytes().replace(b'\r\n',b'\n')
    if hashlib.sha256(raw).hexdigest()!='257855734a5fbe2faaffcc9cca6f454e3ffeb60ff9e9c49409a4ddf707ff3973':
        raise ValueError('Courbes historiques E28 modifiées')
    frame=pd.read_csv(BytesIO(raw),index_col=0,parse_dates=True)
    return {label:(series,dict(final_equity=series.iloc[-1],return_pct=100*(series.iloc[-1]/4000-1)))
            for label,series in zip(E28_LABELS.values(),(frame.reference_8,frame.matched_8),strict=True)}


def virtual_archive():
    curves=e28_archive()
    for modes,folder,checksum in [
        (('E33','E37'),'us_e33_e37_virtuel_20261227','0f6023833ddc254da1eb80bc6264b414b6aa2a30a7572c5ccc40c3322e2984b5'),
        (('E42','E43'),'us_e42_e43_virtuel_20261227','b06816bb97fdcb84f787189d738c281579f152b282c8b15d868662eb8050e7ba'),
    ]:
        path=PROJECT/'doc/backtesting'/folder/'backtest.csv'
        if not path.is_file():
            continue
        raw=path.read_bytes().replace(b'\r\n',b'\n')
        if hashlib.sha256(raw).hexdigest()!=checksum:
            raise ValueError(f'Courbes historiques {modes[0]} et {modes[1]} modifiées')
        frame=pd.read_csv(BytesIO(raw),index_col=0,parse_dates=True)
        for mode in modes:
            label=FOLLOWUPS[mode]
            series=frame[mode]
            curves[label]=(series,dict(final_equity=series.iloc[-1],return_pct=100*(series.iloc[-1]/4000-1)))
    return curves


def pilot_archive():
    from backtesting.winner_pilot_data import STUDY as pilot_root, checked
    if not (PROJECT/pilot_root/'account4000.csv').is_file():
        return virtual_archive()
    rows=pd.read_csv(checked(pilot_root/'account4000.csv'))
    rows=rows[(rows['case']=='base') & (rows.initial==4000) & (rows.random_id==-1)]
    curves={}
    for key,label in PILOT_LABELS.items():
        if key in ('P1A_P3B','P2_P4'):
            folder=PROJECT/'artifacts/research/us_pilot_cross/20261214-v1'
            if not (folder/'results.csv').is_file() or not (folder/'curves.csv').is_file():
                continue
            name='P1A+P3B' if key=='P1A_P3B' else 'P1A+rank+size+P4'
            results=pd.read_csv(checked(folder/'results.csv',
                'be3f3b5a7595317e0ace2c153e76868612b15efdeb0b511164e792ae24cc1e92')).rename(columns={
                    'ret':'return_pct','dd':'dd_pct','close_dd':'close_dd_pct','win':'win_pct','closed':'n'})
            row,=results.loc[(results.name==name)&(results.initial==4000)&(results.cost=='8bp')].itertuples()
            daily=pd.read_csv(checked(folder/'curves.csv',
                '83571cad64db462de7990370cc9bda91af115baf3646b18ccef39cb68ac1be0d'),
                usecols=['date',name]).rename(columns={name:'equity'})
        elif key=='P4':
            folder=PROJECT/'artifacts/research/us_p4_signal_decay/20261214-v1'
            if not (folder/'results.csv').is_file() or not (folder/'curves.csv').is_file():
                continue
            results=pd.read_csv(checked(folder/'results.csv',
                '09fc81b001e51e18a8d6303dbbb85ae783061785ea57cc774d88eae2dc899b2c'))
            row,=results.query("profile=='P1A' and initial==4000 and fee_bp==8 and rule=='stock'").itertuples()
            daily=pd.read_csv(checked(folder/'curves.csv',
                'b13cfd857559ae749db29777a062e6975d1edcd4d2e8ac0d134722ae7452d337'),
                usecols=['date','P1A_stock']).rename(columns={'P1A_stock':'equity'})
        elif key=='P2':
            from backtesting.winner_pilot_data import P2_SIGNALS
            folder=P2_SIGNALS.parent
            if not (folder/'results.csv').is_file() or not (folder/'both/daily.parquet').is_file():
                continue
            results=pd.read_csv(checked(folder/'results.csv',
                '94a8fc02710540c306dda2ed270eb8a6d408b7b38d754f21fa0531cf4b713dec'))
            row,=results.query("initial==4000 and fee_bp==8 and rule=='both'").itertuples()
            daily=pd.read_parquet(checked(folder/'both/daily.parquet',
                'cbc2557430987006c6c9addb9797a3bb10ffbdf430d116cd5c97348d68e014b8'))
        else:
            row,=rows[rows.profile==key].itertuples()
            daily=pd.read_parquet(checked(pilot_root/key/'base/4000/daily.parquet'))
        equity=daily.set_index(pd.to_datetime(daily.date))['equity'].astype(float)
        if (len(equity)!=1443 or not (equity>0).all() or
                abs(100*(equity.iloc[-1]/4000-1)-row.return_pct)>1e-6 or
                abs(closing_drawdowns(equity).min()-row.close_dd_pct)>1e-6):
            raise ValueError(f'Courbe incompatible avec le bilan de {label}')
        curves[label]=(equity,dict(final_equity=row.final,return_pct=row.return_pct,
                       max_drawdown_pct=row.dd_pct,closed_lot_trades=row.n,win_pct=row.win_pct))
    curves.update(virtual_archive())
    return curves


def comparison_data():
    read=lambda p:json.loads(p.read_text(encoding='utf-8'))
    corrected=corrected_comparison_specs()
    specifications=[
        (CURVE_LABELS[0],BASE/'cases/Q051_050/result',None),
        (CURVE_LABELS[1],STUDY/'REGIME_VOL20/result',None),
        (CURVE_LABELS[2],VARIANTS/'cases/TOP10_SCORE050/result',VARIANTS/'validation-independent.json'),
        (CURVE_LABELS[3],CLASSIC/'cases/TOP10/result',CLASSIC/'validation-independent.json'),
        (CURVE_LABELS[4],FEATURE_GROUPS/'variants/T0/cases/T0_SIMPLE/result',FEATURE_GROUPS/'validation.json'),
        (CURVE_LABELS[5],FEATURE_GROUPS/'variants/B/cases/B_SIMPLE/result',FEATURE_GROUPS/'validation.json'),
        (CURVE_LABELS[6],ANTI_SL/'cases/SL10/result',ANTI_SL/'selection-validation.json'),
        (CURVE_LABELS[7],ENTRY_CEILING/'cases/CAP_WAIT2/result',ENTRY_CEILING/'validation.json'),
    ]
    if corrected is not None:
        specifications=[(label,PROJECT/corrected[label]['folder'],PROJECT/corrected[label]['validation'])
                        for label in CURVE_LABELS[:-1]]
    metadata=dict(corrected or {})
    vol20=standalone_vol20_spec()
    if vol20 is not None:
        specifications.append((VOL20_ONLY_LABEL,PROJECT/vol20['folder'],PROJECT/vol20['validation']))
        metadata[VOL20_ONLY_LABEL]=vol20
    c_profile=standalone_c_spec()
    if c_profile is not None:
        specifications.append((C_LABEL,PROJECT/c_profile['folder'],PROJECT/c_profile['validation']))
        metadata[C_LABEL]=c_profile
    ev=expected_value_archive()
    if ev is not None:
        specifications.append((EV_LABEL,EV_STUDY,None))
        metadata[EV_LABEL]=dict(reserve='Sensibilité au capital initial et couverture intraday partielle')
    pilots=pilot_archive()
    for label in pilots:
        specifications.append((label,PROJECT,None))
        metadata[label]=dict(reserve='Pilote fractionnaire, compte entier, repli OHLC et 44 signaux sans espérance')
        if label in E28_LABELS.values():
            metadata[label]=dict(reserve='Historique E26 avec initialisation commune en 2021. Suivi prospectif distinct.')
        if label in FOLLOWUPS.values():
            metadata[label]=dict(reserve='Même départ en 2021. Variante exploratoire à confirmer sur de nouvelles dates.')
    rows=[];curves=[]
    for label,folder,validation in specifications:
        if validation is not None and read(validation).get('status') not in ('PASS','ARITHMETIC_CHECKS_PASS_RESEARCH_ONLY'):
            raise ValueError(f'Archive non validée : {label}')
        if folder.is_relative_to(FEATURE_GROUPS):
            case=folder.parent.name
            audit=read(FEATURE_GROUPS/'price-window-validation.json')
            checks=[c for c in audit['checks'] if c['case']==case]
            if len(checks)!=1 or checks[0]['status']!='OBSERVED_PRICE_SCOPE_PASS_RESEARCH_ONLY':
                raise ValueError(f'Qualification des prix archivée absente : {label}')
        if folder.is_relative_to(ANTI_SL):
            audit=read(ANTI_SL/'post-run-review.json')
            checks=[c for c in audit['checks'] if c['case']=='SL10']
            if (audit.get('status') not in ('ARITHMETIC_CONTROL_AND_SCOPE_CHECKED_RESEARCH_ONLY',
                    'ARITHMETIC_CONTROL_PASS_WITH_PRICE_OR_EVENT_RESERVES') or len(checks)!=1
                    or read(ANTI_SL/'oracle-oof-causality.json').get('status')!='PASS'
                    or read(ANTI_SL/'selection-validation.json').get('no_refill') is not True):
                raise ValueError(f'Contrôles de l’archive anti-SL absents ou invalides : {label}')
        if folder.is_relative_to(ENTRY_CEILING):
            audit=read(ENTRY_CEILING/'validation.json')
            checks=[c for c in audit.get('checks',[]) if c.get('case')=='CAP_WAIT2']
            if (audit.get('baseline_exact') is not True or audit.get('configurations_identical') is not True
                    or len(checks)!=1 or checks[0].get('status')!='PASS'):
                raise ValueError(f'Contrôles du plafond d’entrée absents ou invalides : {label}')
        if label==EV_LABEL:
            equity,r=ev
        elif label in pilots:
            equity,r=pilots[label]
        else:
            r=read(folder/'report.json')
            equity=pd.read_csv(folder/'equity-daily.csv',index_col=0,parse_dates=True).iloc[:,0].astype(float)
        if equity.index.has_duplicates or not equity.index.is_monotonic_increasing:
            raise ValueError(f'Dates de courbe invalides : {label}')
        if abs(equity.iloc[-1]-r['final_equity'])>1e-6:
            raise ValueError(f'Capital final incompatible avec la courbe : {label}')
        r['daily_max_drawdown_pct']=100.*(equity/equity.cummax().clip(lower=4000.)-1).min()
        equity.loc[pd.Timestamp('2021-01-01')]=4000.
        curves.append(equity.sort_index().rename(label))
        rows.append({'Courbe':label,'Capital final ($)':round(r['final_equity'],2),
            'Rendement (%)':round(r['return_pct'],2),
            'DD sur clôtures (%)':round(r['daily_max_drawdown_pct'],2),
            'DD intraday (%)':round(r['max_drawdown_pct'],2) if 'max_drawdown_pct' in r else None,
            'Trades clôturés':r.get('closed_lot_trades'),
            'Trades gagnants (%)':round(r['win_pct'],2) if 'win_pct' in r else None,
            'Qualification des prix':('Simulation — repli quotidien possible' if label in FOLLOWUPS.values() else
                'Simulation E26 — repli quotidien possible' if label in E28_LABELS.values() else
                'Rejoué — prix contrôlés' if label in metadata else
                'À corriger' if label in (CURVE_LABELS[2],CURVE_LABELS[3],CURVE_LABELS[7]) else 'Contrôle ciblé — recherche'),
            'Réserve principale':(metadata[label]['reserve'] if label in metadata else
                'Bases de prix incompatibles identifiées' if label in (CURVE_LABELS[2],CURVE_LABELS[3],CURVE_LABELS[7]) else
                'Modèle supplémentaire ; une discordance de label' if label==CURVE_LABELS[6] else
                'Univers rétrospectif et exécution simplifiée')})
    spy=read(STUDY/'spy-benchmark.json')
    spy_curve=pd.read_csv(STUDY/'charts/q051-temoin-volatilite20-regime-vs-spy-2021-2026.csv',
        index_col=0,parse_dates=True)['SPY_hors_dividendes_frais_USD'].astype(float)
    if abs(spy_curve.iloc[-1]-spy['final_equity'])>1e-6:raise ValueError('Capital final SPY incompatible avec la courbe')
    curves.append(spy_curve.rename('SPY'))
    rows.append({'Courbe':'SPY','Capital final ($)':round(spy['final_equity'],2),
        'Rendement (%)':round(spy['return_pct'],2),'DD sur clôtures (%)':round(spy['daily_max_drawdown_pct'],2),
        'DD intraday (%)':None,'Trades clôturés':None,'Trades gagnants (%)':None,
        'Qualification des prix':'Benchmark en cours seuls','Réserve principale':'Dividendes et frais exclus'})
    chart=pd.concat(curves,axis=1)
    if chart.isna().any().any():raise ValueError('Périodes différentes entre les courbes')
    table=credibility_table(pd.DataFrame(rows))
    return table,chart.loc[:,table['Courbe'].tolist()],read(BASE/'protocol.json')['annual_models']


def reference_comparison():
    table,_,models=comparison_data()
    return table,models


def default_curve_labels(table):
    """The eight forward portfolios, limited to qualified archives on this PC."""
    available=table.set_index('Courbe')
    return [label for label in (CURVE_LABELS[5],*PILOT_LABELS.values()) if label in available.index
            and available.loc[label].get('Qualification des prix')!='À corriger']


def curve_checkbox_key(label):
    return 'bt_winner_compare_curve_'+hashlib.sha256(label.encode('utf-8')).hexdigest()[:16]


def closing_drawdowns(curves):
    """Loss from the running closing peak, including the initial $4,000."""
    return 100.*(curves/curves.cummax().clip(lower=4000.)-1.)


def comparison_figure(curves, selected=None):
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    figure=make_subplots(rows=2,cols=1,shared_xaxes=True,vertical_spacing=.10,
        row_heights=[.65,.35],subplot_titles=('Capital valorisé','Drawdown aux clôtures'))
    colors=['#2455cc','#008f72','#ee8b22','#8c44ac','#b17b28','#ce3458','#009eb1','#00a35b','#737373']
    palette=dict(zip(CURVE_LABELS,colors))
    palette[VOL20_ONLY_LABEL]='#df3c92'
    palette[C_LABEL]='#16704c'
    palette.update(dict(zip(E28_LABELS.values(),['#334b69','#008574'])))
    palette.update(dict(zip(FOLLOWUPS.values(),['#b45309','#5145cd','#006ea8','#bd491e'],strict=True)))
    palette[EV_LABEL]='#5625bc'
    palette.update(dict(zip(PILOT_LABELS.values(),['#315779','#a04100','#099eac','#e11d48','#0874a3','#7050bf','#448304'])))
    labels=credibility_labels(list(curves) if selected is None else selected)
    drawdowns=closing_drawdowns(curves.loc[:,labels])
    for label in labels:
        figure.add_trace(go.Scatter(x=curves.index,y=curves[label],name=display_curve_label(label),meta=label,mode='lines',
            legendgroup=label,line=dict(color=palette.get(label),width=1.8),
            hovertemplate='%{y:,.2f} $<extra>%{fullData.name}</extra>'),row=1,col=1)
    for label in labels:
        figure.add_trace(go.Scatter(x=drawdowns.index,y=drawdowns[label],name=display_curve_label(label),meta=label,mode='lines',
            legendgroup=label,showlegend=False,line=dict(color=palette.get(label),width=1.8),
            hovertemplate='DD : %{y:.2f} %<extra>%{fullData.name}</extra>'),row=2,col=1)
    figure.update_layout(title='Capital et drawdown — variantes sélectionnées',height=820,
        hovermode='x unified',dragmode='zoom',margin=dict(l=15,r=15,t=85,b=150),
        legend=dict(orientation='h',yanchor='top',y=-.13,xanchor='left',x=0,
            groupclick='togglegroup',font=dict(size=10)))
    figure.update_xaxes(title=None,showgrid=True)
    figure.update_yaxes(title_text='Capital ($), départ 4 000',showgrid=True,tickformat=',.0f',row=1,col=1)
    figure.update_yaxes(title_text='DD aux clôtures (%)',showgrid=True,tickformat='.1f',
        ticksuffix=' %',rangemode='tozero',row=2,col=1)
    return figure


def _reset_curve_selection(labels, defaults):
    for label in labels:st.session_state[curve_checkbox_key(label)]=label in defaults


def render_curve_selection(table):
    ordered=credibility_table(table)
    defaults=default_curve_labels(table)
    revision='20261214-eight-virtual-profiles'
    if st.session_state.get('bt_winner_credibility_selection_version')!=revision:
        for label in ordered['Courbe']:
            st.session_state.pop(curve_checkbox_key(label),None)
        st.session_state['bt_winner_credibility_selection_version']=revision
    st.markdown('**Variantes à afficher**')
    st.caption('La liste reste triée par priorité de validation. Les huit profils historiques sont '
               'présélectionnés lorsque leurs archives sont disponibles. SPY reste disponible à la demande. '
               'Vos choix sont conservés pendant la session et ne modifient pas le profil du backtest.')
    st.button('Recocher les profils par défaut',key='bt_winner_compare_defaults',
        on_click=_reset_curve_selection,args=(ordered['Courbe'].tolist(),defaults))
    selected=[]
    with st.container(height=440,border=True):
        for row in ordered.to_dict('records'):
            label=row['Courbe'];value=f"{row['Rendement (%)']:+.2f}".replace('.',',')
            intraday=row.get('DD intraday (%)')
            dd=intraday if pd.notna(intraday) else row.get('DD sur clôtures (%)')
            dd_label=(f"DD max {dd:.2f} %".replace('.',',') if pd.notna(dd) else 'DD max indisponible')
            if pd.isna(intraday) and pd.notna(dd):dd_label+=' (clôtures)'
            rank=int(row['Priorité de validation'])
            key=curve_checkbox_key(label)
            if key not in st.session_state:
                st.session_state[key] = label in defaults
            if st.checkbox(f'{rank}. {display_curve_label(label)} · {value} % · {dd_label}',
                    key=key,help=CREDIBILITY_REASONS.get(label)):
                selected.append(label)
    return selected


def guide_files():
    return [GUIDE,*[GUIDE.parent/'reconstruction_q051'/name for name in GUIDE_ANNEX_FILES]]


@st.cache_data(max_entries=4,show_spinner=False)
def _guide_bundle(revision):
    buffer=BytesIO()
    with zipfile.ZipFile(buffer,'w',compression=zipfile.ZIP_DEFLATED) as package:
        for name,_,_ in revision:
            path=Path(name)
            package.write(path,arcname=path.relative_to(GUIDE.parent).as_posix())
    return buffer.getvalue()


def render_reconstruction_guide():
    try:
        content=GUIDE.read_text(encoding='utf-8')
    except OSError:
        st.caption('Le guide détaillé de reconstruction est absent de cette installation.')
        return
    st.caption('Ce guide décrit les modèles, règles et chiffres des archives initiales. '
               'Après correction des prix, les valeurs actualisées sont celles du tableau et des courbes ci-dessous. '
               'Les limites de réalisme et les erreurs identifiées sont détaillées dans l’audit de crédibilité.')
    st.download_button('📘 Guide détaillé — entraînement → backtest (.md)',
        data=content.encode('utf-8'),file_name=GUIDE.name,mime='text/markdown',
        key='bt_winner_compare_guide_md',on_click='ignore')
    try:
        revision=tuple((str(p),p.stat().st_mtime_ns,p.stat().st_size) for p in guide_files())
        st.download_button('Guide et annexes de reconstruction (ZIP)',data=_guide_bundle(revision),
            file_name='guide_reconstruction_comparaison_q051.zip',mime='application/zip',
            key='bt_winner_compare_guide_zip',on_click='ignore')
    except OSError:
        st.caption('Certaines annexes sont absentes ; le document principal reste disponible.')
    with st.expander('📘 Lire le guide complet dans cette fenêtre'):
        with st.container(height=900,border=False):
            st.markdown(content)


@st.dialog('Comparaison interactive des stratégies et de SPY',width='large')
def show_reference_comparison():
    view = st.radio("Période et capital de départ", ["Référence · 4 000 $", "E74, E80, E83, E87, E96, E98 et E105 · 100 000 $",
                                                     "32 portefeuilles dont E114-A · 5 000 $"],
                    horizontal=True, key="bt_comparison_scope")
    if view.startswith("32 "):
        from ihm.components.e113_comparison import render
        render()
        return
    if view.startswith("E74"):
        from ihm.components.e74_comparison import render
        render(include_e80=True, include_e83=True)
        return
    try:
        table,curves,models=comparison_data()
    except (OSError,ValueError,KeyError) as exc:
        st.warning(f'Comparaison archivée indisponible sur ce PC : {exc}')
        return
    st.caption('Référence du 01/01/2021 au 01/10/2026 · 4 000 $ initiaux · capital continu, sans remise à zéro annuelle.')
    repaired=table['Qualification des prix'].eq('Rejoué — prix contrôlés').any()
    if repaired:
        count=int(table['Qualification des prix'].eq('Rejoué — prix contrôlés').sum())
        st.success(f'{count} stratégies affichées ont été rejouées sur une base de prix quotidienne cohérente. '
                   'Les modèles et signaux sont conservés. Les chiffres restent exploratoires, sans certification live.')
        st.caption('Convention commune de prix ajustés ; changements de symbole suivis économiquement. '
                   'Les arrondis de quantités et les délais de conversion du courtier ne sont pas intégralement reproduits. '
                   'Les signaux ML d’origine sont conservés pour mesurer l’effet de la correction des prix du replay.')
    else:
        st.warning('Les archives TOP10 classique, vol20 TOP10 et plafond/attente comportent des incohérences '
                   'de prix DD/MLI et ne sont pas cochées par défaut. Les courbes corrigées remplaceront '
                   'ensemble ces archives après la fin et la validation des replays.')
    st.caption('Crédibilité : SPY pour la simplicité ; vol20 + régime pour la prudence ; C pour étudier une '
               'protection modulée ; B seul pour une '
               'validation plus offensive. Le témoin B est surtout un contrôle expérimental. '
               'L’anti-SL et les entrées avec attente gardent des réserves supplémentaires.')
    if REALISM_AUDIT.is_file():
        st.download_button('Lire l’audit de crédibilité (.md)',REALISM_AUDIT.read_bytes(),
            file_name=REALISM_AUDIT.name,mime='text/markdown',key='bt_winner_credibility_audit',on_click='ignore')
    if repaired and REPAIR_REPORT.is_file():
        st.download_button('Comparaison avant / après correction des prix (.md)',REPAIR_REPORT.read_bytes(),
            file_name=REPAIR_REPORT.name,mime='text/markdown',key='bt_winner_price_repair_report',on_click='ignore')
    if C_LABEL in table['Courbe'].values and C_GUIDE.is_file():
        st.download_button('Profil C — règles et résultats (.md)',C_GUIDE.read_bytes(),
            file_name=C_GUIDE.name,mime='text/markdown',key='bt_winner_c_guide',on_click='ignore')
    if EV_LABEL in table['Courbe'].values and EV_GUIDE.is_file():
        st.download_button('B + espérance de gain — méthode et résultats (.md)',EV_GUIDE.read_bytes(),
            file_name=EV_GUIDE.name,mime='text/markdown',key='bt_winner_ev_guide',on_click='ignore')
    pilot_doc=PROJECT/'doc/backtesting/P1-A_P1-B.md'
    if PILOT_LABELS['T3'] in table['Courbe'].values and pilot_doc.is_file():
        st.download_button('T3, P1-A et P1-B — règles du portefeuille pilote (.md)',pilot_doc.read_bytes(),
            file_name=pilot_doc.name,mime='text/markdown',key='bt_pilot_guide',on_click='ignore')
    p2_doc=PROJECT/'doc/backtesting/us_p2_joint_20261214.md'
    if PILOT_LABELS['P2'] in table['Courbe'].values and p2_doc.is_file():
        st.download_button('P2 brut — méthode et résultats (.md)',p2_doc.read_bytes(),
            file_name=p2_doc.name,mime='text/markdown',key='bt_p2_guide',on_click='ignore')
    p4_doc=PROJECT/'doc/backtesting/us_p4_signal_decay_20261214.md'
    if PILOT_LABELS['P4'] in table['Courbe'].values and p4_doc.is_file():
        st.download_button('P1-A + dégradation individuelle — méthode et résultats (.md)',p4_doc.read_bytes(),
            file_name=p4_doc.name,mime='text/markdown',key='bt_p4_guide',on_click='ignore')
    cross_doc=PROJECT/'doc/backtesting/us_pilot_cross_20261214.md'
    if PILOT_LABELS['P2_P4'] in table['Courbe'].values and cross_doc.is_file():
        st.download_button('Combinaisons P1-A + P3-B et P2 brut + P4 (.md)',cross_doc.read_bytes(),
            file_name=cross_doc.name,mime='text/markdown',key='bt_pilot_cross_guide',on_click='ignore')
    render_reconstruction_guide()
    if set(E28_LABELS.values()) <= set(table['Courbe']):
        st.caption('E28 · B29 et E26 sont disponibles en fin de liste. Les courbes historiques partagent '
                   'la même initialisation en 2021. E26 module les achats à partir de 2022. '
                   'Les nouvelles décisions quotidiennes sont présentées séparément dans Portefeuilles virtuels.')
        st.button('Comparer B29 et E26 uniquement',key='bt_e28_pair',on_click=_reset_curve_selection,
                  args=(table['Courbe'].tolist(),list(E28_LABELS.values())))
        earlier=[FOLLOWUPS['E33'],FOLLOWUPS['E37']]
        risk=[FOLLOWUPS['E42'],FOLLOWUPS['E43']]
        if set(earlier) <= set(table['Courbe']):
            st.caption('E33 simple et E37 rareté sont rejoués séparément avec les mêmes 4 000 $ de départ. '
                       'Les comptes virtuels quotidiens utilisent le capital configuré dans le batch.')
            st.button('Comparer B29, E26, E33 et E37',key='bt_e33_e37',on_click=_reset_curve_selection,
                      args=(table['Courbe'].tolist(),[*E28_LABELS.values(), *earlier]))
        if set(risk) <= set(table['Courbe']):
            st.caption('E42 et E43 suivent B29 jusqu’en janvier 2023 puis adaptent les montants selon le risque LONG. '
                       'Les trois simulations commencent à 4 000 $ en 2021.')
            st.button('Comparer B29, E42 et E43',key='bt_e42_e43',on_click=_reset_curve_selection,
                      args=(table['Courbe'].tolist(),[E28_LABELS['E28-B29'], *risk]))
    selected=render_curve_selection(table)
    if selected:
        st.plotly_chart(comparison_figure(curves,selected),width='stretch',key='bt_winner_compare_interactive',
            config=dict(displaylogo=False,scrollZoom=True))
        st.caption('Les mêmes variantes et couleurs figurent dans les deux graphiques ; le zoom sur les dates est synchronisé. '
            'Le DD aux clôtures mesure la baisse depuis le plus haut capital de clôture déjà atteint, capital initial inclus. '
            'Il peut différer du DD intraday affiché dans les cases. '
            'Double-cliquez pour rétablir la vue complète.')
        visible=table.set_index('Courbe').loc[selected].reset_index()
        st.dataframe(display_comparison_table(visible),hide_index=True,width='stretch')
    else:
        st.info('Cochez au moins une variante pour afficher les courbes et leur comparaison.')
    with st.expander('Pourquoi ce classement : crédibilité, faisabilité et fiabilité'):
        st.write('La crédibilité mesure les preuves et les réserves du test. La faisabilité concerne les données, '
                 'modèles et opérations nécessaires. La fiabilité future des stratégies ML reste à confirmer sur '
                 'une période nouvelle : les résultats historiques seuls ne la démontrent pas. '
                 'SPY est un benchmark distinct, pas une preuve de prédiction. Le témoin apparié B est surtout '
                 'un contrôle expérimental ; son rang ne remet pas en cause ce rôle.')
        st.dataframe(profile_assessment_table(table),hide_index=True,width='stretch')
    st.caption('Comparer le DD sur clôtures pour les courbes. Le DD intraday SPY n’est pas disponible. '
        'Stratégies : frais et financement inclus. SPY : cours seuls, sans dividendes ni frais. '
        'Couverture 5m incomplète avec protections daily de secours ; résultats exploratoires.')
    with st.expander('Réglages et lecture des courbes'):
        st.write('Q051 témoin : TOP10 % Oracle → TOP5 ou TOP10 LONG per-symbol selon le profil, '
            'score > 0,50 et AUC de calibration ≥ 0,50. '
            'Entrée directe à l’ouverture J+1, position complète, SL5 %, sans TP, trailing ni renforcement, sortie open11. '
            'Risque 1,25 % par entrée, poids maximal 20 %, 20 positions, minimum 50 $, plafond de risque 1× ; '
            'compte margin de capacité 2×. Frais 8 points de base par opération et financement annuel 6,5 %. '
            'B4/DD15, facteurs, corrélation et limites sectorielles désactivés.')
        st.write('Volatilité 20 % + régime : même base. Covariance des 60 dernières séances connues pour réduire '
            'les nouveaux achats lorsque la volatilité annualisée prévue du portefeuille dépasse 20 %. '
            'Achats autorisés si SPY à J > 98 % de sa moyenne 200 séances. Les titres détenus ne sont pas liquidés par ces règles. '
            'La cible de volatilité ne garantit pas un drawdown maximal de 20 %.')
        if VOL20_ONLY_LABEL in table['Courbe'].values:
            st.write('Vol20 seul, sans régime — TOP10 : mêmes modèles, signaux, prix corrigés et budget '
                'de volatilité 20 %. Le filtre d’entrée SPY est désactivé. Les achats ne sont donc plus '
                'conditionnés à SPY > 98 % de sa moyenne 200 séances. SL5 %, sortie open11, sans B4.')
        if C_LABEL in table['Courbe'].values:
            st.write('C — Vol25/20, bascule corrigée — TOP10 : mêmes modèles et sélection Q051 TOP10, '
                'avec un budget de volatilité permanent de 25 %, abaissé à 20 % pendant les alertes. '
                'Alerte après deux clôtures SPY sous 98 % de sa SMA200 et rendement vingt séances négatif, '
                'sans signal de reprise simultané. Sortie après trois clôtures au-dessus de son EMA20 '
                'avec rendement cinq séances positif. La reprise a priorité en cas de contradiction. '
                'Clôture J utilisée pour les achats J+1 ; covariance sur 60 séances closes. '
                'Les positions détenues gardent SL5/open11, sans liquidation à la bascule. '
                'Cette case affiche une archive : elle ne modifie ni le formulaire du backtest ni us_pipeline.')
        values=table.set_index('Courbe')
        def performance(label):
            row=values.loc[label]
            return f"{row['Rendement (%)']:+.2f} %, DD {row['DD intraday (%)']:.2f} %".replace('.',',')
        st.write('TOP5 et TOP10 sont des nombres maximaux avant les rejets de seuil et de risque, sans remplacement. '
            f'Témoin TOP5 : {performance(CURVE_LABELS[0])} ; témoin TOP10 : {performance(CURVE_LABELS[3])}. '
            f'Vol20 + régime TOP5 : {performance(CURVE_LABELS[1])} ; TOP10 : {performance(CURVE_LABELS[2])}. '
            'Ces archives ne prédisent pas le résultat du formulaire courant.')
        st.write('Plafond avec attente de deux séances : basé sur Q051 témoin TOP10, avec les mêmes modèles et risques. '
            'Plafond fixé après J : clôture J + 0,5 × moyenne des vingt true ranges. '
            'Achat à une ouverture observée sous ce plafond pendant J+1/J+2, sinon expiration ; '
            'pas de remplissage simulé au seul toucher du plus bas. SL5 %, dix séances détenues, sortie open11. '
            f'Archive affichée : {performance(CURVE_LABELS[7])}. Entrées tardives limitées aux journées '
            '5m complètes qualifiées ex post : résultat exploratoire, sans certification de disponibilité live. '
            'Cette courbe est une archive de recherche ; la cocher n’active pas ce mécanisme dans le backtest ou en production.')
        st.write('B seul utilise les mêmes réglages Q051 TOP10, avec cinq variables de volatilité supplémentaires '
            'dans les modèles par titre, soit 29. Ce ne sont ni le budget de volatilité du portefeuille ni un filtre de régime. '
            f'B seul : {performance(CURVE_LABELS[5])} ; sans pause100. '
            f'Témoin apparié à 24 variables : {performance(CURVE_LABELS[4])}. Ces deux courbes utilisent les mêmes '
            'Oracle annuels entre elles, différents des archives Q051 précédentes : comparer B directement à son témoin apparié. '
            'Le profil charge les réglages du portefeuille ; les variables sont figées à l’entraînement du batch choisi.')
        if EV_LABEL in values.index:
            st.write(f'B + reclassement par espérance de gain — {performance(EV_LABEL)}. '
                'Les mêmes titres que B seul sont examinés par espérance nette décroissante. '
                'Les trois modèles estiment la probabilité de réussite, le gain moyen et la perte moyenne. '
                'Aucun veto anti-SL dans cette simulation. Les résultats varient selon le capital de départ.')
        st.write('B + anti-SL témoin reprend B seul et les mêmes modèles Oracle/B : après le TOP10 LONG, '
            'un modèle commun à 44 variables écarte les risques de SL première séance supérieurs au percentile 90 '
            'de calibration, sans remplacer les titres exclus. Les dix séances sont une fenêtre passée de variables. '
            f'Archive affichée : {performance(CURVE_LABELS[6])}. '
            'Le nouveau profil exige une tête anti-SL native ; il ne recharge pas automatiquement les poids de recherche.')
        anti_review=json.loads((ANTI_SL/'post-run-review.json').read_text(encoding='utf-8'))
        case=next(c for c in anti_review['checks'] if c['case']=='SL10')
        st.caption(f'Archive anti-SL : contrôle arithmétique avec réserves, '
            f'{case["event_label_mismatches"]} écart(s) de label première séance sur {case["known_event_labels"]} trades qualifiés ; '
            f'{len(anti_review.get("price_reserves",[]))} réserve(s) de prix. Historique non certifié PIT, sans parité live complète.')
        st.write('SPY : achat conservé sur toute la période, sans levier, dividendes ni frais. '
            'Les courbes montrent des capitaux valorisés, y compris les positions encore ouvertes.')
        st.caption('Ces résultats utilisent les modèles annuels suivants. Choisir ce profil ne remplace pas le modèle ni '
            'les dates du formulaire et ne lance pas automatiquement un replay multi-modèles.')
        st.dataframe(pd.DataFrame([{'Année':year,'Modèle':v['batch_id']} for year,v in models.items()]),
            hide_index=True,width='stretch')
        b_models=json.loads((FEATURE_GROUPS/'variants/B/models.json').read_text(encoding='utf-8'))
        st.caption('Oracle annuels du témoin apparié et de B ; modèles LONG B archivés séparément dans cette recherche.')
        st.dataframe(pd.DataFrame([{'Année':year,'Oracle B / témoin':v['batch_id'],
            'Variables par titre B':29} for year,v in b_models.items()]),hide_index=True,width='stretch')
