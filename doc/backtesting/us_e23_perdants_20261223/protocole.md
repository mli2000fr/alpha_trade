# E23 — Détecter les perdants encore évitables en début de position

Protocole avant calcul, 23 décembre 2026. Étude rétrospective locale. Les résultats P3, E21 et E22 et la baisse de fin 2024 à début 2025 sont connus. Aucun ordre réel, aucun appel de modèle externe. Les règles de Trading-R1 et E24 ne font pas partie de cette expérience.

## Décisions

Reprendre B29 et les deux comparaisons E22. Le jour d’achat compte pour la première séance. Pour chaque règle, une seule observation à la clôture de la deuxième ou troisième séance si la position est encore ouverte. Vente totale à la prochaine ouverture, sans information sur ce prix au moment de la décision. Si le cours ouvre sous le stop initial ou à son niveau, le stop reste prioritaire et aucune économie ne lui est attribuée. Une sortie volontaire constitue une sortie hors stop pour la protection mixte. Les autres positions conservent le stop de 5 % et la sortie normale après dix séances.

- **flat2, flat3** — cours de clôture inférieur ou égal au prix d’entrée, respectivement après deux ou trois séances.
- **weak3** — flat3 et performance sous celle de SPY sur le même intervalle depuis l’ouverture d’achat.
- **path3** — weak3 et au moins un des deux signes suivants. Baisse à la dernière clôture avec volume supérieur à la moyenne des vingt séances avant achat. Ou première séance négative suivie d’une troisième clôture au plus égale à la première.
- **risk3** — flat3 et probabilité prévue d’un stop d’au moins 60 % avant la sortie normale.
- **guard2, guard3** — performance non positive, risque de stop d’au moins 60 %, probabilité de grand gain net de 15 % inférieure à 5 % et désavantage prévu du maintien d’au moins 0,50 point du montant initial. guard3 est la règle principale.
- **price3** — mêmes seuils que guard3 avec seulement la performance depuis l’entrée pour distinguer l’information de trajectoire de la simple proximité du stop.

## Apprentissage

Modèles LightGBM mutualisés entre titres, paramètres fixes E14, trois cibles par horizon et jeu de variables. Apprendre chaque année d’entrée sur les seuls candidats Oracle avec score LONG, prix valides, survivants à la clôture étudiée et échéance théorique strictement antérieure au 1er janvier. Les cibles sont le stop restant, le gain à la sortie et l’écart de rendement net entre maintien et vente à la prochaine ouverture. Les cibles standardisées E21 incluent 8 pb par côté et ignorent les ajustements du compte. Prévoir sans utiliser les rendements futurs, même pour les positions non échues. En l’absence de données exploitables, ne pas intervenir.

Utiliser les variations depuis l’entrée, les évolutions face à SPY, les volumes, la réaction après la première séance, les plus hauts et plus bas déjà observés et les variations de clôture et d’ouverture. Comparer les classements et erreurs de probabilité de stop sur les opérations réelles du simulateur B29 survivantes. Distinguer les stops déjà subis des stops théoriquement accessibles.

## Décision

Rejouer les nouveaux achats du 4 janvier 2022 au 1er octobre 2026, 4 000 USD au départ en 2021, pilote inchangé, 8 et 18 pb par côté. À entrées imposées identiques à B29, exiger au moins 50 sorties modifiées, un bénéfice supplémentaire total positif et au moins 95 % des grands gagnants de B29 encore au-dessus du seuil. Sur chaque parcours autonome, exiger un solde final supérieur et un recul maximal intrajournalier non aggravé. Exiger aux deux tarifs un avantage significatif du rendement journalier face à B29. Tests E7 unilatéraux par blocs de 20 séances, 10 000 tirages et correction de Holm à 5 % sur les seize comparaisons. Sensibilités à 10 et 40 séances. Les diagnostics par année et sur les fenêtres de crise sont descriptifs. Aucun réglage après lecture des résultats, aucune activation automatique.
