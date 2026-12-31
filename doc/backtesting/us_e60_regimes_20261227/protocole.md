# E60 · Détecter un changement de régime du classement Per Symbol

Protocole avant simulation, 27 décembre 2026. L’inversion de janvier et février 2025 et les travaux E36 et E59 sont déjà connus. Tester 2022 à septembre 2026 sur les archives historiques B29, avec 2021 pour initialiser les indicateurs. Aucune optimisation des seuils.

## Décision de la veille

Partir du même écart de classement que dans E36 entre dix meilleurs et dix derniers scores LONG dans le groupe Oracle disposant d’un score. Trois mesures à chaque clôture J.

- Derniers résultats définitifs disponibles à J+11. Moyenne sur dix séances de l’écart de rendement net, au moins six mesures.
- Rendements de l’ouverture suivant la sélection à la clôture de la première puis de la troisième séance. Ces deux mesures de prix, sans stop ni frais, entrent avec respectivement une et trois séances de retard. Moyennes sur cinq séances, au moins trois mesures. Ignorer une mesure incomplète ou avec rupture de cours supérieure à 45 %.
- Une mesure vote pour le classement si son écart dépasse +0,50 point et contre lui sous −0,50 point. Régime normal avec deux votes favorables, inversé après trois clôtures consécutives avec au moins deux votes défavorables, dégradé dans les autres cas. Retour au classement habituel si moins de deux mesures sont disponibles. Ne jamais utiliser un résultat avant sa date d’observation.

Test principal. Comparer l’écart moyen définitif des dix sélections quotidiennes à partir du signal, jour compris, entre les régimes inversé et normal. Exiger une borne supérieure négative à 95 % sur 2 000 rééchantillonnages conjoints par blocs de 40 séances, au moins 30 dates inversées et dix débuts d’épisode évaluables. Examiner les débuts d’épisode séparément et la période de novembre 2024 à avril 2025.

## Classements et exécution

Chaque jour, garder le nombre de candidats B29 après retrait d’EXPI et SATS. Aucune sélection si ce nombre vaut zéro. Les quatre règles sont identiques en régime normal.

1. Conserver la liste LONG historique et son ordre de score.
2. En régime dégradé puis inversé, donner 50 % puis 75 % du poids au rang Oracle, le solde au rang LONG. Normaliser les rangs dans le groupe ayant un modèle avec AUC ≥ 0,50.
3. En régime dégradé ou inversé, revenir uniquement au rang Oracle sur les 179 candidats initiaux, y compris ceux dépourvus de modèle LONG.
4. Uniquement en régime inversé, privilégier les scores LONG les plus faibles parmi les modèles avec AUC ≥ 0,50. Les achats restent LONG. Aucun seuil de probabilité sur les nouveaux classements. Départager avec le rang Oracle puis le symbole.

Comparer aussi Oracle permanent et inversion permanente. Simuler avec les cours quotidiens communs, 100 000 USD, cinq places de 20 % maximum, actions entières, achat à la prochaine ouverture, stop de 5 %, sortie après dix séances, frais de 0,08 % puis 0,18 % par côté. Conserver les protections mixtes. Ne pas simuler de dividendes sur le groupe élargi faute de couverture uniforme. Auditer les cours manquants, les sauts et les divisions de titres. Contrôler séparément le reclassement dans la sélection LONG déjà filtrée avec le pilote historique et ses archives intrajournalières. Ce second test ne peut réintroduire les candidats exclus.

Comparer chaque changement à la même règle appliquée avec le calendrier des régimes décalé circulairement de 40, 80, …, 1 160 séances au tarif bas. Ces décalages servent uniquement de témoins. N’envisager un suivi que si le test de détection passe, si les deux tarifs améliorent le capital sans aggraver le recul maximal, si au moins 28 des 29 décalages sont battus et si le contrôle dans la sélection existante confirme le sens du gain. Vérifier les résultats avec un nouveau départ chaque année.
