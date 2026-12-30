# E105 · Remonter le stop des positions gagnantes après cinq séances

Protocole avant simulation sur les archives E104. Reproduire le témoin E98-B et la sortie à l’ouverture après dix séances complètes. Toutes les positions démarrent avec le stop initial à 5 % sous le prix d’achat. Un titre encore détenu après la cinquième séance devient admissible si sa clôture quotidienne dépasse strictement le prix d’achat, avant frais. Les gains constatés plus tard ne déclenchent aucune intervention.

| Compte | Seuil à partir de la sixième ouverture en cas de gain |
|---|---|
| A · E98-B | Stop initial inchangé |
| B | 97,5 % du prix d’achat |
| C | Prix d’achat |
| D | Prix d’achat plus la moitié de la hausse à la cinquième clôture |

Arrondir au centime comme dans le moteur, sans abaisser le seuil. Une seule révision par position. Aucun effet rétroactif sur les cinq premières séances. Si une barre de cinq minutes ouvre au-dessous du seuil, la vente simulée a lieu à son ouverture. Conserver la priorité à l’échéance au début de la onzième séance. L’écart d’ouverture, les frais et les éventuels ajustements de la protection mixte peuvent conduire à une perte même pour C ou D.

Reprendre sans changement les demandes des pilotes, le classement, la taille initiale et les cinq places. Les comptes ont chacun 100 000 $ et évoluent indépendamment. Les entrées réelles peuvent diverger après la première vente différente. Aucun changement de production.

## Évaluation

Comparer les 139 départs sur 5, 10, 20 et 40 séances, quatre fenêtres disjointes et les parcours de 178, 84 et 78 séances jusqu’au 16 octobre 2026. Frais de 0,08 % et 0,18 % par côté. Reprendre les critères E104 aux deux tarifs. Exiger au moins 70 victoires sur 139 départs à quarante séances avec un écart médian de solde positif et un écart médian de recul non défavorable, un solde au moins équivalent et une baisse maximale en séance moindre sur 178 séances, un recul moindre sur deux des trois parcours longs et la conservation d’au moins huit des dix meilleures entrées de A sur 178 séances.

Auditer les seuils et les prix d’exécution sur les barres intrajournalières. En complément des portefeuilles, comparer les prix de vente sur les mêmes entrées du témoin en maintenant les titres et les dates d’achat fixes. Distinguer les pertes évitées, les gagnants écourtés et le résultat des entrées propres à chaque portefeuille. Le diagnostic à entrées fixes ne réinvestit pas l’argent libéré. Signaler les positions encore ouvertes, le chevauchement des fenêtres et la réutilisation des données déjà étudiées.
