# E42 — Réduire les achats LONG selon le risque estimé

**27 décembre 2026 · Résultat encourageant en simulation, validation insuffisante.** E42 termine à **422 200 $**, soit **42 165 $ de plus** que B29 à 0,08 % de frais par côté. Le recul maximal passe de 23,34 % à 20,57 %. Les deux comptes achètent les mêmes titres aux mêmes dates. La différence vient de la taille des achats et de ses effets sur la suite du portefeuille. Le test statistique principal manque le seuil prévu. B29 reste la référence.

![Évolution du capital de B29 et E42 avec les frais habituels](e42.png)

## Ce que change E42

Pour un achat prévu de 10 000 $, E42 peut engager 10 000 $, 7 500 $ ou 5 000 $ avant arrondi en actions entières. Le solde reste disponible. Aucun titre de remplacement, aucun changement de la sélection B29 ou des sorties. Sur 657 [propositions](proposals.csv), 470 gardent leur taille, 105 passent à 75 % et 82 à 50 %. Les deux comptes exécutent 656 achats dont 652 clôturés et quatre encore ouverts à la fin.

Les portefeuilles simulés démarrent chacun à 100 000 $ en 2021 et suivent B29 jusqu’à la clôture du 3 janvier 2023. Ils conservent leurs positions à cette date. La comparaison couvre alors **939 séances**, jusqu’au 1ᵉʳ octobre 2026. Les 203 propositions antérieures sur les 860 du pilote P2/P4 restent inchangées. Chaque compte gère ses liquidités, arrondis, dividendes, intérêts, stops et protection mixte. Toutes les clôtures témoins sont reproduites à 0,000001 $ près.

| Mesure | B29 | E42 | B29 frais élevés | E42 frais élevés |
|---|---:|---:|---:|---:|
| Frais par achat ou vente | 0,08 % | 0,08 % | 0,18 % | 0,18 % |
| Capital au début de la comparaison | 124 249 $ | 124 249 $ | 111 147 $ | 111 147 $ |
| Capital final | 380 035 $ | **422 200 $** | 270 525 $ | **314 437 $** |
| Recul maximal en séance | −23,34 % | −20,57 % | −25,71 % | −22,14 % |
| Exposition moyenne | 73,51 % | 67,94 % | 73,19 % | 67,67 % |
| Pertes cumulées sur les positions clôturées | 913 467 $ | 821 792 $ | 736 662 $ | 681 579 $ |
| Grands gagnants conservés | 65 | 65 | 64 | 64 |
| Baisse de fin 2024 à début 2025 à départ identique | −20,43 % | −17,67 % | −22,33 % | −19,20 % |

Sur la baisse du **27 novembre 2024 au 4 avril 2025**, E42 réduit 21 propositions sur 76. Le tableau repart exactement des positions et du capital de B29 le 27 novembre. En laissant les comptes poursuivre chacun leur trajectoire, E42 perd 18,04 % sur ces dates à frais habituels contre 20,43 % pour B29. Cette période difficile était déjà connue avant le test.

| Rendement du portefeuille | B29 | E42 | Écart en points |
|---|---:|---:|---:|
| 2023 à partir du 3 janvier | +57,89 % | +53,53 % | −4,36 |
| 2024 | +49,62 % | +50,56 % | +0,94 |
| 2025 | +31,20 % | +39,93 % | +8,73 |
| 2026 jusqu’au 1ᵉʳ octobre | −1,32 % | +5,05 % | +6,37 |

La majeure partie de l’avance apparaît en 2025 et 2026. Les écarts sont calculés avant arrondi. Voir les [rendements annuels](annual.csv), les [comptes](accounts.csv) et le [bilan détaillé](summary.csv).

## Ce qui explique le résultat

Sur les achats ouverts puis clôturés pendant la comparaison, E42 évite **91 675 $ de pertes** et renonce à **47 934 $ de bénéfices**. Les mêmes dollars sont réinvestis au fil des séances. L’écart sur les positions clôturées est de 43 740 $ avant arrondi des composantes. Le reste du compte, dont les positions encore ouvertes, ramène l’avantage final à 42 165 $.

Un grand gagnant rapporte au moins 15 % net sur le montant acheté. E42 réduit 12 de ces 65 achats. Les 65 restent de grands gagnants et rapportent ensemble 582 522 $ contre 600 077 $ chez B29, soit **97,1 % des gains conservés**. Voir le rapprochement par symbole et date d’entrée à [0,08 %](paired_8.csv) et [0,18 %](paired_18.csv).

| Taille décidée par E42 | Achats clôturés | Résultat cumulé chez B29 | Résultat cumulé chez E42 |
|---|---:|---:|---:|
| 100 % | 466 | +313 967 $ | +316 749 $ |
| 75 % | 105 | −8 814 $ | −3 307 $ |
| 50 % | 81 | −66 510 $ | −31 058 $ |

Même à 100 %, les montants en dollars divergent car le capital disponible et la protection évoluent. À quantités B29 simplement multipliées par les fractions prévues, sans réinvestissement des écarts, l’effet direct estimé atteint +33 255 $ pour le groupe réduit de moitié et +2 203 $ pour le groupe à 75 %.

## Les trajectoires apportent-elles quelque chose ?

**Dans ce rejeu, la version complète termine 38 220 $ devant celle qui utilise uniquement les indicateurs du jour.** Cette dernière conserve les scores du jour, le dernier bilan connu et l’écart courant entre générations de modèle. Les scores existants peuvent déjà contenir de l’historique. La comparaison porte sur les trajectoires ajoutées par E42.

| Variante à 0,08 % par côté | Capital final | Recul maximal |
|---|---:|---:|
| B29 | 380 035 $ | −23,34 % |
| Réduction uniforme calculée sur le trimestre précédent | 362 462 $ | −21,58 % |
| Meilleure des quinze règles fixes d’[E41](../us_e41_tailles_20261227/README.md) rejouées depuis 2023, divergence en liquidités | 396 105 $ | −23,34 % |
| Indicateurs du jour | 383 980 $ | −22,01 % |
| Prévision des pertes seule | 396 201 $ | −21,60 % |
| Sans le groupe score LONG et trajectoire | 411 525 $ | −21,28 % |
| Sans comparaison des générations | 383 672 $ | −22,66 % |
| Sans les rangs Oracle | 409 856 $ | −20,68 % |
| Sans les cours et volumes | 384 589 $ | −21,21 % |
| Sans les publications financières | 422 073 $ | −20,52 % |
| Sans les résultats collectifs récents | 392 090 $ | −21,04 % |
| **E42 complète** | **422 200 $** | **−20,57 %** |

Les écarts les plus marqués apparaissent quand on retire la comparaison des générations, les cours et volumes ou les résultats collectifs. Retirer les publications financières change peu le capital final. Chaque retrait entraîne un nouveau modèle et de nouveaux seuils. Les effets se recouvrent et ne s’additionnent pas. Le témoin uniforme utilise la moyenne d’apprentissage au premier trimestre puis celle des sélections du trimestre précédent. Son exposition diffère de celle d’E42.

## Apprentissage et qualité des prévisions

Le [protocole](protocole.md) fixe le modèle principal, les contrôles et les critères avant apprentissage. Pour pallier le manque d’exemples par action, E42 apprend sur toutes les sélections LONG B29, avec le même poids total par séance. Les deux régressions logistiques partagent 43 variables, sans identifiant de titre. Une estime la probabilité de perte, l’autre celle d’un gain d’au moins 15 %. Le score de prudence soustrait deux fois la seconde estimation à la première. Les seuils de 75 et 90 centiles sur l’apprentissage déterminent les réductions à 75 % et 50 % du montant.

Les trajectoires couvrent suivant les indicateurs 3 à 60 séances ou trois publications trimestrielles. Les résultats des paniers entrent dans les calculs après leur échéance à J+11. Les dépôts sont antérieurs au signal. Sur 7 660 [prévisions](choices.csv), 5 768 disposent d’un ancien score, 5 163 de données financières comparables et 7 031 d’une variation du score LONG sur 20 séances. Les médianes de remplacement et la standardisation utilisent uniquement les exemples d’apprentissage. Les valeurs manquantes sont signalées au modèle.

Les [15 réentraînements trimestriels](training.csv) vont de 1 725 exemples sur 71 actions à 8 720 exemples sur 365 actions. Seuls les résultats disponibles strictement avant le trimestre sont admis. Parmi les 7 660 sélections, 100 n’ont pas encore atteint leur échéance dans l’archive et 9 de juin 2026 ont un résultat manquant. Ces lignes restent dans les décisions et sont écartées des statistiques de prévision.

| Taille | Propositions évaluables | Fréquence de perte | Gain d’au moins 15 % | Rendement moyen |
|---|---:|---:|---:|---:|
| 100 % | 463 | 55,51 % | 11,45 % | +1,79 % |
| 75 % | 105 | 61,90 % | 5,71 % | +0,26 % |
| 50 % | 81 | 72,84 % | 8,64 % | −0,75 % |

Ces [résultats par groupe](tiers.csv) portent sur des achats théoriques à dix séances, stop de 5 %, frais de 0,08 % par côté. Le portefeuille suit ses propres règles de sortie. Les 649 propositions évaluables et les 652 achats clôturés correspondent donc à deux mesures différentes.

**Limite importante** — Sur les 7 551 sélections évaluables, la capacité à classer les pertes est faible et celle à classer les grands gains est proche du hasard (AUC de 0,517 et 0,502, hasard à 0,5). Les deux erreurs quadratiques de prévision dépassent celles des fréquences historiques. Sur les 649 propositions, le classement des pertes progresse à 0,562. La fréquence des grands gains du groupe à 50 % atteint 8,64 % alors que le modèle estime 3,25 %. Les [probabilités](calibration.csv) restent trop imprécises pour servir de probabilités individuelles fiables.

## Solidité et décision

- Le [test principal](tests.csv) rééchantillonne 10 000 fois les écarts journaliers par blocs de 20 séances. À frais habituels, **p = 0,109**, au-dessus du seuil unilatéral de 0,05. Les blocs de 10 et 40 donnent 0,117 et 0,099. À frais élevés, le résultat de 0,037 est secondaire. Le [verdict](manifest.json) valide 10 critères sur 11. La règle exigeait les onze.
- En [redistribuant les tailles au hasard](random.csv) à l’intérieur de chaque trimestre, un seul des 99 tirages atteint ou dépasse le capital d’E42 à frais habituels. La [médiane](controls.csv) vaut 367 285 $. Cette comparaison évalue le choix des achats à réduire sur les dates observées. Le test principal porte sur la stabilité de l’avantage journalier face à B29.
- Après lecture des résultats, les [rejeux complémentaires](sensitivity.csv) rétablissent la taille normale pour un seul titre à la fois. Dans les 108 cas, l’avance finale à frais habituels reste supérieure à 33 193 $. En conservant uniquement les 82 réductions de moitié, le capital atteint 429 994 $ contre 382 763 $ pour les seules 105 réductions à 75 %. À frais élevés, les seules réductions de moitié finissent à 307 848 $, derrière les 314 437 $ d’E42 complète. Ces variantes ont été examinées après coup.
- Les mêmes années ont servi à plusieurs recherches. La simulation peut recourir aux cours quotidiens quand le détail en séance est indisponible. Un suivi sur des dates inédites reste nécessaire.

**Piste E43** — Figer la comparaison entre B29, E42 et une variante à deux tailles qui conserve 100 % du montant sauf pour les alertes les plus fortes, à 50 %. Vérifier sur de nouvelles dates si la taille intermédiaire améliore réellement la protection et si les grands gagnants restent préservés.

## Reproduction locale

Les archives locales des expériences précédentes sont nécessaires. Les ordres, courbes quotidiennes, données d’apprentissage et empreintes des entrées sont dans `artifacts/research/us_e42_risque/20261227-v1`. À la racine du projet, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e42_risque
.\.venv\Scripts\python.exe -m scripts.research.us_e42_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e42_sensitivity
.\.venv\Scripts\python.exe -m scripts.research.us_e42_review
.\.venv\Scripts\python.exe -m pytest -o addopts= -q --no-cov --tb=short tests/test_us_e42_risque.py tests/test_us_e41_tailles.py tests/test_us_e40_degradation.py tests/test_us_e39_sensitivity.py tests/test_us_e19_rotation.py tests/test_us_e8_collectif.py tests/test_us_e2_capacity.py tests/test_us_e1_b29.py
```

Aucune activation dans `us_pipeline`, aucun ordre Alpaca et aucune modification des portefeuilles virtuels. E33 et E37 restent séparés.
