# E10 — Surveiller la perte d’efficacité de B29

**Décision du 23 décembre 2026 — garder l’indicateur en recherche, sans réduction automatique des achats.** La règle a atténué la baisse du premier trimestre 2025 et préservé presque tout le rebond. À 0,08 % de frais par côté, elle finit cependant 1 675,21 USD derrière B29. À 0,18 %, elle réduit le recul maximal de 2,61 points et termine 64,19 USD derrière. Aucun des deux coûts ne satisfait les critères du [protocole](protocole.md).

## 1. L’épisode de début 2025

La dégradation commencée le 22 janvier est identifiable après coup selon la définition du protocole. E10 déclenche une nouvelle alerte le 6 février à la clôture, quand les résultats du 22 janvier arrivent à échéance. Le premier achat concerné peut avoir lieu le 7 février. L’alerte reste active jusqu’au signal du 21 mars inclus. Les cinq premières dates de signal de janvier sont également en alerte, dans la continuité de décembre 2024.

| Portefeuille | T1 2025 | T2 2025 |
|---|---:|---:|
| B29 avec protection mixte, frais de 0,08 % par côté | −9,72 % | +24,64 % |
| Avec E10, mêmes frais | **−8,75 %** | +24,54 % |
| B29 avec protection mixte, frais de 0,18 % par côté | −11,27 % | +22,57 % |
| Avec E10, mêmes frais | **−9,95 %** | **+24,81 %** |

![Évolution du portefeuille et coefficient appliqué aux achats](semestre_2025.png)

Les alertes concernent 36 des 60 dates de signal du T1 et aucune des 62 du T2. Même lorsque la taille des nouveaux achats redevient normale, les comptes conservent leurs historiques de positions, de liquidités et de protection mixte. Les écarts de performance peuvent persister. Les trimestres utilisent les dates de valorisation du portefeuille. [Détail trimestriel](returns_Q.csv).

## 2. Comment le détecteur fonctionne

Le pilote conserve ses choix B29, P2 brut + P4, cinq places et les protections du compte. À chaque clôture, le détecteur exploite les 20 dernières séances d’échéance. Tous les résultats sont décalés de onze séances, y compris les pertes sur stop précoce. Ainsi, le modèle ne reçoit pas les mauvaises nouvelles avant les bonnes.

Il compte les cinq signes suivants.

1. Les achats théoriques B29 perdent en moyenne de l’argent.
2. Ils font moins bien que les 179 candidats Oracle et qu’un panier de même taille choisi par la fréquence historique de réussite du titre.
3. Les probabilités de B29 sont moins exactes que cette fréquence, à la fois sur les candidats couverts et sur la sélection.
4. Les dix meilleurs scores rapportent moins que les dix plus faibles.
5. Les stops des deux premières séances sont au moins cinq points plus fréquents pour B29 que pour le groupe couvert.

Avec trois signes, l’achat conserve 85 % de sa cible. Avec quatre, 70 %. Avec cinq, 50 %. Sinon il conserve 100 %. Si une mesure manque sur plus de huit séances de la fenêtre, E10 s’abstient de réduire. La règle ne vend aucune ligne existante et n’inverse aucune position. La comparaison des rangs entre séances reste informative.

## 3. Fiabilité des alertes

Sur 1 190 dates de décision de janvier 2022 à septembre 2026, 21 ne disposent pas de toutes les mesures. Le détecteur émet 431 alertes, dont 299 à 85 %, 127 à 70 % et 5 à 50 %. Seules 204 coïncident avec de nouvelles propositions du pilote. À 8 pb, 309 achats sont réalisés avec un montant cible réduit.

- **Fausses alertes.** Sur 420 dates en alerte avec un panier B29 complet mesurable, 192 finissent en gain, soit 45,7 %. Les autres dates d’alerte sans résultat complet sont exclues de ce taux. Celui-ci décrit les signaux et non les transactions réelles du simulateur.
- **Délais.** Sur 21 épisodes complets de faiblesse d’au moins cinq dates, 17 ont au moins une alerte, dont cinq déjà en alerte au début. Quatre épisodes sont manqués. Pour les douze épisodes détectés sans alerte préalable, le délai médian est de huit séances. Les épisodes sont datés rétrospectivement par une moyenne glissante de gain négative et inférieure au groupe Oracle. Un épisode tronqué en début d’étude reste hors du calcul.
- **Pertes et gains.** En alerte, les stops précoces atteignent 25,49 % contre 21,96 % en temps normal. Le panier moyen gagne pourtant +0,471 % en alerte contre +0,551 % hors alerte. À poids égal par date en alerte, la réduction évite 0,401 point de perte et abandonne 0,476 point de hausse, bilan −0,074 point après arrondi. Sur les 833 gains nets d’au moins 15 % dans les paniers complets, 300 sont en alerte. Ils ne sont pas forcément manqués, leur cible est réduite.
- **Stabilité.** Les classements restent proches d’une séance à la suivante. La corrélation moyenne des rangs sur titres communs vaut 0,953 en alerte et 0,950 hors alerte. Le groupe de tête perd 0,401 point face au dernier groupe en alerte, contre un avantage de 0,074 point hors alerte.

[Indicateurs par période](monitor.csv) · [Épisodes et délais](episodes.csv) · [Journal quotidien de recherche](../../../artifacts/research/us_e10_suivi/20261223-v2/daily.csv)

## 4. Portefeuille continu

Départ à 4 000 USD en janvier 2021. E10 intervient du 4 janvier 2022 au 1er octobre 2026, sans remise à zéro. Les deux comptes de chaque paire partent alors de la même valeur, 3 859,61 USD à 8 pb ou 3 686,93 USD à 18 pb. Les quatre positions ouvertes en fin de parcours sont valorisées à la clôture.

| Frais par côté | Règle | Capital final | Gain depuis 2021 | Recul maximal intrajournalier en test | Exposition moyenne en test |
|---|---|---:|---:|---:|---:|
| 0,08 % | B29 | 15 160,96 $ | +279,02 % | −22,61 % | 70,85 % |
| 0,08 % | B29 + E10 | 13 485,75 $ | +237,14 % | −22,10 % | 65,61 % |
| 0,08 % | Réduction fixe | 14 079,74 $ | +251,99 % | −21,23 % | 65,70 % |
| 0,18 % | B29 | 10 803,00 $ | +170,08 % | −25,54 % | 70,26 % |
| 0,18 % | B29 + E10 | 10 738,81 $ | +168,47 % | −22,93 % | 65,15 % |
| 0,18 % | Réduction fixe | 10 264,54 $ | +156,61 % | −23,99 % | 65,23 % |

Le montant uniforme de 92,82 % est calculé après coup pour isoler l’intérêt de choisir les jours de réduction. Sur 100 décalages aléatoires de la même suite de coefficients, 69 dépassent ou égalent le rendement d’E10 à 8 pb et 27 à 18 pb. Aux deux coûts, les différences moyennes quotidiennes sont négatives face au témoin, −1,15 et −0,20 pb. Aucun avantage confirmé après correction de Holm avec des blocs de 10, 20 ou 40 séances. À 8 pb, 94 campagnes réalisées d’au moins 15 % contre 95 pour B29 et 457 stops dans les deux cas.

[208 simulations](portfolios.csv) · [Rendements annuels](returns_Y.csv) · [Contrôles par décalage](shifts.csv) · [Tests statistiques](bootstrap.csv) · [Courbes](../../../artifacts/research/us_e10_suivi/20261223-v2/equity.csv)

## 5. Probabilités, contrôles et limites

Le mélange adaptatif pondère le score B29 par le coefficient E10 et complète avec la fréquence historique du titre. Il est étudié séparément, sans reclassement des ordres. Sur la sélection, erreur quadratique de Brier de 0,29195 pour B29, 0,28676 pour le mélange adaptatif, 0,26263 pour le mélange fixe à parts égales et 0,24887 pour la fréquence seule. Plus le score est petit, meilleure est l’estimation de probabilité. Le mélange adaptatif ne dépasse pas le témoin simple. [Détail](brier.csv).

Les 254 546 résultats disponibles depuis 2021 ont été contrôlés avec les prix d’ouverture et les plus bas. Les séries continues E9 rétablissent 8 904 résultats manquants de fin d’année d’E3, dont 329 choix B29. Le calcul avec les anciennes lacunes change le statut d’alerte sur 32 dates et aboutit à 13 555,79 USD et 10 752,25 USD. La décision reste identique.

Les 1 443 valeurs quotidiennes de référence à chaque coût sont identiques à E1. Deux exécutions ont produit les mêmes ordres et courbes. La seconde reprend les mêmes règles après renommage de variables de prix. Vérification indépendante des 1 190 coefficients sur les seules dates échues. Les simulations utilisent des données rétrospectives déjà explorées. En cas de couverture intrajournalière insuffisante, le moteur réutilise des estimations journalières, soit 852 observations titre-séance sur 6 116 pour E10 à 8 pb. Les résultats ne préjugent pas des performances futures.

Pour reproduire depuis la racine avec les archives locales, lancer `& .\.venv\Scripts\python.exe -m scripts.research.us_e10_portfolio` puis `& .\.venv\Scripts\python.exe -m scripts.research.us_e10_chart`. L’indicateur reste dans les archives de recherche. Aucun appel fournisseur, ordre, changement de modèle, d’IHM, de suivi prospectif ou de tâche Windows.

[Détecteur](../../../scripts/research/us_e10_suivi.py) · [Simulateur](../../../scripts/research/us_e10_portfolio.py) · [Graphique](../../../scripts/research/us_e10_chart.py) · [Tests](../../../tests/test_us_e10_suivi.py) · [Manifeste](manifest.json)
