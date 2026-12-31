# E61 · Avant ou après le filtre LONG ?

Protocole avant les simulations du 28 décembre 2026. Lot E49, signaux du 2 janvier au 15 octobre 2026 et exécutions du 5 janvier au 16 octobre. Les dates ont déjà servi à d’autres recherches. Aucune intervention sur les comptes ou les modèles. Conserver le nombre K de titres retenus par E49 le soir même (7 à 10). Univers Oracle de 179 titres, score Per Symbol disponible et AUC de calibration ≥ 0,50. L’Oracle seul ne suffit pas à calculer les entrées du pilote sur les titres sans modèle.

- A. Reprendre exactement la sélection E49 scellée, avec ses seuils et son ordre de filtrage.
- B. Dans le groupe ayant une probabilité LONG supérieure à 50 %, prendre les K meilleurs rangs moyens Oracle et LONG à parts égales.
- C. Même combinaison, en autorisant aussi les scores de 50 % ou moins. Les rangs sont calculés dans la population admissible de chaque règle.
- D. Conserver les K − 2 premiers titres de A par score LONG. Réserver les deux dernières places aux deux meilleurs rangs Oracle absents de A, sans seuil de probabilité.
- E. Même remplacement, avec zéro place en régime normal, une en régime dégradé et deux en régime inversé. Recalculer les régimes E60 à partir des modèles E49 uniquement, avec les mesures à 1, 3 et 11 séances et un départ sans historique.
- R. Contrôle supplémentaire reprenant directement E60 progressive. Sélection A en régime normal, C en régime dégradé, puis 75 % de poids pour Oracle et 25 % pour LONG en régime inversé.

Tous les ex æquo sont départagés par rang Oracle puis symbole. Le remplacement change la liste de candidats, sans obligation d’achat. Recalculer l’espérance de gain et les priorités P2 du lot E49, la dégradation P4 propre à chaque liste, la protection mixte et les positions de chaque compte. Appliquer le contrôle des 60 rendements d’E54 et figer les propositions avant l’ouverture. Aucun remplacement après le contrôle de prix.

## Tests prévus

Comparer à capital initial de 100 000 USD avec 0,08 % puis 0,18 % de frais par côté. Refaire les périodes de 114 et 84 séances avec départ en liquidités. Vérifier la reproduction de la référence E54 à un pilote, positions entières et valorisation en séance. Refaire les 25 premiers départs possibles avec la même date finale et 40 séances glissantes à l’intérieur de chaque période. Comparer les résultats à dates identiques. Mesurer les grands gagnants (rendement net réalisé d’au moins 15 %), les nouveaux titres et les candidats sous le seuil. Contrôler l’effet du retrait des trois premiers contributeurs réalisés de chaque variante et de la référence en retirant les mêmes titres des propositions, sans remplacement.

Pour envisager un suivi virtuel, exiger un gain face à A aux deux tarifs en continu et sur les deux périodes, sans recul maximal accru en continu, une majorité de départs favorables sur 25 et dans chacune des séries glissantes et un avantage persistant sans les trois premiers contributeurs de la variante. Ces seuils ne suffisent pas à justifier une intégration dans le batch. Les fenêtres se chevauchent et ces données ne constituent pas une validation prospective.
