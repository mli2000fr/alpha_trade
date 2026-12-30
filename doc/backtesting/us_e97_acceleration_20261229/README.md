# E97 · L’accélération de l’écart entre pilotes améliore-t-elle E96-C ?

**Conserver E96-C en suivi virtuel. Aucune variante E97 ne franchit les critères prévus.** Sur 178 séances, E97-C ramène le recul maximal en séance de 13,43 % à 12,39 % et termine 6 030,55 $ sous E96-C. La variante D, qui module seulement les achats déjà visés par E96-C, termine 1 293,63 $ sous la référence.

## Question et méthode

Les cinq pilotes sont les portefeuilles simulés qui proposent les titres. À chaque clôture, pour chacun des horizons de 3, 5, 10 et 20 séances, on mesure la différence de rendement entre le meilleur et le moins bon pilote. On exige un gagnant, un perdant et au moins cinq points d’écart. Si l’écart passe de 3 à 4 puis 7 points à deux séances d’intervalle, il s’est d’abord élargi d’un point, puis de trois. C’est une accélération.

L’horizon de 20 séances demande 24 séances clôturées pour comparer les deux vitesses. Un horizon incomplet ne compte pas. Aucun ajustement pendant les dix premières séances. Une seule réduction s’applique à la demande E91-C avant la protection mixte habituelle. Les mêmes titres, priorités et règles de sortie sont conservés. [Protocole avant replay](protocole.md).

| Règle | Part de l’achat conservée |
|---|---|
| A · E96-C | 75 % quand l’écart de cinq séances dépasse celui du bloc précédent avec au moins cinq points et des rendements de signes opposés. Sinon 100 %. |
| B · Expansion | 100 %, 90 %, 75 % ou 50 % pour zéro, un, deux ou au moins trois horizons en expansion. |
| C · Accélération | Mêmes paliers. Seuls les horizons dont l’écart s’élargit de plus en plus vite comptent. |
| D · Alerte E96-C modulée | En cas d’alerte A, 90 % sans accélération, 75 % avec un horizon, 50 % avec au moins deux. Sinon 100 %. |
| U · Réduction fixe sur alerte | 75 % dès qu’un horizon accélère, sinon 100 %. |
| R · E91-C | 100 % de la demande de référence avant protection mixte. |

## Soldes au 16 octobre 2026

Capital de 100 000 $ par départ. Les soldes incluent les positions encore ouvertes. Les baisses maximales tiennent compte des fluctuations en séance. Frais de 0,08 % à chaque achat et vente sauf dans la dernière colonne.

| Règle | 3 février · 178 séances | Baisse max. | 18 juin · 84 séances | 29 juin · 78 séances | 178 séances à 0,18 % |
|---|---:|---:|---:|---:|---:|
| A · E96-C | **114 058,88 $** | −13,43 % | 125 773,09 $ | 102 914,96 $ | **110 313,42 $** |
| B · Expansion | 108 057,28 $ | −12,39 % | 126 663,78 $ | 102 850,48 $ | 103 810,57 $ |
| C · Accélération | 108 028,33 $ | −12,39 % | 126 263,05 $ | 103 409,26 $ | 104 016,77 $ |
| D · Alerte modulée | 112 765,25 $ | −13,29 % | 126 633,12 $ | 103 308,29 $ | 107 809,80 $ |
| U · Réduction fixe sur alerte | 109 876,50 $ | −12,75 % | 124 388,30 $ | 104 170,66 $ | 105 994,99 $ |
| R · E91-C | 111 905,79 $ | −14,57 % | 125 252,84 $ | 102 601,77 $ | 106 241,36 $ |

![Bilan des comptes E97](e97.png)

## Le risque augmente-t-il avec le nombre d’horizons en accélération ?

Sur le parcours principal, on observe le compte R dans les cinq séances qui suivent chaque signal, lorsque les quatre horizons sont disponibles et que les cinq séances futures sont complètes. Un recul signifie qu’au moins une clôture se situe 2 % ou davantage sous le solde de départ.

| Horizons en accélération | Observations | Rendement moyen à cinq séances | Fréquence du recul |
|---|---:|---:|---:|
| 0 | 64 | +0,95 % | 25,0 % |
| 1 | 45 | +0,68 % | 33,3 % |
| 2 | 24 | +0,25 % | 37,5 % |
| 3 ou 4 | 17 | −0,22 % | 41,2 % |

Ce gradient disparaît sur les autres départs. En limitant chaque départ aux 40 premières séances, en regroupant trois et quatre confirmations puis en donnant le même poids à chaque date au sein de chaque catégorie, on obtient respectivement **30,9 %, 27,3 %, 30,4 % et 28,8 %** de reculs. Les signaux se chevauchent et une même date peut figurer dans plusieurs catégories. L’accélération ne donne donc pas une prévision stable du risque sur ces données.

## Comparaisons face à E96-C sur 139 départs de quarante séances

| Règle | Mieux | Identique | Moins bien | Écart moyen | Écart médian |
|---|---:|---:|---:|---:|---:|
| B | 71 | 0 | 68 | −260,13 $ | +22,45 $ |
| C | 64 | 0 | 75 | −233,68 $ | −63,12 $ |
| D | 64 | 14 | 61 | −36,68 $ | 0,00 $ |
| U | 67 | 1 | 71 | −221,44 $ | −30,21 $ |

Les cinq et dix premières séances sont identiques par construction. Sur les quatre fenêtres disjointes de quarante séances, C bat A deux fois, B et D une seule fois chacune. Face à B, C gagne 56 fois, perd 71 fois et fait jeu égal 12 fois. Son avantage moyen sur B de 26,45 $ à quarante séances ne se retrouve pas sur les 178 séances, où C termine 28,96 $ derrière B.

## Pourquoi la réduction des pertes ne suffit pas

Sur les 178 séances au tarif ordinaire, C réduit les demandes 93 jours sur les 168 possibles, contre 53 pour A. C conserve les dix meilleures entrées de A, mais leur contribution passe de 32 953 $ à 28 711 $. Sur toutes les opérations clôturées, C évite environ 2 536 $ de pertes et laisse échapper 8 500 $ de gains. Les positions encore ouvertes comptent aussi dans le solde de fin. Les variantes B et C ont une exposition moyenne de 62,71 % et 64,39 %, contre 68,31 % pour A.

Les résultats résistent à un contrôle par date. En remettant la taille A une journée à la fois sur les 178 séances à frais ordinaires, le meilleur écart obtenu par C reste de −4 098,94 $. Pour D il reste de −630,20 $. En répétant ce contrôle pour C sur tous les départs de quarante séances, le meilleur écart moyen reste de −115,77 $. La contre-performance dépasse l’effet d’une seule décision.

**Suite proposée.** Garder E96-C comme référence. Une piste serait de conserver son déclenchement et de limiter la réduction aux titres soutenus par peu de pilotes, afin de mesurer si les grandes hausses captées par plusieurs pilotes sont mieux préservées. Cette hypothèse demande un test distinct.

## Contrôles et reproduction

1 668 parcours principaux, six règles, 139 départs et deux tarifs. Les 23 120 valorisations de contrôle reproduisent E96-C et E91-C. Les variables de décision ont été recalculées indépendamment avec les seules clôtures disponibles avant chaque ouverture. Les résultats futurs servent au bilan. Ces tests reposent sur des dates déjà utilisées par E96. Aucun déploiement d’E97.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e97_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e97_review
.\.venv\Scripts\python.exe -m pytest --no-cov -o addopts= -q tests/test_us_e97_acceleration.py
```

- [Comptes](accounts.csv), [horizons](horizons.csv), [comparaisons](paired.csv), [fenêtres disjointes](disjoint.csv) et [critères](decision.csv).
- [Signaux](signals.csv), [demandes](requests.csv), [plans](plans.csv), [ordres simulés](orders.csv) et [valorisations](daily.csv).
- [Risque futur](forecasts.csv), [observations](outcomes.csv), [activité directe](activity.csv), [quantités](events.csv), [contributions](contributions.csv) et [meilleures entrées](winners.csv).
- [Retrait d’une décision à 178 séances](omit_alert.csv), [retrait d’une date à 40 séances](omit_rolling.csv), [exclusion de parcours entiers](drop_date.csv) et [empreintes de contrôle](manifest.json).
