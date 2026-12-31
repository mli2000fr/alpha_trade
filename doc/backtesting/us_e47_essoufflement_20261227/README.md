# E47 — Faut-il augmenter les achats quand la baisse du SPY ralentit ?

**27 décembre 2026 · Ne pas activer E47.** Le signal ne change aucun des 42 achats proposés pendant les 60 séances du rebond de 2025. En outre, un changement de symbole gonfle le résultat historique. Une fois le double achat écarté, E47 termine à 394 780 $ contre 391 271 $ pour E44 et 422 629 $ pour E43 à frais habituels. Les montants sont arrondis après calcul des écarts.

## Une anomalie importante pour les expériences précédentes

Le 8 avril 2026, le pilote achète **AGNT et EXPI** au même cours de 6,03 $. Leurs poids cibles de 18,55 % et 17,22 % représentent ensemble **35,77 %** du portefeuille. Les historiques locaux ont des identifiants distincts, 1090 et 10246. Les clôtures et volumes sont identiques pendant les onze séances du 8 au 22 avril.

Le [formulaire 8-K d’eXp World Holdings](https://www.sec.gov/Archives/edgar/data/1495932/000110465926056879/expi-20260507x8k.htm) confirme le changement de symbole d’EXPI vers AGNT. Le [communiqué déposé à la SEC](https://www.sec.gov/Archives/edgar/data/1495932/000110465926056879/expi-20260507xex99d1.htm) précise sa prise d’effet à l’ouverture du **8 mai 2026**. En avril, les deux lignes représentent donc le même titre sous deux noms.

E47 et E44 appliquent exactement les mêmes coefficients à ces deux achats. En revanche, leurs trajectoires précédentes diffèrent. Le 13 avril, la protection du compte E44 réduit les deux positions de moitié. E47 conserve les deux intégralement jusqu’à la sortie le 22 avril. L’écart réalisé sur ces deux lots atteint **8 085 $**. L’effet final de la suppression d’une ligne inclut aussi les opérations suivantes.

![Sensibilité du gain au changement de symbole et couverture des grands gagnants](e47.png)

### Contrôles supplémentaires après découverte du doublon

Chaque ligne est une simulation autonome. Les budgets supprimés restent en liquidités. La première ligne reproduit les archives, les trois suivantes mesurent la sensibilité de la conclusion.

| Traitement à 0,08 % par côté | E44 | E47 | Écart E47 − E44 | E42 | E43 |
|---|---:|---:|---:|---:|---:|
| Historique initial | 389 821 $ | 401 572 $ | +11 750 $ | 422 200 $ | 429 994 $ |
| Conserver uniquement EXPI le 8 avril | 391 271 $ | 394 780 $ | +3 509 $ | 416 569 $ | 422 629 $ |
| Écarter AGNT avant le 8 mai, y compris le 26 mars | 392 575 $ | 397 371 $ | +4 796 $ | 418 344 $ | 424 302 $ |
| Écarter les deux achats du 8 avril | 386 127 $ | 389 691 $ | +3 564 $ | 409 972 $ | 417 001 $ |

À 0,18 %, les écarts respectifs sont +3 169 $, +3 974 $, +2 016 $ et +1 364 $. Les 16 stratégies ont été rejouées dans les quatre scénarios. Ils utilisent les candidats et scores déjà produits. Ils ne corrigent ni les données sources, ni la composition de l’univers, ni l’entraînement. L’effet d’une reconstruction complète reste inconnu. La vérification des achats au même prix le même jour ne permet pas d’exclure d’autres changements de symbole.

## Règle fixée avant les résultats

En marché très dégradé selon E44, quand le SPY baisse sur trois séances, comparer ces trois séances aux trois précédentes. Si le SPY passe de −6 % à −2 %, la baisse ralentit. Si la dernière journée reste négative, récupérer la moitié de la différence entre les budgets E44 et E43. Pour un budget réduit de 1 000 $ à 750 $, cela donne **875 $**. Si la dernière séance est stable ou positive, revenir à 1 000 $. Sans ralentissement, garder 750 $. Les montants ne concernent que les prochains achats.

Les rendements sont calculés à la clôture pour l’ouverture suivante. La règle ne modifie ni les titres retenus ni les sorties. La sélection des 807 propositions provient d’E46. Le [protocole](protocole.md) reprend les seuils de décision antérieurs. Les périodes ont déjà été étudiées et ne constituent pas une validation sur des données inédites.

## Rejeu prévu au protocole, avant correction du doublon

Le pilote B29 part de 100 000 $ en 2021. Au 3 janvier 2023 chaque stratégie hérite de ses positions et de 124 249 $ au tarif habituel, ou 111 147 $ au tarif élevé. Sur 939 séances jusqu’au 1ᵉʳ octobre 2026, chaque scénario initial réalise 656 achats sur 657 propositions. Les huit références historiques ont été reproduites. Les frais sont prélevés à l’achat et à la vente.

| Stratégie | Capital à 0,08 % | Recul maximal en séance | Capital à 0,18 % | Recul maximal en séance |
|---|---:|---:|---:|---:|
| B29 | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| E42 | 422 200 $ | −20,57 % | 314 437 $ | −22,14 % |
| E43 | 429 994 $ | −20,63 % | 307 848 $ | −22,77 % |
| E43 si favorable, sinon E42 | 423 070 $ | −20,45 % | 302 135 $ | −22,56 % |
| E44 | 389 821 $ | −18,98 % | 284 127 $ | −22,24 % |
| E45 | 388 034 $ | −18,78 % | 283 366 $ | −22,03 % |
| E46 | 393 921 $ | −18,86 % | 287 943 $ | −22,09 % |
| **E47** | **401 572 $** | **−19,22 %** | **287 296 $** | **−22,49 %** |

### Qui a bénéficié du relèvement ?

Sur les 117 propositions en marché très dégradé, 96 arrivent après une baisse du SPY. Les données suivantes portent sur ces 96 propositions à 0,08 %. Un grand gain représente au moins 15 % du montant initial après frais sur un lot E44 clôturé.

| Situation | Dates | Propositions | Clôturées | Pertes | Grands gains | Effet réalisé E47 − E44 |
|---|---:|---:|---:|---:|---:|---:|
| Pas de ralentissement | 40 | 74 | 72 | 40 | 15 | +89 $ |
| Ralentissement, dernière séance négative | 11 | 20 | 18 | 9 | 1 | +2 585 $ |
| Ralentissement, dernière séance stable ou positive | 2 | 2 | 2 | 1 | 0 | −245 $ |

Un achat manque et trois positions restent ouvertes, dont deux renforcées. Les 20 renforcements soldés apportent 5 541 $ de gains supplémentaires et 3 201 $ de pertes supplémentaires, soit **+2 340 $**. Seul AU est renforcé parmi les seize grands gagnants. E47 conserve 89,85 % des gains en dollars des grands gagnants de B29, sous le seuil de 95 %. Le capital disponible, les ajustements de protection et les quantités évoluent ensuite séparément. Sur le compte entier, les gains cumulés des opérations clôturées augmentent de 26 141 $ et les pertes de 14 094 $. La valorisation finale inclut les positions ouvertes.

### Baisse et reprise de 2025

| Fenêtre à frais habituels | E44 | E47 | E42 | E43 |
|---|---:|---:|---:|---:|
| 27 novembre 2024 au 4 avril 2025 | −17,27 % | −17,51 % | −17,67 % | −18,47 % |
| 20 séances après le creux | +13,19 % | +13,19 % | +16,58 % | +16,88 % |
| 60 séances après le creux | +31,71 % | +31,71 % | +35,27 % | +35,58 % |
| Cycle complet au 2 juillet 2025 | +8,86 % | +8,55 % | +11,36 % | +10,53 % |

Ces fenêtres précèdent le doublon d’avril 2026. Chacune démarre avec les mêmes positions B29. Le cycle complet conserve les positions au creux. Sur les 42 propositions de la reprise à 60 séances, neuf sont admissibles et aucune ne montre le ralentissement exigé. Le 8 avril 2025, la chute sur trois séances passe de −4,06 % à −7,49 %. CRNX et VET gagnent ensuite 29,33 % et 24,48 %, tout en restant au budget réduit. Le résultat futur de ces titres ne pouvait pas être connu le jour de la décision.

### Contrôles descriptifs dans la même zone de baisse

| Variante | Propositions relevées | Capital à 0,08 % | Capital à 0,18 % |
|---|---:|---:|---:|
| Moitié de l’écart systématiquement | 96 | 412 504 $ | 300 110 $ |
| Tout l’écart systématiquement | 96 | 432 074 $ | 311 809 $ |
| Moitié dès le ralentissement | 22 | 401 214 $ | 287 220 $ |
| Tout dès le ralentissement | 22 | 403 763 $ | 293 850 $ |
| Tout si stabilisation | 2 | 390 331 $ | 284 193 $ |
| Tout sur dernière séance stable ou positive | 14 | 393 595 $ | 280 654 $ |
| Blocs de deux séances | 24 | 399 201 $ | 285 062 $ |
| Blocs de cinq séances | 7 | 390 960 $ | 283 041 $ |

Le retour intégral systématique accroît le recul maximal à 20,85 % et la baisse ciblée à 18,68 % à frais usuels. Les variantes sont descriptives. Aucun nouveau seuil n’a été sélectionné.

### Régularité et limites

- E47 bat E44 sur 8 des 15 fenêtres de quatre trimestres, mais la bascule simple sur seulement 2. Ces fenêtres se chevauchent. Sur l’extension d’avril à décembre 2022, E47 rapporte 20,83 % contre 22,44 % pour E44.
- En retirant le relèvement du 18 mars 2026, le capital passe de 401 572 $ à 391 088 $. Les 13 retraits individuels laissent E47 au-dessus d’E44. Sur les 99 permutations des dates, 32 atteignent ou dépassent E47 à chaque tarif.
- Sur 10 000 rééchantillonnages appariés par blocs de 20 séances, les valeurs p ajustées par Holm à frais usuels sont 0,222 face à E44 et 0,904 face à la bascule, au-dessus du seuil de 0,05. Le risque à frais élevés dépasse celui d’E42. Les critères de reprise et de cycle échouent aux deux tarifs.

**Priorité proposée pour E48** — Vérifier l’identité des sociétés aux dates de décision, rapprocher les changements de symboles, repérer les historiques dupliqués avant la sélection et rejouer les témoins à univers corrigé. Les contrôles E47 ne prouvent pas qu’un doublon ait été acheté par le batch en production. Aucune modification du batch, des comptes ou des journaux virtuels.

## Reproduction hors ligne

Avec les archives locales existantes, depuis la racine du projet, lancer les modules dans cet ordre.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e47_essoufflement
.\.venv\Scripts\python.exe -m scripts.research.us_e47_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e47_identity
.\.venv\Scripts\python.exe -m scripts.research.us_e47_review
.\.venv\Scripts\python.exe -m pytest -o addopts= -q --no-cov tests/test_us_e47_essoufflement.py
```

[Signaux](signals.csv) · [Propositions](proposals.csv) · [Comptes](accounts.csv) · [Phases](phases.csv) · [Marchés très dégradés](severe.csv) · [Achats renforcés](trades.csv) · [Comparaison des symboles](duplicate_bars.csv) · [Opérations EXPI et AGNT](duplicate_orders.csv) · [Simulations complémentaires](identity.csv) · [Fenêtres](windows.csv) · [Stabilité](stability.csv) · [Tests](tests.csv) · [Contrôles](controls.csv) · [Sensibilité](sensitivity.csv) · [Empreintes et décision](manifest.json)
