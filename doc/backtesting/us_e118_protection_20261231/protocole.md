# E118 · Protocole avant calcul

La protection d’E116-A vient-elle du choix des dates où elle réduit les achats ? La règle d’[E116](../us_e116_correlation_b5_20261231/README.md) reste inchangée. Aucun nouveau seuil de trading. Rejeu principal du 4 janvier 2021 au 30 décembre 2026, 5 000 $ par compte, frais de 0,08 % par côté. Même pilote B5, mêmes cours et mêmes règles d’exécution, protections et liquidités propres à chaque compte.

## A · Même fréquence de réduction

Reprendre les trois comparaisons d’[E117](../us_e117_hasard_20261231/README.md), graine 118, 999 comptes par groupe. Conserver par année d’entrée et nombre de propositions du jour les 406 journées à demi-budget, soit 602 propositions sur 1 305. Déplacer les réductions par journée entière.

1. Tirage parmi tous les jours de propositions.
2. **Test principal** sur les 798 jours disposant d’une trajectoire calculable. Les 58 autres journées restent à plein budget.
3. Rotation circulaire des réductions au sein de chaque groupe de jours mesurables, pour conserver une partie des séquences.

La mesure principale est la baisse maximale du capital de clôture depuis un sommet, capital initial compris. Retenir une protection historique marquée si (1 + nombre de tirages du deuxième groupe avec une baisse aussi faible ou plus faible) / 1 000 ne dépasse pas 5 %. Publier séparément le solde, l’exposition moyenne, la fréquence d’un solde au moins équivalent et celle des deux critères réunis. Comparer aussi au témoin E74-B5 et au budget constant de 78 % choisi dans E116 pour sa proximité d’exposition. Les fréquences annuelles sont connues après coup. Les tirages sont des diagnostics historiques.

## B · Replis du marché américain

Détecter tous les épisodes non chevauchants de baisse d’au moins 5 % de la clôture du SPY, du début du rejeu à la dernière sélection du 16 octobre 2026. Partir du dernier sommet, relever le point bas avant le retour au sommet ou la fin de la fenêtre. Inclure les épisodes inachevés en les signalant. Comparer sur chaque intervalle sommet–creux le rendement et la baisse maximale interne des comptes à ceux des tirages du test principal. Les dates sont connues après coup et n’entrent jamais dans les ordres. Un épisode prolongé peut englober plusieurs vagues.

## C · Dépendance aux années

Retirer successivement les rendements quotidiens d’une année et recomposer les cinq autres dans l’ordre depuis 5 000 $. Recalculer les baisses maximales, les soldes et les rangs de protection. Cette opération conserve les effets hérités des comptes. En complément, rejouer six comptes continus, chacun sans les réductions d’une seule année. Les cours et les autres dates de réduction sont conservés, les exécutions sont recalculées.

Aucune modification de la validation prospective, des portefeuilles virtuels ou des ordres.
