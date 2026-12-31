# E63 · Les trajectoires améliorent-elles la sélection combinée ?

Protocole du 28 décembre 2026 avant calcul des performances. L’objectif est de tester si les variations récentes du classement justifient de modifier la liste E62-F. Les dates ont déjà servi aux études précédentes. Aucun choix de paramètres selon les rendements d’E63.

## Sélection à la clôture

Conserver la population d’E62-F. Dans les 179 premiers Oracle, limiter au rang LONG initial 20 puis exiger une probabilité LONG > 50 % et une AUC disponible avant la séance ≥ 0,50. Pour N candidats admissibles, la priorité de base est la moyenne des deux rangs recalculés parmi ces N titres, le plus petit étant le meilleur. Retenir autant de titres que le top 10 E49 du jour, soit 7 à 10. Départager par rang Oracle puis symbole.

Pour chaque série, calculer une pente par moindres carrés sur les dernières séances de marché, clôture du jour incluse. Une diminution du numéro de rang est favorable, une hausse de probabilité aussi. Utiliser les rangs Oracle de l’univers complet, les rangs LONG effectivement publiés dans le groupe Oracle de 179 titres et les probabilités individuelles archivées, y compris hors de ce groupe. Ces dernières proviennent du même modèle par symbole sur toute la période. Une absence de rang LONG reste manquante. Garder les vrais espacements en séances. Exiger une fenêtre commencée dans les archives, le point du jour et au moins 60 % des observations, arrondis au supérieur. Sinon la contribution vaut zéro.

Pour éviter de favoriser une unité de mesure, classer les amplitudes non nulles des pentes en valeur absolue parmi les admissibles du jour. Diviser le rang croissant moyen par le nombre de valeurs non nulles puis rétablir le signe. Chaque contribution est comprise entre −1 et +1. Soustraire à la priorité de base la contribution multipliée par (N − 1) / 4. Les trajectoires peuvent ainsi modifier la priorité d’au plus un quart de la plage de rangs. Ces choix opérationnels sont fixés pour toutes les variantes.

- A reprend E62-F sans ajustement.
- B utilise le rang LONG sur cinq séances.
- C utilise le rang Oracle sur cinq séances.
- D bonifie seulement une progression des deux rangs sur cinq séances, à hauteur du plus faible des deux progrès.
- E utilise la probabilité LONG sur cinq séances.
- F moyenne à parts égales les trois mesures sur 3, 5, 10 et 20 séances, soit douze contributions.
- G pénalise seulement une dégradation des deux rangs sur cinq séances, à hauteur du plus petit recul en valeur absolue.

## Comparaisons

Reproduire la sélection, les scores et les 150 parcours d’E62-F. Réutiliser les archives E62 sans collecte. Conserver les règles de prix et d’alignement de SNEX, les 60 rendements, les pilotes P2 et P4, cinq positions maximum, la protection mixte et l’entrée au plus tôt à l’ouverture suivante. Recalculer les priorités pour chaque liste. Chaque redémarrage conserve l’information alors connue et repart avec 100 000 USD et un pilote neuf.

Reprendre les [contrôles E62](../us_e62_top_long_20261228/protocole.md) **face à E62-F**. Exiger une avance à 0,08 % et 0,18 % par côté sur 198 séances et sur chacune des périodes de 114 et 84 séances avec départ en liquidités, sans pire recul accru en continu. L’avance doit persister aux deux tarifs après retrait des trois premiers contributeurs de la variante dans les deux comptes, sans remplacement et à propositions figées. À 0,08 %, exiger une majorité de résultats supérieurs sur chacun des groupes de 25 départs à date finale commune, 75 puis 45 fenêtres de 40 séances. Les fenêtres se chevauchent. Mesurer aussi les changements de liste et les achats absents du témoin à la date du signal. Aucun déploiement automatique.
