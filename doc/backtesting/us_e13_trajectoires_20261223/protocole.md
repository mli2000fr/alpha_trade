# E13 — Trajectoires individuelles avant un achat LONG

Protocole avant mesure. Historique local déjà étudié, sans nouvelle collecte. L’objectif est de mesurer l’information supplémentaire de la chronologie et son effet sur les entrées réellement possibles de B29. Les horizons sont des comparaisons, sans recherche du meilleur après coup.

## Échantillon et chronologie

Reprendre les 1 790 actions et les panneaux E9 depuis 2015. Calculer à la clôture t les variables pour les séances terminées. Les actions partagent le même modèle, sans identifiant individuel. Exiger les mêmes 60 séances de variables valides pour toutes les comparaisons et exclure les ruptures, barres synthétiques, volumes nuls et variations absolues de 80 % ou plus. Les lignes indisponibles restent à taille pleine dans la simulation. Les résultats futurs ne conditionnent jamais la production d’un score.

Entrée à l’ouverture J+1, premier stop de 5 % exécuté au plus bas de l’ouverture et du seuil, sinon vente à l’ouverture J+11. Vérifier le gain contre E9. Six réponses communes à échéance J+11, même pour les stops précoces. Stop touché d’ici J+1, J+2 ou J+3, ouverture sous le stop entraînant au moins 7 % de perte brute après achat, gain final net d’au moins 15 %, rendement net à 8 pb par côté. Le saut avant achat est une variable historique, il ne crée pas une perte sur une position que l’on n’a pas encore.

## Ce que chaque modèle peut voir

Chaque séance est décrite par l’écart à l’ouverture, le rendement ouverture-clôture, le creux depuis l’ouverture, la variation logarithmique du volume, le rendement de SPY, le rendement absolu du titre et le produit des rendements titre et marché. Utiliser les prix ajustés des archives, contrôler les divisions connues, borner les variations de prix à ±30 % et les variations logarithmiques du volume à ±3 pour les variables.

- Jour seul. Les sept mesures à t. La clôture et le volume précédents servent de bases aux variations.
- Résumés à 5, 10, 20 ou 60 séances. Jour seul et moyenne, écart type, minimum et maximum de chaque mesure sur la fenêtre. Ces quatre statistiques ne changent pas si les séances antérieures sont permutées.
- Trajectoires aux quatre mêmes horizons. Ajouter aux résumés chaque mesure de t−1 jusqu’à t−(h−1), dans l’ordre des décalages. Ainsi les deux variantes connaissent la journée finale.
- Deux moyennes à poids égaux des quatre horizons, résumés et trajectoires. La moyenne des trajectoires est E13 principal. Les variantes par horizon restent descriptives.

Régression ridge multi-sorties avec constante libre, standardisation et pénalité de 0,01 fois l’effectif. Borner les probabilités à [0,1] et imposer des probabilités cumulées de stop non décroissantes. Pour chaque année 2022 à 2026, apprendre une fois sur toutes les lignes qualifiées depuis le début dont l’échéance précède strictement le 1er janvier. Les seuils de taille proviennent des 10e et 25e centiles des rendements prédits sur les sélections B29 passées déjà échues depuis 2021, recalculés par le modèle de cette année. Les positions sous ces seuils reçoivent respectivement 50 % et 70 % de la cible, les autres 100 %. Pas de modification des positions détenues, aucune réallocation volontaire. Le rendement prévu synthétise l’arbitrage entre risques et potentiel. Les cinq probabilités permettent d’examiner les mécanismes indépendamment.

## Vérification

Sur les achats de référence de 4 000 USD à 8 pb et sur toutes les sélections B29, évaluer uniquement les observations comparables, y compris au T1 et T2 2025. Erreur quadratique du gain et des probabilités, AUC, gain des achats signalés, taux de stop et grandes hausses. Comparer les erreurs par date en gardant les dates sans transaction vides. Vérifier que les observations postérieures ne changent pas les prédictions historiques.

Simuler le portefeuille avec le même pilote P2 brut + P4 que dans E12, cinq places, protection mixte, quantités entières, 2021 commun puis 2022 au 1er octobre 2026, 8 et 18 pb par côté. Reproduire B29 à chaque séance. Appliquer le coefficient par titre uniquement quand le pilote l’achète. Comparer aussi à la taille uniforme de même moyenne et à 100 décalages circulaires non nuls de la suite des coefficients sur les achats du pilote, graine 20261223. Ces contrôles utilisent le calendrier complet uniquement comme témoins.

Pour retenir E13, exiger un gain significatif de précision sur le rendement des achats face au jour seul et aux résumés. Exiger aux deux tarifs un rendement supérieur à B29, au jour seul, aux résumés moyens et à la réduction uniforme, un recul maximal intrajournalier au moins aussi bon que B29, moins de cinq décalages faisant aussi bien et un avantage significatif des rendements quotidiens sur B29. Bootstrap circulaire E7, blocs de 20 séances et sensibilités 10 et 40, 10 000 tirages et Holm unilatéral à 5 % dans chaque famille de deux comparaisons. Aucun changement de production.
