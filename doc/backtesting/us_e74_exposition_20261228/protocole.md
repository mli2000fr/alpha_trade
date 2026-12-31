# E74 · Comparer la protection à une réduction uniforme des achats

Plan du 28 décembre 2026 rédigé avant le calcul des nouveaux témoins. Comparaison principale C5 avec E71-D, contrôle complémentaire B5 avec E68-C. Ce sont deux sélections distinctes du modèle E49. Les parcours historiques dynamiques sont connus depuis [E72](../us_e72_progression_20261228/README.md) et [E73](../us_e73_duos_20261228/README.md). Les témoins sont calculés sans utiliser de donnée future, hors diagnostics explicitement rétrospectifs. Aucun changement de portefeuille virtuel, de modèle ou de batch.

## Parcours et comparaisons

100 000 USD le 5 janvier 2026. Cinq places. Frais de 0,08 % et 0,18 % par côté. Le 17 juin à la clôture, dupliquer le compte dynamique, ses titres, ses quantités, ses stops, sa trésorerie, ses dividendes à recevoir et sa protection mixte. Chaque copie suit les mêmes propositions à partir du 18 juin pendant 84 séances jusqu’au 16 octobre. Conserver les règles de sortie. Seul le montant des nouveaux achats change. Chaque copie actualise sa protection mixte. Recalculer le recul maximal à partir du capital au début de la comparaison, sans réinitialiser les décisions.

- D conserve la règle dynamique. N rétablit la taille habituelle et F90 applique 90 % de chaque proposition. La protection mixte s’applique ensuite dans tous les cas.
- H conserve un coefficient uniforme choisi à la clôture du 17 juin. Sur les 114 séances écoulées, comparer l’exposition effective de D à celle des comptes ayant appliqué depuis janvier des coefficients constants de 50 % à 100 % par pas de 1 point. Retenir la plus proche, avec priorité au coefficient inférieur en cas d’égalité.
- R répète le même choix tous les 20 jours de bourse à partir du 18 juin sur les 60 séances précédentes, sans inclure le jour d’application. Le compte conserve ses positions. Les historiques d’exposition proviennent des comptes de référence continus. L’exposition est la moyenne des valeurs des titres détenus divisées par la valeur du compte à chaque observation du simulateur.
- Refaire séparément la comparaison sur un départ en liquidités le 18 juin, avec le pilote redémarré comme dans E72. Les calibrages H et R restent ceux des comptes historiques. Publier aussi les résultats depuis janvier des comptes habituels, dynamiques et à 90 %.

Tester la stabilité sur 15 départs espacés de sept séances, de la séance d’indice 60 à 158 inclus, sur 40 séances chacun en repartant du compte dynamique existant. H utilise toutes les séances antérieures et R les 60 dernières. Une égalité ne vaut pas une victoire. Les fenêtres se chevauchent.

## Diagnostics après calcul

Rejouer les coefficients fixes de 50 % à 100 % depuis le même état au 17 juin et retenir le plus proche de l’exposition effectivement observée sur les 84 séances. Ce choix utilise la période évaluée et sert uniquement à contrôler le niveau de risque. Pour étudier le calendrier des décisions, décaler circulairement la suite des multiplicateurs dynamiques d’une proposition à la fois sur les 84 séances. Conserver leur distribution, les titres et les dates des propositions, recalculer la protection mixte. Ces décalages ne sont pas exploitables en direct. Comparer les résultats à moins d’un point d’écart d’exposition, indiquer l’effectif et ne pas traiter le rang comme une probabilité.

## Critères

Pour conclure à un avantage historique de la modulation, exiger sur le parcours poursuivi, aux deux tarifs, un solde strictement supérieur à H et R avec au plus un point de recul maximal supplémentaire, puis une majorité stricte des 15 fenêtres face à chacun. Exiger aussi un solde supérieur au témoin fixe rétrospectif avec un écart d’exposition d’au plus un point et au plus un point de recul supplémentaire. Les comparaisons à N, F90 et aux décalages sont descriptives. Distinguer une piste à observer en parallèle d’une stratégie validée. Les mêmes archives ont servi à sélectionner les pistes.
