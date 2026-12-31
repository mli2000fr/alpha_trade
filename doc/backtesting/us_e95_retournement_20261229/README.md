# E95 · Quand un titre repasse devant ses pilotes

**Le franchissement seul reproduit le même capital que la référence sur les 178 séances.** Le montant gradué finit 28,60 $ en dessous. Aucune variante n’améliore la baisse maximale du parcours principal. Aucun ajout au suivi virtuel au titre d’E95.

## L’idée en pratique

On compare le titre au capital cumulé de cinq portefeuilles simulés, appelés pilotes, sur deux blocs successifs de deux séances. Le 12 octobre, avant l’ouverture, GPI avait 2,17 points de retard sur le premier bloc puis 0,87 point d’avance sur le second. Le titre avait donc dépassé les pilotes. Cela peut aussi se produire si le titre perd moins qu’eux.

On intervient seulement si les pilotes perdent sur cinq et dix séances et si leurs deux dernières journées sont négatives, la seconde moins mauvaise. On peut alors rendre un quart de la réduction d’achat appliquée par E87-B. Par exemple, pour une demande de 10 000 $ ramenée à 8 000 $, le supplément entier donne 8 500 $ et le demi-supplément donne 8 250 $. Le classement et les sorties conservent leurs règles. [Protocole avant simulation](protocole.md).

- **A, référence E91-C**. Le titre est devant sur le dernier bloc et son propre rendement s’améliore.
- **B, franchissement**. Le titre passe de derrière ou à égalité à strictement devant.
- **C, franchissement confirmé**. On ajoute à B la condition d’amélioration du rendement du titre.
- **D, montant gradué**. On accorde la moitié du supplément de B si l’avance est plus petite que le retard précédent, la totalité sinon.
- **P, témoin E94-P**. Le titre était déjà devant et le reste sur le dernier bloc.

## Résultats au 16 octobre 2026

Chaque parcours repart de 100 000 $ sans position. Les trois premières colonnes de soldes incluent 0,08 % de frais par côté. La dernière teste 0,18 % à l’achat comme à la vente. Les soldes incluent les positions encore ouvertes.

| Règle | Départ 3 février, 178 séances | 18 juin, 84 séances | 29 juin, 78 séances | 178 séances à frais élevés |
|---|---:|---:|---:|---:|
| A · Référence | 111 905,79 $ | 125 252,84 $ | 102 601,77 $ | 106 241,36 $ |
| B · Franchissement | 111 905,79 $ | 125 357,19 $ | 102 589,40 $ | 106 241,36 $ |
| C · Confirmé | 111 905,79 $ | 125 252,84 $ | 102 601,77 $ | 106 241,36 $ |
| D · Gradué | 111 877,19 $ | 125 357,19 $ | 102 552,46 $ | 106 213,46 $ |
| P · Déjà devant | 111 775,38 $ | 125 224,83 $ | 102 536,12 $ | 106 016,99 $ |

La baisse maximale en séance sur 178 séances atteint **14,57 %** pour les cinq règles au tarif ordinaire et **15,34 %** au tarif élevé. B, C et D conservent les dix meilleures entrées de A. Elles ne réduisent le recul maximal sur aucun des trois parcours longs aux deux tarifs.

Sur le départ du 3 février à frais ordinaires, A augmente effectivement cinq achats par rapport à E87-B. Les cinq titres venaient de dépasser les pilotes. B modifie deux demandes par rapport à A, LBRT et CCB, et C une seule, LBRT. Aucune de ces demandes ne donne lieu à un achat. Les soldes quotidiens de A, B et C sont identiques aux deux tarifs. D achète 71 actions GPI au lieu de 74. Rejouer uniquement cet achat à la taille de A efface les 28,60 $ d’écart. Ce montant correspond à la valorisation à la date de fin.

## Les 139 départs de quarante séances

![Comparaison des soldes E95 à 40 séances](e95.png)

| Face à A, frais de 0,08 % | Mieux | Identique | Moins bien | Écart moyen | Dates d’achat avec quantités différentes |
|---|---:|---:|---:|---:|---:|
| B | 2 | 135 | 2 | +0,65 $ | 3 |
| C | 0 | 138 | 1 | −0,18 $ | 1 |
| D | 4 | 119 | 16 | −1,95 $ | 10 |

Les deux victoires de B concernent **le même achat de CRSP le 27 juillet**, repris par deux départs. En retirant ces départs, B compte 135 égalités et deux défaites, avec un écart moyen de −0,39 $. B fait mieux que P sur 33 départs et moins bien sur 7, mais n’améliore pas régulièrement A. La médiane des écarts face à A reste nulle aux deux tarifs pour toutes les variantes.

Aucun écart à cinq et dix séances. À vingt séances, seules les tailles graduées de D changent le solde parmi B, C et D au tarif ordinaire. Sur les quatre fenêtres disjointes de quarante séances au même tarif, B et C égalent A quatre fois et D perd une fois. Les départs se chevauchent et les dates ont déjà servi à formuler l’hypothèse dans [E94](../us_e94_persistance_20261229/README.md). Il faudra de nouvelles dates pour évaluer la répétition de ces observations.

## Vérification

Les 1 390 parcours couvrent cinq règles, 139 départs et deux tarifs. Le contrôle reproduit les 23 120 valorisations de A et P issues d’E94. Les comparaisons incluent aussi R, E87-B sans supplément, et X, E90-C sans filtre sur le titre. L’expérience reste indépendante des ordres et de la publication des portefeuilles virtuels.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e95_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e95_review
.\.venv\Scripts\python.exe -m pytest --no-cov -o addopts= -q tests/test_us_e95_retournement.py
```

- [Comptes](accounts.csv), [horizons](horizons.csv), [comparaisons](paired.csv), [fenêtres disjointes](disjoint.csv) et [critères](decision.csv).
- [Signaux](signals.csv), [demandes](requests.csv), [plans](plans.csv), [ordres simulés](orders.csv) et [valorisations](daily.csv).
- [Activité](activity.csv), [achats modifiés](events.csv), [effets réalisés](impact.csv), [contributions](contributions.csv), [meilleures entrées](winners.csv), [sensibilité par achat](sensitivity.csv), [retrait des dates répétées](drop_date.csv) et [empreintes de contrôle](manifest.json).
