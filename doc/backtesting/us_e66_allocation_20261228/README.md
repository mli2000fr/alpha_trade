# E66 · Quand réduire les nouveaux achats ?

**Aucune des cinq règles dynamiques ne remplit tous les critères sur la sélection principale E64-B5.** E66-E, fondée sur la baisse du compte sur dix séances, conserve 96,7 % du gain de 2026 et ramène le pire recul de 16,04 % à 14,64 %. Au redémarrage de juin, elle finit 53 USD sous le témoin. Sur l’historique plus long de l’ancien modèle, elle aggrave le pire recul. Aucune activation dans le batch ou les portefeuilles virtuels.

![Comparaison des montants habituels, de la réduction permanente et de la réduction selon la baisse du compte](e66.png)

Le graphique suit les clôtures. À gauche, le premier signal du 2 janvier précède le premier achat du 5 janvier 2026. À droite, chaque courbe du compte historique est ramenée à 100 au 27 novembre 2024, positions existantes conservées. Les tableaux mesurent aussi les reculs en cours de séance lorsque les cours sont disponibles.

## Comment lire le test

Les sept comptes partent chacun de 100 000 USD avec cinq places. Le pilote propose les mêmes titres dans le même ordre. Seul le montant des nouveaux achats change. Chaque compte conserve ensuite ses propres protections et liquidités. Une réduction ne provoque aucune vente anticipée et aucun achat de remplacement. Le [protocole](protocole.md) fixe les seuils et les critères avant les calculs.

Par exemple, pour une proposition de 10 000 USD avant protection mixte, E66-E regarde la variation de son propre compte sur dix séances terminées. Une perte de 2 % déclenche un achat de 7 500 USD, une perte de 5 % le ramène à 5 000 USD et une perte de 8 % à 2 500 USD. La taille habituelle revient dès que le compte perd moins de 2 % sur dix séances. Dans ce test, le montant proposé peut encore être réduit à l’exécution.

## E49 sur la liste principale B5 en 2026

Les 198 séances vont du 5 janvier au 16 octobre. Les frais s’appliquent séparément à l’achat et à la vente. Le recul maximal mesure la pire baisse depuis un sommet du compte. Les montants sont en USD, arrondis après calcul.

| Règle E66 | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| A · Montant habituel | **138 078** | −16,04 % | **131 814** | −17,10 % |
| B · Toujours 75 % | 127 831 | **−12,22 %** | 124 185 | **−13,17 %** |
| C · Dégradation du rang Oracle sur cinq séances | 129 239 | −16,07 % | 123 794 | −17,96 % |
| D · Perte de fiabilité Per Symbol | 130 706 | −13,25 % | 126 973 | −14,09 % |
| E · Baisse du compte sur dix séances | **136 811** | **−14,64 %** | **131 549** | **−15,15 %** |
| F · Marché américain mesuré par SPY | 120 354 | −12,80 % | 116 771 | −13,39 % |
| G · Moyenne des quatre alertes | 129 943 | −12,93 % | 125 468 | −13,57 % |

À 0,08 %, les sept comptes ont acheté les mêmes 148 titres aux mêmes dates parmi 198 propositions, en comptant les réentrées. E a réduit 51 propositions, dont 43 achats réalisés. Sur les achats, 105 ont conservé la taille habituelle, 26 sont passés à 75 % et 17 à 50 %. Aucun n’est descendu à 25 %. L’exposition moyenne passe de 70,84 % à 65,02 %. Les frais cumulés passent de 5 118 à 4 573 USD.

**Le moment de la réduction compte-t-il ?** Pour chaque règle, on recalcule un compte qui applique toujours son pourcentage moyen, pondéré par le poids des propositions. Pour E, ce pourcentage est de 90,74 % au premier tarif. La taille constante donne 135 571 USD, soit 1 240 USD de moins que E. D gagne 1 991 USD face à son propre contrôle. C, F et G finissent respectivement 5 631, 7 060 et 1 527 USD en dessous du leur. La moyenne n’est connue qu’après la période. Ce diagnostic ne garantit pas la même exposition réellement exécutée.

## Changer la date de départ

Les deux redémarrages en liquidités réinitialisent le pilote et le compte. Les deux soldes de juin partent chacun de 100 000 USD le 18 juin, avec 84 séances jusqu’au 16 octobre. Les trois dernières colonnes comptent les améliorations strictes face à A, à 0,08 % de frais.

| E66 | Départ juin à 0,08 % | Départ juin à 0,18 % | Recul réduit sur 25 départs | Solde supérieur sur 75 fenêtres jusqu’au 17 juin¹ | Solde supérieur sur 45 fenêtres à partir du 18 juin |
|---|---:|---:|---:|---:|---:|
| A | 93 522 | 91 510 | — | — | — |
| B | 95 069 | 93 852 | 25 | 9 | 26 |
| C | 94 246 | 92 358 | 22 | 22 | 35 |
| D | 93 367 | 91 610 | 25 | 19 | 23 |
| E | 93 469 | 92 602 | 23 | 9 | 24 |
| F | 93 224 | 91 384 | 25 | 5 | 21 |
| G | 93 235 | 91 445 | 25 | 4 | 23 |

¹ La première série de fenêtres de 40 séances couvre le 5 janvier au 17 juin inclus. La seconde couvre le 18 juin au 16 octobre. Chaque fenêtre se décale d’une séance. Les 25 départs de janvier et février ont tous la même date finale. Ces observations se recouvrent fortement.

- D et E satisfont tous les critères à 0,18 %. À 0,08 %, leur seul échec est le solde de juin, inférieur à A de 155 et 53 USD. Ces faibles écarts ne suffisent pas pour conclure à une différence durable. Sur 25 départs, D termine devant A trois fois et E deux fois, malgré des reculs souvent réduits.
- C bat A sur 35 des 45 fenêtres de la seconde période. Son recul maximal sur le parcours continu est néanmoins plus important aux deux tarifs. Pour 32 des 198 propositions, son historique de rang est insuffisant et la règle garde la taille habituelle.
- Sur les listes secondaires, D et E remplissent la grille sur E64-A, sans trajectoire Oracle. D la remplit aussi sur E64-C5, avec bonus seul. Aucune ne passe sur E64-D5. Ce constat est exploratoire. Sur les quatre listes, le montant habituel termine en tête sur le parcours continu à 0,08 %.

## Vérification historique séparée avec B29

Les archives d’[E59](../us_e59_confiance_20261227/README.md) permettent d’observer la baisse avec l’ancien modèle. Le compte démarre à la clôture du 3 janvier 2022 et finit le 1er octobre 2026. Les 856 propositions conservées excluent EXPI et SATS. Le pilote B29 utilise l’ouverture pour ses propositions historiques. Les alertes supplémentaires sont calculées avec les informations disponibles à la clôture précédente. E49 dispose d’un autre pilote et d’un autre historique. On ne peut pas attribuer les résultats de B29 à E49.

**La baisse commence bien fin 2024 sur ce compte.** Entre octobre 2024 et avril 2025, A atteint son sommet de clôture le 27 novembre à 343 307 USD. Il tombe à 321 987 USD au 31 décembre (−6,21 %), puis 302 271 USD au 28 février et 270 455 USD le 8 avril. Ces dates décrivent le compte témoin. Elles ne datent pas à elles seules une inversion du modèle Per Symbol.

| E66 à 0,08 % | Du 27 novembre au 28 février | Du 27 novembre au 8 avril | Solde final 2022–2026 | Pire recul 2022–2026 |
|---|---:|---:|---:|---:|
| A | −11,95 % | −21,22 % | **385 096** | −23,34 % |
| B | −9,47 % | **−17,19 %** | 287 640 | **−18,80 %** |
| C | −10,71 % | −21,26 % | 333 461 | −22,05 % |
| D | **−8,86 %** | −18,51 % | 262 508 | −20,42 % |
| E | −11,88 % | −18,77 % | 287 491 | −25,65 % |
| F | −13,65 % | −17,47 % | 244 289 | −22,40 % |
| G | −11,59 % | −19,36 % | 284 890 | −21,69 % |

Si le compte repart en liquidités avec 100 000 USD le 27 novembre 2024 en suivant les propositions archivées, il reste le 8 avril 76 830 USD pour A, 81 835 pour B, 80 219 pour D et 79 784 pour E. À 0,18 % sur le compte continu, la perte entre ces mêmes clôtures passe de 23,16 % pour A à 17,91 % pour B, 20,00 % pour D et 19,83 % pour E.

Sur l’ensemble de B29, **toutes les règles dynamiques finissent sous leur propre contrôle constant aux deux tarifs**. À 0,08 %, E abandonne 64 022 USD par rapport à une taille constante de 90,10 %. Son sommet de clôture avant le creux d’avril remonte au 16 juillet 2024. Se limiter à novembre masque une partie de sa baisse.

## Décision et limites

Je ne retiens aucune nouvelle règle pour le suivi virtuel. Une prochaine expérience pourrait mesurer le coût des rebonds manqués après une alerte D ou E et comparer deux rythmes de retour au montant habituel. Il faudrait garder la sélection B5 et les mêmes propositions pour isoler cet effet.

Les 4 200 parcours E49 comprennent 1 200 reproductions des témoins E65-A et E65-F. Les quatre courbes historiques de référence E59 ont été reproduites quotidiennement aux deux tarifs parmi 28 parcours B29. Les comptes supplémentaires à taille moyenne constante sont hors de ces décomptes. Les périodes ont déjà servi à d’autres expériences. Les cours quotidiens remplacent les données intrajournalières sur 15 des 148 achats du témoin B5, comme dans [E65](../us_e65_capacite_20261228/README.md). Les exécutions restent simulées. Aucun ordre, aucune collecte et aucune modification de la configuration.

## Reproduction et données

Depuis la racine du projet, avec l’environnement Python et les archives locales, exécuter dans cet ordre les trois modules.

```text
python -m scripts.research.us_e66_replay
python -m scripts.research.us_e66_history
python -m scripts.research.us_e66_review
```

[Critères par règle](summary.csv) · [Parcours E49](accounts.csv) · [Capital quotidien](equity.csv) · [Propositions](decisions.csv) · [Achats exécutés en simulation](buys.csv) · [Ordres simulés](orders.csv)

[Parcours B29](historical.csv) · [Capital quotidien B29](historical_equity.csv) · [Rendements annuels B29](years.csv) · [Propositions B29](historical_decisions.csv) · [Ordres simulés B29](historical_orders.csv) · [Vérifications](manifest.json)

Dans la synthèse, les comptes de fenêtres et de départs sont toujours mesurés à 0,08 % et répétés pour les deux tarifs. La colonne « eligible » s’applique à chaque liste séparément. Seule B5 détermine la décision principale.
