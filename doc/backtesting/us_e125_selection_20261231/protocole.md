# E125 · Protocole avant calcul

Du 4 janvier 2021 au 30 septembre 2026, reprendre les listes Oracle d’E122 et la période complète d’E123. Distinguer une baisse des résultats commune aux titres et une détérioration propre au filtre LONG. Les mois de fin 2024 et début 2025 sont déjà connus. Aucun réglage après lecture, aucune activation.

## A · Comparaison quotidienne

Comparer les admissibles LONG (B, probabilité > 50 % et AUC historique ≥ 0,50) aux autres candidats Oracle ayant un score. Isoler les absences de score, sans les confondre avec des rejets. Décomposer aussi par seuil de score et d’AUC. Le filtre précède le classement et les achats. Mesurer gains nets strictement positifs et rendements nets, à poids égal entre titres puis entre dates communes. Contrat d’E123, entrée à l’ouverture suivante, stop de 5 % avec gaps, sortie à l’ouverture J+11, frais de 0,08 % par côté.

## B · Comparaison à caractéristiques initiales proches

Chaque jour, apparier sans remise chaque admissible à un rejeté avec score, avant toute consultation des résultats. Minimiser la somme des distances euclidiennes entre rangs centiles du rang Oracle, du rendement et de la volatilité journalière sur les 20 séances terminées à J, au sein des titres avec score et historique complet. Maximiser d’abord le nombre de paires respectant une distance au plus égale à 0,20 sur chaque axe. Contrôle séparé avec les seuls rejetés dont l’AUC est au moins 0,50. Vérifier les écarts des caractéristiques.

Valoriser aux clôtures J+1, J+3, J+5 en conservant le stop, les frais et les ajustements de fractionnement d’E112. Mesurer les écarts sur paires aux deux résultats connus pour chaque horizon, indépendamment des autres échéances. Comparer à J+11 avec les résultats qualifiés d’E122. Contrôler l’accord entre les matrices de cours et ces résultats. Ne jamais utiliser la disponibilité future à J+11 pour filtrer les mesures précoces.

## C · Contexte de marché

Comparer les mêmes dates de décision pour SPY, l’univers élargi des modèles disponibles E123, les listes Oracle intégrales puis avec score, les deux groupes du filtre et leurs paires. Appliquer le contrat LONG aussi à SPY. Publier les mois, trimestres et années. Contraste principal entre le troisième trimestre 2024 et le premier trimestre 2025, en montrant le trimestre intermédiaire et la reprise. Ces écarts sont descriptifs, sans attribution causale.

## D · Alertes en temps simulé

À chaque clôture, calculer la différence de fréquence de gain entre les deux membres des paires sur les 20 dernières séances observables et les 106 précédentes. Déclencher à 10 points de détérioration, lever à 5 points ou moins comme E124. Au moins 30 et 70 paires respectivement, conserver l’état si insuffisant. Moyenner par paire dans chaque fenêtre. Horizon principal J+3, contrôles J+1, J+5, J+11 et J+3 absolu sur les mêmes admissibles. Comparer aux alertes E124 sur le calendrier commun à partir du 20 juillet 2021. Évaluer les nouveaux signaux aux dates d’alerte et une demi-exposition théorique sur les mêmes paniers bruts complets d’E124, sans réinvestir le solde. Mesurer les pertes évitées et rebonds manqués. Une alerte relative peut signaler une moins bonne sélection alors que les titres montent.

Intervalles descriptifs à 95 % par 5 000 rééchantillonnages appariés de blocs circulaires de 20 séances, graine 125. Les horizons se chevauchent. Aucun cumul en portefeuille ni optimisation des paramètres.
