# P2 — Comparaison contre des ordres d’achat aléatoires

**Conclusion du 13 décembre 2026.** Sur les candidats de B, le reclassement par espérance de gain présente un avantage historique de rendement sur l’ordre aléatoire. Le taux de réussite et la maîtrise du risque sont moins convaincants. L’avantage particulier de T3 sur T0 n’est pas établi. Conserver les deux en recherche, sans modification de production.

## Ce que mesure le test

Les modèles annuels Oracle H10 et LONG par titre B ont déjà sélectionné la liste de chaque séance. Le tirage change seulement l’ordre d’examen des achats. Le capital étant limité, changer le premier achat peut empêcher les suivants et changer les positions des jours ultérieurs. Le test ne mesure ni la pertinence d’Oracle contre l’univers complet, ni la valeur du choix des dix titres par le modèle LONG.

B garde l’ordre LONG par titre. T0 classe les mêmes candidats par espérance nette décroissante. [T3](us_b_marginal_20261213.md) ajuste le rang des espérances positives selon le risque de baisse supplémentaire lié au portefeuille. Deux comparaisons ont été définies avant calcul.

- Mélange complet des candidats de chaque séance où l’espérance est connue. Au moins deux ordres possibles sur 1 355 séances.
- Mélange des seuls candidats à espérance strictement positive. Les espérances nulles ou négatives restent derrière eux, dans leur ordre d’origine. Au moins deux candidats positifs sur 973 séances. Cette comparaison conserve donc aussi le tri des non-positifs.

## Résultats à 4 000 $

Les lignes de tirage présentent des médianes calculées séparément sur 1 000 portefeuilles. Les colonnes de fréquence sont les proportions de tirages atteignant ou dépassant la référence, égalité comprise. Pour la comparaison conjointe, le même tirage doit au moins égaler le rendement avec une perte maximale moins profonde ou égale.

| Profil | Cumul | DD max intraday | Gagnants | Exposition moyenne |
|---|---:|---:|---:|---:|
| Mélange complet | +188,41 % | −40,27 % | 36,60 % | 87,90 % |
| Mélange des positifs | +218,54 % | −37,95 % | 36,57 % | 88,13 % |
| B | +297,35 % | −40,99 % | 37,63 % | 87,63 % |
| T0 | +364,60 % | −38,60 % | 36,02 % | 87,81 % |
| T3 | +372,93 % | −34,36 % | 35,95 % | 88,49 % |

| Référence | Rendement, complet | Rendement et DD, complet | Rendement, positifs | Rendement et DD, positifs |
|---|---:|---:|---:|---:|
| B | 15,0 % | 10,9 % | 21,1 % | 19,5 % |
| T0 | 5,9 % | 3,3 % | 10,1 % | 8,0 % |
| T3 | 5,1 % | 1,0 % | 9,0 % | 2,5 % |

Pour T3, la fréquence de 5,1 % correspond à 51 tirages sur 1 000. L’intervalle de Wilson à 95 % lié au nombre de tirages va de 3,9 % à 6,6 %. Pour le mélange des positifs, il va de 7,4 % à 10,9 %. Ces intervalles mesurent la précision de la simulation sur l’historique fixé. Ils ne mesurent pas la probabilité de surperformance future. Le rendement du 95e centile du mélange complet atteint +374,84 %. Le taux gagnant de T3 est atteint ou dépassé par 800 tirages complets sur 1 000.

![Courbes et fréquences de dépassement](../../artifacts/research/us_p2_random_ranks/20261213-v1/comparison.png)

## Sensibilité aux capitaux

| Départ | Rendement T0 | Rendement T3 | Médiane complète | Médiane positifs | Part ≥ T0 complet | Part ≥ T3 complet | Part ≥ T0 positifs | Part ≥ T3 positifs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 000 $ | +178,32 % | +224,19 % | +188,07 % | +214,95 % | 56,8 % | 34,2 % | 68,7 % | 45,8 % |
| 4 000 $ | +364,60 % | +372,93 % | +188,41 % | +218,54 % | 5,9 % | 5,1 % | 10,1 % | 9,0 % |
| 6 000 $ | +211,12 % | +184,45 % | +184,95 % | +216,76 % | 39,5 % | 50,2 % | 52,9 % | 64,5 % |
| 8 000 $ | +401,88 % | +340,35 % | +182,54 % | +218,82 % | 4,3 % | 7,8 % | 5,8 % | 13,6 % |
| 10 000 $ | +385,98 % | +353,40 % | +184,64 % | +217,07 % | 5,9 % | 8,6 % | 6,2 % | 10,6 % |

**Agrégation appariée.** Chaque tirage est identique aux cinq capitaux. Pour chaque tirage, on calcule le rendement médian des cinq montants. On le compare au rendement médian de chaque profil. Le nombre d’expériences aléatoires reste 1 000 par règle. T0 atteint +364,60 %, T3 +340,35 % et B +205,38 %. Parmi les mélanges complets, 27, 39 et 388 tirages respectivement font au moins aussi bien. Parmi les mélanges des positifs, les nombres sont de 39, 61 et 571.

Le DD médian de T3 est de −38,43 %, contre −40,82 % pour T0. Parmi les tirages limités aux positifs, 54,3 % font au moins aussi bien que T3 en DD médian et 83,5 % font au moins aussi bien que T0. Aucun des 10 000 portefeuilles aléatoires n’a maintenu sa perte maximale sous 25 %. Le problème du drawdown subsiste.

## Validation et limites

- Du 4 janvier 2021 au 1er octobre 2026, 1 443 séances et 10 492 candidatures, avec 44 signaux de transition annuelle conservant l’ordre initial faute d’espérance. La même clé aléatoire par date et candidat est utilisée pour les deux règles et les cinq montants. Générateur PCG64, graine composée de 20261213 et de l’indice du tirage entre 0 et 999.
- Recalcul de chaque portefeuille, achats en actions entières à l’ouverture J+1, minimum 50 $, poids maximal par titre 20 %, risque de 1,25 %, exposition à l’achat limitée à 1×. Limites de répétition et d’exclusion après pertes conservées. SL 5 %, sans TP ni trailing, sortie open11. Frais de 0,08 % par côté, intérêts débiteurs de 6,5 % annualisés, positions finales valorisées. Aucun appel de courtier ou de LLM.
- Vérification des quinze témoins contre les archives ou le simulateur de recherche Python. Dix contrôles complémentaires sur des tirages aléatoires, dont les tirages médians et extrêmes à 4 000 $. Comparaison des achats, prix, quantités, dates de sortie et valorisations à cinq minutes. Contrôles des avoirs restants, des soldes et de la composition des rendements annuels.
- Univers rétrospectif, multiples essais sur les mêmes années, hypothèse d’exécution à l’ouverture, couverture intraday partielle et valorisation journalière de remplacement. Les fréquences sont descriptives et conditionnelles aux dates et aux listes existantes. La comparaison conjointe compte les tirages qui dominent les deux métriques. Elle ne constitue pas un test de significativité corrigé des expériences antérieures.

## Fichiers et reproduction

[Plan figé](../../artifacts/research/us_p2_random_ranks/20261213-v1/plan.json) · [Témoins](../../artifacts/research/us_p2_random_ranks/20261213-v1/controls.csv) · [Fréquences](../../artifacts/research/us_p2_random_ranks/20261213-v1/comparison.csv) · [Quantiles](../../artifacts/research/us_p2_random_ranks/20261213-v1/distributions.csv) · [10 000 simulations et rendements annuels](../../artifacts/research/us_p2_random_ranks/20261213-v1/trials.csv) · [Vérifications](../../artifacts/research/us_p2_random_ranks/20261213-v1/validation.json).

Dans le CSV de comparaison, initial=0 désigne la médiane des cinq capitaux. La fréquence brute est rate_ge. La fréquence corrigée est (nombre de dépassements ou égalités + 1) / 1 001. Les colonnes annuelles reflètent le parcours continu du portefeuille, avec 2026 partielle.

Pour reproduire dans un nouveau dossier, changer la version de OUT dans le [plan](../../scripts/research/us_p2_random_ranks_20261213_plan.py), puis exécuter le plan, les [replays](../../scripts/research/us_p2_random_ranks_20261213.py) et le [rapport](../../scripts/research/us_p2_random_ranks_20261213_report.py).

```powershell
.venv/Scripts/python.exe -m scripts.research.us_p2_random_ranks_20261213_plan
.venv/Scripts/python.exe -m scripts.research.us_p2_random_ranks_20261213
.venv/Scripts/python.exe -m scripts.research.us_p2_random_ranks_20261213_report
```
