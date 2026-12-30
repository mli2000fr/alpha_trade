# E96 · La dispersion entre les cinq pilotes annonce-t-elle un recul ?

Protocole fixé avant replay. Reprendre les cinq comptes pilotes frais de chaque départ d’E87 et la règle A d’E95 (E91-C). Ne modifier ni les propositions des pilotes, ni le classement, ni les sorties. Les seules décisions expérimentales portent sur la taille des nouveaux achats. Les variations ultérieures du portefeuille peuvent modifier les achats effectivement réalisables. Aucune activation dans le batch ou les comptes virtuels.

## Hypothèse et règles

La dispersion est l’écart en points de rendement entre le meilleur et le moins bon des cinq pilotes sur les cinq dernières séances clôturées. Après dix séances, déclencher une alerte si un pilote gagne, un autre perd et l’écart atteint au moins cinq points. Ce seuil rond est une hypothèse exploratoire, sans calibration sur les soldes. Aucun calcul n’utilise le cours de l’ouverture à venir. Les positions existantes ne sont pas allégées par l’alerte.

- A conserve E91-C.
- B réduit les demandes d’achat de A de 25 % chaque jour d’alerte.
- C applique cette réduction si l’alerte est présente et l’écart supérieur à celui du bloc précédent de cinq séances, sans chevauchement.
- D applique la même réduction en cas d’alerte alors que le capital total des pilotes est stable ou en hausse sur cinq séances. C’est le test d’anticipation avant une baisse collective.
- U réduit uniformément de 5 % dès la onzième décision, indépendamment de la dispersion. Ce témoin mesure l’effet d’une prudence permanente, sans garantir la même exposition.
- R reprend E87-B, le compte virtuel de référence.

## Évaluation fixée avant le calcul

1. Sur le parcours principal, comparer le rendement de A dans les cinq séances suivantes, la fréquence d’une perte et celle d’un recul d’au moins 2 % à une clôture par rapport au solde du signal. Exiger une fenêtre future complète. Comparer D uniquement aux journées sans alerte avec capital des pilotes stable ou en hausse. Examiner aussi 1 et 10 séances, et les premiers signaux espacés d’au moins un horizon. Regrouper les autres départs par date pour limiter les répétitions. Ces comparaisons sont descriptives.
2. Rejouer les 139 départs d’E95 avec 100 000 $ et des frais de 0,08 % puis de 0,18 % par côté. Vérifier les trajectoires A et R, le calendrier des pilotes, les coûts et les quantités. Comparer les résultats à 5, 10, 20 et 40 séances, quatre fenêtres disjointes de 40 séances, puis 178, 84 et 78 séances jusqu’au 16 octobre 2026. Vérifier les achats et la dépendance aux dates répétées.
3. Conserver les critères d’E95 face à A aux deux tarifs. Exiger un solde au moins équivalent et une moindre baisse maximale en séance à 178 séances, un recul moindre sur deux des trois parcours longs, au moins huit des dix meilleures entrées de A conservées et 70 victoires sur 139 départs à 40 séances avec gain médian positif et sans dégradation médiane du recul. Comparer aussi les règles à U et R. Les fenêtres se chevauchent sur des dates déjà explorées. Aucune validation indépendante.
