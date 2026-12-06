# Q051 TOP10 — évolution des prix et indicateurs sur J−60 à J

Protocole du 29 novembre 2026. Deux variantes demandées, comparées au témoin
Q051 TOP10 classique : **15 237,79 USD, +280,94 %, DD maximal −40,45 %**.
Ce témoin ne possède pas de plafond d’entrée ni d’attente de deux séances.

## Deux variantes

1. **LONG60** : nouveaux modèles LONG par titre, avec les 24 indicateurs
   classiques et OHLCV de chacune des 61 séances J−60 à J : 1 769 valeurs.
2. **LONG60_ANTI60** : mêmes nouveaux modèles LONG et même sélection, puis
   veto d’un anti-SL réentraîné sur les 44 indicateurs de l’anti-SL actuel
   et OHLCV de chacune de ces 61 séances : 2 989 valeurs. Ses quinze
   descripteurs de trajectoire passée à dix séances sont donc conservés
   dans les données de chaque séance.

Il s’agit de LightGBM avec les colonnes temporelles ordonnées explicitement,
pas d’un nouveau réseau LSTM. Hyperparamètres identiques aux classifieurs
compacts : 120 arbres, profondeur 3, sept feuilles, learning rate 0,03,
minimum 60 observations par feuille, régularisations 1 et 10, graine annuelle
archivée. Calibration Platt dans l’année précédente ; aucune recherche de
meilleurs paramètres sur les rendements du test.

## Fenêtre identique au fit et à la prédiction

Le module `modelFactory/oracle_path/window60.py` sert aux deux phases.
Pour chaque date prédite, les 61 séances officielles doivent être présentes
dans l’ordre. On ne prend pas les « 61 dernières lignes disponibles » si
une séance intermédiaire est absente. Les ruptures d’identité et changements
de source/basis dans la fenêtre rendent celle-ci non admissible.

Les indicateurs sont calculés à leur propre date. Pour chaque bougie,
OHLC est exprimé relativement à la clôture ajustée précédente ; le volume
est rapporté à sa moyenne des vingt séances précédentes. Les indicateurs
peuvent donc nécessiter du contexte antérieur à J−60 pour être calculés.
Les bornes de winsorisation et médianes d’imputation des indicateurs sont
apprises uniquement sur les données de fit, puis réutilisées à l’identique.
Aucune bougie manquante n’est inventée ou imputée.

Le contrat et la liste ordonnée des colonnes sont enregistrés avec les poids
et vérifiés avant prédiction. Les candidats sans fenêtre LONG compatible
restent sans score, avec un statut explicite dans les rankings de recherche.
Les scores LONG sont calculés pour le pool Oracle demandé, pas pour les titres
hors TOP10 % qui ne peuvent pas être achetés dans ce protocole.

## Entraînement et causalité

Même univers de 1 790 titres et mêmes six Oracle classiques H10, dont les
scores annuels sont réutilisés sans réentraîner Oracle. Chaque année test
utilise ses nouveaux modèles LONG et anti-SL annuels : fit avant l’année
de calibration, calibration dans l’année précédente. Dans les deux ensembles,
les résultats doivent être arrivés à maturité avant leur frontière temporelle.

LONG apprend la rentabilité nette du trade SL5/open11 avec frais 8 points
de base par opération. L’anti-SL apprend le SL5 arrondi au centime touché
pendant la première séance après l’entrée journalière J+1, label disponible
conservativement à J+2. Il est réentraîné sur les **propres pools OOF causaux
des Oracle classiques**, et non transféré depuis les Oracle de la famille B.
Le seuil de veto reste le percentile 90 des risques calibrés dans le passé.

Les modèles par titre sont ajustés à la demande pour les symboles du pool
Oracle, toujours sur leurs seules données passées admissibles. La tête
anti-SL commune utilise tous les symboles éligibles de son pool OOF passé,
sans conditionner son apprentissage à la présence future du titre dans le test.

Les nouvelles fenêtres se chevauchent fortement : 61 séances ne constituent
pas 61 exemples indépendants. Les résultats sont exploratoires sur une
période déjà étudiée, pas un nouveau holdout indépendant.

## Portefeuille conservé

- 1er janvier 2021–1er octobre 2026 ; 4 000 USD, capital continu sans reset.
- TOP10 % Oracle = 179 candidats → au plus TOP10 LONG.
- Score LONG >0,50, AUC de calibration ≥0,50 ; aucun remplacement après refus.
- Le second cas ajoute le veto anti-SL après ce TOP10 ; score/tête absente :
  abstention du filtre, tracée par `anti_known=False`, sans score artificiel.
- Entrée journalière à l’ouverture J+1, sans confirmation ni plafond.
- Position complète, quantités entières, SL5 %, sans TP/trailing/renforcement,
  sortie à l’ouverture de la onzième séance détenue.
- Risque 1,25 % par entrée, poids maximal 20 %, vingt positions au maximum,
  minimum 50 USD. Compte margin capacité 2×, achats bornés par le risque à 1×.
- B4/DD15, liquidation globale, vol20/régime, facteurs, corrélation et
  contraintes sectorielles désactivés comme dans ce témoin.
- Frais 0,08 % par opération et financement du cash débiteur conservés.

## Données et exécution isolées

Les bougies d’entraînement et scores Oracle sont des archives figées, avec
empreintes. Le benchmark natif SPY du bundle 2025 n’était pas archivé : sa
reconstruction datée déjà existante pour la fenêtre 2018–2024 est utilisée et
identifiée par `benchmark_native=False` dans le protocole.

Les prix d’exécution du témoin sont conservés. Si les nouveaux classements
demandent d’autres titres ou séances, les compléments sont figés depuis SQL
en lecture seule, sans appels fournisseur. Aucun prix existant n’est remplacé,
et la couverture intraday dans les fenêtres de candidatures du témoin reste
inchangée. Les limites de couverture 5 minutes et repli OHLC demeurent.

Pilote : `scripts/research/us_q051_window60_20261129.py`.
Archives : `artifacts/research/us_q051_window60/20261129-v2`.

Les identifiants annuels Oracle restent ceux du témoin. Les **nouveaux poids
LONG** sont dans `jobs/*/models/` et leurs manifests `jobs/*/models.json` ;
les **nouveaux anti-SL** sont dans `heads/`. Les replays utilisent leurs
nouveaux scores, pas les branches per-symbol natives des anciens batches.
Ces fenêtres sont servies par le pilote de recherche et son constructeur
commun. La sélection d’un ancien batch dans la prédiction quotidienne de
l’IHM conserve ses anciens poids ; cette expérience ne bascule pas le live.

Suivi : `progress.json`, `jobs/*/progress.json`, `heads/*/progress.json`,
`cases/*/progress.json` et `logs/`.

Les lots terminés sont vérifiés et réutilisés lors des reprises. Les deux
backtests sont enchaînés après l’entraînement, la prédiction et la sélection.
Comparaisons, courbes et import dans l’historique IHM sont prévus en fin de
chaîne. Aucun modèle existant, paramètre de production ou compte broker n’est
modifié. La préparation v1 est marquée SUPERSEDED ; seuls les résultats v2
peuvent être interprétés.
