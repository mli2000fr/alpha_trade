# E45 — Le signal de rebond arrive-t-il à temps ?

**27 décembre 2026 · E45 non retenue.** Aux frais habituels, E45 gagne 0,07 point par rapport à E44 pendant les 60 séances de rebond étudiées. Sur la période principale, elle termine 1 787 $ derrière E44 et 41 960 $ derrière E43. Le retour anticipé vers E43 n’a augmenté le montant d’aucun des 16 grands gagnants achetés en marché très dégradé.

![Variation du SPY sur trois séances et résultat des achats effectués en marché très dégradé](e45.png)

## Ce que montre le graphique

Chaque point correspond à un achat de la simulation E44 clôturé pendant la comparaison, parmi les achats proposés en marché très dégradé. À gauche, le SPY était en baisse sur trois séances au moment du signal. À droite, il était en hausse. Au-dessus du trait pointillé, la position a rapporté au moins 15 % net sur le montant investi.

- **92 achats** ont eu lieu après une variation du SPY négative ou nulle sur trois séances. Ce groupe comprend les 16 grands gagnants. Leur variation médiane du SPY au signal était de −1,68 %.
- **21 achats** suivaient une variation positive du SPY. E45 a augmenté le montant de 13 d’entre eux. Quatre étaient gagnants et neuf perdants. Aucun n’a atteint 15 % net.
- Ces effectifs portent sur 113 achats clôturés sur 116 exécutés dans ce régime. Ils décrivent cet historique. Ils ne démontrent pas qu’acheter davantage pendant une baisse serait rentable. Voir le [détail par achat](severe.csv).

## Règle testée

Le [protocole](protocole.md) fixe les règles avant le calcul des signaux. [E44](../us_e44_regime_20261227/README.md) adapte les achats au régime de marché et réduit encore de 25 % les montants d’E42 en marché très dégradé. E45 tente de revenir plus tôt aux tailles de 100 % ou 50 % d’[E43](../us_e43_deux_tailles_20261227/README.md). La règle concerne les nouveaux achats du pilote B29 à l’ouverture suivante. Aucun renforcement de position existante ni changement des sorties.

Le marché doit rester dégradé ou très dégradé et avoir été très dégradé au moins une fois sur les dix dernières séances. Le SPY doit monter sur trois séances. Deux des trois confirmations suivantes sont également requises.

1. Plus de la moitié des actions progressent en moyenne sur trois séances et la part au-dessus de leur moyenne à 20 séances augmente.
2. La volatilité du SPY à cinq séances baisse sur trois séances ou passe sous la volatilité à 20 séances.
3. La moyenne sur trois séances du score des dix meilleurs candidats LONG dépasse celle sur dix séances. Chaque jour, on prend les dix meilleurs scores disponibles parmi les candidats Oracle dont l’AUC atteint 0,5. La composition peut changer.

Sur **939 séances**, 210 remplissent la condition de régime et 51 déclenchent un retour vers E43. Parmi ces 51 journées, 28 n’ont aucune proposition d’achat, 12 ne changent aucun montant et 11 modifient effectivement le budget prévu. Sur les 31 propositions des jours de retour, 18 avaient déjà la même taille sous E43 et E44. Voir les [signaux](signals.csv) et les [807 propositions incluant 2022](proposals.csv).

## Résultat des portefeuilles

Les simulations partent de 100 000 $ en 2021 et suivent B29 jusqu’à la clôture du 3 janvier 2023. Les comptes ont alors les mêmes positions et 124 249 $ avec 0,08 % de frais par côté, ou 111 147 $ avec 0,18 %. La comparaison principale se termine le 1ᵉʳ octobre 2026. Les cinq courbes de référence correspondent à celles d’E44 à 0,000001 $ près.

| Stratégie | Capital à 0,08 % | Recul maximal en séance | Capital à 0,18 % | Recul maximal en séance |
|---|---:|---:|---:|---:|
| B29 | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| E42 | 422 200 $ | −20,57 % | 314 437 $ | −22,14 % |
| E43 | 429 994 $ | −20,63 % | 307 848 $ | −22,77 % |
| Bascule E43/E42 sans réduction supplémentaire | 423 070 $ | −20,45 % | 302 135 $ | −22,56 % |
| E44 | 389 821 $ | −18,98 % | 284 127 $ | −22,24 % |
| **E45** | **388 034 $** | **−18,78 %** | **283 366 $** | **−22,03 %** |

Aux frais habituels, E44 et E45 effectuent les mêmes 656 achats. Les 65 grands gagnants B29 sont conservés. Leur bénéfice cumulé est de 528 108 $ sous E45, soit 88,01 % de celui de B29. Le seuil demandé était de 95 %. Le recul maximal diminue de 0,20 point par rapport à E44.

À quantités E44 simplement multipliées par le rapport des tailles, l’effet des 13 modifications est estimé à −217 $. Dans les comptes autonomes, l’écart sur ces 13 positions clôturées atteint −263 $. Les variations de capital disponible, les arrondis et les protections se répercutent aussi sur les autres opérations. Le solde final baisse de 1 787 $. Voir les [13 opérations aux deux tarifs](trades.csv) et les [comptes](accounts.csv).

## Baisse puis rebond de 2025

Les trois premières lignes repartent des positions B29 à la première clôture de la période. La dernière simule l’enchaînement sans remettre les comptes à égalité en avril. Les bornes de la baisse sont connues et ne servent jamais au calcul du signal.

| Rendement à 0,08 % | B29 | E42 | E43 | E44 | E45 |
|---|---:|---:|---:|---:|---:|
| 27 novembre 2024 au 4 avril 2025 | −20,43 % | −17,67 % | −18,47 % | −17,27 % | −17,05 % |
| 20 séances après le 4 avril, jusqu’au 5 mai | +18,31 % | +16,58 % | +16,88 % | +13,19 % | +13,44 % |
| 60 séances après le 4 avril, jusqu’au 2 juillet | +37,02 % | +35,27 % | +35,58 % | +31,71 % | +31,77 % |
| Ensemble du 27 novembre au 2 juillet | +9,03 % | +11,36 % | +10,53 % | +8,86 % | +9,23 % |

Le 8 avril, au signal d’achat de CRNX, le SPY recule encore de 7,49 % sur trois séances. Le rendement du SPY repasse au-dessus de zéro le 9, après l’achat. Le premier signal E45 du rebond arrive le 15 avril, sans proposition ce jour-là. Le premier changement de taille concerne ADMA et XPO le 23 avril pour l’ouverture du 24. Ces deux seuls changements sur les 60 séances ajoutent 167 $ par rapport à E44. Les écarts sont calculés avant arrondi.

## Solidité du résultat

- **Autre départ.** En appliquant les règles dès avril 2022, E45 termine à 374 295 $ contre 377 469 $ pour E44 à frais habituels. À frais élevés, E45 devance E44 de 27 $.
- **Dates de départ.** Sur 15 fenêtres de quatre trimestres à positions initiales B29 communes, E45 devance E44 trois fois, la bascule simple une fois et E43 une fois aux frais habituels. Ces [fenêtres](windows.csv) se chevauchent. Voir les [fréquences de victoire](stability.csv).
- **Autres confirmations.** Avec le SPY seul, le solde atteint 384 850 $. Avec les trois confirmations obligatoires, 389 635 $. En exigeant participation et volatilité sans les scores LONG, 389 725 $. Avec les mesures du jour, 384 826 $. Ces contrôles descriptifs restent derrière E44.
- **Calendrier et concentration.** Sur 99 permutations des signaux entre journées admissibles de même année et même régime, 89 atteignent ou dépassent le capital final d’E45 à frais habituels. La médiane est de 399 601 $ avec 20 achats modifiés, contre 13 pour E45. Le nombre de journées signalées reste identique mais le nombre d’achats varie. Rétablir la règle E44 sur un seul des 13 titres à tour de rôle ne suffit jamais à dépasser E44 à ces frais. Voir les [contrôles](controls.csv) et leur [synthèse](sensitivity.csv).
- **Décision.** Huit des 17 critères sont remplis. Les [tests appariés](tests.csv) par blocs de 20 séances avec correction de Holm à 5 % ne confirment aucun avantage devant E44 ou la bascule simple. Le [verdict](manifest.json) reste exploratoire. Les mêmes dates ont déjà servi aux études précédentes et les données de séance manquantes sont remplacées par les cours quotidiens dans le simulateur.

## Suivi virtuel et suite

E43 mérite un suivi prospectif aux côtés d’E42 et B29, à capital initial identique de 100 000 $ et sur la seule période commune. Le classement entre E42 et E43 dépend des frais. Les nouvelles séances permettraient de comparer les pertes, les gains des grands gagnants et le recul maximal sans réajuster les règles. Aucun portefeuille n’a été ajouté ici.

Une piste pour E46 serait de tester la résistance relative du titre et de son secteur pendant une baisse du SPY. Il faudrait mesurer à la fois les grands gagnants récupérés et les pertes supplémentaires sur toutes les propositions admissibles. Le constat sur les 16 grands gagnants est rétrospectif.

## Reproduction locale

Les archives précédentes sont nécessaires. Les ordres, courbes et empreintes des entrées se trouvent dans `artifacts/research/us_e45_rebond/20261227-v1`. À la racine du projet, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e45_rebond
.\.venv\Scripts\python.exe -m scripts.research.us_e45_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e45_review
.\.venv\Scripts\python.exe -m pytest -o addopts= -q --no-cov --tb=short tests/test_us_e45_rebond.py tests/test_us_e44_regime.py tests/test_us_e43_deux_tailles.py tests/test_us_e42_risque.py tests/test_us_e41_tailles.py tests/test_us_e40_degradation.py tests/test_us_e39_sensitivity.py tests/test_us_e19_rotation.py tests/test_us_e8_collectif.py tests/test_us_e2_capacity.py tests/test_us_e1_b29.py
```

Aucune modification de la configuration du batch, de l’IHM, des tâches planifiées ou des ordres Alpaca.
