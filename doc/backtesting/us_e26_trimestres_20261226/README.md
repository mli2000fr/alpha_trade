# E26 — Faut-il moduler les achats selon trois trimestres de comptes ?

**Décision du 26 décembre 2026 — garder B29 dans le batch.** E26 prolonge la piste de réduction des montants d’[E25](../us_e25_fondamentaux_20261226/README.md). Le modèle principal gagne 179,41 $ de plus que B29 à 0,08 % de frais par côté sur la période simulée. L’écart est trop incertain pour justifier l’activation. Une variante secondaire, plus simple, mérite une évaluation sur des dates inédites.

![Comparaison des capitaux et des rendements annuels à portefeuille de départ identique](e26.png)

## Ce que change E26

Quand un titre clôture au moins 3 % sous sa meilleure clôture des cinq séances précédentes, le modèle évalue ses chances de rebond, de grand gain et de stop précoce. Il utilise trois trimestres successifs, comparés chacun au trimestre correspondant de l’année précédente. Il mesure notamment l’accélération des ventes, l’évolution de la marge opérationnelle et celle du flux de trésorerie d’exploitation rapporté aux ventes.

Chaque soir, le modèle classe les corrections documentées de l’univers Oracle avant la sélection LONG. Il conserve 25 % du montant prévu pour les 12,5 % les moins bien classés, 75 % pour la tranche suivante jusqu’à 25 %, puis la totalité. Pour un achat théorique de 400 $, cela donne 100 $, 300 $ ou 400 $ avant arrondi en actions entières. Si les comptes sont incomplets ou trop anciens, B29 garde la main. Le pilote reste identique et aucune somme libérée n’est redistribuée automatiquement.

## Comparaison des comptes du 4 janvier 2022 au 1er octobre 2026

Capital initial de 4 000 $ avant l’initialisation commune de 2021. Les frais indiqués s’appliquent à l’achat comme à la vente. Les reculs maximaux sont mesurés en cours de séance. La colonne des grands gains compte les positions clôturées avec au moins 15 % nets.

| Variante | Capital à 0,08 % | Recul maximal à 0,08 % | Grands gains à 0,08 % | Capital à 0,18 % |
|---|---:|---:|---:|---:|
| B29 | 15 160,96 $ | −22,61 % | 95 | 10 803,00 $ |
| E25, comptes seuls et taille divisée par deux | 15 154,50 $ | −21,44 % | 95 | 11 491,16 $ |
| Dernier trimestre avec trésorerie | 15 119,28 $ | −21,79 % | 92 | 11 387,41 $ |
| **E26 principal, trois trimestres avec trésorerie** | **15 340,36 $** | **−22,29 %** | **94** | **11 778,33 $** |
| Trois trimestres sans variables de trésorerie | 16 067,39 $ | −22,91 % | 95 | 12 154,81 $ |
| Cinq indicateurs E25 réentraînés sur la population E26 | 17 169,14 $ | −21,56 % | 95 | 12 910,17 $ |
| Réduction uniforme sur les corrections admissibles E26 | 13 872,95 $ | −21,68 % | 94 | 10 547,46 $ |
| Modulation selon le volume des vingt dernières séances | 13 462,45 $ | −24,24 % | 95 | 10 003,65 $ |

Au tarif habituel, les trois trimestres complets rapportent 221,08 $ de plus que le dernier seul. Retirer les variables de trésorerie améliore le capital de 727,02 $ par rapport à E26 principal, mais aggrave le recul maximal. Tous les modèles réentraînés utilisent le même échantillon, y compris ceux sans variables de trésorerie. La présence des flux reste donc un critère de sélection. Le volume est un indicateur approximatif de liquidité. Le simulateur applique des frais proportionnels sans modéliser les fourchettes de cotation réelles.

Avec le score E26, conserver une taille fixe de 25 %, 50 % ou 75 % pour tout le quart inférieur donne respectivement 14 298,98 $, 14 498,02 $ ou 14 725,94 $. L’exposition moyenne d’E26 est de 66,67 % contre 70,85 % pour B29 et 66,89 % pour la réduction uniforme appliquée à la population E26. [Les 32 portefeuilles](portfolios.csv)

## Pourquoi la variante simple ressort

Elle conserve les cinq entrées d’E25, croissance annuelle des ventes, marge opérationnelle, variation annuelle de cette marge, type et âge du rapport. Elle utilise la disponibilité de trois trimestres complets pour délimiter l’échantillon. Le modèle garde les données du dernier rapport, y compris les chiffres annuels pour un 10-K. **Son résultat ne prouve donc pas que la trajectoire sur trois trimestres prédit les rebonds.**

Quatre contrôles supplémentaires ont été décidés après lecture des premiers résultats. Le tableau montre l’effet de chaque modification dans un ordre donné. L’enchaînement dépend des achats, des arrondis et du capital réinvesti.

| Modification successive au tarif habituel | Capital final |
|---|---:|
| E25 figé avec réduction de moitié | 15 154,50 $ |
| Même classement et nouveau barème de tailles | 15 126,20 $ |
| Réductions limitées aux titres avec trois trimestres documentés, rangs inchangés | 16 144,95 $ |
| Nouveau classement des mêmes scores sur ces seuls titres | 16 428,67 $ |
| Réentraînement annuel des cinq indicateurs sur cette population | 17 169,14 $ |

Avec ce dernier modèle, remplacer le barème par une réduction de moitié donne 16 239,45 $. La restriction de population joue donc un rôle important. Elle peut aussi sélectionner des secteurs ou des profils particuliers.

À quantités B29 fixes, les 41 achats que la variante simple aurait ramenés à un quart du montant ont cumulé 1 491,03 $ de pertes nettes. Ils comptent 20 stops précoces et un seul grand gain. Les 48 achats les plus pénalisés par E26 principal cumulent 268,96 $ de pertes nettes et comprennent quatre grands gains. Les montants indiqués sont les résultats historiques des positions entières. [Détail par tranche](fixed.csv)

## Robustesse et période difficile

En repartant du même portefeuille B29 chaque janvier, la variante simple dépasse B29 à chacun des deux tarifs sur les cinq périodes annuelles étudiées, dont 2026 partielle. Au tarif habituel, son avantage annuel va de 1,20 à 5,54 points. E26 principal gagne deux comparaisons sur cinq au même tarif.

Avec les positions de B29 à la clôture du 27 novembre 2024, la baisse au 8 avril 2025 atteint 20,57 % pour B29, 19,30 % pour E26 principal et 18,77 % pour la variante simple. Au 30 juin 2025, depuis ce même départ, les rendements sont respectivement de +5,10 %, +7,21 % et +7,90 %. [Départs identiques](reset.csv) · [Comptes en continu](periods.csv)

- Le modèle principal touche 98 achats B29. Il satisfait les critères de capital, de recul maximal et de conservation des grands gains aux deux tarifs. Les six comparaisons de rendement journalier ne passent pas le seuil de 5 % après correction de Holm, pour des blocs de 10, 20 ou 40 séances. Les écarts de capital cumulé ne garantissent pas une amélioration du rendement journalier moyen. [Tests principaux](bootstrap.csv)
- Parmi 100 répartitions aléatoires des mêmes coefficients par trimestre civil, 8 atteignent au moins le capital d’E26 au tarif habituel et 2 au tarif élevé. Le protocole exigeait moins de 5 aux deux tarifs. Pour E25, les chiffres sont 1 et 1 avec cette nouvelle graine. Pour le contrôle ajouté sur la variante simple, ils sont 0 et 0. La permutation teste le choix des opérations au sein de chaque trimestre. Elle ne constitue pas un nouveau test sur des dates inédites. [Contrôles](controls.csv)
- Pour la variante simple, les probabilités unilatérales brutes face à B29 sont de 0,036 à 0,08 % de frais et 0,015 à 0,18 %. Après correction sur les 30 comparaisons exploratoires, elles remontent à 1,000 et 0,447. L’avantage reste à confirmer. [Tests exploratoires](exploratory.csv)
- Sur 3 210 corrections LONG évaluables et documentées, le classement des rebonds reste proche du hasard, avec une aire sous la courbe ROC de 0,491 pour E26 et 0,494 pour la variante simple. Le classement du risque de stop précoce atteint respectivement 0,539 et 0,558. [Prévisions](quality.csv)

## Données, limites et reproduction

Le cache SEC d’E25 donne 13 375 trimestres isolés, dont 11 610 terminent une série complète de trois trimestres pour 548 sociétés. Les cumuls de trésorerie sont soustraits sur des périodes fiscales correspondantes. Le quatrième trimestre est obtenu en retranchant les neuf premiers mois du rapport annuel. Des révisions entre rapports restent possibles. Le cache et la correspondance des symboles sont actuels. Les dates de dépôt public reconstituées ne prouvent pas la réception locale à l’époque. Aucune actualité ni collecte externe.

Sur 156 216 observations de test, 55 622 corrections sont classées. Sur les 858 achats B29, 364 sont admissibles contre 414 pour E25. Les 60 modèles mutualisés sont entraînés chaque janvier sur les résultats déjà échus à T+16. Les trajectoires financières doivent se terminer sur un dépôt strictement antérieur au signal et vieux d’au plus 130 jours. Les dates ont déjà été étudiées dans les expériences précédentes.

Les capitaux de B29 et de la variante E25 ont été reproduits chaque jour aux deux tarifs à moins de 0,000001 $. Les flux de 27 178 positions clôturées ont été rapprochés. Les scripts ne modifient aucune configuration du batch. Une validation future devrait figer la variante simple et mesurer ses décisions sur des données nouvelles avant tout changement opérationnel.

[Protocole](protocole.md) · [Entraînements](fits.csv) · [Critères et empreintes](manifest.json)

Depuis la racine du projet avec les archives E25 et le cache SEC inchangés. Résultats détaillés dans `artifacts/research/us_e26_trimestres/20261226-v1`.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e26_quarters
.\.venv\Scripts\python.exe -m scripts.research.us_e26_models
.\.venv\Scripts\python.exe -m scripts.research.us_e26_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e26_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e26_trimestres.py
~~~
