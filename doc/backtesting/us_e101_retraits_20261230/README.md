# E101 · Pourquoi un pilote cesse-t-il de proposer un titre ?

**Une voix perdue ne permet pas de déduire qu’un pilote a vendu.** Dans 69,8 % des retraits de présélection observés lors des baisses de consensus, le pilote détenait encore le titre. Savoir pourquoi une proposition disparaît clarifie le signal, mais ne donne pas ici d’avantage régulier pour décider du montant à investir. Conserver E98-B comme référence de recherche. Aucun changement dans le batch ou les portefeuilles virtuels.

![Retraits de propositions et variations ultérieures](e101.png)

## Ce que cachent les compteurs

Le seul passage de quatre propositions à deux sur les 139 départs de quarante séances concerne GWRE. Pour l’ouverture du 3 février 2026, R81, R82, R83 et R85 proposent le titre. Le lendemain, seuls R84 et R85 le proposent. **Trois pilotes ont retiré leur proposition et un autre est arrivé.** R85 est le seul à l’avoir proposée les deux jours. Aucun des trois sortants ne détient GWRE à la clôture du signal. Le titre progresse de 3,92 % sur les cinq séances suivantes. Cette observation unique, hors alerte, illustre le mécanisme.

Pour EPAM le 29 avril sur le parcours principal, la baisse de deux voix à une a une autre explication. Les deux pilotes précédents, R81 et R85, le détiennent et le conservent dans leur liste admissible. R83 arrive. Le titre perd 2,44 % en cinq séances. Le portefeuille de référence n’a pas acheté ce jour-là.

### Décompte des voix

Les cinq pilotes R81 à R85 ont été rejoués à partir de zéro pour chaque départ. Les 28 900 états observés avant les prévisions reproduisent exactement les 30 062 propositions individuelles des 24 276 lignes d’E98. Le contrôle utilise la position du pilote émetteur à la clôture du signal, avant l’ouverture et les éventuelles ventes du lendemain. Les présélections et le filtre d’admissibilité ont été vérifiés contre E82.

Sur 139 départs limités à 40 séances, on relève 20 762 baisses nettes du nombre de propositions et 25 952 voix individuelles perdues. Ce sont des occurrences répétées entre départs qui se chevauchent. Chaque voix retirée est classée une seule fois.

| Situation du pilote qui retire sa proposition | Voix | Part |
|---|---:|---:|
| Toujours dans la présélection, admissible et détenu | 7 307 | 28,2 % |
| Sorti de la présélection | 16 205 | 62,4 % |
| Admissible et non détenu, autre raison | 2 440 | 9,4 % |
| Présélectionné mais devenu inadmissible | 0 | 0 % |

Parmi les 16 205 sorties de présélection, le pilote détient toujours le titre dans 11 315 cas. Le moteur interdit de racheter une position déjà détenue. D’autres contraintes peuvent agir simultanément, dont la place disponible et le classement. Une sortie de liste est observable, la conviction du pilote ne l’est pas.

## Les cours évoluent-ils différemment ?

Le [protocole](protocole.md) compare les baisses dont toutes les voix perdues ont la même explication. Les cas mixtes sont séparés. Une observation correspond à un couple date-titre par catégorie et par horizon, après dédoublonnage des départs. Les 139 fenêtres ne sont pas indépendantes.

| Depuis l’ouverture suivante | Admissible et détenu | Sorti de la présélection |
|---|---:|---:|
| Moyenne à 1 séance | +0,24 % (970 cas) | +0,06 % (1 708 cas) |
| Moyenne à 5 séances | +0,78 % (948 cas) | +0,71 % (1 680 cas) |
| Médiane à 5 séances | +0,51 % | +0,22 % |
| Cas positifs à 5 séances | 52,4 % | 51,0 % |
| Écart moyen à SPY à 5 séances | +0,62 point | +0,35 point |
| Moyenne à 10 séances | +1,52 % (929 cas) | +1,87 % (1 644 cas) |

Les cours sont mesurés entre l’ouverture suivant le signal et la clôture de la dernière séance, divisions d’actions prises en compte après l’ouverture, hors dividendes et frais. Il s’agit du mouvement des actions, indépendamment de l’exécution des ordres. Aucun rendement futur ne participe au classement. Les horizons incomplets sont retirés. À cinq séances, le saut de cours de ZD exclut une observation selon la règle de 45 % d’E100. À dix séances, les écarts sur ZD et RARE et un cours manquant sur CUK excluent quatre observations de groupe.

### Résistance du résultat à cinq séances

- Un même titre à une même date peut changer de catégorie selon la date de démarrage du pilote. Cela concerne 497 des 948 cas du groupe détenu et 187 des 1 680 cas de sortie. En écartant ces ambiguïtés, les moyennes passent à **+0,27 % contre +0,53 %**.
- Sur le parcours continu de 178 séances, les moyennes sont de +1,23 % contre +1,28 %. Sur les quatre fenêtres de 40 séances sans chevauchement, elles sont de +0,98 % contre +1,33 %.
- À date et transition identiques, par exemple deux voix hier et une aujourd’hui, on peut comparer les groupes sur 243 combinaisons couvrant 157 dates. Le groupe détenu l’emporte dans 122 combinaisons. L’écart moyen est inférieur à 0,01 point en valeur absolue. En donnant le même poids à chaque date, il passe à −0,33 point. Un rééchantillonnage exploratoire de 5 000 séries par blocs circulaires de dix séances donne un intervalle central de 95 % allant de −1,20 à +0,60 point.
- En exigeant que tous les pilotes sortants détiennent encore le titre dans les deux groupes, le même calcul donne −0,27 point sur 151 dates, avec un intervalle de −1,49 à +0,89 point. La période étudiée a déjà servi aux études précédentes.

## Que reste-t-il pour les achats ?

Dans 20 286 des 20 762 baisses, le nombre de propositions tombe à zéro, soit 97,7 %. Ces titres ne peuvent pas faire l’objet d’un nouvel achat par la règle existante ce jour-là. Il reste 476 occurrences à au moins une voix, dont 443 demandes classées et 84 sous alerte E96-C. Ces 84 demandes produisent 17 achats dans la simulation E98-B à 0,08 % par côté, répartis sur 14 couples date-titre. Sur le parcours principal de 178 séances, seules cinq demandes sous alerte sont touchées. Les seuls achats sont CSTL et PLAB, respectivement un cas mixte et un cas admissible non détenu.

Sur les 40 premières séances des départs glissants, parmi les titres encore proposés après une baisse, les sorties de présélection donnent 33 hausses sur 42 cas à cinq séances (+6,14 % en moyenne), contre 26 sur 45 (+2,76 %) pour les titres toujours admissibles et détenus. Mais seuls cinq groupes sont comparables à date et transition identiques. En limitant aux demandes sous alerte, il reste respectivement 12 et 13 cas dédupliqués, sans comparaison commune à date et transition identiques. Il serait prématuré de majorer ou de réduire les achats à partir de ces observations.

**Piste E102.** Vérifier si conserver au moins une voix après une baisse apporte une information supplémentaire face à des titres ayant le même nombre de voix aujourd’hui, sans baisse préalable. Distinguer une proposition maintenue par le même pilote de l’arrivée d’un nouveau pilote. Comparer à date et nombre de voix identiques, avec des rangs voisins, lorsque l’effectif le permet.

## Reproduction et contrôle

- [États avant décision](snapshots.csv), [baisses avec l’identité des pilotes](events.csv), [décompte par population](counts.csv) et [exécutions du témoin](alert_fills.csv).
- [Variations par titre](prices.csv), [observations dédupliquées](observations.csv), [synthèse](summary.csv), [cas sans ambiguïté](unambiguous.csv), [transitions de voix](transitions.csv) et [comparaisons appariées](matched.csv).
- [Détention après retrait](ownership.csv), [comparaisons à détention identique](owned_pairs.csv), [renouvellement des voix restantes](turnover.csv), [contrôles par blocs](blocks.csv) et [empreintes de contrôle](manifest.json).

Depuis la racine du projet, en utilisant les archives et l’environnement existants, exécuter les commandes dans cet ordre.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e101_snapshots
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e101_review
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e101_checks
.\.venv\Scripts\python.exe -X utf8 -m pytest --no-cov -o addopts= -q tests/test_us_e101_retraits.py
```

Les 140 tests ciblés d’E78 à E101 ont réussi. Joblib a utilisé le nombre de cœurs logiques après un avertissement de détection des cœurs physiques.
