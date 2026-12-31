# E117 · Protocole avant calcul

Question issue d’[E116](../us_e116_correlation_b5_20261231/README.md) : la trajectoire de corrélation choisit-elle utilement les 186 jours où E116-C divise le budget par deux sur 856 jours de propositions ?

## A · Rejouer les décisions à fréquence identique

Reprendre uniquement le scénario principal, du 4 janvier 2021 au 30 décembre 2026, 5 000 $ et 0,08 % de frais par côté. Conserver le pilote B5 commun, les actions entières, les protections propres à chaque compte et le calendrier des données E116. Ne changer aucun seuil. Rapprocher quotidiennement le témoin et C avec les archives.

Graine 117, 999 comptes par groupe. Déplacer la réduction de moitié par journée entière, à année d’ouverture et nombre de propositions identiques. Chaque compte réduit donc 274 propositions, sans imposer le nombre d’achats finalement exécutés.

1. Toutes les journées de propositions sont éligibles.
2. **Comparaison principale**. Seules les journées où C disposait d’une trajectoire sont éligibles. Les 406 autres journées restent à plein budget.
3. Même restriction, avec une rotation circulaire aléatoire de la suite des réductions dans chaque groupe chronologique pour préserver en partie les séries de décisions.

Comparer le solde de C à la médiane et aux centiles 5 et 95. Calculer (1 + nombre de soldes au moins égaux) / 1 000. Retenir un avantage historique marqué du calendrier si cette proportion ne dépasse pas 5 % pour le deuxième groupe. Signaler séparément la baisse maximale depuis un sommet de clôture et la part investie moyenne. Examiner aussi la proportion de comptes qui font au moins aussi bien sur les deux critères. Les permutations utilisent les jours mesurables du compte C figé et connaissent les fréquences annuelles après coup. Ce sont des comparaisons rétrospectives, dépendantes de la trajectoire de C et des recherches antérieures.

## B · Décomposer les gains

Classer les achats de C et d’E74-B5 selon la décision de C à la veille de leur entrée. Distinguer trajectoire absente, disponible à plein budget et disponible à demi-budget. Publier effectifs, résultats nets, rendement rapporté au cumul des achats et détail annuel. Rapprocher les gains des soldes. Ne pas attribuer automatiquement ces écarts au signal, le capital et les positions divergent.

## C · Retirer une année à la fois

Recomposer les rendements réalisés en omettant chaque année à tour de rôle pour C, E74-B5 et les calendriers aléatoires. Ce calcul garde les effets des années précédentes. En complément, refaire six simulations continues en neutralisant pendant une année les réductions de C, avec les dates de décision d’origine figées et les exécutions recalculées. Tester la dépendance à une année sans éliminer de cours ni réentraîner de modèle.

Aucune modification de la validation prospective, des comptes virtuels ou des ordres.
