# B témoin et B + anti-SL témoin — entraînement, backtest et exploitation

Vérification du18novembre2026, complétée par le raccordement natif anti-SL décrit ci-dessous. Aucun entraînement de production, changement de compte ou ordre lancé. Voir le guide `doc/ml/oracle_path_anti_sl_pipeline_20261118.md` pour les commandes et contrôles.

## Ce que désignent les deux stratégies

| Élément | B témoin | B + anti-SL témoin |
| --- | --- | --- |
| Oracle | Parcours H10 ; profil de référence173variables | Même Oracle |
| Direction | Modèles annuels par titre LONG/SHORT, groupe B29variables ; LONG utilisé | Mêmes modèles B29 |
| Sélection | TOP10%Oracle → TOP10LONG, score>0,50/AUC calibration≥0,50 | Même sélection, puis veto anti-SL sans remplacement |
| Modèle supplémentaire | Aucun | Classifieur mutualisé du SL5 pendant la première séance,44variables |
| Protections | Position complète, entréeJ+1, SL5%, sansTP/trailing/renforcement, open11 | Identiques |

Le nom «anti-SL dix séances» décrit les dix séances passées utilisées par quinze descripteurs supplémentaires ; le label est le stop de la **première séance suivante**, pas les stops de toute la détention.

Architecture disponible : un bundle Oracle+B commun, avec une tête anti-SL optionnelle. Réentraîner indépendamment deux Oracle/B différents confondrait l’effet du veto avec celui du changement de modèles. L’import automatique des anciens poids de recherche n’est pas proposé.

## B : entraînement déjà accessible dans l’IHM

Page Pipeline, **T1. ML Train (hors pipeline quotidien)** :

1. Univers : `config/univers_batch/univers_filtred_tradable.txt` ;1790symboles lors de cette vérification.
2. Cocher **Oracle Extreme parcours**, choisir **H10**.
3. Cocher **Bundle Oracle + deux modèles Per-Symbol LONG/SHORT**.
4. Cocher **Volatilité inhabituelle — per-symbol (B)**.
5. Laisser Global Ranking désactivé ; décocher l’exclusion per-symbol/per-sector si le formulaire la propose.
6. Choisir dates d’apprentissage et algorithme Oracle. La référence utilisait **comparaison automatique LightGBM/CatBoost** pour l’Oracle ; les branches B sont des LightGBM. Les dates et le profil de features doivent être vérifiés au contrat après entraînement.

Le groupe B contient les24variables compactes plus volatilité60/120 et z-scores de volatilité20/60/120 :29variables. Le flag natif est `--oracle-path-directional-features compact_volatility`. Il ne transforme pas les modèles24 ou173variables déjà entraînés.

Pour approcher le profil Oracle de recherche : `feature_set=expert`, `include_short_score=true`, `include_factors=true`, rangs transversaux activés ; sentiment, screener, fondamentaux, score_components, macroVIX/VXN/VIX3M/MOVE/régime et volume_features désactivés. Vérifier `oracle_path/feature_profile.json` :173colonnes dans la référence. Les29variables B restent distinctes des173de l’Oracle.

Après entraînement, vérifier :

- `oracle_path/protocol.json` : horizon10, bundle directionnel actif, `directional_contract.feature_mode=compact_volatility`.
- `oracle_path/directional/manifest.json` : `status=COMPLETED`, exactement29colonnes B, modèles LONG/SHORT, dates de fit/calibration/disponibilité et titres sans modèle explicités.
- Puis **ML Predict**, avec le même batch, sur les dates nécessaires au backtest ; inclure la séance précédant la première entrée.

Inventaire actuel : aucun batch natif `artifacts/models/model-factory-*/oracle_path/protocol.json` en mode `compact_volatility` n’a été trouvé. Les poids B utilisés par les expériences sont dans les archives de recherche. Les IDs Oracle historiques de ces études ne sont donc pas à supposer être des bundles natifs B29.

## B : backtest déjà accessible

Activer Winner et choisir le nouveau batch B, puis le profil **Q051 — B seul, volatilité inhabituelle per-symbol, TOP10**. Cliquer **Réappliquer le profil choisi**.

Le profil applique TOP10%Oracle, TOP10LONG, score>0,50/AUC≥0,50, LONG seul ; entrée journalièreJ+1 sans confirmation, position complète, SL5%, sansTP/trailing/renforcement, sortieopen11. Risque1,25%, poids20%,20positions, minimum50$, plafond achats1×/capacité margin2×, frais8pb/côté, financement6,5%. Sans budget vol20, régimeSPY, B4/DD, facteurs, corrélation, limites sectorielles ou pause100. Le filtre options/GPT ne fait pas partie de ces témoins.

L’univers vient du contrat du modèle. Le profil refuse un modèle dont le manifeste n’a pas les29variables B attendues. Il configure la stratégie ; il ne réentraîne pas le modèle et ne garantit pas le rendement historique+297,35%.

## B + anti-SL : entraînement et veto natifs disponibles

Le protocole de `scripts/research/us_q051_b_early_sl_20261116.py` est désormais porté dans ModelFactory. Dans T1, après H10, le bundle et B, **Ajouter le filtre anti-SL — trajectoire dix séances** est coché par défaut et peut être décoché. Un nouveau batch est nécessaire ; les anciens modèles ne sont pas modifiés.

La tête additionnelle utilise29variables B àJ et15descripteurs de trajectoireJ−9..J : delta, pente et écart-type des cinq indicateurs return5d, RSI14, ratio vol20/60, position dans range20, z-scorevol20. Modèle commun, entraîné sur les candidats Oracle OOF historiques causaux ; calendrier de fit/calibration et disponibilité figés. Seuil du veto =90epercentile des risques prédits en calibration, pas une suppression de10% des titres chaque jour.

L’entraînement produit un manifeste et des têtes annuelles scellées. ML Predict persiste les risques et leur traçabilité dans `oracle_path_anti_sl_predictions`. Le veto s’applique automatiquement après le TOP LONG natif ou personnalisé, sans remplacement. Une année sans tête qualifiée conserve les candidats avec abstention explicite ; un artefact déclaré manquant/corrompu ou des scores non enregistrés bloquent la lecture. Les tableaux montrent risque, seuil et exclusions. Les routes options/GPT seules refusent les batchs anti-SL plutôt que d’ignorer le filtre.

## Exploitation : ne pas confondre le profil actuel avec les témoins

Configuration initialement vérifiée : `us_pipeline.q051_vol20_regime.enabled=true`, batch `model-factory-20261114122842-c59bed`. Ce batch est H10/per-symbol compact24, pas B29. **Cette configuration a été remplacée plus tard le18novembre par le profil B dédié ci-dessous.**

Le service `service/q051_paper` prend sa sélection dans `config/strategies/q051_vol20_regime_reference.json` : TOP10%Oracle→TOP5LONG, puis budget vol20 et régimeSPY. Son risque applique réellement ces deux protections. Il est explicitement réservé au **PAPER**, pas à un compte réel. Changer seulement `model_batch_id` ne change ni TOP5 enTOP10 ni les protections ; en revanche, si le nouveau batch déclare une tête anti-SL complète, son veto est désormais automatique après ce TOP5.

Le raccordement quotidien est maintenant effectué via deux profils opérationnels distincts et versionnés : `q051_b_witness_v1` et `q051_b_anti_sl_witness_v1`, TOP10, mêmes tailles/protections que le témoin, sans vol20/régime. Le bloc `us_pipeline.b_anti_sl_reference` est activé avec le batch fourni `model-factory-20261118172104-2f6a31` et `apply_anti_sl: true`. `false` choisit B sans veto pour une nouvelle sélection. Le modèle est en cours d’entraînement : pas d’entrée avant sa publication complète. Les étapes10/11/12 et le watcher sont testés hors ligne ; l’ancien JSON de référence n’est pas modifié. Guide : `doc/ml/b_anti_sl_paper_20261118.md`.

## Reproduction historique

La comparaison2021–2026 utilisait six contextes annuels et des poids B de recherche figés. Un seul batch entraîné récemment n’est pas une reproduction automatique de ces six configurations.

| Année de test | Début d’apprentissage Oracle de référence | Fin |
| --- | --- | --- |
| 2021 | 2014-01-01 | 2020-12-31 |
| 2022 | 2015-01-01 | 2021-12-31 |
| 2023 | 2016-01-01 | 2022-12-31 |
| 2024 | 2017-01-01 | 2023-12-31 |
| 2025 | 2018-01-01 | 2024-12-31 |
| 2026 | 2019-01-01 | 2025-12-31 |

Pour un nouveau modèle destiné aux prochaines séances : utiliser seulement les données connues et les labels arrivés à maturité, puis vérifier la disponibilité des branches/folds à la date de prédiction. Aucun entraînement, lancement de prédiction ou ordre n’a été effectué lors de cette vérification.

## Actualisation autorisée le 7 décembre 2026

Le batch quotidien reste `model-factory-20261118172104-2f6a31`, B témoin,
anti-SL désactivé. Ses poids ne sont pas remplacés automatiquement.

Le nouvel opt-in CLI `--oracle-path-refresh` nécessite un bundle Oracle parcours
avec per-symbol, sans anti-SL. Les contrats antérieurs conservent le choix par
année civile. Les nouveaux contrats figent `model_selection: latest_available` :
inférence, vérification des scores enregistrés, rattachement de l'AUC de
calibration et prévol PAPER utilisent le même sélecteur. La disponibilité doit
être strictement antérieure à J ; aucun accès anticipé à une calibration.

Un fold Oracle terminal supplémentaire emploie les labels arrivés à maturité à
la borne du run. Les 126 dernières dates matures servent à la validation ; les
labels d'apprentissage qui chevauchent son début sont purgés. Le champion est
choisi sur validation, sans résultat de test. Ce fold n'a pas d'AUC de test ni
de prédictions OOF fabriquées et n'est utilisable qu'après la borne du run.
Le même principe est appliqué aux têtes LONG/SHORT B : 126 dates matures de
calibration, apprentissage antérieur purgé, bornes d'imputation et de clipping
calculées sur l'apprentissage seul. Le numéro d'année devient un identifiant
d'archive pour cette tête, sa disponibilité réelle détermine son emploi.

Campagne : `artifacts/research/us_b_model_refresh/20261207-v1/plan.json`.
Le candidat `model-factory-20261207-refresh-sep30` est arrêté au 30 septembre ;
comparaison avec le batch courant sur les signaux du 1er octobre au 18 novembre,
avec liquidation temporelle et valorisation jusqu'au 4 décembre. Puis entraînement
de `model-factory-20261207-refresh-dec04`, candidat actualisé au 4 décembre.
Les modèles sont dans le sous-répertoire `models` de la campagne, pas publiés
implicitement dans le catalogue de production.

Comparaison de modèles uniquement : TOP179 → TOP10 LONG, score >0,50 et AUC
de calibration ≥0,50, anti-SL désactivé, référence B/SL5/open11, 4 000 USD,
entrée journalière J+1, capacité margin 2× mais plafond d'achat 1×, mêmes coûts.
Les réponses Web GPT et décisions humaines ne sont pas réinventées. L'univers
statique et les prix révisés restent des limites ; la période récente a déjà
été explorée par d'autres études, donc ce n'est pas une nouvelle validation
indépendante de toutes les recherches précédentes. Le seuil technique de
couverture est fixé à 90 % de l'univers pour cette étude seulement, et ne
modifie pas le contrôle PAPER de production.

Lanceur : `python -X utf8 -u -m scripts.research.us_b_model_refresh_20261207 all`.
Suivi : `progress.json`, puis `models/<batch>/oracle_path/progress.json` pour
l'entraînement et `comparison/<cas>/progress.json` pour le replay. Les logs par
phase sont `validation.stderr.log`, `comparison.stderr.log`, `current.stderr.log`.
`failure.json` signale un échec éventuel. SQL en lecture seule, fichiers de
sortie confinés au répertoire de recherche, aucun appel fournisseur/LLM/broker.

Reprise du 7 décembre, après l'arrêt de comparaison de 21 h 39 : les deux
jeux de prédictions sont complets (58 781 lignes sur 35 séances chacun).
Le simulateur désactive temporairement Winner lors de sa réconciliation de
clôture ; le lien `paper_strategy_profile` figé refusait cette configuration
interne. L'adaptateur de recherche retire uniquement ce lien sur une configuration
explicitement `dry_run=True`, sans changer les réglages économiques. Le contrôle
PAPER de production est conservé. Trois tests vérifient l'erreur reproduite,
le refus hors simulation et l'identité des trades du moteur Winner natif.

La reprise utilise `scripts/research/resume_us_b_model_refresh_20261207.py all`.
Le plan initial, ses empreintes, les poids et les prédictions ne sont pas modifiés.
`resume-20261207.json` archive le correctif, les logs de reprise portent le suffixe
`-resume` et `progress.json` expose le nouvel état. `failure.json` reste la preuve
historique de l'échec initial ; un éventuel nouvel échec est dans
`resume-failure.json`, avec un état FAILED explicite dans `progress.json`.

La première reprise a terminé BASE, puis rencontré un cours d'ouverture absent
pour TKOMY le 19 octobre dans REFRESH. L'audit des fenêtres de prix des candidats
a identifié TKOMY et LNVGY : leurs cours EODHD en base s'arrêtent au 16 octobre.
Deux appels historiques SIP n'ont retourné aucune barre ; deux appels Yahoo ont
fourni les OHLCV USD. Ils sont conservés dans `tkomy-price-probe` et
`lnvgy-price-probe`, sans écriture SQL. La concordance des OHLC des 15/16 octobre,
l'identité, la devise et l'absence de split dans la fenêtre sont vérifiées.

Le replay réparé est versionné dans `price-repair-v2` ; les nouvelles lignes
complètent uniquement les clés absentes, sans modifier les signaux ni retirer
des entrées après observation du futur. Les deux modèles sont rejoués sur les
mêmes prix ; l'identité économique de BASE avec son premier replay complet est
contrôlée. La comparaison doit mentionner ces quatre appels de récupération et
le repli OHLC quotidien, sans prétendre une parité intraday/live.
Lanceur : `scripts.research.repair_us_b_model_refresh_prices_20261207.py`.
Le candidat au 4 décembre est lancé séparément afin qu'un incident de replay ne
bloque plus son entraînement. Son log est `current-independent.stderr.log`.

Qualification suivante : l'égalité quasi exacte des OHLC ne s'applique pas à
LNVGY. Les deux fournisseurs couvrent des échanges différents sur ce titre OTC :
les volumes divergent nettement, tandis que les écarts OHLC observés restent
inférieurs à 1 %. V2 conserve son échec, il n'est pas réécrit. V3 utilise la
tolérance de base de prix de 1 % déjà déclarée dans le moteur Winner, avec
identité/devise et absence de split contrôlées ; ce n'est pas une égalité des
prix ou de liquidité. Chaque écart est archivé dans `overlap-validation.json`.
Le choix ne dépend pas des gains/pertes des transactions. La comparaison et
son contrat de qualification sont versionnés dans `price-repair-v3`, via
`scripts.research.repair_us_b_model_refresh_prices_v3_20261207.py`.

Le suivi de la comparaison réparée est finalement dans `price-repair-v4`.
V3 avait correctement qualifié les prix, mais son garde-fou de fichiers avait
refusé une écriture du statut dans le répertoire parent. V4 redirige uniquement
les deux fichiers de suivi concernés vers son propre répertoire ; l'isolation
n'est pas assouplie. La politique de prix de V3 est inchangée. Le superviseur
publie le statut global après la sortie du garde-fou. Les échecs précédents
restent archivés et ne doivent pas être confondus avec l'état courant.

## Replay du même modèle sur 2021–2026, autorisé le 8 décembre

L'utilisateur autorise explicitement le chevauchement avec l'entraînement.
Le batch `model-factory-20261207-refresh-dec04` est donc appliqué avec les mêmes
poids Oracle finaux et la même tête LONG B29 par symbole sur toute la période
du 1er janvier 2021 au 7 décembre 2026 (dernière séance clôturée disponible au
lancement). Les vraies dates futures des modèles et AUC restent dans les
artefacts ; aucun score n'est publié dans les tables de serving.

Parcours B témoin : TOP10 % de l'univers fixe (179/1790) → TOP10 LONG → score
strictement >0,50 et AUC de calibration ≥0,50, sans remplacement après seuil.
Départ 4 000 USD, aucune remise à zéro annuelle, position complète, entrée J+1
à l'ouverture, SL5 %, sans TP/trailing/renforcement, sortie open11. Plafond
d'achat 1× avec capacité margin 2×, frais 8 pb par côté et financement 6,5 %.
Pas de GPT, d'anti-SL, de Vol20/régime ni de B4/DD15 supplémentaires.

Lanceur : `scripts.research.us_b_dec04_retrospective_20261208` avec l'argument
obligatoire `--allow-in-sample-lookahead`. Les features historiques utilisent
les données à J ; les 29 variables B gardent l'origine de normalisation 2019
du contrat. Les rangs Oracle sont calculés sur toute la population observable
d'une date, jamais séparément dans une tranche de 25 symboles. Les mêmes poids
et les mêmes AUC de calibration 2026 servent à toutes les années : c'est une
anticipation explicitement assumée, pas une preuve de performance réalisable.

Archives : `artifacts/research/us_b_dec04_retrospective/20261208-v1`.
Phases reprenables : `generate`, `score`, `prices`, `replay`, puis import dans
l'historique IHM avec la mention **AVEC ANTICIPATION**. Les checkpoints sont
scellés, les fichiers de recherche sont isolés et SQL reste en lecture seule.
La récupération de vrais prix manquants peut appeler SIP puis Yahoo, avec
pause aléatoire 1–5 secondes et arrêt sur refus/quota Yahoo. Aucun titre n'est
retiré à cause d'un futur manque de données ; un prix détenu irrécupérable
bloque le replay et doit être audité. Les volumes, prix ou dates de modèle ne
sont pas inventés. Le batch quotidien et ses contrôles causaux sont inchangés.

Reprise du 8 décembre : les features et scores sur 2021–2026 sont terminés,
avec 13 824 signaux sélectionnés sur 293 titres. Les seuls manques de cours
dans leurs fenêtres de détention concernent LNVGY, LSRCY, THR et TKOMY. Le
contrôle initial comparait toutes les séances d'une fenêtre de téléchargement
de deux semaines ; une différence d'ouverture LNVGY le 7 octobre (1,58 %)
le faisait échouer, alors que le trou commence le 19 octobre et que les deux
dernières séances précédant le trou sont concordantes à moins de 1 %.

`scripts.research.resume_us_b_dec04_retrospective_20261208` qualifie la transition
sur les deux dernières séances qualifiées AVANT le premier manque. Le seuil de
1 % ne change pas ; tous les écarts de l'ensemble de la fenêtre restent archivés,
y compris celui du 7 octobre. Il ne s'agit pas de rendre les volumes ou les
prints OTC identiques, ni de modifier les prix existants. La réponse Yahoo déjà
téléchargée est réutilisée et scellée, puis les autres manques sont traités via
le même rattrapage SIP/Yahoo. L'ancien plan et ses empreintes sont conservés.
Le contrat complémentaire est `resume-price-transition.json`, les logs de
reprise sont `prices-resume.stderr.log` et `replay-resume.stderr.log`.

Le téléchargement TKOMY contenait également le split 15:1 du 7 octobre 2026,
situé dans le contexte antérieur au trou (19 octobre–2 novembre). La réponse
brute est conservée ; une vue séparée post-split sert à la qualification, sans
redimensionner les cours. Un split pendant le trou resterait bloquant. Contrat
complémentaire : `resume-split-context.json`.

THR n'est pas un manque récupérable : son 8-K officiel confirme la suspension
NYSE avant l'ouverture du 1er juin 2026 après la fusion CECO. Source primaire :
https://www.sec.gov/Archives/edgar/data/1489096/000110465926068666/tm2616040d1_8k.htm
Le seul signal proche de la suspension est le 29 mai, pour un achat prévu le
1er juin. Il est CONSERVÉ ; le moteur natif refuse l'ouverture absente, sans
remplissage par le rang suivant. Les dix cours de détention futurs ne sont
donc pas nécessaires pour une position qui ne peut être ouverte. Toute position
potentielle entrée avant suspension et traversant la fusion resterait bloquante
en l'absence de conversion qualifiée. Une ligne EODHD à 0,55 du 3 juin, après
suspension, est mise en quarantaine dans les prix de recherche uniquement.

Les prix LNVGY/LSRCY/TKOMY réellement récupérés sont scellés dans `prices`.
Le contrat de cycle de vie est `resume-confirmed-delisting.json` ; aucune
prédiction, aucun signal ni table partagée n'a été changé. Le lanceur de reprise
est `scripts.research.resume_us_b_dec04_delisting_20261208` avec l'autorisation
explicite de test rétrospectif. La vérification inclut un vrai passage du moteur
Winner confirmant qu'une ouverture absente ne génère pas d'achat.

Le replay rétrospectif a terminé le 8 décembre à 02 h 18 Paris, sur 1 489
séances. Départ 4 000 USD ; capital final valorisé 537 976,15 USD ; rendement
cumulé +13 349,40 % ; DD intraday simulé −35,83 % ; 1 562 trades clôturés,
43,73 % gagnants ; exposition moyenne/capital courant 95,73 %. Ce résultat
emploie explicitement les poids et AUC de fin 2026 sur toute la période,
et ne mesure donc pas une performance hors échantillon ni réalisable.

La finalisation a réparé uniquement le chemin d'import IHM (`result`, au lieu
du défaut d'une autre étude). Aucun replay relancé. Le contrôle externe des
flux d'achat/vente, du cash final, du cumul annuel et du DD est PASS, dans
`final-validation.json`. Run IHM : `20261208_b_dec04_retrospective`, libellé
**B témoin TOP10 — refresh-dec04 fixe — AVEC ANTICIPATION — 2021–2026**.
Courbe : `result/comparison.png`, détail annuel : `result/annual-summary.csv`.
Les journaux d'échecs antérieurs restent comme provenance ; `progress.json`
confirme maintenant `COMPLETED_EXPLORATORY` et l'import terminé.
