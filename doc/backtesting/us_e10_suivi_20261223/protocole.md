# E10 — Protocole avant calcul

Objectif de recherche, vérifier si une alerte fondée sur les performances déjà connues de B29 permet de réduire les nouveaux achats à temps. Aucune intervention sur les titres détenus, aucun passage en SHORT. Les périodes ont déjà été examinées lors d’autres recherches.

## Données et calendrier

Signaux de 2021 pour démarrer, évaluation du 3 janvier 2022 au 30 septembre 2026. Décision après clôture, achat au prochain cours d’ouverture. Les pertes, même sur stop précoce, et les gains arrivent ensemble à l’ouverture J+11. Stop de 5 % avec exécution à l’ouverture si le seuil a été franchi à la baisse. Frais de 8 pb par côté pour calculer les diagnostics. Reprendre les 179 candidats Oracle de chaque date, les sélections et probabilités B29 archivées. Le témoin simple est la fréquence de réussite passée du titre sur son échantillon de calibration déjà clos. Reprendre les résultats E9 continus pour inclure les campagnes de fin d’année coupées dans E3, vérifier avec les barres et les étiquettes E3 communes. Les observations absentes ne sont pas imputées.

## Règle figée

À chaque clôture, prendre sur les 20 dernières séances d’échéance les moyennes des mesures quotidiennes. Les paniers de K titres doivent être complets, K égal au nombre retenu par B29. Le témoin de classement choisit les K meilleures fréquences historiques parmi les titres couverts et admissibles à l’AUC de 0,50. Égalités départagées par rang Oracle et symbole. Pour les mesures de groupe, au moins 162 résultats sur 179 et 90 % de résultats parmi les titres avec score. Comparer les erreurs quadratiques de probabilité de B29 et du témoin sur les mêmes lignes, pour le groupe couvert et pour les titres retenus. Comparer les rendements de B29 à ceux des 179 et au panier du témoin. La stabilité des scores entre deux jours est un diagnostic séparé, corrélation des rangs sur les titres communs.

Compter cinq signes de dégradation, chacun donnant une voix. Pour les conditions doubles, les deux doivent être vraies.

1. Gain net moyen de B29 négatif.
2. Gain inférieur à la fois au groupe Oracle et au panier du témoin.
3. Erreur de probabilité supérieure au témoin à la fois sur les candidats couverts et sur la sélection.
4. Les dix meilleurs scores avant seuil ont un rendement inférieur à celui des dix plus faibles.
5. Taux de stops pendant les deux premières séances supérieur d’au moins cinq points à celui du groupe couvert.

Chaque mesure exige au moins 12 observations sur 20. Si une mesure est indisponible, abstention du détecteur et coefficient 1. Pour zéro à deux signes, coefficient 1. Pour trois, quatre ou cinq signes, respectivement 0,85, 0,70 ou 0,50. Ce coefficient détermine directement la fraction des nouvelles cibles B29 conservée, le solde reste disponible. On évalue aussi sur les probabilités un mélange progressif utilisant ce poids pour B29 et le complément pour la fréquence historique, face à B29, au témoin seul et à leur moyenne fixe 50/50. Le mélange ne reclasse pas les achats.

## Validation

Mesurer les alertes sur les dates de signal, les gains nets et les grandes hausses d’au moins 15 %. Une fausse alerte économique correspond à un jour d’alerte où le panier B29 complet aurait fini en gain. Comptabiliser séparément l’allègement théorique des pertes et des gains à poids égal par date, sans les confondre avec les transactions. Chronométrer les épisodes d’au moins cinq dates consécutives où la moyenne glissante sur 20 dates de signal avec au moins 12 observations est négative et inférieure au groupe Oracle. Cette datation utilise les résultats futurs uniquement pour évaluer la détection. Mesurer la première alerte dans chaque épisode et signaler les alertes déjà actives. Publier le premier semestre 2025 et la sensibilité aux résultats de fin d’année manquants d’E3.

Rejouer les comptes de 4 000 USD commencés en 2021, pilote P2 brut + P4 inchangé, protection mixte indépendante, cinq positions et quantités entières, 8 et 18 pb par côté. Reproduire les courbes E1, puis comparer E10 aux deux coûts avec la référence sans réduction supplémentaire, une réduction fixe de même coefficient moyen sur les dates de signal et 100 décalages circulaires non nuls du calendrier des coefficients, sans remise, graine 20261223. Ces deux derniers contrôles sont descriptifs. Évaluer les rendements quotidiens appariés par bootstrap circulaire d’E7 à 10 000 réplications, blocs de 20 séances et sensibilités 10 et 40, correction de Holm des deux coûts sur les tests unilatéraux de supériorité. Comparer le recul maximal intrajournalier, l’exposition réalisée, les stops, les grandes hausses, le coût des faux signaux et le rebond.

Retenir E10 uniquement si, aux deux coûts, rendement supérieur à la référence et au contrôle fixe, recul maximal au moins aussi bon que la référence, moins de 5 décalages sur 100 au moins aussi rémunérateurs, et tests principaux corrigés au seuil de 5 % positifs. À défaut, archiver l’indicateur de surveillance pour la recherche. Aucun changement de production.
