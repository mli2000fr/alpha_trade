# E32 — Un plafond progressif protège-t-il mieux les achats LONG en hausse fragile ?

**Décision du 26 décembre 2026 — ne pas activer E32.** Sur 100 000 $ investis en 2021, E32 termine 179 $ devant E26 au tarif habituel. Le recul maximal diminue de 1,91 point par rapport à E26. Le plafond fixe d’E31 offre déjà une protection comparable. Le score progressif ne classe pas de façon régulière les risques de stop et l’avantage de rendement reste incertain.

![Écart de capital face à E26 et au plafond fixe E31, puis fréquence de stop par score](e32.png)

## Ce qui a changé

Le [protocole](protocole.md) conserve les 860 propositions de B29 et les tailles d’E26 à cinq indicateurs. L’intervention porte sur les 89 hausses fragiles identifiées par E31, sur 56 titres. Une hausse sur au moins deux horizons parmi 5, 20 et 60 séances coïncide avec la dégradation d’au moins deux indicateurs financiers du dernier trimestre par rapport à la moyenne des deux précédents.

Chaque condition remplie ajoute un point au soir du signal. Les données manquantes ne donnent aucun point. Les dépôts trimestriels doivent être antérieurs au signal, le dernier de 130 jours au maximum.

| Condition | Mesurable sur 89 | Point attribué |
|---|---:|---:|
| La croissance annuelle des ventes ralentit deux trimestres de suite | 89 | 39 |
| L’évolution annuelle de la marge opérationnelle recule deux fois de suite | 89 | 41 |
| La trésorerie d’exploitation rapportée aux ventes se dégrade relativement à la marge opérationnelle | 89 | 28 |
| Les volumes médians baissent sur les deux fenêtres de 5 et 20 séances comparées aux 15 et 40 séances précédentes | 89 | 27 |
| Le score LONG est sous sa médiane passée sur 20 séances, avec au moins deux observations du même modèle | 77 | 12 |
| L’entreprise est sous la médiane de ses pairs pour au moins deux trajectoires financières sur trois | 0 | 0 |

Les secteurs datés ne sont disponibles qu’en septembre 2026. La dernière hausse fragile proposée par le pilote date du 13 juillet 2026. **Le test principal porte donc sur cinq critères mesurables.** Une simulation exploratoire utilise le secteur connu ultérieurement et compare chaque titre à au moins cinq autres entreprises du même secteur, d’après les dépôts disponibles avant chaque signal. Elle ajoute un point à 80 des 89 propositions. Cette reconstitution ne pourrait pas être utilisée telle quelle à l’époque.

## Le score identifie-t-il les achats risqués ?

| Points | Plafond sur la taille B29 | Propositions | Stop de 5 % dans les trois séances | Rendement moyen net à dix séances |
|---|---:|---:|---:|---:|
| 0 ou 1 | 75 % | 38 | 13 sur 38, soit 34,2 % | +0,01 % |
| 2 | 50 % | 33 | 15 sur 33, soit 45,5 % | −0,46 % |
| 3 ou plus | 25 % | 18 | 6 sur 18, soit 33,3 % | +0,18 % |

Le groupe le plus pénalisé présente la fréquence de stop la plus basse des trois, sur seulement 18 propositions. Sur les 1 261 hausses fragiles sélectionnées avant le pilote, les 1 238 résultats disponibles donnent des fréquences croissantes de 30,7 %, 33,3 % et 34,2 %. Le dernier groupe contient aussi 11,5 % de grands gains nets d’au moins 15 %, contre 6,9 % dans le premier. Un risque de stop accru peut donc coexister avec un potentiel de gain supérieur. Les observations peuvent se chevaucher. [Détail des groupes](cohorts.csv)

Les plafonds s’appliquent après les réductions E26, toujours en gardant la taille la plus faible. Par rapport au plafond fixe de 50 % d’E31, 33 montants augmentent et 17 diminuent. Les 39 autres restent identiques. [Décisions à la clôture](decisions.csv) et [opérations simulées](trades.csv)

## Replay des portefeuilles

La trajectoire commune de 2021 amène les comptes de 100 000 $ à 93 717 $ au tarif habituel et 89 112 $ au tarif élevé à la clôture du 3 janvier 2022. La comparaison porte ensuite sur 1 190 séances du 4 janvier 2022 au 1er octobre 2026. Les frais s’appliquent à l’achat et à la vente. Les reculs maximaux sont calculés en séance depuis le début de la comparaison. Chaque compte gère séparément les arrondis en actions entières, liquidités, protections, dividendes et intérêts selon le moteur d’E31.

| Variante | Capital à 0,08 % | Recul maximal | Capital à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| E26 cinq indicateurs | 444 389 $ | −22,29 % | 322 550 $ | −24,29 % |
| E31 plafond fixe de 50 % | 441 094 $ | −20,38 % | 326 692 $ | −22,07 % |
| **E32 plafond progressif** | **444 569 $** | **−20,38 %** | **331 987 $** | **−22,04 %** |
| Plafond fixe de 25 % | 435 746 $ | −19,77 % | 327 130 $ | −21,43 % |
| Plafond fixe de 75 % | 441 546 $ | −21,39 % | 325 780 $ | −23,00 % |
| Secteurs reconstitués après coup | 433 973 $ | −19,77 % | 323 704 $ | −21,43 % |

Les écarts sont calculés avant arrondi. À 0,08 %, l’avance d’E32 sur E26 vaut 179,09 $ et celle sur le plafond fixe E31 vaut 3 474,42 $. Les reculs d’E31 et E32 diffèrent de moins de 0,01 point. Avec 4 000 $ au départ, E32 termine à 17 057,33 $, derrière E26 à 17 169,14 $ et devant le plafond E31 à 16 990,25 $. Les courbes témoins reproduisent chaque clôture de l’expérience précédente à 0,000001 $ près aux deux capitaux et aux deux tarifs. [Résultats de toutes les variantes](portfolios.csv)

## Baisse de fin 2024 et début 2025

| Variation aux clôtures, 0,08 % par côté | B29 | E26 | E31 plafond fixe | E32 |
|---|---:|---:|---:|---:|
| 26 novembre 2024 au 8 avril 2025 | −21,05 % | −19,75 % | −18,14 % | −18,03 % |
| 2022 depuis le 3 janvier | +32,50 % | +35,33 % | +36,81 % | +37,97 % |
| 2023 | +57,99 % | +61,44 % | +62,10 % | +60,12 % |
| 2024 | +49,62 % | +54,41 % | +51,88 % | +55,19 % |
| 2025 | +31,20 % | +38,42 % | +36,37 % | +38,04 % |
| 2026 jusqu’au 1er octobre | −1,32 % | +1,54 % | +2,46 % | +0,23 % |

Pendant la baisse, les six propositions concernées ont toutes deux points. E31 et E32 ont donc appliqué le même plafond de 50 %. L’écart de 0,11 point provient de la trajectoire antérieure des comptes et des différences de quantités. Il ne démontre aucune détection supplémentaire de cette baisse. [Périodes et reculs aux clôtures](periods.csv)

## Résistance aux changements

- **Effet des titres.** En revenant aux tailles d’E31 pour un seul des 38 titres modifiés à la fois, E32 finit derrière E26 dans 17 cas au tarif habituel et aucun au tarif élevé. Pour DAKT, seule la décision du 27 février 2024 change. Revenir de 75 % à 50 % ce jour-là ramène le capital final à 440 298 $, sous les deux témoins. [Contrôle ajouté après le replay](diagnostic.md) et [détail par titre](influence.csv)
- **Données LONG manquantes.** Conserver le plafond fixe d’E31 quand l’historique LONG est insuffisant ramène E32 à 440 960 $ à 0,08 %. Attribuer un point dans ces cas donne 440 935 $. L’avance sur E26 disparaît dans les deux cas.
- **Exposition.** À 0,08 %, un plafond fixe de 55,93 % choisi après coup pour approcher l’exposition moyenne d’E32 de 66,91 % atteint 439 558 $ avec un recul de 20,56 %. Sur 200 redistributions des coefficients par année et taille E26, 83 atteignent ou dépassent le capital d’E32 et 15 font aussi bien à la fois sur le capital et sur le recul. À 0,18 %, ces nombres passent à 70 et 14. [Contrôles](controls.csv)
- **Retrait d’un critère.** Au tarif habituel, les capitaux atteignent 432 460 $ sans les ventes, 432 249 $ sans la marge, 449 875 $ sans la trésorerie, 453 656 $ sans les volumes et 447 642 $ sans le score LONG. Sans volumes, le recul monte à 20,90 % et la baisse de fin 2024 à début 2025 atteint 18,68 %. Le meilleur capital parmi ces essais est une observation exploratoire.
- **Incertitude.** E32 satisfait les critères de capital et de recul à 100 000 $. Les quatre tests de rendement journalier échouent après correction de Holm avec des blocs de 20 séances et 10 000 tirages, ainsi qu’avec les blocs de 10 et 40 séances. À 0,08 %, la différence journalière moyenne avec E26 est de −0,085 point de base malgré un capital final légèrement supérieur. La moyenne arithmétique et le rendement composé ne mesurent pas la même chose. [Tests appariés](bootstrap.csv)

L’historique a servi aux expériences précédentes. Les transactions sont simulées, avec repli sur données quotidiennes quand les cours intrajournaliers sont incomplets. La priorité pour une prochaine étude est de distinguer les risques de stop des grands gains sacrifiés par les réductions. Aucun changement de la sélection, du suivi virtuel E28 ni des ordres Alpaca. Aucune connexion EODHD.

## Reproduction hors ligne

Les archives détaillées se trouvent dans `artifacts/research/us_e32_hausses_fragiles/20261226-v3`. Le premier essai s’est arrêté avant le calcul des comptes. Le second et le troisième ont produit des ordres et courbes identiques. La troisième version distingue les deux noms de colonnes sectorielles dans le CSV. [Manifeste et contrôles](manifest.json)

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e32_hausses_fragiles
.\.venv\Scripts\python.exe -m scripts.research.us_e32_influence
.\.venv\Scripts\python.exe -m scripts.research.us_e32_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e32_hausses_fragiles.py
~~~
