# E6 — Complémentarité entre B29 et IV + repli

**Résultat du 22 décembre 2026.** Les listes des deux détecteurs sur 50 dates communes sont entièrement distinctes. Un portefeuille partagé alternant leurs candidats termine devant chacun des deux portefeuilles pris séparément, dans les dix configurations principales de capital et de frais. Son avantage face à IV + repli reste incertain et son drawdown est légèrement supérieur. E6 constitue une piste de validation prospective.

## 1. Référence historique et protocole

Les décisions couvrent les 53 séances NYSE du 21 septembre au 3 décembre 2026, puis les portefeuilles sont suivis jusqu'au 17 décembre pour laisser mûrir les dernières positions. Le détecteur IV + repli s'abstient lors de trois séances. Les cinq stratégies de sélection et les deux comptes virtuels utilisent les 50 dates communes, avec gestion des sorties pendant chaque séance, y compris les abstentions. B29_all teste séparément les 53 dates disponibles pour B29.

### B29 reconstitué

Le batch gelé est model-factory-20261118172104-2f6a31, le précédent lot B29. Le fold Oracle 2026 est du 8 janvier 2026, avec labels d'apprentissage et validation arrivés à maturité au plus tard le 7 janvier 2026. Le bundle directionnel annuel utilise des modèles causaux par titre avec calibration disponible avant 2026. Le modèle Oracle classe la population complète de 1 790 titres avant de retenir les 179 premiers. La règle B29 sélectionne au plus dix LONG, probabilité strictement supérieure à 0,50 et AUC de calibration au moins 0,50.

Les caractéristiques historiques sont recalculées depuis les données locales actuelles, en accès MySQL en lecture seule. La couverture Oracle vaut 1 633 à 1 749 titres par jour, soit 91,23 % à 97,71 % du contrat. Le seuil de 90 % retenu pour cette étude est celui d'une simulation analytique de la population complète. Les scores historiques peuvent intégrer des corrections reçues ultérieurement et utiliser la composition d'univers de l'archive. Les prévisions reconstituées ne sont donc pas des décisions toutes horodatées avant le marché.

Les données archivées permettent 29 dates de rapprochement sur la fenêtre d'inférence, jusqu'au 2 décembre. Les 49 684 probabilités Oracle communes emploient les mêmes empreintes des modèles, écart absolu moyen 0,000679, maximum 0,034356. Les 4 724 probabilités LONG communes disposent également des mêmes empreintes, écart absolu moyen 0,000002, maximum 0,004233. Les écarts proviennent notamment de la reconstruction des entrées. Ce replay est une étude rétrospective distincte des validations prospectives P5.

[Comparaison aux prévisions archivées](comparaison_archives.csv) · [Prédictions B29](../../../artifacts/research/us_e6_complementarity/20261222-v1/b29_pool.parquet)

### IV + repli et moteur d'exécution commun

Les candidats IV + repli proviennent des 35 114 lignes qualifiées de l'étude indépendante E5 avant son filtre de paires. Le score classe les vingt meilleures moyennes de rang IV faible et repli sur cinq séances, sans recalcul utilisant les sorties.

Pour isoler la complémentarité de sélection, tous les paniers emploient le classement original de chaque détecteur puis **les mêmes règles de portefeuille**, à cinq places, plafond fixe de 20 % de valeur par position, parts entières, minima de montant et exclusions de répétition et pertes du moteur Book. Le stop est fixé à 5 % et arrondi au cent. La sortie normale survient à l'ouverture de la onzième séance de présence, soit dix séances après l'entrée. Les frais sont 8 ou 18 pb par côté et les dividendes détachés puis payés sont intégrés. Les réglages de taille P2/P4, le reclassement T3 par espérance et la protection mixte actuelle ne sont pas appliqués dans ce test comparatif. B29 représente ici la sélection directionnelle précédant le pilote.

Les prix sont récupérés via les endpoints historiques Alpaca SIP, 418 988 barres de cinq minutes pour les symboles IV et SPY et 111 557 pour les symboles B29, sur 63 séances. Les grilles régulières complètes définissent leurs propres cours d'ouverture, bas et clôture. Les grilles partielles sont rapprochées des barres journalières brutes SIP, avec repli journalier Business Quant si nécessaire. Une ouverture franchissant le stop est exécutée au prix d'ouverture. La simulation complète des positions évite de traiter les gains moyens de paniers qui se chevauchent comme des rendements de portefeuille.

Le portefeuille fusion alterne les deux listes par ordre initial, en commençant par B29 les jours de parité du calendrier fixée et par IV les autres jours. Il partage cinq places et évite les doublons. Les comptes indépendants 50/50 reçoivent chacun la moitié du capital initial et disposent chacun de cinq places, soit jusqu'à dix positions au total. Ils ne sont pas rééquilibrés entre eux.

[Signaux quotidiens](signaux_communs.csv) · [Code du replay](../../../scripts/research/us_e6_replay.py)

## 2. Capture des mêmes opportunités

| Sur 50 dates communes | B29 | IV + repli |
|---|---:|---:|
| Signaux | 499 | 1 000 |
| Titres distincts | 54 | 318 |
| Signaux communs même date et symbole | 0 | 0 |
| Titres communs sur l'ensemble de la période | 0 | 0 |

Le portefeuille consensus reste entièrement en liquidités, faute de signal commun. L'exclusion des titres communs reproduit les portefeuilles autonomes.

Parmi les 499 candidats B29, 317 disposent également de l'IV et des autres données exigées par le détecteur indépendant. Leur meilleur rang IV + repli est le 40e, leur rang médian le 520e, et seulement huit entrées figurent dans les 100 premières places. Leur IV moyenne atteint 67,17 %, contre 34,39 % pour les titres retenus par IV + repli. La divergence correspond donc aussi à des profils de volatilité distincts.

### Campagnes individuelles à horizon et stop communs

Les résultats ci-dessous évaluent chaque signal indépendamment, hors contrainte de places, sur les mêmes trajectoires de prix, dividendes et frais.

| À 8 pb par côté | B29 | IV + repli |
|---|---:|---:|
| Rendements mesurables | 499 | 1 000 |
| Rendement net moyen | −2,10 % | +0,65 % |
| Taux gagnant | 21,64 % | 53,20 % |
| Stops | 364 (72,95 %) | 277 (27,70 %) |
| Hausses nettes ≥ 15 % | 18 | 5 |

B29 fournit davantage de grandes hausses mais aussi beaucoup plus de stops sur cet échantillon. À 18 pb, les moyennes sont −2,30 % et +0,45 %. Les campagnes se chevauchent. Leur moyenne mesure la qualité des signaux, avec une mesure de portefeuille distincte dans la section suivante.

[B29 au sein de l'univers IV](B29_dans_univers_IV.csv) · [Résultats individuels](signaux_resultats.csv) · [Synthèse](signaux_synthese.csv)

## 3. Replay intégral

| Capital initial de 4 000 USD | Rendement à 8 pb | Rendement à 18 pb | Drawdown intraday à 8/18 pb | Entrées à 8 pb |
|---|---:|---:|---:|---:|
| B29 | −19,51 % | −20,98 % | −25,00 % / −26,01 % | 47 |
| IV + repli | +2,05 % | +0,78 % | −5,42 % / −5,73 % | 32 |
| Fusion, cinq places partagées | **+3,21 %** | **+1,97 %** | −6,34 % / −6,66 % | 33 |
| Deux comptes indépendants 50/50 | −9,26 % | −9,77 % | −11,18 % / −11,92 % | 79 |
| Consensus strict | 0 % | 0 % | 0 % / 0 % | 0 |
| B29 sur 53 dates (sensibilité) | −21,87 % | −23,59 % | −27,52 % / −28,66 % | 51 |

À 8 pb, la valeur finale de la fusion atteint 4 128,49 USD contre 4 081,98 USD pour IV + repli et 3 219,43 USD pour B29. La fusion achète 13 titres issus de B29 et 20 issus d'IV + repli. Le résultat comptable des 13 campagnes B29 est de −139,45 USD et celui des 20 campagnes IV de +267,94 USD, frais et dividendes compris. L'écart global de 46,51 USD face au portefeuille IV s'explique par la trajectoire entière des places et des tailles. Cette attribution ne démontre pas un rendement individuel supérieur des titres B29.

| Capital | IV 8 pb | Fusion 8 pb | IV 18 pb | Fusion 18 pb |
|---|---:|---:|---:|---:|
| 2 000 USD | +0,42 % | +5,19 % | −0,96 % | +3,77 % |
| 4 000 USD | +2,05 % | +3,21 % | +0,78 % | +1,97 % |
| 6 000 USD | +1,98 % | +3,31 % | +0,73 % | +2,06 % |
| 8 000 USD | +1,86 % | +3,35 % | +0,58 % | +2,18 % |
| 10 000 USD | +2,08 % | +3,36 % | +0,66 % | +2,04 % |

La fusion finit devant les deux stratégies autonomes dans les dix configurations. Elle mobilise une exposition moyenne de 79,53 % à 4 000 USD et 8 pb, contre 81,11 % pour IV seul. Son recul intraday maximum reste supérieur à IV de 0,92 point à ce capital. Le compte B29 mobilise 75,81 % et le recul atteint −25,00 %. Les deux comptes indépendants restent déficitaires dans les dix configurations.

Sur les 301 observations titre-séance de la fusion principale à 8 pb, 25 nécessitent un repli journalier et 11 utilisent une grille partielle. Pour B29, 33 sur 287 utilisent le repli journalier, 14 sont partielles. Les 312 observations IV en comportent 11 et 7. Aucune trajectoire n'a de position suspendue faute de valorisation, aucune campagne ouverte subsiste à la fin et aucune opération sur titre non résolue ne touche les positions simulées. Les heures de stop et le drawdown associés aux replis journaliers restent approximatifs.

[80 trajectoires principales](portefeuilles.csv) · [Valorisations](valorisations.csv) · [Ordres](../../../artifacts/research/us_e6_complementarity/20261222-v1/orders.csv)

## 4. Diversification, incertitude et ordre des achats

Les rendements journaliers des deux comptes indépendants présentent une corrélation de 0,228 à 8 pb. Sur 63 séances, leurs rendements ont un signe opposé 28 fois et les deux comptes perdent simultanément lors de 20 séances. La faible corrélation ne suffit donc pas à garantir l'intérêt économique d'une allocation 50/50.

| Mois de valorisation à 8 pb | B29 | IV + repli | Fusion |
|---|---:|---:|---:|
| Septembre partiel | −1,49 % | −3,65 % | −3,14 % |
| Octobre | −3,61 % | +7,55 % | +8,56 % |
| Novembre | −10,12 % | +1,15 % | −0,22 % |
| Décembre au 17 | −5,69 % | −2,64 % | −1,63 % |

Bootstrap stationnaire apparié sur le calendrier des 63 séances, 5 000 tirages, durée moyenne de bloc dix séances et sensibilités cinq et vingt. Test SPA familial et huit comparaisons unilatérales corrigées Holm, pour la fusion et les comptes 50/50 face aux deux témoins et aux deux hypothèses de frais.

| Écart journalier net de la fusion | 8 pb | 18 pb |
|---|---:|---:|
| Face à B29 | +37,92 pb | +38,87 pb |
| Intervalle 95 % | [+8,53 ; +68,15] | [+9,05 ; +69,46] |
| Face à IV | +1,92 pb | +1,98 pb |
| Intervalle 95 % | [−14,62 ; +19,78] | [−14,83 ; +19,90] |

Le test global affiche p=0,0206, mais les comparaisons ciblées fusion contre B29 ont p ajustée 0,0576 et celles fusion contre IV p ajustée 1. Aucun avantage individuel ne franchit le seuil corrigé de 5 % sur la comparaison principale à dix séances de bloc. L'échantillon court, les décisions répétées sur les mêmes symboles et l'historique déjà étudié limitent fortement l'inférence.

### Sensibilité aux priorités

L'alternance de départ constitue une convention de fusion. Une sensibilité définie après le replay principal inverse la parité, puis teste B29 ou IV en premier à chaque séance. Ces trois variantes sont rejouées sur les dix configurations, et non choisies pour modifier le témoin.

| Ordre de priorité à 4 000 USD | Rendement à 8 pb | Drawdown intraday | Rendement à 18 pb |
|---|---:|---:|---:|
| Alternance principale | +3,21 % | −6,34 % | +1,97 % |
| Alternance inverse | +4,71 % | −7,85 % | +3,01 % |
| Toujours B29 en premier | +4,74 % | −10,43 % | +3,49 % |
| Toujours IV en premier | +2,01 % | −5,40 % | +0,83 % |
| IV seul | +2,05 % | −5,42 % | +0,78 % |

Les variantes alternance inverse et B29 d'abord finissent devant IV dans dix cas sur dix. IV d'abord y parvient dans sept. Les variantes donnant davantage de priorité à B29 présentent des drawdowns plus profonds. Le choix du premier détecteur reste sensible aux opportunités occupées et ne justifie pas une optimisation a posteriori.

[Corrélations](correlation.csv) · [Mois](mensuel.csv) · [Incertitude](incertitude.csv) · [30 trajectoires complémentaires](sensibilite_fusion.csv)

## 5. Conclusion

La complémentarité de l'univers de sélection est forte sur ces données. La fusion à cinq places partagées fournit un premier résultat économiquement intéressant, contrairement à l'allocation séparée 50/50. Le rendement supplémentaire contre IV seul est faible et incertain. La stratégie active P2 brut + P4 avec protection mixte n'a pas été directement évaluée par E6, car le protocole compare les deux sélections avec des règles fixes identiques. Une observation prospective avec le modèle actif et une comparaison à portefeuille identique sera nécessaire avant toute décision de déploiement.

Les 24 tests ciblés passent. Les 16 séries de référence à 4 000 USD, soit 1 008 valeurs de clôture, sont rapprochées indépendamment à partir des mouvements, des dividendes, des frais et de la valeur des positions. L'écart maximal est inférieur à un millionième de dollar.

[Rapprochement](rapprochement.csv) · [Manifeste](manifest.json)

## Reproduction locale

Les signaux B29 et prix SIP sont déjà archivés dans le dossier E6. Le replay et son rapport réutilisent ces fichiers. Les scripts d'inférence et d'acquisition historiques sont disponibles pour reproduire des extraits absents avec accès local et fournisseur. Les deux étapes de calcul suivantes n'effectuent aucun appel fournisseur.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e6_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e6_report
.\.venv\Scripts\python.exe -m pytest -q -o addopts="" --no-cov tests/test_us_e6_replay.py tests/test_winner_pilot.py tests/test_winner_pilot_intraday.py tests/test_long_us_experimental.py
```

[Inférence B29](../../../scripts/research/us_e6_inference.py) · [Acquisition IV](../../../scripts/research/us_e6_prices.py) · [Supplément B29](../../../scripts/research/us_e6_prices_b29.py) · [Analyse](../../../scripts/research/us_e6_report.py) · [Tests](../../../tests/test_us_e6_replay.py)
