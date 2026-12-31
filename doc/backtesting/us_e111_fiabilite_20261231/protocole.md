# E111-A · Protocole du diagnostic historique

Peut-on reconnaître à la clôture les périodes où le classement LONG perd son avantage sur les autres sélections ? Le calendrier de test, les horizons et les contrôles ci-dessous sont définis avant le calcul des résultats glissants. Les performances historiques des portefeuilles ont déjà été examinées. Cette étude est exploratoire.

## Population et mesures

- Archives du backtest des 30 comptes. Observer les dates de signal du 4 janvier 2021 au 30 septembre 2026. La période informative pour le reclassement est 2024–2026. Sur les trois années précédentes, les candidats admissibles aux rangs 11 à 20 sont trop rares. Les données d’octobre 2026 sont incomplètes.
- Même condition d’éligibilité pour les vingt premiers LONG du groupe Oracle, probabilité supérieure à 0,50 et AUC historique au moins égale à 0,50. Comparer la sélection des dix premiers admissibles au sein du Top 10, le classement combiné LONG et Oracle sans pente et E74-B5 avec pente sur cinq séances. Même nombre de titres par sélection. Suivre aussi tous les candidats admissibles des rangs 11 à 20, les ajouts de B5 et les titres qu’ils remplacent.
- Résultat théorique de chaque signal avec exécution à l’ouverture suivante, stop de 5 %, sortie à l’ouverture J+11 et frais de 0,08 % par côté. Chaque titre pèse autant dans sa sélection, chaque séance autant dans sa période. Le rendement correspond à une opération de dix séances, les opérations se chevauchent. Aucun cumul de ces moyennes en performance de portefeuille.
- Calculer les résultats à J+11 même pour un stop précoce. Pour comparer à population identique, ignorer à maturité les séances dont au moins une étiquette du Top 20 admissible manque. Vérifier la sensibilité en gardant les titres mesurables. Conserver les dates vides sur le calendrier. Suivre le taux gagnant, le score, leur écart, le rendement, le rapport entre gain moyen et perte moyenne, la concentration des gains, les résultats des candidats écartés.
- Vérifier le calendrier de prévision des deux pilotes, en simulant les positions détenues depuis huit et neuf séances. Utiliser la convention J+1 pour les comparaisons de portefeuille à calendrier commun. Conserver les règles de production intactes.

## Mesure de la capacité d’anticipation

À chaque clôture, regarder les 20 et 60 dernières séances de résultats arrivés à échéance, avec au moins la moitié des séances renseignées. Les résultats d’un signal de J n’entrent donc pas avant J+11. Aucun ajustement par année, aucune recherche de seuil.

Le test principal porte sur les périodes successives de 20 dates de signal à partir de la première séance de 2024. Comparer le classement en tête sur l’historique disponible avec les résultats des 20 nouveaux signaux à partir du jour de décision inclus. Une période évaluée exige au moins 10 séances mesurables. En cas d’égalité pour la première place, conserver la référence si elle est en tête, puis le classement sans pente avant B5. Comparer aussi la direction de l’écart B5 contre la référence, la direction de l’écart des rangs 11 à 20 contre 1 à 10 et les périodes où les trois moyennes sont négatives. Examiner les autres décalages de départ de 1 à 19 séances, sans choisir le meilleur.

Pour le gain moyen du classement désigné face au Top 10, fournir une fourchette descriptive à 95 % par rééchantillonnage circulaire de trois périodes consécutives, 10 000 tirages, graine 111. Les périodes futures ne partagent pas de dates de signal mais les positions et les mesures passées restent corrélées. Les décalages ne sont pas des répétitions indépendantes. Pas de modification d’exposition, de bascule de modèle, d’entraînement ou de publication dans E110.
