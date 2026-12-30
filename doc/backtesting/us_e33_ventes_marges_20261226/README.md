# E33 — Les ventes et les marges suffisent-elles à mieux doser les achats LONG ?

**Décision du 26 décembre 2026 — conserver E28 en observation et ne pas activer E33.** À 0,08 % de frais par côté, E33 avec ses deux modèles termine à 460 977 $. La variante qui applique uniquement les règles de trajectoire termine à **465 989 $**, soit 21 599 $ de plus qu’E26. Son recul maximal diminue de 2,21 points. La meilleure variante a été repérée sur un historique déjà exploré. Les tests statistiques ne permettent pas d’établir un avantage durable.

![Avance sur E26 et proportion des achats atteignant le stop en trois séances](e33.png)

## Ce que la simulation décide

E33 conserve les propositions de B29 et prend pour base la taille de la variante E26 à cinq indicateurs observée dans E28. Les deux nouvelles séries sont la croissance annuelle des ventes et l’évolution sur un an de la marge opérationnelle. Chaque série comporte trois trimestres consécutifs comparables. Le dernier dépôt identifié précède strictement le signal et date d’au plus 130 jours.

Sur 860 propositions, 161 combinent trois trimestres documentés et une hausse du cours sur au moins deux horizons parmi 5, 20 et 60 séances. Ce périmètre est plus large que les 89 cas d’E31 et E32. La règle ne demande plus une alerte sur la trésorerie. La disponibilité des données reste liée au jeu trimestriel d’E26, qui exigeait aussi des flux documentés.

La **variante trajectoires seules** applique les règles suivantes aux titres en hausse.

- Sans recul au dernier trimestre, conserver la taille E26.
- Si une série recule pour la première fois et l’autre reste stable ou progresse, plafonner à 75 % du montant B29.
- Si les deux reculent ou si l’une recule deux trimestres de suite, plafonner à 50 % de B29.
- Toujours conserver la réduction d’E26 si elle est plus forte. Les 699 autres propositions conservent E26.

**E33 avec modèles** ajoute deux estimations sur les titres en dégradation. Un risque élevé de stop dans les trois premières séances réduit le plafond de 25 points. Un potentiel élevé de gain net d’au moins 15 % le relève de 25 points, dans la limite de la taille E26. Si les deux sont élevés, leurs effets se compensent. Les deux variantes modifient chacune 110 propositions sur 63 titres par rapport à E26. Leurs tailles diffèrent sur 34 propositions. [Décisions par titre](decisions.csv)

## Résultats du replay

Les portefeuilles commencent avec 100 000 $ en 2021. Après cette année commune, ils valent 93 717 $ au tarif habituel et 89 112 $ au tarif élevé à la clôture du 3 janvier 2022. Les règles divergent ensuite pendant 1 190 séances du 4 janvier 2022 au 1er octobre 2026. Les frais s’appliquent à l’achat et à la vente. Les reculs maximaux sont mesurés en séance depuis le début de la comparaison. Les comptes gèrent indépendamment les quantités entières, les intérêts, les dividendes, les stops et la protection mixte.

| Règle | Capital à 0,08 % | Recul maximal | Capital à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| E26 cinq indicateurs | 444 389 $ | −22,29 % | 322 550 $ | −24,29 % |
| E31 plafond fixe | 441 094 $ | −20,38 % | 326 692 $ | −22,07 % |
| E32 plafond progressif | 444 569 $ | −20,38 % | 331 987 $ | −22,04 % |
| E33 avec modèles | 460 977 $ | −20,55 % | 342 394 $ | −22,21 % |
| **Trajectoires seules** | **465 989 $** | −20,08 % | **346 232 $** | −21,75 % |
| Trajectoires et risque de stop seul | 458 988 $ | **−19,93 %** | 343 582 $ | **−21,59 %** |
| Dernier trimestre et modèles | 451 738 $ | −20,88 % | 334 879 $ | −22,58 % |
| E33 limitée aux 89 cas E31 | 458 544 $ | −20,73 % | 339 129 $ | −22,43 % |

Les écarts sont calculés avant arrondi. À 4 000 $ et 0,08 %, les trajectoires seules terminent à 17 982,71 $, E33 avec modèles à 17 751,99 $ et E26 à 17 169,14 $. Chaque clôture des quatre témoins a été reproduite aux deux tarifs et aux deux capitaux à 0,000001 $ près. [Toutes les simulations principales](portfolios.csv)

## Une baisse récente n’a pas le même historique qu’une baisse persistante

Le mot « récent » indique un premier recul observé. Sa durée future est inconnue. « Interrompu » signifie qu’un recul antérieur a été suivi d’une stabilisation ou d’une reprise sans autre recul en cours. En cas de situations différentes entre les ventes et les marges, le recul persistant prime, puis le recul récent.

| État des indicateurs | Propositions | Stop dans les trois premières séances | Rendement moyen net à dix séances | Gains ≥ 15 % |
|---|---:|---:|---:|---:|
| Stables ou en hausse | 18 | 16,7 % | −0,38 % | 0 |
| Recul interrompu | 24 | 20,8 % | +2,27 % | 1 |
| Recul récent | 53 | 37,7 % | +0,66 % | 5 |
| Recul persistant | 66 | 40,9 % | −1,35 % | 3 |

Ces rendements individuels théoriques utilisent le stop de 5 %, la sortie à la onzième ouverture et les frais de 0,08 % par côté. Le recul persistant correspond aussi à une moyenne négative de −0,59 % sur les 1 056 résultats évaluables de ce groupe avant le filtre du pilote. Un même titre peut apparaître plusieurs fois. [Groupes complets](cohorts.csv)

## Les grands gagnants sont-ils protégés ?

À 0,08 %, les mêmes 856 achats sont exécutés par E26 et les deux variantes E33. Les 95 achats d’E26 réalisant un gain net d’au moins 15 % restent tous au-dessus de ce seuil. La quantité réellement achetée explique pourquoi conserver les gagnants ne suffit pas à conserver tous leurs gains.

| Groupe de transactions défini d’après E26 | E26 | E33 avec modèles | Trajectoires seules |
|---|---:|---:|---:|
| Gains cumulés sur les 95 grands gagnants | 746 536 $ | 721 081 $ | 726 343 $ |
| Pertes cumulées sur les achats perdants | −1 038 132 $ | −973 002 $ | −974 176 $ |
| Résultat cumulé sur les autres achats clôturés | 641 023 $ | 617 924 $ | 618 845 $ |

La règle simple réduit les pertes d’environ 63 957 $ mais renonce à environ 20 194 $ sur les grands gagnants et 22 178 $ sur les autres gains. Le même capital a été réinvesti à plusieurs reprises. Ces sommes sont des résultats cumulés par transaction. Le solde final inclut aussi les positions encore ouvertes, celles héritées de 2021 et les intérêts. À 0,18 %, les deux variantes conservent les 94 grands gagnants d’E26 avec trois achats de moins. [Rapprochement par groupe](winners.csv)

**Deux exemples du replay.** Sur le signal ARLO du 5 novembre 2024, un recul persistant ramène le montant à 50 %. La perte passe de 10 495 $ pour E26 à 5 271 $ pour la règle simple. Sur NVDA le 14 mai 2024, les deux alertes sont élevées. Le modèle de risque seul aurait limité la position à 50 % pour un gain de 5 503 $. E33 et la règle simple conservent 75 % et gagnent 8 145 $, contre 11 006 $ pour E26.

## Ce que les modèles ajoutent

Chaque janvier, deux régressions logistiques mutualisées entre entreprises apprennent sur les candidats Oracle ayant un score LONG depuis 2021. Les résultats doivent être arrivés à échéance avant le 1er janvier, même pour les stops précoces. Un dépôt financier pèse une unité au total, quel que soit le nombre d’apparitions du titre. Le nombre de dépôts distincts passe de 561 pour le modèle 2022 à 3 337 pour celui de 2026. Le quart supérieur des scores sur les dépôts d’apprentissage définit chaque alerte. [Protocole](protocole.md) et [journal des apprentissages](training.csv)

Sur les 161 propositions, 16 présentent à la fois un risque et un potentiel élevés. Deux réalisent au moins 15 % nets. Les deux concernent NVDA, en mai 2024 et mai 2025. En incluant tous les cas de potentiel élevé, E33 relève la taille de 29 propositions par rapport au modèle de risque seul. Le capital final augmente de 1 989 $ à 0,08 % mais diminue de 1 188 $ à 0,18 %.

Sur les 2 526 sélections LONG en hausse avec résultat disponible, les deux modèles atteignent chacun une aire sous la courbe ROC de 0,498, proche du classement aléatoire de 0,5. Sur les seules 161 propositions, les valeurs sont de 0,467 pour les stops et 0,607 pour les grands gains, sur neuf grands gains seulement. [Mesures prédictives](prediction.csv)

## Résultats annuels et baisse de fin 2024

| Variation aux clôtures à 0,08 % | E26 | E31 plafond fixe | E32 | E33 avec modèles | Trajectoires seules |
|---|---:|---:|---:|---:|---:|
| 2022 depuis le 3 janvier | +35,33 % | +36,81 % | +37,97 % | +37,54 % | +36,24 % |
| 2023 | +61,44 % | +62,10 % | +60,12 % | +62,07 % | +62,11 % |
| 2024 | +54,41 % | +51,88 % | +55,19 % | +56,38 % | +58,06 % |
| 2025 | +38,42 % | +36,37 % | +38,04 % | +39,62 % | +39,90 % |
| 2026 jusqu’au 1er octobre | +1,54 % | +2,46 % | +0,23 % | +1,06 % | +1,81 % |
| 26 novembre 2024 au 8 avril 2025 | −19,75 % | −18,14 % | −18,03 % | −18,30 % | −17,83 % |

Les comptes restent investis entre les années. La règle simple dépasse E26 sur les cinq périodes annuelles. Pendant la baisse, l’avantage vient surtout de fin 2024, avec −4,62 % contre −6,76 % pour E26. Du 31 décembre au 8 avril, les deux baissent presque autant, de 13,84 % et 13,93 %. [Détail des périodes](periods.csv)

## Contrôles et décision

- Le protocole principal satisfait les critères de capital final, de recul et de conservation des grands gagnants. Les quatre écarts de rendement journalier ne passent pas le seuil de 5 % après correction de Holm. Les probabilités ajustées sont de 0,553 sur les blocs de 20 séances. Même verdict à 10 et 40 séances. [Tests principaux](bootstrap.csv)
- Le contrôle de l’alerte de grand gain permet de changer réellement 51 tailles. Sur 100 redistributions au sein de groupes de même année, même gravité et même alerte de stop, 22 font au moins aussi bien qu’E33 à 0,08 % et 27 à 0,18 %. [Redistributions](controls.csv)
- **Contrôles ajoutés après observation.** Revenir à E26 pour un seul des 63 titres modifiés à la fois ne suffit jamais à effacer l’avance des deux variantes aux deux tarifs. À 0,08 %, la trajectoire simple conserve au moins 456 352 $ après ces retraits. Un plafond uniforme choisi après coup pour reproduire son exposition moyenne de 65,92 % donne 436 159 $. Seules 6 redistributions sur 100 de ses tailles font au moins aussi bien à 0,08 %, et 7 à 0,18 %. Le test complémentaire de rendement moyen reste non significatif avec une probabilité ajustée de 0,353. [Méthode](diagnostic.md), [sensibilités](diagnostics.csv) et [test exploratoire](exploratory.csv).

La prochaine validation utile est de figer la règle simple et de la comparer sur des dates inédites. Les résultats restent sensibles à la population d’entreprises documentées, à la répétition des titres et aux données quotidiennes utilisées quand les cours intrajournaliers sont incomplets. Les archives SEC permettent de reconstituer les dates de publication, sans prouver la réception locale le jour même. Aucun changement d’E28, de la sélection, des ordres Alpaca ni des collectes.

## Reproduction hors ligne

Les coefficients, prévisions, ordres, rapprochements par achat et courbes sont conservés dans `artifacts/research/us_e33_ventes_marges/20261226-v1`. [Manifeste et empreintes](manifest.json)

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e33_ventes_marges
.\.venv\Scripts\python.exe -m scripts.research.us_e33_controls
.\.venv\Scripts\python.exe -m scripts.research.us_e33_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e33_ventes_marges.py
~~~
