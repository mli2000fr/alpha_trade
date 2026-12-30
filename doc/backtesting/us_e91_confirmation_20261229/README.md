# E91 · La trajectoire du titre confirme-t-elle celle des pilotes ?

**Exiger les deux signaux réduit parfois le risque, mais coûte une partie des gains.** Sur 178 séances, la double confirmation C termine 130 $ devant E87-B et 27 $ derrière le premier palier d’E90-C, avec 100 000 $ au départ. Par rapport à ce palier, la baisse maximale passe de 14,68 % à 14,57 %. Sur 139 départs de 40 séances, C améliore le solde face au premier palier 32 fois et le dégrade 45 fois.

Aucune variante ne satisfait les [critères fixés avant simulation](protocole.md). Aucun portefeuille virtuel ajouté, aucune modification du batch, des modèles ou des ordres chez le courtier.

![Soldes comparés au bout de 40 séances avec et sans confirmation](e91.png)

## Ce que l’on compare

Les cinq pilotes sont les portefeuilles simulés qui proposent les titres. On additionne leurs capitaux après frais à la clôture. L’étude concerne les nouveaux achats déjà réduits par [E87-B](../us_e87_priorite_20261229/README.md), lorsque les pilotes reculent sur une, cinq et dix séances à la fois.

- **Les pilotes ralentissent leur baisse** quand les deux derniers rendements journaliers sont négatifs et que la dernière perte est moins forte.
- **Le titre confirme** quand son rendement sur les deux dernières séances dépasse celui des deux séances précédentes et celui des pilotes sur les deux dernières séances. Les cinq clôtures nécessaires sont connues avant l’ouverture. Les cours tiennent compte des divisions d’actions. Les dividendes interviennent dans la simulation du portefeuille, la comparaison des titres repose sur les prix.

Par exemple, avant l’achat du 12 octobre, GPI est passé de −3,66 % sur le premier bloc de deux séances à −0,26 % sur le second. Les pilotes ont perdu 1,13 % sur le second bloc. GPI satisfait donc les deux conditions malgré une performance encore négative.

**A** conserve la réduction d’E87-B. **B** reprend uniquement le premier palier d’[E90-C](../us_e90_ralentissement_20261229/README.md). **C** exige que le titre confirme le ralentissement des pilotes. **D** accepte aussi les titres qui confirment lorsque les pilotes baissent sans ralentissement. Chaque intervention rend un quart du montant retiré. Pour un achat ramené de 10 000 $ à 8 000 $, cela donne 8 500 $ avant arrondi. Le classement, les sorties et les cinq places disponibles restent identiques.

### Les quatre situations observées

Sur 178 séances à 0,08 % par côté, 88 propositions de titres répondent aux conditions de faiblesse et de réduction. Plusieurs propositions peuvent arriver le même jour. Les témoins U et N isolent les deux cas où les signaux divergent.

| Pertes des pilotes | Titre | Propositions | Règles qui augmentent la demande |
|---|---|---:|---|
| Ralentissement | Confirme | 7 | B, C, D |
| Ralentissement | Ne confirme pas | 20 | B, U |
| Sans ralentissement | Confirme | 12 | D, N |
| Sans ralentissement | Ne confirme pas | 49 | Aucune |

Les 7 demandes de C conduisent à **5 achats avec plus d’actions** que A. Pour B, 27 demandes conduisent à 11 achats augmentés. Les autres demandes peuvent rester sans exécution ou donner la même quantité. Les six règles réalisent chacune 142 achats sur ce parcours.

## Résultats

Chaque simulation démarre sans position avec 100 000 $. Les trois parcours finissent le 16 octobre 2026. Les soldes incluent les positions encore ouvertes. La baisse maximale tient compte des mouvements en cours de séance. Les deux dernières colonnes reprennent le parcours du 3 février à 0,18 % de frais par côté. Les autres colonnes utilisent 0,08 %. Montants en dollars, écarts calculés avant arrondi.

| Règle | 3 fév. · 178 séances | Baisse maximale | 18 juin · 84 séances | 29 juin · 78 séances | 178 à frais élevés | Baisse à frais élevés |
|---|---:|---:|---:|---:|---:|---:|
| A · E87-B | 111 775 | −14,57 % | 125 225 | 102 536 | 106 017 | −15,34 % |
| B · Premier palier E90-C | 111 933 | −14,68 % | 125 363 | 102 651 | 106 248 | −15,45 % |
| C · Double confirmation | 111 906 | −14,57 % | 125 253 | 102 602 | 106 241 | −15,34 % |
| D · Titre en période faible | 111 799 | −14,62 % | 125 253 | 102 602 | 106 125 | −15,38 % |
| U · Pilotes sans confirmation | 111 806 | −14,68 % | 125 322 | 102 580 | 106 112 | −15,45 % |
| N · Titre sans ralentissement des pilotes | 111 650 | −14,62 % | 125 225 | 102 536 | 105 976 | −15,38 % |

B, C et D conservent les dix meilleures entrées de A. C termine devant A sur les trois parcours aux deux tarifs. À 0,08 %, C termine derrière B de 27 $, 110 $ et 49 $ respectivement. À 0,18 %, elle termine 7 $ derrière B sur 178 séances. La baisse maximale de C sur 178 séances reste identique à celle de A aux deux tarifs.

### Après 40 séances sur 139 départs

« Supérieur » signifie que le solde final dépasse celui du comparateur, même quand les deux comptes finissent sous 100 000 $.

| Comparaison | Frais par côté | Supérieur | Identique | Inférieur | Écart moyen | Baisse maximale moindre / plus forte |
|---|---:|---:|---:|---:|---:|---:|
| B face à A | 0,08 % | 53 | 55 | 31 | +27,94 $ | 14 / 45 |
| C face à A | 0,08 % | 28 | 107 | 4 | +7,98 $ | 13 / 9 |
| D face à A | 0,08 % | 45 | 71 | 23 | +11,41 $ | 14 / 33 |
| **C face à B** | **0,08 %** | **32** | **62** | **45** | **−19,96 $** | **44 / 10** |
| B face à A | 0,18 % | 58 | 52 | 29 | +21,67 $ | 18 / 45 |
| C face à A | 0,18 % | 26 | 107 | 6 | +6,66 $ | 10 / 12 |
| D face à A | 0,18 % | 39 | 68 | 32 | +5,68 $ | 8 / 39 |
| C face à B | 0,18 % | 30 | 60 | 49 | −15,01 $ | 41 / 16 |

Sur les 77 départs où le solde de C diffère de B à 0,08 %, l’écart médian est de −16 $. À 0,18 %, cet écart atteint −13,90 $ sur 79 départs. Le filtre atténue plus souvent la baisse maximale qu’il ne l’aggrave, au prix d’une diminution du solde moyen.

Sur l’ensemble des départs, les écarts médians de B, C et D face à A sont nuls. Aucune règle n’atteint les 70 victoires demandées. Après cinq et dix séances les comptes concordent, conformément à la période initiale sans intervention. Après vingt séances C dépasse A 10 fois à 0,08 %, fait jeu égal 126 fois et finit derrière 3 fois.

## Pertes évitées et bénéfices manqués

Sur 178 séances à 0,08 %, C garde les achats de B mais en réduit six. Les lignes ci-dessous mesurent les écarts de bénéfice réalisé sur ces six opérations, appariées par titre et date d’ouverture.

| Achat | Actions en moins | Effet de C face à B |
|---|---:|---:|
| SMPL · 13 avril | 23 | −59,82 $ |
| FOUR · 9 juin | 31 | +60,42 $ |
| INTU · 11 juin | 3 | +57,94 $ |
| RMBS · 2 septembre | 15 | −3,98 $ |
| AMAT · 16 septembre | 1 | −47,65 $ |
| DKS · 16 septembre | 4 | −47,46 $ |

Le filtre évite 118,36 $ de pertes et laisse passer 158,91 $ de bénéfices, soit **−40,55 $** sur ces opérations. L’écart final du compte est de **−26,81 $** après les effets sur les liquidités, les achats ultérieurs et les positions restantes. Aux frais élevés, les écarts réalisés sont de +120,24 $ et −140,61 $.

Les cinq achats renforcés par C face à A concernent SHAK, ALNY, AMN, MTRN et GPI, tous à partir du 27 juillet. Quatre sont clôturés avec un supplément réalisé net de 85,10 $. GPI reste ouvert. Dans D, accepter le signal du titre sans ralentissement des pilotes ajoute cinq renforcements face à C. Les quatre clôturés coûtent ensemble 96,37 $. HUBG reste ouvert. Le portefeuille D finit 107,20 $ derrière C.

## Robustesse et suite proposée

- **Peu de dates distinctes.** Deux fenêtres voisines partagent 39 séances sur 40. Les 48 achats renforcés de C face à A dans les fenêtres à 0,08 % se concentrent sur seulement 11 dates. Sur quatre fenêtres disjointes, C dépasse A une fois et finit trois fois à égalité, aux deux tarifs.
- **Sensibilité à un seul achat.** On remet chaque achat renforcé de C, à tour de rôle, au montant de A, puis on rejoue le compte. C garde entre 60 $ et 141 $ d’avance sur A à 0,08 %, entre 74 $ et 232 $ à 0,18 %. En revanche, face à B, conserver le montant de B pour le seul achat de SMPL suffirait à faire passer C de −27 $ à +21 $ au tarif ordinaire.
- **Sensibilité aux dates répétées.** Pour chaque date d’achat modifiée, on retire toutes les fenêtres où elle intervient. À 0,08 %, l’écart moyen de C face à A reste positif, de +3,87 $ à +8,18 $. Face à B, il reste négatif, de −23,49 $ à −11,61 $. Ce contrôle ne crée pas de données indépendantes.

**Piste E92.** Séparer les deux composantes de la confirmation, l’amélioration du titre par rapport à sa propre trajectoire et sa performance relative aux pilotes. Comparer chacune au premier palier d’E90-C et à leur combinaison, en gardant la taille des achats et les horizons fixes. Réserver toute conclusion de déploiement à de nouvelles périodes.

## Vérification et reproduction

Les 1 668 comptes incluent les deux témoins. Les 11 560 observations quotidiennes de A concordent avec E90. Les 284 bilans de B à 40 séances ou plus reproduisent le premier palier isolé d’E90-C. Les 1 971 couples titre et date ont été contrôlés à partir des prix archivés. Aucun historique de cinq clôtures manquant. Les tests couvrent notamment la chronologie, les divisions, les égalités, les cours absents et la séparation des positions ouvertes et clôturées.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e91_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e91_review
.\.venv\Scripts\python.exe -m pytest --no-cov -o addopts= -q tests/test_us_e91_confirmation.py
```

- [Comptes](accounts.csv), [horizons](horizons.csv), [comparaisons par calendrier](comparisons.csv), [comparaisons directes](paired.csv), [critères face à A](decision.csv) et [face à B](confirmation.csv).
- [Signaux](signals.csv), [trajectoires des titres](features.csv), [demandes](requests.csv), [plans](plans.csv), [ordres simulés](orders.csv) et [capital quotidien](daily.csv).
- [Activité](activity.csv), [achats concernés](events.csv), [effet réalisé](impact.csv), [contributions](contributions.csv), [meilleures entrées](winners.csv), [sensibilité par achat](sensitivity.csv), [retrait des dates répétées](drop_date.csv) et [empreintes de contrôle](manifest.json).
