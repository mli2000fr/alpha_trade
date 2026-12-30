# E64 · Quel mouvement du rang Oracle faut-il privilégier ?

Protocole du 28 décembre 2026 établi avant les simulations. Conserver le lot E49, les 198 séances et les règles de sélection et de portefeuille d’[E63](../us_e63_trajectoires_20261228/protocole.md). Seul l’ajustement de la priorité par l’évolution du rang Oracle change.

## Sept règles et quatre durées

Aucune trajectoire pour A, le témoin E62-F. Pour les règles B à G, répéter le test sur 3, 5, 10 et 20 séances, soit 25 configurations distinctes. Le chiffre après la lettre indique la durée. La comparaison principale se fait à cinq séances, durée d’E63-C. Les trois autres durées servent à apprécier la stabilité de chaque règle. Comparer les résultats à A et à B5, puis à la règle B de même durée.

Comme pour E63, utiliser à la clôture les rangs Oracle de l’univers complet. Une pente favorable correspond à une diminution du numéro de rang. On note S la pente signée E63 normalisée dans le groupe du jour. Les amplitudes non nulles sont classées par ordre croissant, ex æquo au rang moyen, divisées par leur effectif et munies de leur signe. La priorité moyenne des rangs LONG et Oracle des N candidats admissibles est réduite de (N − 1) / 4 fois la contribution suivante.

- A · Aucune contribution.
- B · S, avec bonus et pénalité. B5 doit reproduire E63-C.
- C · Partie positive de S, bonus seul.
- D · Partie négative de S, pénalité seule.
- E · Bonus C multiplié par la progression nette positive divisée par la somme des variations absolues de rang. Une progression monotone conserve le bonus complet. Un trajet immobile ou sans gain net vaut zéro.
- F · Bonus d’accélération. Couper la série en deux avec un point pivot commun, à l’indice entier durée / 2 en partant de zéro. Estimer les pentes favorables par moindres carrés dans chaque partie. Si la première est positive ou nulle et la seconde strictement supérieure, prendre la différence des pentes normalisée parmi les accélérations du jour. Sinon zéro.
- G · Pénalité de retournement. Si la première pente est positive et au moins égale à la médiane des premières pentes positives du jour, puis la seconde négative, retirer la force normalisée de la baisse parmi les retournements du jour. Sinon zéro.

Pour B à D conserver les exigences d’E63 sur les observations manquantes. E à G demandent la fenêtre complète. Tous les signaux manquants contribuent zéro. Aucun seuil ne dépend des performances. Pour trois séances, les demi-pentes sont deux variations entre séances consécutives.

## Contrôles prévus

Reproduire les listes, scores, valorisations quotidiennes et 150 simulations de chacun des deux témoins. Garder les mêmes 7 à 10 candidatures par soir en nombre, les mêmes pilotes P2 et P4, cinq positions au maximum, la protection mixte et les prix archivés E62. Départ à 100 000 USD, première exécution le 5 janvier 2026, dernière le 16 octobre.

Appliquer les critères E63 face à A. Exiger aux deux tarifs de 0,08 % et 0,18 % par côté une avance sur le parcours continu et chacun des redémarrages de 114 et 84 séances, un recul maximal continu au plus égal et une avance après retrait des trois premiers contributeurs réalisés de la variante des deux comptes, sans remplacement à propositions figées. À 0,08 %, exiger une majorité de résultats supérieurs sur chacun des groupes de 25 départs à date finale commune, 75 puis 45 fenêtres de 40 séances. Refaire le bilan face à B5. Contrôler aussi le retrait individuel des trois titres à 0,08 %. Mesurer l’impact sur la liste, les achats, les positions clôturées et les titres écartés. Les fenêtres se chevauchent et ces dates ont déjà été étudiées. Pas d’activation automatique.
