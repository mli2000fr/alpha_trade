# E86 · Repérer la baisse de fiabilité d’un pilote

**D, la réduction progressive, termine à 118 809 $ contre 109 520 $ pour A sur les 178 séances.** Le recul maximal passe de 17,88 % à 15,43 % à 0,08 % de frais par côté. Le résultat varie fortement avec le point de départ. Sur les fenêtres de quarante séances, D devance A seulement 63 fois sur 139 et accuse un retard médian de 393 $. Aucune variante ne satisfait les critères du [protocole](protocole.md). Aucun changement du batch, des modèles ou des portefeuilles virtuels.

## Quatre manières de pondérer les mêmes propositions

Comme dans [E85](../us_e85_transition_20261229/README.md), cinq pilotes préparés vingt séances à l’avance servent à calculer les voix. Cinq pilotes lancés au démarrage produisent les propositions d’achat. Les deux groupes utilisent les mêmes modèles R81 à R85. Chaque portefeuille évalué commence avec 100 000 $ et aucune position. Les performances des pilotes incluent les frais et les positions en cours à la clôture du signal.

- **A** conserve les voix quotidiennes d’E85-A.
- **B** réduit le poids d’un pilote dès que son rendement est inférieur à la médiane des cinq sur 5 et 10 séances à la fois. La pénalité disparaît dès que ce double signal cesse.
- **C** exige aussi une confirmation sur 20 séances puis sur 60 quand cet historique est disponible.
- **D** augmente la pénalité par quarts en cas de faiblesse sur 5 et 10 séances. Elle la réduit par quarts quand les deux rendements redeviennent supérieurs à la médiane. Dans les autres cas, elle garde le niveau atteint.

Pour une voix de référence de 20 % et une capacité de redistribution suffisante, quatre jours de faiblesse successifs la font passer à 18,75 %, 17,50 %, 16,25 % puis 15 %. Les autres pilotes sans pénalité récupèrent cette influence, dans la limite de 30 % chacun. Les voix servent à classer et à dimensionner les prochains achats. Un signal ne provoque aucune vente forcée. Si les cinq pilotes sont pénalisés, la pondération revient à A faute de destinataire. Ce cas se produit six jours pour D sur les 178 séances à 0,08 %.

## Les parcours longs

Soldes au 16 octobre 2026 avec 0,08 % de frais à l’achat et à la vente. Le recul maximal mesure la baisse depuis un sommet en tenant compte des observations en cours de séance, pour un départ le 3 février. Les deux dernières colonnes reprennent ce départ avec 0,18 % de frais par côté.

| Règle | 3 février · 178 séances | Recul | 18 juin · 84 séances | 29 juin · 78 séances | 178 séances à 0,18 % | Recul à 0,18 % |
|---|---:|---:|---:|---:|---:|---:|
| A · Référence | 109 520 $ | −17,88 % | 127 451 $ | 103 354 $ | 103 206 $ | −18,71 % |
| B · Rapide | 107 996 $ | −17,33 % | 127 438 $ | 102 624 $ | 109 147 $ | −15,59 % |
| C · Confirmation | 103 632 $ | −17,73 % | 129 657 $ | 101 863 $ | 101 093 $ | −18,10 % |
| **D · Progressive** | **118 809 $** | **−15,43 %** | 115 685 $ | **110 063 $** | **109 674 $** | −20,35 % |

Au 17 juin, sur le parcours lancé en février, D valait 87 895 $ contre 93 621 $ pour A. Son avantage final vient de la seconde partie du parcours. Un lancement en espèces le 18 juin mène à un autre résultat, avec 11 766 $ de retard sur A. Les frais modifient aussi les classements et les quantités d’actions entières. À 0,18 %, le recul de D dépasse celui de A de 1,63 point.

Sur les 178 séances au tarif de base, le témoin sans préparation T termine à 107 552 $, le modèle commun E82-A à 98 812 $ et la moyenne des probabilités E82-B à 110 991 $. Ces trois témoins proviennent des archives d’E85.

![Capital depuis le 3 février et distribution des écarts sur quarante séances](e86.png)

## Pertes et grands gagnants

Sur les 178 séances à 0,08 %, D réduit de 6 490 $ la somme des pertes sur opérations clôturées. Il conserve six des dix meilleures entrées de A, contre huit exigées. Une entrée est considérée comme conservée si le titre et la date d’achat coïncident. Le nombre d’actions et la sortie peuvent différer.

| Règle | Gains réalisés | Pertes réalisées | Dix meilleures entrées de A conservées |
|---|---:|---:|---:|
| A | 84 862 $ | −78 297 $ | 10/10 |
| B | 89 391 $ | −81 743 $ | 9/10 |
| C | 85 125 $ | −82 129 $ | 9/10 |
| D | 86 872 $ | −71 807 $ | 6/10 |

D manque les entrées de A sur ZD le 26 février, TWO le 17 mars, VYX le 27 avril et SHAK le 27 juillet. Les soldes finaux incluent aussi les positions encore ouvertes. Les montants réalisés ne suffisent donc pas à reconstituer ces soldes.

## Stabilité sur 139 lancements

Chaque séance du 3 février au 21 août constitue un départ. Les écarts sont calculés face à A pour chaque date avant de prendre la médiane.

| Règle | Victoires à 0,08 % | Écart médian | Soldes sous 100 000 $ | Victoires à 0,18 % | Écart médian à 0,18 % |
|---|---:|---:|---:|---:|---:|
| B | 58/139 | −76 $ | 46 | 53/139 | −266 $ |
| C | 62/139 | −11 $ | 45 | 63/139 | −10 $ |
| D | 63/139 | −393 $ | 38 | 66/139 | −310 $ |

À 0,08 %, D termine sous le capital initial moins souvent que A (38 contre 42), tout en finissant derrière A dans 76 cas. Les écarts de D vont de −12 757 $ à +11 349 $. Sur les quatre fenêtres disjointes retenues avant le calcul, D gagne une fois, B et C deux fois. Sur les 90 dates supplémentaires déjà étudiées par E85, B, C et D gagnent respectivement 34, 36 et 39 fois. Deux fenêtres consécutives partagent 39 séances. Ces essais ne sont donc pas indépendants.

## Les alertes annoncent-elles une faiblesse durable ?

Sur le parcours commencé le 3 février, pour chaque clôture où au moins un pilote est pénalisé et un autre reste disponible, mesurer le rendement moyen des pilotes pénalisés sur les cinq séances suivantes, puis soustraire celui des autres. Une valeur négative correspond à une faiblesse qui persiste en moyenne. Les cinq dernières séances doivent être disponibles intégralement. Le contrôle utilise les rendements futurs uniquement après les décisions.

| Règle à 0,08 % | Dates évaluables | Écart sur les pilotes préparés | Écart sur les pilotes qui proposent les titres |
|---|---:|---:|---:|
| B | 161 | +0,06 point | −0,05 point |
| C | 131 | −0,45 point | −0,16 point |
| D | 168 | +0,04 point | −0,28 point |

La dernière colonne est un contrôle exploratoire ajouté après le replay. Il reporte les mêmes alertes sur le groupe qui propose effectivement les achats. Pour D, les pilotes signalés de ce groupe restent derrière les autres dans 95 des 168 observations. Pour C, la faiblesse moyenne est plus nette dans le groupe qui a servi au calcul. Ces comparaisons portent sur des dates rapprochées où une même alerte peut se prolonger. Elles mesurent une sous-performance relative des comptes simulés. Elles ne démontrent pas une inversion des probabilités du modèle Per Symbol.

**Apport des 60 séances.** Avec vingt séances de préparation, le contrôle à soixante séances intervient à la 41ᵉ décision. Les quarante premières décisions de C et du contrôle C20 sont donc identiques. Au tarif de base, ajouter le filtre à soixante séances modifie le solde de +4 $, −10 $ et +116 $ selon les trois départs longs. La confirmation seule ne suffit pas à accroître le rendement sur la période principale.

## Décision et suite

Aucune règle ne gagne sur au moins 70 fenêtres face à A. D mérite une nouvelle expérience pour comprendre la réduction des pertes et la perte de grandes opérations gagnantes. **Piste E87** — Mesurer la dégradation sur les pilotes qui proposent les titres, puis comparer une réduction de la taille des achats à une modification de leur priorité. Conserver un témoin aux listes et poids inchangés. Cette séparation aiderait à identifier si l’effet vient du signal ou de la manière dont il transforme les achats.

## Contrôles et reproduction

1 112 simulations principales et six contrôles C20. Les 11 560 observations quotidiennes de A et ses voix concordent avec E85. Les alertes sont reconstruites indépendamment à partir des soldes des pilotes. Le contrôle porte aussi sur les dates de signal, les frais, les soldes, les actions entières et la limite de cinq positions. Les limites des données de prix, de l’univers fixe et du réemploi des mêmes séances que dans les expériences précédentes restent applicables.

Depuis la racine du projet, avec les archives E82 à E85 disponibles, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e86_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e86_review
.\.venv\Scripts\python.exe -m pytest -q tests/test_us_e86_fiabilite.py
```

[Comptes](accounts.csv) · [Critères](decision.csv) · [Comparaisons](comparisons.csv) · [Résultats par durée](horizons.csv) · [Contributions](contributions.csv) · [Pilotes préparés](pilots.csv) · [Diagnostic à cinq séances](forward.csv) · [Transfert des alertes](transfer.csv) · [Soldes](daily.csv) · [Voix et pénalités](weights.csv) · [Propositions](plans.csv) · [Ordres simulés](orders.csv) · [Empreintes](manifest.json)
