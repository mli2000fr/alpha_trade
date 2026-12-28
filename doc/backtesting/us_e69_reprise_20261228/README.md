# E69 · Deux confirmations améliorent-elles la reprise ?

**Sur B5, la combinaison termine à 139 634 USD, soit 785 USD sous E68-C, avec un recul maximal de 12,95 % contre 12,31 %.** Aucun des six essais ne dépasse E68-C sur la période complète aux deux tarifs. Les trajectoires de SPY sur plusieurs séances n’améliorent pas le résultat principal. Aucune variante ne satisfait les [critères prévus](protocole.md) et aucun portefeuille virtuel n’est ajouté.

![Écart de capital face à E68-C et confirmations sur les dix épisodes communs](e69.png)

## Ce que l’on compare

Les comptes partent de 100 000 USD avec cinq places. Le pilote conserve les propositions d’[E68](../us_e68_confirmations_20261228/README.md) et leur ordre. Quand la perte sur dix séances atteint 2 %, 5 % ou 8 %, la taille des nouveaux achats passe à 75 %, 50 % ou 25 % avant protection mixte. Les positions déjà détenues ne sont pas vendues pour appliquer ces réductions.

Au premier allègement du risque, le compte dispose de cinq clôtures pour reprendre à 100 %. Le premier signal exige trois hausses consécutives du compte, comme E68-B. Le second exige une hausse du compte le jour du signal et une indication favorable de SPY. E69-A utilise la hausse du jour de SPY comme E68-C. Les variantes S3, S5, S10 et S20 utilisent la pente des dernières clôtures sur la durée indiquée. M exige au moins trois pentes positives avec les quatre fenêtres disponibles.

Pour un achat prévu de 10 000 USD réduit à 5 000 USD, aucune confirmation maintient 5 000 USD pendant l’attente. Une seule autorise 7 500 USD ce jour-là. Les deux ensemble rétablissent 10 000 USD jusqu’à la prochaine aggravation. Les signaux de deux jours différents ne s’additionnent pas. À la fin du délai sans double confirmation, le compte retrouve la taille prévue par son niveau de risque. Chaque simulation suit sa propre trajectoire.

## E49 sur B5 du 5 janvier au 16 octobre 2026

Les 198 séances sont identiques pour les onze règles. Les soldes en USD sont arrondis après calcul. Les frais s’appliquent séparément à l’achat et à la vente. Le recul maximal mesure la pire baisse depuis un sommet du compte, y compris en séance lorsque les cours le permettent.

| Règle | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| N · Montant habituel | 138 078 | −16,04 % | 131 814 | −17,10 % |
| R · Protection E66-E | 136 811 | −14,64 % | 131 549 | −15,15 % |
| I · Reprise immédiate E67-EA | 139 567 | −13,00 % | 134 586 | −13,26 % |
| E68-B · Trois hausses | 138 352 | −13,60 % | 132 741 | −14,33 % |
| **E68-C · Compte et SPY** | **140 419** | **−12,31 %** | **134 653** | **−13,09 %** |
| E69-A · Combinaison du jour | 139 634 | −12,95 % | 133 990 | −13,71 % |
| S3 · Pente sur 3 séances | 139 634 | −12,95 % | 133 990 | −13,71 % |
| S5 · Pente sur 5 séances | 137 150 | −14,29 % | 130 046 | −15,61 % |
| S10 · Pente sur 10 séances | 137 370 | −14,32 % | 131 057 | −15,61 % |
| S20 · Pente sur 20 séances | 138 390 | −13,60 % | 132 056 | −14,29 % |
| M · Trois pentes sur quatre | 138 534 | −13,60 % | 133 043 | −14,33 % |

## Deux achats expliquent l’essentiel de l’écart

À 0,08 %, les onze règles réalisent les mêmes 148 achats parmi 198 propositions. E69-A et S3 ne diffèrent que sur la proposition SANM du 3 mars, restée sans exécution. Leurs ordres simulés sont identiques.

E69-A modifie le pourcentage d’achat de cinq propositions par rapport à E68-C. Deux sont exécutées, toutes deux à 75 % au lieu de 100 %.

| Achat | Quantité E68-C → E69-A | Résultat E68-C | Résultat E69-A | Écart |
|---|---:|---:|---:|---:|
| W le 7 mai | 385 → 289 | −1 326 | −995 | +331 |
| SANM le 18 septembre | 146 → 109 | +4 446 | +3 319 | −1 127 |

Les deux résultats réalisés expliquent −796 USD. Les effets restants sur le compte représentent environ +11 USD. Les 19 achats clôturés qui ont rapporté au moins 15 % du montant initial sur N sont tous retrouvés. Ensemble, ils génèrent 80 250 USD de gains avec E68-C, 79 134 avec E69-A et 78 027 avec E68-B. Ce sous-ensemble est identifié après les clôtures et exclut les autres opérations.

En appliquant E68-C uniquement en septembre, E69-A termine à 140 668 USD, soit 249 USD au-dessus d’E68-C sur tout le parcours. La comparaison est donc sensible à un petit nombre de décisions. Une taille constante de 89,0 % environ, égale à la moyenne pondérée des propositions E69-A, donne 134 670 USD. Cette moyenne est connue après la période.

## Reprises et faux rebonds

Les dates correspondent au premier allègement de chaque épisode du témoin R. Le compte N détermine après coup si les dix séances suivantes se sont soldées par un gain. Sur cette trajectoire commune, chaque épisode est classé selon la meilleure confirmation obtenue avant expiration ou nouvelle aggravation. Une confirmation partielle autorise 75 %, même si le compte était déjà à cette taille. Une absence de confirmation n’interdit pas tout achat. Les rendements moyens sont ceux des comptes réellement simulés.

| Règle | Sur 6 rebonds, à 100 % | À 75 % seulement | Sur 4 faux rebonds, à 100 % | À 75 % seulement | Rendement moyen sur les rebonds | Sur les faux rebonds |
|---|---:|---:|---:|---:|---:|---:|
| E68-B | 4 | 0 | 1 | 0 | +3,33 % | −3,29 % |
| E68-C | 6 | 0 | 3 | 0 | +3,33 % | −3,27 % |
| E69-A | 3 | 3 | 1 | 2 | +3,37 % | −3,28 % |
| S3 | 4 | 1 | 1 | 3 | +3,37 % | −3,28 % |
| S5 | 2 | 3 | 1 | 3 | +3,08 % | −3,61 % |
| S10 | 1 | 4 | 0 | 2 | +3,06 % | −3,51 % |
| S20 | 1 | 4 | 0 | 2 | +3,18 % | −3,17 % |
| M | 1 | 4 | 0 | 3 | +3,06 % | −3,17 % |

E69-A limite les reprises complètes lors des faux rebonds. Le rendement moyen de ces quatre épisodes reste presque identique à celui d’E68-C. Sur cinq séances, E69-A confirme pleinement deux des quatre rebonds et partiellement les deux autres. Sur les six faux rebonds à cet horizon, elle en confirme deux pleinement et trois partiellement. Les fenêtres se chevauchent et les effectifs sont faibles.

## Quand on change la date de départ

Les deux soldes de juin partent de 100 000 USD le 18 juin pour 84 séances. Les trois dernières colonnes comptent les soldes strictement supérieurs à E68-C à 0,08 %. Les 25 premiers départs ont une date finale commune. Chaque fenêtre couvre 40 séances et se décale d’une séance.

| Règle | Départ juin à 0,08 % | Départ juin à 0,18 % | Sur 25 départs | Sur 75 fenêtres jusqu’au 17 juin | Sur 45 fenêtres à partir du 18 juin |
|---|---:|---:|---:|---:|---:|
| N | 93 522 | 91 510 | — | — | — |
| E68-B | 93 597 | 92 037 | — | — | — |
| E68-C | 93 727 | 92 136 | — | — | — |
| E69-A | 93 399 | 91 855 | 5 | 25 | 15 |
| S3 | 93 399 | 91 855 | 4 | 23 | 14 |
| S5 | 93 399 | 91 855 | 1 | 17 | 10 |
| S10 | 93 399 | 91 855 | 2 | 18 | 11 |
| S20 | 93 597 | 92 037 | 2 | 23 | 15 |
| M | 93 399 | 91 855 | 1 | 18 | 15 |

E69-A compte aussi huit égalités sur les 45 dernières fenêtres. Sur les autres listes d’E64, elle dépasse E68-C sur C5 à 0,08 % (125 612 contre 124 692 USD) et finit derrière sur A et D5. Aucune combinaison ne valide la grille complète sur les quatre listes examinées séparément.

## Ancien modèle B29, contrôle distinct

Les propositions archivées de B29 utilisent l’ouverture comme dans E59, hors EXPI et SATS. Les confirmations supplémentaires utilisent uniquement les clôtures connues. Le parcours couvre la clôture du 3 janvier 2022 au 1er octobre 2026. La baisse de l’hiver est calculée entre les clôtures du 27 novembre 2024 et du 8 avril 2025, positions antérieures conservées.

| Règle | Solde à 0,08 % | Recul maximal | Hiver 2024–2025 | Solde à 0,18 % |
|---|---:|---:|---:|---:|
| N | 385 096 | −23,34 % | −21,22 % | 292 170 |
| E68-B | 259 569 | −20,75 % | −18,78 % | 205 476 |
| E68-C | 302 245 | −25,29 % | −18,55 % | 235 363 |
| E69-A | 268 790 | −20,95 % | −18,88 % | 210 263 |
| S3 | 278 487 | −20,95 % | −18,88 % | 220 466 |
| S5 | 269 577 | −20,87 % | −18,79 % | 212 932 |
| S10 | 247 880 | −23,72 % | −19,25 % | 203 247 |
| S20 | 264 666 | −21,13 % | −19,00 % | 210 640 |
| M | 252 678 | −21,08 % | −19,00 % | 199 939 |

Sur les 42 rebonds historiques, E69-A autorise 17 reprises complètes et 21 partielles. Sur les 25 faux rebonds, elle autorise 6 reprises complètes et 13 partielles. À 0,08 %, son recul maximal sur toute la période diminue de 4,34 points par rapport à E68-C, pour un solde inférieur de 33 455 USD. La baisse de l’hiver seul est légèrement plus forte. E49 et B29 sont deux générations différentes de modèles.

## Vérification et reproduction

Deux exécutions ont produit 26 fichiers de simulation identiques. Les 6 600 parcours E49 et les 44 parcours B29 comprennent 3 020 témoins vérifiés face à E68. Les 120 tests de substitution mensuelle et les contrôles à facteur constant sont supplémentaires. Comme dans E68, sur B5, 15 des 148 achats du témoin utilisent des cours journaliers faute de données intrajournalières. Ces périodes ont déjà été étudiées. Aucune collecte, aucun ordre envoyé et aucun changement de configuration.

Depuis la racine du projet, avec l’environnement Python et les archives locales, exécuter les deux modules dans cet ordre.

```text
python -m scripts.research.us_e69_replay
python -m scripts.research.us_e69_review
```

[Critères par règle](summary.csv) · [Parcours](accounts.csv) · [Capital quotidien](equity.csv) · [Signaux](signals.csv) · [Propositions](decisions.csv) · [Achats](buys.csv) · [Ordres simulés](orders.csv)

[Achats modifiés face à E68-C](changed_buys.csv) · [Grands gagnants](winners.csv) · [Détail des gains](winning_trades.csv) · [Épisodes](events.csv) · [Rebonds](rebounds.csv) · [Sensibilité mensuelle](sensitivity.csv) · [Vérifications](manifest.json)

Dans les fichiers, B et C désignent E68-B et E68-C, A désigne E69-A. Les compteurs de fenêtres et de départs sont toujours mesurés à 0,08 % et répétés pour les deux tarifs.
