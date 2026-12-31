# E59 · Protocole avant mesure

Question principale. Le score de confiance permet-il de distinguer, parmi les sélections LONG du modèle par titre, les prévisions qui font mieux que la fréquence de hausse observée en calibration ? Une baisse générale du marché et une perte de compétence du modèle sont deux phénomènes différents.

Utiliser le lot B29 historique pour couvrir 2024 et les changements annuels. Observer 2021 avant le test de janvier 2022 à septembre 2026. Pour les décisions du soir J, seuls les résultats échus au plus tard à la clôture J sont disponibles, soit onze séances après la sélection. Les variables de trajectoire et de distance sont connues à J. Conserver les données de sélection du lot historique. Écarter EXPI et SATS des achats dans tous les comptes principaux pour éviter notamment le doublon EXPI/AGNT. Le pilote historique reste figé. Refaire le calcul sans exclusion en sensibilité.

## Quatre dimensions équipondérées

Chaque composante varie de 0 à 100, avec 50 comme valeur neutre. Paramètres choisis pour l’expérience, sans optimisation. Le score est un indice relatif et non une probabilité de réussite.

1. Compétence individuelle. Sur les fenêtres de 20 et 60 séances, prendre la différence entre les erreurs quadratiques de la fréquence de calibration et du modèle LONG. Pondérer à 1 les observations de la version courante et à 0,25 les autres versions du même titre. Ajouter 20 observations neutres. Pour chaque horizon, appliquer 50 + 50 × tanh(différence / 0,02), puis prendre la moyenne.
2. Compétence collective. Moyennes sur les dix derniers paniers échus de l’avantage des dix premiers sur les dix derniers, de l’écart de la sélection LONG face à Oracle, et du gain en erreur quadratique sur tout le groupe. Même transformation avec échelles respectives de 1 point, 1 point et 0,01. Exiger six observations sur dix par mesure.
3. Trajectoire. Variation du score LONG sur 3, 5, 10 et 20 séances dans la même version. Même transformation avec une échelle de 5 points de probabilité.
4. Environnement. Mesurer les distances des variables du titre et du marché aux centres des plages d’entraînement archivées par E15. Inverser le rang centile de chaque distance parmi les candidats Oracle des années antérieures. Faire la moyenne. Toute mesure manquante est neutre.

## Critères et tests

- Test principal sur les sélections échues. Comparer les groupes de confiance ≥ 60 et < 40 sur le gain en erreur quadratique, à poids égal entre les séances de chaque groupe. L’intervalle à 95 % de l’écart doit être positif, avec au moins 30 dates dans chaque groupe. Rééchantillonner 2 000 séries par blocs contigus de 40 séances. Contrôler aussi les rendements relatifs à Oracle, les rangs au sein de chaque journée et les changements de version.
- Dater l’alerte collective lorsque la moyenne quotidienne de confiance passe sous 40 sur trois séances consécutives. Vérifier la période du 27 novembre 2024 au 8 avril 2025, déjà connue. Cette alerte est descriptive et ne modifie pas les achats.
- Comptes indépendants de 100 000 USD au premier signal de 2022. Barème de 0 %, 25 %, 50 %, 75 %, 100 % aux seuils 20, 40, 60 et 80. Montant avant protection mixte. Pas de remplacement. Comparer aux tailles fixes de 100 %, 75 %, 50 %, à la version inversée et aux retraits d’une dimension. Tester 8 et 18 points de base de frais par côté. Contrôler la chronologie par 40 permutations des tailles à l’intérieur de chaque trimestre à 8 points de base.
- N’envisager un suivi que si le critère de compétence passe et si le capital dépasse B29 et la demi-taille aux deux tarifs sans recul supérieur à B29, avec un résultat supérieur à au moins 38 des 40 permutations. Toute conclusion reste rétrospective.
