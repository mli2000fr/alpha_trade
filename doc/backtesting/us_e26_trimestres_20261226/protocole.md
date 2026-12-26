# E26 — Taille des achats et trajectoires des comptes trimestriels

Protocole avant apprentissage. Prolongement hors ligne d’[E25](../us_e25_fondamentaux_20261226/README.md). L’historique a déjà servi aux expériences antérieures. Aucun échantillon de confirmation inédit.

## Données

Conserver la correction, les dates, les contrôles de validité et les cibles d’E25. Au dernier dépôt identifié strictement avant le signal et vieux d’au plus 130 jours, exiger trois trimestres consécutifs documentés et leurs comparatifs à un an. Reprendre le cache SEC figé d’E25. Filtrer les ruptures d’identité, les dates ambiguës, les rubriques différentes et les trous. Isoler les flux de trésorerie d’exploitation du trimestre par différence des cumuls publiés à dates successives. Déduire le quatrième trimestre des comptes annuels et du cumul des neuf mois. Vérifier la concordance des trois premiers trimestres avec les ventes et le résultat opérationnel publiés séparément, tolérance de 0,1 % des ventes.

Chaque janvier de 2022 à 2026, réentraîner les modèles LightGBM mutualisés E25 avec les résultats connus avant janvier à T+16. Comparer à population identique les variables E25, le dernier trimestre seul avec trésorerie, les trois trimestres hors trésorerie, puis les trois trimestres complets. Pour chacun, âge du rapport, trimestre fiscal pour les modèles trimestriels, croissance annuelle des ventes, marge opérationnelle et variation sur un an. Ajouter selon le modèle le flux d’exploitation rapporté aux ventes et sa variation annuelle. Sur trois trimestres, calculer aussi la variation depuis le trimestre précédent de la croissance des ventes et des évolutions annuelles des marges disponibles.

## Décision et témoins

Même score qu’E25, probabilité de rebond plus probabilité de grand gain moins probabilité de stop précoce. Rang moyen croissant divisé par le nombre de candidats Oracle documentés en correction du jour, avant sélection LONG. **E26 principal** conserve 25 % de la taille B29 jusqu’au rang relatif 12,5 %, 75 % au-delà et jusqu’à 25 %, puis 100 %. Aucune modification hors périmètre, aucun levier supplémentaire ni redistribution. Pilote B29 identique.

Comparer à B29, à la variante figée E25 comptes seuls à mi-taille et au même barème sur le dernier trimestre avec trésorerie. Examiner aussi les deux autres modèles, le quart inférieur à taille fixe de 25 %, 50 % ou 75 %, et le barème sur le volume moyen logarithmique des vingt dernières séances, indicateur de liquidité imparfait. Les frais simulés sont proportionnels, sans estimation de fourchette de cotation. Appliquer également un coefficient uniforme de 87,5 % aux corrections admissibles de chaque expérience, réduction théorique moyenne du barème sur des rangs continus. Contrôler l’exposition effective. Redistribuer les coefficients du test principal et de la variante E25 indépendamment 100 fois parmi les propositions admissibles du pilote dans chaque trimestre civil, avec une graine fixe.

## Critères

Aux deux tarifs de 8 et 18 points de base par côté, exiger un capital supérieur aux trois témoins principaux, un recul maximal intrajournalier sans aggravation contre B29, au moins 95 % du nombre de grands gains B29 et 50 achats B29 concernés. Tester les écarts de rendement journalier appariés par 10 000 rééchantillonnages en blocs de 20 séances, correction de Holm à 5 % pour les six comparaisons, sensibilités 10 et 40 séances. Moins de cinq permutations sur cent doivent égaler ou dépasser le capital E26 à chaque tarif. Les variantes secondaires restent exploratoires. Aucune activation.
