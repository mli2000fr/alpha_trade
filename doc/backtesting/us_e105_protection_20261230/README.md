# E105 · Remonter le stop après la cinquième clôture

**E105-B est la seule variante qui satisfait les [critères fixés avant simulation](protocole.md) aux deux tarifs.** Sur 178 séances, elle termine avec 13 761,92 $ d’avance sur E98-B à 0,08 % de frais par côté. Le recul maximal diminue de 1,57 point. Mais si l’on retire les trois achats gagnants propres à B les plus rentables et qu’on recalcule tout le portefeuille, l’avance tombe à 259,66 $. Je retiens B pour un suivi simulé en parallèle avec E98-B. Le batch et les portefeuilles virtuels restent inchangés.

![Soldes des deux comptes et effet du retrait de certaines décisions](e105.png)

## Règles et soldes au 16 octobre 2026

Chaque compte part de 100 000 $ le 3 février 2026. Il peut détenir cinq lignes. Les demandes d’achat et leur classement sont identiques. Les places disponibles et la trésorerie déterminent les achats exécutés. Le stop initial est de −5 %. Si le titre est toujours détenu et clôture strictement au-dessus du prix d’achat le cinquième jour, une seule révision s’applique à partir de la séance suivante. Dans tous les cas, la vente à l’ouverture après dix séances complètes reste prioritaire.

Exemple pour un achat à 100 $ et une cinquième clôture à 110 $. A garde son seuil à 95 $, B le relève à 97,50 $, C à 100 $ et D à 105 $. Si la cinquième clôture est à 100 $ ou moins, tous gardent 95 $. Si une barre de cinq minutes ouvre en dessous du seuil, la vente est simulée au prix d’ouverture de cette barre. Le seuil ne garantit donc pas la perte maximale.

| Variante | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| A · E98-B inchangé | 119 291,60 $ | −12,43 % | 114 071,42 $ | −12,42 % |
| **B · Stop à −2,5 %** | **133 053,52 $** | **−10,87 %** | **131 896,32 $** | **−10,89 %** |
| C · Prix d’achat | 114 770,82 $ | −12,47 % | 109 390,52 $ | −11,17 % |
| D · Moitié de la hausse | 115 857,10 $ | −11,72 % | 111 061,27 $ | −12,50 % |

Les frais s’appliquent à l’achat et à la vente. Les soldes incluent les positions encore ouvertes, cinq par compte au premier tarif. Le recul maximal mesure la pire baisse depuis un sommet en incluant les variations en séance. Chaque tarif donne lieu à une simulation indépendante. Les quantités et les achats ultérieurs peuvent changer avec les frais.

## La date de départ compte

Sur chaque fenêtre de quarante séances, on compare les soldes finaux de deux comptes repartis à zéro position avec le même capital. Une victoire signifie que la variante devance A, même si les deux soldes sont sous 100 000 $.

| Frais par côté | Variante | Victoires | Égalités | Défaites | Écart médian avec A | Meilleures entrées de A conservées sur 178 séances |
|---|---|---:|---:|---:|---:|---:|
| 0,08 % | B | 82 | 6 | 51 | +276,06 $ | 8/10 |
| 0,08 % | C | 63 | 0 | 76 | −248,53 $ | 8/10 |
| 0,08 % | D | 57 | 0 | 82 | −1 373,54 $ | 7/10 |
| 0,18 % | B | 87 | 7 | 45 | +366,15 $ | 9/10 |
| 0,18 % | C | 61 | 0 | 78 | −443,58 $ | 8/10 |
| 0,18 % | D | 52 | 0 | 87 | −1 786,82 $ | 8/10 |

À 0,08 %, les soldes sont identiques sur les cinq premières séances. B devance A sur 40 départs à dix séances, 63 à vingt et 82 à quarante. À quarante séances, B réduit le recul maximal dans 70 cas et l’aggrave dans 44. Les 139 fenêtres se chevauchent. Sur les quatre fenêtres de quarante séances sans chevauchement, B devance A quatre fois à chaque tarif. Cet échantillon reste très petit.

B réduit le recul maximal sur les trois parcours longs aux deux tarifs. Les gains sont moins réguliers. Pour un départ le 18 juin, B termine 3 560,82 $ devant A à 0,08 % et 3 518,83 $ devant à 0,18 %. En partant le 29 juin, B finit 382,33 $ derrière A au premier tarif et 1 919,94 $ devant au second. Tous ces parcours s’arrêtent le 16 octobre.

## D’où vient l’avance de B ?

**À achats identiques.** Sur les 69 achats de A en hausse à la cinquième clôture au premier tarif, 67 ont une vente observée et deux restent ouverts. En simulant B sur ces 67 achats sans réinvestir, 43 ventes restent identiques. B obtient un meilleur prix sur 16 des 23 pertes de A. Il obtient un moins bon prix sur huit achats, dont six gagnants de A revendus sous leur prix d’achat. Au total, l’écart moyen de prix de vente, rapporté au prix d’achat et sans pondération, est de **−0,109 point**. Ce calcul exclut les frais et dividendes. C et D améliorent ce même indicateur de 0,281 et 0,386 point, mais finissent derrière A dans la simulation complète.

**Avec réinvestissement.** B réalise 147 achats, relève 68 stops et vend 21 de ces lignes sur stop, dont cinq à l’ouverture d’une barre au niveau du seuil ou plus bas. Sur 142 achats de A et 147 de B, 109 portent sur le même titre le même jour. Parmi les 38 achats propres à B, les 36 clôturés rapportent ensemble 14 743,45 $. Parmi les 33 propres à A, les 31 clôturés rapportent 2 592,97 $. Ces sommes excluent les lignes encore ouvertes.

**Exemple de GWRE.** Les deux comptes achètent 117 actions à 128,21 $ le 4 février. Le 10 février, GWRE clôture à 133,24 $. B relève son stop à 125 $ et vend le 12 février, avec une perte de 399,27 $. A vend le 17 février à 121,80 $ et perd 773,37 $. B économise directement 374,10 $ et peut acheter HRB dès le 13 février. Cette ligne rapporte 550,28 $. Les achats divergent ensuite pendant plusieurs mois.

## Tests de sensibilité ajoutés après les résultats

À chacun des deux tarifs, 73 simulations complètes reprennent les demandes initiales, avec recalcul des positions, de la trésorerie et des achats suivants. Le témoin A reste inchangé. Le premier essai reproduit B. Les suivants enlèvent un achat à la fois, puis les trois ensemble, puis annulent séparément chacune des 68 remontées de stop de B.

| Écart final avec A | Frais de 0,08 % | Frais de 0,18 % |
|---|---:|---:|
| B complet | +13 761,92 $ | +17 824,91 $ |
| Sans SHAK du 23 juillet | +8 817,47 $ | +12 766,22 $ |
| Sans ATRO du 4 août | +12 745,90 $ | +16 890,33 $ |
| Sans TSEM du 10 mars | +5 991,31 $ | +10 075,14 $ |
| Sans les trois achats | **+259,66 $** | **+4 377,88 $** |
| En gardant le stop initial sur GWRE du 4 février uniquement | **−1 084,32 $** | **+3 932,87 $** |

À 0,08 %, GWRE est le seul des 68 cas qui inverse le classement. Les trois achats ont été choisis après observation des gains, pour éprouver la dépendance à quelques opérations. Les écarts ne s’additionnent pas. Ces tests ne donnent aucune raison d’exclure des titres à l’avance.

**Suite proposée pour E106.** À chaque vente anticipée, comparer le réinvestissement habituel avec une règle qui réserve la place et les liquidités jusqu’à la date de sortie du témoin sur ce titre. Déterminer cette date au fil des séances en suivant une position fictive au stop initial. Cela permettrait de mesurer la contribution du réinvestissement précoce sans connaître les cours futurs. Une validation sur de nouvelles dates reste nécessaire car E104 et les expériences précédentes ont déjà utilisé ces archives.

## Contrôles et reproduction

Les 1 112 comptes couvrent 139 départs, quatre variantes et deux tarifs. Les 11 560 observations quotidiennes de A, les ordres, les plans et les soldes reproduisent E104-A. Les contrôles portent sur 40 477 achats, avec vérification des seuils, des positions ouvertes et des ventes sur les barres de cinq minutes. Les 169 tests ciblés d’E78 à E105 ont réussi. Joblib a utilisé le nombre de cœurs logiques après un avertissement de détection des cœurs physiques.

- [Comptes](accounts.csv), [soldes quotidiens](daily.csv), [horizons](horizons.csv), [comparaisons](paired.csv), [fenêtres disjointes](disjoint.csv) et [critères](decision.csv).
- [Achats et sorties](lots.csv), [révisions](reviews.csv), [diagnostics](diagnostics.csv), [meilleures entrées](winners.csv) et [contributions](contributions.csv).
- [Entrées fixes](fixed_entries.csv), [synthèse](fixed_summary.csv), [achats communs et propres](matches.csv), [résultats par groupe](entry_groups.csv), [sensibilité](sensitivity.csv) et [empreintes de contrôle](manifest.json).

Depuis la racine du projet, avec l’environnement existant et les archives locales, exécuter dans cet ordre.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e105_replay
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e105_review
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e105_sensitivity
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e105_chart
.\.venv\Scripts\python.exe -X utf8 -m pytest --no-cov -o addopts= -q tests/test_us_e105_protection.py
```
