# E2 · Que coûte une place occupée dans le portefeuille B29 ?

**Décision du 22 décembre 2026 — conserver la règle actuelle.** À portefeuille plein, vendre la position la plus proche de son échéance pour prendre le meilleur nouveau candidat réduit la valeur à dix séances de **12,65 points de base** en moyenne avec 8 pb par côté et de **12,14 pb** avec 18 pb. L’écart est négatif dans les dix configurations testées. L’incertitude reste importante. Aucun avantage reproductible ne permet d’ouvrir l’étape d’apprentissage prévue dans l’[audit](../../audit/us_pipeline_recherche_20261222/README.md).

## Mesure et décision

Le témoin reprend P2 brut + P4 avec protection mixte, sans E1. Deux copies identiques du pilote et du compte sont suivies pendant dix séances. L’une poursuit la stratégie actuelle. L’autre remplace une seule position à la première ouverture puis reprend la même stratégie, avec ses propres liquidités et positions. La valeur de départ est celle du compte à cette ouverture. Un point de base (pb) vaut 0,01 % de cette valeur. Le signe positif favorise le remplacement.

| Compte initial de 4 000 USD | 8 pb par côté | 18 pb par côté |
|---|---:|---:|
| Remplacements réalisables | 563 | 562 |
| Cas favorables au remplacement | 258 (45,83 %) | 255 (45,37 %) |
| Écart net moyen à dix séances | −12,65 pb | −12,14 pb |
| Intervalle descriptif à 95 % | [−41,05 à +14,71] | [−40,31 à +15,77] |
| Médiane | −13,21 pb | −13,29 pb |
| 5e et 95e centiles | −391,29 à +337,07 pb | −374,90 à +331,66 pb |
| Écart moyen des rendements journaliers dans les fenêtres | −1,21 pb | −1,15 pb |
| Frais supplémentaires moyens sur dix séances | 1,15 pb | 2,54 pb |
| Écart à la dixième clôture, avant la dernière nuit | −12,94 pb | −11,80 pb |

Le premier écart de −12,65 pb représente environ **−5,06 USD pour 4 000 USD** de valeur au moment du choix. Le compte évolue au fil du temps. Les 563 décisions portent sur 238 positions d’origine distinctes et des fenêtres souvent superposées. **Il serait incorrect d’additionner les écarts ou de les annualiser.** Le seuil d’entrée dans l’étape suivante exigeait au moins 50 décisions et un avantage positif reproductible aux deux tarifs. Seule la condition d’effectif est remplie. Aucun modèle de rotation, portefeuille continu avec remplacement ou placebo de fréquence n’a donc été lancé.

[Décisions et alternatives détaillées](decisions.csv) · [Dix scénarios de capital et de frais](capitaux.csv) · [Sélection des dates](selection.csv) · [Incertitude](incertitude.csv)

## Où la différence apparaît-elle ?

| Ouvertures après le remplacement | 1 | 2 | 3 | 5 | 7 | 10 |
|---|---:|---:|---:|---:|---:|---:|
| Écart moyen à 8 pb, en pb | −8,98 | −8,11 | −10,51 | −14,18 | −14,18 | −12,65 |
| Écart moyen à 18 pb, en pb | −11,26 | −9,53 | −11,27 | −13,58 | −13,62 | −12,14 |

- **Effet du premier échange.** À 8 pb, l’écart de résultat net de la position cédée par rapport à sa sortie normale, augmenté du résultat du nouvel achat, représente −7,32 pb. Le reste du portefeuille explique −5,33 pb. Dans 521 des 563 cas, les achats ultérieurs divergent au moins une fois. Dans 60 cas, la protection mixte change d’état différemment entre les deux trajectoires. Cette décomposition comptable inclut déjà les frais.
- **Frais.** Même en rajoutant mécaniquement le supplément de frais sur les mêmes transactions, l’écart demeure de −11,49 pb. Le barème variable de l’étude P5 appliqué aux ordres de la simulation à 8 pb donne −12,66 pb. Ce dernier contrôle maintient les volumes et les décisions réalisés. Les simulations à 8 et 18 pb recalculent réellement les quantités, les exclusions et la protection.
- **Grandes hausses.** Sur les 563 cas, 112 positions d’origine terminent à au moins +15 % net si on les conserve. La vente anticipée en laisse 62 au-dessus du seuil, en fait passer 50 en dessous et sécurise 16 autres gains qui seraient repassés sous le seuil. Parmi les remplaçants, 31 atteignent +15 % et 359 sortent sur stop. Le rendement des positions d’origine est mesuré depuis leur achat initial. Il inclut la partie acquise avant la décision. Les nombres sont des occurrences dans les essais, plusieurs peuvent concerner une même position.
- **Délai restant.** Dans 184 cas à 8 pb, la prochaine ouverture aurait naturellement rendu une place. La libérer une séance plus tôt coûte en moyenne 20,92 pb. Avec deux séances restantes, la moyenne atteint +1,60 pb sur 131 cas, mais la médiane vaut −13,28 pb. Ces découpages exploratoires ne justifient pas de sélectionner un délai après examen.

[Trajectoire complète](trajectoire.csv) · [Campagnes et stops](campagnes.csv) · [Durée résiduelle](duree.csv) · [Journal des opérations simulées](../../../artifacts/research/us_e2_capacity/20261222-v1/orders.csv)

## Stabilité des résultats

| Année de la décision | Cas à 8 pb | Écart à 8 pb | Écart à 18 pb |
|---|---:|---:|---:|
| 2021 | 48 | +1,62 pb | −4,31 pb |
| 2022 | 106 | −25,49 pb | −30,82 pb |
| 2023 | 66 | −42,50 pb | −38,97 pb |
| 2024 | 140 | −25,50 pb | −25,60 pb |
| 2025 | 122 | +7,06 pb | +6,55 pb |
| 2026 partiel | 81 | +12,56 pb | +25,10 pb |

Les moyennes 2025 et 2026 sont positives. En 2026, la médiane reste négative aux deux tarifs. À 18 pb, une entrée de moins est réalisable en 2026. La comparaison sur les 562 dates communes donne −11,71 pb à 8 pb et −12,14 pb à 18 pb.

| Vérification | Cas à 8 pb | Écart à 8 pb | Écart à 18 pb |
|---|---:|---:|---:|
| Première possibilité par position d’origine | 238 | −21,14 pb | −20,49 pb |
| Première fenêtre disponible puis dix séances sans nouvelle intervention | 115 | −23,51 pb | −23,59 pb |
| Une seule position la plus ancienne | 353 | −24,32 pb | −21,32 pb |
| Aucun repli journalier des deux côtés pendant les dix séances | 41 | −75,09 pb | −68,08 pb |

Le dernier sous-ensemble est petit et dépend de la disponibilité des barres. Les conclusions portent sur une histoire déjà utilisée pour de multiples recherches. Les 5 465 paires de simulations réparties sur cinq capitaux et deux tarifs réutilisent les mêmes marchés.

[Années](annees.csv) · [Sensibilités](sensibilite.csv)

## Construction et vérifications

1. **Univers.** 1 443 séances du 4 janvier 2021 au 1er octobre 2026. Les opportunités proviennent des archives B annuelles. Classement à J, ordre stable T3 et P2, tailles P1-A ajustées par P2 et P4. Pilote de 100 000 USD à 8 pb, cinq places plafonnées à 20 %. Chaque compte suiveur détient des actions entières, avec son propre historique de protection. Les soldes du témoin continu correspondent à ceux de la [reproduction E1](../us_e1_b29_20261222/README.md) aux dix configurations.
2. **Sélection.** Le pilote dispose déjà de place lors de 561 séances. Dans 271 autres cas, une échéance ou un franchissement du stop à l’ouverture libère une place. Restent 611 séances à cinq positions, dont 40 sans nouveau candidat admissible. Sur les 571 propositions restantes, le compte de référence dispose déjà de place trois fois et quatre dates manquent de recul. L’achat est impossible une fois à 8 pb et deux fois à 18 pb. Ces cas sont identifiés séparément et aucune vente isolée n’est comptée. La sélection conserve l’ordre d’entrée du pilote en cas d’ancienneté identique et choisit le premier nouveau candidat admissible selon le classement figé. La position cédée doit être celle du même jour d’entrée dans les deux livres.
3. **Chronologie.** Décision d’éligibilité avec les seules informations précédant l’ouverture et les cours d’ouverture, sans utiliser les plus bas futurs. La copie déclenche une sortie volontaire à l’ouverture par le mécanisme de vente à échéance du moteur. Elle porte le motif E2_SWITCH et compte comme une sortie hors stop. Les dividendes détachés, les frais, le stop à 5 % avec gaps, les suspensions après pertes, les allègements et rachats mixtes restent gérés par le moteur. Le dernier point se situe à l’ouverture dix séances après l’achat, après les sorties automatiques et avant tout nouvel achat. Les positions restantes sont valorisées sans liquidation forcée. Chaque copie repart du témoin continu à la date étudiée.
4. **Risque local.** À 8 pb, recul maximal moyen sur les clôtures de chaque fenêtre de −3,79 % en conservant et −3,84 % en remplaçant. En séance, −4,96 % et −5,01 %. Exposition moyenne de 72,27 % et 72,19 %. Volume négocié moyen de 2,24 et 2,39 fois la valeur de départ. Sur 29 976 observations titre-séance du témoin, 4 509 utilisent le repli journalier. Pour les remplacements, 4 619 sur 30 103. Les horaires de stop et le risque intrajournalier restent approximatifs. Ces baisses sont locales aux fenêtres, sans mesure du recul d’une éventuelle stratégie continue.
5. **Inférence.** Rééchantillonnage stationnaire apparié du calendrier, 5 000 tirages de blocs de longueur moyenne 20 séances, sensibilités à 10 et 40, graine 20261222. Les dates sans échange ne contribuent pas à la moyenne et conservent leur place dans le calendrier. Les intervalles à 95 % incluent zéro. Test global SPA sur deux hypothèses de frais, statistiques de gain négatives, maximum tronqué à zéro, p globale 1. Tests unilatéraux ajustés par Holm à 1. Ces tests ne corrigent pas les travaux antérieurs et ne démontrent pas une perte systématique.
6. **Contrôles.** Les dix clôtures de chaque branche de conservation ont été rapprochées du témoin continu. À 4 000 USD, un second calcul reconstitue 24 750 valorisations depuis les quantités, les cours d’ouverture, les mouvements, les frais et les créances de dividendes. Écart maximal inférieur à 0,000001 USD. Les essais utilisent exclusivement les archives locales. Aucun ordre transmis, aucun changement de P5, du batch ou d’EODHD.

[Risque et couverture](risque.csv) · [Rapprochement](rapprochement.csv) · [Protocole et empreintes](manifest.json)

## Reproduction locale

Les fichiers de marché vérifiés et les références du replay E1 doivent être présents. La première commande scelle le protocole et rejoue les copies. La deuxième reconstruit les tableaux et contrôle les journaux.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e2_capacity
.\.venv\Scripts\python.exe -m scripts.research.us_e2_report
.\.venv\Scripts\python.exe -m pytest -q -o addopts="" --no-cov tests/test_us_e2_capacity.py tests/test_us_e1_b29.py tests/test_winner_pilot.py tests/test_winner_pilot_intraday.py tests/test_q051_virtual_p2.py tests/test_q051_mixed_paper.py
~~~

[Simulation](../../../scripts/research/us_e2_capacity.py) · [Analyse](../../../scripts/research/us_e2_report.py) · [Tests](../../../tests/test_us_e2_capacity.py)
