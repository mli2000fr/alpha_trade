# Détection de LONG sur les actions US · audit du 20 décembre 2026

**Conclusion.** Sur les 15 collectes et normalisations US actives examinées hors `us_pipeline`, la volatilité implicite (IV) des options est le filtre le plus utile pour limiter les fortes pertes. Pour repérer des hausses, la piste prioritaire est de la croiser avec un repli du titre sur cinq séances, en ciblant un panier resserré à dix séances. Son rendement dépend fortement d’octobre. **Aucune règle ne justifie une activation automatique.**

Les rendements ci-dessous sont nets d'une hypothèse de 0,20 % aller-retour. Un écart est exprimé en points de pourcentage par rapport à tous les titres évaluables pour le même signal à la même date, sélection incluse. Une surperformance peut donc correspondre à une perte. Chaque date pèse le même poids.

## 1. Le résultat le plus utile pour le classement

Pour chaque séance d’entrée, à 13 h UTC, sur les titres disposant des deux séries, calculer deux rangs centiles. Plus le score est haut, plus le titre est prioritaire.

- **Rang de calme implicite** — Prendre les options à 3–25 jours calendaires de l’échéance. Faire la moyenne des IV des calls et celle des puts, puis la moyenne des deux côtés. Exiger les deux côtés positifs. Faire la moyenne des trois dernières séances consécutives, puis classer avec le signe inversé. Il s’agit du niveau moyen, sans condition de baisse monotone.
- **Rang de repli** — Prendre le dernier cours de clôture réellement connu, le diviser par celui de cinq séances avant et retrancher un. Classer avec le signe inversé. Un repli est ici relatif aux autres titres, sans seuil absolu.
- **Score expérimental** — Faire la moyenne des deux rangs. Comparer les 20 premiers à la sélection par IV seule sur les mêmes valeurs. La fenêtre des cours peut finir avant celle des options. Conserver les deux dates séparées.

| Sélection à 10 séances | Net moyen | Écart | Titres gagnants | Gain ≥ 5 % | Perte ≥ 5 % |
|---|---:|---:|---:|---:|---:|
| Univers commun, environ 701 titres par date | −0,67 % | 0 | 46,80 % | 21,12 % | 26,27 % |
| IV faible sur 3 jours, meilleurs 20 % | +0,29 % | +0,96 | 52,12 % | 15,58 % | 12,77 % |
| IV faible et repli, meilleurs 20 % | +0,28 % | +0,95 | 52,05 % | 18,49 % | 16,50 % |
| IV faible sur 3 jours, 20 titres | +0,36 % | +1,03 | 51,50 % | 13,00 % | 8,50 % |
| **IV faible et repli, 20 titres** | **+0,94 %** | **+1,61** | **56,56 %** | **19,90 %** | **12,01 %** |

**Ce que change le repli.** Sur les 20 titres, le rendement progresse de 0,575 point face à l’IV seule, avec un avantage sur 36 des 50 dates. Les fortes hausses sont plus fréquentes, les fortes pertes aussi. Même cette sélection produit moins de gains d’au moins 5 % que l’univers large. Dans le quintile entier, le gain marginal est de −0,009 point. La valeur de la combinaison dépend de la taille du panier. Le test des 20 titres est exploratoire, effectué après avoir vu les premiers résultats.

**Fragilité temporelle.** Les 50 entrées se chevauchent et ne représentent qu’environ cinq fenêtres indépendantes de dix séances. Le panier combiné cumule 1 000 places, 318 symboles distincts et une sortie non mesurable. Son pire panier à l’échéance perd 3,89 %. En imputant −100 % à la sortie manquante, sa moyenne passe à +0,84 %. Avec 0,50 % de coût au lieu de 0,20 %, elle passe à +0,64 % sur les sorties observables.

| Mois d’entrée | Dates | 20 titres IV seule | 20 titres IV et repli |
|---|---:|---:|---:|
| Septembre | 8 | −1,43 % | +0,19 % |
| Octobre | 19 | +2,67 % | +2,94 % |
| Novembre | 20 | −0,40 % | −0,01 % |
| Décembre, jusqu’au 3 | 3 | −4,38 % | −3,44 % |
| **Hors octobre** | **31** | **−1,05 %** | **−0,29 %** |

Pour les 18 entrées du 9 novembre au 3 décembre, le panier combiné perd 0,57 % avec 41,94 % de gagnants. Son avantage relatif reste de +0,90 point. La sélection des titres ne suffit donc pas à déterminer si le contexte est favorable à une exposition LONG.

## 2. Quels signaux ajoutent de l’information ?

Comparaison des meilleurs 20 % pour chaque signal. Les trois colonnes d’écart mesurent la différence de rendement à 1, 5 et 10 séances. Les univers sont différents selon la couverture de chaque source. Le nombre de dates et le rendement net concernent dix séances.

| Critère favorisé | Écart 1 | Écart 5 | Écart 10 | Net 10 | Dates |
|---|---:|---:|---:|---:|---:|
| IV faible, dernière observation | +0,06 | +0,37 | +0,92 | +0,25 % | 50 |
| IV faible, moyenne de 3 séances | +0,05 | +0,42 | +0,96 | +0,29 % | 50 |
| IV faible sur 3 séances et première heure faible la veille | +0,08 | +0,49 | +1,14 | +0,43 % | 48 |
| IV faible sur 3 séances et repli sur 5 | −0,01 | +0,46 | +0,95 | +0,28 % | 50 |
| Repli sur 5 séances seul | −0,04 | +0,31 | −0,12 | −0,69 % | 50 |
| Hausse sur 5 séances | +0,03 | −0,39 | −0,34 | −0,90 % | 50 |
| Faible première heure la veille | +0,08 | +0,34 | −0,11 | −0,63 % | 48 |
| Repli relatif dans un secteur fort | +0,07 | −0,01 | +0,40 | −0,16 % | 50 |
| Part élevée des calls dans le volume | −0,04 | +0,13 | +0,59 | −0,43 % | 50 |
| Hausse sur 5 séances et forte part de calls sur 3 | +0,01 | −0,58 | −0,67 | −1,84 % | 50 |
| Rentabilité des capitaux propres (ROE) ancienne élevée | +0,05 | +0,27 | +0,55 | +0,03 % | 50 |
| Révisions nettes bénéficiaires positives à 30 jours | −0,20 | −1,03 | −1,94 | −2,69 % | 24 |

À une séance, aucune des 62 sélections principales ne couvre le coût supposé. À cinq séances, seule l’association première heure faible et IV basse est positive (+0,08 %). À dix séances, les résultats se différencient davantage.

### Instantané ou trajectoire

Sur les mêmes dates et les mêmes symboles, en comparant deux sélections de 20 % chacune, les gains supplémentaires en points sont les suivants.

| Changement testé | À 5 séances | À 10 séances | Lecture |
|---|---:|---:|---|
| Moyenne d’IV sur 3 jours au lieu du dernier niveau | +0,030 | +0,017 | Gain faible, dernière IV déjà informative |
| Repli sur 5 jours au lieu d’un jour | +0,207 | −0,423 | Effet de rebond surtout à 5 séances |
| Faiblesse moyenne de la première heure sur 3 jours au lieu d’un | −0,245 | −0,343 | Le lissage dégrade ce signal |
| Part des volumes calls sur 3 jours au lieu d’un | −0,348 | −0,261 | Couverture étroite et intermittente |
| Ajouter la faiblesse de la première heure à l’IV moyenne | +0,033 | −0,124 | L’univers couvert explique une partie du classement apparent |
| Ajouter le repli sur 5 séances à l’IV moyenne | +0,043 | −0,009 | Effet concentré dans les 20 premières places |
| Ajouter ROE et croissance historiques à l’IV moyenne | −0,026 | −0,038 | Aucun apport moyen visible |

Sur l’univers où la première heure est bien renseignée, l’IV moyenne seule rapporte +0,55 % à dix séances, contre +0,43 % avec l’information de prix de la première heure. La **disponibilité** d'une fenêtre complète peut sélectionner des titres plus liquides. Elle mérite un contrôle séparé.

### Qualité, secteur et régime de marché

- **Filtre de risque.** L’écart de +0,96 point de l’IV moyenne tombe à +0,60 contre les titres du même secteur et +0,43 contre ceux du même décile de volatilité réalisée à dix jours. Les deux contrôles sont séparés. En plafonnant les rendements entre −15 % et +15 %, l’écart initial reste à +0,89. La fréquence des pertes d’au moins 5 % est presque divisée par deux, celle des fortes hausses baisse également.
- **Détection des fortes hausses.** Le ROE historique élevé a davantage de gains d’au moins 5 % (23,96 % contre 20,23 %) et moins de pertes d’au moins 5 % (22,76 % contre 24,07 %). Son rendement net reste proche de zéro. Les 20 premiers ne représentent que 28 symboles distincts en 50 dates. La datation des comptes exige un contrôle avant utilisation.
- **Secteurs.** Combiner la hausse moyenne du secteur sur cinq séances et le retard du titre sur ce secteur donne +0,40 point relatif à dix séances. Le rendement reste négatif et l’écart des 20 premiers passe à −0,08 point.
- **Taux US.** Pour l’IV basse sur trois séances, à dix séances, l’écart est de +1,27 point quand le taux à dix ans est stable ou baisse sur les cinq dernières variations connues (24 dates), contre −0,39 quand il monte (8 dates). Les rendements nets sont respectivement de −0,15 % et −1,20 %. Seulement 32 dates qualifiées et un fort effet de calendrier. À conserver comme hypothèse de régime.

## 3. État réel des collectes

Lecture des journaux `pit_collection_runs` et des tables locales disponibles le 20 décembre 2026. OK inclut les fins avec avertissements, indiquées entre parenthèses. Les échecs et les exécutions encore marquées en cours sont exclus des calculs de signaux. Les nombres d’exécutions ne mesurent ni les séances ni l’exhaustivité de chaque collecte. La date indique la dernière fin utilisable en UTC.

| Collecte ou normalisation | OK (dont avert.) | Échecs | Dernière fin | Utilisation et limite |
|---|---:|---:|---|---|
| `daily_bars_sync` | 70 (0) | 2 | 18 déc. | 120 283 barres Business Quant brutes, 1 662 symboles, dernière séance le 16 déc. Prix, volumes et rendements. |
| `security_master_snapshot` | 70 (56) | 3 | 18 déc. | Secteur connu pour 99,43 % des observations retenues. Contrôle d’exposition. |
| `corporate_actions_sync` | 70 (0) | 5 | 17 déc. | Divisions, regroupements, scissions et changements de symbole. Exclure les ruptures, dont CTVA le 1er octobre. |
| `borrow_status_snapshot` | 71 (0) | 0 | 17 déc. | Filtre de négociabilité. Seulement 1 346 observations sur 90 140 hors emprunt facile. Faible pouvoir de classement. |
| `oracle_options_indicative_snapshot` | 69 (66) | 20 | 17 déc. | 55 373 observations avec IV des deux côtés et 41 186 avec trois jours consécutifs. Cotations indicatives, composition variable par strike et maturité. |
| `options_delayed_bars_sync` | 69 (63) | 8 | 17 déc. | Volumes à 30 min, 12 625 observations après filtres et 6 282 sur trois séances. Le volume de calls ne renseigne pas sur le sens des transactions. |
| `option_contract_adjustment_sync` | 82 (0) | 2 | 18 déc. | 747 ajustements OCC, 504 anciennes racines. À rapprocher des contrats individuels avant de comparer des chaînes ajustées. |
| `oracle_opening_window_sync` | 68 (1) | 4 | 17 déc. | 50 807 observations valides sur la première heure. La collecte est employée le lendemain. |
| `market_cap_sync` | 17 (1) | 17 | 13 nov. | 18 381 observations Finnhub admissibles. Les écritures postérieures issues de tâches en échec ne suffisent pas à certifier le lot. |
| `eodhd_consensus_snapshot` | 34 (0) | 72 | 10 nov. | 24 dates d’entrée testables. Contrôler période fiscale et fraîcheur. Aucun signal actuel déduit de ces archives. |
| `eodhd_ipo_calendar_sync` | 34 (0) | 72 | 11 nov. | 5 141 lignes, 22 dates de photographie, aucune ligne marquée historiquement qualifiée. Pas de test directionnel. |
| `sec_edgar_incremental` | 81 (81) | 6 | 17 déc. | Dépôt 8-K ou amendement connu sous sept jours, +0,10 point à cinq séances et +0,17 à dix. Un dépôt seul ne distingue pas bonne et mauvaise nouvelle. |
| `sec_corporate_events_normalize` | 82 (0) | 0 | 17 déc. | 202 lignes sur 121 symboles, 142 libellés différents, dont 57 lignes avec chevron ouvrant dans le type. Revoir l’extraction HTML et les codes d’item. |
| `sec_institutional_ownership_normalize` | 42 (0) | 0 | 17 déc. | 2 402 080 lignes 13F, seulement 123 626 avec symbole émetteur renseigné et aucune avec période de rapport. Impossible de dater correctement une accumulation trimestrielle. |
| `public_macro_snapshot_sync` | 47 (0) | 11 | 17 déc. | Variation du taux Treasury à 10 ans sur cinq observations, pour segmenter les dates. Pas de classement direct des actions. |

Les services de surveillance, sauvegardes, tâches chinoises et collectes autonomes désactivées sont hors champ. Les étapes de `us_pipeline`, notamment le calendrier de résultats, les cotations intégrées et les scores du pipeline, ne sont pas utilisées. La défaillance Finnhub de l’étape 5 n’intervient donc pas dans ce calcul. Les annonces de résultats ne sont pas neutralisées.

**Complément hors des journaux de collecte.** Dans `stock_fundamentals_daily`, les 84 519 lignes Finnhub extraites ne renseignent aucun des quatre champs testés (ROE, croissance du chiffre d’affaires, marge nette, PER). Parmi les 6 190 lignes SEC 10-Q ou 10-K de l’extrait avec `trade_date` depuis juillet 2026, la médiane de `trade_date − fiscal_period_end` est de 402 jours. L’origine exacte du décalage reste à établir. Avec 0 à 120 jours d’écart et un enregistrement de moins de 151 jours, seules 214 observations titre-date subsistent. Les tests de qualité récente sont écartés. Les champs `old_roe` et `old_growth` isolent les écarts de 365 à 460 jours, à titre exploratoire. La table ne permet pas de raccorder chaque ligne à un journal d’exécution. Ce complément est indépendant du calcul principal IV et repli.

## 4. Méthode et limites

1. **Univers.** 73 séances US du 3 septembre au 16 décembre 2026. Utilisation des symboles observés aux dates concernées. Après historique, fraîcheur et filtres, 90 140 observations pour 1 618 symboles distincts et 58 dates d’entrée à partir du 21 septembre. Dernière clôture ≥ 5 USD, moyenne sur dix séances de prix × volume ≥ 5 millions USD et statut négociable observé depuis sept jours au plus. Ces seuils sont des hypothèses d’audit. L’univers Business Quant peut être biaisé par sa couverture.
2. **Information disponible.** Avant 13 h UTC, en prenant le plus tardif des horodatages disponibles, observation et fin du lot. Données de séance strictement antérieures à l’entrée. Pour les fondamentaux, maximum entre récupération et disponibilité. Pas de reconstitution de valeurs écrasées. Secteur limité à 30 jours, capitalisation à 14 jours, consensus à 7 jours. Le dernier cours utilisable doit disposer de 11 clôtures consécutives connues. Il vient de J−1 dans 22,4 % des cas, J−2 dans 67,3 % et J−3 dans 10,3 %. Les jours trop anciens sont exclus.
3. **Construction.** Heure d’ouverture SIP de 9 h 30 à 10 h 29, heure de New York, au moins 45 minutes distinctes sans doublon avec ouverture, clôtures à 9 h 44 et 10 h 29. Volumes et positions ouvertes des options exigent calls et puts renseignés avec total ≥ 100, sans interpréter une absence comme zéro. La série d’IV ne requiert pas de volume minimal. Les niveaux à trois jours exigent trois séances consécutives. Les variations comparent la dernière observation et celle de deux séances avant. Pour EODHD, horizon `0q`, période à ±100 jours, au moins trois analystes et estimation moyenne entre bornes. Le solde des révisions à 30 jours est rapporté au nombre d’analystes.
4. **Mesure.** Entrée à l’ouverture de la séance de décision, sortie à la clôture de la 1re, 5e ou 10e séance, entrée comprise. Rendement du prix hors dividendes moins 20 points de base par aller-retour, sans exécution simulée ni cumul de portefeuilles chevauchants. Aucun stop ou objectif intrajournalier. Les seuils de ±5 % sont mesurés à la sortie uniquement. Les ruptures connues sont exclues de l’historique concerné. Une rupture ultérieure entre entrée et sortie, un prix absent ou un volume nul rend le résultat indisponible après classement. Les colonnes `missing` en rendent compte. Risques résiduels de radiation, changements d’identité, écarts de prix et ajustements d’options.
5. **Comparaison.** Classement journalier sur données complètes pour chaque test, moyenne équipondérée des rangs centiles, rang final supérieur à 80 %. Pour les indicateurs binaires, le groupe concerné est pris entier. Minimum de 50 rendements observables et de 10 de chaque côté. Les égalités peuvent modifier les effectifs. Les comparaisons par paire recalculent le témoin sur l’univers commun avant d’évaluer les rendements.
6. **Incertitude.** Première période avec sorties jusqu’au 6 novembre inclus, seconde avec entrées à partir du 9 novembre. Les fenêtres traversant cette frontière restent dans le total. Les écarts ne constituent pas une validation indépendante. Pour l’IV moyenne à dix séances, l’écart passe de +1,30 à +0,18 point. L’intervalle descriptif à 95 % par 2 000 rééchantillonnages circulaires de blocs de dix dates va de −0,10 à +1,98 point. Les dix décalages de départ sont positifs en relatif. Les 62 règles sur trois horizons et les variantes supplémentaires créent un risque de sélection important. Aucune correction pour tests multiples. Certaines combinaisons ont été définies après examen des résultats.

## 5. Priorités de validation

1. **Fiabiliser les données.** Suivre par source la date économique, la date de réception, le taux de couverture et les avertissements. Vérifier les périodes SEC contre les documents d’origine et restaurer la collecte des consensus et capitalisations. Contrôler les contrats ajustés OCC et comparer l’IV à échéance et distance au prix d’exercice constantes.
2. **Figer les témoins.** Sur les nouvelles séances, conserver en parallèle l’univers commun, le classement IV seule, le classement IV et repli, ainsi que la sélection par IV sur les titres avec première heure complète. Comparer les 20 titres et le quintile. Ne modifier ni seuils ni pondérations pendant l’évaluation.
3. **Évaluer séparément deux objectifs.** Pour un LONG défensif, suivre rendement net, fréquence des pertes de 5 % et exposition sectorielle. Pour la recherche de hausses de 5 %, vérifier les périodes du ROE et tester son apport au repli dans un secteur fort. Mesurer aussi le mouvement maximal en cours de détention si l’objectif réel est un franchissement intrajournalier.
4. **Validation prospective.** Viser au moins six mois supplémentaires incluant plusieurs régimes. Suivre les entrées non chevauchantes, les coûts constatés, le nombre de symboles distincts, la rotation et les pertes. Garder les signaux en observation tant que l’avantage absolu dépend d’un seul mois.

## Reproduction et fichiers

À la racine du dépôt, dans l’environnement Python du projet, la première commande interroge la base locale en lecture seule et rafraîchit les extraits. Avec les extraits conservés, exécuter uniquement la seconde pour reproduire les calculs. Une nouvelle extraction peut différer si les tables ont été corrigées.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_batch_long_20261220_extract
.\.venv\Scripts\python.exe -m scripts.research.us_batch_long_20261220
```

- [Contrôles SQL de l’inventaire](inventaire.sql) — volumes des collectes et anomalies de datation.
- [Résultats des 62 règles sur trois horizons](scores.csv) — `ret` et `universe` en %, `edge` en points, `win` en % des positions gagnantes, `positive` en % des dates de surperformance, `early` et `late` en points. `lo` et `hi` bornent l’écart relatif par blocs de 5 ou 10 dates.
- [Comparaisons à couverture identique](pairs.csv) — `gain` mesure le rendement supplémentaire par rapport à `reference`.
- [Contrôles par date à dix séances](checks.csv) — `quintile` désigne les 20 % supérieurs, `top20` les 20 premiers titres, `first_only` le premier composant et `last_iv_only` la dernière IV. `stress` impute −100 % aux résultats manquants et `clipped` mesure l’écart avec rendements plafonnés à ±15 %.
- [Extraction](../../../scripts/research/us_batch_long_20261220_extract.py) et [calcul](../../../scripts/research/us_batch_long_20261220.py). Les sorties de travail, dont `daily.csv`, les données intermédiaires et les extraits Parquet, restent localement dans `artifacts/research/us_batch_long_20261220/`. Les trois CSV joints sont les copies figées de cet audit.
