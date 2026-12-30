# E98 · Faut-il maintenir la taille des achats soutenus par plusieurs pilotes ?

**E98-B termine à 119 291,60 $ contre 114 058,88 $ pour E96-C.** La baisse maximale en séance passe de 13,43 % à 12,43 %. La majeure partie du gain vient de la réduction des achats ayant une ou deux voix. Un seul achat sous alerte, CLB, a recueilli quatre ou cinq voix sur les 178 séances. Cet historique ne permet donc pas de conclure que les forts consensus annoncent les grands gagnants.

## Ce qui a été testé

Les cinq pilotes sont cinq portefeuilles simulés indépendants. Une voix signifie qu’un pilote a effectivement proposé d’acheter le titre avant l’ouverture, quel que soit le montant proposé. Les titres simplement présélectionnés ou déjà en portefeuille ne donnent aucune voix supplémentaire. Les votes sont recalculés pour chaque départ.

Les règles ne diffèrent que les jours où E96-C donne l’alerte. Sur les cinq dernières séances clôturées, un pilote gagne, un autre perd, l’écart entre le meilleur et le moins bon atteint au moins cinq points et dépasse celui des cinq séances précédentes. Les mêmes titres, le même classement et les mêmes règles de sortie s’appliquent aux six comptes.

| Règle | 1 ou 2 voix | 3 voix | 4 ou 5 voix |
|---|---:|---:|---:|
| A · E96-C | 75 % | 75 % | 75 % |
| **B · Proposition E98** | **50 %** | **75 %** | **100 %** |
| C · Rétablir seulement les forts consensus | 75 % | 75 % | 100 % |
| D · Réduire seulement les faibles consensus | 50 % | 75 % | 75 % |
| R · E91-C | 100 % | 100 % | 100 % |

Pour un achat prévu à 10 000 $, B demande 5 000 $, 7 500 $ ou 10 000 $ selon le nombre de pilotes. Le témoin U utilise le même budget théorique quotidien que B, avec un taux commun à tous les titres. Les liquidités, arrondis, protections et places réellement disponibles peuvent encore modifier le montant acheté. [Protocole avant simulation](protocole.md).

## Soldes au 16 octobre 2026

Chaque parcours repart de 100 000 $ sans position. Les soldes incluent les positions encore ouvertes. Frais de 0,08 % à chaque achat et vente sauf dans la dernière colonne. La baisse maximale tient compte des variations en séance.

| Règle | 3 février · 178 séances | Baisse max. | 18 juin · 84 séances | 29 juin · 78 séances | 178 séances à 0,18 % |
|---|---:|---:|---:|---:|---:|
| A · E96-C | 114 058,88 $ | −13,43 % | 125 773,09 $ | 102 914,96 $ | 110 313,42 $ |
| B · Trois paliers | **119 291,60 $** | −12,43 % | 126 309,51 $ | 103 270,41 $ | **114 071,42 $** |
| C · 4 ou 5 voix | 114 720,21 $ | −13,43 % | 125 773,09 $ | 102 914,96 $ | 111 014,00 $ |
| D · 1 ou 2 voix | 118 642,06 $ | −12,43 % | 126 309,51 $ | 103 270,41 $ | 113 442,00 $ |
| U · Même budget que B | 118 471,51 $ | **−12,39 %** | 126 257,26 $ | 103 270,41 $ | 113 338,31 $ |
| R · E91-C | 111 905,79 $ | −14,57 % | 125 252,84 $ | 102 601,77 $ | 106 241,36 $ |

![Bilan des comptes E98](e98.png)

## D’où vient le gain ?

Sur les 53 séances d’alerte du parcours principal, 47 ne comportent que des demandes soutenues par un ou deux pilotes. Le portefeuille B investit alors la moitié des montants prévus. Son exposition moyenne est de 65,39 % contre 68,31 % pour E96-C et 64,87 % pour U.

| Soutien pendant les alertes | Demandes | Achats | Achats clôturés | Résultat réalisé A | Résultat réalisé B |
|---|---:|---:|---:|---:|---:|
| 1 ou 2 voix | 194 | 34 | 33 | −8 337 $ | −5 504 $ |
| 3 voix | 5 | 4 | 4 | −614 $ | −621 $ |
| 4 ou 5 voix | 1 | 1 | 1 | +1 957 $ | +2 707 $ |

La ligne à quatre ou cinq voix correspond uniquement à **CLB le 30 juillet**, avec cinq pilotes. B achète 1 494 actions contre 1 080 pour A. La vente du 13 août rapporte 750,10 $ de plus à B. Il faut distinguer ce gain sur une opération de l’effet sur l’ensemble du portefeuille. Sur le même parcours, D conserve la réduction à 75 % pour CLB et termine 649,54 $ sous B. La différence inclut les réinvestissements ultérieurs. D conserve ainsi 87,6 % de l’avantage final de B sur A.

Les dix meilleures entrées de A ont toutes eu lieu hors alerte. B conserve les dix et leur contribution passe de 32 953 $ à 33 728 $. Leurs tailles peuvent varier avec le capital disponible. S’appuyer sur le nombre de pilotes pour filtrer les titres en permanence serait une autre expérience.

## Comparaisons sur 139 départs de quarante séances

| Comparaison à 0,08 % par côté | Mieux | Identique | Moins bien | Écart moyen | Écart médian |
|---|---:|---:|---:|---:|---:|
| B face à A | 78 | 5 | 56 | +67,82 $ | +104,99 $ |
| C face à A | 10 | 122 | 7 | +19,33 $ | 0,00 $ |
| D face à A | 78 | 5 | 56 | +48,00 $ | +104,99 $ |
| B face à D | 10 | 122 | 7 | +19,82 $ | 0,00 $ |
| B face à U | 29 | 77 | 33 | +28,75 $ | 0,00 $ |

Les résultats se chevauchent. Les 17 achats à quatre ou cinq voix sous alerte de A dans ces fenêtres ne représentent que neuf couples date et titre, dont cinq répétitions de CLB le 30 juillet. Le gain de B sur U atteint 820,09 $ sur le parcours principal, mais B perd plus souvent qu’il ne gagne face à U sur les fenêtres courtes. L’avantage propre à la répartition des montants selon les voix reste incertain.

## Robustesse et décision

Les cinq et dix premières séances sont identiques par construction. À vingt séances, B dépasse A sur 60 départs, finit à égalité sur 41 et en dessous sur 38. À quarante séances, B présente une baisse maximale moindre sur 71 départs et plus forte sur 13. Sur les quatre fenêtres disjointes, B bat A trois fois sur quatre aux deux tarifs. À 0,18 % par côté, B gagne 81 fois sur 139 et conserve 3 758 $ d’avance sur le départ du 3 février. Sur le départ du 29 juin à ce tarif, B termine toutefois 83,17 $ sous A.

En rétablissant les tailles de A une journée d’alerte à la fois et en rejouant le portefeuille de 178 séances, B garde au minimum **3 118,65 $ d’avance** à frais ordinaires et 2 986,37 $ à frais élevés. Rétablir uniquement la taille habituelle de CLB laisse 4 583,18 $ d’avance. Sur les 139 départs de quarante séances, remettre les tailles de A sur une même date à la fois laisse un écart moyen minimal de 36,88 $ et au moins 75 victoires à frais ordinaires.

**B, D et le témoin U passent les critères aux deux tarifs.** Je privilégie B pour une observation prospective face à E96-C. Les données ne suffisent pas à départager B et D avec confiance. Aucun compte ajouté et aucune modification du batch pour cette expérience.

**Piste E99.** Tester la même alerte avec une réduction uniforme à 50 % pour tous les titres. Sur 47 des 53 dates d’alerte du parcours principal, cette règle ferait les mêmes demandes que B. Elle permettra de mesurer la valeur des exceptions à partir de trois voix, avec un journal distinct des quelques dates où les achats changent réellement.

## Contrôles et reproduction

Les 30 062 propositions individuelles ont été regroupées en 24 276 lignes par départ, date et titre avant classement. Les votes reconstitués permettent de reproduire les 37 524 demandes classées et pondérées d’E87-B aux deux tarifs. Le replay comprend 1 668 parcours principaux. Les 23 120 valorisations de contrôle reproduisent E96-C et E91-C. Les meilleures entrées ont été identifiées après le replay pour l’évaluation. Les dates ont déjà servi à des expériences précédentes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e98_votes
.\.venv\Scripts\python.exe -m scripts.research.us_e98_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e98_review
.\.venv\Scripts\python.exe -m pytest --no-cov -o addopts= -q tests/test_us_e98_consensus.py
```

- [Comptes](accounts.csv), [horizons](horizons.csv), [comparaisons](paired.csv), [fenêtres disjointes](disjoint.csv) et [critères](decision.csv).
- [Propositions individuelles et votes](votes.csv), [signaux](signals.csv), [demandes](requests.csv), [plans](plans.csv), [ordres simulés](orders.csv) et [valorisations](daily.csv).
- [Achats par nombre de voix](support.csv), [détail des alertes](alert_orders.csv), [activité directe](activity.csv), [quantités](events.csv), [contributions](contributions.csv) et [meilleures entrées](winners.csv).
- [Retrait d’une décision à 178 séances](omit_alert.csv), [retrait d’une date à 40 séances](omit_rolling.csv), [exclusion de parcours entiers](drop_date.csv) et [empreintes de contrôle](manifest.json).
