# Comparaison des profils du pilote US — 14 décembre 2026

**Décision proposée pour le PAPER** — P4 pour privilégier la maîtrise du drawdown, P1-A comme témoin. P2 brut reste un candidat à observer en parallèle. Configuration inchangée.

## Périmètre

Du 4 janvier 2021 au 1ᵉʳ octobre 2026, 1 443 séances, capital continu, actions entières, achats à l’ouverture suivante, SL 5 %, sans TP ni trailing, sortie open11. Les DD utilisent les valorisations intraday disponibles avec repli journalier possible. La couverture incomplète peut masquer des creux. Les simulations n’utilisent pas GPT. L’étape de validation GPT configurée dans le batch peut donc conduire à des résultats différents.

B est la sélection commune Oracle H10 puis modèle par titre. Son [témoin historique](us_b_ev_capital_20261212.md) à 4 000 $ et 8 points de base par côté donne +297,35 % et −40,99 % de DD, avec un autre nombre maximal de positions. Il sert de repère externe. La grille porte sur le pilote à cinq places avec espérance de gain et classement T3.

- Trois façons de dimensionner les ordres du compte, T3 à 100 % du poids du pilote, P1-A selon le recul intraday ou P1-B selon trois risques.
- Quatre options indépendantes. La pénalité P3-B sur la durée perdante s’applique aux espérances positives avant T3. Le classement P2 brut peut se combiner au rang T3. La modulation des montants P2 multiplie le coefficient par 1 + 0,20 × score P2 sans dépasser le poids du pilote. Enfin, la dégradation individuelle P4 peut diviser la nouvelle cible par deux.
- 3 × 16 = 48 combinaisons. Cinq capitaux initiaux de 2 000 à 10 000 $ par pas de 2 000 $. Deux forfaits de 8 et 18 points de base par côté et un scénario de [coûts variables P5](us_p5_execution_costs_20261214.md). Les montants sont recalculés pour le compte, le pilote à 100 000 $ garde ses frais de référence. 720 simulations, dont 90 contrôles appariés avec les archives P3. Les références T3 et P1-B à 4 000 $ sont également vérifiées.

## Résultats à 4 000 $ et 8 points de base par côté

| Profil | Rendement | DD max | 2026 au 01/10 | Pire DD des 15 scénarios |
|---|---:|---:|---:|---:|
| P1-A | +231,50 % | −27,33 % | +26,07 % | −32,57 % |
| P4, soit P1-A + dégradation | +232,44 % | −24,26 % | +28,61 % | −28,25 % |
| P2 brut, soit P1-A + classement et montants P2 | +334,82 % | −25,33 % | +0,15 % | −30,58 % |
| P2 brut + dégradation P4 | +288,55 % | −23,88 % | +1,08 % | −28,76 % |
| T3 + classement P2 seul | +457,93 % | −29,95 % | +1,33 % | −35,61 % |
| P1-B + classement P2 + dégradation P4 | +211,74 % | −19,80 % | −4,18 % | −24,72 % |
| P1-A + durée perdante P3-B | +289,01 % | −29,70 % | +18,75 % | −32,63 % |

Dans la grille de 720 replays, aucune combinaison ne dépasse P2 brut en rendement tout en conservant un DD au moins aussi bon sur le même scénario. 24 combinaisons restent dans les 30 % de DD sur les 15 scénarios. Parmi ces 24, P2 brut + dégradation P4 donne le rendement le plus élevé à 4 000 $ et 8 points de base.

Un contrôle supplémentaire fait varier uniquement la façon de départager les ex æquo du score P2. Le pilote et le compte sont recalculés pour 24 permutations sur quatre profils, soit 96 replays. T3 + classement P2 atteint une médiane de +306,45 % avec un DD médian de −32,11 % et un pire DD de −41,14 %. P2 brut + dégradation P4 donne +219,04 % et −26,19 % en médiane avec un pire DD de −34,66 %. Ces contrôles s’ajoutent aux 15 scénarios de chaque profil. Le meilleur chiffre de la grille reste exploratoire. Les mêmes années ont servi à de multiples recherches.

[Tableau français des 48 profils](../../artifacts/research/us_pilot_cross/20261214-v1/comparatif-48.csv) · [720 résultats](../../artifacts/research/us_pilot_cross/20261214-v1/results.csv) · [96 variantes des ex æquo](../../artifacts/research/us_pilot_cross/20261214-v1/ties.csv) · [Capitaux en clôture](../../artifacts/research/us_pilot_cross/20261214-v1/curves.csv)

Reproduction depuis la racine du projet avec les archives [P3](us_p3_holding_time_20261214.md), [P2](us_p2_joint_20261214.md) et [P4](us_p4_signal_decay_20261214.md).

```powershell
.venv/Scripts/python.exe -B -u -m scripts.research.us_pilot_cross_20261214
.venv/Scripts/python.exe -B -u -m scripts.research.us_pilot_cross_20261214_ties
```

