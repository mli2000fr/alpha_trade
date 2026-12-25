# E14 — Formes des trajectoires et évolution des scores LONG

**23 décembre 2026 · Conserver B29 sans activer E14.** À 0,08 % de frais par côté, E14 termine 959,44 USD devant le nouveau modèle limité aux données du jour, mais 2,27 USD derrière B29. La perte maximale s’améliore de 0,57 point. Les tests ne confirment pas de gain durable et le modèle manque les difficultés du début de 2025.

[Comparaisons rétrospectives E1 à E12](retour_e1_e12.md) · [Protocole avant calcul](protocole.md) · [216 simulations](portfolios.csv)

## 1. Que voit le modèle ?

Les arbres de décision LightGBM apprennent des relations non linéaires communes aux titres. Les quatre variantes reçoivent les informations précédentes à chaque ajout. Elles sont comparées sur les mêmes sélections.

| Variante | Informations disponibles à la clôture | Variables |
|---|---|---:|
| Jour seul | Ouverture, évolution de la séance, creux, volume, marché, scores Oracle et LONG, rang et qualité historique du modèle | 11 |
| Résumés | Moyennes, dispersions, minima et maxima à 5, 10, 20 et 60 séances | 123 |
| Formes | Accélération, ralentissement, recul et rebond, contraction puis expansion de volatilité, divergence prix-volume et résistance aux baisses du SPY | 171 |
| E14 complet | Variation, pente, écart au sommet et nombre de scores comparables Oracle et LONG à 5, 10 et 20 séances | 195 |

Le score Oracle concerne l’amplitude du mouvement. Le score LONG concerne sa direction. Les variations de scores n’utilisent que le même titre et la même version du modèle, avec trois observations au minimum. Les données manquantes restent absentes. Sur 9 472 sélections, 8 844 permettent de calculer la variation du score LONG sur la fenêtre de vingt séances. L’observation la plus ancienne peut être plus récente que le début de la fenêtre.

Au lieu de réapprendre sur tous les jours de cotation comme dans E13, E14 se concentre sur les titres du groupe des 179 candidats Oracle disposant d’une probabilité LONG. L’archive compte 182 759 observations de ce type, dont 182 433 avec historique de prix complet. La comparaison entre variantes E14 isole mieux l’apport des données temporelles que la comparaison entre E13 et E14, car la famille de modèles et la population d’apprentissage changent aussi.

Chaque année, quatre modèles estiment chacun trois résultats, soit 60 modèles vérifiés après sauvegarde. Les cinq apprentissages annuels vont de 25 476 lignes échues avant 2022 à 149 621 avant 2026. Pour 2025, les 110 973 lignes utilisées sont entièrement connues au 31 décembre 2024. Même les stops précoces ne sont intégrés qu’à l’ouverture J+11. Les observations se chevauchent et ne sont pas indépendantes.

Seul le rendement net prévu détermine la réduction de la cible. Les seuils de 50 % et 70 % de la cible initiale correspondent aux 10e et 25e centiles des prévisions du modèle annuel sur les sélections antérieures échues. Ce choix ne garantit pas de réduire 25 % des achats futurs. Les estimations de stop à trois séances et de gain net d’au moins 15 % servent au diagnostic. Le portefeuille de base utilise déjà des historiques, même dans la comparaison avec le nouveau modèle « jour seul ».

## 2. Début 2025

![Prévision et résultat par mois de décision](diagnostic/semestre.png)

En février, E14 prévoit en moyenne **+0,68 %** sur les 18 achats de référence. Le résultat moyen standardisé est de **−3,98 %**. Seuls deux achats finissent en gain dans le compte. Pour les 54 achats liés aux signaux du premier trimestre, le rendement prévu le plus bas est −0,42 %, au-dessus du seuil de réduction fixé à −0,97 %. E14 ne déclenche donc aucune réduction sur ces 54 achats, ni sur les 596 signaux initiaux du trimestre. La faible différence entre les comptes au T1 tient à leurs trajectoires passées, aux positions détenues et aux arrondis.

| Compte à 0,08 % | T1 2025 | T2 2025 | Semestre composé |
|---|---:|---:|---:|
| B29 | −9,72 % | +24,64 % | +12,52 % |
| E13 | −9,31 % | +25,07 % | +13,43 % |
| E14 | −9,68 % | +23,04 % | +11,12 % |

Au T2, E14 réduit sept achats sur les 45 rattachés aux signaux de ce trimestre. Parmi ces sept positions, deux rapportent au moins 15 % sur le compte de référence. Le graphique pondère chaque achat à égalité et utilise les résultats quotidiens standardisés à dix séances, frais de 8 pb et stop de 5 %. Les rendements du tableau sont ceux des comptes complets.

[Résultats mensuels](diagnostic/semestre.csv) · [Mesures des groupes réduits et conservés](risk.csv) · [Seuils et dates annuelles](fits.csv)

## 3. Simulation des comptes

Départ à 4 000 USD en 2021, période initiale commune. Les variantes interviennent du 4 janvier 2022 au 1er octobre 2026, sur les mêmes propositions du pilote P2 brut + P4 avec cinq places, protection mixte et quantités entières. Le recul maximal mesure la pire baisse depuis un sommet en séance pendant l’évaluation. Les capitaux finaux incluent le démarrage commun.

| Stratégie | Capital à 0,08 % | Recul maximal | Capital à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 15 160,96 $ | −22,61 % | 10 803,00 $ | −25,54 % |
| Jour seul | 14 199,25 $ | −22,29 % | 10 191,65 $ | −24,73 % |
| Résumés | 14 430,37 $ | −21,98 % | 10 342,89 $ | −24,73 % |
| Formes | 15 004,68 $ | −22,33 % | 10 820,33 $ | −24,93 % |
| **E14 complet** | **15 158,69 $** | **−22,03 %** | **10 781,55 $** | **−24,88 %** |
| Réduction fixe à coefficient moyen identique | 14 434,53 $ | −22,22 % | 10 481,02 $ | −23,85 % |
| E13 | 14 673,48 $ | −20,84 % | 10 974,01 $ | −22,26 % |
| E13 résumé à dix séances, repère exploratoire | 15 529,42 $ | −20,14 % | 11 545,94 $ | −22,05 % |

À 8 pb, l’ajout des formes aux résumés représente 574,32 USD supplémentaires. L’évolution des scores ajoute encore 154,01 USD, mais elle retranche 38,77 USD au tarif élevé. Les expositions moyennes des quatre variantes sont respectivement 66,32 %, 68,74 %, 68,57 % et 68,81 %, contre 70,85 % pour B29. Une part des écarts est donc liée à la taille des positions.

E14 termine derrière B29 en 2022, 2023, 2024 et 2025 aux deux tarifs. À 8 pb, il accuse encore un retard de 560,53 USD fin 2025. En 2026 jusqu’au 1er octobre, il gagne 3,26 % contre −0,52 % pour B29 et rattrape presque cet écart. Parmi les 100 calendriers décalés, 17 à 8 pb et 46 à 18 pb font au moins aussi bien que le modèle complet. Le seuil fixé était de moins de cinq. Les tests de supériorité des rendements quotidiens face à B29 échouent aux deux coûts.

[Années](returns_Y.csv) · [Trimestres](returns_Q.csv) · [Décalages](shifts.csv) · [Tests sur les portefeuilles](bootstrap.csv)

## 4. Qualité des prévisions

Sur 858 achats de référence, 856 ont un historique valide et 848 une issue quotidienne comparable. Les 858 achats restent dans le rejeu de référence. Les variantes conservent la taille initiale en l’absence de données utilisables.

| Modèle | Erreur quadratique du gain ↓ | AUC stop à J+3 ↑ | AUC gain ≥ 15 % ↑ |
|---|---:|---:|---:|
| Jour seul | 0,009501 | 0,564 | 0,483 |
| Résumés | 0,009541 | 0,578 | 0,585 |
| Formes | 0,009503 | 0,580 | 0,578 |
| E14 complet | 0,009493 | 0,581 | 0,593 |
| E13 | 0,009284 | 0,593 | 0,579 |

L’AUC mesure la capacité à classer les cas. Le hasard donne environ 0,50. E14 classe mieux les fortes hausses que le témoin du jour. Ses probabilités restent imparfaites, avec 38,44 % de stops attendus contre 30,42 % observés et 7,77 % de fortes hausses prévues contre 11,20 % observées. Sur les achats de référence qu’E14 réduirait, la proportion réelle de stops précoces atteint 30,49 % contre 30,42 % sur les autres.

Les erreurs du tableau sont calculées par achat. Le test principal pondère chaque date d’achat à égalité. L’avantage de précision sur les résumés reste incertain, avec une valeur p corrigée de 0,085 au lieu du seuil de 0,05. Face au jour seul, la valeur p corrigée atteint 0,587. Les résultats restent insuffisants avec des blocs de 10 et 40 séances. Les données de 2025 sont déjà connues, l’univers archivé peut présenter un biais de survie et les seuils utilisent les prévisions sur la période d’apprentissage. Aucune validation prospective n’est revendiquée.

[Mesures complètes](metrics.csv) · [Tests des prévisions](predictive_bootstrap.csv) · [Empreintes du calcul](manifest.json)

## 5. Reproduction locale

Depuis la racine du dépôt, avec les archives E1 à E13 disponibles.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e14_panel
.\.venv\Scripts\python.exe -m scripts.research.us_e14_retour
.\.venv\Scripts\python.exe -m scripts.research.us_e14_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e14_review
.\.venv\Scripts\python.exe -m pytest -q --no-cov tests/test_us_e14_formes.py
```

Le dossier `artifacts/research/us_e14_formes/20261223-v1` conserve le protocole horodaté, les paramètres, les candidats, les séries rétrospectives, les ordres simulés et les courbes. Le dossier `diagnostic` contient les contrôles complémentaires. Aucun changement dans les tâches Windows, les collectes, l’IHM ou le passage d’ordres.
