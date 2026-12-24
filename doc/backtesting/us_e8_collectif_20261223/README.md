# E8 — Risque collectif et choix des actions après Oracle

**Résultat du 23 décembre 2026 — conserver B29 et la protection mixte actuelle.** Aucune alerte au premier trimestre 2025, puis 30 alertes en 62 séances de signal au deuxième trimestre. Réduire les nouveaux achats a coûté 2 767 USD de capital final à 8 pb par côté sur la simulation de 4 000 USD. Aucun des deux nouveaux classements ne franchit les [critères définis avant calcul](protocole.md).

## 1. Le modèle a manqué la baisse de février

Chaque soir, on estime quelle part des 179 titres Oracle terminerait en gain net avec le stop et l’horizon habituels. Le modèle observe la fraction des titres au-dessus de leur moyenne sur 50 séances, la dispersion de leurs rendements sur cinq séances, leur volatilité médiane sur vingt séances et l’évolution de ces trois mesures sur cinq séances. Il émet une alerte si la prévision se situe sous le premier quartile des prévisions ajustées sur les années passées.

| Signal en 2025 | Au-dessus de la moyenne à 50 séances | Réussite prévue du groupe | Réussite observée | Alertes |
|---|---:|---:|---:|---:|
| Janvier | 44,7 % | 34,0 % | 35,4 % | 0/20 |
| Février | 33,4 % | 34,7 % | 14,4 % | 0/19 |
| Mars | 16,0 % | 33,6 % | 19,5 % | 0/21 |
| Avril | 7,0 % | 27,1 % | 42,2 % | 15/21 |

En février, la plus basse prévision quotidienne reste à 32,88 %, au-dessus du seuil annuel de 30,23 %. Le modèle a appris sur 2021–2024 qu’une faible proportion de titres au-dessus de leur moyenne était associée, toutes choses égales par ailleurs, à davantage de réussites futures. Cette composante augmente la prévision de 0,90 point en moyenne en février et de 2,28 points en mars. En avril, la volatilité médiane enlève à elle seule 7,93 points. La première alerte tombe à la clôture du 9 avril, applicable aux nouveaux achats du 10. Ces contributions décrivent le modèle ajusté, sans établir de causalité économique.

Les 1 190 dates de prévision disposent toutes des variables requises. Sur 1 140 dates avec un résultat qualifié pour au moins 162 titres, l’erreur quadratique moyenne sur la fraction de gagnants atteint 0,03925 contre 0,03785 en utilisant la seule fréquence historique. La fréquence observée vaut 32,83 % en alerte contre 32,90 % en dehors. Le gain net moyen du groupe est même plus élevé en alerte, +0,479 % contre +0,037 %. Un petit nombre de hausses importantes peut compenser beaucoup de pertes. [Résultats du groupe](risk.csv) · [Coefficients et frontières annuelles](folds.csv).

## 2. Simulation du portefeuille

Le pilote P2 brut + P4 sélectionne les mêmes cibles dans les trois scénarios. Chaque compte gère indépendamment ses cinq places, ses quantités entières et sa protection mixte. E8 réduit de moitié le montant des nouveaux achats les jours d’alerte. Les positions déjà détenues suivent les règles habituelles. Le contrôle uniforme applique continuellement 88,15 % de la cible, soit le même facteur moyen prévu sur les dates de signal. Ce contrôle utilise le nombre d’alertes connu après coup.

| Coût par côté | Stratégie | Capital final | Rendement depuis 2021 | Exposition moyenne en test | Recul maximal intrajournalier en test |
|---|---|---:|---:|---:|---:|
| 0,08 % | B29 de référence | 15 160,96 $ | +279,02 % | 70,85 % | −22,61 % |
| 0,08 % | B29 + alerte E8 | 12 393,60 $ | +209,84 % | 64,44 % | −23,14 % |
| 0,08 % | Réduction uniforme | 13 207,55 $ | +230,19 % | 62,36 % | −20,40 % |
| 0,18 % | B29 de référence | 10 803,00 $ | +170,08 % | 70,26 % | −25,54 % |
| 0,18 % | B29 + alerte E8 | 9 569,42 $ | +139,24 % | 63,97 % | −25,14 % |
| 0,18 % | Réduction uniforme | 9 998,02 $ | +149,95 % | 61,94 % | −21,83 % |

Le compte commence à 4 000 USD en janvier 2021. Jusqu’au 3 janvier 2022 inclus, le parcours est identique à frais identiques. Les 1 190 séances d’exécution évaluées vont du 4 janvier 2022 au 1er octobre 2026. À 8 pb, elles commencent avec 3 859,61 USD, puis donnent +292,81 % pour B29 contre +221,11 % pour E8. À 18 pb, elles commencent avec 3 686,93 USD, puis donnent +193,01 % contre +159,55 %. Les quatre positions ouvertes en fin de parcours sont valorisées à la clôture.

| Portefeuille à 0,08 % par côté | T1 2025 | T2 2025 |
|---|---:|---:|
| B29 | −9,72 % | +24,64 % |
| B29 + alerte E8 | −9,86 % | +15,51 % |
| Réduction uniforme | −9,18 % | +23,17 % |

Les comptes ne repartent pas de zéro chaque trimestre. L’historique des positions et du capital explique le petit écart du premier trimestre malgré l’absence d’alerte. Les trimestres utilisent les dates de valorisation du portefeuille. Les diagnostics des signaux utilisent les dates de décision.

Sur 282 alertes, seules 113 coïncident avec des propositions du pilote. À 8 pb, 152 achats ont été réalisés avec une cible réduite. Les calendriers décalés conservent le nombre et la succession des alertes. 58 des 100 décalages finissent au moins au niveau d’E8 à 8 pb et 53 à 18 pb. L’exposition réalisée varie à cause des places, des arrondis et de la protection. Les tests appariés donnent −1,87 et −1,18 pb par séance face à B29, sans supériorité aux deux coûts. [206 simulations](portfolios.csv) · [Trimestres](quarters.csv) · [Décalages](shifts.csv) · [Tests du portefeuille](portfolio_tests.csv).

## 3. Peut-on mieux classer les titres ?

À chaque date, les deux classements choisissent autant de titres que B29, dans la population couverte avec AUC locale d’au moins 0,50. La régression régularisée estime le gain relativement aux pairs du jour. L’autre modèle compare des paires et apprend à placer le meilleur des deux devant l’autre. Les deux utilisent les mêmes neuf variables. Cette étape porte sur les candidats avant le pilote. Aucun ordre supplémentaire n’est simulé pour un classement non retenu.

| Méthode | Gain moyen à 8 pb | Gain moyen à 18 pb | Gagnants | Stops | Gains ≥ 15 % à 8 pb | Années devant B29 |
|---|---:|---:|---:|---:|---:|---:|
| B29 | +0,481 % | +0,280 % | 36,63 % | 5 185 | 796 | — |
| Régression relative | +0,509 % | +0,308 % | 32,71 % | 5 619 | 848 | 2/5 |
| Comparaison par paires | +0,272 % | +0,071 % | 35,69 % | 5 180 | 672 | 2/5 |

Moyenne des gains par panier à dix séances, chaque jour de sélection ayant le même poids. Les 8 961 signaux par méthode correspondent à 1 116 dates comparables sur 1 190, avec 12 abstentions et 62 dates comportant un panier incomplet. Les rendements à dix séances se chevauchent et ne sont pas cumulables. Les dates comparables dépendent des méthodes présentes, d’où une petite différence avec E7. Sur les 1 082 journées où tous les titres admissibles sont observés, B29 obtient +0,479 %, la régression +0,518 % et les paires +0,294 %.

La régression ne partage que 43 choix avec B29. Elle trouve 52 grands gains supplémentaires mais provoque 434 stops de plus. En donnant le même poids à chaque signal individuel au lieu de chaque date, B29 atteint +0,544 % contre +0,440 % pour la régression. L’avantage de 0,028 point mesuré avec le critère principal reste incertain, avec une probabilité ajustée de Holm de 0,927 pour la supériorité, blocs de 20 séances. Même décision avec les blocs de 10 et 40 séances.

Au T1 2025, la régression donne −1,34 % contre −2,43 % pour B29, puis +2,69 % contre +2,73 % au T2. En 2022, elle perd 0,86 % contre 0,27 % pour B29. Les deux classements échouent aux critères annuels et statistiques. Le seul épisode de 2025 ne justifie pas leur utilisation. [Détail des classements](ranking.csv) · [Tests appariés](ranking_tests.csv).

## 4. Contrôles et reproduction

Les 1 443 valeurs quotidiennes du portefeuille témoin sont identiques à E1 à chaque coût. Les dates de signal précèdent d’une séance les dates d’exécution. Les résultats utilisés par les modèles sont échus à J+11 avant chaque frontière annuelle. Un second calcul par moindres carrés augmentés reproduit les prévisions de risque. Les scripts contrôlent les empreintes des fichiers et les quantités de signaux quotidiennes.

Les données sont rétrospectives, avec corrections de cours archivées. Le moteur utilise des barres de cinq minutes avec recours à des estimations journalières lorsque nécessaire, 852 observations titre-séance sur 6 086 dans le compte E8 à 8 pb. Les résultats ne valident pas la performance future du lot actif. Aucun recours à EODHD, aucun changement de production.

Depuis la racine du dépôt avec les archives locales, exécuter dans cet ordre les deux modules.

```powershell
& .\.venv\Scripts\python.exe -m scripts.research.us_e8_collectif
& .\.venv\Scripts\python.exe -m scripts.research.us_e8_portfolio
```

[Modèles](../../../scripts/research/us_e8_collectif.py) · [Portefeuille](../../../scripts/research/us_e8_portfolio.py) · [Tests](../../../tests/test_us_e8_collectif.py) · [Manifeste](manifest.json) · [Prévisions quotidiennes](../../../artifacts/research/us_e8_collectif/20261223-v1/daily.csv) · [Courbes](../../../artifacts/research/us_e8_collectif/20261223-v1/equity.csv)
