# E37 — Classement LONG relatif à l’historique de chaque titre

Protocole avant mesure des performances. L’épisode de fin 2024 et les résultats antérieurs sont connus. Analyse locale des signaux du 3 janvier 2022 au 30 septembre 2026, calendrier et coûts d’E36. Aucun entraînement, aucune mise en production.

## Score observable le soir

Reconstruire les scores quotidiens de chaque titre avec la version B29 de la date examinée, ses variables E9 et ses limites de calibration, y compris les jours hors du groupe Oracle. Fenêtre limitée à l’année de décision et aux séances strictement après la date de disponibilité de cette version. Ne jamais emprunter à un autre titre ou modèle. Vérifier la concordance avec les scores réellement archivés aux dates Oracle. En cas de divergence supérieure à 10⁻⁸, s’abstenir ce jour-là et écarter cette valeur de l’historique. Quantifier les écarts. Référence et seuils appliqués au score B29 archivé. Les valeurs intermédiaires sont une reconstruction, pas un journal de production.

Comparer quatre règles sur les mêmes lignes disposant d’au moins 20 observations dans les 126 séances précédentes et de 15 clôtures consécutives, jour courant inclus. Les moyennes A, B et C décrivent les trois blocs de cinq séances, du plus ancien au plus récent.

- Rareté, percentile du score actuel parmi ses valeurs strictement antérieures, avec demi-poids des égalités.
- Trajectoire, différence C − A.
- Accélération, différence (C − B) − (B − A).
- Combinaison principale, moyenne à parts égales du rang du score brut et du rang de rareté, normalisés sur les candidats comparables de la séance.

## Deux expériences distinctes

1. Reclasser au sein des 179 candidats Oracle. Reproduire d’abord le top dix B29 puis ses filtres de probabilité strictement supérieure à 50 % et d’AUC au moins égale à 0,50. Conserver le même nombre de places chaque jour, y compris zéro. Les remplaçants doivent respecter les deux seuils. Les titres sans historique suffisant gardent leur place dans le classement brut des admissibles. Départager les égalités par l’ordre B29. Ne jamais remplacer une observation sans résultat futur. Mesurer aussi la combinaison sur 63 et 252 séances et un témoin utilisant seulement les passages Oracle pour le percentile.
2. Sur les titres déjà sélectionnés par B29, étudier séparément la priorité d’achat. Les archives de gestion P2/P4 sont limitées à ces titres. Refaire le pilote et les comptes de 100 000 USD avec l’ordre de priorité E19, trois parts pour le rang du pilote et deux pour celui de la règle, uniquement aux places documentées. Témoins B29 inchangé et même traitement avec le score brut. Les achats, les exclusions, les arrêts et les réinvestissements suivent leur propre parcours. Coûts de 8 ou 18 points de base par côté. Le capital de ce test ne représente pas le nouveau panier du premier test.

## Évaluation

Moyenne à poids égal des paniers par date, rendement net B29 à échéance J+11, à taille quotidienne identique et dates complètes communes aux quatre variantes et à B29. Vérifier aussi les dates où tous les admissibles ont un résultat et celles où le choix change. Examiner les gagnants à 15 % ou plus et les pertes, la couverture annuelle et l’hiver 2024–2025. Comparaisons appariées par blocs circulaires de 20 séances du calendrier, 10 000 tirages et correction de Holm pour les quatre variantes, sensibilités à 10 et 40 séances. Utiliser également ces tests sur les rendements des comptes de priorité face à B29.

Pour retenir la combinaison au premier test, exiger un gain moyen positif aux deux tarifs, un avantage sur au moins trois années, un test principal positif au seuil corrigé de 5 % et autant de grands gagnants que B29. Pour la priorité seule, exiger aux deux tarifs un capital supérieur aux deux témoins, un recul maximal au plus égal à celui de B29 et un test positif à 8 points de base. Aucune autre variante promue a posteriori. Même une réussite resterait à confirmer sur des données inédites.
