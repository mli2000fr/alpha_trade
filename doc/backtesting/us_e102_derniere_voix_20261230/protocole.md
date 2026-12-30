# E102 · Une seule proposition d’achat subsiste

Protocole défini après comptage des trajectoires et avant calcul de leurs rendements. Les archives ont déjà servi à E101. Étude descriptive sans changement de montant, aucun déploiement.

## Signaux

Une voix désigne une proposition d’achat du pilote, indépendamment de l’exécution du compte commun. Reprendre les cinq pilotes E98 et les états E101 avant l’ouverture. Exiger quatre observations consécutives du même départ. Zéro signifie qu’aucun pilote ne propose le titre ce jour-là. Les séances avant le lancement sont inconnues. Retenir tous les titres proposés par un seul pilote aujourd’hui, y compris ceux hors des cinq premiers du classement.

- Comparer les suites exactes 0 → 0 → 0 → 1, 1 → 1 → 1 → 1 et 4 → 3 → 2 → 1. Distinguer une suite de quatre propositions d’un seul et même pilote de celle où les pilotes changent.
- La dernière suite est absente dans les 139 fenêtres de 40 séances. Étudier séparément la baisse de deux voix ou plus hier à une aujourd’hui, sans condition sur les deux premières séances. Comparer les cas où le dernier pilote proposait déjà le titre hier à ceux où il vient prendre le relais. Dans ce dernier cas, distinguer son retour après une interruption de sa première apparition sur les quatre séances.
- Utiliser comme témoin principal les titres 0 → 0 → 0 → 1. Comparer aussi les baisses à tous les titres à une voix sans baisse depuis hier. Examiner séparément le sous-groupe E101 où tous les sortants ont retiré le titre de leur présélection.

## Mesure et contrôles

Horizon principal de cinq séances, contrôles à une et dix séances. Calcul de l’ouverture suivant le signal à la dernière clôture, brut, avec divisions après l’ouverture et comparaison à SPY selon E101. Écarter les horizons dépassant le parcours ou présentant un problème de cours. Le premier calcul porte sur les 139 départs de quarante séances avec dédoublonnage par date, titre et groupe. Vérifier les résultats sur le parcours de 178 séances, les quatre fenêtres disjointes, les titres classés sous alerte E96-C et les achats réellement simulés par E98-B à 0,08 % par côté. Le statut d’exécution sert uniquement au diagnostic.

Comparer les titres du même départ à la même date. Pour les demandes classées, limiter l’écart à une place. Dédupliquer les paires de titres entre départs, donner un poids égal à chaque titre étudié puis à chaque date. Pour les deux types de derniers pilotes, exiger aussi le même nombre de voix hier lors de la comparaison directe. Signaler les effectifs et les dates manquantes. Contrôler la sensibilité aux catégories changeantes entre départs, à la répétition du même symbole, au retrait d’un symbole et aux variations par blocs de dix séances. Une statistique de cours ne suffit pas à valider un portefeuille.
