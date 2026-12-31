# E88 · Réduire les achats quand plusieurs pilotes perdent ensemble

**Aucune des trois règles collectives ne remplit les critères de suivi virtuel.** La réduction par paliers D limite le recul dans 94 des 139 fenêtres de quarante séances, mais termine devant A seulement 40 fois. Sur 178 séances, elle termine à 107 147 $ contre 109 520 $ pour A et 111 775 $ pour la réduction individuelle E87-B. Aucun changement dans le batch, les modèles ou les portefeuilles virtuels.

## Règles comparées

Chaque portefeuille commence avec 100 000 $ et aucune position. Les règles collectives utilisent les cinq comptes pilotes de 20 000 $ qui proposent les titres dans [E87](../us_e87_priorite_20261229/README.md). Les rendements incluent les frais et les positions en cours. Les dix premières décisions sont identiques. Ensuite, les soldes à la clôture du signal déterminent le montant demandé pour la séance suivante. Le classement reste inchangé.

- **A** conserve les montants de référence d’E87-A.
- **B** réduit les nouvelles demandes de 25 % quand au moins trois mêmes pilotes perdent à la fois sur les cinq et les dix dernières séances.
- **C** réduit les demandes de 25 % si le capital cumulé des cinq pilotes baisse sur cinq et dix séances et si les cinq dernières séances font moins bien que les cinq précédentes.
- **D** ajuste la réduction de 6,25 points au maximum par séance, jusqu’à 25 %. La cible augmente avec le nombre de pilotes en perte et la présence du signal C. Sans majorité en perte, elle revient vers zéro.
- **U**, le contrôle, réduit toutes les demandes de 5 % à partir de la onzième décision. **E87-B** réduit seulement les contributions des pilotes qui sous-performent leurs pairs.

Le [protocole](protocole.md) fixe les seuils et les critères avant le calcul des résultats. Aucune vente forcée ne résulte d’une alerte.

## Parcours du 3 février au 16 octobre 2026

Les 178 séances utilisent des actions entières et cinq places. Les frais sont prélevés à l’achat puis à la vente. Le recul maximal mesure la baisse depuis un sommet en tenant compte des observations en cours de séance. L’exposition est la proportion moyenne de capital investie au tarif de base.

| Règle | Solde à 0,08 % | Recul maximal | Exposition | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|---:|
| A · Référence | 109 520 $ | −17,88 % | 79,84 % | 103 206 $ | −18,71 % |
| B · Majorité | 103 891 $ | −16,90 % | 74,07 % | 100 977 $ | −17,30 % |
| C · Accélération de la baisse | 105 242 $ | −16,91 % | 75,52 % | 101 447 $ | −17,52 % |
| D · Paliers | 107 147 $ | −17,29 % | 76,88 % | 102 606 $ | −18,07 % |
| U · Réduction fixe | 109 102 $ | −17,04 % | 76,72 % | 105 266 $ | −17,65 % |
| E87-B · Individuelle | **111 775 $** | **−14,57 %** | 71,62 % | **106 017 $** | **−15,34 %** |

D et U ont une exposition moyenne proche. À 0,08 %, D termine 1 956 $ derrière U et subit un recul légèrement plus marqué. Pour ce parcours, choisir les jours de réduction avec les alertes collectives n’apporte pas d’avantage face à la réduction fixe.

![Capital des pilotes avec périodes de réduction B, puis comparaison des 139 départs](e88.png)

## Pourquoi les gains diminuent-ils ?

À 0,08 %, B réduit les demandes pendant 40 séances. Seulement 27 de ces journées comprennent de nouveaux achats. Sur les 142 acquisitions, 43 sont concernées par B, 33 par C et 50 par D. Les trois variantes retrouvent les dix meilleures entrées de A, avec des bénéfices différents en raison des quantités achetées.

| Règle | Gains sur les dix meilleures entrées de A | Part conservée | Ensemble des gains réalisés | Ensemble des pertes réalisées |
|---|---:|---:|---:|---:|
| A | 37 016 $ | 100 % | 84 862 $ | −78 297 $ |
| B | 31 542 $ | 85,2 % | 74 049 $ | −72 647 $ |
| C | 33 918 $ | 91,6 % | 77 572 $ | −74 855 $ |
| D | 34 581 $ | 93,4 % | 80 041 $ | −75 587 $ |
| U | 34 981 $ | 94,5 % | 80 860 $ | −74 613 $ |
| E87-B | 32 133 $ | 86,8 % | 76 846 $ | −67 953 $ |

D réduit les pertes réalisées d’environ 2 710 $ mais abandonne environ 4 821 $ de gains réalisés par rapport à A. Les soldes finaux incluent aussi les positions encore ouvertes.

**Exemple du 27 juillet.** Trois pilotes avaient perdu sur les deux horizons. A achète 349 actions SHAK et B en achète 255. Les deux vendent le 10 août. Le bénéfice de B est de 3 059 $ contre 4 187 $ pour A. D achète 324 actions et gagne 3 887 $.

### Que se passe-t-il juste après les alertes ?

Sur le parcours de février à 0,08 %, le capital collectif progresse en moyenne de 2,24 % sur les cinq séances suivant les 35 signaux de B disposant d’un suivi complet. Il progresse de 0,07 % en moyenne sur les 128 dates sans alerte après les dix premières séances. Des journées consécutives peuvent appartenir à la même baisse.

Pour limiter ce chevauchement, un diagnostic complémentaire retient uniquement le premier signal de chaque épisode avec cinq séances complètes, en écartant les débuts distants de moins de cinq séances du dernier début retenu.

| Règle | Reprises sur cinq séances | Rendement collectif moyen | Reprises à 0,18 % |
|---|---:|---:|---:|
| B | 8/11 | +1,29 % | 6/11 |
| C | 7/11 | +0,91 % | 7/12 |
| D | 8/11 | +1,29 % | 6/11 |

B et D commencent leurs réductions aux mêmes dates sur ces épisodes. Ces chiffres décrivent les cinq pilotes, dont certaines positions sont déjà ouvertes. Ils ne mesurent pas le seul rendement des nouveaux achats. Le faible nombre d’épisodes ne permet pas de déduire qu’une alerte prédit une reprise.

## Robustesse selon le jour du lancement

Les 139 fenêtres démarrent chaque séance du 3 février au 21 août. Les écarts de solde sont calculés face à A, date par date. Les égalités ne sont pas des victoires.

| Règle | Solde supérieur à 0,08 % | Écart médian | Recul moindre | Solde supérieur à 0,18 % | Écart médian | Recul moindre |
|---|---:|---:|---:|---:|---:|---:|
| B | 34/139 | −428 $ | 87/139 | 36/139 | −385 $ | 91/139 |
| C | 29/139 | −388 $ | 79/139 | 38/139 | −349 $ | 84/139 |
| D | 40/139 | −159 $ | 94/139 | 37/139 | −154 $ | 95/139 |

Sur les 42 fenêtres où A termine en perte à 0,08 %, D améliore le solde dans 18 cas, contre 30 pour E87-B et 31 pour U. Sur les 97 autres fenêtres, D concède un écart médian de 178 $ contre 580 $ pour E87-B. D préserve donc mieux les gains dans ces périodes, avec une protection plus faible lorsque A perd. La séparation dépend du résultat final de A et sert uniquement à l’analyse après simulation.

Sur les quatre fenêtres disjointes d’E87, B et C devancent A une fois chacun et D aucune fois au tarif de base. Deux fenêtres consécutives du calendrier complet partagent 39 séances. Ces simulations réutilisent des dates déjà explorées.

### Autres départs en espèces au tarif de base

| Départ jusqu’au 16 octobre | A | B | C | D | U | E87-B |
|---|---:|---:|---:|---:|---:|---:|
| 18 juin · 84 séances | 127 451 $ | 124 751 $ | 125 637 $ | 126 471 $ | 126 700 $ | 125 225 $ |
| 29 juin · 78 séances | 103 354 $ | 102 365 $ | 102 731 $ | 102 986 $ | 103 215 $ | 102 536 $ |

Les trois variantes collectives terminent derrière A sur les trois parcours au tarif de base. Aucune n’atteint les 70 victoires requises sur 139 aux deux tarifs. [Critères détaillés](decision.csv).

## Piste E89

Distinguer une baisse persistante d’une reprise déjà engagée. Garder la réduction individuelle d’E87-B comme témoin. Tester une levée de la réduction quand le capital des pilotes se redresse sur les deux ou trois dernières clôtures malgré une baisse sur cinq et dix séances. Comparer les bénéfices préservés sur les grands gagnants et les pertes lors des baisses qui se prolongent. Le signal devra être connu avant l’achat et vérifié sur d’autres périodes.

## Vérification et reproduction

1 112 simulations des quatre règles principales et 556 contrôles. Les soldes et les autres observations quotidiennes de A et d’E87-B concordent sur 23 120 lignes avec l’archive précédente. Une seconde méthode vérifie la majorité des pilotes, la trajectoire collective et les paliers. Les contrôles portent aussi sur les dates, les actions entières, les frais et les dix premières séances. Les données de prix, les règles de protection et leurs limitations restent celles d’E87. Aucun modèle n’a été réentraîné.

Depuis la racine du projet, en conservant les archives E82 à E87, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e88_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e88_review
.\.venv\Scripts\python.exe -m pytest -q tests/test_us_e88_collectif.py
```

[Comptes](accounts.csv) · [Comparaisons](comparisons.csv) · [Contrôles](controls.csv) · [Résultats par durée](horizons.csv) · [Contributions](contributions.csv) · [Grands gagnants](winners.csv) · [Signaux](signals.csv) · [Activité](activity.csv) · [Suivi à cinq séances](forward.csv) · [Épisodes](episodes.csv) · [Soldes](daily.csv) · [Propositions](plans.csv) · [Ordres simulés](orders.csv) · [Empreintes](manifest.json)
