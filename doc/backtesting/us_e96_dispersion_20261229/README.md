# E96 · La dispersion entre les pilotes donne-t-elle un signal d’alerte ?

**E96-C mérite un suivi virtuel prospectif.** Sur 178 séances, elle termine à 114 058,88 $ contre 111 905,79 $ pour E91-C, avec une baisse maximale en séance de 13,43 % contre 14,57 %. E96-B offre la meilleure protection sur ce parcours. Les trois variantes passent les [critères fixés avant simulation](protocole.md) aux deux tarifs. Les dates ont déjà servi à d’autres expériences. Il reste à vérifier le résultat sur des données nouvelles.

## Comment ça marche

Les cinq pilotes sont cinq portefeuilles simulés indépendants qui proposent des achats. À chaque clôture, on mesure leur performance sur cinq séances. Si le meilleur gagne 3 % et le moins bon perd 4 %, leur écart est de sept points. Pour donner l’alerte, il faut au moins un gain, une perte et cinq points d’écart. Le seuil a été choisi pour ce test. Les dix premières séances servent à l’observation.

- **B** réduit les nouveaux achats de 25 % tant que l’alerte est présente.
- **C** exige en plus que l’écart se soit creusé depuis les cinq séances précédentes. Si l’écart passe de quatre à sept points, un achat prévu à 10 000 $ passe à 7 500 $. S’il passe de neuf à sept points, C conserve les 10 000 $.
- **D** applique la réduction en cas d’alerte lorsque le capital cumulé des cinq pilotes est encore stable ou en hausse sur cinq séances.

Les trois règles partent de la double confirmation E91-C, témoin A d’[E95](../us_e95_retournement_20261229/README.md). Le classement, les sorties et les cinq places sont conservés. Une alerte n’entraîne aucune vente. Les sommes non investies restent en liquidités. Le témoin U réduit toutes les demandes de 5 % après dix séances. R reprend E87-B, déjà suivi en virtuel.

## Soldes des simulations

Chaque départ utilise 100 000 $ sans position. Les comptes sont valorisés le 16 octobre 2026, positions ouvertes incluses. Frais de 0,08 % par côté sauf dans la dernière colonne. Les baisses maximales incluent les fluctuations en séance.

| Règle | 3 février · 178 séances | Baisse max. | 18 juin · 84 séances | 29 juin · 78 séances | 178 séances à 0,18 % |
|---|---:|---:|---:|---:|---:|
| A · E91-C | 111 905,79 $ | −14,57 % | 125 252,84 $ | 102 601,77 $ | 106 241,36 $ |
| B · Alerte simple | 112 390,14 $ | **−12,68 %** | 125 987,75 $ | 103 126,92 $ | 107 348,76 $ |
| C · Écart croissant | **114 058,88 $** | −13,43 % | 125 773,09 $ | 102 914,96 $ | **110 313,42 $** |
| D · Groupe encore stable ou en hausse | 112 597,51 $ | −13,25 % | 124 975,09 $ | 102 710,96 $ | 106 936,80 $ |
| U · Réduction fixe | 110 587,75 $ | −13,88 % | 124 575,98 $ | 102 671,04 $ | 107 451,04 $ |
| R · E87-B | 111 775,38 $ | −14,57 % | 125 224,83 $ | 102 536,12 $ | 106 016,99 $ |

Sur le parcours principal, C et U ont une exposition moyenne proche, 68,31 % et 68,48 %. C termine 3 471,13 $ au-dessus de U. Face à A, C réduit 39 achats exécutés sur 29 dates et conserve les dix meilleures entrées. Sur les opérations clôturées, les pertes diminuent de 4 751,97 $ et les gains diminuent de 2 473,34 $. L’écart final tient également compte des positions encore ouvertes.

## Le signal annonce-t-il une baisse ?

![Risque à cinq séances et comparaisons à quarante séances](e96.png)

Sur le parcours principal au tarif ordinaire, A clôture au moins une fois 2 % sous son niveau de départ dans les cinq séances suivantes pour **21 alertes C sur 53** (39,6 %), contre **32 observations sans alerte sur 111** (28,8 %). Le rendement moyen à cinq séances est de −0,02 % avec alerte et +0,96 % sans alerte. Lorsque les pilotes sont encore stables ou en hausse, le test D donne 44,4 % de reculs contre 30,2 % sans alerte.

En espaçant les observations d’au moins cinq séances au sein de chaque groupe, on retrouve 42,1 % contre 25,9 % pour C, sur seulement 19 et 27 observations. **Ce pouvoir prédictif reste incertain.** Sur les autres départs limités aux quarante premières séances, après avoir regroupé les observations par date dans chaque groupe, le risque de recul pour C s’inverse, 29,4 % avec alerte contre 33,2 % sans alerte. Le rendement moyen à cinq séances reste plus faible avec alerte (+0,47 % contre +0,73 %). Une même date peut apparaître dans les deux groupes selon l’ancienneté des pilotes.

## Les 139 départs de quarante séances

| Face à A, frais de 0,08 % | Mieux | Identique | Moins bien | Écart moyen | Écart médian | Recul moindre |
|---|---:|---:|---:|---:|---:|---:|
| B | 78 | 4 | 57 | −21,33 $ | +107,20 $ | 90 |
| C | 75 | 5 | 59 | +70,58 $ | +76,58 $ | 86 |
| D | 73 | 11 | 55 | +36,19 $ | +76,58 $ | 78 |
| U | 50 | 0 | 89 | −122,19 $ | −119,47 $ | 115 |

Jusqu’à dix séances les soldes sont identiques par construction. À vingt séances, C gagne 58 fois, fait jeu égal 38 fois et perd 43 fois. À quarante séances, C bat U sur 90 départs et E87-B sur 77. Sur les quatre fenêtres disjointes, les trois variantes battent A trois fois sur quatre aux deux tarifs. À 0,18 %, C bat A sur 80 des 139 départs, mais termine 127,73 $ en dessous sur le parcours du 29 juin. Les 139 départs se chevauchent largement.

## Dépendance aux dates

Sur les 178 séances au tarif ordinaire, en supprimant la réduction d’une seule journée puis en rejouant le portefeuille, C conserve entre **1 165,23 $ et 4 718,86 $ d’avance** sur A. L’avantage minimal passe à 2 069,42 $ au tarif élevé. B et D peuvent perdre leur avantage sur le parcours principal au tarif ordinaire quand on annule une seule journée.

Sur les départs courts, retirer entièrement les 22 parcours dont les quantités diffèrent le 4 juin fait passer l’écart moyen de +70,58 $ à −74,32 $. Cette exclusion change aussi les autres dates de l’échantillon. Pour isoler la contribution de l’alerte, un contrôle complémentaire rétablit les montants de A une date à la fois sur les 139 parcours, puis recalcule chaque solde. Pour le 4 juin, 11 parcours avaient une réduction directe. Les autres écarts de quantités provenaient des décisions antérieures. C conserve 72 victoires et un avantage moyen de **36,94 $**. C’est le plus petit avantage moyen observé en annulant une date. À frais élevés, le minimum est de 93,57 $.

**Décision proposée.** Suivre C en priorité sur des dates inédites, avec A comme témoin simultané pour isoler l’effet de la dispersion. B constitue une option de protection à comparer si l’on privilégie la baisse maximale. D apporte peu de résultats supplémentaires sur ces données. Aucun portefeuille ajouté et aucune modification du batch pour E96.

## Contrôles et reproduction

1 668 parcours principaux, six règles, 139 départs et deux tarifs. Les 23 120 valorisations de contrôle reproduisent E91-C et E87-B. Les cinq séries de soldes sont décalées d’une séance avant tout calcul. Les rendements futurs sont calculés séparément pour le bilan.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e96_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e96_review
.\.venv\Scripts\python.exe -m pytest --no-cov -o addopts= -q tests/test_us_e96_dispersion.py
```

- [Comptes](accounts.csv), [horizons](horizons.csv), [comparaisons](paired.csv), [fenêtres disjointes](disjoint.csv) et [critères](decision.csv).
- [Signaux](signals.csv), [demandes](requests.csv), [plans](plans.csv), [ordres simulés](orders.csv) et [valorisations](daily.csv).
- [Risque futur](forecasts.csv), [observations](outcomes.csv), [activité directe](activity.csv), [écarts de quantités directs et indirects](events.csv), [contributions](contributions.csv) et [meilleures entrées](winners.csv).
- [Retrait d’une alerte à 178 séances](omit_alert.csv), [retrait d’une date à 40 séances](omit_rolling.csv), [exclusion de parcours entiers](drop_date.csv) et [empreintes de contrôle](manifest.json).
