# E64 · Quel mouvement du rang Oracle faut-il privilégier ?

**Sur les 25 configurations, le bonus et la pénalité combinés sur cinq séances gardent le meilleur capital final.** Cette règle B5 reproduit E63-C à 138 078 USD pour 100 000 USD au départ. D5, la pénalité seule sur cinq séances, connaît le recul maximal le plus faible à −14,84 %. Elle finit à 132 390 USD. Les 24 configurations utilisant une trajectoire perdent face au témoin sans trajectoire après retrait de leurs trois premiers contributeurs. Aucune ne passe tous les [critères prévus](protocole.md). Le batch et les portefeuilles virtuels restent inchangés.

![Rendement et recul maximal de six règles selon la durée de la trajectoire Oracle](e64.png)

## Ce que l’on compare

Les 198 séances d’exécution vont du 5 janvier au 16 octobre 2026. Le capital initial est de 100 000 USD. Les frais s’appliquent séparément à l’achat et à la vente. Les mesures de ce rapport utilisent 0,08 % par côté sauf mention contraire.

Le témoin A reprend [E62-F](../us_e62_top_long_20261228/README.md). Chaque soir, parmi les 179 premiers Oracle, le classement LONG limite la sélection aux 20 premiers. Il faut une probabilité LONG supérieure à 50 % et une AUC de calibration au moins égale à 0,50 connue avant la séance. A utilise la moyenne des rangs Oracle et LONG recalculés dans ce groupe. Les règles B à G modifient cette priorité. Le chiffre qui suit la lettre correspond au nombre de séances de la trajectoire Oracle, mesurée sur le rang dans l’univers complet. Tous les comptes proposent 7 à 10 titres selon le jour, soit 1 893 candidatures chacun. Le pilote gère au plus cinq positions entières.

La période de cinq séances est la comparaison principale annoncée avant les calculs. Le modèle E49, les priorités P2, la mémoire P4, la protection mixte et les conventions de prix restent identiques. La liste et les décisions sont recalculées pour chaque stratégie. L’entrée se fait au plus tôt à l’ouverture qui suit le signal.

## Résultats à cinq séances

| Règle | Capital à 0,08 % | Rendement | Pire recul depuis un sommet | Capital à 0,18 % | Achats |
|---|---:|---:|---:|---:|---:|
| A · Sans trajectoire | 130 045 $ | +30,05 % | −19,70 % | 124 363 $ | 151 |
| **B5 · Bonus et pénalité, E63-C** | **138 078 $** | **+38,08 %** | −16,04 % | **131 814 $** | 148 |
| C5 · Bonus seul | 130 764 $ | +30,76 % | −15,00 % | 125 124 $ | 156 |
| **D5 · Pénalité seule** | **132 390 $** | **+32,39 %** | **−14,84 %** | **126 306 $** | 159 |
| E5 · Bonus pour hausse régulière | 127 824 $ | +27,82 % | −20,90 % | 119 798 $ | 154 |
| F5 · Bonus pour accélération | 97 551 $ | −2,45 % | −24,25 % | 93 014 $ | 168 |
| G5 · Pénalité pour retournement | 95 734 $ | −4,27 % | −24,04 % | 90 842 $ | 161 |

La pénalité seule rapporte 2 345 $ de plus que A et le bonus seul 718 $ de plus, écarts calculés avant arrondi. B5 rapporte 8 032 $ de plus que A. Les deux effets ne s’additionnent pas directement. La liste des candidats, les achats, les pondérations et les liquidités évoluent ensemble. L’exposition moyenne atteint 67,13 % pour A, 70,84 % pour B5, 70,09 % pour C5 et 68,64 % pour D5.

## La durée change le résultat

Capital final en USD sur le même parcours continu. La référence A reste à 130 045 $ pour chaque colonne.

| Règle | 3 séances | 5 séances | 10 séances | 20 séances |
|---|---:|---:|---:|---:|
| B · Bonus et pénalité | 110 194 | **138 078** | 104 332 | 117 737 |
| C · Bonus seul | 126 344 | **130 764** | 96 500 | 115 340 |
| D · Pénalité seule | **134 414** | **132 390** | 105 651 | 121 438 |
| E · Hausse régulière | 108 957 | 127 824 | 102 032 | 112 321 |
| F · Accélération | 126 838 | 97 551 | 123 444 | 112 446 |
| G · Retournement | 120 182 | 95 734 | 122 305 | 115 976 |

Seuls les quatre résultats en gras dépassent A. D est la seule famille qui le fait sur deux durées. D3 obtient un recul de −16,12 % et D5 de −14,84 %. D3 ne dépasse toutefois A que pour 12 des 25 départs à date finale commune. Aucun résultat à dix ou vingt séances ne dépasse A sur le parcours continu. F et G à cinq séances finissent sous le capital initial. Les définitions précises des pentes, de la régularité, de l’accélération et du retournement ont été fixées dans le protocole. Ces résultats ne généralisent pas à toutes les façons de mesurer un mouvement.

## Pourquoi le bonus seul ne rapporte-t-il que 718 $ de plus ?

Les colonnes suivantes rapprochent chaque portefeuille de la liste de A à la même date. Les ajouts sont les achats d’un titre absent de la liste A. Les retraits sont des achats de A dont le titre ne figure plus dans la liste de la variante. Seules les positions clôturées contribuent aux montants réalisés.

| Règle | Choix changés | Achats ajoutés, dont clôturés | Résultat réalisé des ajouts | Achats de A exclus, dont clôturés | Résultat que ces achats ont réalisé dans A |
|---|---:|---:|---:|---:|---:|
| B5 | 335 | 43 dont 42 | −4 091 $ | 29 dont 29 | −7 120 $ |
| C5 | 235 | 34 dont 33 | +22 174 $ | 22 dont 22 | −9 948 $ |
| D5 | 152 | 21 dont 21 | +11 983 $ | 12 dont 12 | −2 905 $ |
| E5 | 132 | 21 dont 20 | +4 064 $ | 15 dont 14 | −5 268 $ |
| F5 | 74 | 21 dont 21 | −7 025 $ | 10 dont 10 | −380 $ |
| G5 | 94 | 13 dont 13 | +466 $ | 5 dont 5 | +6 825 $ |

**C5 donne un exemple concret de l’effet des places disponibles.** Les achats ajoutés incluent W le 10 juin (+7 644 $ réalisés) et VSEC le 30 juillet (+6 586 $). Pourtant, même quand les deux listes contiennent le même titre, un portefeuille peut manquer son entrée parce qu’il détient déjà d’autres positions. Voici la décomposition complète des gains et pertes réalisés, avant valorisation des positions encore ouvertes.

| Groupe d’achats | A | C5 |
|---|---:|---:|
| Titre absent de la liste de l’autre compte | −9 948 $ | +22 174 $ |
| Titre sur les deux listes, acheté par un seul compte ce jour-là | +22 917 $ | −7 364 $ |
| Même titre acheté le même jour par les deux comptes, 53 achats chacun | +18 367 $ | +17 643 $ |
| Total réalisé avant arrondi | +31 336 $ | +32 453 $ |

Les achats distincts sur des titres pourtant présents dans les deux listes absorbent environ 30 281 $ de l’avantage apparent des ajouts et retraits. Le solde réalisé et le capital final incluent des éléments différents, notamment les positions encore ouvertes. Ces comptes décrivent les trajectoires observées. Ils ne mesurent pas le gain qu’aurait produit un remplacement isolé.

## Stabilité des résultats

Les deux premières colonnes redémarrent chacune à 100 000 $ avec un pilote neuf. Les trois dernières comptent les résultats strictement supérieurs à A sur les mêmes dates. Les 25 départs se terminent tous le 16 octobre. Les fenêtres de 40 séances se chevauchent à l’intérieur de chaque période.

| Règle | 5 janvier au 17 juin | 18 juin au 16 octobre | Départs décalés | 40 séances, première période | 40 séances, seconde période |
|---|---:|---:|---:|---:|---:|
| A | 145 921 $ | 92 602 $ | — | — | — |
| B5 | 153 185 $ | 93 522 $ | 13/25 | 39/75 | 25/45 |
| C5 | 134 640 $ | 97 495 $ | 14/25 | 32/75 | 33/45 |
| D5 | 133 735 $ | 90 044 $ | 16/25 | 33/75 | 28/45 |
| E5 | 150 151 $ | 94 852 $ | 15/25 | 26/75 | 25/45 |
| F5 | 119 809 $ | 92 206 $ | 3/25 | 24/75 | 14/45 |
| G5 | 118 362 $ | 89 456 $ | 2/25 | 25/75 | 19/45 |
| D3 | 139 394 $ | 93 986 $ | 12/25 | 36/75 | 21/45 |

Toutes les règles à cinq séances perdent de l’argent au redémarrage du 18 juin. C5 limite le mieux cette perte à −2,51 %. Sur les 45 fenêtres de la seconde période, C5 bat A 33 fois et B5 32 fois, mais ne termine au-dessus de 100 000 $ que 21 fois. D5 finit sous A sur les deux redémarrages malgré son meilleur résultat continu. B3 termine à 100 940 $ sur la seconde période avec 0,08 % de frais, puis à 98 904 $ avec 0,18 %.

### Dépendance aux principaux contributeurs

Pour chaque ligne, retirer les trois principaux contributeurs réalisés de la variante des propositions des deux comptes, sans remplacement. Les propositions restantes sont figées puis les achats et soldes sont recalculés. Ces titres sont identifiés après observation. Les résultats de A diffèrent donc selon les lignes.

| Variante | Trois titres retirés | A après retrait | Variante après retrait | Écart avant arrondi |
|---|---|---:|---:|---:|
| B5 | TSEM, GFI, TENB | 113 666 $ | 107 054 $ | −6 612 $ |
| C5 | W, TSEM, VSEC | 106 058 $ | 82 171 $ | −23 887 $ |
| D5 | GLW, TSEM, W | 102 299 $ | 93 714 $ | −8 585 $ |
| D3 | VSEC, TSEM, RMBS | 104 492 $ | 97 950 $ | −6 542 $ |

Les 24 variantes finissent derrière A après ce retrait aux deux tarifs. Individuellement, retirer GLW suffit à placer D5 derrière A. Retirer TSEM seul ou W seul laisse D5 devant A. La dépendance aux grands gagnants reste déterminante.

## Vérifications et limites

- A et B5 reproduisent les sélections, scores, valorisations quotidiennes et 150 simulations de leurs témoins [E63-A et E63-C](../us_e63_trajectoires_20261228/README.md). Au total, 3 750 simulations, 146 résultats de retraits groupés et 99 retraits individuels. Ces calculs réutilisent les mêmes dates. Ils ne représentent pas des périodes indépendantes et ne couvrent pas la baisse de fin 2024 et début 2025.
- Les simulations reprennent [l’alignement de SNEX et les prix archivés E62](../us_e62_top_long_20261228/README.md). Les prix quotidiens remplacent les données à cinq minutes sur 14 des 151 entrées de A, 15 des 148 de B5, 17 des 156 de C5 et 15 des 159 de D5. La couverture intrajournalière est partielle sur respectivement 8, 12, 16 et 18 autres entrées. Aucun achat en continu à 0,08 % avec un volume quotidien nul ou manquant.
- Un seul parcours détient un titre lors d’une variation absolue de plus de 45 % entre clôtures. Il s’agit de STRL dans D20, fenêtre du 19 mars au 14 mai. Les archives SIP et locales concordent sur les prix des 4 et 5 mai. Les 19 actions sont sorties à l’ouverture du 5 mai à 727,45 $ après dix séances, pour +4 732 $ réalisés. Le contrôle a conservé cette opération. Elle ne concerne aucun parcours continu.
- Les critères sont identiques aux deux tarifs et les mêmes vérifications sont produites contre B5. Aucun suivi supplémentaire ni changement de configuration. L’étape la plus informative serait de mesurer séparément l’effet des titres retenus et celui de l’occupation des cinq places, en comparant les occasions à montant fixe avant de rejouer le portefeuille.

## Reproduction et données

Depuis la racine du projet, avec l’environnement Python et les archives locales E49, E52, E62, E63 et SIP, exécuter les modules dans cet ordre. Aucune collecte ni écriture en base.

```text
python -m scripts.research.us_e64_selection
python -m scripts.research.us_e64_replay
python -m scripts.research.us_e64_review
```

[Synthèse](summary.csv) · [Comparaisons aux deux témoins](comparisons.csv) · [Trajectoires](trajectories.csv) · [Sélections](selections.csv) · [Scores](scores.csv) · [Achats](trades.csv) · [Simulations](accounts.csv) · [Capital quotidien](equity.csv) · [Retraits groupés](omissions.csv) · [Retraits individuels](single_exclusions.csv) · [Variations extrêmes](crossings.csv) · [Détail STRL](crossing_detail.csv) · [Vérifications](manifest.json)
