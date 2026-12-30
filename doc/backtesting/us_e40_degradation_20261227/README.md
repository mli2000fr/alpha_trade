# E40 — Une baisse du score LONG justifie-t-elle d’écarter un achat ?

**27 décembre 2026 · Décision de recherche — conserver B29.** Les quatre filtres principaux réduisent le capital final et aggravent le recul maximal aux deux tarifs. Sur dix variations, la perte de fin 2024 à début 2025 diminue de 0,88 point à positions de départ identiques. Cet avantage dépend de deux dates. Aucun changement dans `us_pipeline`, les comptes Alpaca ou les portefeuilles virtuels.

![Comparaison des capitaux et de la baisse de fin 2024 à début 2025](e40.png)

## Ce que mesure le filtre

Sur chaque titre déjà retenu par B29, on observe le score LONG du modèle en vigueur au soir de la décision. Si ce score est encore supérieur à 50 % mais a perdu au moins **5 points** et baissé sur au moins **60 % des variations quotidiennes**, on refuse le nouvel achat. On calcule le recul entre la première et la dernière clôture. Les variations nulles ne comptent pas parmi les baisses. Trois variations demandent quatre clôtures et au moins deux baisses. Les quatre vitesses minimales sont respectivement de 1,67, 1, 0,5 et 0,25 point par séance en moyenne.

Exemple du 11 février 2025. En dix variations, le score de ROAD est passé de 79,79 % à 72,21 %, avec six baisses. Le pilote parti des positions communes refuse ROAD et achète TCOM le 12 février. On ne connaît pas encore le rendement futur au moment de ce choix.

Sur les 1 190 dates de décision du 3 janvier 2022 au 30 septembre 2026, les 9 472 scores de sélection ont été reproduits exactement, sur 532 combinaisons de symbole, d’identité et de version. Les jours intermédiaires, même hors Oracle, sont reconstruits avec les variables E9 et les poids historiques de cette même version. On ne traverse aucune limite d’année, d’identité ou de calibration. En cas de trou dans la série, on garde B29. Les quatre règles couvrent respectivement 9 368, 9 294, 9 096 et 8 701 sélections. Voir le [protocole](protocole.md) et les [décisions avec l’historique des scores](choices.csv).

## Portefeuilles autonomes

Comptes initialisés à 100 000 $ en 2021, avec une phase commune jusqu’au 3 janvier 2022. Ils valent alors 93 717 $ à frais usuels et 89 112 $ à frais élevés. Les frais sont appliqués à chaque achat et vente. Les dernières opérations simulées datent du 1er octobre 2026. La référence B29 est vérifiée à chaque clôture à 0,000001 $ près aux deux tarifs.

| Variations | Refus | Dates changeant directement les achats | Capital à 0,08 % | Capital à 0,18 % | Recul maximal en séance à 0,08 % | Grands gagnants B29 conservés |
|---|---:|---:|---:|---:|---:|---:|
| B29 | 0 | 0 | 380 035 $ | 270 525 $ | −23,34 % | 95/95 |
| 3 | 552 | 44 | 370 583 $ | 267 096 $ | −26,32 % | 66/95 |
| 5 | 556 | 36 | 251 355 $ | 176 894 $ | −27,20 % | 68/95 |
| 10 | 264 | 30 | 338 154 $ | 236 496 $ | −25,69 % | 60/95 |
| 20 | 69 | 13 | 334 260 $ | 230 301 $ | −27,15 % | 70/95 |

Le pilote P2/P4 classe les titres avant le refus. Si une place se libère, il peut prendre le suivant de la liste B29. Les ventes et les stops restent inchangés. Le moteur tient compte des quantités entières, dividendes, intérêts et, si nécessaire, des données journalières en l’absence de données intrajournalières. Une date compte comme intervention directe si la liste des titres achetés change à positions, historique et liquidités identiques ce matin-là. Les choix suivants évoluent librement.

Une intervention peut donc avoir de nombreux effets ultérieurs. Sur dix variations, seulement 30 dates changent directement les achats. Pourtant, sur 877 achats, 564 ont le même titre et la même date d’entrée que B29. Parmi les 86 gains d’au moins 15 %, seuls 60 correspondent aux 95 grands gagnants initiaux. Voir les [résultats des comptes](portfolios.csv), les [achats par date de refus](direct.csv), le [recoupement des positions](overlap.csv) et les [années](annual.csv).

## Baisse du 27 novembre 2024 au 4 avril 2025

Deux calculs isolent l’effet des positions déjà présentes. Pour le second, on repart de la clôture du 27 novembre avec les comptes, le pilote et l’historique exacts de B29. Les pertes sont mesurées entre ces deux dates à 0,08 % par côté.

| Variations | Compte autonome | Départ identique à B29 | Interventions à départ identique |
|---|---:|---:|---:|
| B29 | −20,43 % | −20,43 % | 0 |
| 3 | −22,73 % | −20,76 % | 6 |
| 5 | −21,21 % | −22,48 % | 3 |
| 10 | −18,79 % | −19,55 % | 3 |
| 20 | −20,25 % | −20,27 % | 1 |

Sur dix variations, les [trois décisions](winter.csv) ont remplacé AMR par CLS, ROAD par TCOM puis NTRA par BOOT. En annulant seulement les refus du 11 février 2025, la perte passe à 21,19 %. En annulant uniquement celui du 27 mars, elle passe à 21,00 %. Ces simulations incluent toutes les décisions suivantes. En janvier, neuf sélections sont refusées sur dix variations, sans changer directement les achats. Sur vingt variations, il n’y a aucun refus en janvier. Les nouvelles versions ont peu d’historique disponible en début d’année.

## Que vaut la trajectoire à score final proche ?

Sur 1 163 journées avec les résultats complets des 9 322 sélections à J+11, les titres écartés sur vingt variations perdent 1,30 % en moyenne. C’est la seule règle principale qui améliore légèrement le rendement moyen des paniers en laissant les places refusées en liquidités, de 0,522 % à 0,531 %. Ces paniers se chevauchent et ne simulent ni contraintes de places ni remplacements.

Pour isoler l’information ajoutée par la trajectoire, on associe chaque refus à un titre accepté et couvert du même jour, au score final le plus proche à deux points près. La comparaison est faite avant d’examiner les rendements. Un témoin peut servir plusieurs fois. Les moyennes suivantes donnent le même poids à chaque paire.

| Variations | Paires | Refusés | Témoins acceptés |
|---|---:|---:|---:|
| 3 | 442 | +1,16 % | +0,51 % |
| 5 | 456 | +0,70 % | +1,02 % |
| 10 | 221 | +0,34 % | +0,45 % |
| 20 | 62 | −1,05 % | −1,43 % |

Sur vingt variations, les témoins ont perdu davantage. L’échantillon est petit et l’appariement ne contrôle ni le secteur ni les autres caractéristiques. À trois variations, le filtre écarte des titres qui ont ensuite mieux réussi que les témoins. Voir les [paniers complets](baskets.csv) et les [paires](pairs.csv).

## Robustesse et limites

- **Tests principaux.** L’écart moyen de rendement quotidien est négatif dans les quatre cas. Aucun [test apparié](tests.csv) ne passe après correction de Holm à 5 % sur 10 000 tirages par blocs de 20 séances. Même conclusion à 10 et 40 séances. Aucune règle principale n’ayant dépassé B29 en capital, le contrôle conditionnel par permutation du protocole ne se déclenche pas.
- **Une seule séance.** Un recul de 5 points sur une journée termine à 363 155 $ et limite la baisse à 18,97 % à départ identique. Allonger la fenêtre ne produit pas d’amélioration régulière.
- **Seuils alternatifs.** Sur dix variations, les seuils de 3, 5 et 7 points donnent 392 995 $, 338 154 $ et 287 992 $. Seul le seuil exploratoire de 3 points dépasse B29. Son recul maximal atteint 25,58 % contre 23,34 %. Il conserve 68 grands gagnants initiaux sur 95. Sur 34 retraits individuels d’une date, 7 font retomber le compte sous B29. Sans les refus du 13 mars 2024, le compte termine à 335 456 $. Sur 99 tirages aléatoires de refus aux mêmes dates, 7 égalent ou dépassent son résultat à frais usuels. Ce contrôle a été choisi après lecture des résultats.
- **Historique commun.** Limiter la règle courte à trois variations aux titres disposant de vingt variations ramène la baisse à 14,80 % à départ identique. Retirer les refus du seul 16 décembre 2024 fait passer la perte à 21,54 %. Le compte autonome finit à 354 416 $. Voir les [contrôles supplémentaires](diagnostic.md) et leurs [résultats détaillés](controls.csv).
- **Portée.** Les périodes étudiées ont déjà servi aux expériences précédentes. Les résultats décrivent ces simulations historiques et ne constituent pas une validation sur des données nouvelles.

## Reproduction

La branche courante utilise les [archives de choix E39](../us_e39_consensus_20261226/choices.csv), les données locales E9, E15 et B29 et le moteur de simulation déjà présent. Les scripts lisent les modèles d’origine et ne les réentraînent pas. Depuis la racine du projet, les commandes PowerShell suivantes reconstruisent l’étude.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e40_degradation
.\.venv\Scripts\python.exe -m scripts.research.us_e40_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e40_controls
.\.venv\Scripts\python.exe -m scripts.research.us_e40_chart
.\.venv\Scripts\python.exe -m scripts.research.us_e40_review
.\.venv\Scripts\python.exe -m pytest -o addopts= -q --no-cov --tb=short tests/test_us_e40_degradation.py tests/test_us_e39_sensitivity.py tests/test_us_e19_rotation.py tests/test_us_e8_collectif.py tests/test_us_e2_capacity.py tests/test_us_e1_b29.py
```

Le [manifeste](manifest.json) consigne les critères et les empreintes des fichiers. Les courbes quotidiennes et les ordres simulés restent dans `artifacts/research/us_e40_degradation/20261227-v1`. Les identifiants d3, d5, d10 et d20 désignent les règles principales. Les préfixes low et high indiquent les seuils de 3 et 7 points, simple enlève la fréquence minimale et common exige vingt variations disponibles.
