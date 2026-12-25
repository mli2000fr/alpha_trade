# E16 — Dégradation collective des scores LONG

Protocole arrêté avant calcul. La période fin 2024 et début 2025 et les résultats antérieurs sont connus. Étude rétrospective, sans modification du pipeline ni ordres.

## Observation

Chaque clôture, regarder les groupes proposés par Oracle une, trois et cinq séances auparavant. Utiliser les prix observables à cet instant selon E11, depuis l’ouverture suivante avec stop à 5 %, frais simulés à 8 pb par côté et ajustement des divisions. Aucun filtre lié au résultat final. Sur les 179 candidats, classer les scores LONG disponibles au jour du signal, une voix par titre et par groupe. Comparer les quarts supérieur et inférieur, départager les ex æquo par rang Oracle et symbole. Exiger au moins 40 scores et 90 % de rendements disponibles par groupe mesuré. Les groupes de plusieurs dates peuvent se recouper.

Pour chacun des trois horizons, mesurer la part en perte parmi tous les candidats Oracle et parmi le quart supérieur, la part du quart supérieur perdant au moins 2 %, son rendement médian, l’excès de fréquence des pertes face à Oracle, l’écart de fréquence entre quart supérieur et inférieur et la part en perte des sélections effectives. Ajouter la moyenne des trois dernières observations et son écart à celle des dix dernières, avec respectivement trois et huit valeurs requises.

## Expériences

Reprendre la cible E11, moyenne négative des paniers décidés du jour à J + 4 (au moins trois paniers complets), disponible à J + 15. Régression logistique E11 avec imputation, normalisation et seuils fixés sur les dates entièrement échues avant chaque année de 2022 à 2026. Conserver les coefficients de taille 100 %, 85 %, 70 % et 50 % aux centiles de risque 65, 90 et 98. Témoins E10, E11 et modèle limité aux résultats définitifs d’E11. Tester les trois horizons isolément, les mesures collectives ensemble, puis E16 principal qui ajoute toutes ces mesures aux variables E11. Comme comparaison descriptive, règle simple à 70 % si au moins deux horizons affichent simultanément 60 % ou plus de pertes dans le quart supérieur et un excès de pertes d’au moins cinq points devant Oracle. Absence de données sans vote.

## Évaluation

Rejouer les comptes indépendants B29 comme E11 avec 4 000 USD en 2021, actions entières, cinq places et protection mixte, deux tarifs de 8 et 18 pb par côté. Seuls les nouveaux achats du lendemain changent. Vérifier les courbes B29 et E11. Comparer à une taille constante de même coefficient moyen et à 100 décalages circulaires du calendrier E16. Étudier les épisodes E10 d’au moins cinq séances où les paniers sur 20 séances perdent et font moins bien qu’Oracle. Compter une alerte déjà active comme délai nul et une absence comme la longueur de l’épisode pour la comparaison des délais. Examiner séparément décembre, T1, rebond T2 et la période du 27 novembre 2024 au 8 avril 2025, avec les dates de signal pour les alertes et de clôture pour le portefeuille.

Retenir E16 uniquement si le délai moyen pénalisé est inférieur à E10 et E11, avec au moins autant d’épisodes détectés que chacun, si le Brier est meilleur que la fréquence historique, le modèle à résultats définitifs et E11, et si le rendement dépasse B29, E11 et la taille constante, sans aggraver le recul maximal intrajournalier de B29 et avec moins de cinq décalages au moins aussi performants aux deux tarifs. Exiger aussi un avantage statistique du Brier sur E11 et sur le modèle à résultats définitifs et du rendement journalier sur B29 aux deux tarifs. Bootstrap circulaire E7 à 10 000 tirages, blocs de 20 séances, sensibilités 10 et 40, correction de Holm à 5 % pour chaque paire. Les variantes secondaires restent exploratoires.
