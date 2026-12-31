# E120 · Peut-on identifier les grands gagnants avant de réduire les achats ?

**Aucune des cinq conditions testées ne justifie une exception au demi-budget d’E116-A.** En 2026, 22,58 % des achats étudiés ont gagné au moins 10 % net à plein budget, contre 13,04 % en 2025. Les grands gagnants étaient plus fréquents, avec un gain moyen très proche. Cela aide à comprendre pourquoi réduire les achats a coûté davantage en 2026. La règle et les 32 comptes de validation prospective restent inchangés.

![Fréquence des grands gagnants avec et sans chaque signal](comparaison.png)

## Une occasion sur huit rapporte au moins 10 %

Le [protocole](protocole.md) fixe le seuil à 10 % net du montant de l’achat, deux fois la distance du stop initial de 5 %. Les 406 journées de réduction de 2021 à 2026 représentent 602 propositions. Pour chaque journée, le compte E116-A et une variante à plein budget uniquement ce jour-là démarrent avec les mêmes positions et les mêmes liquidités. Sur les 602 propositions, 462 achats sont exécutés dans les deux cas, 10 seulement à plein budget, 2 seulement à demi-budget et 128 dans aucun des deux. Les actions entières, le minimum d’achat et les places disponibles peuvent modifier l’exécution.

| Année d’ouverture | Achats à plein budget | Grands gagnants | Fréquence | Gain moyen de ces gagnants | Rendement moyen de tous les achats étudiés |
|:--|--:|--:|--:|--:|--:|
| 2021 | 68 | 8 | 11,76 % | +14,98 % | −0,30 % |
| 2022 | 105 | 12 | 11,43 % | +19,20 % | −0,85 % |
| 2023 | 52 | 7 | 13,46 % | +17,53 % | +0,89 % |
| 2024 | 93 | 8 | 8,60 % | +19,86 % | +0,25 % |
| 2025 | 92 | 12 | 13,04 % | +19,44 % | −0,34 % |
| 2026 | 62 | 14 | **22,58 %** | +19,16 % | +1,66 % |
| Ensemble | 472 | 61 | **12,92 %** | +18,58 % | +0,07 % |

Les 411 autres achats perdent en moyenne 2,68 %. Sur la totalité des 472 achats, 320 sont en perte. Les rendements sont des moyennes par position. Chaque journée provient d’un rejeu distinct et leur somme ne mesure pas un gain de portefeuille. La couverture des sélections de 2026 s’arrête le 16 octobre.

## Résultats des quatre pistes

« Avec » indique que la condition est satisfaite à la clôture précédant l’ouverture. « Sans » regroupe les autres achats où le signal était calculable. Les observations absentes sont traitées séparément.

| Condition | Grands gagnants avec | Taux avec | Taux sans | Écart en points et intervalle à 95 % | Pertes avec | Rendement moyen avec |
|:--|--:|--:|--:|:--|--:|--:|
| A · Force relative positive et en progression | 10 / 110 | 9,09 % | 14,09 % | −5,00 [−11,85 à +1,82] | 70,91 % | −1,02 % |
| B · Prix et volumes en progression | 6 / 51 | 11,76 % | 13,06 % | −1,30 [−9,97 à +8,48] | 66,67 % | −0,89 % |
| C · Progression du rang Oracle et de la probabilité LONG | 16 / 132 | 12,12 % | 12,11 % | +0,01 [−6,41 à +6,36] | 71,21 % | −0,33 % |
| D1 · Clôture à moins de 5 % du sommet annuel ou au-dessus | 1 / 22 | 4,55 % | 13,33 % | −8,79 [−15,94 à +1,16] | 77,27 % | −2,23 % |
| D2 · Clôture au-dessus du plus haut des 20 séances précédentes | 2 / 12 | 16,67 % | 12,83 % | +3,84 [−14,29 à +33,31] | 41,67 % | +3,10 % |

**D2** donne la meilleure moyenne avec seulement douze achats. Les deux grands gagnants sont NVDA en mai 2024 et BELFB en juin 2025. En retirant 2024, son avantage de fréquence devient −1,52 point. Sans 2025, il devient −0,40 point. Aucun achat D2 n’est observé dans l’échantillon de 2026. Ce signal n’explique donc pas les gains manqués cette année-là.

**C** est incalculable pour 51 achats. Dix de ces 51 achats sont de grands gagnants, soit 19,61 %. Pour 40 achats, la dernière observation comparable remonte à plus de cinq séances. Pour 11, il n’existe pas de point précédent comparable dans le même groupe de modèles et la même année. Les archives se limitent aux premiers rangs Oracle. Une absence peut refléter un changement de classement ou de modèle. Ce sous-groupe repéré après examen mérite un contrôle indépendant.

Les écarts de fréquence restent négatifs pour A et D1 en retirant chaque année à tour de rôle. Les directions de B, C et D2 varient. En retirant les trois journées repérées dans E119, les écarts sont −5,43 points pour A, −0,74 pour B, −0,44 pour C, −8,26 pour D1 et +4,36 pour D2. Aucun des cinq intervalles du tableau n’exclut zéro.

## Les trois cas d’E119

| Ouverture | Titre | Rendement net à plein budget | Condition remplie | Observation à la veille |
|:--|:--|--:|:--|:--|
| 28 avril 2026 | GLW | +35,06 % | Aucune | Le rang Oracle passe de 101 à 66, la probabilité LONG reste inchangée. Le cours est 6,18 % sous le sommet annuel. |
| 2 juin 2026 | KLAC | +29,20 % | A | La force relative s’améliore. Le dernier score comparable date de 78 séances et le cours est 5,83 % sous le sommet annuel. |
| 9 juin 2026 | W | +25,10 % | C | Le rang Oracle passe de 90 à 76 et la probabilité LONG de 53,58 % à 58,73 %. La force relative se dégrade. |

Ces observations avaient motivé la recherche. Elles ne constituent pas une validation. Le seuil de proximité du sommet reste fixé à 5 % malgré la proximité de GLW et KLAC.

## Données, contrôles et limites

- Toutes les mesures utilisent des données arrêtées à la clôture J. A compare la moyenne du rendement quotidien du titre moins celui du SPY sur cinq séances à celle des vingt précédentes. B compare sur les mêmes fenêtres le rendement quotidien moyen et le volume moyen, avec un rendement récent positif. C compare la probabilité Per Symbol et le rang Oracle à la dernière observation disponible sur cinq séances antérieures, avec la même année, la même fenêtre Oracle et le même modèle LONG.
- D1 utilise les 252 séances précédentes et D2 les vingt précédentes, sans inclure J. Les plus hauts et volumes proviennent des archives locales de modèles avec les mêmes priorités de sources et corrections historiques que les clôtures. Le calcul ajuste les divisions connues à J et contrôle la concordance des clôtures. Aucun téléchargement ni abonnement requis pour le rejeu local.
- Le moteur conserve la mise de départ de 5 000 $, les frais de 0,08 % par côté, les protections et l’horizon de dix séances. Les 407 courbes utilisées concordent avec [E119](../us_e119_trajectoires_20261231/README.md) à 0,0000001 $ près. Les gains nets par titre de 2026 ont été rapprochés de son attribution. Les trois contrôles complémentaires exécutés par le moteur E119 sont exclus des calculs.
- Les intervalles descriptifs proviennent de 5 000 tirages de blocs circulaires de vingt séances sur les 1 454 dates du calendrier. Tous les achats d’une date restent groupés. L’estimation est particulièrement fragile pour D1 et D2. Les données intrajournalières et de dividendes sont partielles, l’univers est reconstitué et ces années ont déjà servi aux études précédentes. Les cinq comparaisons restent exploratoires.

[Protocole](protocole.md) · [602 propositions](propositions.csv) · [Années](annees.csv) · [Comparaison](comparaison.csv) · [Groupes](groupes.csv) · [Stabilité](stabilite.csv) · [Empreintes](manifest.json)

Les CSV expriment les rendements en fractions décimales. Dans les propositions, 1 signifie que la condition est satisfaite, 0 qu’elle ne l’est pas et une cellule vide signale une donnée manquante. Les colonnes de gain sont en dollars. La colonne `apport` rapporte la différence de gain net de la position au capital de la veille. Depuis la racine du dépôt, avec les archives E119 et les données de modèles du [rejeu initial](../us_virtual30_2021_2026/README.md), exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e120_gagnants
.\.venv\Scripts\python.exe -m scripts.research.us_e120_signaux
.\.venv\Scripts\python.exe -m scripts.research.us_e120_rapport
.\.venv\Scripts\python.exe -m pytest -o addopts= -q tests/test_us_e120_gagnants.py
```
