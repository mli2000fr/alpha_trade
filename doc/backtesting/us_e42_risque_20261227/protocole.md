# E42 — Apprendre quand réduire un achat LONG

Protocole avant apprentissage et rejeu, le 27 décembre 2026. Recherche historique locale. Les résultats d’E39, d’E40 et d’E41 et la baisse de fin 2024 à début 2025 sont déjà connus. Aucun changement de production. Les portefeuilles E33 et E37 restent séparés.

## Décisions

Un modèle commun à toutes les actions utilise les sélections LONG de B29 et apprend sur les sélections, sans se limiter aux quelques achats exécutés. Un exemple par titre et par date, même poids total par séance. Pas d’identifiant de titre. Première année de données conjointes en 2022, conservée à la taille B29. À partir de janvier 2023, réentraînement au début de chaque trimestre sur tous les exemples antérieurs dont le résultat est disponible strictement avant le trimestre. Les résultats sont ceux de la simulation théorique à dix séances, frais de 0,08 % par côté, stop à 5 %, échéance à J+11 même pour les sorties précoces.

Six groupes à la clôture du signal, sans emprunter aux dates ultérieures.

1. Score LONG, AUC de calibration et variations sur 3, 5, 10 et 20 séances sous le même modèle.
2. Écart de score avec l’ancienne génération et accords positifs antérieurs sur 5 et 10 séances.
3. Rang Oracle du jour et évolution sur 5 et 20 séances, y compris hors du groupe de tête.
4. Trajectoires du cours, volumes et relation cours-volume sur plusieurs horizons.
5. Croissance des ventes et variation annuelle de la marge opérationnelle sur trois trimestres comparables. Dépôt antérieur au signal et vieux de 130 jours au maximum.
6. Rendements, pertes et grands gains des paniers LONG récents, uniquement après échéance, sur 5, 20 et 60 séances de marché.

Deux régressions logistiques avec pénalité L2 et C égal à 0,02. Médianes, écrêtage aux centiles 1 et 99 et standardisation calculés sur l’apprentissage seul. Indicateurs de données manquantes. La première estime le risque de perte nette, la seconde le potentiel de gain net d’au moins 15 %. Le score de prudence est le premier score moins deux fois le second. Le coefficient deux est un choix de recherche fixe pour tenir compte des grands gagnants. Les seuils de taille sont les centiles 75 et 90 de ce score sur l’apprentissage du trimestre. À partir du centile 90, conserver 50 % du montant prévu. Entre les deux seuils, conserver 75 %. Ailleurs, garder 100 %. Pas de vente anticipée, de remplacement ni de redistribution.

## Contrôles et décision

La seule règle principale est E42 complète. Contrôles descriptifs avec le risque de perte seul, une photo du jour, retrait de chacun des six groupes, puis une réduction uniforme reproduisant la taille moyenne décidée parmi les sélections du trimestre précédent (premier trimestre selon l’apprentissage). Comparer aussi aux règles fixes E41 sur la même période, en gardant B29 avant 2023. Tirer 99 permutations des tailles E42 parmi les propositions de chaque trimestre, graine 42042. Aucun réglage d’après ces contrôles.

Reprendre les 860 propositions figées du pilote B29 et les comptes autonomes à 100 000 USD au départ en 2021. Contrôler chaque clôture de la référence. Période évaluée à partir du premier signal de 2023, jusqu’à la clôture du 1er octobre 2026. Mesurer aussi la baisse du 27 novembre 2024 au 4 avril 2025 à positions initiales B29 identiques. Comparer les erreurs de prévision, les pertes cumulées, les bénéfices et les gains de 15 % ou plus au même jour d’entrée. Calculer le recul maximal en séance à partir du début de la période évaluée.

Pour retenir E42, exiger un capital supérieur, des pertes cumulées plus faibles et un recul maximal au plus égal à B29 aux deux tarifs de 0,08 % et 0,18 % par côté. À frais usuels, exiger aussi trois périodes annuelles meilleures sur quatre, au moins 90 % des grands gagnants et 95 % de leurs gains conservés, une amélioration pendant la baisse à départ identique et un test unilatéral positif à 5 % sur les écarts de rendements quotidiens. Utiliser 10 000 rééchantillonnages appariés par blocs de 20 séances, contrôles sur 10 et 40. Aucune activation automatique.
