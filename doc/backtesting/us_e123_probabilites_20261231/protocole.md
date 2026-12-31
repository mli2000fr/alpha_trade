# E123 · Protocole avant analyse des performances

Le modèle Per Symbol LONG vise un résultat net strictement positif. Comparer cette fréquence à la probabilité annoncée et étudier séparément le rendement net par signal. Conserver le stop de 5 %, les frais de 0,08 % par côté, l’entrée à l’ouverture J+1 et la sortie au plus tard à l’ouverture J+11. Aucun nouvel entraînement, réglage ou changement dans le batch.

Population principale : les probabilités LONG disponibles dans les listes Oracle d’E122, avant seuil de score ou d’AUC. Utiliser les probabilités archivées. Contrôles sur l’univers élargi des modèles annuels d’E112, les candidats admissibles au filtre LONG et les listes B29 et B5. Les dates vont du 4 janvier 2021 au 30 septembre 2026 pour les historiques complets d’E112. Ajouter les dates d’octobre qualifiées d’E122 aux diagnostics de score absolu dans la liste Oracle. Vérifier la disponibilité des modèles avant prévision et la maturité des résultats. Les scores recalculés d’E112 servent aux jours où les titres ne figurent pas dans Oracle. Aux dates de présence, les scores archivés font foi.

## A, B et C · Niveau, calibration et années

Comparer en priorité [50 %, 60 %[ à [75 %, 85 %[, centrées sur 55 % et 80 %. Décrire aussi les tranches fixes sur toute l’échelle et les scores ≥ 80 %. Mesurer score moyen, fréquence réelle de gain, différence entre les deux, rendement moyen et part des grands gagnants à +10 % net. Montrer les effectifs et le nombre de symboles. Comparer par année, y compris les groupes peu fournis, et contrôler le passage de fin 2024 à début 2025 par trimestre. Mesurer aussi la capacité du score à classer un gain devant une perte (AUC) et l’erreur quadratique moyenne des probabilités (score de Brier).

## D · Trajectoire

Comparer la moyenne des cinq dernières probabilités (J compris) à celle des vingt séances précédentes du même titre avec le même modèle annuel. Exiger les 25 valeurs. Comparer hausses et baisses pour les scores du jour supérieurs à 50 %, publier les cas stables à part. Contrôler le niveau du score et les effets de marché par comparaison à date égale et tranche de cinq points identique, avec le même poids pour chaque cellule comparable. Distinguer aussi les scores en progression de 50 à 60 % des scores en baisse de 75 à 85 %.

## E · Position dans l’historique propre à chaque titre

Comparer le score à ses 60 valeurs précédentes, J exclu, même année et même modèle, sans lacune. Le rang relatif est la fraction des scores inférieurs augmentée de la moitié de la fraction à égalité. Comparer son pouvoir de classement et celui du score brut sur les mêmes observations. Comparer aussi chaque soir les dix meilleurs candidats selon chaque méthode en reprenant le même ensemble mesurable. Deux populations : tous les titres Oracle avec un score, puis les candidats LONG déjà admissibles (score supérieur à 50 %, AUC disponible ≥ 0,50). Prendre au plus dix titres, départager les ex æquo par le rang Oracle puis le symbole. Former les deux sélections avant de consulter les rendements. Écarter une date des deux côtés si une sélection a des résultats manquants. Publier le nombre de dates réellement modifiées, les résultats annuels et le contrôle sur ces dates.

Mesurer les incertitudes par 5 000 rééchantillonnages circulaires de blocs de vingt séances du calendrier complet, graine 123. Les observations et les horizons se chevauchent. Les intervalles sont descriptifs. Les comparaisons de listes portent sur des signaux à poids égaux et ne représentent pas des portefeuilles exécutés.
