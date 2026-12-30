# E85 · Quand transférer le poids des pilotes ?

**Les trois transitions programmées rapportent moins que le maintien des voix préparées sur les trois parcours longs, aux deux tarifs.** Sur les 178 séances commencées le 3 février, A atteint 109 520 $ contre environ 104 290 $ avec une transition et 107 552 $ sans préparation. A subit toutefois un recul de 17,88 %, contre 14,43 % sans préparation. Aucune variante ne satisfait tous les critères du [protocole](protocole.md). Aucun changement du batch, des modèles ou des portefeuilles virtuels.

## Principe

Deux groupes de cinq pilotes utilisent les modèles R81 à R85 et la règle de régularité d’[E83-D](../us_e83_pilotes_20261229/README.md). Le premier groupe commence ses simulations vingt séances avant la date retenue. Le second démarre le jour du lancement. Tous les portefeuilles E85 utilisent les mêmes propositions du second groupe. Seul le poids attribué à chaque pilote change.

- **A** emploie les voix du groupe préparé pendant tout le parcours. Ces voix évoluent chaque jour avec les performances du groupe. C’est le contrôle `votes_B` d’[E84](../us_e84_preparation_20261229/README.md).
- **B, C et D** commencent comme A. Le poids du second groupe augmente progressivement sur 5, 10 ou 20 séances. Pour C, après cinq séances terminées, chaque groupe contribue pour moitié. Après dix séances, les nouvelles voix déterminent entièrement le classement et la taille des demandes.
- **T** utilise les voix du second groupe dès le début, avec des poids égaux pour les cinq premières décisions, comme E84-A. Il sert à mesurer l’intérêt de la préparation.
- Les témoins externes E82-A et E82-B emploient leurs sélections propres. Chaque compte démarre avec 100 000 $ en espèces, cinq places et des actions entières. Aucun gain ni aucune position des pilotes ne sont transférés.

## Trois dates de départ, une même date de fin

Soldes au 16 octobre 2026 avec 0,08 % de frais à l’achat et à la vente. Le recul maximal, calculé depuis un sommet en tenant compte des observations en cours de séance, concerne le départ du 3 février. La dernière colonne reprend ce même départ avec 0,18 % par côté.

| Règle | 3 février · 178 séances | Recul maximal | 18 juin · 84 séances | 29 juin · 78 séances | 178 séances à 0,18 % |
|---|---:|---:|---:|---:|---:|
| T · Sans préparation | 107 552 $ | −14,43 % | 115 809 $ | 93 146 $ | 94 695 $ |
| **A · Voix préparées** | **109 520 $** | −17,88 % | **127 451 $** | **103 354 $** | **103 206 $** |
| B · Transition sur 5 séances | 104 291 $ | −15,05 % | 124 330 $ | 94 575 $ | 91 830 $ |
| C · Transition sur 10 séances | 104 291 $ | −15,05 % | 124 329 $ | 94 575 $ | 91 830 $ |
| D · Transition sur 20 séances | 104 295 $ | −15,05 % | 123 694 $ | 96 555 $ | 91 830 $ |
| E82-A · Modèle commun | 98 812 $ | −17,29 % | 115 134 $ | 102 491 $ | 94 365 $ |
| E82-B · Moyenne des probabilités | 110 991 $ | −12,18 % | 101 303 $ | 96 443 $ | 105 730 $ |

E82-B devance A de 1 471 $ sur les 178 séances et subit un recul moins marqué. Sur les deux parcours commencés en juin, A devance les deux références externes. Le gain de 27,45 % obtenu avec A en démarrant le 18 juin se réduit à 3,35 % au départ du 29 juin. Ces périodes ont des dates de fin identiques et des durées différentes.

![Capital à partir du 3 février et distribution des écarts sur quarante séances](e85.png)

### Pourquoi les trois courbes de transition se confondent-elles ?

B et C ont exactement les mêmes soldes quotidiens sur les 178 séances au tarif de base. La différence maximale entre B et D reste inférieure à 5 $. Le changement des poids peut laisser le classement et le nombre d’actions entières inchangés. Le 3 février, les quatre variantes achètent GWRE, HUM, TTD, NTNX et LEGN. Le témoin T achète ZLAB à la place de LEGN.

Même après la transition, des titres déjà détenus peuvent occuper les places disponibles. Sur 139 départs au tarif de base, B réalise encore des achats différents de T après les cinq premières séances dans 63 cas. Pour C et D, ce nombre atteint respectivement 64 et 75 après leurs transitions. Le contrôle compare le symbole et la date d’ouverture, sans compter les seuls écarts de quantité.

## Ce qui se répète sur quarante séances

Les 139 départs couvrent chaque séance du 3 février au 21 août. Les gains sont comparés à date de départ identique. Un portefeuille qui bat un autre peut finir en perte. Le tableau utilise les frais de 0,08 % par côté.

| Variante | Victoires sur T | Égalités avec T | Écart médian face à T | Victoires sur A | Écart médian face à A | Soldes sous 100 000 $ |
|---|---:|---:|---:|---:|---:|---:|
| A · Voix préparées | 77/139 | 0 | +392 $ | — | — | 42 |
| B · 5 séances | 68/139 | 14 | 0 $ | 63/139 | −210 $ | 45 |
| C · 10 séances | 67/139 | 9 | 0 $ | 62/139 | −329 $ | 46 |
| D · 20 séances | 76/139 | 2 | +2,66 $ | 66/139 | −44 $ | 43 |

D remporte presque autant de comparaisons que A face à T. Son écart médian de 2,66 $ reste faible pour 100 000 $ de départ. Sur 28 dates, son solde est à moins de 10 $ de celui de T. À 0,18 %, D bat A sur 70 dates, avec un écart médian de 1,07 $. Sur les 178 séances, D termine 11 376 $ derrière A à ce tarif.

**Effet du calendrier.** A bat T sur 30 des 49 départs déjà étudiés par E84, puis sur seulement 47 des 90 autres au tarif de base. Au tarif élevé, A gagne sur 45 des 90 dates supplémentaires, une de moins que le seuil fixé. Les quatre fenêtres disjointes démarrant le 3 février puis toutes les quarante séances favorisent toutes A face à T aux deux tarifs. Quatre essais restent peu nombreux.

Deux fenêtres consécutives partagent 39 séances sur 40. Les 90 dates supplémentaires réutilisent des cours déjà observés et ne constituent pas une validation indépendante. L’univers, les données intrajournalières parfois incomplètes et le nombre d’expériences déjà menées sur 2026 limitent la portée des conclusions.

## Décision et prochaine expérience

Le supplément de recul de A par rapport à T atteint 3,46 points au tarif de base et 3,68 points au tarif élevé sur les 178 séances, au-delà du point autorisé. Les trois transitions échouent notamment sur les soldes des parcours longs face à A. [Détail des critères](decision.csv).

**Piste E86** — Étudier une transition conditionnelle. Conserver les voix préparées tant que leur intérêt persiste. Comparer les résultats de deux comptes témoins simulés en parallèle, A et T, en tenant compte uniquement des séances déjà terminées. Tester si passer progressivement à T après une dégradation persistante de A réduit le recul. Fixer la règle avant le replay et réserver des dates inédites à la validation.

## Contrôles et reproduction

1 946 simulations couvrent 139 lancements, sept comptes et deux tarifs. Les résultats à 5, 10, 20 et 40 séances sont extraits de chaque parcours. Les 16 336 observations quotidiennes des quatre références reprises d’E84 concordent aux deux tarifs. Les contrôles portent sur les voix et leur calendrier, le premier jour identique entre A et D, les actions entières, les frais, les positions et les soldes. Les prix et les règles de continuité des titres restent ceux d’E84.

Depuis la racine du projet, avec les archives E82 à E84 disponibles, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e85_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e85_review
.\.venv\Scripts\python.exe -m pytest -q tests/test_us_e85_transition.py
```

[Comptes](accounts.csv) · [Résultats par durée](horizons.csv) · [Comparaisons](comparisons.csv) · [Différences d’achats](divergence.csv) · [Soldes](daily.csv) · [Voix](weights.csv) · [Propositions](plans.csv) · [Ordres simulés](orders.csv) · [Empreintes](manifest.json)
