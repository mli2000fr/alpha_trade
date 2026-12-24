# E7 — La calibration partagée améliore les probabilités et dégrade les achats

**Décision du 23 décembre 2026 — conserver B29 comme référence.** Sur 1 115 séances comparables, le classement partagé perd 0,540 point de rendement moyen face à B29. Il limite les pertes début 2025, puis abandonne une partie du rebond. Aucune des quatre variantes n’atteint les critères du [protocole fixé avant calcul](protocole.md). L’expérience s’arrête à la sélection des titres. Aucun changement de portefeuille, de batch, de modèle servi ou de suivi prospectif.

## Ce que mesure le test

Chaque jour, B29 décide combien de titres retenir parmi les 179 candidats Oracle. Toutes les variantes choisissent exactement ce nombre de titres parmi ceux qui disposent d’un modèle avec AUC de calibration au moins égale à 0,50. Pour les concurrents, le score peut être inférieur à 0,50. Cela permet de comparer les choix même si une calibration comprime les scores. La capacité à rester en liquidités un mauvais jour reste à tester séparément.

Chaque achat théorique commence à l’ouverture suivante. Si le stop de 5 % est touché, le prix retenu est le plus faible du stop et de l’ouverture au premier franchissement. Sinon, vente à l’ouverture J+11. Les gains nets ci-dessous donnent le même poids à chaque journée de sélection. On calcule d’abord la moyenne des titres retenus à cette date. Les campagnes se chevauchent sur dix séances et les montants ne sont pas cumulables. Le taux de réussite et les nombres de stops et grands gains portent sur les signaux individuels. Un même titre peut apparaître plusieurs jours.

## Résultats

| Classement | Frais de 0,08 % par côté | Frais de 0,18 % par côté | Gagnants | Stops | Gains nets ≥ 15 % | Années devant B29 |
|---|---:|---:|---:|---:|---:|---:|
| B29 actuel dans les archives | **+0,462 %** | **+0,261 %** | 36,55 % | 5 191 | 792 | — |
| Fréquence historique de réussite du titre | +0,323 % | +0,123 % | 35,07 % | 5 356 | 778 | 1/5 |
| Score brut du modèle | +0,214 % | +0,013 % | 34,14 % | 5 369 | 688 | 2/5 |
| Calibration commune | +0,214 % | +0,013 % | 34,14 % | 5 369 | 688 | 2/5 |
| **E7 partagée avec ajustements par titre** | **−0,079 %** | **−0,278 %** | **33,53 %** | **5 416** | **650** | **0/5** |

8 951 signaux par classement. E7 partagée conserve seulement 1 598 choix de B29 et modifie au moins un nom sur 1 114 séances. Elle produit 271 gagnants de moins, 225 stops de plus et 142 grandes hausses de moins. Si chaque signal individuel reçoit le même poids, on obtient +0,520 % pour B29 et −0,010 % pour E7 partagée. La conclusion ne change pas.

La calibration commune transforme le score brut dans le même sens pour tous les titres. Sa pente estimée est positive chaque année. Elle donne donc exactement le même classement que le score brut. Les quatre comparaisons prévues ont été conservées dans la correction de Holm. Les tests unilatéraux de supériorité échouent tous, avec des probabilités ajustées égales à 1 pour les blocs de 10, 20 et 40 séances. Ces tests cherchent un avantage des variantes et ne démontrent pas que B29 dominera à l’avenir.

| Année du signal | Séances comparables | B29 | E7 partagée |
|---|---:|---:|---:|
| 2022 | 241 | −0,266 % | −1,068 % |
| 2023 | 228 | +0,869 % | +0,503 % |
| 2024 | 242 | +0,557 % | +0,052 % |
| 2025 | 240 | +0,616 % | +0,429 % |
| 2026 partielle | 164 | +0,598 % | −0,370 % |

## Le cas de début 2025

| Période | B29 | E7 partagée | Gagnants B29 | Gagnants E7 |
|---|---:|---:|---:|---:|
| Janvier | −1,90 % | +0,77 % | 26,8 % | 37,4 % |
| Février | −3,73 % | −3,10 % | 11,7 % | 18,6 % |
| Mars | −1,75 % | −2,52 % | 22,4 % | 20,0 % |
| **Premier trimestre** | **−2,43 %** | **−1,61 %** | **20,5 %** | **25,3 %** |
| Avril | +4,26 % | +1,85 % | 46,1 % | 39,8 % |
| **Deuxième trimestre** | **+2,73 %** | **+2,08 %** | **50,4 %** | **47,2 %** |

Au premier trimestre, E7 ramène les stops de 447 à 419 sur 596 signaux. En février, elle reste en perte avec 148 stops sur 188 signaux. Dès mars, B29 reprend l’avantage. En avril, E7 ne trouve que 26 gains d’au moins 15 % contre 42 pour B29. Les petites différences avec l’[audit initial](../../audit/us_b29_local_20261223/README.md) viennent du poids égal attribué ici à chaque séance. Ces mois étaient connus avant l’expérience. Ils ne permettent pas de définir une règle saisonnière.

## Ce qu’on apprend sur les probabilités

Sur 149 281 observations qualifiées avant filtrage, moyenne sur 1 140 dates, l’erreur quadratique de probabilité (score de Brier, plus petit est meilleur) passe de 0,23671 pour B29 à 0,22434 pour E7 partagée. L’amélioration est présente chaque année. La calibration commune atteint 0,22431, la fréquence historique seule 0,23148 et le brut 0,24611. Une estimation plus prudente aide à prévoir la fréquence moyenne des succès. Pour gagner davantage, il faut aussi distinguer les bonnes occasions parmi les scores de tête et tenir compte du montant des gains et pertes.

La validation chronologique a toujours retenu la plus forte réduction des particularités locales parmi les trois valeurs testées. La relation commune et les écarts par titre sont estimés conjointement sur l’historique disponible. Quand un titre arrive sans historique dans le groupe Oracle, seule la partie commune s’applique. Le résultat concerne cette construction précise. L’apprentissage conjoint des 29 variables sur toutes les actions reste une autre hypothèse.

## Contrôles supplémentaires

- **Données complètes.** Sur 1 082 dates où chaque candidat admissible à l’AUC est mesurable, B29 donne +0,479 % et E7 partagée −0,068 %. La restriction ne renverse pas le classement.
- **Choix au hasard.** Sur ces mêmes dates, 500 séries de tirages de taille identique, stratifiés par rang Oracle et volatilité, donnent en moyenne +0,274 %. Seules 9 sur 500 atteignent ou dépassent B29. Au premier trimestre 2025, 415 sur 500 le font. Cette comparaison porte sur les titres du jour et ne reproduit ni la persistance des noms ni les contraintes de capital.
- **Filtre AUC.** En gardant le nombre quotidien de titres et en retirant seulement le filtre du classement, 38 sélections changent sur 8 951. Le gain passe de +0,462 % à +0,448 %. Ce test laisse intact l’effet du filtre sur le nombre de candidats.
- **Stabilité du sens.** Pour 431 des 813 paires titre-années consécutives éligibles, le score brut classe les gagnants et les perdants dans le même sens d’une année à l’autre (53,0 %). Chaque année peut avoir son propre modèle. Le lien varie et les observations se recouvrent. Aucune inversion automatique n’est justifiée.

## Vérification et reproduction

Les 182 863 scores historiques et 10 492 sélections B29 ont été rapprochés des archives. Après démarrage en 2021, les prévisions portent sur 156 216 lignes du 3 janvier 2022 au 30 septembre 2026. Pour chaque fenêtre annuelle, les résultats utilisables sont échus strictement avant le 1er janvier. Les 149 281 rendements qualifiés ont été recalculés séparément à partir des ouvertures et plus bas journaliers à 8 et 18 pb, avec un écart absolu maximal inférieur à 10⁻¹⁰.

Sur 1 190 dates de prévision, B29 s’abstient 12 fois et 63 dates ont au moins un panier incomplet après sélection. Les 1 115 autres dates forment la comparaison principale. Aucun remplacement à partir des résultats futurs. En 2026, 23 dates positives en nombre de signaux sont exclues pour données manquantes. L’historique a servi à d’autres recherches. Il ne valide pas en conditions prospectives le modèle actuellement en service.

Depuis la racine avec les archives locales, lancer `& .\.venv\Scripts\python.exe -m scripts.research.us_e7_calibration`. Le [calcul](../../../scripts/research/us_e7_calibration.py) vérifie le [protocole et les empreintes des entrées](../../../artifacts/research/us_e7_calibration/20261223-v1/protocol.json) avant l’entraînement. Le [rapport statistique](../../../scripts/research/us_e7_report.py) applique les règles d’admission. Les [tests](../../../tests/test_us_e7_calibration.py) couvrent les frontières temporelles, l’absence de remplacement, les titres inconnus, les paniers aléatoires et les comparaisons multiples.

[Manifeste](manifest.json) · [Résultats détaillés](results.csv) · [Probabilités](brier.csv) · [Entraînements](folds.csv) · [Choix de la pénalité](tuning.csv) · [Tests par blocs](bootstrap.csv) · [Tirages aléatoires](placebo.csv) · [Stabilité](stability.csv) · [Journal par séance](../../../artifacts/research/us_e7_calibration/20261223-v1/daily.csv)
