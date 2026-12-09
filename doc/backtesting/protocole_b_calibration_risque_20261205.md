# Protocole : actualisation/calibration LONG et budgets de risque B

Lancement autorisé le **5 décembre 2026**. Dossier : `artifacts/research/us_pipeline_improvements/20261205-v1`.

## Référence commune

- 2021-01-01 au 2026-10-01, capital initial 4 000 USD, sans remise à zéro annuelle.
- Famille historique **B TOP10**, avec les modèles Oracle annuels de l'étude de novembre, leurs scores gelés et les prix corrigés du 29 novembre. Ce n'est pas le remplacement du batch quotidien par de nouveaux modèles.
- Univers statique de 1 790 titres, TOP179 Oracle puis jusqu'à TOP10 LONG ; score strictement >0,50, AUC locale de calibration ≥0,50, sans remplacement après veto.
- B29 : 24 variables compactes et cinq variables de volatilité longue/inhabituelle. Aucun ajout de nouvelles features.
- Position complète, entrée à l'ouverture J+1, aucune confirmation 5 minutes, SL5, aucun TP/trailing/renforcement, sortie open11.
- Risque 1,25 %, poids20 %, plafond nouvelles entrées1×, capacité margin2×,20positions,max/min habituels dont minimum50USD. Frais8pb/côté et financement6,5 % annuel.
- Sans B4/DD15, régime, filtre options, GPT ni anti-SL. Les protections et règles du témoin restent inchangées.

Les périodes ont déjà été étudiées : validation **exploratoire**, pas un nouvel échantillon de recherche indépendant. Univers rétrospectif, couverture intraday partielle, repli OHLC et conversions historiques simplifiées sont conservés et signalés dans les résultats.

## Lot risque : quatre replays appariés

| Cas | Changement |
|---|---|
| B_CONTROL | Identité exacte du B corrigé ; capital, trades et événements doivent correspondre. |
| B_FIXED60 | Budget fixe réduit : risque par entrée0,75 %, poids12 %, plafond nouvelles entrées0,6×. Les trois grandeurs sont multipliées par0,6. |
| B_VOL20_EMP | Budget de volatilité20 % annualisée, covariance empirique sur60séances closes, sans régime. |
| B_VOL20_LW | Même budget, mêmes60séances, covariance Ledoit–Wolf stabilisée vers une identité mise à l'échelle. |

La covariance Ledoit–Wolf est remise à la convention ddof=1 de la covariance empirique native. La taille d'une nouvelle entrée ne peut jamais dépasser le résultat du risque natif. Aucun redimensionnement forcé des positions détenues et aucune liquidation globale sont ajoutés. Une cible Vol20 ne garantit pas un DD de20 %.

L'erreur initiale du cas FIXED60 était une affectation à une configuration immuable. Le helper `us_b_risk_budget_fixed60_recovery_20261205.py` utilise un remplacement de cette configuration et conserve les trois valeurs préenregistrées. Le script initial et son protocole restent gelés ; aucune sortie économique déjà terminée n'est modifiée. Le journal de reprise est dans `risk/variants/B_FIXED60/recovery-protocol.json`. Le coordinateur initial peut garder ce premier échec dans sa liste historique pendant la reprise ; les marqueurs `budget-validation.json` et les progressions des cas font foi pour l'état effectif.

## Lot modèles : quatre politiques de score

| Cas | Poids du classifieur | Calibration |
|---|---|---|
| ANNUAL_CONTROL | Modèles B annuels archivés | Sigmoïde locale archivée ; sélection identique au B témoin exigée. |
| ANNUAL_POOL | Mêmes classifieurs annuels | Sigmoïde monotone regroupée sur les candidats Oracle historiques. |
| QUARTER_LOCAL | Réentraînement au début de chaque trimestre | Sigmoïde locale sur la fenêtre passée réservée. |
| QUARTER_POOL | Mêmes classifieurs trimestriels | Sigmoïde monotone regroupée sur cette même fenêtre. |

Les variantes de calibration au sein de chaque paire partagent les mêmes poids, cohortes et filtres d'AUC locale. L'AUC utilisée pour l'admissibilité demeure celle du calibrateur local de la paire : **elle ne doit pas être présentée comme une AUC du nouveau score pool**.

Le changement de calendrier annuel → trimestriel modifie aussi la fenêtre de calibration. Les résultats mesureront cette politique d'actualisation dans son ensemble ; ils n'isoleront pas à eux seuls l'effet des seuls poids plus récents.

### Séparation temporelle

- Les labels sont ceux de LONG net positif, SL5 ou open11, avec frais8pb/côté.
- Pour un trimestre commençant à T, aucune observation dont le label n'est pas disponible strictement avant T ne peut calibrer ou entraîner le modèle.
- La calibration réserve126séances calendaires de marché, avec au moins80observations valides et15observations de chaque classe.
- L'apprentissage exige756observations et40par classe. Ses labels doivent être disponibles avant le début de la fenêtre de calibration : purge de la frontière H10.
- Les hyperparamètres LightGBM sont conservés :120arbres,profondeur3,7feuilles,min60,learning_rate0,03,reg_alpha1,reg_lambda10,seed42.
- Le calibrateur pool prend le logit du score brut, impose une pente≥0 et utilise une pénalité fixeC=1sur la pente. Chaque date reçoit le même poids total. Au moins60dates,1000lignes et50exemples par classe sont exigés.
- La population de calibration inclut tous les modèles admissibles de l'univers statique, et pas seulement les titres apparaissant dans les futurs candidats du trimestre.
- L'appartenance passée au TOP179 provient des pools annuels gelés. Avant2021, elle est complétée par des prédictions Oracle OOF dont les dates de disponibilité d'entraînement et de validation précèdent chaque signal. Ces scores sont rétrospectivement archivés : le biais de millésime des données reste déclaré.
- Les signaux de fin d'année précédente utilisés pour la première entrée d'une année conservent les probabilités annuelles archivées pour toutes les variantes ; aucune actualisation n'est anticipée.

Les features des candidats annuels sont recalculées puis leurs probabilités doivent reproduire les probabilités B gelées à2e-8près. Les pilotes2021-0000,2025-0000et2026-0000ont reproduit **1903scores** et entraîné **251modèles trimestriels**. Quatre tests ciblés contrôlent la causalité du budget, les données manquantes, la purge des labels et la monotonie de la calibration.

### Enchaînement automatique

1. Préparation et entraînement :432tâches par année/chunk, deux workers.
2. Ajustement des calibrateurs pool, comparaison des métriques par année et contrôle de l'identité du témoin.
3. Construction des trois nouvelles sélections.
4. Trois replays complets avec capital, quantité, frais, positions et contraintes. Le témoin annuel est réutilisé après contrôle d'identité ; on ne tronque pas simplement les rendements des anciens trades.
5. Tableaux de comparaison, résultats annuels, courbes capital et DD aux clôtures, puis inscription dans le registre documentaire des expériences.

## Suivi et reprise

- Vue principale : `artifacts/research/us_pipeline_improvements/20261205-v1/progress.json`.
- Modèles : `models/progress.json`, `models/jobs/<année-chunk>/progress.json`, `models/logs`.
- Risque : `risk/progress.json` et `risk/variants/<cas>/cases/B/progress.json` ; validation finale par `budget-validation.json`.
- Replays des nouveaux modèles : `model_replays/progress.json`, puis `comparison.csv`, `annual-comparison.csv` et `comparison.png`.
- Résultat global prévu : `comparison.csv` et `results.md` dans le dossier principal.

Le contrôleur de la partie modèles et de l'enchaînement se lance avec :

```powershell
.\.venv\Scripts\python.exe -X utf8 -u -m scripts.research.run_us_pipeline_improvements_20261205
```

La relance réutilise les tâches terminées. Ne pas lancer deux contrôleurs sur le même dossier. Les replays de risque et la reprise FIXED60 disposent de contrôleurs distincts ; vérifier leurs progressions avant toute relance.

Tous les calculs consomment les archives locales. Aucun appel fournisseur/LLM, aucune écriture SQL et aucun ordre broker ne sont autorisés par ces scripts. Les fichiers d'origine, modèles de production, configuration quotidienne et campagnes existantes restent inchangés.

## Interprétation du premier résultat de calibration

Les variantes ANNUAL_POOL et QUARTER_POOL ne retiennent chacune que44signaux, tous hérités des six transitions annuelles conservées par le protocole. Aucun autre signal ne franchit le seuil de probabilité0,50. Leur PnL ne valide donc pas la valeur ajoutée du nouveau calibrateur ; il mesure surtout son abstention et le maintien de ces anciens signaux. Les règles et les résultats gelés ne sont pas modifiés. Voir `model_replays/boundary_only_warning.json`.
