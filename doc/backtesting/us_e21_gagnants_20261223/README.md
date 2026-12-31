# E21 — Peut-on repérer les grands gagnants avant l’achat ?

**Décision du 23 décembre 2026 — garder B29.** Le modèle qui étudie plusieurs séances distingue un peu mieux les futurs gains de 15 % dans l’ensemble des signaux. Mais il évalue mal le risque de stop et le classement complet fait moins bien que B29 chacune des cinq années étudiées. Le capital final est inférieur de 6 446,91 USD à frais habituels. Aucune activation.

![Capital des quatre stratégies, baisse et rebond de 2025, écarts de rendement annuels](diagnostic/e21.png)

## Ce que le portefeuille a réellement capté en simulation

Chaque compte part de 4 000 USD en 2021. Après une période commune, la comparaison des achats court du 4 janvier 2022 au 1er octobre 2026. À la veille de la première intervention, le compte vaut 3 859,61 USD avec 0,08 % de frais par achat et par vente, ou 3 686,93 USD avec 0,18 %. Seul le classement change. B29 garde ses filtres, ses cinq places, les quantités entières, la gestion P2 brut + P4 et la protection mixte. Chaque variante recalcule son portefeuille pilote et ses achats au fil des séances.

| Priorité ajoutée à B29 | Solde à 0,08 % | Solde à 0,18 % | Recul maximal en séance à 0,08 % | Gains nets ≥ 15 % à 0,08 % | Stops à 0,08 % |
|---|---:|---:|---:|---:|---:|
| Aucune, B29 | **15 161 $** | **10 803 $** | −22,61 % | 95 | 457 |
| Score complet, données du jour | 12 368 $ | 9 007 $ | −26,44 % | 98 | 485 |
| Probabilité de conserver 15 % | 9 459 $ | 6 837 $ | −20,92 % | 97 | 500 |
| Probabilité de toucher 15 % | 9 928 $ | 7 573 $ | −23,13 % | 94 | 518 |
| Quatre seuils sans pénalité de stop | 12 143 $ | 8 887 $ | −24,19 % | 101 | 503 |
| Risque de stop minimal | 8 437 $ | 6 323 $ | −26,38 % | 75 | 479 |
| **E21 complet avec trajectoires** | **8 714 $** | **6 292 $** | **−33,20 %** | **88** | **496** |

La variante sans pénalité repère **101 grands gains**, six de plus que B29, mais subit 46 stops de plus. Le nombre de gagnants seul ne suffit donc pas. Sur les positions clôturées, les gains d’au moins 15 % rapportent ensemble 26 876 $ à B29 contre 17 639 $ à E21. Les dix meilleurs gains représentent respectivement 6 969 $ et 4 189 $. Ces montants dépendent du capital disponible à chaque achat. Les autres positions clôturées totalisent −15 620 $ et −12 781 $. Quatre positions restent ouvertes chez B29 et cinq chez E21.

À 0,18 %, E21 capture 87 grands gains contre 94 et subit un recul maximal de 34,65 % contre 25,54 %. L’exposition moyenne est proche aux deux tarifs, respectivement 69,08 % contre 70,85 % à 0,08 % et 68,44 % contre 70,26 % à 0,18 %.

[214 simulations](portfolios.csv) · [Périodes et positions](diagnostic/windows.csv) · [Années](returns_Y.csv) · [Trimestres](returns_Q.csv)

## Où les gagnants disparaissent

En repartant chaque matin du même portefeuille B29, E21 change les achats à 190 dates. Sur les 188 dates où les deux côtés sont mesurables, le rendement théorique moyen des titres ajoutés atteint +1,56 % contre +1,31 % pour les titres écartés. Cette comparaison donne le même poids à chaque date et ignore les ajustements de taille.

En laissant au contraire chaque compte évoluer, les achats diffèrent sur **570 dates** à 0,08 %. Une place occupée aujourd’hui peut empêcher un autre achat demain. Sur 858 achats B29 et 876 achats E21, 437 entrées de B29 disparaissent et 455 autres apparaissent. La correspondance exige le même titre et la même date.

- Sur 95 gagnants B29 à 15 % ou plus, E21 en manque 44, en garde 50 au-dessus du seuil et en garde un en dessous.
- E21 trouve 38 autres grands gagnants, soit **88 sur 871 positions clôturées** contre **95 sur 854** chez B29.
- Le cas commun passé sous le seuil est WING. Le 20 octobre 2022, les deux comptes entrent à 119,64 $. B29 garde cinq actions jusqu’à 146,50 $ le 3 novembre et gagne 22,27 % nets. E21 achète quatre actions, en vend deux à 117 $ le 21 octobre puis les rachète à 155 $ le 26 octobre sous l’effet de la protection mixte. Avec le même prix de sortie final, il ne gagne que 6,30 %.

[Substitutions](diagnostic/changes.csv) · [Détail par date](diagnostic/direct.csv) · [Gagnants communs](diagnostic/retention.csv) · [Détail par titre et entrée](diagnostic/winners.csv)

## Toucher un seuil et le conserver

Sur 9 472 sélections LONG de 2022 à 2026, 39 n’ont pas l’historique valide et 109 attendent encore l’échéance dans les archives. Les 9 324 autres couvrent 380 titres. Pour comparer équitablement les signaux, on suppose une entrée le lendemain à l’ouverture, un stop à −5 % pendant dix séances, puis une sortie à l’ouverture suivante. Une ouverture sous le stop est exécutée au prix d’ouverture. Les seuils incluent 0,08 % par côté. Ce calcul standardisé précède les contraintes du portefeuille.

| Gain net | Seuil atteint, borne prudente | Borne favorable | Conservé à la sortie | Atteint puis stoppé |
|---|---:|---:|---:|---:|
| 5 % | 4 750 | 4 795 | 2 427 | 1 125 |
| 10 % | 2 742 | 2 747 | 1 476 | 260 |
| 15 % | 1 538 | 1 540 | 838 | 51 |
| 25 % | 441 | 441 | 217 | 8 |

**700 des 1 538 signaux qui touchent +15 % ne le conservent pas**, dont 51 finissent au stop. Quand le plus haut du jour et le stop sont tous deux possibles, seule une ouverture déjà au-dessus du seuil établit avec certitude le franchissement ce jour-là. Les deux hypothèses diffèrent de seulement deux cas à 15 %. Ces chiffres ne mesurent pas le gain d’une vente anticipée, qui aurait aussi plafonné certains gains supérieurs.

[Seuils sur les signaux et les achats B29](diagnostic/thresholds.csv) · [Les 1 538 franchissements de 15 %](diagnostic/touch15.csv)

## Les trajectoires apportent-elles une information ?

Le témoin utilise 11 variables du jour. Le modèle complet en utilise 195, dont les trajectoires des prix, des volumes et du marché sur 5, 10, 20 et 60 séances et les évolutions des scores Oracle et LONG sur 5, 10 et 20 séances. Les deux modèles disposent des scores du jour. Pour chaque cible, les titres partagent le même modèle, sans identifiant du titre. Le nombre de candidats d’entraînement passe de 25 476 sur 304 titres en 2022 à 149 621 sur 729 titres en 2026.

L’AUC mesure la capacité de classement, avec 0,50 pour le hasard. Le score de Brier mesure l’erreur des probabilités, plus il est faible, mieux c’est.

| Cible et périmètre | Fréquence réelle | Prévision avec trajectoires | AUC du jour → trajectoires | Brier du jour → trajectoires |
|---|---:|---:|---:|---:|
| Conserver 15 %, 9 324 signaux | 8,99 % | 7,64 % | 0,532 → 0,562 | 0,08210 → 0,08170 |
| Conserver 15 %, 848 achats B29 évaluables | 11,20 % | 7,77 % | 0,483 → 0,593 | 0,10155 → 0,09968 |
| Toucher 15 %, tous signaux évaluables | 16,50 % | 15,21 % | 0,551 → 0,566 | 0,13779 → 0,13703 |
| Déclencher le stop, tous signaux évaluables | 57,52 % | 61,08 % | 0,524 → 0,489 | 0,24551 → 0,25502 |

Le signal de gain est modeste et irrégulier. Sur les achats B29, son AUC passe de 0,457 en 2023 à 0,791 en 2026 partielle. Pour la cible de 15 % conservés, la fréquence historique donne un Brier de 0,10197 sur les achats. L’avantage des trajectoires face à cette fréquence et au modèle du jour reste incertain après correction de Holm par date d’achat, avec p = 0,076 dans les deux cas, au-dessus du seuil de 0,05.

**Entre titres du même jour**, la probabilité de conserver 15 % place en tête un groupe qui y parvient dans 9,63 % des cas contre 7,67 % en queue, avec 58,16 % de stops contre 54,73 %. Pour le modèle du jour, les fréquences de gain sont de 10,72 % et 7,98 %. On compare environ un cinquième des choix à chaque extrémité, arrondi au supérieur, à poids égal par date, sur 1 121 et 1 119 dates respectivement. L’amélioration globale de l’AUC ne garantit donc pas un meilleur choix entre titres simultanés.

Sur 470 dates avec les deux types de résultats, les futurs grands gagnants ont bougé de 2,99 % par jour en valeur absolue sur les 20 dernières séances contre 2,89 % pour les autres. Sur cinq séances, les deux groupes sont à environ 3,02 %. L’accélération relative au marché favorise les futurs gagnants à 20 séances, mais va dans l’autre sens à 5, 10 et 60 séances. Ces observations rétrospectives ne fournissent pas de seuil de décision fiable.

[Entraînements](fits.csv) · [Mesures prédictives](diagnostic/metrics.csv) · [Classements journaliers](diagnostic/ranks.csv) · [Trajectoires](diagnostic/profiles.csv) · [Tests prédictifs](predictive_bootstrap.csv)

## Fin 2024 et début 2025

La baisse est déjà visible en décembre. Le tableau suit chaque portefeuille sans le remettre à zéro. Les fenêtres se chevauchent et ne s’additionnent pas.

| Période, frais de 0,08 % par côté | B29 | E21 |
|---|---:|---:|
| Décembre 2024 | −6,52 % | −9,72 % |
| Premier trimestre 2025 | −9,72 % | −14,58 % |
| Deuxième trimestre 2025 | +24,64 % | +8,04 % |
| Du 27 novembre 2024 au 8 avril 2025 | −20,57 % | −28,42 % |
| Du 8 avril au 30 juin 2025 | +32,32 % | +16,40 % |
| Ensemble du 27 novembre au 30 juin | **+5,10 %** | **−16,69 %** |

Le modèle prévoit en moyenne 8,07 % de chances de conserver 15 % sur les achats B29 évaluables de la baisse et 8,28 % sur ceux du rebond. Les fréquences observées passent de 4 sur 81 à 7 sur 38. Les effectifs sont faibles, mais les probabilités moyennes reflètent peu le changement de période. Ces statistiques utilisent la date du signal, les rendements du tableau utilisent les clôtures du portefeuille.

## Conditions du test et décision

Le [protocole](protocole.md) a été fixé avant l’entraînement. Chaque 1er janvier, seules les issues disponibles avant cette date sont apprises, même en cas de stop précoce. Neuf cibles, deux jeux de variables et cinq années donnent 90 modèles LightGBM. Le classement combine 60 % du rang B29 et 40 % du rang E21. Le score E21 pondère les probabilités de conserver 5, 10, 15 et 25 % par 5, 5, 5 et 10, puis retranche cinq fois la probabilité de stop. Les positions sans prévision conservent leur place dans la liste.

Sur 100 permutations du rang E21 entre titres d’une même date, 78 font au moins aussi bien qu’E21 à 0,08 % et 81 à 0,18 %. Le protocole en exigeait moins de cinq. Les tests de supériorité du rendement quotidien échouent aux deux tarifs face à B29 et au modèle du jour. Le rééchantillonnage utilise 10 000 tirages de blocs de 20 séances, avec contrôles à 10 et 40 séances. Les observations se chevauchent et les périodes difficiles étaient connues avant E21. La correction de Holm porte sur les comparaisons prévues dans E21, sans couvrir toute la série des recherches antérieures. Le résultat ne préjuge pas des performances futures.

**Conclusion.** Conserver B29 et laisser E21 hors production. Une prochaine expérience pourrait isoler la gestion des sorties après une hausse, en gardant les entrées B29 identiques et en comptant aussi les grands gains sacrifiés par les ventes anticipées. E21 n’a testé aucune nouvelle règle de vente.

[Permutations](permutations.csv) · [Tests de rendement](bootstrap.csv) · [Manifeste](manifest.json) · [Contrôles](diagnostic/checks.json)

## Reproduction locale

Les 180 978 résultats disponibles concordent avec E14 pour le rendement net, le gain de 15 % et le stop à trois séances. Les courbes B29 ont été comparées à E20 aux deux tarifs. Le diagnostic recharge les 90 modèles et vérifie leurs prévisions et les décomptes de positions. Les archives locales sont dans `artifacts/research/us_e21_gagnants/20261223-v1`. Aucune collecte externe, aucune modification de `us_pipeline` et aucun ordre transmis.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e21_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e21_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e21_gagnants.py
~~~
