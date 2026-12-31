# E38 — Le renouvellement annuel explique-t-il l’inversion des LONG ?

**Décision du 26 décembre 2026 — conserver B29 et ne pas activer de transition.** En janvier 2025, mélanger les deux générations sur 40 séances réduit la perte moyenne des paniers de 1,90 % à 0,59 %. L’avantage disparaît en moyenne sur les autres débuts d’année. En février 2025, l’inversion touche aussi les deux références de 2024. Le renouvellement peut avoir aggravé certains choix de janvier. Il ne suffit pas à expliquer tout l’épisode.

![Comparaison des classements et des cinq transitions annuelles](e38.png)

## 1. Comparer les modèles sur les mêmes actions

Pour chaque séance, l’ancien modèle de chaque titre reçoit les mêmes variables que le nouveau. Les dix premiers et les dix derniers sont formés avant de connaître leurs résultats, sur les seuls candidats notés par les deux versions. Un écart négatif signifie que les dix mieux classés ont fait moins bien que les dix moins bien classés. Ces groupes sont établis avant les filtres LONG définitifs.

| Mois de sélection | Dernière version utilisée en 2024 | Version la plus fréquente de 2024 | Version 2025 | Rendement moyen des 179 candidats Oracle |
|---|---:|---:|---:|---:|
| Janvier | −1,27 pt | +0,06 pt | −0,86 pt | −0,17 % |
| Février | −2,92 pts | −0,70 pt | −0,19 pt | −3,14 % |
| Mars | +0,31 pt | +1,49 pt | +1,60 pt | −2,70 % |

Les trois premières colonnes mesurent l’écart de classement, la dernière donne le rendement absolu du groupe Oracle. En janvier, le rendement des dix premiers est de −1,75 % avec la version 2025, contre −0,91 % avec la dernière version de 2024 et −1,05 % avec la version dominante. En février, l’ensemble des candidats est déjà en forte baisse. En mars, le classement redevient favorable alors que les dix premiers du nouveau modèle perdent encore 1,45 % en moyenne.

La dernière version et la version dominante de l’année précédente diffèrent pour 5 769 des 8 072 couples comparables du premier trimestre 2025. Dans ces cas, la dernière version a été observée sur une seule date de l’année précédente. Utiliser uniquement celle-ci aurait masqué la différence de diagnostic en janvier. Les candidats Oracle restent présélectionnés. Ces résultats ne permettent pas d’attribuer causalement les pertes à l’ensemble du marché américain.

## 2. Désaccords entre générations

Sur les 60 premières séances de chacune des cinq années étudiées (2022 à 2026), 33 630 comparaisons titre-date sont possibles sur 39 578 scores, soit 85,0 %. Les versions se situent de part et d’autre du seuil strict de 50 % dans 18,9 % des cas. Elles ont en moyenne 1,75 titre en commun dans leurs dix premiers. L’erreur quadratique sur la probabilité de gain est de 0,2310 avec le nouveau modèle et de 0,2376 avec le dernier modèle précédent. Une valeur plus faible indique une meilleure prévision de la probabilité.

En janvier 2025, les versions divergent dans 23,3 % des 2 755 comparaisons et partagent 2,3 titres sur dix. Les rendements ci-dessous sont pondérés par observation titre-date au sein des candidats comparables, sans filtre supplémentaire de rang ou d’AUC.

| Score supérieur à 50 % | Cas en janvier | Rendement en janvier | Cas en février | Rendement en février |
|---|---:|---:|---:|---:|
| Les deux versions | 122 | −0,11 % | 139 | −2,86 % |
| Nouvelle seulement | 317 | −1,22 % | 283 | −3,87 % |
| Ancienne seulement | 326 | −1,53 % | 298 | −3,97 % |

L’accord des deux modèles coïncide avec des pertes plus faibles ces deux mois. Ce tableau descriptif ne mesure pas ce que rapporterait un filtre imposant leur accord. [Diagnostic par période](diagnostic.csv) · [Données quotidiennes](paired_daily.csv)

## 3. Passer progressivement de l’ancien score au nouveau

Pour une transition de H séances, la part du nouveau modèle vaut j/H à la séance j, puis 100 % à partir de H. Si l’ancien manque, on garde le nouveau. Dans le test à taille fixe, seules les actions admissibles selon les seuils B29 actuels peuvent être reclassées. Le nombre retenu reste identique chaque jour. La ligne « ancien » utilise l’ancien score pendant 40 séances lorsque disponible. Les rendements nets par panier portent sur dix séances de détention, avec stop et frais de 0,08 % par côté, à poids égal entre les dates de sélection.

| Classement à taille fixe | Janvier 2025 | Février 2025 | 40 premières séances de 2025 | 40 premières séances, cinq années réunies |
|---|---:|---:|---:|---:|
| Score actuel B29 | −1,90 % | −3,73 % | −2,72 % | −0,422 % |
| Ancien score | −0,86 % | −2,86 % | −1,74 % | −0,244 % |
| Transition 10 séances | −1,81 % | −3,73 % | −2,67 % | −0,484 % |
| Transition 20 séances | −1,04 % | −3,73 % | −2,29 % | −0,440 % |
| Transition 40 séances | −0,59 % | −3,24 % | −1,83 % | −0,338 % |

Sur 200 séances, 191 disposent d’un panier comparable, pour 1 551 sélections par règle. En janvier 2025, la transition de 40 séances remplace 98 des 198 titres et la perte reste voisine de 0,60 % avec la version dominante. Sur les quarante premières séances de 2025, l’amélioration atteint 0,89 point. En retirant 2025, la même règle perd en moyenne 0,13 point face à B29. En 2023, elle ne change aucune sélection. Le résultat sur cinq ans n’est pas statistiquement confirmé (p corrigée de Holm de 0,880).

Dans le contrôle qui refait le top dix avant d’appliquer le seuil de 50 % au score mélangé, la transition de 40 séances propose 1 299 titres contre 1 551 pour B29. Sur 187 dates communes non vides, le rendement moyen passe de −0,574 % à −0,829 %. Le choix de garder ou non la taille du panier importe. [Résultats détaillés](baskets.csv) · [Choix à taille fixe](choices.csv) · [Contrôle de la version dominante](sensitivity.csv)

## 4. Continuité du percentile de chaque titre

Pour mesurer la rareté du score, chaque modèle utilise sa propre distribution des 126 séances précédentes au maximum. Il faut au moins vingt scores antérieurs. On utilise le percentile de l’ancienne version pendant les vingt premières séances. Ensuite on donne progressivement le poids au nouveau percentile sur 10, 20 ou 40 séances. Les observations sont datées et chaque percentile ignore la valeur du jour dans sa distribution de référence.

La continuité permet de calculer un percentile pour **188 des 198 sélections de janvier 2025**, contre zéro en E37. Sur les cinq débuts d’année, 707 des 771 sélections des vingt premières séances sont couvertes. Pour les autres, la place dans le classement reste inchangée. À taille fixe, les trois variantes donnent −2,18 % en janvier 2025 contre −1,90 % pour E37. Sur les 60 premières séances des cinq années, le panier moyen passe de −0,560 % à −0,629 %, −0,619 % et −0,567 % pour les transitions de 10, 20 et 40 séances. La couverture supplémentaire ne suffit pas à améliorer le résultat.

## 5. Portefeuilles simulés sur les titres déjà sélectionnés par B29

Les archives du pilote P2/P4 permettent de rejouer la priorité sur la liste B29 existante. **Ce tableau ne simule pas les substitutions du tableau précédent.** Trois parts reviennent au rang du pilote et deux au nouveau rang sur les titres documentés. Pour les scores bruts, la priorité supplémentaire cesse après les quarante premières séances de chaque année. Pour les percentiles, la règle retrouve ensuite la priorité E37. Les positions, les exclusions, les liquidités et les réinvestissements évoluent séparément.

Départ de 100 000 $ en 2021. Après l’amorçage commun, 93 717 $ à frais usuels et 89 112 $ à frais élevés au 3 janvier 2022. Les comptes sont suivis sur 1 190 séances du 4 janvier 2022 au 1er octobre 2026. Recul maximal mesuré en séance. Les prix quotidiens suppléent certaines données intrajournalières incomplètes.

| Priorité d’achat | Capital à 0,08 % | Recul maximal | Capital à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 inchangé | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| Score actuel ajouté | 300 449 $ | −31,41 % | 218 135 $ | −35,26 % |
| Ancien score ajouté | 203 934 $ | −25,11 % | 139 219 $ | −27,55 % |
| Scores, 10 séances | 294 065 $ | −32,76 % | 214 907 $ | −36,13 % |
| Scores, 20 séances | 224 690 $ | −31,27 % | 157 200 $ | −34,64 % |
| Scores, 40 séances | 273 138 $ | −27,60 % | 195 207 $ | −31,96 % |
| Rareté E37 | 422 365 $ | −25,44 % | 312 239 $ | −26,90 % |
| Percentiles, 10 séances | 305 534 $ | −33,71 % | 227 047 $ | −34,98 % |
| Percentiles, 20 séances | 238 860 $ | −36,29 % | 172 145 $ | −39,83 % |
| Percentiles, 40 séances | 322 413 $ | −22,65 % | 237 070 $ | −27,39 % |

Pour neutraliser les différences de positions héritées des années précédentes, un [contrôle supplémentaire](diagnostic.md) repart du même compte B29 chaque premier soir de l’année. Début 2025, les comptes partent ainsi de 292 118 $ avec les mêmes titres. Sur les 40 prochaines séances à frais usuels, B29 perd 6,49 %, la priorité par score actuel 10,14 % et la transition de 40 séances 9,90 %. Sur 60 séances, les pertes atteignent respectivement 9,45 %, 7,70 % et 10,34 %. Améliorer le panier théorique de janvier ne garantit donc pas un meilleur ordre d’achat pour les places disponibles. [Comptes à départ identique](common_start.csv) · [Parcours complets](portfolios.csv) · [Choix du pilote](priority.csv)

## 6. Vérifications et limites

Les deux références de portefeuille reproduisent toutes les clôtures d’E37 à 0,000001 $ près aux deux tarifs. Les versions historiques sont contrôlées par empreinte, date de disponibilité, identité du titre et ordre des variables. Sur 129 761 vérifications de scores historiques, trois écarts dépassent 10⁻⁸, pour DAC, CLDX et HZO. Ils concernent uniquement la variante dominante. Les observations divergentes sont exclues de la distribution historique. Leur cause exacte reste inconnue. Les prédictions rétrospectives hors dates Oracle et celles de l’ancienne version sur l’année suivante sont reconstruites.

Les décisions sont figées avant lecture des rendements nets, disponibles à J+11. Les tests appariés rééchantillonnent 10 000 fois des blocs de 20 séances sur le calendrier entier, avec contrôles à 10 et 40 séances et correction de Holm par famille de trois durées. Aucune transition ne valide les critères. Seuls cinq renouvellements sont disponibles et la période 2025 était déjà connue. [Protocole](protocole.md) · [Contrôles des modèles](checks.csv) · [Tests](tests.csv) · [Décision et empreintes](manifest.json)

Aucun changement dans le batch, les portefeuilles virtuels, les collectes ou l’IHM. Courbes et données intermédiaires dans `artifacts/research/us_e38_transition/20261226-v1`. Reproduction avec les archives locales depuis la racine du projet.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e38_transition
.\.venv\Scripts\python.exe -m scripts.research.us_e38_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e38_controls
.\.venv\Scripts\python.exe -m scripts.research.us_e38_review
.\.venv\Scripts\python.exe -m pytest -o addopts= --no-cov -q tests/test_us_e38_transition.py
~~~
