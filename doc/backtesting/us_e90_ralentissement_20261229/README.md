# E90 · Investir dès que les pertes ralentissent ?

**Le premier palier mérite une nouvelle vérification.** La règle progressive C a repéré six épisodes sur les 178 séances. Dans cinq cas, le capital des pilotes était plus élevé cinq séances après le premier signal. En conservant uniquement le premier palier, le portefeuille termine 157 $ devant E87-B à 0,08 % de frais par côté et 231 $ devant à 0,18 %. Cette séparation des paliers a été décidée après examen des résultats. Six épisodes restent insuffisants pour valider la règle.

**Aucune des trois variantes prévues ne satisfait le [protocole](protocole.md).** Aucun ajout au suivi virtuel, aucun changement de modèle, de batch ou d’ordre chez le courtier.

![Comparaison des trois variantes sur 139 départs et sensibilité au meilleur supplément investi](e90.png)

## Ce que l’on change

[E89](../us_e89_reprise_20261229/README.md) attendait plusieurs hausses. E90 commence plus tôt, lorsque le capital cumulé de cinq portefeuilles simulés, les pilotes, baisse encore à la fois sur cinq et sur dix séances. On utilise les clôtures disponibles avant l’ouverture suivante. On garde le classement, les sorties et les positions déjà détenues. Les dix premières décisions restent identiques.

- **A** reprend [E87-B](../us_e87_priorite_20261229/README.md). Chaque pilote en difficulté peut voir son montant réduit de 25 % au maximum. Le témoin N reprend E87-A sans cette réduction.
- **B** rend la moitié du montant retiré à la première hausse après deux pertes dont la seconde est moins forte. Le témoin U exige seulement une hausse après une perte.
- **C** rend un quart du montant retiré dès la seconde perte moins forte. Chaque hausse consécutive fait ensuite passer la fraction à 50 %, 75 % puis 100 % tant que la période reste faible. Une stagnation ou une nouvelle perte interrompt la progression. Deux pertes de moins en moins fortes peuvent amorcer un nouveau cycle.
- **D** compare deux blocs successifs de deux séances. Si le premier perd 4 % et le second 3 %, on rend un quart du montant retiré. Si le second revient à zéro ou progresse, on rend tout.

Par exemple, pour un achat prévu à 10 000 $ et réduit à 8 000 $, le premier palier de C ajoute 500 $. Le montant demandé passe à 8 500 $. Les liquidités, les cinq places disponibles et l’arrondi en actions entières déterminent la quantité exécutée.

## Résultats des règles fixées à l’avance

Chaque compte part de 100 000 $ sans position. Les trois parcours finissent le 16 octobre 2026. La baisse maximale inclut les mouvements en cours de séance. Soldes en dollars, écarts calculés avant arrondi.

| Règle | 3 fév. · 178 séances | Baisse maximale | 18 juin · 84 séances | 29 juin · 78 séances | 178 séances, frais élevés | Baisse maximale, frais élevés |
|---|---:|---:|---:|---:|---:|---:|
| A · E87-B | 111 775 | −14,57 % | 125 225 | 102 536 | 106 017 | −15,34 % |
| B · Première hausse après ralentissement | 111 781 | −14,58 % | 125 225 | 102 536 | 105 274 | −15,36 % |
| C · Par paliers | 111 935 | −14,69 % | 125 363 | 102 651 | 105 492 | −15,47 % |
| D · Deux blocs | 113 119 | −14,69 % | 125 121 | 102 414 | 106 526 | −15,47 % |
| U · Première hausse après une perte | 112 288 | −14,62 % | 125 225 | 102 536 | 106 161 | −15,39 % |
| N · Aucune réduction individuelle | 109 520 | −17,88 % | 127 451 | 103 354 | 103 206 | −18,71 % |

Les frais ordinaires sont de 0,08 % à l’achat et à la vente, les frais élevés de 0,18 % par côté. Les frais modifient aussi la trajectoire des pilotes et peuvent donc changer les signaux. B, C et D conservent chacune les dix meilleures entrées de A. Toutes aggravent la baisse maximale sur 178 séances aux deux tarifs.

### Comparaison après 40 séances

Nombre de soldes supérieurs, identiques ou inférieurs à A sur les mêmes 139 dates de départ. Le protocole exigeait notamment 70 victoires et un écart médian positif aux deux tarifs. Les six écarts médians sont nuls.

| Règle | Frais | Supérieur | Identique | Inférieur | Écart moyen |
|---|---:|---:|---:|---:|---:|
| B | 0,08 % | 8 | 119 | 12 | +3 $ |
| C | 0,08 % | 53 | 52 | 34 | +26 $ |
| D | 0,08 % | 44 | 48 | 47 | +24 $ |
| B | 0,18 % | 9 | 118 | 12 | +1 $ |
| C | 0,18 % | 54 | 49 | 36 | +14 $ |
| D | 0,18 % | 40 | 46 | 53 | +13 $ |

À 0,08 %, B dépasse le témoin U 22 fois, fait jeu égal 101 fois et finit derrière 16 fois. Son écart moyen est de −14 $. L’intérêt d’exiger deux pertes décroissantes avant d’attendre la hausse reste incertain.

Deux départs voisins ont 39 séances sur 40 en commun. Les 203 achats renforcés de C dans ces fenêtres ne couvrent que 37 dates distinctes. Sur les quatre fenêtres disjointes à 0,08 %, B et C n’obtiennent aucune victoire et D en obtient deux. Ces observations reposent sur des données déjà étudiées.

## Les faux départs et les achats réellement modifiés

Au tarif ordinaire, 44 journées sur 178 répondent au critère de faiblesse, regroupées en 16 périodes continues. On mesure le capital des pilotes cinq séances après le premier signal de chaque période. Un recul constitue un faux départ. On écarte les mesures qui se chevauchent ou qui manquent de recul. Les dates de ce tableau correspondent aux ouvertures où la règle peut s’appliquer.

| Règle | Périodes avec signal | Périodes avec achat augmenté | Achats avec plus d’actions | Faux départs sur périodes mesurables |
|---|---:|---:|---:|---:|
| B | 2 | 1 | 1 | 1 sur 2 |
| C | 6 | 6 | 12 | 1 sur 6 |
| D | 9 | 5 | 13 | 4 sur 9 |
| U | 6 | 3 | 4 | 3 sur 5 |

Pour C, les premiers signaux des 13 avril, 9 juin, 27 juillet, 1er et 16 septembre précèdent une hausse du capital collectif. Celui du 12 octobre précède une baisse de 2,2 %. À 0,18 %, C compte un faux départ sur sept épisodes. Ces chiffres décrivent la trajectoire des pilotes. Le 9 juin, par exemple, les pilotes gagnent environ 2 % dans les cinq séances suivantes, alors que les achats renforcés pendant la période du 5 au 12 juin coûtent finalement 122 $ au portefeuille à 0,08 %. Les rendements futurs ne sont utilisés que pour le bilan.

## Contrôles complémentaires après examen des résultats

**Une seule opération explique l’avance de D.** Le 26 février, D achète 382 actions ZD contre 287 pour A. Le rendement des pilotes sur deux séances est déjà remonté de −3,22 % à +1,86 %. La position dégage 1 243 $ de bénéfice supplémentaire à la clôture du lot. Le mouvement exceptionnel de ZD a été documenté dans [E82](../us_e82_consensus_20261229/README.md).

En gardant uniquement cet achat au montant demandé par A puis en rejouant les opérations suivantes, l’avance de D passe de +1 343 $ à **−107 $**, et de +509 $ à **−880 $** aux frais élevés. Ce calcul tient compte des liquidités et des quantités ultérieures. En rétablissant les montants de A pour toute la période du 18 au 26 février, D garde 54 $ d’avance au tarif ordinaire.

**C résiste mieux au retrait d’un seul épisode à 0,08 %.** Quand on revient aux montants de A sur chacune des six périodes à tour de rôle, l’avance restante va de 32 $ à 282 $. À 0,18 %, C perd 525 $ face à A. Remettre les montants de A du 31 août au 3 septembre fait passer cet écart à +240 $. Ces contrôles mesurent la sensibilité du portefeuille et ne constituent pas des règles de sélection.

### Séparer le ralentissement et la hausse

Pour C, on isole le premier palier pendant une baisse quotidienne, puis les paliers déclenchés par les hausses. Pour D, on sépare les blocs récents encore négatifs de ceux revenus à zéro ou au-dessus. Chaque ligne est une simulation complète face à A. Les écarts ne s’additionnent pas car le capital disponible change à chaque achat.

| Signal conservé seul | Écart sur 178 à 0,08 % | Écart sur 178 à 0,18 % | Victoires / égalités / défaites sur 40 séances à 0,08 % | À 0,18 % |
|---|---:|---:|---:|---:|
| C · Premier palier | +157 $ | +231 $ | 53 / 55 / 31 | 58 / 52 / 29 |
| C · Paliers après hausse | +6 $ | −743 $ | 5 / 122 / 12 | 5 / 119 / 15 |
| D · Bloc encore négatif | +10 $ | +13 $ | 40 / 67 / 32 | 35 / 67 / 37 |
| D · Bloc à zéro ou positif | +1 278 $ | +485 $ | 19 / 90 / 30 | 22 / 85 / 32 |

Le premier palier seul de C est devant A sur les trois parcours aux deux tarifs. Sur 178 séances, sa baisse maximale atteint 14,68 % contre 14,57 % pour A au tarif ordinaire, puis 15,45 % contre 15,34 % aux frais élevés. Sur les 139 départs à 0,08 %, il réduit la baisse maximale 14 fois et l’aggrave 45 fois. Il reste sous le seuil de 70 victoires et l’écart médian de solde est nul. Ce résultat exploratoire doit être confirmé sur d’autres épisodes.

**Piste E91.** Vérifier si le titre proposé ralentit lui aussi sa baisse au moment où les pilotes se stabilisent. Comparer le premier palier seul à la même règle exigeant cette confirmation, mesurer le nombre de cas disponibles et les pertes évitées ou gains manqués. Garder les seuils fixes et séparer les nouvelles périodes de celles déjà explorées.

## Reproduction et contrôles

Les 1 668 comptes du protocole incluent les témoins. Les 23 120 observations quotidiennes de A et N concordent avec E87. Un second calcul vérifie les signaux, les dates, les frais et les tailles demandées. Les simulations complémentaires reproduisent les trajectoires intégrales de C et D avant comparaison des phases.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e90_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e90_review
.\.venv\Scripts\python.exe -m pytest --no-cov -o addopts= -q tests/test_us_e90_ralentissement.py
```

- [Comptes](accounts.csv), [horizons](horizons.csv), [comparaisons](comparisons.csv), [témoins](controls.csv), [décision](decision.csv).
- [Périodes faibles](episodes.csv), [répétitions](repeats.csv), [activité](activity.csv), [événements](events.csv), [gains et pertes](contributions.csv), [meilleures entrées](winners.csv).
- [Sensibilité par période](sensitivity.csv), [par achat](single_entry.csv), [séparation des phases](phases.csv).
- [Signaux](signals.csv), [demandes](requests.csv), [plans](plans.csv), [ordres simulés](orders.csv), [capital quotidien](daily.csv), [empreintes de contrôle](manifest.json).
