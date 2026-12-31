# E15 — Fiabilité des modèles LONG par action

Plan arrêté avant entraînement. Les résultats de B29 et la période difficile de 2024–2025 sont déjà connus. Étude rétrospective sur les archives locales. Aucun changement de production.

## Datation de la baisse

Distinguer le sommet historique de clôture et le sommet local de novembre à décembre 2024. Mesurer le recul jusqu’au plus bas de janvier à avril 2025, la première clôture de récupération et le même parcours pour le cours du SPY. Publier les mois d’août 2024 à juin 2025. Comparer les résultats des signaux regroupés par date de décision aux résultats connus onze séances plus tard. Distinguer une perte du panier, une sous-performance face aux 179 candidats Oracle et l’inversion des scores LONG (dix premiers moins dix derniers, avant filtrage). Vérifier les changements de versions et les titres communs à la charnière annuelle.

## Hypothèse et groupes témoins

La fiabilité d’un score LONG dépend de la taille des échantillons, des performances observées depuis le déploiement du modèle et de la proximité du marché actuel avec sa période d’apprentissage. Reprendre les candidats Oracle avec score LONG, les cibles et les règles de validité E14. Comparer quatre modèles emboîtés au modèle de référence E14, avec les mêmes paramètres LightGBM, les mêmes dates, les mêmes sélections et le même dimensionnement.

1. Métadonnées. Ajouter les effectifs d’ajustement et de calibration, la fréquence de réussite, la pente de calibration, le score de Brier de calibration, l’âge de la version et l’écart entre le score et la fréquence de calibration.
2. Proximité. Ajouter le nombre relatif de caractéristiques B29 hors de l’intervalle entre les 1er et 99e centiles d’entraînement, le dépassement normalisé et la distance au centre de ces bornes. Distinguer les quatre mesures du marché. Utiliser les bornes enregistrées par le modèle, vérifiées par empreinte, et les 29 caractéristiques reconstruites dans E9. Une caractéristique ou une ligne manquante ne reçoit aucune valeur future.
3. Version en cours. Ajouter les statistiques des prédictions LONG passées du même titre avec la même empreinte de modèle.
4. E15 principal. Ajouter une mémoire du titre à travers les versions, sans mélanger les identités boursières et sans assimiler les prédictions d’une ancienne version à des observations de la nouvelle.

Pour les deux historiques, fenêtres de 20 et 60 séances d’échéance. Employer uniquement les signaux Oracle avec score LONG et gain définitif disponible au plus tard à la clôture du jour étudié. Mesurer effectif, écart entre réussite et probabilité prévue, erreur quadratique relative à la fréquence de calibration et rendement. Atténuer les moyennes par le facteur n/(n+20) pour limiter les réactions aux petits échantillons. En l’absence d’historique, effectif nul et correction neutre. Les observations se chevauchent et le nombre de lignes ne mesure pas un nombre d’essais indépendants.

## Estimation et portefeuille

Chaque début d’année 2022 à 2026, apprendre depuis 2021 uniquement sur les cibles entièrement échues avant le 1er janvier. Trois réponses par modèle, probabilité de gain net, risque de stop à trois séances et espérance de rendement net à 8 points de base par côté. Le gain prévu commande la taille comme dans E14. Comparer aux 10e et 25e centiles des prévisions sur les sélections d’apprentissage déjà échues pour garder 50 %, 70 % ou 100 % de la cible. Historique de prix invalide, taille inchangée. Les modèles E14 de rendement et stop sont repris tels quels. Ajouter un témoin de probabilité de gain avec les seules variables E14.

Simulation de 4 000 USD depuis 2021, pilote P2 brut + P4, cinq places, protection mixte, quantités entières, 8 et 18 pb par côté. Démarrage commun en 2021, interventions de janvier 2022 au 1er octobre 2026. Vérifier les courbes B29 et E14. Mesurer l’effet sur le recul depuis le 27 novembre 2024 et les résultats des signaux de décembre à mars. Les nouvelles allocations n’agissent que sur les nouveaux achats. Ajouter les témoins à coefficient constant et 100 décalages circulaires du calendrier des coefficients du pilote selon E14.

Critère de recherche. Exiger une amélioration significative du Brier par date d’achat face au score LONG B29 et au témoin entraîné avec les variables E14. Exiger aussi un rendement supérieur à B29, E14 et au témoin constant, un recul maximal intrajournalier au moins aussi bon que B29, moins de cinq décalages au moins aussi rémunérateurs et une amélioration significative du rendement journalier face à B29, aux deux tarifs. Bootstrap circulaire E7, 10 000 tirages, blocs de 20 séances et sensibilités 10 et 40, correction de Holm à 5 % pour chaque famille de deux tests unilatéraux. Les diagnostics de période restent descriptifs.
