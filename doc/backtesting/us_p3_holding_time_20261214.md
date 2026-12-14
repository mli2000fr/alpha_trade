# P3 — Durée d’immobilisation

Étude du 14 décembre 2026. **Conserver les témoins.** Privilégier un gain par séance détériore les trois profils. La pénalité portant sur les seules positions perdantes mérite une observation ultérieure sur P1-A, avec un risque accru. Aucune intégration dans le batch ou dans les comptes virtuels.

## Hypothèse et protocole

Le [plan de test](../../artifacts/research/us_p3_holding_time/20261214-v1/plan.json) fixe deux règles avant les replays. Les deux conservent les candidats Oracle H10 et le filtre B par titre, le classement par espérance de rendement net, la gestion du risque marginal T3 et les règles de chaque [profil P1-A et P4](us_p4_signal_decay_20261214.md) ou [P2 brut](us_p2_joint_20261214.md). Seul le calcul de la priorité change. Le classement du pilote, les ouvertures et les poids ultérieurs sont recalculés dans chaque variante.

- **Durée totale** — Pour une espérance positive, diviser cette espérance par le nombre prévu de séances occupées. Une sortie par stop à la première séance vaut 1. Une sortie à l’ouverture de la 11ᵉ séance vaut 10. Les séances sont comptées en unités entières, y compris celle du stop.
- **Durée perdante** — Diviser l’espérance positive par 1 + le nombre attendu de séances occupées par une position qui finira à perte ou à l’équilibre. La cible historique vaut zéro si le résultat est positif et toute la durée sinon. Une position gagnante peut avoir des journées rouges sans être pénalisée.
- Les espérances négatives ou nulles restent inchangées. T3 s’applique ensuite. La combinaison avec P2 et les réductions P4 restent celles des témoins. Aucun raccourcissement forcé des détentions.

Deux régressions LightGBM par année, 80 arbres, profondeur 3, 30 variables du modèle d’espérance, mutualisées sur les titres du TOP10 % Oracle hors échantillon de l’apprentissage. Les 126 dernières dates de signaux historiques sont réservées à la validation. Le calcul du stop utilise des cours journaliers ajustés et les contrôles de continuité du modèle directionnel. Même en cas de stop précoce, la cible n’est disponible qu’à l’ouverture de la 11ᵉ séance. Les dates dont la cible empiète sur la validation sont retirées. Les prédictions sont ensuite utilisées sur les seuls candidats B. Chaque [répertoire annuel](../../artifacts/research/us_p3_holding_time/20261214-v1) contient les modèles, les prévisions et un bilan avec dates, variables et empreintes.

| Année | Début des exemples | Dernier résultat d’apprentissage | Dernier résultat de validation | Exemples d’apprentissage | Prévisions B |
|---|---|---|---|---:|---:|
| 2021 | 05/07/2016 | 03/01/2020 | 21/07/2020 | 152 412 | 1 007 |
| 2022 | 05/07/2017 | 04/01/2021 | 21/07/2021 | 153 061 | 1 804 |
| 2023 | 05/07/2018 | 03/01/2022 | 21/07/2022 | 153 452 | 817 |
| 2024 | 08/07/2019 | 04/01/2023 | 24/07/2023 | 154 245 | 2 510 |
| 2025 | 06/07/2020 | 04/01/2024 | 23/07/2024 | 154 660 | 2 440 |
| 2026 | 02/07/2021 | 03/01/2025 | 24/07/2025 | 155 179 | 1 870 |

## Comparaison

Du 4 janvier 2021 au 1ᵉʳ octobre 2026, 1 443 séances, 4 000 $ au départ sans remise à zéro annuelle. Pilote de 100 000 $ avec cinq places, compte en actions entières, plafond de 20 % par titre, entrée à l’ouverture suivante, SL 5 %, sans TP ni trailing, sortie à l’ouverture de la 11ᵉ séance. Frais de 0,08 % par achat et vente. Les positions ouvertes sont valorisées à la dernière clôture. Les DD maximaux incluent les mouvements intraday disponibles. Le recours aux prix journaliers lorsque les bougies manquent peut sous-estimer les pertes. Aucun GPT.

| Profil | Classement | Capital final | Rendement | DD max | Gagnants | Clôturés | Durée moyenne |
|---|---|---:|---:|---:|---:|---:|---:|
| P1-A | Témoin | 13 259,82 $ | +231,50 % | −27,33 % | 36,98 % | 1 060 | 6,39 |
| P1-A | Durée totale | 11 436,67 $ | +185,92 % | −33,31 % | 37,22 % | 1 064 | 6,36 |
| P1-A | Durée perdante | 15 560,38 $ | +289,01 % | −29,70 % | 37,59 % | 1 056 | 6,42 |
| P4 | Témoin | 13 297,56 $ | +232,44 % | −24,26 % | 36,96 % | 1 058 | 6,39 |
| P4 | Durée totale | 10 785,48 $ | +169,64 % | −30,86 % | 37,19 % | 1 062 | 6,36 |
| P4 | Durée perdante | 14 284,72 $ | +257,12 % | −27,26 % | 37,57 % | 1 054 | 6,42 |
| P2 brut | Témoin | 17 392,69 $ | +334,82 % | −25,33 % | 38,78 % | 1 034 | 6,56 |
| P2 brut | Durée totale | 12 751,40 $ | +218,78 % | −27,07 % | 37,37 % | 1 049 | 6,48 |
| P2 brut | Durée perdante | 15 046,56 $ | +276,16 % | −24,36 % | 37,74 % | 1 044 | 6,50 |

![Comparaison des capitaux et des drawdowns de clôture](../../artifacts/research/us_p3_holding_time/20261214-v1/comparaison.png)

## Ce que les modèles distinguent

Sur 10 492 signaux, 44 à la frontière des années restent neutres comme dans les témoins. Les modèles ont produit 10 448 prévisions par cible, dont 10 348 avec un parcours complet. L’erreur absolue moyenne de la durée totale atteint 3,37 séances. L’erreur quadratique moyenne sous racine passe de 3,70 avec la moyenne historique à 3,61. La corrélation de rang est de 0,103. Pour la durée perdante, elle vaut 0,019 et l’erreur de 3,167 séances est pratiquement identique à la référence constante.

Le cinquième des candidats prédits les plus courts atteint le stop en deux séances dans 33,19 % des cas, contre 18,94 % pour le cinquième le plus long. Les gagnants des témoins occupent dix séances en moyenne. La vitesse de rotation peut donc favoriser des stops rapides. Le classement par durée perdante change aussi quels titres occupent les cinq places. Seuls 819 achats clôturés correspondent au même titre et à la même entrée entre P1-A et cette variante. Le gain de rendement de P1-A intervient avec une durée moyenne légèrement plus longue.

## Robustesse et décision

Le critère fixé exigeait un rendement supérieur sans aggravation du DD à 4 000 $ et pour au moins quatre capitaux sur cinq, aux deux niveaux de frais. Les 30 témoins ont retrouvé les chiffres archivés. **Aucune des 60 comparaisons** contre ces témoins ne remplit conjointement les deux objectifs. Il en va de même des 30 comparaisons supplémentaires sur les 45 simulations aux [coûts variables P5](us_p5_execution_costs_20261214.md). Les trajectoires partagent les mêmes données et ne sont pas indépendantes.

Sur P1-A, la durée perdante augmente le rendement pour les cinq capitaux de 2 000 à 10 000 $ avec les deux forfaits, et creuse le DD dans les dix cas. À 4 000 $ et 18 points de base, +162,39 % et −30,85 % contre +125,77 % et −30,71 %. Avec P5, +276,65 % et −29,62 % contre +226,81 % et −27,73 %. Sur le forfait de 8 points de base, la variante dépasse le témoin en 2021–2024 et reste derrière en 2025 et 2026 partiel.

Contrôle exploratoire ajouté ensuite sur cette variante. Pour chaque séance, redistribuer les prévisions de durée perdante au hasard entre les candidats B, conserver les autres scores, reconstruire le pilote puis le compte. Sur 100 répétitions à 4 000 $, le rendement médian est de +219,73 %. Cinq tirages font au moins aussi bien que la variante sur les deux métriques. Ce constat est descriptif, car la variante a été choisie après observation et plusieurs expériences ont porté sur ces années. Une confirmation sur de nouvelles séances serait nécessaire.

## Fichiers et reproduction

[Résultats principaux](../../artifacts/research/us_p3_holding_time/20261214-v1/results.csv) · [Détail annuel](../../artifacts/research/us_p3_holding_time/20261214-v1/annual.csv) · [Coûts P5](../../artifacts/research/us_p3_holding_time/20261214-v1/variable-costs.csv) · [Diagnostic des prévisions](../../artifacts/research/us_p3_holding_time/20261214-v1/accuracy.csv) · [Permutations](../../artifacts/research/us_p3_holding_time/20261214-v1/placebos.csv)

Depuis la racine du projet, en conservant les archives de prix, de B, des modèles d’espérance, de P2 et P4.

```powershell
.venv/Scripts/python.exe -B -u -m scripts.research.us_p3_holding_time_20261214
.venv/Scripts/python.exe -B -u -m scripts.research.us_p3_holding_time_20261214_replay
.venv/Scripts/python.exe -B -u -m scripts.research.us_p3_holding_time_20261214_placebo
.venv/Scripts/python.exe -B -u -m scripts.research.us_p3_holding_time_20261214_chart
```

