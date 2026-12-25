# E12 — Régimes de marché avant la sélection LONG

Protocole avant calcul, le 23 décembre 2026. Historique déjà exploré dans les expériences précédentes. Aucune intervention sur le batch, le courtier ou les collectes.

## Question et chronologie

À la clôture t, avant d’utiliser les probabilités LONG par action pour la sélection, peut-on prévoir une dégradation des prochains paniers B29 ? Événement principal si les cinq dates de décision de t à t+4 donnent en moyenne une perte nette et un rendement inférieur à celui des 179 candidats Oracle. Moyennes sur les mêmes dates valides, trois dates au minimum, règles de complétude, stop et coûts de 8 pb d’E10. Cible connue à l’ouverture t+15 uniquement. Question secondaire distincte, prévoir une inversion du classement lorsque la moyenne de l’écart entre les dix meilleurs et les dix derniers scores LONG avant filtrage est négative sur ces cinq dates, avec trois écarts disponibles au minimum.

Aucune probabilité LONG, sélection du soir ou performance future dans les variables du détecteur. Utiliser les archives E9 des 1 790 actions et SPY, les onze ETF sectoriels locaux et les scores d’amplitude Oracle à la clôture. Les rendements sont calculés sur les séances du marché, sans remplissage des absences, hors barres synthétiques, avec traitement des divisions vérifiables selon le pilote. Pour les actions, exclure de l’historique glissant les variations absolues de 80 % ou plus et borner les autres rendements quotidiens à 30 % en valeur absolue. La composition de cet univers historique reste une limite.

## Indicateurs et expérience

- Participation aux tendances, part au-dessus des moyennes à 20 et 50 séances, et part en hausse sur la séance.
- Dispersion des rendements entre actions, corrélation moyenne entre paires sur 20 séances complètes, volatilité de SPY sur 20 séances, rendement de SPY à 20 séances.
- Niveau moyen des dix premiers scores Oracle, écart aux 179 et performance des dix premiers de la veille sur la séance courante relativement à SPY. Ces scores d’amplitude ne donnent pas la direction.
- Dispersion des performances à 20 séances des onze ETF et renouvellement des trois secteurs de tête par rapport à cinq séances plus tôt. Archives à partir de 2023, intégration au modèle à partir de 2024.
- Pour chaque niveau, inclure ses variations à 5, 10 et 20 séances. Comparer aux niveaux seuls, au marché seul sans Oracle ni secteur, au modèle sans secteur et à la fréquence historique. Le modèle d’inversion est une expérience secondaire indépendante.

Apprentissage annuel croissant à partir de 2021, évaluations 2022 à 2026. N’utiliser que les étiquettes entièrement échues avant le 1er janvier, imputer par la médiane d’apprentissage, ignorer toute colonne ayant moins de 100 valeurs d’apprentissage, standardiser sur le passé et borner les valeurs standardisées à ±4. Régression logistique L2, C=0,01, sans ajustement des classes. Comme E11, à partir des 65e, 90e et 98e centiles du score d’apprentissage, conserver respectivement 85 %, 70 % et 50 % de la cible d’achat. Abstention si aucune mesure. Les comparaisons E10 et E11 reprennent leurs décisions archivées.

Décrire aussi sans apprentissage supervisé les contextes de participation faible ou forte (<40 %, 40 à 60 %, >60 % au-dessus de la moyenne à 20 séances), en amélioration ou dégradation sur dix séances. Comparer les terciles calculés sur les années passées de corrélation, volatilité, dispersion, niveau des meilleurs scores, variation à dix séances de ce niveau et rotation sectorielle. Rapporter le taux de réussite des actions, le gain moyen du panier, son écart à Oracle et l’inversion des scores. Ces analyses sont descriptives, sans choix de seuil a posteriori.

## Validation

Mesurer l’erreur quadratique des probabilités, l’AUC, la fréquence des événements sous alerte et hors alerte, les rendements, les épisodes E10 et les deux premiers trimestres 2025. Comparer les rendements quotidiens du portefeuille B29 et du modèle principal, et les erreurs quadratiques face à la fréquence historique. Bootstrap circulaire E7, 10 000 réplications, blocs de 20 séances et sensibilités 10 et 40, correction de Holm des deux coûts pour les rendements. Vérifier les courbes E1, E10, E11. Reprendre le pilote P2 brut + P4, cinq places, protection mixte, quantités entières, 4 000 USD en 2021, frais de 8 et 18 pb par côté et ordres du 4 janvier 2022 au 1er octobre 2026. Comparer E12 complet à un coefficient uniforme de même moyenne et à 100 décalages circulaires selon E11.

Retenir E12 uniquement si son erreur bat significativement la fréquence historique au seuil unilatéral de 5 % et améliore les niveaux seuls, si les alertes concentrent plus de dégradations, et si aux deux coûts le rendement dépasse B29, E10, E11 et le contrôle uniforme, le recul intrajournalier maximal ne dépasse pas celui de B29 en gravité, moins de cinq décalages font au moins aussi bien en rendement et les tests principaux de rendement corrigés passent à 5 %. Les variantes secondaires ne peuvent pas être promues à l’issue du calcul.
