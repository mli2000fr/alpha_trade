# E131 — Protocole avant résultats

Le 1er janvier 2027, lancer une seule estimation avec les [paramètres E127](training_args.json) du 1er janvier 2020 au 31 décembre 2026, sur la liste E130 et la base corrigée E129. Comparer le modèle actif f84316 au candidat 5a75ad. Aucun réglage après observation des résultats.

- Les deux lots disposent de poids LONG pour 2026 et 2027. Seule 2026 est observable en commun. Écarter toute fenêtre Oracle ou tout modèle individuel qui n’était pas disponible avant le signal.
- Recalculer les variables sur les cours corrigés, respecter la population de normalisation apprise, puis limiter la sélection aux mêmes 1 626 titres. Conserver les tailles de présélection enregistrées, soit 179 et 163. Contrôle de couverture sur les 251 séances à 93 %. Mesurer séparément la qualité des prédictions et le résultat des portefeuilles.
- Repartir sans position avec 5 000 USD le 2 janvier 2026 dans chacun des 32 comptes de recherche. Garder les règles de sélection et les frais E127. Dernier signal autorisé onze séances avant la clôture du 31 décembre pour solder les opérations à horizon dix séances. Comparer au scénario en cours journaliers et à un capital de 15 000 USD pour mesurer l’effet des actions entières. Les anciens signaux servent seulement à initialiser les indicateurs.
- Priorité à B29 P2-P4 mixte, à l’écart médian apparié et aux replis. Mesurer l’incertitude par blocs de séances. Les stratégies sont corrélées. L’univers a été nettoyé après la période, ce qui crée un biais de survivance. Les résultats restent exploratoires.
- Vérifier le chargement, la compatibilité opérationnelle et la migration. Ne pas modifier le modèle actif, les comptes, E110 ou les prédictions SQL. Une recommandation de changement demanderait des résultats cohérents dans les différents scénarios et une compatibilité vérifiée.

Contrôle supplémentaire décidé après le rejeu de la référence et avant les résultats du candidat. Limiter la référence à 163 places Oracle en gardant ses poids et toutes ses autres règles. Distinguer ainsi l’effet de la taille de liste et celui des deux lots à taille identique.
