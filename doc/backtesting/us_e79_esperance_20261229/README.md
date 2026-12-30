# E79 · Les trajectoires et le gain espéré améliorent-ils la sélection LONG ?

**Aucune des quatre nouvelles règles ne remplit les conditions de suivi virtuel.** C obtient le meilleur solde des nouveautés sur le parcours complet. D subit le plus faible recul et résiste le mieux à un départ en liquidités en juin. Si on lui confie en juin les positions du témoin A, D termine cependant 3 613 $ derrière A. Le point de départ change donc la conclusion.

Simulation historique du 5 janvier au 16 octobre 2026 sur les archives E49, déjà étudiées dans [E78](../us_e78_fiabilite_20261229/README.md). Les résultats sont exploratoires. Les critères ont été fixés dans le [protocole](protocole.md) avant ces replays. Aucun ordre transmis, aucun changement de modèle, de batch ou de portefeuille virtuel.

## Parcours complet de 198 séances

Chaque compte part de 100 000 $ et dispose de cinq places. Les deux tarifs s’appliquent séparément à chaque achat et à chaque vente. Le recul maximal mesure la pire baisse depuis un sommet en tenant compte des variations en cours de séance. Soldes arrondis au dollar.

| Règle de présélection | Solde à 0,08 % | Rendement | Recul maximal | Achats | Solde à 0,18 % | Recul maximal à 0,18 % |
|---|---:|---:|---:|---:|---:|---:|
| A · Per Symbol E49 | 97 926 $ | −2,07 % | −21,80 % | 156 | 93 475 $ | −22,95 % |
| B · Correction sur 60 séances | 107 358 $ | +7,36 % | −18,83 % | 161 | 102 298 $ | −19,92 % |
| C · Correction sur 5, 10, 20 et 60 séances | **116 331 $** | +16,33 % | −13,10 % | 152 | **111 090 $** | −13,81 % |
| D · Gain net espéré | 113 333 $ | +13,33 % | **−12,66 %** | 157 | 109 049 $ | **−13,28 %** |
| E · D avec deux candidatures protégées | 109 036 $ | +9,04 % | −17,01 % | 159 | 103 977 $ | −17,60 % |
| F · Témoin E62-F, rangs Oracle et Per Symbol | 130 045 $ | +30,05 % | −19,70 % | 151 | 124 363 $ | −21,05 % |

Rendement, premier recul et achats correspondent au tarif de 0,08 %. Le témoin [E62-F](../us_e62_top_long_20261228/README.md) conserve 13 714 $ d’avance sur C, avec un recul maximal plus profond de 6,60 points.

![Évolution du capital et comparaison selon la date de départ](e79.png)

## Ce que les trajectoires apportent

A retient les dix premiers scores Per Symbol avant filtrage. B à F peuvent choisir parmi les vingt premiers. Les mêmes filtres bruts et le même nombre de candidatures par soir s’appliquent à tous, soit 1 893 candidatures par variante. Le portefeuille suit ensuite les décisions du pilote historique. Une candidature ne garantit donc aucun achat.

Pour isoler l’effet des horizons, **comparer C à B**. B corrige la probabilité d’un titre en observant les erreurs récentes du modèle sur les autres titres de score voisin. C fait la moyenne de quatre corrections, de la plus récente à la plus lente. La trajectoire mesurée ici est celle de la fiabilité des scores comparables. Chaque résultat entre dans le calcul onze séances après le signal. Les observations du titre lui-même sont exclues.

À 0,08 %, C gagne 8 973 $ de plus que B sur le parcours complet. Sur quinze départs en liquidités de quarante séances, C bat B sept fois à chaque tarif. L’écart médian C moins B est de −1 058 $ à 0,08 % et de −1 156 $ à 0,18 %. Les fenêtres se chevauchent et le parcours complet inclut aussi le début d’année. Ces observations ne suffisent pas pour conclure à un avantage régulier.

D tient aussi compte de la taille des gains et des pertes. Un titre qui gagne rarement peut passer devant un titre plus souvent gagnant si ses gains compensent suffisamment ses pertes. Les montants sont estimés sur les autres titres de score et de volatilité comparables. Le calcul utilise les rendements nets du scénario à 0,08 % pour les deux tarifs, afin de garder la même présélection.

## Changer de règle en cours de route

Les deux expériences commencent le 18 juin et couvrent 84 séances. Dans la première, chaque variante reçoit le compte A du 17 juin au soir, avec ses positions et son historique de pilotage. Dans la seconde, elle repart de 100 000 $ en espèces avec un pilote réinitialisé. Les estimations déjà disponibles restent utilisables. Tous les comptes perdent de l’argent dans ces deux expériences.

| Règle | Reprise de 110 231 $ à 0,08 % | Départ en espèces à 0,08 % | Reprise de 107 316 $ à 0,18 % | Départ en espèces à 0,18 % | Victoires sur A en 40 séances à 0,08 % puis 0,18 % |
|---|---:|---:|---:|---:|---:|
| A | 97 926 $ | 82 462 $ | 93 475 $ | 81 574 $ | — |
| B | **99 291 $** | 85 091 $ | **94 416 $** | 83 517 $ | 6/15 et 6/15 |
| C | 98 162 $ | 88 736 $ | 92 924 $ | 86 867 $ | 4/15 et 3/15 |
| D | 94 313 $ | **99 404 $** | 89 985 $ | **97 686 $** | 8/15 et 8/15 |
| E | 94 313 $ | 94 317 $ | 89 985 $ | 92 565 $ | 8/15 et 8/15 |
| F | 85 436 $ | 92 602 $ | 81 443 $ | 90 632 $ | 8/15 et 8/15 |

En laissant à chaque règle son propre portefeuille constitué depuis janvier, C progresse de 0,63 % du 18 juin au 16 octobre à 0,08 %. A perd 11,16 %, B 12,94 %, D 1,63 %, E 2,15 % et F 10,88 %. Les capitaux et les positions de départ diffèrent alors. Cette mesure décrit la poursuite d’une stratégie, tandis que la reprise commune mesure l’effet d’un changement de règle.

## Qu’a protégé E ?

E réserve chaque soir deux candidatures de A aux titres dont les pairs ont le plus souvent atteint +20 % net. Sur 396 candidatures protégées, 17 seulement sont absentes de D. Sur le parcours complet à 0,08 %, une seule de ces 17 candidatures déclenche un achat, ZS le 10 juin, pour un gain réalisé de 387 $. Le solde de E reste inférieur de 4 297 $ à celui de D. Les changements de liste modifient aussi le classement du pilote et les places disponibles par la suite. Lors de la reprise du compte A en juin, les ordres simulés de D et E sont identiques aux deux tarifs.

Parmi les dix meilleurs signaux théoriques d’E78, A, B et C en retiennent dix, D et E huit, F neuf. Seul A achète à l’ouverture exacte de l’un de ces signaux, SANM le 7 avril, pour +2 848 $ réalisés à 0,08 %. B, C et E détenaient déjà le titre dans un cas chacun. Ces dix signaux peuvent se chevaucher. Ils ne représentent pas dix gains accessibles simultanément. Sur les 55 achats bénéficiaires clôturés de A, C en reproduit 26 à la même date, D en reproduit 20 et E 21.

En bloquant les entrées de SANM, TER et VSEC, les trois plus grands contributeurs réalisés de A à 0,08 %, A termine à 84 009 $, B à 100 163 $, C à 96 793 $, D à 102 277 $, E à 109 744 $ et F à 128 648 $. Les pilotes restent inchangés et les achats bloqués ne sont pas remplacés. Les titres ont été identifiés après coup pour tester la dépendance du résultat.

## Décision et contrôles

Le [bilan des critères](summary.csv) exige de battre A aux deux tarifs sur le parcours complet, les deux départs de juin et le test de retrait, avec au moins huit victoires sur quinze fenêtres et au plus un point de recul supplémentaire sur chacun des trois parcours principaux.

- B échoue sur les fenêtres courtes.
- C échoue sur les fenêtres courtes et perd 551 $ face à A lors de la reprise au tarif élevé.
- D et E atteignent huit victoires mais échouent à la reprise aux deux tarifs. À 0,08 %, leur recul sur cette reprise atteint 16,82 % contre 15,05 % pour A.
- F sert de comparaison sur le même groupe élargi. Son avance depuis janvier disparaît si on lui confie le compte de A en juin.

Les 228 simulations utilisent le moteur E62, les cours à cinq minutes, les actions entières, les frais, les stops et les dividendes. Les signaux précèdent l’ouverture d’exécution. Les témoins A et F reproduisent les soldes archivés aux deux tarifs et les valeurs quotidiennes à 0,08 %. Deux exécutions ont produit les mêmes 33 fichiers de calcul. Le contrôle indépendant recalcule les estimations des 3 560 candidatures admissibles à partir des résultats disponibles à chaque date.

Depuis la racine du projet avec l’environnement Python du projet et les archives locales E62 et E78, exécuter dans cet ordre les modules suivants.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e79_selection
.\.venv\Scripts\python.exe -m scripts.research.us_e79_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e79_review
.\.venv\Scripts\python.exe -m pytest -q tests/test_us_e79_esperance.py
```

- [Estimations](estimates.csv), [listes](selections.csv), [scores du pilote](scores.csv), [propositions](plans.csv) et [passage aux achats](turnover.csv).
- [Comptes](accounts.csv), [comparaisons](comparisons.csv), [valeurs quotidiennes](daily.csv) et [ordres simulés](orders.csv).
- [Dix signaux](large_signals.csv), [candidatures ajoutées par E](protected_changes.csv), [achats gagnants](winners.csv), [contributions réalisées](contributions.csv) et [empreintes des fichiers](manifest.json).
