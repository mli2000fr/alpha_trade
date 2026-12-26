# E30 — Quand réduire la taille des achats LONG ?

**Décision du 26 décembre 2026 — ne pas activer E30.** Sur les comptes simulés de 100 000 $, E30 termine à 403 841 $ au tarif habituel. C’est 23 805 $ de plus que B29 et 40 549 $ de moins qu’E26. L’écart favorable avec B29 n’est pas statistiquement établi. Le suivi virtuel E28 reste inchangé.

![Évolution du capital et agrandissement de la baisse de fin 2024 à début 2025](e30.png)

## Ce que le test change

B29 fixe les achats. La variante à cinq indicateurs d’[E26](../us_e26_trimestres_20261226/README.md) réduit certains montants selon les comptes publiés des sociétés en correction. E30 ajoute une condition collective pour décider quand appliquer ces réductions. Les trois comptes prennent les mêmes propositions de départ et gèrent ensuite leurs propres liquidités, arrondis, protections et sorties.

Le [protocole](protocole.md) fixe six votes avant le calcul. Les deux premiers recherchent une tendance positive et une volatilité faible du SPY. Les quatre suivants mesurent des fragilités parmi les actions en hausse, les résultats des dernières sélections LONG, leurs scores et les secteurs. Une majorité stricte des horizons d’une famille doit remplir sa condition. Avec au moins quatre points, E30 applique E26. Sinon il conserve la taille B29. Cette hypothèse provient des observations d’[E27](../us_e27_robustesse_20261226/README.md).

Les décisions sont prises à la clôture pour l’ouverture suivante. Les **1 190 séances** de valorisation vont du 4 janvier 2022 au 1er octobre 2026. Le capital initial de 100 000 $ a déjà évolué pendant le parcours commun de 2021. À la clôture du 3 janvier 2022, les comptes valent tous 93 717,13 $ au tarif de 0,08 % et 89 112,10 $ à 0,18 %. Les tarifs s’appliquent à l’achat et à la vente. Les reculs maximaux ci-dessous commencent à cette clôture commune et incluent les variations intrajournalières du replay.

## Résultats des portefeuilles

| Règle | Propositions réduites sur 860 | Capital à 0,08 % | Recul maximal | Capital à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|---:|
| B29 | 0 | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| E26 cinq indicateurs | 97 | **444 389 $** | **−22,29 %** | **322 550 $** | **−24,29 %** |
| E30 trajectoires | 47 | 403 841 $ | −23,22 % | 288 286 $ | −25,12 % |
| Une seule séance | 35 | 393 927 $ | −23,82 % | 287 918 $ | −25,43 % |
| E30 sans le vote sectoriel | 34 | 399 478 $ | −23,35 % | 287 787 $ | −25,14 % |
| Tendance 200 et volatilité 20 seules | 74 | 431 493 $ | −22,95 % | 313 007 $ | −24,96 % |
| Règle inverse d’E30 | 50 | 422 172 $ | −22,41 % | 304 668 $ | −24,68 % |

Les trajectoires dépassent l’instantané de 9 914 $ au tarif habituel, mais de 368 $ seulement au tarif élevé. Les nombres de réductions diffèrent entre ces variantes. L’écart ne mesure donc pas le seul effet de la durée d’observation. Les contrôles simples et inversés dépassent E30 aux deux tarifs. [Résultats détaillés](portfolios.csv)

Les simulations de contrôle à 4 000 $ reproduisent chaque clôture de référence de B29 et d’E26 à 0,000001 $ près. Au tarif habituel, les capitaux finaux sont de 15 160,96 $ pour B29, 17 169,14 $ pour E26 et 15 880,20 $ pour E30.

## Ce qui se passe pendant la baisse

Les trois courbes atteignent un sommet local **le 27 novembre 2024** dans la fenêtre étudiée. B29 perd déjà 6,01 % entre le 26 novembre et la fin de l’année. Les variations ci-dessous sont calculées de clôture à clôture, au tarif de 0,08 %.

| Période | B29 | E26 | E30 |
|---|---:|---:|---:|
| 26 novembre au 31 décembre 2024 | −6,01 % | −6,76 % | −6,76 % |
| 31 décembre 2024 au 8 avril 2025 | −16,00 % | −13,93 % | −14,85 % |
| Ensemble de la baisse | −21,05 % | −19,75 % | −20,60 % |

Pendant cette période, E30 conserve trois des six réductions proposées par E26. **Exemple de RCL.** Le 3 avril 2025, seule la faible participation du marché déclenche un vote. E30 garde donc le montant normal. À l’ouverture du 4 avril, E30 achète 201 actions et E26 en achète 52. Le 7 avril, le titre ouvre sous le seuil de protection. La perte nette atteint 2 628,47 $ pour E30 et 680,00 $ pour E26. Les quantités dépendent aussi de la valeur de chaque portefeuille ce jour-là. [Détail des achats](reductions.csv)

## Les réductions écartées comptent

Sur l’ensemble de la période, E30 autorise E26 pendant 572 des 1 190 séances de signal. Parmi les 50 réductions écartées, 32 achats de B29 se soldent par une perte au tarif habituel. Parmi les 47 réductions retenues, 46 sont exécutées par B29 et 30 sont perdantes. La fréquence des pertes est proche. Leur **montant** fait la différence.

En appliquant proportionnellement les réductions aux résultats de chaque achat B29, les 50 réductions écartées auraient économisé environ 22 435 $ nets des gains sacrifiés, contre 6 456 $ pour les réductions retenues. Ce calcul illustratif ignore les arrondis, le réinvestissement et les changements de protection. Il ne faut pas l’ajouter au capital simulé.

| Année civile | B29 | E26 | E30 |
|---|---:|---:|---:|
| 2022 depuis la clôture du 3 janvier | +32,50 % | +35,33 % | +34,32 % |
| 2023 | +57,99 % | +61,44 % | +60,08 % |
| 2024 | +49,62 % | +54,41 % | +51,20 % |
| 2025 | +31,20 % | +38,42 % | +35,54 % |
| 2026 jusqu’au 1er octobre | −1,32 % | +1,54 % | −2,21 % |

Les capitaux restent investis d’une année à l’autre. [Périodes et reculs aux clôtures](periods.csv)

## Contrôles et limites

- Sur les 96 décalages circulaires du choix des 47 réductions, 72 atteignent ou dépassent E30 à 0,08 % et 82 à 0,18 %. Ces décalages conservent le nombre de réductions, mais leur force et les montants investis peuvent varier. Ce diagnostic ne constitue pas un test indépendant.
- Face à B29, E30 gagne en moyenne 0,47 point de base par séance au tarif habituel. Face à E26, il en perd 0,74. Sur les blocs de 20 séances, les probabilités unilatérales ajustées par Holm sont respectivement de 0,444 et 1,000. Aucune des quatre comparaisons principales ne passe le seuil de 5 % sur les blocs de 10, 20 ou 40 séances. Le critère de tolérance sur le recul est satisfait, ceux de capital et de significativité échouent. [Tests appariés](bootstrap.csv)
- Les onze ETF sectoriels donnent un vote complet à partir du 30 mars 2023, soit 879 séances. Le vote de performance LONG est disponible sur 1 156 séances et celui de dégradation des scores sur 1 147. La composition des sélections peut changer d’un jour à l’autre. Une baisse du score moyen ne traduit donc pas nécessairement une baisse des scores des mêmes entreprises.
- Les signaux reposent sur les archives communes aux expériences antérieures. Le protocole est figé avant ce replay, mais l’historique a inspiré la règle et ne fournit pas de validation indépendante. Les calculs incluent les replis sur données quotidiennes du moteur historique quand les cours intrajournaliers sont incomplets. E30 ne modifie ni le batch, ni E28, ni les ordres Alpaca.

## Reproduction hors ligne

[Votes et marges quotidiennes](signals.csv) · [Coefficients par proposition](decisions.csv) · [Contrôles et empreintes](manifest.json). Les courbes quotidiennes, transactions, décalages et empreintes des entrées sont dans `artifacts/research/us_e30_trajectoires/20261226-v1`.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e30_trajectoires
.\.venv\Scripts\python.exe -m scripts.research.us_e30_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e30_trajectoires.py
~~~
