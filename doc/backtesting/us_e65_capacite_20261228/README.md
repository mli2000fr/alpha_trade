# E65 · Cinq places suffisent-elles ?

**Sur la sélection principale E64-B5, le portefeuille à cinq places conserve le meilleur capital final.** Il termine à 138 078 USD contre 113 845 USD à sept places et 95 573 USD à dix. Réduire les allocations initiales à 75 % donne le plus petit recul maximal, avec un coût de 10 246 USD de capital final. Aucun changement de gestion ne valide tous les [critères prévus](protocole.md). Le batch et les portefeuilles virtuels restent inchangés.

![Capital et recul maximal de six portefeuilles simulés sur E64-B5](e65.png)

## Ce que l’on compare

Les quatre listes de sélection viennent d’[E64](../us_e64_oracle_20261228/README.md). La liste principale B5 tient compte des hausses et baisses du rang Oracle sur cinq séances. Les contrôles sont A sans trajectoire, C5 avec bonus seul et D5 avec pénalité seule. Les lettres E65 désignent ici des règles de gestion du portefeuille. Chaque liste garde ses 7 à 10 candidats du soir. Le pilote classe les candidats et propose des entrées. Le compte applique les tailles P2 et P4, sa protection mixte et ses propres contraintes d’exécution.

Chaque compte part de 100 000 USD en liquidités. Les 198 exécutions vont du 5 janvier au 16 octobre 2026. Décisions préparées à la clôture pour l’ouverture suivante. Quantités entières, stop initial de 5 % et sortie à l’ouverture dix séances après l’entrée. Un écart à l’ouverture peut causer une perte supérieure à 5 %. Les frais de 0,08 % ou 0,18 % sont appliqués à l’achat et à la vente. Les autres indicateurs du rapport utilisent 0,08 %.

### Parcours continu avec les candidats B5

| Gestion E65 | Capital à 0,08 % | Rendement | Pire recul en séance | Capital à 0,18 % | Achats | Frais cumulés à 0,08 % |
|---|---:|---:|---:|---:|---:|---:|
| **A · 5 places** | **138 078 $** | **+38,08 %** | −16,04 % | **131 814 $** | 148 | 5 118 $ |
| C · 7 places | 113 845 $ | +13,85 % | −23,11 % | 109 790 $ | 228 | 4 852 $ |
| D · 10 places | 95 573 $ | −4,43 % | −23,21 % | 91 972 $ | 316 | 4 164 $ |
| E · 5ᵉ place réservée | 135 585 $ | +35,59 % | −19,98 % | 130 100 $ | 149 | 5 249 $ |
| F · Taille initiale à 75 % | 127 831 $ | +27,83 % | **−12,22 %** | 124 185 $ | 148 | 3 593 $ |
| G · Remplacement | 118 361 $ | +18,36 % | −18,53 % | 112 766 $ | 162 | 5 136 $ |

Le diagnostic B mesure les occasions indépendamment. Il n’a pas de solde final comparable, car les positions peuvent se chevaucher sans plafond de capital.

| Gestion | Positions moyennes à la clôture | Clôtures au plafond sur 198 | Exposition moyenne en séance | Gains nets ≥ 15 % |
|---|---:|---:|---:|---:|
| A | 4,34 | 113 | 70,84 % | 19 |
| C | 5,91 | 84 | 68,76 % | 25 |
| D | 7,85 | 47 | 65,53 % | 32 |
| E | 4,16 | 96 | 69,25 % | 20 |
| F | 4,34 | 113 | 54,55 % | 19 |
| G | 4,23 | 94 | 70,73 % | 16 |

**Plus de places permettent d’acheter davantage de grands gagnants, mais aussi de nombreux perdants.** Le plafond par titre et le poids utilisé dans le classement du risque passent de 20 % à 14,29 % puis 10 %. Les gros gains pèsent donc moins. Les commissions cumulées diminuent malgré la hausse du nombre d’achats. Les frais seuls n’expliquent pas l’écart.

Dans C, 117 achats concernent des occasions bloquées par la capacité du pilote ou du compte A le même jour. Les 116 positions clôturées correspondantes cumulent −7 640 $ environ. Pour D, les 211 positions clôturées sur 214 achats de ce type cumulent −15 372 $. Le reste de la différence tient aussi aux autres entrées, aux allocations, à la protection et aux positions ouvertes.

## B · Que valaient les occasions non achetées ?

Chaque observation correspond à un titre et à une date. L’essai utilise un budget fixe de 20 000 USD, arrondi à l’action entière inférieure, avec les mêmes frais, dividendes, stop et horizon. Pour comparer équitablement les résultats, il faut disposer des onze séances de prix depuis l’entrée jusqu’à l’ouverture de sortie comprise. Les dix dernières dates de signal ne sont donc pas utilisées, même pour les positions stoppées rapidement. La colonne en pourcentage mesure la moyenne des rendements nets sur les montants effectivement investis.

| Groupe sur la sélection B5 | Occasions | Positives | Gain moyen par occasion | Rendement moyen |
|---|---:|---:|---:|---:|
| Toutes les occasions évaluables | 1 742 | 552 | +96 $ | +0,48 % |
| Achats du témoin évaluables | 138 | 57 | +413 $ | **+2,08 %** |
| Écartées faute de place dans le pilote ou le compte | 1 171 | 346 | +72 $ | +0,36 % |
| Première de ces occasions par séance | 188 | 46 | −217 $ | **−1,10 %** |

Ces groupes se recouvrent. Les 1 171 occasions comprennent 1 122 cas où le pilote avait atteint sa capacité de propositions et 49 où le compte ne pouvait plus acheter après ses sorties et achats prioritaires. Le pilote et le compte peuvent avoir des positions différentes. Les 335 cas déjà détenus dans le compte et les 98 cas bloqués ou déjà détenus dans le pilote sont séparés. Une occasion écartée peut réapparaître le lendemain. Il serait trompeur d’additionner les profits théoriques comme si tout était finançable.

Sur les 72 séances évaluables où le compte ne libérait aucune place à l’ouverture, la première occasion écartée donne en moyenne −1,27 %. Le diagnostic ne simule pas exactement une sixième place permanente, car changer la capacité modifie le classement, le poids et les achats ultérieurs. Le résultat varie aussi selon la sélection. La première occasion écartée donne +0,23 % avec la liste A, −0,15 % avec C5 et +1,20 % avec D5.

## G · Faut-il céder une position qui se dégrade ?

La variante G compare un candidat parmi les deux premières priorités, de score P2 positif, au rang Oracle en progrès et sans réduction P4, à une position détenue depuis au moins deux séances. Il faut une dégradation conjointe du rang Oracle et de la probabilité LONG sur cinq clôtures, un rang actuel moins bon et une probabilité inférieure à ceux du candidat. Une vente et son achat de remplacement sont simulés ensemble. En cas de sortie automatique ou d’achat impossible, la substitution est annulée.

- Dans A sur B5, quand le compte est plein, 151 observations de positions âgées de 2 à 9 séances présentent les deux dégradations et un suivi évaluable. Leur évolution brute moyenne de l’ouverture suivante à la troisième clôture ou à la sortie si elle intervient avant est de **+0,20 %**. Elle atteint **+0,44 %** pour les 279 autres observations avec trajectoires complètes. Ce calcul descriptif exclut frais et dividendes. Des observations peuvent porter sur la même position.
- Dans G sur B5, **3 des 15 achats de remplacement** sont bénéficiaires à la clôture des opérations. Leurs résultats réalisés cumulent −4 986 $. Ce total ne dit pas ce qu’aurait donné la conservation du titre précédent.
- Pour chaque rotation, un contrôle supplémentaire repart du même compte juste avant la vente, rejoue les deux choix et interdit toute autre nouvelle entrée pendant trois séances, avec les mêmes protections. À la troisième clôture, le remplacement arrive devant la conservation 6 fois sur 15. Son écart moyen est de −51 $ et son écart médian de −98 $. Par exemple, le remplacement de PLAB par UTI le 10 août termine 1 750 $ derrière la conservation de PLAB. Le 9 février, remplacer SANM par VRNS termine 2 547 $ devant. Les 15 écarts ne s’additionnent pas pour expliquer le parcours complet.

## Autres sélections et stabilité

Chaque case représente le capital final d’un compte indépendant à 0,08 %. Les colonnes correspondent aux règles de gestion et les lignes aux listes E64.

| Liste E64 | 5 places | 7 places | 10 places | Réserve | Taille 75 % | Remplacement |
|---|---:|---:|---:|---:|---:|---:|
| B5 · Bonus et pénalité | **138 078 $** | 113 845 $ | 95 573 $ | 135 585 $ | 127 831 $ | 118 361 $ |
| A · Sans trajectoire | 130 045 $ | **132 015 $** | 116 985 $ | 114 343 $ | 121 596 $ | 130 253 $ |
| C5 · Bonus seul | 130 764 $ | 111 452 $ | 100 579 $ | **141 254 $** | 122 385 $ | 127 466 $ |
| D5 · Pénalité seule | 132 390 $ | 105 728 $ | 108 428 $ | 111 876 $ | 121 756 $ | **134 508 $** |

C5 avec réserve donne le meilleur résultat observé parmi les 24 combinaisons. Sa perte maximale augmente pourtant de 15,00 % à 20,75 %. En repartant le 18 juin, elle termine à 91 767 $ contre 97 495 $ pour son témoin. Elle ne bat ce témoin que sur 37 des 75 fenêtres de la première période. C’est une comparaison secondaire sur des dates déjà étudiées.

La réduction systématique des allocations à 75 % diminue le pire recul sur chacune des quatre listes. Elle réduit également les quatre capitaux finaux. Sur B5, le recul s’améliore de 3,82 points, mais le capital final est inférieur de 10 246 $ avant arrondi.

### Départs différents sur la liste principale B5

Les deux premières colonnes repartent de 100 000 $ et de pilotes neufs. Les trois suivantes comptent les résultats strictement supérieurs au témoin à cinq places aux mêmes dates. La dernière indique l’écart final après retrait, dans les deux comptes, des trois premiers contributeurs réalisés de la variante, à propositions figées, sans remplacement.

| Gestion | 5 janv. au 17 juin | 18 juin au 16 oct. | Départs à fin commune | 40 séances, première période | 40 séances, seconde période | Écart après retrait |
|---|---:|---:|---:|---:|---:|---:|
| A | 153 185 $ | 93 522 $ | — | — | — | — |
| C | 138 936 $ | 86 197 $ | 5/25 | 23/75 | 17/45 | −11 428 $ |
| D | 115 050 $ | 88 263 $ | 0/25 | 19/75 | 15/45 | −21 062 $ |
| E | 160 136 $ | 88 983 $ | 16/25 | 32/75 | 25/45 | −11 241 $ |
| F | 139 135 $ | 95 069 $ | 1/25 | 9/75 | 26/45 | −2 150 $ |
| G | 133 943 $ | 81 981 $ | 0/25 | 41/75 | 15/45 | −6 169 $ |

Aucune variante ne satisfait les critères de suivi sur l’une des quatre listes. La prochaine expérience utile serait de comparer une réduction temporaire des allocations à la réduction permanente, en gardant les cinq places et les signaux du témoin.

## Contrôles et limites

- Les 150 simulations et les valorisations quotidiennes du témoin de chaque liste reproduisent E64. Les 3 600 simulations, 88 résultats de retrait groupé et 2 077 couples titre/date distincts évaluables par tarif en B réutilisent des dates communes. Les fenêtres se chevauchent. Cette période ne couvre pas la baisse de fin 2024 et début 2025.
- Un premier essai élargi a buté sur une rupture de prix de TOELY à l’ouverture du 13 juillet, de 228,26 $ à 43,40 $. Le contrôle d’ouverture de l’application a été repris pour tous les comptes et les occasions isolées. Toute entrée avec un écart absolu supérieur à 45 % est bloquée à l’ouverture, sans modifier la décision de la veille. TOELY ce jour-là est la seule combinaison titre/date concernée. Aucune position détenue ne traverse une variation absolue de plus de 45 % entre clôtures dans les scénarios contrôlés.
- Les archives et l’alignement de SNEX sont identiques à E64. Des cours quotidiens remplacent des données intrajournalières sur 15 des 148 achats du témoin B5 et 6 des 188 premières occasions écartées. Les résultats restent hypothétiques, sans garantie de liquidité. Aucune collecte ni écriture en base.

## Reproduction et données

Depuis la racine du projet, avec l’environnement Python et les archives locales E49, E52, E62 et E64, exécuter les modules dans cet ordre.

```text
python -m scripts.research.us_e65_replay
python -m scripts.research.us_e65_tickets
python -m scripts.research.us_e65_review
```

[Synthèse](summary.csv) · [Simulations](accounts.csv) · [Capital quotidien](equity.csv) · [Achats](trades.csv) · [Ordres simulés](orders.csv) · [Montants fixes](tickets.csv) · [Occasions](opportunities.csv) · [Positions détenues](held.csv) · [Remplacements comparés](rotation.csv) · [Retraits](omissions.csv) · [Contrôles de prix](crossings.csv) · [Vérifications](manifest.json)
