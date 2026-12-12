# Les trajectoires améliorent-elles la sélection LONG après Oracle ?

Étude du 12 décembre 2026. **Conserver les variables actuelles de B et du reclassement par espérance de gain.** Les trois fenêtres testées réduisent le gain moyen du TOP10 de B. La fenêtre de 30 séances améliore le premier choix du reclassement, qui reste déficitaire. Elle dégrade les trois premiers choix chacune des trois années.

## Comparaison des signaux du modèle par titre

Chaque modèle LONG B utilise déjà 29 variables, dont certaines résument plusieurs semaines de prix et de volatilité. On ajoute soit trois indicateurs observés à J, soit trois descriptions de leur évolution historique. Chaque variante est réentraînée avec ses propres variables. L’Oracle H10 et son classement restent fixes.

| Modèle B | AUC sur les candidats | Signaux TOP10 évalués | Gagnants | Gain net moyen par signal |
|---|---:|---:|---:|---:|
| B actuel reproduit | 0,5108 | 6 509 | 37,62 % | +0,628 % |
| B + trois variables à J | 0,5110 | 6 398 | 37,17 % | +0,393 % |
| B + trajectoires 20 séances | 0,5114 | 6 406 | 36,03 % | +0,338 % |
| B + trajectoires 30 séances | 0,5096 | 6 495 | 36,95 % | +0,507 % |
| B + trajectoires 50 séances | 0,5116 | 6 402 | 36,82 % | +0,486 % |

L’AUC compare les scores des signaux gagnants et perdants sur 98 870 observations avant le TOP10. Elle peut augmenter légèrement alors que les premiers titres rapportent moins. Sur 30 séances, le gain moyen monte de +0,572 % à +0,794 % en 2025, mais baisse de +0,686 % à +0,404 % en 2024 et de +0,625 % à +0,257 % en 2026 partiel.

## Comparaison du reclassement

On fige les candidats retenus par B actuel, puis on change uniquement leur ordre de priorité. Le modèle commun à tous les titres utilise les 29 variables de B et le rang Oracle. Il combine une probabilité de gain et deux estimations de montant conditionnel. Les trois composantes sont réentraînées chaque année. Chaque colonne présente le gain net moyen par signal dans les premiers rangs.

| Ordre de priorité | Premier | Trois premiers | Cinq premiers |
|---|---:|---:|---:|
| B, sans reclassement | +1,124 % | +0,742 % | +0,752 % |
| Reclassement actuel | −0,389 % | +0,454 % | +0,601 % |
| Reclassement + trois variables à J | −0,418 % | +0,356 % | +0,529 % |
| Reclassement + trajectoires 20 séances | −0,192 % | +0,405 % | +0,415 % |
| Reclassement + trajectoires 30 séances | −0,109 % | +0,337 % | +0,479 % |
| Reclassement + trajectoires 50 séances | −0,220 % | +0,397 % | +0,448 % |

Au premier rang, 30 séances font passer le taux gagnant de 31,50 % à 32,11 % sur 654 signaux. Le gain de 0,280 point a un intervalle indicatif à 95 % de −0,115 à +0,686 point. Au TOP3, la dégradation moyenne par séance vaut −0,138 point en 2024, −0,100 en 2025 et −0,130 en 2026. À dix rangs, tous les reclassements conservent les mêmes noms et le même gain moyen à poids égaux.

Ces calculs mesurent la qualité des signaux. Ils autorisent plusieurs hypothèses d’achat successives sur une même action. Ils ne simulent ni les quantités, ni les positions déjà détenues, ni la concurrence pour le capital. Un classement peut avoir un effet différent dans le [portefeuille avec contraintes de capital](us_b_ev_capital_20261212.md). On ne peut déduire ici ni rendement composé, ni drawdown maximal.

## Recherche des variables

Les archives contiennent 173 variables Oracle. Parmi les 154 absentes de B par nom, cinq ont un équivalent dans B. Deux autres ont été écartées du choix des ajouts, `is_filled` et `selector_short_score`. Pour les trajectoires, les 19 variables communes restent intéressantes. Cela donne 166 séries, trois transformations et trois fenêtres, soit 1 494 combinaisons par modèle.

Pour chaque titre, les calculs suivent le calendrier des séances, même quand le titre sort du TOP Oracle. Le modèle reçoit la valeur à J et des résumés, sans empilement de toutes les journées brutes. Les fenêtres incomplètes donnent une valeur manquante. Les calculs à l’entraînement et à la prédiction sont identiques.

- Variation sur h séances, valeur de J moins celle de J−h.
- Changement de pente, variation de la seconde moitié moins variation de la première.
- Écart à la normale, différence entre la valeur à J et la moyenne des h séances antérieures, divisée par leur écart-type. Une dispersion quasi nulle donne zéro.

Les associations ont été examinées sur 2021–2023 en tenant compte du rang Oracle, du score B et, pour le reclassement, du score d’espérance existant. Les rangs sont centrés par date et aussi par titre pour B. La cible de recherche est la réussite nette pour B et le gain net borné entre −15 % et +30 % pour le reclassement. Les gains publiés dans les tableaux sont non bornés. Les variables devaient être disponibles à plus de 95 %, garder le même sens d’association sur les trois années et, pour les trajectoires, sur les trois fenêtres. Les trois meilleures associations en valeur absolue ont été retenues en évitant les doublons fortement corrélés.

| Modèle | Variables à J | Résumés ajoutés, séparément par fenêtre |
|---|---|---|
| B | Distance à la moyenne 250 séances, momentum 60 rapporté à la volatilité, rang du RSI 14 | Variation du rang du momentum 250, écart à la normale de la volatilité 60 et du rang de volatilité 5 |
| Reclassement | Ratio des volumes relatifs à 5 et 20 séances, rang de la position dans le canal 20, écart des momentums 5 et 20 | Écart à la normale du ratio de volumes, de la force relative 20 en régime haussier et de l’écart des momentums 5 et 20 |

Deux signaux méritaient une vérification individuelle. La progression du rang du momentum 250 sur 20 séances est associée à un taux de réussite plus faible. L’écart du ratio de volumes sur 20 séances est associé à un meilleur gain après B. Ces signes persistent en 2024–2026. Pourtant, en ajoutant seulement le premier au modèle B, l’AUC monte à 0,5121 et le gain moyen baisse à +0,542 %. Le second seul ramène le premier choix du reclassement à −0,446 %. Les six essais isolés ont été choisis après examen des résultats et restent exploratoires.

## Contrôles et limites

- Univers de 1 790 titres, TOP Oracle de 179, sur le sous-ensemble disposant de scores B historiques. Les archives couvrent 182 171 couples titre-date de 2021 à 2026. Le test porte sur 103 641 couples en 2024–2026, dont 4 751 sans résultat complet. Les signaux évaluables vont du 2 janvier 2024 au 16 septembre 2026, avec sorties au plus tard le 1er octobre.
- Les modèles sont réajustés avant chaque millésime. Les versions témoins reproduisent les scores B, les AUC de calibration et les espérances archivées à une tolérance de 10⁻¹⁰. Les variables ont été choisies sur les trois premières années. Les années suivantes ont déjà été étudiées dans d’autres expériences.
- TOP10 B, puis score LONG strictement supérieur à 0,50 et AUC historique au moins égale à 0,50, sans repêchage. Entrée à l’ouverture suivante. Stop de 5 % pendant dix séances, au prix d’ouverture si le marché ouvre sous le stop. Sinon sortie à l’ouverture de la onzième séance. Frais de 0,08 % à chaque opération. Aucun TP, trailing, financement ou glissement supplémentaire.
- Deux ruptures d’échelle des prix archivés, NVDA le 10 juin 2024 et TOELY le 13 juillet 2026, traversent 20 fenêtres dont six de la sélection B. On écarte leurs résultats après classement, sans remplacement ni modification des données d’entraînement. Avant exclusion, B obtient +0,572 % contre +0,479 % sur 30 séances. La conclusion ne change pas. Ce contrôle ne garantit pas la qualité de toutes les autres cotations.
- Les intervalles reposent sur 2 000 rééchantillonnages par blocs circulaires de 22 séances, en comparant les moyennes journalières sur dates communes. Ils sont descriptifs, sans correction pour le nombre d’essais. Les tableaux pondèrent chaque signal de façon égale. La dépendance entre opérations qui se chevauchent limite la précision.

## Reproduction et données

[Script de recherche](../../scripts/research/us_b_incremental_features_20261212.py). Depuis la racine, exécuter `python -m scripts.research.us_b_incremental_features_20261212` suivi de chaque étape dans cet ordre sur les archives locales. Les étapes sont `verify`, `assemble`, `screen`, `jobs 4`, `paths`, `trajectory`, `pathjobs 4`, `estimate 2024 2025 2026`, `validate_features`, `measure`, `single 4`, `volumes`, `final`, `checked`, `priority`. Les prédictions sont enregistrées pour la recherche. Aucun modèle de production n’est remplacé.

- [Résultats annuels et cumulés par signal](../../artifacts/research/us_b_incremental_features/20261212-v1/checked/evaluation.csv) et [ordre des candidats par année](../../artifacts/research/us_b_incremental_features/20261212-v1/checked/priority.csv). L’année 0 regroupe les trois années.
- [Intervalles des écarts](../../artifacts/research/us_b_incremental_features/20261212-v1/checked/intervals.csv), [variables isolées](../../artifacts/research/us_b_incremental_features/20261212-v1/exploratory/checked/evaluation.csv) et [fenêtres écartées](../../artifacts/research/us_b_incremental_features/20261212-v1/price-reserves.csv).
- [Variables retenues et associations brutes](../../artifacts/research/us_b_incremental_features/20261212-v1/confirmed.csv), [indicateurs à J](../../artifacts/research/us_b_incremental_features/20261212-v1/day-screen.csv) et [trajectoires examinées](../../artifacts/research/us_b_incremental_features/20261212-v1/trajectories.csv).
