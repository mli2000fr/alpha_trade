# E19 — Faut-il privilégier les nouveaux leaders après le filtre LONG ?

**23 décembre 2026 · E19 reste désactivé.** La rotation proposée augmente le nombre d’achats de nouveaux leaders de 107 à 169. À exposition comparable, elle termine 1 479,28 USD derrière B29 et porte le recul maximal de 22,61 % à 29,20 % au tarif habituel. Dans les sélections LONG comparables le même jour, les anciens leaders obtiennent un meilleur rendement moyen. L’écart médian est proche de zéro.

[Protocole avant calcul](protocole.md) · [208 simulations](portfolios.csv) · [Résultats des périodes](diagnostic/windows.csv) · [Comparaisons par date](diagnostic/matched.csv)

![E19 et témoins, capital, épisode de baisse et écarts annuels](diagnostic/e19.png)

## Ce que signifie « leader »

Chaque soir, on reprend les 179 candidats Oracle. Un leader fait partie du meilleur quart sur vingt séances et dépasse le SPY sur cette période. On compare les mêmes titres sur les vingt séances précédentes pour distinguer trois situations.

- Un **nouveau leader** vient d’entrer dans ce groupe.
- Un **leader persistant** se classe dans ce groupe sur les deux périodes.
- Un **ancien leader** en est sorti. Il peut encore progresser ou avoir fortement baissé. Cette catégorie ne garantit aucun rebond.

Cette classification sert à analyser la sélection. Le classement expérimental utilise les rendements relatifs au SPY à 5, 10, 20 et 60 séances et la variation de force relative entre deux périodes successives de 20 séances. La variante E19 ajoute une mesure de rotation sectorielle. La priorité finale donne 60 % au rang du pilote B29 et 40 % au rang expérimental. Un titre sans historique suffisant conserve sa place. Les filtres Oracle et LONG restent en amont.

## Le modèle LONG privilégiait-il trop les anciens leaders ?

Sur 1 190 dates de décision de 2022 à 2026, 213 010 candidatures Oracle sont étudiées. Parmi les candidatures ayant un score LONG, le taux de sélection des nouveaux leaders est de 5,90 %, contre 6,18 % pour les anciens et 7,12 % pour les persistants. Un titre peut se présenter plusieurs jours. Les 9 472 sélections LONG comprennent 1 603 nouveaux leaders, 1 711 anciens, 719 persistants, 5 400 autres et 39 non classables.

Le score LONG moyen des nouveaux leaders retenus est de 62,0 %, contre 60,9 % pour les anciens. Pour comparer à marché identique, on mesure chaque jour le rendement moyen des signaux de chacun des deux groupes, puis on garde uniquement les journées où les deux sont évaluables. Ces chiffres sont des rendements nets par signal, avec entrée à l’ouverture suivante, stop à 5 %, sortie au plus tard à l’ouverture de J + 11 et 0,08 % de frais par côté. Ils ne sont pas cumulés comme ceux d’un portefeuille.

| Sélections LONG | Dates communes | Nouveaux leaders | Anciens leaders |
|---|---:|---:|---:|
| Ensemble de la période | 617 | −0,03 % | +1,33 % |
| Décembre 2024 | 19 | −0,26 % | +0,73 % |
| Premier trimestre 2025 | 37 | −3,56 % | −1,71 % |
| Deuxième trimestre 2025 | 48 | −1,55 % | +2,65 % |
| Rebond du 8 avril au 30 juin 2025 | 43 | −1,34 % | +3,57 % |

**Le filtre LONG change l’écart observé.** Sur l’ensemble des candidats Oracle, les nouveaux leaders sont derrière les anciens de 0,08 point en moyenne. Parmi les candidats avec un score LONG, l’écart atteint 0,17 point. Dans la liste finale, il atteint 1,36 point. Les univers et les dates admissibles diffèrent. On ne peut pas attribuer ce résultat au seul modèle LONG.

L’écart moyen dans la liste finale est défavorable aux nouveaux leaders chaque année, avec seulement 22 dates communes en 2023. Un contrôle descriptif par rééchantillonnage de blocs de vingt séances donne un intervalle à 95 % de −2,46 à −0,26 points pour la différence nouveaux moins anciens. En plafonnant chaque rendement à ±15 %, la différence moyenne reste de −0,99 point. La médiane est proche de zéro. Les périodes se chevauchent et ces vérifications historiques ne constituent pas une validation indépendante d’une stratégie de rebond.

[Mesures par groupe](diagnostic/leaders.csv) · [Comparaison par date et par année](diagnostic/matched.csv) · [Sensibilité aux extrêmes](diagnostic/sensitivity.csv)

## Les achats qui ont changé

Pour isoler l’effet immédiat du classement, chaque séance est rejouée à partir des mêmes positions, liquidités, exclusions et historiques B29. On compare les achats de cette seule séance puis on revient au parcours de référence. À 0,08 % par côté, E19 modifie les titres achetés sur **200 séances**. La composante ETF change les achats de 39 séances par rapport à la rotation du titre seule, à situation initiale identique.

Sur 195 séances avec des titres ajoutés et retirés évaluables des deux côtés, les remplaçants d’E19 rapportent en moyenne **+0,42 % contre +1,24 % pour les titres écartés**. Il s’agit du rendement standardisé des signaux à dix séances. Dans le véritable rejeu, chaque portefeuille conserve son propre historique. Les achats diffèrent alors sur 574 dates, car chaque remplacement change les dates de sortie et les places disponibles ultérieurement.

| Achats du compte à 0,08 % | Nouveaux | Anciens | Persistants | Total avec les autres titres |
|---|---:|---:|---:|---:|
| B29 | 107 | 144 | 37 | 858 |
| E19 | 169 | 124 | 52 | 887 |

[Achats modifiés](diagnostic/changes.csv) · [Remplacements séance par séance](diagnostic/direct.csv)

## Résultat des portefeuilles

Le compte démarre à 4 000 USD en 2021. Après une période initiale commune, le premier signal étudié date du 3 janvier 2022 et la première intervention possible du 4 janvier. Fin de simulation le 1er octobre 2026. Chaque variante recalcule son propre pilote et ses comptes avec cinq places, quantités entières, tailles P2 brut + P4, protection mixte et mêmes sorties. Le classement n’applique aucune réduction de taille supplémentaire.

| Variante | Solde à 0,08 % par côté | Recul maximal intrajournalier | Solde à 0,18 % | Recul maximal intrajournalier |
|---|---:|---:|---:|---:|
| B29 | 15 160,96 USD | −22,61 % | 10 803,00 USD | −25,54 % |
| Force relative seule | 8 781,01 USD | −29,35 % | 6 393,59 USD | −34,27 % |
| Rotation du titre seule | 14 823,63 USD | −24,86 % | 10 895,49 USD | −27,01 % |
| **E19 avec ETF** | **13 681,67 USD** | **−29,20 %** | **10 000,16 USD** | **−31,81 %** |

L’exposition moyenne au tarif bas est de 70,44 % avec E19 et de 70,85 % avec B29. E19 termine 1 141,96 USD derrière la rotation du titre seule. L’ajout de la composante sectorielle n’améliore donc pas cette variante sur l’ensemble de la simulation.

| Période à 0,08 % par côté | B29 | Rotation du titre | E19 |
|---|---:|---:|---:|
| 2022 | +30,89 % | +32,78 % | +32,78 % |
| 2023 | +57,23 % | +34,94 % | +38,09 % |
| 2024 | +44,09 % | +35,38 % | +26,15 % |
| 2025 | +33,17 % | +31,16 % | +30,98 % |
| 2026 au 1er octobre | −0,52 % | +20,72 % | +17,00 % |
| Décembre 2024 | −6,52 % | −6,00 % | −5,99 % |
| Premier trimestre 2025 | −9,72 % | −6,48 % | −8,38 % |
| Baisse du 27 novembre 2024 au 8 avril 2025 | −20,57 % | −20,65 % | −20,89 % |
| Rebond du 8 avril au 30 juin 2025 | +32,32 % | +29,33 % | +27,25 % |

E19 améliore décembre et le premier trimestre, mais l’avantage disparaît début avril. Du 27 novembre au 30 juin, il gagne 0,67 % contre 5,10 % pour B29. La bonne période partielle de 2026 ne compense pas le retard de 2023 et 2024.

[Rendements annuels](returns_Y.csv) · [Trimestres](returns_Q.csv) · [Achats et rendements par période](diagnostic/windows.csv)

## Rotation sectorielle et limites

L’archive des onze ETF sectoriels commence en janvier 2023. Pour chaque titre, la proximité est estimée à partir de la corrélation des rendements quotidiens relatifs au SPY sur 60 séances, en s’arrêtant 20 séances avant le signal. Il faut au moins 50 observations communes et une corrélation de 0,20. L’ETF retenu est celui dont la corrélation est la plus élevée. Il s’agit d’une proximité de comportement, pas d’une appartenance sectorielle officielle.

Au total, 6 405 des 9 472 sélections disposent d’une correspondance exploitable, soit 67,6 %. La première date couverte pour les sélections est le 14 avril 2023. Sans correspondance, E19 conserve le score de rotation du titre seul. Les deux courbes sont identiques avant la première application possible. Parmi les ETF, le meilleur score de rotation en fin de mois passe de XLY en novembre à XLK en décembre, XLF en janvier, XLP en février, XLE en mars et XLK en avril. Il s’agit du classement calculé à la clôture du mois, sans connaissance du mois suivant. [Scores quotidiens des ETF](sectors.csv) · [Rotation mensuelle](diagnostic/monthly_etf.csv).

Sur 100 permutations du rang expérimental entre titres du même jour, 7 atteignent le solde d’E19 au tarif bas et 4 au tarif élevé. Deux atteignent B29 à chaque tarif. Les tests de rendement journalier ne valident pas E19 face à B29 ou à la rotation sans ETF. Les observations et le choix de l’hiver 2024–2025 sont rétrospectifs. [Permutations](permutations.csv) · [Tests par blocs](bootstrap.csv).

## Vérifications et reproduction

Les listes historiques correspondent à celles du pilote et ses courbes B29 sont reproduites aux deux tarifs. Les prix proviennent des archives locales. La comparaison descriptive utilise les résultats complémentaires d’E9 déjà vérifiés dans E10. Cela porte le nombre de sélections évaluables de 9 072 à 9 363 sur 9 472. Tous les rendements communs concordent à 10⁻¹⁰ près. Les résultats futurs n’interviennent pas dans le classement. Avec les résultats initiaux seuls, l’écart reste de −1,34 point sur 597 dates communes. [Couverture](diagnostic/coverage.csv).

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e19_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e19_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e19_rotation.py
~~~

[Manifeste](manifest.json) · [Vérifications du diagnostic](diagnostic/checks.json). Archives dans `artifacts/research/us_e19_rotation/20261223-v1`. Aucune activation dans le pipeline américain, aucune collecte extérieure et aucun ordre envoyé.
