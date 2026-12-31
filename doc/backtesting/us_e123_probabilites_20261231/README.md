# E123 · Quelle valeur donner au score LONG Per Symbol ?

**Le score distingue faiblement les gains des pertes et surestime fortement les chances de gain aux niveaux élevés.** Dans la liste Oracle, les 186 signaux à 80 % ou plus affichent 83,69 % en moyenne. Seuls 64 finissent en gain, soit 34,41 %. La progression du score est une piste à contrôler. Son rang relatif parmi les 60 valeurs antérieures ne justifie pas de remplacer le classement actuel des candidats LONG.

## Ce que prédit le modèle

Le modèle vise un résultat net strictement positif. Un signal calculé à la clôture J est évalué à partir de l’ouverture J+1. Le stop est de 5 % et la sortie intervient au plus tard à l’ouverture J+11, avec des frais de 0,08 % par côté. Le score n’indique ni l’ampleur du gain attendu ni la probabilité d’un gain de 10 %. Un faible taux de réussite peut coexister avec un rendement moyen positif si les gains sont plus grands que les pertes.

L’analyse principale porte sur 181 827 résultats exploitables dans les listes Oracle, avant les filtres LONG. Le contrôle élargi en compte 2 262 822. Une observation correspond à un symbole et une date. Les groupes se recouvrent, les positions ne sont pas limitées par un capital et les rendements successifs se chevauchent. Les rendements du rapport sont des moyennes par signal ou par panier à dix séances. Ils ne s’additionnent pas en performance de portefeuille.

![Fréquence de gain et écart entre les deux classements](comparaison.png)

## A · Les scores proches de 80 % rapportent-ils plus que ceux proches de 55 % ?

| Score annoncé dans la liste Oracle | Signaux | Score moyen | Fréquence réelle de gain | Rendement net moyen | Part à +10 % ou plus |
|:--|--:|--:|--:|--:|--:|
| Moins de 20 % | 19 079 | 15,46 % | 33,64 % | +0,63 % | 16,31 % |
| 20 à 30 % | 46 180 | 25,50 % | 33,04 % | +0,35 % | 15,01 % |
| 30 à 40 % | 59 419 | 34,77 % | 33,67 % | +0,20 % | 14,35 % |
| 40 à 50 % | 37 582 | 44,39 % | 34,50 % | +0,18 % | 14,13 % |
| **50 à 60 %** | **14 547** | **54,03 %** | **34,63 %** | **+0,22 %** | **14,15 %** |
| 60 à 70 % | 3 893 | 64,09 % | 36,45 % | +0,45 % | 15,93 % |
| 70 à 75 % | 608 | 72,20 % | 38,16 % | +0,37 % | 13,32 % |
| **75 à 85 %** | **461** | **78,63 %** | **39,91 %** | **+1,10 %** | **15,40 %** |
| 85 % ou plus | 58 | 87,38 % | 29,31 % | −0,91 % | 10,34 % |

Chaque tranche inclut sa borne basse. Les deux tranches principales de même largeur ont été définies dans le [protocole](protocole.md). La tranche supérieure présente un avantage observé de 5,29 points de fréquence de gain et 0,89 point de rendement. Les intervalles descriptifs à 95 % vont respectivement de −0,71 à +11,32 points et de −0,21 à +2,13 points. Ils incluent zéro. Seuls 51 symboles alimentent la tranche de 75 à 85 %, contre 471 pour celle de 50 à 60 %. Les résultats ne progressent pas régulièrement avec le score.

## B · Les probabilités élevées sont-elles trop optimistes ?

La tranche de 75 à 85 % et le seuil de 80 % ne sélectionnent pas les mêmes observations. Le second regroupe les signaux de 80 à 85 % et les 58 signaux au-delà. Sur les 186 signaux à partir de 80 %, répartis sur 31 symboles et 163 dates, la surestimation moyenne atteint **49,29 points**. L’intervalle à 95 % va de 37,53 à 58,94 points. Le rendement moyen de ce groupe est de +0,24 %. Dans l’univers élargi, les 12 206 scores à partir de 80 % prévoient 84,91 % en moyenne pour 48,08 % de gains.

| Population | Résultats | Score moyen | Gains observés | AUC observée | Erreur de Brier |
|:--|--:|--:|--:|--:|--:|
| Univers élargi | 2 262 822 | 44,03 % | 44,67 % | 0,522 | 0,259 |
| Liste Oracle | 181 827 | 34,80 % | 33,85 % | 0,508 | 0,237 |
| LONG admissibles | 19 109 | 57,34 % | 35,15 % | 0,515 | 0,280 |
| Sélection B29 | 10 422 | 60,89 % | 35,77 % | 0,517 | 0,296 |
| Sélection B5 | 10 418 | 59,38 % | 34,72 % | 0,518 | 0,291 |

L’AUC mesure la capacité à classer un gain devant une perte. À 0,50, le classement est équivalent au hasard sur ce critère. Le Brier est la moyenne des carrés des écarts entre le score et le résultat binaire. Plus il est faible, mieux c’est sur une même population. Les taux de base diffèrent entre les groupes. Sur Oracle, la moyenne annoncée paraît proche du taux réel, mais la sous-estimation en bas et la surestimation en haut se compensent. Ces mesures globales ne jugent pas individuellement chaque modèle.

## C · Le décrochage de fin 2024 et début 2025

![Évolution du score moyen et de la fréquence de gain chez les candidats admissibles](mensuel.png)

Sur les candidats LONG admissibles, le taux de gain baisse de 57,53 % en septembre 2024 à 43,13 % en octobre, 38,35 % en novembre et 26,88 % en décembre. Le score moyen du mois de décembre reste à 60,31 %. En février 2025, les 514 signaux ont un score moyen de 57,06 %, mais seulement 13,04 % finissent en gain, avec un rendement moyen de −3,50 %. En avril, le score moyen est encore à 56,82 %, tandis que le taux de gain remonte à 44,49 % et le rendement moyen à +3,99 %.

La date du graphique est celle du signal. Les résultats d’un mois ne sont entièrement connus qu’après la sortie des dernières positions concernées. Ces résultats ne peuvent donc pas servir tels quels à une alerte en temps réel. Le recul apparaît avant le changement d’année, sans que cette chronologie suffise à en identifier la cause.

| Année de décision, liste Oracle entière | Score moyen | Taux de gain | Rendement moyen | AUC |
|:--|--:|--:|--:|--:|
| 2021 | 29,64 % | 32,13 % | +0,19 % | 0,501 |
| 2022 | 33,87 % | 28,15 % | −0,12 % | 0,504 |
| 2023 | 27,38 % | 37,56 % | +0,67 % | 0,513 |
| 2024 | 39,40 % | 37,02 % | +0,15 % | 0,516 |
| 2025 | 38,36 % | 36,30 % | +0,52 % | 0,509 |
| 2026 partielle | 37,29 % | 29,74 % | +0,19 % | 0,504 |

Au premier trimestre 2025, l’AUC de l’ensemble Oracle est de 0,487 contre 0,527 au quatrième trimestre 2024. Après le filtre LONG, elle est de 0,503 au premier trimestre 2025. La forte chute des gains chez les candidats retenus correspond donc surtout à une dégradation du taux de réussite. Elle ne démontre pas qu’il aurait suffi d’inverser le classement.

## D · Une probabilité qui progresse est-elle plus utile ?

Comparer les cinq dernières séances aux vingt précédentes, sans franchir un changement de millésime. Parmi les scores Oracle supérieurs à 50 % avec historique complet, 12 111 progressent et 5 640 diminuent.

| Trajectoire | Gains observés | Rendement moyen | Gains de 10 % ou plus |
|:--|--:|--:|--:|
| En hausse | 35,83 % | +0,49 % | 15,20 % |
| En baisse | 33,83 % | −0,02 % | 13,60 % |

Les scores en hausse partent aussi d’un niveau moyen plus élevé le jour de la décision. À date identique et dans la même tranche de cinq points, l’avantage reste de 1,64 point de fréquence de gain et de 0,40 point de rendement sur 2 093 comparaisons réparties sur 1 000 dates. Les intervalles à 95 % sont de −0,66 à +3,88 points et de −0,12 à +0,91 point. L’avantage brut de rendement est positif cinq années sur six, avec une exception en 2022. À l’échelle de l’univers élargi, l’écart de rendement ajusté est de −0,02 point.

La comparaison plus ciblée donne 34,91 % de gains et +0,38 % de rendement pour les 8 586 scores de 50 à 60 % en hausse, contre 45,71 % et +1,13 % pour les 35 scores de 75 à 85 % en baisse. Ces 35 cas sont trop peu nombreux pour conclure qu’un score en progression doit systématiquement être préféré à un score élevé qui baisse.

## E · Faut-il utiliser le rang du titre dans son propre historique ?

Le rang relatif compare le score actuel aux 60 scores précédents du même titre, avec un demi-point pour une égalité. Le score du jour ne fait pas partie des 60 valeurs de référence. Sur les 134 942 observations Oracle comparables, l’AUC du score brut est de 0,515 et celle du rang relatif de 0,507.

Chaque soir, les deux classements prennent le même nombre de titres disponibles, au maximum dix. Les ex æquo sont départagés par le rang Oracle puis le symbole. Si un résultat manque, les deux paniers du jour sont écartés. Le rendement est calculé à poids égaux dans chaque panier, puis à poids égaux entre les dates.

| Candidats au classement | Dates complètes | Dates où les titres changent | Score brut | Rang relatif | Écart de rendement et intervalle à 95 % |
|:--|--:|--:|--:|--:|:--|
| Oracle avant filtre LONG | 1 069 | 1 069 | +0,427 % | +0,674 % | +0,248 pt [−0,161 à +0,695] |
| Après filtre LONG | 1 064 | 518 | +0,384 % | +0,298 % | −0,086 pt [−0,228 à +0,053] |
| Après filtre LONG, dates modifiées seulement | 518 | 518 | +0,971 % | +0,794 % | −0,177 pt [−0,465 à +0,112] |

Le filtre LONG demande un score supérieur à 50 % et une AUC historique disponible d’au moins 0,50. Ces paniers expérimentaux limités aux titres avec 60 séances d’historique diffèrent des sélections originales B29 et B5. Avant le filtre, le rang relatif devance le score brut en 2021, 2022 et 2026, puis lui est inférieur en 2023, 2024 et 2025. Après filtrage, le rang relatif coûte notamment 0,381 point en 2025. Il n’y a pas de raison suffisamment solide de le substituer au score actuel.

## Contrôles et reproduction

- Les [archives E122](../us_e122_retours_20261231/README.md) contiennent 182 957 scores Oracle et 181 827 rendements qualifiés sur 1 448 dates et 816 titres. Les derniers signaux sont du 16 octobre 2026. Six séances début octobre restent sans résultats qualifiés. Les comparaisons de trajectoires, de rangs relatifs et de l’univers élargi s’arrêtent le 30 septembre 2026, date limite des [recalculs E112](../us_e112_signaux_20261231/README.md).
- Les modèles annuels sont disponibles avant leurs prévisions. De 2021 à 2025, les identifiants historiques CONTROL sont construits à partir du symbole et de l’année. En 2026, les empreintes des modèles archivés correspondent au lot f84316. Sur 181 040 observations Oracle communes, 1 936 écarts de score dépassent 0,00001. Le plus grand atteint 0,3733. Les scores du classement archivé sont prioritaires. Les jours hors de la liste Oracle sont complétés par la reconstruction annuelle E112, sans utiliser les résultats futurs.
- Les contrôles suffixés `_recalcul` utilisent la série E112 seule pour déterminer le rang relatif, tout en gardant la sélection et la référence brutes. L’écart de rendement après filtre reste de −0,087 point. Les contrôles `_archive` imposent une présence continue dans la liste Oracle. Ils changent fortement la population et ne modifient que cinq paniers LONG sur 894. Les deux contrôles de trajectoire D conservent un écart positif dans Oracle avec des intervalles englobant zéro.
- Les intervalles utilisent 5 000 tirages de blocs circulaires de vingt séances sur le calendrier des décisions. Les années ont déjà été étudiées et les titres d’une même date sont corrélés. Ces tests décrivent les archives disponibles et ne constituent pas une validation prospective. Aucun réentraînement, changement du batch, ordre ou ajout aux 32 portefeuilles.

[Protocole](protocole.md) · [Calibration](calibration.csv) · [Mois LONG](mensuel_long.csv) · [Trimestres](trimestres.csv) · [Trajectoires](trajectoire.csv) · [Classement](classement.csv) · [Paniers](paniers.csv) · [Quotidien](quotidien.csv) · [Intervalles](intervalles.csv) · [Couverture](couverture.csv) · [Concordance](concordance.csv) · [Empreintes](manifest.json)

Les CSV expriment les proportions en fractions décimales. Depuis la racine du dépôt, avec les modèles annuels et les archives E112, E122 et du rejeu initial, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e123_probabilites
.\.venv\Scripts\python.exe -m scripts.research.us_e123_rapport
.\.venv\Scripts\python.exe -m pytest -o addopts= -q tests/test_us_e123_probabilites.py
```
