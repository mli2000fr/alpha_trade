# E79 · Reclasser les LONG à budget constant

Plan du 29 décembre 2026 établi avant les nouveaux replays. Prolongement d’[E78](../us_e78_fiabilite_20261229/README.md) sur les archives E49 de janvier à octobre 2026. La période et les grands gagnants ont déjà été étudiés. Aucun entraînement, ordre, changement du batch ou activation de portefeuille.

## Candidats et allocation

Le témoin A utilise les dix premiers scores LONG bruts parmi les 179 candidats Oracle, suivis du seuil strict de 50 % et d’une AUC de calibration au moins égale à 0,50. Pour B à E, élargir le rang initial à vingt, conserver les deux mêmes filtres bruts, puis sélectionner exactement autant de titres que A chaque soir. Ne pas imposer à nouveau le seuil de 50 % aux probabilités corrigées. Ajouter le témoin F d’[E62](../us_e62_top_long_20261228/README.md), qui a accès au même groupe élargi et combine les rangs Oracle et LONG. Il aide à distinguer le bénéfice du reclassement de celui de l’élargissement.

Chaque critère remplace uniquement le classement de présélection. Le pilote conserve ses variables d’origine, notamment la probabilité brute, le modèle d’espérance existant, le classement T3, P2 recalculé dans la liste et P4. Les égalités sont départagées par le rang LONG initial puis le rang Oracle et le symbole. Aucun remplissage après le contrôle des 60 rendements.

- **A · Per Symbol habituel.** Reproduire la liste E49 et les soldes E62-A.
- **B · Probabilité mutualisée.** Appliquer la correction E78 par tranche de dix points de score. Sur les 60 dernières séances de résultats échus, ajouter au score brut la somme des écarts entre résultat binaire et probabilité des autres titres de la tranche, divisée par leur effectif augmenté de vingt. Borner entre zéro et un.
- **C · Trajectoires.** Calculer cette probabilité sur 5, 10, 20 et 60 séances de disponibilité, puis prendre leur moyenne. Chaque horizon pèse un quart. En l’absence de pairs, le score brut fait office de référence.
- **D · Espérance nette.** Pour la probabilité de C, multiplier la probabilité de réussite par le gain net moyen des gagnants et ajouter la probabilité d’échec multipliée par la perte nette moyenne signée. Estimer les montants à partir des pairs de même tranche et même tiers de volatilité sur 60 séances. Stabiliser chaque moyenne avec vingt observations fictives à la moyenne correspondante de tous les autres titres Oracle. Sans historique de la classe, utiliser +5 % ou −5 %. Sans volatilité, utiliser la tranche seule.
- **E · Protection des grands gagnants.** Conserver parmi les candidats de A les deux qui ont la plus forte probabilité estimée de gain net d’au moins 20 %, puis compléter par D sans doublon. Estimer cette probabilité par le taux des mêmes pairs que D, stabilisé par vingt observations à la fréquence de l’ensemble des autres titres. En absence de résultat, utiliser zéro. Aucun symbole connu après coup n’est imposé. Protection de candidature uniquement, sans priorité d’achat forcée.

Ces estimations utilisent tous les candidats Oracle ayant un score E49, en excluant toutes les observations du titre courant. Les résultats d’un signal de clôture entrent dans les calculs onze séances plus tard. Les seules cibles sont celles d’E78 avec stop de 5 %, frais du modèle de 0,08 % par côté et horizon de dix séances. Les deux tarifs du portefeuille utilisent les mêmes prévisions.

## Exécution et vérifications

Capital initial de 100 000 USD, cinq places, actions entières, deux hypothèses de frais de 0,08 % et 0,18 % par côté. Reprendre le moteur historique E62 avec son pilote et sa protection mixte, les stops, les dividendes, les cours à cinq minutes et le contrôle des discontinuités. Vérifier les trajectoires des témoins A et F. Les décisions préparées à la clôture précèdent l’exécution à l’ouverture suivante.

1. Rejouer les 198 séances du 5 janvier au 16 octobre 2026. Mesurer aussi séparément les 114 premières puis les 84 suivantes en conservant les positions.
2. À la clôture du 17 juin, reprendre le parcours A pour chaque variante puis appliquer la nouvelle sélection dès le signal du 17, pour une première exécution le 18 juin. Conserver l’historique du pilote et celui du compte. Comparer à un redémarrage en liquidités le 18 juin. Les corrections de probabilités sont des informations de marché déjà disponibles, conservées même lors d’un redémarrage.
3. Répéter sur quinze fenêtres de quarante séances avec départ en liquidités aux indices 60 à 158 par pas de sept. Les fenêtres se chevauchent.
4. Compter la conservation des dix meilleurs signaux historiques repérés dans E78, leurs achats exacts, les positions déjà détenues et les profits des lots clôturés. Vérifier les gagnants réellement réalisés de A. Tester la dépendance aux trois titres les plus rentables du témoin en bloquant leurs nouvelles entrées dans le compte suiveur pour tous les bras, sans remplacement ni modification des pilotes. Ce dernier diagnostic est rétrospectif.

Pour envisager un suivi, exiger aux deux tarifs un solde strictement supérieur à A sur le parcours entier, le départ commun et le redémarrage de juin avec au plus un point de recul maximal supplémentaire, au moins huit victoires sur quinze fenêtres face à A et un solde supérieur à A lors du retrait des trois titres. Comparer également à F sur le parcours entier et les deux départs de juin pour juger de la valeur ajoutée face à une règle simple déjà disponible. Pas de déploiement automatique.
