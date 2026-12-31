# E106 · Quand réinvestir après une vente anticipée ?

**Sur les 178 séances étudiées, la faculté de remplacer rapidement les positions vendues explique l’avance d’E105-B.** Avec le même stop relevé et en réservant la place et les liquidités, E106-C finit 2 735,06 $ derrière le témoin. En autorisant leur réutilisation, E105-B termine 16 496,98 $ devant C. L’écart médian entre B et C reste nul sur 139 départs de quarante séances. Aucune des deux règles de réinvestissement ne satisfait tous les [critères fixés avant simulation](protocole.md).

![Soldes des trois comptes à 0,08 % par côté et comparaison sur quarante séances](e106.png)

## Trois comptes de 100 000 $ du 3 février au 16 octobre 2026

Les trois comptes partent avec les mêmes demandes classées et cinq places. A garde le stop à −5 %. Pour B et C, si la cinquième clôture est supérieure au prix d’achat, le stop remonte à −2,5 % à partir de la séance suivante. Dans tous les cas, les positions restantes sont vendues à l’ouverture après dix séances complètes. Un saut de prix peut entraîner une perte supérieure au seuil.

B peut utiliser une place dès qu’elle est disponible et qu’un achat proposé est admissible. Pour C, après la vente au stop relevé, le moteur continue de suivre les cours du titre au stop initial. Il réserve la place et le montant net jusqu’à la sortie fictive de cette même position. Ce suivi n’ajoute ni exposition ni dividendes. Si la sortie fictive intervient en séance, la place est disponible à l’ouverture suivante. Une sortie fictive dès l’ouverture permet de remplacer la position à cette ouverture. Le moteur ne consulte aucune barre future pour décider des achats.

| Compte | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| A · E98-B, stop initial | 119 291,60 $ | −12,43 % | 114 071,42 $ | −12,42 % |
| B · E105-B, réinvestissement possible | **133 053,52 $** | **−10,87 %** | **131 896,32 $** | **−10,89 %** |
| C · E106-C, attente | 116 556,54 $ | −11,75 % | 112 600,27 $ | −11,71 % |

Les frais s’appliquent à chaque achat et à chaque vente. Les soldes incluent les positions encore ouvertes. Le recul maximal tient compte des variations en séance.

## Ce que change réellement la règle

| Comparaison sur 178 séances | Frais de 0,08 % | Frais de 0,18 % |
|---|---:|---:|
| C − A · Stop relevé avec place réservée | −2 735,06 $ | −1 471,15 $ |
| B − C · Réutilisation des places et de l’argent | +16 496,98 $ | +19 296,06 $ |
| B − A · Écart total | **+13 761,92 $** | **+17 824,91 $** |

A et C ont acheté exactement les mêmes titres aux mêmes dates sur chacun des 278 couples départ et tarif. À 0,08 % sur le parcours principal, ils effectuent chacun 142 achats. Les quantités diffèrent sur 115 achats, car les soldes et les protections du portefeuille évoluent après les ventes. L’écart C − A inclut ces conséquences. B réalise 147 achats, dont 109 communs avec A à la même date. Les écarts ne constituent donc pas une estimation du gain moyen d’un stop individuel.

Sur le parcours principal à 0,08 %, C vend 26 positions sur stop relevé. Parmi elles, 18 bloquent au moins une ouverture. En tout, une ou deux places sont indisponibles pendant 29 ouvertures, soit 33 places cumulées. L’exposition moyenne est de 62,92 % pour C, de 65,39 % pour A et de 65,70 % pour B.

**Exemple de GWRE.** Les trois comptes achètent 117 actions le 4 février. B et C vendent le 12 février avec une perte de 399,27 $ chacun. A vend le 17 février avec une perte de 773,37 $. C réserve 14 613,30 $ pendant les ouvertures des 13 et 17 février, jusqu’au franchissement du seuil initial en séance le 17. B peut acheter HRB le 13 février. Cet achat rapporte 550,28 $ et les décisions ultérieures divergent. Dans [le test de sensibilité E105](../us_e105_protection_20261230/README.md), conserver le stop initial sur ce seul achat de GWRE suffisait pour inverser le classement B contre A au premier tarif.

## Est-ce reproductible à différentes dates ?

Chaque fenêtre redémarre avec 100 000 $ et aucune position. Une victoire compare les soldes finaux, même lorsque les deux comptes perdent de l’argent.

| B contre C | Victoires B | Égalités | Victoires C | Écart médian B − C | Écart moyen |
|---|---:|---:|---:|---:|---:|
| 10 séances à 0,08 % | 28 | 88 | 23 | 0 $ | +50,70 $ |
| 20 séances à 0,08 % | 42 | 62 | 35 | 0 $ | +265,06 $ |
| 40 séances à 0,08 % | 64 | 23 | 52 | 0 $ | +412,24 $ |
| 40 séances à 0,18 % | 69 | 25 | 45 | 0 $ | +572,64 $ |

Le seuil fixé était de 70 victoires avec une médiane strictement positive aux deux tarifs. À quarante séances, B réduit le recul maximal face à C dans 40 cas et l’aggrave dans 49 au premier tarif. Face au témoin A, B gagne 82 comparaisons et C en gagne 75. Seule B satisfait les critères d’E105 face à A.

Les fenêtres glissantes se chevauchent. Sur les quatre fenêtres disjointes, B devance C quatre fois à chaque tarif. Le départ du 18 juin donne 2 713,02 $ d’avance à B sur 84 séances au premier tarif. Celui du 29 juin donne 1 105,94 $ d’avance à C sur 78 séances au même tarif. Les archives ont déjà servi aux expériences précédentes. Seules de nouvelles dates permettront de tester la stabilité de l’avantage observé.

## Suivi et suite envisagée

E98-B et E105-B sont activés en virtuel à l’étape 10 du batch, sur les mêmes cinq pilotes. Leurs journaux commencent ensemble sur la sélection du 29 décembre 2026, avec 100 000 $ chacun. Les vingt séances de préparation communes sont exclues de la comparaison prospective. Les courbes historiques de la page Backtest restent séparées du suivi quotidien. E106-C reste une expérience hors ligne. Aucun ordre Alpaca.

Une piste pour E107 serait de comparer le remplacement habituel avec un remplacement conditionné au soutien de trois ou quatre des cinq pilotes. L’exigence ne concernerait que la place libérée en avance et prendrait fin à la sortie fictive. Prévoir un contrôle de dépendance aux meilleurs achats et une validation sur de nouvelles dates.

## Contrôles et reproduction

- 834 comptes et 28 752 achats simulés. Les deux témoins reproduisent les 23 120 observations quotidiennes d’E105, leurs plans, ordres, révisions et soldes.
- 1 046 ventes sur stop relevé de C confrontées au stop initial sur les barres de cinq minutes. Contrôles des dates, prix, places et montants réservés à chaque ouverture.
- Sur les données archivées des pilotes, le calcul virtuel retrouve les votes, le classement et les poids des 37 524 propositions ainsi que les 5 162 contrôles de cinquième clôture. Ce test vérifie les règles sur les archives. Le suivi à venir dépend des données quotidiennes disponibles.
- 243 tests ciblés réussis. Sous Windows, un chemin temporaire court et la désactivation du journal des clés SSL pour le processus de test ont permis d’exécuter les tests de sauvegarde. Joblib a utilisé les cœurs logiques après un avertissement.

[Comptes](accounts.csv) · [Soldes](daily.csv) · [Comparaisons](paired.csv) · [Fenêtres disjointes](disjoint.csv) · [Décomposition](effects.csv) · [Critères face à A](decision.csv) · [Critères B contre C](preference.csv)

[Achats](entries.csv) · [Positions](lots.csv) · [Ordres](orders.csv) · [Sorties fictives](shadow.csv) · [Réservations](locks.csv) · [Capacité aux ouvertures](ledger.csv) · [Empreintes de contrôle](manifest.json)

Depuis la racine du projet, avec l’environnement existant et les archives locales, exécuter dans cet ordre.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e106_replay
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e106_review
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e106_virtual_check
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e106_chart
.\.venv\Scripts\python.exe -X utf8 -m pytest --no-cov -o addopts= -q tests/test_us_e106_reinvestissement.py tests/test_us_e83_virtual.py
```
