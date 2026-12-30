# E104 · Audit des stops et de la durée de détention d’E98-B

**Conserver la sortie à dix séances comme référence de recherche.** Sur 178 séances, passer à cinq séances coûte 5 654,47 $ à 0,08 % par côté et aggrave la baisse maximale de 12,43 % à 14,91 %. Les résultats s’inversent sur certains départs. La version courte perd néanmoins 83 des 139 comparaisons à quarante séances. Aucun changement de règle dans le batch.

![Évolution du capital et cours après les stops](e104.png)

## Ce que deviennent les achats protégés par un stop

Le parcours principal va du 3 février au 16 octobre 2026 avec 100 000 $ et 0,08 % de frais par côté. Le témoin à dix séances achète 142 positions, dont 83 vendues sur stop, 54 à l’échéance et 5 encore ouvertes. Le seuil initial est fixé 5 % sous le prix d’achat, arrondi au centime. Dans 12 cas, le prix franchit directement le seuil à l’ouverture d’une barre de cotation. Le prix de vente peut alors être plus bas.

**Pendant les cinq premières séances**, 58 positions déclenchent le stop. Sur les 57 dont on observe la cinquième clôture, 11 ont dépassé le prix d’achat, 20 se situent entre le prix de vente et le prix d’achat et 26 sont encore sous le prix de vente. Parmi ces 26, 17 restent sous le prix de vente à l’échéance initiale. Un achat trop proche de la fin de période ne permet pas de mesurer la reprise.

**À l’ouverture après dix séances**, 82 des 83 ventes sur stop sont évaluables. Ces chiffres décrivent le cours de l’action si on l’avait conservée, sans ajuster la trésorerie du compte.

| Cours par rapport aux prix d’achat et de vente | Cas | Part |
|---|---:|---:|
| Sous le prix de vente, perte supplémentaire évitée | 36 | 43,9 % |
| Entre vente et achat, reprise partielle | 15 | 18,3 % |
| Au-dessus du prix d’achat | 31 | 37,8 % |

- WING, acheté le 16 mars à 207,50 $, est vendu sur stop à 197,12 $. À l’échéance, le cours est de 159,66 $ environ. La vente a évité l’essentiel de la baisse.
- RKT, acheté le 10 juin à 13,02 $, est vendu à 12,37 $ le lendemain. Il remonte à 13,92 $ à la cinquième clôture puis à 14,72 $ à l’échéance.

La comparaison est faite sur les cours, hors frais et dividendes. Elle ne reconstitue pas le portefeuille sans stop. Les positions libérées, les protections ultérieures et les achats de remplacement changeraient aussi.

### Pourquoi ne pas vendre tous les titres gagnants à cinq séances ?

Sur les achats encore détenus à la cinquième clôture et dont la sortie est connue, 67 affichent alors un cours supérieur au prix d’achat. Parmi eux, **23 terminent en perte nette**, dont 17 sur stop et 6 à l’échéance. Les 44 autres gagnent au total 73 471,11 $, contre 14 686,09 $ perdus par les 23 premiers. Ces montants incluent la variation depuis l’achat. Ils ne mesurent pas le gain supplémentaire de l’attente.

La cinquième clôture et l’ouverture suivante peuvent différer fortement. Pour OI acheté le 22 juillet à 8,97 $, la cinquième clôture est de 9,06 $ et l’ouverture suivante de 7,79 $. Une vente décidée à cette clôture et exécutée le lendemain n’aurait pas garanti le gain affiché.

## Deux portefeuilles complets

La variante B avance l’échéance du seul compte suiveur. Comme le moteur exécute les ventes programmées à l’ouverture, B sort à la sixième ouverture et A à la onzième, si le stop n’a pas déjà été déclenché. Les pilotes, les demandes d’E98-B et leur classement restent identiques. Les places disponibles, les quantités entières, la trésorerie et la protection mixte évoluent séparément. La limite reste de cinq positions.

| Frais par côté | Durée | Achats | Frais cumulés | Solde final | Baisse maximale en séance |
|---|---|---:|---:|---:|---:|
| 0,08 % | A · 10 séances | 142 | 3 154,82 $ | 119 291,60 $ | 12,43 % |
| 0,08 % | B · 5 séances | 229 | 4 961,31 $ | 113 637,13 $ | 14,91 % |
| 0,18 % | A · 10 séances | 142 | 6 880,51 $ | 114 071,42 $ | 12,42 % |
| 0,18 % | B · 5 séances | 231 | 10 678,34 $ | 103 384,27 $ | 16,46 % |

À 0,08 %, B achète 87 fois de plus et paie 1 806,49 $ de frais supplémentaires. Les deux comptes partagent 112 achats à date et titre identiques. Parmi les 117 achats propres à B, les 115 clôturés perdent ensemble 9 345,51 $. Parmi les 30 propres à A, les 29 clôturés perdent ensemble 5 622,75 $. Les sommes sur les seules positions closes n’incluent pas les positions encore ouvertes à la fin.

B retrouve neuf des dix meilleures entrées de A, mais leur contribution cumulée passe de 34 125,53 $ à 22 571,20 $. La position SHAK du 27 juillet, qui rapporte 4 258,81 $ à A, manque dans B. Ces constats se recoupent avec les frais et les groupes d’entrées. Leurs montants ne s’additionnent pas.

## Régularité selon la date de départ

| À 40 séances, B face à A | Mieux | Égal | Moins bien | Écart moyen | Écart médian |
|---|---:|---:|---:|---:|---:|
| Frais de 0,08 % | 56 | 0 | 83 | −1 501,87 $ | −1 064,27 $ |
| Frais de 0,18 % | 51 | 0 | 88 | −1 758,32 $ | −1 550,86 $ |

À 0,08 %, les comptes sont identiques pendant cinq séances. B gagne 76 comparaisons à dix séances et 67 à vingt séances. À quarante séances, B réduit le recul maximal sur 76 départs et l’aggrave sur 61. La réduction médiane est de 0,23 point. Sur les quatre fenêtres disjointes, chaque stratégie gagne deux fois à chacun des deux tarifs. Les 139 départs glissants se chevauchent et ne sont pas indépendants.

Le départ du 18 juin donne un désavantage de 14 319,42 $ à B sur 84 séances au premier tarif. Celui du 29 juin lui donne un avantage de 8 217,58 $ sur 78 séances. Les deux finissent le 16 octobre. Aucun tarif ne valide les [critères annoncés](protocole.md).

### Piste E105

Tester une protection conditionnelle des gains. Garder l’échéance à dix séances, puis comparer le stop initial à une remontée du seuil vers le prix d’achat uniquement pour les positions déjà gagnantes à la cinquième clôture. Décider sur les seules données disponibles le soir et conserver la possibilité d’un franchissement à l’ouverture. Mesurer les pertes évitées, les grands gagnants écourtés et l’effet des achats de remplacement. Cette hypothèse reste à tester sur de nouvelles dates.

## Données et reproduction

- [Achats et sorties individuels](lots.csv), [cours après chaque stop du témoin](after_stop.csv), [diagnostics par parcours](diagnostics.csv), [ordres](orders.csv) et [comptes](accounts.csv).
- [Soldes quotidiens](daily.csv), [horizons](horizons.csv), [comparaisons](paired.csv), [fenêtres disjointes](disjoint.csv) et [décision](decision.csv).
- [Entrées communes ou propres](matches.csv), [agrégation](entry_groups.csv), [meilleures entrées](winners.csv), [contributions](contributions.csv) et [empreintes de contrôle](manifest.json).

Les 556 comptes couvrent 139 départs × deux durées × deux tarifs. Le contrôle porte sur 24 127 achats simulés, dont 9 516 pour le témoin. Les 11 560 observations quotidiennes de A, les soldes, les plans et les ordres reproduisent E103-A. Les prix à terme sont calculés après les décisions, avec prise en compte des divisions d’actions et exclusion des observations au-delà de chaque fenêtre. Les ouvertures d’échéance observées concordent avec les ventes du moteur. Les 159 tests ciblés d’E78 à E104 ont réussi. Joblib a utilisé le nombre de cœurs logiques après un avertissement de détection des cœurs physiques.

Depuis la racine du projet, avec l’environnement existant et les archives locales, exécuter dans cet ordre.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e104_replay
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e104_review
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e104_chart
.\.venv\Scripts\python.exe -X utf8 -m pytest --no-cov -o addopts= -q tests/test_us_e104_stops.py
```
