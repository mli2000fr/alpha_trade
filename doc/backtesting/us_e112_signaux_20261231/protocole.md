# E112 · Protocole avant calcul des écarts

L’hypothèse est qu’une dégradation déjà visible à la clôture J précède un résultat moins bon pour les candidats LONG de J. Les données de cette période ont déjà servi aux études précédentes. Ce test est exploratoire et ne sélectionne aucun portefeuille en service.

## Huit indicateurs, une règle commune

À chaque clôture, comparer la moyenne des cinq dernières séances, J comprise, aux vingt précédentes, sans chevauchement. Exiger respectivement au moins 3 et 12 dates renseignées et 25 séances écoulées. Une alerte signale une baisse stricte pour A, B, C et E ou une hausse stricte pour D. Pour A, B et C, recommencer la fenêtre au changement d’année pour éviter le saut de modèle. Contrôle secondaire sans cette coupure.

- A suit la proportion des probabilités LONG supérieures à 50 % sur l’univers modélisable avant Oracle, avec les modèles annuels gelés. Conserver aussi effectif, moyenne, dispersion et quantiles. Auditer séparément la concordance avec les présélections archivées.
- B mesure l’écart de probabilité moyenne entre les dix meilleurs scores LONG et les dix suivants dans la liste Oracle archivée, avant seuils de probabilité et de qualité. Exiger vingt scores.
- C mesure la corrélation des rangs entre la priorité Oracle et la probabilité LONG sur tous les scores disponibles de cette liste. Exiger vingt scores.
- D mesure séparément la proportion de paires du Top 10 associées au même ETF sectoriel et la corrélation moyenne entre titres du Top 10. Utiliser les 60 derniers rendements jusqu’à J, au moins 45 rendements communs. Pour les secteurs, retenir le plus corrélé des onze ETF après soustraction du SPY, avec corrélation minimale de 0,20. C’est une approximation du secteur économique.
- E suit les paniers Top 10 antérieurs, qu’ils aient été achetés ou non. À J, observer séparément le panier de J−1, celui de J−3 et celui de J−5. Entrée à l’ouverture suivante, arrêt à −5 % avec prise en compte des ouvertures en baisse, sinon valorisation à la clôture J, frais de 0,08 % par côté. Conserver les sorties déjà déclenchées. Un panier incomplet à cet instant reste absent. Aucun filtrage sur sa disponibilité future.

## Mesure et contrôles

Du 4 janvier 2021 au 30 septembre 2026, reprendre les présélections et résultats d’E111-A. À chaque date évaluable, donner le même poids à chaque titre du Top 10 éligible. Comparer les moyennes quotidiennes nettes à J+11, la fréquence des paniers perdants et les moyennes conditionnelles des gains et pertes. L’écart principal est le rendement avec alerte moins celui sans alerte. Un écart négatif est attendu. Il ne s’agit pas de rendements cumulables. Le filtre de complétude d’E111-A intervient uniquement pour noter le résultat final ou pour un résultat déjà arrivé à échéance.

- Détailler par année et isoler 2026. Vérifier la situation au 1er juin et au 12 juin 2026, repères déjà connus d’E111. Comparer à l’alerte sur la moyenne des vingt derniers résultats arrivés à échéance, négative avec au moins dix observations.
- Calculer 5 000 rééchantillonnages circulaires par blocs de 60 séances sur le calendrier complet, graine 112. Fournir l’intervalle à 95 % et l’intervalle conservateur à 99,375 % pour huit tests. Les paniers successifs se recouvrent.
- Contrôler la valeur ajoutée de chaque alerte par prévision linéaire annuelle de 2022 à 2026. Comparer sur les mêmes dates un modèle avec rendement SPY à cinq séances et moyenne des résultats échus sur vingt séances au même modèle enrichi d’une alerte. Apprendre seulement sur les dates antérieures dont le résultat est déjà connu avant le début de l’année. Comparer les erreurs quadratiques moyennes. Aucun réglage après lecture des résultats.
- Retenir comme piste robuste uniquement une alerte avec intervalle corrigé entièrement négatif, écart négatif au moins quatre années sur six et erreur de prévision réduite. Aucune activation automatique.

