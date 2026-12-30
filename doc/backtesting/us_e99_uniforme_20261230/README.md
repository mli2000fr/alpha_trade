# E99 · Faut-il réduire tous les achats à 50 % pendant les alertes ?

**La règle uniforme conserve 77,6 % de l’amélioration observée entre E96-C et E98-B sur le parcours principal.** En passant de 75 % à 50 % pour tous les achats pendant les alertes, le solde augmente de 4 060,60 $. Les exceptions d’E98-B ajoutent 1 172,12 $ sur ce même parcours. Leur résultat dépend fortement d’un seul titre, CLB.

## Ce qui change

On garde les signaux de [l’expérience E98](../us_e98_consensus_20261229/README.md). À la clôture, il faut au moins un pilote gagnant et un perdant sur cinq séances, avec un écart d’au moins cinq points, supérieur à celui du bloc de cinq séances précédent. Cette alerte est commune aux comptes. Les dix premières décisions restent inchangées.

Pour une demande de 10 000 $ avant protection mixte, E99 uniforme investit 5 000 $ en cas d’alerte, quel que soit le nombre de pilotes proposant le titre. E98-B prévoit 5 000 $ avec une ou deux voix, 7 500 $ avec trois et 10 000 $ avec quatre ou cinq. Le taux de 50 % remplace celui de 75 % d’E96-C. Les réductions ne se cumulent pas. Aucun titre de remplacement n’est ajouté.

J’ai aussi testé les deux exceptions séparément pour distinguer l’effet de trois voix de celui de quatre ou cinq voix. Le témoin U reprend le budget théorique quotidien d’E98-B avec un taux commun à tous les titres. [Protocole avant replay](protocole.md).

## Résultats au 16 octobre 2026

Capital initial de 100 000 $ par départ. Les soldes incluent les positions encore ouvertes. La baisse maximale mesure le recul depuis un sommet en tenant compte des variations en séance. Frais de 0,08 % à l’achat comme à la vente, sauf dans la dernière colonne.

| Compte | Montant conservé en alerte selon les voix (1–2 / 3 / 4–5) | Solde sur 178 séances | Baisse maximale | Solde à 0,18 % par côté |
|---|---|---:|---:|---:|
| R · E96-C | 75 / 75 / 75 % | 114 058,88 $ | −13,43 % | 110 313,42 $ |
| A · E98-B | 50 / 75 / 100 % | 119 291,60 $ | −12,43 % | 114 071,42 $ |
| **B · E99 uniforme** | **50 / 50 / 50 %** | **118 119,48 $** | **−12,35 %** | **113 002,83 $** |
| C · Exception trois voix | 50 / 75 / 50 % | 117 914,18 $ | −12,43 % | 112 794,62 $ |
| D · Exception quatre ou cinq voix | 50 / 50 / 100 % | 119 511,01 $ | −12,35 % | 114 310,38 $ |
| U · E98-U | Taux variable commun | 118 471,51 $ | −12,39 % | 113 338,31 $ |

Sur les départs du 18 juin et du 29 juin, les comptes A, B, C et D ont exactement le même solde final au tarif ordinaire, respectivement 126 309,51 $ après 84 séances et 103 270,41 $ après 78 séances. Ils restent également à égalité aux frais élevés.

![Décomposition du gain et comparaison à quarante séances](e99.png)

## Six dates expliquent la différence

Du 3 février au 16 octobre, sur 53 séances d’alerte, les règles A et B proposent les mêmes montants sur 47 dates. Sur les six autres, une seule demande change chaque fois. Pour chacune des 64 combinaisons possibles à chaque tarif, le simulateur applique les exceptions choisies dans l’ordre réel des séances et recalcule tout le portefeuille. Les contributions ci-dessous répartissent les effets combinés selon la méthode de Shapley. Elles incluent les conséquences des achats sur les liquidités et les transactions suivantes.

| Ouverture | Titre | Voix | Quantité E98-B | Quantité E99 uniforme | Contribution à l’avance d’E98-B |
|---|---|---:|---:|---:|---:|
| 24 avril | EPAM | 3 | 94 | 63 | −206,14 $ |
| 8 juin | BLKB | 3 | 207 | 138 | −121,09 $ |
| 9 juillet | OLLI | 3 | 203 | 136 | +336,74 $ |
| 24 juillet | LBRT | 3 | 0 | 0 | 0,00 $ |
| 30 juillet | CLB | 5 | 1 494 | 747 | +1 384,16 $ |
| 19 août | PLAB | 3 | 419 | 276 | −221,56 $ |

CLB est le seul achat de ce parcours à recevoir quatre ou cinq voix pendant une alerte. Sa contribution moyenne de 1 384,16 $ dépasse l’écart de solde final de 1 172,12 $. Si l’on réduit uniquement CLB de 100 % à 50 % et que l’on conserve les autres exceptions, on obtient le compte C, à 117 914,18 $. La règle uniforme termine alors 205,30 $ devant. Le changement de taille de LBRT reste sans effet car aucun achat n’a lieu.

Le compte D, qui maintient seulement les achats à quatre ou cinq voix, gagne 219,41 $ face à E98-B. Ce petit écart est fragile. En rétablissant uniquement la taille E98-B pour EPAM le 24 avril dans D, l’avantage devient un retard de 25,15 $. Il y a trop peu de cas distincts pour choisir le seuil idéal.

## Les périodes courtes donnent une réponse moins nette

| E99 uniforme face à E98-B | Solde supérieur | Égal | Inférieur | Écart moyen |
|---|---:|---:|---:|---:|
| 5 séances, 0,08 % | 0 | 139 | 0 | 0,00 $ |
| 10 séances, 0,08 % | 0 | 139 | 0 | 0,00 $ |
| 20 séances, 0,08 % | 13 | 118 | 8 | −4,79 $ |
| 40 séances, 0,08 % | 31 | 77 | 31 | −57,80 $ |
| 40 séances, 0,18 % | 32 | 78 | 29 | −31,12 $ |

Sur quarante séances au tarif ordinaire, B gagne 74 fois, finit à égalité 5 fois et perd 60 fois face à E96-C. Face à E98-B, B conserve les dix meilleures entrées sur le parcours principal. Le recul maximal est moins fort sur 21 départs courts et plus fort sur 4. Sur les quatre fenêtres de quarante séances sans chevauchement, B termine trois fois devant E98-B et une fois à égalité aux deux tarifs. Ce petit échantillon ne suffit pas à démontrer une supériorité.

Les 139 départs se chevauchent. Au tarif ordinaire, les 90 achats directement modifiés correspondent à 40 couples date et titre sur 36 dates. CLB du 30 juillet est acheté dans neuf fenêtres. En appliquant les tailles E98-B à la seule date du 30 juillet dans tous les parcours de B, le retard moyen de B passe de 57,80 $ à 6,93 $. Les observations ne doivent donc pas être traitées comme 139 essais indépendants.

## Décision

**Aucune variante E99 ne remplit les critères de remplacement d’E98-B aux deux tarifs.** La réduction à 50 % explique l’essentiel du gain sur E96-C dans le parcours principal. La valeur des exceptions sur de nouvelles dates reste incertaine. Pour trancher, comparer E98-B et la règle uniforme sur des signaux inédits en suivant séparément les décisions à trois voix et à quatre ou cinq voix. Aucun ajout au suivi virtuel et aucune modification du batch dans cette expérience.

## Vérification et reproduction

Six comptes, 139 départs et deux tarifs donnent 1 668 parcours principaux. Le contrôle reproduit les 34 680 valorisations quotidiennes des trois témoins issus d’E98. Les deux extrêmes des 64 combinaisons par tarif reproduisent les soldes quotidiens de A et B. Les 128 parcours de décomposition servent uniquement à l’analyse. Les signaux et votes sont figés avant chaque ouverture.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e99_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e99_review
.\.venv\Scripts\python.exe -m pytest --no-cov -o addopts= -q tests/test_us_e99_uniforme.py
```

- [Comptes](accounts.csv), [horizons](horizons.csv), [comparaisons](paired.csv), [fenêtres disjointes](disjoint.csv) et [critères](decision.csv).
- [Contributions par date](effects.csv), [combinaisons](subsets.csv), [retour à E98-B sur une date du parcours principal](omit_alert.csv) et [sur les 139 départs](omit_rolling.csv).
- [Signaux](signals.csv), [demandes](requests.csv), [plans](plans.csv), [ordres simulés](orders.csv) et [valorisations](daily.csv).
- [Soutien par titre](support.csv), [achats en alerte](alert_orders.csv), [activité](activity.csv), [quantités](events.csv), [contributions](contributions.csv), [meilleures entrées](winners.csv) et [empreintes de contrôle](manifest.json).
