# E3 — Risque de gap et potentiel de forte hausse

**Résultat du 22 décembre 2026.** Les probabilités des deux événements ont un pouvoir discriminant modeste sur les observations B29. Les trois nouvelles estimations de rendement net dégradent cependant le replay de P2 brut + P4 avec protection mixte dans les 30 comparaisons de capital et de frais. Décision de recherche **FAIT_NO_GO** pour le remplacement de l'espérance actuelle.

## 1. Population, cible et chronologie

L'étude couvre les 1 443 séances du 4 janvier 2021 au 1er octobre 2026. L'Oracle fournit 258 297 lignes au rang TOP179. Pour 245 818 d'entre elles, le rendement du label est qualifié. Les matrices de prix reproduisent ces rendements à moins de 1e-10 en valeur absolue. La population B29 classique comprend 10 492 signaux, dont 10 054 qualifiés.

| Résultat au stop ou à l'échéance | Pool Oracle qualifié | B29 qualifié |
|---|---:|---:|
| Premier franchissement du stop par une ouverture sous le seuil | 17 275 | 727 |
| Stop touché sans gap sous le seuil | 136 490 | 5 222 |
| Autre résultat sans stop | 71 769 | 3 250 |
| Gain net d'au moins 15 % | 20 284 | 855 |

La cible de gap est le premier franchissement du stop de 5 % pendant les dix séances suivant l'achat. Sa sévérité mesure la perte nette supplémentaire par rapport à la vente au seuil. Le gap à l'ouverture d'échéance J+11 relève du résultat à échéance. Un label arrive à maturité à J+11 même si le stop survient avant. Les lignes sans rendement qualifié restent dans les prévisions et dans les paniers possibles du replay.

L'année 2021 fournit le premier historique d'apprentissage et sert de période commune de démarrage du replay. Les cinq millésimes de prévision, 2022 à 2026, sont entraînés sur les lignes dont le label est arrivé à maturité strictement avant le 1er janvier de leur année. Les paramètres restent fixes. La période de prévision comprend 202 608 observations qualifiées, dont 9 072 B29. Le test s'arrête au 1er octobre 2026, comme E1 et E2. L'historique a déjà servi à d'autres recherches. Il constitue une validation chronologique rétrospective, sans période prospective vierge.

[Contrat, empreintes et résultats](manifest.json) · [Dates des entraînements](../../../artifacts/research/us_e3_tails/20261222-v2/folds.csv)

## 2. Variables et modèles

| Variante | Information exploitable à J |
|---|---|
| Fréquences historiques | Probabilités, quantiles et espérance calculés sur l'ensemble d'apprentissage arrivé à maturité |
| Prix | Écart ouverture/clôture précédente sur 20 séances, dispersion, risque baissier et fréquence de gaps inférieurs à −2 %, volatilité réalisée, trajectoires 5/20 séances, repli depuis le sommet 20 séances et surprise de volume |
| Prix + scores | Prix, rang Oracle, probabilité et AUC B29, probabilité, gain, perte et espérance du modèle historique |
| Prix + scores + SEC | Variables précédentes et âge des derniers 8-K item 2.02 et dépôts périodiques SEC publiés avant minuit UTC après J |

Le repli relatif est mesuré face à SPY et à la médiane des titres Oracle du jour. Le classement historique par secteur manque de versionnement daté. L'IV indicative dispose d'un historique trop court. Ces deux variables de l'hypothèse initiale sont reportées. Les dépôts SEC renseignent des événements déjà publiés et excluent toute information de date de résultat future. Leur acquisition rétrospective ne prouve pas une réception effective par le système à l'époque.

**Correction de l'archive SEC.** Le fichier initial contient les titres B29 sur la totalité de l'histoire. La version v2 active les variables SEC seulement après ou le jour de la première sélection B29 de chaque titre. Cette correction retire l'indice de sélection future transmis par la disponibilité du fichier. La version v1 est conservée à titre d'audit dans les artefacts et ses résultats sont écartés. Dans v2, les données de dernier 8-K 2.02 existent pour 29,71 % des lignes Oracle et 82,05 % des lignes B29, sur l'ensemble de la période. Une absence reste manquante. Les prix couvrent au moins 99,9 % des lignes pour chaque variable retenue.

LightGBM avec profondeur 3 et 100 arbres, paramètres fixes. Un classifieur à quatre classes estime des probabilités dont la somme vaut 1. Des régressions conditionnelles estiment la sévérité moyenne du gap, ses quantiles 50/90 %, la moyenne des autres rendements et la moyenne des fortes hausses. L'espérance reconstruite est

```text
E = P(gap) × (rendement_stop - sévérité_moyenne)
  + P(stop_sans_gap) × rendement_stop
  + P(autre) × moyenne_autre
  + P(grande_hausse) × moyenne_grande_hausse
```

Le rendement du stop vaut 0,95 × (1 − 0,0008)/(1 + 0,0008) − 1. Ainsi la perte de gap est intégrée une seule fois dans le rendement. Les 18 pb sont testés dans les exécutions du portefeuille avec les mêmes prévisions de rendement net à 8 pb que le modèle de référence.

[Couverture par année](couverture.csv) · [Prévisions individuelles](../../../artifacts/research/us_e3_tails/20261222-v2/predictions.parquet)

## 3. Qualité prédictive sur les 9 072 candidats B29

Les scores de Brier plus faibles sont meilleurs. L'AUC mesure la discrimination entre les événements et les autres lignes. Les pertes quantiles sont exprimées en pb de rendement et évaluées sur les 642 gaps effectivement observés. Toutes les lignes qualifiées contribuent aux Brier.

| Modèle | Brier gap | Brier hausse ≥15 % | AUC gap | AUC hausse | Perte q50 | Perte q90 |
|---|---:|---:|---:|---:|---:|---:|
| Fréquences historiques | 0,065784 | 0,081312 | 0,493 | 0,479 | 139,16 | 153,45 |
| Prix | 0,065317 | 0,080827 | 0,577 | 0,571 | 138,82 | 156,04 |
| Prix + scores | 0,065467 | 0,081147 | 0,562 | 0,548 | 138,65 | 151,57 |
| Prix + scores + SEC | 0,065164 | 0,080602 | 0,589 | 0,602 | 135,92 | 143,31 |

Les prix et événements apportent une discrimination modeste. Dans le dernier modèle, le décile de probabilité de gap le plus faible présente 4,63 % d'événements, contre 14,21 % au plus élevé. Pour les hausses, les fréquences observées passent de 4,74 % à 15,42 %. Le modèle le plus complet sous-estime cependant les deux événements en moyenne.

| Calibration de la variante SEC | Observé | Prévu |
|---|---:|---:|
| Probabilité de gap | 7,08 % | 6,57 % |
| Probabilité de hausse ≥15 % | 8,92 % | 7,31 % |
| Coût de gap moyen par signal, incluant les signaux sans gap | 22,58 pb | 17,52 pb |
| Couverture conditionnelle du quantile 90 % de sévérité | 90 % attendus | 85,05 % |

En 2026 partiel, 12,10 % des candidats qualifiés réalisent au moins 15 % net, contre 7,92 % prévus par SEC. Les tableaux de calibration annuels permettent de localiser ces écarts. Sur le pool complet, le modèle prix offre le meilleur Brier gap (0,066497) et les événements le meilleur Brier grande hausse (0,07522) parmi les modèles ajustés, avec des écarts faibles.

Sur les 9 041 candidats B29 qualifiés avec une espérance historique disponible, l'erreur quadratique moyenne exprimée par sa racine vaut 952,06 pb pour l'espérance actuelle, 952,62 pour les prix, 954,63 pour prix + scores et 954,48 pour prix + scores + SEC. Les fréquences historiques atteignent 951,46 pb. La discrimination des événements ne se traduit donc pas en une meilleure estimation du rendement net conditionnel.

[Scores complets par population](scores.csv) · [Calibration annuelle](calibration_annuelle.csv) · [Déciles](calibration_deciles.csv)

## 4. Replay intégral du portefeuille

Le pilote de 100 000 USD remplace seulement l'espérance employée dans T3 par la nouvelle estimation. Les classements P2, tailles P1-A ajustées par P2, règle P4, cinq places, plafonds, exclusions et protection mixte du suiveur sont conservés. Les frontières annuelles dépourvues d'espérance gardent leur comportement original. Les trois variantes reçoivent exactement les candidats B29 historiques, y compris les résultats non qualifiés a posteriori. Les comptes suiveurs de 2 000 à 10 000 USD achètent des actions entières. Le replay utilise les barres cinq minutes archivées, avec les replis journaliers habituels et les dividendes, stops et coûts par exécution.

| Capital initial 4 000 USD | Rendement à 8 pb | Rendement à 18 pb | Recul maximal intraday à 8/18 pb | Grandes hausses réalisées depuis 2022 à 8/18 pb |
|---|---:|---:|---:|---:|
| Référence | +279,02 % | +170,08 % | −22,61 % / −25,54 % | 95 / 94 |
| Prix | +116,25 % | +60,31 % | −28,46 % / −30,07 % | 90 / 89 |
| Prix + scores | +119,74 % | +56,31 % | −31,28 % / −33,15 % | 88 / 86 |
| Prix + scores + SEC | +102,38 % | +58,73 % | −32,80 % / −32,70 % | 83 / 82 |

Les rendements cumulés comprennent le démarrage commun en 2021. Sur la seule période de test après ce démarrage à 8 pb, les rendements respectifs sont +292,81 %, +124,12 %, +127,73 % et +109,74 %. Les trois variantes sont en recul dans chacune des dix configurations de capital et de frais. Les écarts journaliers moyens sur cette période sont les suivants.

| Différence de rendement quotidien contre le témoin | 8 pb | 18 pb |
|---|---:|---:|
| Prix | −4,68 pb | −4,36 pb |
| Prix + scores | −4,62 pb | −4,63 pb |
| Prix + scores + SEC | −5,34 pb | −4,53 pb |

Sur les 858 achats du témoin à 8 pb depuis 2022, 828 ont un label qualifié. Ils incluent 44 gaps au stop et 94 grandes hausses. La variante SEC achète 880 titres dont 849 qualifiés, 59 gaps et 83 grandes hausses. Elle conserve 37 grandes hausses du témoin à la même date et sur le même symbole, en perd 57 et en ajoute 46. Ces chiffres sont fondés sur le label journalier standard, distinct du rendement effectivement simulé avec la protection mixte.

Les intervalles exploratoires à 95 % des six écarts quotidiens incluent zéro avec le bootstrap stationnaire apparié de 5 000 tirages et blocs moyens de 20 séances. Contrôles à 10 et 40 séances. Le test global SPA unilatéral donne p=1, les six tests ajustés Holm donnent p=1. Les statistiques de gain sont toutes négatives, ce qui exclut toute preuve d'avantage dans ce test. Les observations sont dépendantes et l'historique déjà exploré.

Le moteur témoin reproduit les dix trajectoires E1 à moins d'un millionième de dollar par séance. Les huit portefeuilles principaux, capital 4 000 USD, sont indépendamment rapprochés à partir des ordres et des valorisations. Les 11 544 valeurs de clôture concordent à moins d'un millionième de dollar. Les 45 tests ciblés passent, dont trois nouveaux tests sur les labels, les publications et les quantiles.

[40 trajectoires](portefeuilles.csv) · [Performances annuelles](portefeuilles_annuels.csv) · [Capture des grandes hausses](capture.csv) · [Incertitude](incertitude.csv) · [Rapprochement comptable](rapprochement.csv)

## 5. Conclusion

Le modèle de risque de gap fournit une information probabiliste exploratoire, mais il sous-estime le coût moyen des franchissements et les fortes hausses, notamment en 2026. Les trois règles d'espérance décomposée dégradent les rendements, les drawdowns et la capture des grandes hausses à 4 000 USD. Le classement actuel reste le témoin de référence. L'expérience E3 est archivée comme non retenue pour le portefeuille.

### Reproduction

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e3_tails
.\.venv\Scripts\python.exe -m scripts.research.us_e3_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e3_report
.\.venv\Scripts\python.exe -m pytest -q -o addopts="" --no-cov tests/test_us_e3_tails.py
```

Les archives E1 et les fichiers historiques de prix doivent être présents. La version retenue est 20261222-v2. Les données, les protocoles et les scripts sont locaux.

[Estimation](../../../scripts/research/us_e3_tails.py) · [Replay](../../../scripts/research/us_e3_portfolio.py) · [Analyse](../../../scripts/research/us_e3_report.py) · [Tests](../../../tests/test_us_e3_tails.py)

