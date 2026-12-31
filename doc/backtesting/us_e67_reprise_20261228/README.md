# E67 · Quand revenir au montant habituel après une alerte ?

**Le retour immédiat après une amélioration du compte termine en tête sur B5 en 2026.** Il atteint 139 567 USD et son pire recul se limite à 13,00 %. L’avantage sur E66-E se concentre en septembre. Il ne se retrouve que dans 8 des 45 périodes de 40 séances de la seconde partie du test. Aucune variante ne satisfait tous les critères sur B5. Aucun ajout au suivi virtuel.

![Écart de capital du retour immédiat face à E66-E et résultats des 45 dates de départ](e67.png)

## Ce que l’on change

Les tests de sensibilité par mois et par séance ont été ajoutés après les simulations. Les règles, les fenêtres et les critères de suivi figurent dans le [protocole initial](protocole.md).

Chaque compte démarre à 100 000 USD avec cinq places. Le pilote conserve les propositions d’[E66](../us_e66_allocation_20261228/README.md), dans le même ordre. Seule la taille des nouveaux achats varie. Les protections mixtes restent actives. Les niveaux 0 à 3 autorisent 100 %, 75 %, 50 % et 25 % de la proposition avant ces protections.

La série **E** déclenche une alerte quand le compte perd au moins 2 %, 5 % ou 8 % en dix séances. La série **D** utilise le classement collectif du modèle Per Symbol, selon les régimes normal, dégradé, inversé ou durablement inversé. Le code de la première colonne combine la série puis la règle de reprise.

- **N** conserve le montant habituel. **R** suit chaque jour le niveau de risque, comme E66-E ou E66-D.
- **A** revient à 100 % au premier recul du niveau d’alerte, même si la situation reste dégradée.
- **B** remonte de 25 points par séance dès ce même signal.
- **C** reprend comme A et autorise aussi une reprise anticipée, titre par titre, si le rang Oracle et la probabilité LONG progressent ensemble sur cinq séances. Il faut trois observations communes ou plus, dont le signal, avec la même version du modèle.

Par exemple, quand la perte sur dix séances passe de 8,5 % à 6 %, pour une proposition de 10 000 USD, R remonte de 2 500 à 5 000 USD. A passe à 10 000 USD. B passe à 5 000, puis à 7 500 et à 10 000 USD en l’absence de nouvelle aggravation.

## E49 · Liste principale B5 du 5 janvier au 16 octobre 2026

Sur 198 séances, les neuf comptes ont exécuté les mêmes 148 achats à 0,08 % de frais par côté. Le recul maximal mesure la pire baisse depuis un sommet du compte, en cours de séance lorsque les données le permettent. Les soldes en USD sont arrondis après calcul.

| Variante | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| N · Habituel | 138 078 | −16,04 % | 131 814 | −17,10 % |
| ER · E66-E | 136 811 | −14,64 % | 131 549 | −15,15 % |
| **EA · Immédiate** | **139 567** | **−13,00 %** | **134 586** | **−13,26 %** |
| EB · Progressive | 138 062 | −13,86 % | 132 756 | −14,38 % |
| EC · Anticipée | 137 129 | −15,16 % | 133 793 | −14,92 % |
| DR · E66-D | 130 706 | −13,25 % | 126 973 | −14,09 % |
| DA · Immédiate | 135 406 | −15,64 % | 129 371 | −17,65 % |
| DB · Progressive | 131 588 | −15,11 % | 127 172 | −16,34 % |
| DC · Anticipée | 138 640 | −14,63 % | 132 452 | −15,64 % |

EA dépasse N de 1 490 USD et ER de 2 756 USD à 0,08 %. Une taille constante de 93,33 %, égale à la moyenne pondérée des propositions EA, donne 134 930 USD. Cette moyenne n’est connue qu’après la simulation. À ce même tarif, les anticipations ont concerné 19 achats sur 22 propositions pour EC et 30 achats sur 43 propositions pour DC.

## La date de départ change la conclusion

Les soldes de juin correspondent à des comptes neufs le 18 juin, pour 84 séances. Les trois dernières colonnes comptent les soldes strictement supérieurs à la référence de la même série, ER ou DR, à 0,08 %.

| Variante | Départ juin à 0,08 % | Départ juin à 0,18 % | Sur 25 départs de janvier et février | Sur 75 fenêtres jusqu’au 17 juin | Sur 45 fenêtres à partir du 18 juin |
|---|---:|---:|---:|---:|---:|
| N | 93 522 | 91 510 | — | — | — |
| ER | 93 469 | 92 602 | — | — | — |
| EA | 93 755 | 91 953 | 23 | 18 | 8 |
| EB | 93 973 | 92 267 | 21 | 13 | 8 |
| EC | 93 149 | 91 293 | 22 | 37 | 23 |
| DR | 93 367 | 91 610 | — | — | — |
| DA | 90 803 | 89 555 | 25 | 57 | 4 |
| DB | 91 333 | 89 822 | 25 | 57 | 18 |
| DC | 92 124 | 90 906 | 25 | 56 | 22 |

EA finit devant ER 8 fois, à égalité 9 fois et derrière 28 fois sur les 45 dernières fenêtres. L’écart médian est de −381 USD. Au tarif majoré, EA termine aussi derrière ER au redémarrage de juin. Les 25 premiers départs ont la même date finale et les fenêtres glissantes partagent 39 séances sur 40. Ces comparaisons ne sont pas indépendantes.

## Les protections font-elles manquer les rebonds ?

Pour comparer aux mêmes dates, les épisodes suivent la référence ER ou DR. On observe chaque début d’alerte puis le premier allègement de cet épisode. Le rendement part de la clôture du signal. Le tableau montre les dix séances suivant le premier allègement sur B5 à 0,08 %. La distinction entre rebond et baisse utilise le résultat ultérieur de N, uniquement pour l’analyse.

| Épisodes de la série E | Nombre | N | ER | EA | EB | EC |
|---|---:|---:|---:|---:|---:|---:|
| Rebond de N | 6 | +3,70 % | +3,34 % | +3,35 % | +3,34 % | +3,40 % |
| Absence de rebond de N | 4 | −4,26 % | −3,90 % | −4,11 % | −4,16 % | −4,24 % |

EA récupère peu de rendement en moyenne sur ces six rebonds. Pour les neuf rebonds après amélioration du régime Per Symbol, DC atteint +3,91 % en moyenne contre +3,46 % pour DR et +4,23 % pour N. Sur les six autres épisodes, DC perd 1,04 % contre 0,70 % pour DR. Les effectifs sont faibles et les positions déjà détenues peuvent différer.

## Deux contrôles après observation

J’ai réappliqué la règle de référence pendant un seul mois à la fois, puis pendant une seule séance de décision modifiée à la fois. Toutes les séances restent présentes. Le compte continue à mesurer sa propre trajectoire. Les écarts incluent les effets ultérieurs sur les achats et ne s’additionnent pas.

- **B5 avec EA.** En appliquant ER en septembre, l’avance finale sur ER tombe de 2 756 à 124 USD. En appliquant ER uniquement le 16 septembre, elle tombe à 352 USD. Sur le compte continu, EA est encore 1 745 USD derrière ER le 16 septembre et 2 697 USD devant le 22.
- **C5 avec EC.** Sur cette liste secondaire, où E64 accorde seulement un bonus aux trajectoires Oracle favorables, EC satisfait les critères aux deux tarifs. À 0,08 %, EC atteint 131 112 USD contre 130 764 pour N et 123 651 pour ER. Elle bat ER sur 30 des 45 dernières fenêtres. En appliquant ER en juillet, son avance sur ER chute de 7 461 à 476 USD. À 0,18 %, elle passe de +6 813 à −3 USD. C’est une piste exploratoire, sensible à un mois.

## Ancien modèle B29 · Contrôle historique distinct

Les propositions B29 archivées utilisent les prix d’ouverture selon la convention E59. Les nouvelles alertes n’utilisent que les informations disponibles à la clôture précédente. E49 dispose d’une autre sélection et d’un autre historique. La baisse est mesurée entre les clôtures du 27 novembre 2024 et du 8 avril 2025, positions antérieures conservées.

| Variante | Baisse à 0,08 % | Solde du 3 janvier 2022 au 1er octobre 2026 | Recul maximal | Solde à 0,18 % |
|---|---:|---:|---:|---:|
| N | −21,22 % | 385 096 | −23,34 % | 292 170 |
| ER | −18,77 % | 287 491 | −25,65 % | 225 083 |
| EA | −18,70 % | 289 507 | −25,57 % | 229 500 |
| EB | −18,53 % | 287 643 | −25,41 % | 227 566 |
| EC | −20,04 % | 313 270 | −24,35 % | 248 099 |
| DR | −18,51 % | 262 508 | −20,42 % | 214 110 |
| DA | −19,38 % | 305 206 | −21,45 % | 248 793 |
| DB | −18,81 % | 293 452 | −20,89 % | 244 672 |
| DC | −20,31 % | 337 519 | −22,30 % | 276 235 |

EA protège une partie de la baisse de l’hiver mais son recul maximal sur toute la période reste supérieur à celui de N. Le redémarrage en liquidités du 27 novembre donne 79 900 USD pour EA, 79 784 pour ER et 76 830 pour N le 8 avril, à 0,08 %.

## Vérification et reproduction

Deux exécutions ont produit les mêmes 20 fichiers de simulation. Les 5 400 parcours E49 et 36 parcours B29 comprennent 1 812 témoins vérifiés face à E66. Les contrôles à taille constante et les tests de sensibilité sont supplémentaires. Comme dans E66, 15 des 148 achats du témoin B5 reposent sur des cours journaliers faute de données intrajournalières. Ces périodes ont déjà servi à d’autres expériences. Aucune activation, collecte ou transmission d’ordre.

Depuis la racine du projet, avec l’environnement et les archives locales, lancer les modules dans cet ordre.

```text
python -m scripts.research.us_e67_replay
python -m scripts.research.us_e67_sensitivity
python -m scripts.research.us_e67_review
```

[Critères par règle](summary.csv) · [Parcours](accounts.csv) · [Capital quotidien](equity.csv) · [Propositions](decisions.csv) · [Achats simulés](buys.csv) · [Ordres simulés](orders.csv)

[Épisodes individuels](events.csv) · [Rebonds à cinq et dix séances](rebounds.csv) · [Sensibilité par mois et séance](sensitivity.csv) · [Vérifications](manifest.json)

Les compteurs de fenêtres à 0,08 % sont répétés sur les deux lignes de frais de la synthèse. La colonne « eligible » s’applique à chaque liste séparément. La décision principale porte sur B5.
