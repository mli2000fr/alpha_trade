# E11 — Peut-on repérer assez tôt une dégradation des LONG ?

**Décision du 23 décembre 2026 · Ne pas activer E11.** À 0,08 % de frais par côté, le portefeuille termine à 14 100,09 USD, soit 1 060,87 USD sous B29. Le recul maximal s’améliore de moins de 0,10 point. À 0,18 %, il s’améliore de 1,51 point et les capitaux finaux sont presque identiques. Les critères du [protocole initial](protocole.md) ne sont pas atteints.

## Le cas de début 2025

Sur l’épisode du 22 janvier au 7 mars, la première alerte tombe le 5 février contre le 6 février pour E10. E11 reste en alerte seulement 6 séances sur 32, contre 21 pour E10. Au deuxième trimestre, E11 limite les achats pendant le rebond. Sur les 38 jours d’alerte, 24 paniers auraient fini en gain.

| Simulation à 0,08 % | T1 2025 | T2 2025 | Semestre | Jours d’alerte T1 puis T2 | Achats sous alerte T1 puis T2 |
|---|---:|---:|---:|---:|---:|
| B29 | −9,72 % | +24,64 % | +12,52 % | 0 et 0 | 0 et 0 |
| B29 avec E10 | −8,75 % | +24,54 % | +13,65 % | 36 et 0 | 29 et 0 |
| B29 avec E11 | −9,48 % | +21,83 % | +10,28 % | 13 et 38 | 7 et 23 |

Les trimestres comptent 60 puis 62 dates de signal. Les deux détecteurs ont 51 puis 47 ouvertures de positions au tarif de 0,08 %. Une alerte à la clôture réduit la cible des nouveaux achats à la séance suivante. Certaines dates ne donnent aucun achat. Les rendements du semestre sont composés.

![Performance simulée et alertes de janvier à juin 2025](semestre.png)

## Ce que le modèle apprend

Chaque soir, E11 suit des groupes d’actions d’âges différents, sélectionnés par B29. Il observe l’ouverture et le premier rendement, les stops et les gains après deux séances, la persistance des pertes et les rebonds après trois séances, la comparaison à Oracle et SPY à cinq séances, puis le résultat à dix séances. Les positions stoppées restent comptées. Le modèle principal combine ces observations aux sept mesures d’E10 sur des résultats définitifs.

La question est de savoir si les **cinq prochains paniers** entrant à partir de demain perdront de l’argent en moyenne. On attend l’ouverture J+15 pour utiliser la réponse en apprentissage. Au moins trois paniers complets sont nécessaires. Pour chaque année, le modèle et ses seuils sont figés avant la première séance. Pour 2025, la dernière date d’apprentissage est le 9 décembre 2024, avec des résultats connus le 31 décembre. Les cinq entraînements utilisent 237, 488, 728, 980 puis 1 230 dates. Voir les [paramètres et échéances](fits.json).

Sur 1 190 dates de décision du 3 janvier 2022 au 30 septembre 2026, 1 161 fenêtres sont mesurables. Le risque de perte passe de **50,1 % sans alerte à 55,0 % avec alerte** (336/670 et 270/491). Cette faible séparation ne suffit pas à bien estimer les probabilités. Le score de Brier mesure l’erreur quadratique moyenne des probabilités, plus petit est meilleur. L’AUC mesure la capacité à classer les périodes risquées, avec 0,50 comme repère aléatoire.

| Prévision | Brier | AUC | Alertes | Épisodes couverts sur 21 |
|---|---:|---:|---:|---:|
| Fréquence historique annuelle cumulée | 0,26736 | 0,518 | — | — |
| J+1 à J+3 | 0,26746 | 0,547 | 468 | 21 |
| J+1 à J+10 | 0,26834 | 0,538 | 450 | 21 |
| Mesures échues seules, régression | 0,27367 | 0,530 | 532 | 14 |
| E11 complet | 0,27499 | 0,537 | 500 | 18 |
| E10, règle de vote | — | — | 431 | 17 |

E11 réduit la cible de 15 % sur 355 dates, de 30 % sur 109 et de 50 % sur 36. Les 690 autres dates conservent la cible entière. Sur les 489 alertes avec un panier du jour mesurable, 217 concernent un panier gagnant (44,4 %). En moyenne par alerte mesurable, la réduction évite 0,406 point de perte et abandonne 0,438 point de gain. Ce calcul théorique à poids égal concerne **le panier du jour**. Le portefeuille réel de la simulation dépend aussi de la place disponible et des quantités entières.

## Délais et fréquence des alertes

Les épisodes sont les mêmes qu’en E10, datés après coup lorsque la moyenne sur 20 dates des paniers B29 est négative et inférieure à Oracle pendant au moins cinq séances consécutives. On écarte les épisodes incomplets en bord de période. Cette datation sert uniquement à évaluer la rapidité.

- Sur 15 épisodes détectés par les deux méthodes, E11 arrive plus tôt 7 fois, à égalité 5 fois et plus tard 3 fois. Avance moyenne de 2,47 séances, **avance médiane nulle**.
- E11 était déjà actif à l’entrée de 11 épisodes contre 5 pour E10. En retirant les épisodes où l’un des deux était déjà actif, seules cinq comparaisons communes restent, avec une avance médiane d’une séance.
- Contrôle complémentaire après calcul, en décalant les alertes sur les mêmes 100 calendriers que dans la simulation. Dans 78 cas, on couvre au moins 18 épisodes sur 21. Avec autant de jours d’alerte, il est fréquent de rencontrer une mauvaise période par hasard. Ce décompte est descriptif.

[Détail des alertes](monitor.csv) · [Épisodes](episodes.csv) · [Délais appariés](paired.csv) · [Contrôle complémentaire](review_timing.csv)

## Portefeuilles simulés

Les comptes commencent avec 4 000 USD en 2021. Après la période commune, les comptes valent 3 859,61 et 3 686,93 USD selon les frais. Les interventions sont évaluées du 4 janvier 2022 au 1er octobre 2026. Le recul maximal mesure la pire baisse intrajournalière depuis un sommet sur cette période. Les colonnes de capital incluent 2021. Les courbes B29 et E10 ont été reproduites à chaque séance aux deux tarifs.

| Règle de réduction | Capital à 0,08 % | Recul maximal | Capital à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 sans réduction supplémentaire | 15 160,96 $ | −22,61 % | 10 803,00 $ | −25,54 % |
| E10 | 13 485,75 $ | −22,10 % | 10 738,81 $ | −22,93 % |
| **E11 complet** | **14 100,09 $** | **−22,51 %** | **10 799,55 $** | **−24,03 %** |
| Réduction fixe à cible moyenne identique | 13 716,64 $ | −20,95 % | 10 417,29 $ | −22,95 % |
| J+1 à J+3 | 14 600,19 $ | −23,05 % | 10 852,49 $ | −24,40 % |
| J+1 à J+10 | 15 034,12 $ | −22,91 % | 11 264,14 $ | −23,96 % |
| Mesures échues seules, régression | 14 529,18 $ | −20,28 % | 11 032,22 $ | −23,29 % |

À 0,08 %, l’exposition moyenne baisse de 70,85 % à 66,09 % avec E11. Les deux comptent 457 stops sur 854 positions clôturées. Les 100 décalages circulaires atteignent ou dépassent le rendement d’E11 dans 31 cas à 0,08 % et 27 cas à 0,18 %. Le seuil fixé était de moins de cinq. Le bootstrap apparié ne démontre aucune supériorité contre B29 aux deux tarifs (valeurs p corrigées de Holm égales à 1, blocs de 10, 20 ou 40 séances).

La variante J+1 à J+10 termine au-dessus de B29 au tarif élevé et en dessous au tarif de base. La régression sur résultats échus a le plus faible recul à 0,08 %. Ces pistes sont exploratoires. Les sélectionner après comparaison réclamerait une nouvelle validation sur des dates inédites. Les fenêtres d’apprentissage se chevauchent et le début 2025 a déjà servi à formuler l’hypothèse. Les simulations n’établissent aucun gain futur.

[214 simulations](portfolios.csv) · [Trimestres](returns_Q.csv) · [Années](returns_Y.csv) · [Bootstrap](bootstrap.csv) · [Décalages](shifts.csv) · [Empreintes du calcul principal](manifest.json)

## Reproduction locale

Depuis la racine du dépôt avec les archives E1, E3 et E10 et les matrices de cours locales disponibles.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e11_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e11_review
.\.venv\Scripts\python.exe -m pytest -q --no-cov tests/test_us_e11_early.py
```

Le journal quotidien, les indicateurs, les ordres simulés, les courbes et le protocole horodaté sont dans `artifacts/research/us_e11_early/20261223-v1`. Les probabilités des 20 modèles annuels ont été reconstruites à partir des coefficients publiés. Les taux de stops à J+2 coïncident avec E10 sur les 1 413 dates communes mesurables, préparation comprise. La figure et le contrôle de couverture sont générés séparément après le calcul principal. Aucun changement de production, de tâche Windows ou de source distante.
