# E86 · Repérer la baisse de fiabilité d’un pilote

Protocole avant simulation. Conserver les propositions d’E85, les cinq pilotes R81 à R85 préparés vingt séances avant le lancement et les voix de référence E85-A. Les soldes simulés des pilotes incluent les frais et les positions en cours. Les calculs s’arrêtent à la clôture du signal. Aucun entraînement ou accès aux marchés en direct.

## Règles

Mesurer la faiblesse relative d’un pilote en comparant son rendement net cumulé à la médiane des cinq pilotes sur chaque horizon complet. Les égalités sont neutres. La méthode suit la performance des pilotes et ne mesure pas directement l’inversion des probabilités du modèle Per Symbol.

- A garde les voix quotidiennes d’E85-A.
- B réduit l’influence d’un pilote quand son rendement est sous la médiane sur 5 et 10 séances à la fois. La pénalité disparaît dès que ce double signal cesse.
- C exige en plus une confirmation sur 20 séances et, dès que 60 séances sont disponibles, sur 60 séances également. Avant 20 séances révolues, C n’intervient pas. Avec vingt séances de préparation, le contrôle à 60 séances peut commencer à la 41ᵉ décision. Les fenêtres de quarante séances ne testent donc que la confirmation à vingt séances. Sur les trois parcours longs, ajouter un contrôle C20 qui garde uniquement la confirmation à vingt séances pour mesurer l’effet du filtre à soixante séances.
- D utilise les signaux de B. Chaque jour de faiblesse ajoute un quart de pénalité, jusqu’à quatre quarts. Chaque jour au-dessus de la médiane sur 5 et 10 séances retire un quart. Dans les autres cas, conserver le niveau acquis. Suivre cet état dès la préparation.

Une pénalité entière retire la moitié de la distance entre la voix actuelle et le plancher de 10 %. Une voix de 20 % descend ainsi à 15 %. Répartir les voix libérées entre les pilotes sans pénalité au prorata de leur marge jusqu’à 30 %. Réduire le transfert si la capacité est insuffisante. Garder les voix initiales si personne ne peut recevoir. Le portefeuille ne liquide aucune ligne sur ce seul signal.

## Évaluation

Rejouer les 139 départs d’E85 à 100 000 $ sans position, sur 5, 10, 20 et 40 séances, puis les trois parcours du 3 février, 18 juin et 29 juin au 16 octobre 2026. Frais de 0,08 % puis 0,18 % par côté. Comparer les règles à A, situer leurs résultats face au témoin sans préparation T et aux témoins externes d’E85. Les 139 fenêtres se chevauchent. Rapporter séparément les quatre fenêtres disjointes d’E85 et les 90 dates supplémentaires déjà étudiées.

Examiner le rendement des pilotes sur les cinq séances qui suivent une alerte, en le comparant à celui des autres pilotes du même jour sur le parcours le plus long. Ce diagnostic est calculé après le replay. Comparer aussi les dix meilleures opérations clôturées de A par date d’achat et symbole, la somme des pertes réalisées et les reculs maximaux.

Pour envisager un suivi virtuel, exiger aux deux tarifs un recul maximal moindre et un solde au moins égal à A sur les 178 séances, une amélioration du recul sur au moins deux des trois parcours longs, un écart médian de solde positif et au moins 70 victoires sur les 139 départs de quarante séances, sans dégrader le recul médian apparié. Exiger aussi la conservation d’au moins huit des dix meilleures entrées de A sur le long parcours. Aucune activation automatique.
