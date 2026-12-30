# E18 — Maintien de l’alerte et reprise progressive

Plan fixé avant calcul E18. Les résultats d’E16 et E17, la baisse de fin 2024 et le rebond de 2025 sont déjà connus. Étude rétrospective sur les archives locales. Aucun ordre réel, aucun appel à un fournisseur et aucune activation.

## Entrée commune à toutes les variantes

Utiliser les décisions de clôture de la variante J + 3 d’E16, d’E16 complet et d’E17. Ces modèles annuels sont déjà entraînés uniquement sur les cibles échues. Ils sont liés et leurs votes ne représentent pas des observations indépendantes. Reprendre aussi la règle collective E16. Elle exige qu’au moins deux horizons parmi 1, 3 et 5 séances comptent au moins 60 % de titres en perte dans le quart supérieur LONG et au moins cinq points de pertes en excès face aux candidats Oracle.

Une alerte brute est active si deux des trois modèles réduisent leur cible, ou si la règle collective est active. Une alerte forte exige soit deux modèles au plus à 70 %, soit la règle et le vote majoritaire simultanés. En l’absence d’alerte brute, une amélioration franche exige que la part en perte du quart supérieur soit au plus de 40 % sur au moins deux horizons. Un horizon manquant ne vote pas. Vérifier la concordance de la règle et des données E16 et l’intégrité des fichiers E17. Signaler toute décision de modèle manquante.

## Quatre états, sans apprentissage supplémentaire

Démarrage normal à la première décision de 2022. Conserver la mémoire au passage d’une année à l’autre. Les états sont mis à jour à chaque clôture. Les coefficients changent seulement la cible des nouveaux achats de la séance suivante.

1. Normal, 100 %. Au premier signal simple, passer en vigilance, 85 %. Une alerte forte passe directement en protection, 70 %.
2. Vigilance, 85 %. Un nouveau signal pendant la vigilance confirme la protection. Une seule clôture calme maintient la vigilance. Deux clôtures calmes de suite ou une amélioration franche rétablissent la taille normale.
3. Protection, 70 %. Toute alerte maintient la protection. Après deux clôtures calmes consécutives ou dès une amélioration franche, entrer en reprise à 85 %.
4. Reprise, 85 %. Retrouver la taille normale après deux clôtures calmes supplémentaires, ou dès la prochaine amélioration franche. Une rechute pendant la reprise rétablit immédiatement la protection.

Le témoin instantané utilise les mêmes entrées sans mémoire (100 %, 85 %, 70 %). Comparer également à une version sans sortie accélérée sur amélioration franche et à une version sans palier de reprise après protection. E18 principal applique toutes les transitions. Les variantes secondaires restent descriptives.

## Vérification

Reproduire les courbes B29, J + 3, E16 et E17. Même portefeuille B29 P2 brut + P4, cinq places, protection mixte, quantités entières, 4 000 USD en 2021, interventions de 2022 au 1er octobre 2026, 8 et 18 pb par côté. Comparer à un coefficient uniforme égal à la moyenne et à 100 décalages circulaires du calendrier E18. Mesurer les jours par état, changements de taille, durées des alertes, interruptions d’une séance, achats sous alerte, résultats des décisions modifiées face au témoin instantané. Vérifier décembre 2024, T1 et T2 2025, la baisse du 27 novembre 2024 au 8 avril 2025 et la reprise jusqu’à fin juin. Distinguer dates de décision et d’exécution. Ces fenêtres sont descriptives.

Exiger pour retenir E18 que le nombre d’interruptions d’une séance diminue face au témoin instantané et que le nombre d’épisodes E10 complets détectés et le délai moyen pénalisé soient au moins aussi bons qu’E16. Une absence coûte la durée de l’épisode. Aux deux tarifs, dépasser en rendement B29, J + 3, E16, E17, la règle instantanée et le coefficient constant, avec un recul maximal intrajournalier au moins aussi bon que B29 et E16 et moins de cinq décalages au moins aussi rémunérateurs. Exiger aussi un avantage statistique du rendement journalier face à B29, E16 et au témoin instantané, bootstrap circulaire E7, 10 000 tirages de blocs de 20 séances avec sensibilités 10 et 40, correction de Holm à 5 % pour les six tests. E18 ne produit aucune nouvelle probabilité. Aucun ajustement des paramètres selon les résultats.
