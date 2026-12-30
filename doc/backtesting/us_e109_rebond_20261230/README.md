# E109 · Le cours au retour d’un titre en présélection

**Garder E105-B en suivi virtuel.** E109-A termine 294,28 $ devant E105-B avec les frais de base et 545,11 $ derrière avec les frais élevés. Son avantage sur E108-B disparaît aux deux tarifs dès qu’on retire un seul achat, celui de PVH du 24 juin. Aucune variante ne satisfait les [critères fixés avant simulation](protocole.md).

![Les six retours du parcours principal et les écarts de solde avec E105-B](e109.png)

## Quel achat est concerné ?

Après une vente anticipée, E105-B continue de suivre la position fictive avec son stop initial. Tant qu’elle serait encore ouverte, une nouvelle position prise grâce à cette place libérée est un remplacement anticipé. E109 ajuste son montant. Les achats ordinaires restent prioritaires et gardent leurs règles. Chaque compte démarre à 100 000 $ avec cinq places. Le stop est relevé après la cinquième clôture si le titre est en gain, comme dans E105-B.

Un titre revient quand au moins un des cinq pilotes le présélectionne après **deux à cinq séances consécutives d’absence** suivant une première présence. Cette liste précède la proposition d’achat des pilotes. Le signal est calculé à la clôture J pour un achat à l’ouverture suivante. Les variations tiennent compte des divisions d’actions.

| Compte | Quand investir 100 % du montant prévu pour le remplacement ? |
|---|---|
| T · E105-B | Toujours |
| R · E108-B | À chaque retour |
| A · Correction | Au retour si le titre a baissé entre sa dernière présence et la veille du retour |
| B · Rebond | Au retour si le cours monte à J après une séance stable ou négative |
| C · Force relative | Au retour si le titre bat SPY à J et fait mieux en relatif que sa moyenne géométrique quotidienne pendant l’absence |
| D · Combinaison | Au retour si A, B et C sont réunis |
| U · Réduction uniforme, repris d’E108 | Après sept observations, tous les remplacements sont réduits à 75 % |

Les autres remplacements utilisent 75 % du montant prévu. Avant sept observations, tous gardent 100 %. Le reliquat reste en espèces. Un titre peut remplir plusieurs conditions.

## Ce que révèlent les achats individuels

Au tarif de 0,08 % par côté, les 139 départs d’E105-B contiennent 49 achats de retour en remplacement. Après regroupement par date d’achat et titre, on obtient **30 cas distincts, dont 27 clôturés**. Pour chaque cas, on garde le premier départ disposant d’une sortie si elle existe. Les moyennes donnent le même poids à chaque achat clôturé et rapportent le résultat net au montant acheté. Les trois achats sans sortie connue ne comptent ni comme gains ni comme pertes.

| Condition | Cas | Clôturés | Gagnants | Moyenne nette | Médiane nette | Moyenne hors INTU et TSEM |
|---|---:|---:|---:|---:|---:|---:|
| Tout retour | 30 | 27 | 8 | +1,31 % | −5,14 % | −1,73 % |
| A | 19 | 16 | 6 | +4,05 % | −2,64 % | −1,00 % |
| B | 5 | 4 | 1 | +9,19 % | −3,91 % | −4,33 % |
| C | 6 | 5 | 2 | +7,81 % | −5,13 % | −2,67 % |
| D | 3 | 2 | 1 | +22,28 % | +22,28 % | −5,16 % |

La moyenne de D repose sur TSEM (+49,73 %) et ON (−5,16 %). OXM reste ouvert. Au retour, TSEM avait rattrapé 38 % de sa baisse et ON avait déjà dépassé son ancien cours. Deux observations ne permettent pas d’en déduire un seuil. INTU illustre l’autre risque. Le titre baisse encore de 5,52 % le jour de sa réapparition et l’achat suivant gagne 29,01 % net. Exiger un rebond réduit le montant investi sur ce gagnant.

À 0,18 %, les trajectoires changent. On observe 31 retours distincts dont 28 clôturés et huit gagnants. Les [achats dédupliqués](events.csv) et [fréquences par condition](frequency.csv) détaillent les deux tarifs, y compris les groupes qui ne remplissent pas chaque condition.

## Résultat des portefeuilles sur 178 séances

Du 3 février au 16 octobre 2026, positions ouvertes incluses. Les frais s’appliquent à l’achat et à la vente. Le recul maximal mesure la pire baisse depuis un sommet en tenant compte des variations en séance.

| Compte | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| E105-B | 133 053,52 $ | −10,87 % | 131 896,32 $ | −10,89 % |
| E108-B | 133 039,77 $ | −10,90 % | 131 015,30 $ | −10,92 % |
| E109-A | 133 347,80 $ | −10,90 % | 131 351,22 $ | −10,92 % |
| E109-B, C et D, chacune | 131 253,05 $ | −10,82 % | 130 724,72 $ | −10,85 % |

Le contrôle uniforme U termine à 129 854,69 $ et 129 483,40 $. Les six comptes rejoués achètent chacun 147 fois au premier tarif, dont 14 remplacements et six retours. B, C et D donnent les mêmes montants sur ces six retours. Elles peuvent diverger sur les autres départs.

**PVH explique l’écart entre A et E108-B sur ce parcours.** Son cours avait progressé de 2,03 % pendant l’absence, puis baissé de 5,85 % le jour du signal. A achète 215 actions contre 287 pour E108-B. La vente sur stop du 25 juin coûte 818,09 $ contre 1 092,05 $. La perte évitée représente 273,96 $ sur les 308,03 $ d’avance finale. Les autres 34,06 $ environ proviennent des différences de quantités sur 36 achats ultérieurs. Les calculs utilisent les valeurs avant arrondi.

Au tarif élevé, INTU devient un achat ordinaire et IT un remplacement le 24 février. A achète 63 actions IT contre 85 pour E105-B, ce qui réduit son gain de 411,20 $. Une hausse des frais peut donc modifier les montants investis et les décisions qui suivent.

## Stabilité selon la date de départ

Les 139 fenêtres de 40 séances se chevauchent. Victoires, égalités et défaites comparent les soldes sur les mêmes dates. La médiane de l’écart est nulle dans toutes les lignes.

| Variante | Face à E105-B à 0,08 % | Face à E105-B à 0,18 % | Face à E108-B à 0,08 % | Face à E108-B à 0,18 % |
|---|---:|---:|---:|---:|
| A | 63 / 27 / 49 | 60 / 28 / 51 | 10 / 126 / 3 | 10 / 124 / 5 |
| B | 64 / 23 / 52 | 61 / 25 / 53 | 17 / 111 / 11 | 15 / 111 / 13 |
| C | 64 / 23 / 52 | 60 / 25 / 54 | 17 / 111 / 11 | 16 / 110 / 13 |
| D | 64 / 23 / 52 | 61 / 25 / 53 | 18 / 110 / 11 | 16 / 110 / 13 |

A gagne face à E105-B sur 0, 18, 41 puis 63 des 139 départs à 5, 10, 20 puis 40 séances au premier tarif. À 40 séances, l’écart moyen est de −41,83 $ et passe à −38,16 $ au second tarif. Sur les quatre fenêtres disjointes de 40 séances, A gagne une fois au premier tarif et aucune fois au second. Face à U, A gagne 11 fois sur 139 avec 118 égalités au premier tarif.

A conserve les dix meilleures entrées d’E105-B et réduit le recul sur les parcours de 84 et 78 séances. Elle échoue sur le recul à 178 séances, les 70 victoires requises et la médiane strictement positive à 40 séances. Les parcours longs se terminent tous le 16 octobre. Les archives ont déjà servi aux études précédentes.

## Que se passe-t-il sans les principaux gagnants ?

Écarts de solde d’E109-A sur 178 séances. Chaque scénario recalcule les portefeuilles et conserve les demandes d’origine des pilotes. Le retrait de PVH est un **contrôle exploratoire ajouté après observation**.

| Achats exclus | Face à E105-B à 0,08 % | Face à E105-B à 0,18 % | Face à E108-B à 0,08 % | Face à E108-B à 0,18 % |
|---|---:|---:|---:|---:|
| Aucun | +294,28 $ | −545,11 $ | +308,03 $ | +335,91 $ |
| INTU le 24 février et TSEM le 10 mars | +448,06 $ | +228,96 $ | +309,23 $ | +371,25 $ |
| Les deux titres sur toute la période | +1 020,44 $ | +1 422,72 $ | +291,69 $ | +493,30 $ |
| PVH le 24 juin uniquement | −421,64 $ | −1 250,18 $ | 0,00 $ | 0,00 $ |

Les deux dates INTU et TSEM touchent 16 départs, rejoués à chaque tarif. Les autres ne contenaient aucune demande concernée. Après exclusion, A gagne à 40 séances sur 64 départs au premier tarif et 61 au second. Le retrait de ces deux achats ne suffit donc pas à valider A.

## Décision et piste E110

Conserver les suivis virtuels E98-B et E105-B. Aucun changement de production. Pour E110, vérifier d’abord si la correction pendant l’absence apporte une information sur les **achats ordinaires**. À 0,08 %, E105-B offre 109 couples date-titre de retour en achat ordinaire. Parmi eux, 23 sont déjà des remplacements sur un autre départ. Les écarter laisse 86 cas supplémentaires à étudier, avant contrôle des sorties disponibles. Ce décompte exploratoire vient des achats de T joints aux demandes sur départ, tarif, date et titre, après retrait des remplacements exécutés puis déduplication. Garder la définition de A fixe et prévoir une période inédite pour la validation.

## Contrôles et reproduction

1 668 simulations principales, 58 320 achats et 6 360 sorties sur stop relevé vérifiées. Les deux témoins reproduisent 23 120 observations quotidiennes d’E108, ainsi que leurs ordres, plans et réservations. Les 258 fenêtres de cours distinctes sont complètes et contrôlées par un second calcul. Les 225 tests ciblés d’E78 à E109 ont réussi. Joblib a utilisé le nombre de cœurs logiques après un avertissement.

[Comptes](accounts.csv) · [Soldes](daily.csv) · [Comparaisons](paired.csv) · [Fenêtres disjointes](disjoint.csv) · [Soldes par horizon](effects.csv) · [Critères](decision.csv) · [Contributions](contributions.csv)

[Demandes et signaux](requests.csv) · [Remplacements](replacements.csv) · [Quantités](entries.csv) · [Positions](lots.csv) · [Ordres](orders.csv) · [Sorties fictives](shadow.csv) · [Réservations](locks.csv)

[Scénarios](sensitivity.csv) · [Comparaisons sans les deux achats](omitted_pairs.csv) · [Soldes après exclusion](omitted_effects.csv) · [Fenêtres disjointes après exclusion](omitted_disjoint.csv) · [Empreintes de contrôle](manifest.json)

Depuis la racine du projet, avec l’environnement existant et les archives locales, exécuter dans cet ordre.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e109_signals
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e109_replay
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e109_review
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e109_sensitivity
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e109_chart
.\.venv\Scripts\python.exe -X utf8 -m pytest --no-cov -o addopts= -q tests/test_us_e109_rebond.py
```
