# E76 · Combinaison de C5 + E71-D et B5 + E68-C

Protocole du 29 décembre 2026 fixé avant le calcul. Recherche locale sur les mêmes archives E49 qu’[E75](../us_e75_mois_20261228/README.md). Le capital total au départ est de 100 000 USD. Aucune modification du batch ni des portefeuilles virtuels.

## Règles

Les deux pilotes émettent leurs propres propositions. Deux comptes autonomes de référence de 100 000 USD, C5 + E71-D et B5 + E68-C, fournissent les performances observées pour décider. Ils ne financent pas les comptes combinés. Chaque combinaison détient deux poches initiales de 50 000 USD. Les règles suivantes déterminent la cible de C5, le reste allant à B5.

- A cible 50 % en permanence.
- B observe les cinq dernières séances clôturées. Si C5 a un rendement supérieur à B5, augmenter sa cible de cinq points. Sinon la baisser de cinq points, avec maintien en cas d’égalité. Bornes de 25 % à 75 %.
- C compare les rendements sur 5, 10 et 20 séances. Chaque horizon vote +1 pour C5, −1 pour B5 ou 0 pour une égalité. La cible souhaitée vaut 50 % plus 20 points multipliés par la moyenne des votes. L’approche est limitée à cinq points par séance, entre 30 % et 70 %.
- H conserve ses deux poches sans transfert. Il permet de mesurer l’intérêt du rééquilibrage lui-même.

B et C gardent la cible de 50 % tant que l’historique requis est incomplet. Les rendements des comptes de référence sont nets de frais. Pour une séance donnée, tous les signaux et les valeurs de répartition s’arrêtent à la clôture précédente.

## Exécution

À chaque début de séance, un transfert interne gratuit de liquidités disponibles vise la cible. Aucun titre vendu de force et aucune avance sur les dividendes. La cible peut donc être temporairement inaccessible. Mesurer l’écart de poids, les montants transférés et le nombre de jours contraints. Les transferts ne sont pas des gains. Ajuster proportionnellement l’historique de capital de chaque protection afin de conserver les rendements passés. Les titres, les quantités, les stops, les dividendes, les compteurs et les confirmations restent propres à chaque poche.

Rejouer les actions entières avec le moteur à cinq minutes, cinq places par poche, frais de 0,08 % puis 0,18 % par côté. Agréger simultanément les deux valeurs à chaque barre pour le recul et additionner les expositions par titre pour mesurer le chevauchement en clôture. Les deux poches peuvent acheter le même titre. Calculer aussi, à titre purement descriptif, la combinaison mathématique quotidienne des rendements des comptes autonomes aux poids exacts, sans coût supplémentaire de rééquilibrage et sans arrondi.

## Parcours et critères

- Parcours entier de 198 séances du 5 janvier au 16 octobre 2026, puis mesure des 84 dernières séances à compter du 18 juin en conservant le parcours propre à chaque compte.
- Test principal sur ces 84 séances avec départ commun pour A, B et C. Les trois ont suivi A jusqu’au 17 juin inclus. B et C démarrent ensuite de 50 % et utilisent les rendements déjà observés des deux références. Recalculer chaque décision ultérieure. Comparer les soldes et les reculs à partir de la clôture du 17 juin. Refaire le test en imposant A pendant un seul mois à tour de rôle puis reprendre progressivement depuis 50 %. Juin et octobre sont partiels.
- Redémarrage en liquidités le 18 juin avec historiques de pilote et de compte remis à zéro. Répéter sur quinze fenêtres de 40 séances, départs d’indices 60 à 158 par pas de sept, comme calendrier de sensibilité. Les fenêtres se chevauchent.
- Pour retenir une allocation dynamique en observation, exiger aux deux tarifs un solde strictement supérieur à A sur le départ commun et le redémarrage de juin, avec au plus un point de recul supplémentaire, une majorité stricte des 15 fenêtres en solde face à A et le maintien de l’avantage en solde après chaque suspension mensuelle du départ commun. Décrire séparément le résultat de A face aux deux comptes autonomes et à H. Ne pas sélectionner un nouveau réglage à partir de ces résultats.
