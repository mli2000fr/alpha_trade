# E9 — Apprentissage partagé et corrections par action

Protocole avant estimation. Les résultats d’E7 et E8 sont déjà connus. L’historique sert à la recherche rétrospective, sans modification des ordres.

## Données

Reconstruire les 29 entrées B29 à partir des barres locales de 2015 à octobre 2026 pour les 1 790 symboles du répertoire annuel. Reprendre 2015–2021 puis ajouter chaque année suivante une seule fois. Utiliser les corrections SIP archivées et les contrôles d’identité du projet. Une rupture d’identité répertoriée sépare les effets locaux et impose une période d’exclusion. Utiliser toutes les journées qualifiées du titre, même hors des listes Oracle. Aucune sélection par présence future dans le palmarès. La liste de titres elle-même est rétrospective.

Années d’évaluation par date de signal de 2022 à septembre 2026. Pour chaque 1er janvier, sept années civiles d’apprentissage au maximum, avec dates de signal et de disponibilité strictement antérieures à la frontière. Le label vaut 1 si le gain après frais de 8 pb par côté est strictement positif. Entrée à l’ouverture J+1, premier stop de 5 % exécuté au plus défavorable du seuil et de l’ouverture, sinon sortie à l’ouverture J+11. Même échéance de disponibilité pour tous les résultats. Évaluer sur les labels E3 v2 identiques à E7 et E8. Vérifier la concordance des résultats disponibles dans les deux sources et publier la couverture.

## Modèles et validation

Témoin B29 LightGBM local archivé. Trois concurrents à mêmes entrées et même cible, régressions linéaires de probabilité régularisées, bornées entre 0 et 1 pour la prévision. Standardiser les 29 entrées avec les seules observations d’apprentissage. Les deltas manquants valent zéro, les lignes avec d’autres données non finies sont exclues. Aucune optimisation sur les années évaluées.

- Commun, un niveau de base et 29 coefficients partagés. Pénalité quadratique des pentes égale à 1 % du nombre de lignes, constante libre.
- Hiérarchique, même composante commune estimée conjointement avec trois corrections de pente par identité économique sur le rendement à cinq séances, le rapport de volatilité 20/60 et la force relative à vingt séances. Pénalité locale fixe de 252 par correction, soit environ un an de lignes pour une variable standardisée. La correction est nulle sans passé. Aucun décalage d’ordonnée propre au titre dans ce modèle.
- Individuel, une régression distincte par identité sur les mêmes 29 variables standardisées, même pénalité de 252 sur les pentes et constante libre. Sans historique, reprendre la fréquence générale. Ce contrôle sépare en partie l’architecture de la famille de modèles.

Chaque titre est aussi prédit par des modèles commun et hiérarchique privés de tout son groupe de titres. Cinq groupes déterministes par SHA-256 du symbole modulo cinq. Refaire la normalisation sans le groupe et interdire tout ajustement local aux titres exclus. Comparer les erreurs de Brier aux fréquences d’apprentissage correspondantes après Oracle par nombre d’exemples échus du titre (0–251, 252–755, 756–1 259, 1 260 et plus). Le transfert porte uniquement sur l’étage directionnel. Le filtre Oracle et l’indice de référence restent ceux du projet.

## Comparaison économique

Même K quotidien que B29, mêmes titres couverts et admissibles à l’AUC de calibration ≥ 0,50. En cas de variable absente, ne jamais remplacer un choix historique de B29. Exclure la séance de la comparaison si son panier historique est incomplet ou si les concurrents ne peuvent sélectionner K titres. Départager par rang Oracle puis symbole. Comparer après sélection les jours K positif où les quatre paniers sont mesurables. Contrôler sur les jours avec tous les candidats admissibles mesurables. Évaluer aussi la qualité des probabilités avant seuil sur les observations communes, en pondérant également les séances. Rapporter les années, le début de 2025 et son rebond.

Pour chaque concurrent, écart de rendement net moyen des K titres par date face à B29, bootstrap circulaire apparié d’E7 à 10 000 tirages sur blocs de 20 séances du calendrier (sensibilités 10 et 40). Conditions conjointes d’admission au replay P2 brut + P4 mixte, supériorité unilatérale à 5 % corrigée par Holm sur les trois comparaisons à 8 pb, écart positif à 18 pb et au moins trois années positives sur cinq. Garder les dates de résultat manquant dans le calendrier. Mesurer aussi la contribution de la personnalisation contre le modèle commun et le taux de capture des gains nets ≥ 15 %. Les diagnostics de transfert seuls ne déclenchent pas de replay.
