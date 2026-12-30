# E108 · Trajectoire des présélections et taille des remplacements

Protocole avant simulation. Chaque portefeuille repart de 100 000 $ et reprend le classement, les demandes, les cinq places, la protection mixte, les sorties et les seuils d’E105-B. Reprendre le fonctionnement des places d’E107. Après une vente sur stop relevé, une place est conditionnelle tant que le titre aurait survécu avec le stop initial. Utiliser les places ordinaires en premier. Moduler uniquement les achats qui utilisent effectivement une place libérée en avance. Ne rejeter aucun titre sur la base de cette modulation. Appliquer le pourcentage au montant déjà calculé par E105-B avant l’arrondi en actions entières. Conserver le solde en liquidités. Un achat exécuté consomme la place.

À chaque clôture de signal, compter les pilotes R81 à R85 qui présélectionnent le titre avant de proposer des achats. Une absence vaut zéro. Une séance précédant le lancement du portefeuille est inconnue. Vérifier les dix observations contre E100 en repartant des présélections E82. Les prix de l’ouverture suivante ne participent pas au calcul du coefficient.

| Compte | Montant appliqué aux remplacements |
|---|---|
| A · E105-B | 100 % du montant prévu |
| B · Réapparition | 100 % après deux à cinq séances consécutives d’absence depuis la dernière présence, 75 % sinon |
| C · Régularité | 100 % si présent au moins cinq fois sur dix séances, 87,5 % si trois ou quatre fois, 75 % si une ou deux fois |
| D · Retour et accord | 100 % si réapparition au sens de B et davantage de pilotes que lors de la dernière présence, 87,5 % si réapparition sans progression, 75 % sinon |
| U · Contrôle de taille | 75 % quelle que soit la présélection |

Inclure la clôture du signal dans les observations. Garder 100 % si moins de sept observations pour B, D et U, ou moins de dix pour C. Pour D, comparer à la dernière présence avant la disparition évite de qualifier toute réapparition de hausse mécanique face à zéro. Les fractions, le seuil de régularité et le contrôle U constituent des choix expérimentaux.

Reproduire intégralement A, y compris les ordres et les dates des remplacements. Comparer les 139 départs sur 5, 10, 20 et 40 séances, quatre fenêtres disjointes de 40 séances et les parcours de 178, 84 et 78 séances jusqu’au 16 octobre 2026. Frais de 0,08 % et 0,18 % par côté. Reprendre les critères E105 aux deux tarifs face à A. Exiger au moins 70 victoires à quarante séances avec un écart médian de solde positif et un écart médian de recul non défavorable, un solde au moins équivalent et une baisse maximale en séance moindre sur 178 séances, un recul moindre sur deux des trois parcours longs et la conservation d’au moins huit des dix meilleures entrées de A. Comparer aussi les règles à U pour juger de la valeur de l’information.

Rejouer les cinq comptes sans les achats d’INTU du 24 février et de TSEM du 10 mars 2026 sur les mêmes départs et aux deux tarifs. Vérifier également l’exclusion de ces deux titres sur toute la période de 178 séances. Recalculer les portefeuilles après exclusion sans changer les présélections des pilotes. Les fenêtres se chevauchent et ces archives ont déjà servi aux études précédentes. Aucun déploiement.
