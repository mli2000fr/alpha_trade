# E80 · Apprendre sur plusieurs titres

Plan fixé avant l’entraînement et les résultats du portefeuille. Prolongement d’[E9](../us_e9_hierarchy_20261223/README.md) et d’[E79](../us_e79_esperance_20261229/README.md). L’historique de test a déjà servi. Expérience locale sans déploiement.

## Apprentissage

Utiliser l’univers fixe E49 de 1 788 titres. Reconstruire les 29 indicateurs directionnels sur les archives depuis janvier 2020. Apprendre sur toutes les séances exploitables, avec ou sans sélection Oracle, dont la sortie est connue avant janvier 2026. Cible binaire de gain net à dix séances, frais de 0,08 % par côté, stop de 5 %, entrée au prochain cours d’ouverture. Disponibilité à la onzième séance, y compris si le stop se déclenche avant. Écarter les cibles traversant une division recensée et les changements d’identité. Geler les deux modèles avant l’évaluation de janvier à octobre 2026. Pas de réglage sur cette période.

- A reprend Per Symbol E49 et sa présélection d’origine.
- B utilise un LightGBM unique sur les 29 indicateurs. Fixer 100 arbres, 15 feuilles maximum, 500 exemples minimum par feuille, pas de 0,05 et pénalité L2 de 10.
- C reprend B et ajoute six caractéristiques locales. Fréquence de réussite et rendement net moyen des signaux échus du titre sur 60 et 252 séances, puis moyennes sur 252 séances de sa volatilité et de sa force relative à 20 séances. Les mesures locales évoluent à chaque clôture. Les arbres restent fixes.
- D combine les rangs centiles de A et C. Comparer les AUC quotidiennes de classement sur les 20 et 60 dernières séances de résultats disponibles. Le poids de C vaut 50 % plus trois fois la moyenne des deux écarts C moins A, borné entre 20 % et 80 %. Utiliser 50 % avant dix journées évaluables. Aucun résultat de la séance en cours ne peut changer son propre classement.

## Simulation

Comparer B, C et D sur la liste Oracle admissible de chaque soir avec modèle E49 et AUC historique au moins égale à 0,50. Conserver exactement le nombre de candidats de A. Les variantes élargies ne reprennent ni le seuil brut de 50 % ni la limite des dix premiers rangs de A. Mesurer aussi X, Y, Z, versions de B, C, D limitées aux vingt premiers rangs bruts avec les filtres E79, pour distinguer l’effet du classement et celui du groupe admissible. F reprend le témoin E62-F. Départager les égalités par rang Oracle puis symbole.

Seule la présélection change. Garder les entrées E49 d’origine du pilote, recalculer P2 sur la liste retenue et conserver P4, les contrôles de cours et la protection mixte. Cinq places, actions entières, 100 000 $ et 0,08 % ou 0,18 % par côté. Refaire les scénarios E79 sur 198 séances, reprise commune du compte A et départ en espèces le 18 juin, quinze fenêtres de quarante séances et retrait rétrospectif des trois premiers contributeurs de A sans substitution. Les fenêtres se chevauchent.

Pour envisager un suivi virtuel, exiger aux deux tarifs un solde supérieur à A en continu et aux deux départs de juin sans dégrader le recul maximal de plus d’un point sur ces trois parcours, au moins huit victoires sur quinze fenêtres et un solde supérieur à A au retrait. Mesurer également le pouvoir de classement quotidien et, pour les probabilités uniquement, l’erreur quadratique moyenne sur les mêmes résultats connus. Ne pas traiter les rangs de D comme des probabilités.
