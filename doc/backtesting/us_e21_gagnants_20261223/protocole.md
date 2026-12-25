# E21 — Repérer les grands gagnants parmi les signaux LONG

Protocole avant entraînement. Étude rétrospective sur les archives locales. La période difficile de 2024–2025 et les expériences précédentes sont connues. Aucune modification du pipeline, aucun ordre, aucune collecte externe.

## Cibles et calendrier

Reprendre les candidats Oracle ayant un score LONG dans E14 depuis 2021. Une décision à la clôture T entre à l’ouverture T + 1. Stop à 5 % pendant dix séances, exécuté à l’ouverture si le marché passe directement sous le stop. Sinon sortie à l’ouverture T + 11. Toutes les étiquettes sont disponibles à T + 11, y compris les stops précoces. Frais théoriques de 8 pb par côté. Vérifier la concordance avec les rendements nets, les gains de 15 % et les stops à trois séances d’E14.

Neuf classifications binaires mutualisées entre tous les titres. Quatre probabilités de conserver au moins 5, 10, 15 et 25 % nets à la sortie. Quatre probabilités de pouvoir atteindre les mêmes seuils nets avant la sortie, sans changer les ventes. Une probabilité de déclenchement du stop pendant les dix séances. Un franchissement peut précéder un stop. Le jour d’un stop, si le plus haut franchit un seuil et si l’ouverture ne l’atteignait pas, l’ordre des événements est inconnu. Retenir la borne prudente, publier la borne favorable et leur écart. Exclure les plus hauts après une sortie à l’ouverture. Inclure l’ouverture de T + 11 uniquement pour les survivants.

## Apprentissage et comparaisons

Rejouer les années 2022 à 2026 avec des modèles LightGBM E14 de paramètres fixes, sans identifiant du titre. Chaque 1er janvier, apprendre sur les seuls signaux valides et échus avant ce jour. Comparer les 195 variables de trajectoire E14 à un témoin de 11 variables du jour avec les mêmes scores Oracle et LONG. Comparer à la fréquence historique de chaque cible sur les sélections LONG échues. Les prévisions sont limitées par le seuil immédiatement inférieur pour respecter l’ordre des probabilités. La probabilité de toucher un seuil doit être au moins égale à celle de le conserver. Les prévisions manquantes ne provoquent aucun déplacement.

Mesurer sur les sélections et sur les achats B29 à 8 pb la fréquence, la moyenne prévue, l’erreur quadratique de probabilité (Brier), la précision moyenne sur la courbe précision-rappel et l’aire sous la courbe ROC. Examiner en priorité la cible de gain net conservé de 15 %, les dates où plusieurs choix sont possibles, les résultats annuels, la concentration des grands gains, les trajectoires précédant les gains et les erreurs sur les stops. Les rendements des signaux se chevauchent.

## Portefeuille

B29 conserve les filtres Oracle et LONG, les règles de risque, cinq places, tailles P2 brut + P4, quantités entières, sorties et protection mixte. Dans la liste finale, E21 classe par un score de priorité égal à 5 × P(gain net ≥ 5 %) + 5 × P(≥ 10 %) + 5 × P(≥ 15 %) + 10 × P(≥ 25 %) − 5 × P(stop). Ce résumé par tranches ne représente pas une prévision exacte de rendement. Comme E19, combiner 60 % du rang B29 et 40 % du rang du score, conserver B29 à égalité, hors données valides et en l’absence de classement T3. Les prix de sortie restent inchangés.

Comparer à B29, au même score avec les variables du jour, à la probabilité de conserver 15 % seule, à celle de toucher 15 % seule, au score des quatre gains sans pénalité et à la seule minimisation du risque de stop. Mesurer aussi les substitutions directes chaque matin à portefeuille B29 identique. Rejouer les comptes indépendants depuis 4 000 USD en 2021, interventions de janvier 2022 au 1er octobre 2026, 8 et 18 pb par côté. Comparer à 100 permutations du rang E21 entre titres classables de la même date. Distinguer les résultats de position réellement simulés, y compris les frais et les ajustements, des cibles standardisées. Décrire décembre 2024, les deux premiers trimestres 2025, la baisse du 27 novembre au 8 avril et le rebond du 8 avril au 30 juin.

## Décision

Exiger au moins 50 dates de substitutions directes et au moins autant de positions clôturées avec 15 % nets ou plus que B29 à chaque tarif. Le solde E21 doit dépasser B29, le score du jour et la cible 15 % conservée seule, sans aggraver le recul maximal intrajournalier de B29 et à moins de deux points d’exposition moyenne de B29. Exiger moins de cinq permutations par tarif aussi rémunératrices ou meilleures. Vérifier un avantage significatif du Brier par date d’achat B29 sur la cible conservée de 15 % face au témoin du jour et à la fréquence historique. Vérifier aussi un avantage significatif du rendement journalier face à B29 et au score du jour aux deux tarifs. Bootstrap circulaire E7, 10 000 tirages de blocs de 20 séances et sensibilités 10 et 40, correction de Holm à 5 % séparément sur les deux tests prédictifs et les quatre tests de rendement. Les analyses complémentaires sont descriptives. Aucun ajustement des paramètres après calcul.
