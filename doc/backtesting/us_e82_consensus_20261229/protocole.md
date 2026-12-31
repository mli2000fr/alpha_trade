# E82 · Consensus de cinq répartitions

Plan fixé avant le calcul des nouveaux classements. Étude locale, sans publication dans les comptes ni dans le batch. La période historique a déjà servi dans [E81](../us_e81_familles_20261229/README.md). Le tirage 81 a été remarqué pour son bon parcours. Ne privilégier aucun tirage.

## Règles

Réutiliser les 30 modèles LightGBM d’E81, soit six modèles pour chacune des cinq répartitions 81 à 85. Pour chaque titre, lire un score par répartition dans son groupe. Les cinq modèles consultés partagent une partie de leurs données d’entraînement. Les résultats d’entraînement sont tous connus avant 2026.

- A reprend le modèle commun E80-B, référence principale.
- B moyenne les cinq probabilités à parts égales.
- C en prend la médiane.
- D attribue une voix à un titre par modèle qui le place dans les 20 % de tête de la séance, arrondis au supérieur. À égalité, départager par le rang Oracle puis le symbole. Le score de D est la demi-somme de la part de voix et du rang centile de la probabilité B, le meilleur titre ayant le centile 1.
- E reprend D et ajoute un quart de la progression moyenne de la part de voix. Pour chacun des horizons 5, 10 et 20 séances précédentes, comparer le niveau du jour à la moyenne des niveaux passés du même titre. Exiger une fenêtre calendaire complète et la présence du titre pendant au moins la moitié des séances, arrondie au supérieur. Les absences ne valent pas zéro voix. Une fenêtre insuffisante apporte une variation nulle. Chaque horizon pèse un tiers.
- F reprend la liste Per Symbol E49. Rejouer aussi les cinq répartitions R81 à R85 séparément pour distinguer l’effet du consensus de celui d’un tirage chanceux.

Conserver la population Oracle admissible et les quotas d’E81, soit 1 893 candidatures par portefeuille. Départager chaque score par rang Oracle puis symbole. Aucune issue future n’entre dans les votes. Mesurer aussi la corrélation des rangs entre modèles et le nombre de candidats communs.

## Rejeu et décision

Du 5 janvier au 16 octobre 2026, 198 séances avec 100 000 $ et cinq positions maximum. Moteur historique E80, P2 recalculé sur le groupe retenu, P4 et protection mixte conservés. Frais de 0,08 % et 0,18 % par côté. Vérifier la concordance des parcours continus A, F et R81 avec les archives. Le pilote utilise toujours les variables E49 en aval.

Comparer les départs du 18 juin en espèces et avec les positions du modèle commun A du 17 au soir. Ajouter quinze fenêtres de quarante séances avec départ en espèces décalé de sept séances et un retrait des trois plus gros contributeurs réalisés de A sans substitution. Conserver les trajectoires des votes disponibles au signal même quand le portefeuille redémarre.

Pour envisager un suivi de B à E, exiger aux deux tarifs un solde supérieur à A et F sur le parcours entier, les deux départs de juin et le retrait, au plus un point de recul maximal supplémentaire sur les trois parcours principaux et huit victoires sur quinze fenêtres au minimum face à chaque témoin. Comparer spécifiquement D à B pour le vote, E à D pour les trajectoires. Les fenêtres se chevauchent. Aucun déploiement automatique.
