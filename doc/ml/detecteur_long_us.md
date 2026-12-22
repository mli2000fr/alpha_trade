# Détecteur LONG US expérimental · v1

Le détecteur classe les actions à observer pendant dix séances. Il consulte les données de marché MySQL en lecture seule et écrit sous `artifacts/research/long-us-v1/` ou `artifacts/research/long-us-v1-matin/`. Le lanceur planifié journalise ses exécutions dans `pit_collection_runs`. La simulation fonctionne indépendamment du pipeline, du modèle Oracle et des portefeuilles. Le score exprime un classement expérimental.

## Exécution

Depuis la racine du dépôt avec l’environnement qui accède à la base US, la commande quotidienne est la suivante.

```powershell
.\.venv\Scripts\python.exe -m service.long_us
```

Ouvrir ensuite [le tableau de bord local](../../artifacts/research/long-us-v1/index.html) ou consulter `suivi.csv`. Le tableau est régénéré à chaque exécution.

### Planification quotidienne et IHM

Le batch `us_long_experimental` est déclaré dans `batch.yaml` et installé dans le Planificateur Windows sous le nom `AlphaTrade-UsLongExperimental`. Il se lance du lundi au vendredi à 06:15 Paris, avec contrôle du calendrier NYSE et une décision arrêtée à 06:10 Paris. Ce créneau tient compte des horaires habituels de disponibilité du PC.

Le profil du matin utilise le même score et son propre historique dans `artifacts/research/long-us-v1-matin/`. Pour les options, chaque relevé doit être reçu avant 06:10 Paris de la séance suivante. Le profil initial de 13 h UTC conserve son historique et ses références. Une séance exécutée après l'ouverture est classée en rejeu.

Dans l'IHM, ouvrir **Analyse & Recherche → Détecteur LONG US**. Le profil du matin, l'historique prospectif ou les rejeux, la couverture, les scores, les résultats à dix séances et les exports CSV sont accessibles sur cette page. Le bouton **Gérer le batch** ouvre la page Batch US pour lancer, réinstaller ou consulter les journaux du traitement.

La tâche standard fonctionne avec la session Windows interactive et le PC allumé. Le suivi des positions précédentes est actualisé à chaque passage. Pour rejouer une séance du matin depuis le terminal, utiliser l'option `--matin`.

```powershell
.\.venv\Scripts\python.exe -m service.long_us --matin --date 2026-12-03
.\.venv\Scripts\python.exe -m service.long_us --matin --suivi
```

### Profil initial (13 h UTC)

- La commande prend la dernière séance NYSE dont le point de décision de 13 h UTC est passé. Pour enregistrer une observation prospective, lancer par exemple à 13 h 05 UTC chaque jour de bourse et terminer avant l’ouverture de New York. La fenêtre disponible se réduit à 30 minutes pendant l’heure d’été américaine.
- Avant 13 h UTC, le calcul par défaut porte sur la décision précédente. Une date future explicite ou un jour de fermeture est refusé. Un calcul achevé après l’ouverture est classé en rejeu. Les deux modes ont des répertoires séparés.
- Chaque combinaison mode et séance est figée au premier calcul, abstentions comprises. Une relance quotidienne conserve l’observation prospective si elle existe. Le suivi des rendements est recalculé avec les cours reçus depuis, sans changer les titres retenus.
- Un calcul sur une date donnée et une mise à jour des résultats seuls sont disponibles séparément.

```powershell
.\.venv\Scripts\python.exe -m service.long_us --date 2026-12-03
.\.venv\Scripts\python.exe -m service.long_us --suivi
```

## Décision et sources

À 13 h UTC, seules les lignes déjà disponibles et observées dans des collectes terminées sont retenues. Les lots terminés avec avertissements sont identifiés dans le manifeste. Pour les données SEC sans identifiant de collecte, on utilise la date de récupération et la date de disponibilité. Les tables susceptibles d’être corrigées en place peuvent limiter la fidélité des rejeux.

Les cours journaliers bruts Business Quant doivent être continus sur onze séances, avec prix et volumes positifs. Dernière clôture connue de 5 USD minimum, datant de trois séances au plus. Montant moyen échangé sur dix séances de 5 millions USD minimum et statut négociable observé depuis sept jours au plus. Les ruptures connues, dont divisions, scissions et changements de symbole, écartent le titre.

L’IV est la volatilité implicite indicative Alpaca. Sur les échéances de 3 à 25 jours calendaires, le calcul prend la moyenne des IV des calls et celle des puts, puis la moyenne des deux côtés positifs. Chacune des trois séances antérieures doit être disponible avant 13 h UTC de la séance suivante. Aucun report de valeur. Sous 50 titres admissibles, le détecteur s’abstient. Ce sont des chaînes indicatives dont la composition peut changer, sans ajustement fin par contrat OCC.

| Dimension | Poids | Calcul expérimental entre 0 et 100 |
|---|---:|---|
| Qualité | 15 % | Moyenne des valeurs disponibles parmi ROE, croissance annuelle du CA, marge nette et variation annuelle de marge. Deux valeurs au minimum. |
| Rebond | 35 % | 65 % rang de repli sur cinq séances, 20 % retard sur le secteur, 15 % faiblesse de la première heure de la veille. |
| Maîtrise du risque | 35 % | 80 % rang d’IV moyenne faible sur trois séances, 20 % rang de volatilité réalisée faible sur dix séances. |
| Contexte | 15 % | 50 % rang du rendement sectoriel à cinq séances, 25 % proportion des titres liquides en hausse, 25 % évolution des taux américains. |

Les rangs sont des centiles calculés sur l’univers admissible. Les composantes indisponibles valent 50 dans le calcul et sont signalées dans le CSV. Un niveau élevé de maîtrise du risque correspond à une volatilité plus faible. Les variations de taux et la proportion de titres en hausse sont communes à tous les titres, elles agissent sur le seuil global. Les poids, échelles et seuils sont des choix initiaux à éprouver.

- **Qualité.** Un formulaire SEC 10-Q ou 10-K est recevable si l’écart entre date déclarée et fin de période est compris entre 0 et 120 jours, si la date déclarée remonte à 150 jours au plus et si la période se termine depuis 200 jours au plus. La marge antérieure doit provenir du même formulaire 350 à 380 jours avant. Chaque ratio reçoit 50 à zéro, 100 à son seuil positif et 0 à son opposé, avec interpolation linéaire et plafonnement. Seuils respectifs de 25 %, 25 %, 20 % et 5 points.
- **Ouverture.** Données SIP brutes de 9 h 30 à 10 h 29 à New York, au moins 45 minutes distinctes, sans doublons, ouverture et dernière clôture présentes.
- **Secteurs et taux.** Secteur observé depuis 30 jours maximum avec au moins dix titres liquides. Taux Treasury à dix ans, dernière observation depuis sept jours au plus. Sur six observations disponibles dans les trente derniers jours, une hausse de 1 point de base enlève 2 points au score de taux initial de 50, borné entre 0 et 100.
- **Classement.** Jusqu’à 20 titres ayant un score d’au moins 60. Les égalités sont départagées par symbole. Témoins sur les mêmes titres admissibles, 20 premières places par IV faible seule et 20 premières par moyenne des rangs IV faible et repli sur cinq séances.

## Lecture du suivi

Chaque dossier daté contient `manifest.json` avec les dates, lots et couvertures, `scores.csv` avec le détail du classement, `selection.csv` avec les titres retenus et, à échéance, `outcomes.csv`. Les ratios de prix et d’IV dans les scores sont des fractions. Les rendements du suivi sont en pourcentage.

Simulation de l’ouverture de la séance de décision à la clôture de la dixième séance, entrée comprise, hors dividendes et avec 0,20 % de coût aller-retour. Les prix non mesurables, interruptions de cotation et ruptures de prix identifiées après l’entrée sont exclus du calcul et comptabilisés. L’état `INCOMPLET` peut concerner un titre de l’univers témoin uniquement. Les dates se chevauchent. Aucune courbe de capital ne se déduit directement de leur moyenne.

## Vérification historique

Le rejeu ci-dessous réutilise les extraits Parquet locaux de [l’audit initial](audit_long_us_20261220/README.md) et appelle le même calcul de score. Il ne crée aucune observation prospective. Pour reproduire la comparaison, les extraits doivent être présents dans `artifacts/research/us_batch_long_20261220/`. Les métadonnées de flux et certains champs de disponibilité y sont déjà agrégés. La commande de suivi actualise ensuite la présentation HTML.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_long_replay_audit
.\.venv\Scripts\python.exe -m service.long_us --suivi
.\.venv\Scripts\python.exe -m pytest --no-cov -q tests/test_long_us_experimental.py
```

Du 21 septembre au 3 décembre 2026, 50 dates sur 53 donnent une sélection. Deux sorties sur 1 000 places ne sont pas mesurables. Le détecteur obtient +0,60 % net moyen sur dix séances et 54,04 % de positions gagnantes en moyenne par date. L’IV seule obtient +0,36 %, l’IV avec repli +0,94 % et l’univers −0,67 %. Le détecteur dépasse l’IV avec repli sur 20 dates sur 50. Hors octobre, il perd 0,87 % contre une perte de 0,29 % pour l’IV avec repli.

Seules 64 observations sur 35 114 ont une qualité fondamentale exploitable. Ces données ont servi à choisir les critères. Les résultats décrivent presque exclusivement les trois autres dimensions et ne valident pas une utilisation en trading. Garder les références fixes pendant la collecte prospective. Créer une nouvelle version et un dossier séparé pour toute modification des règles.
