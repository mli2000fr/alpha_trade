# E24 — Un modèle commun sur 3, 7 et 15 séances peut-il améliorer B29 ?

**Décision du 23 décembre 2026 — garder B29.** E24 termine à 11 943,70 $ contre 15 160,96 $ à 0,08 % de frais par côté. Le modèle commun fait mieux que les variantes fondées sur les seules données du jour ou sur un renforcement du rang LONG individuel. Il ne réduit pas les stops précoces au tarif habituel et capture huit grands gagnants de moins que B29. Aucune activation.

![Capital, période difficile et écarts de rendement entre E24 et B29](diagnostic/e24.png)

## Ce que l’on compare

Cette expérience adapte l’idée des horizons pondérés de [Trading-R1](https://arxiv.org/pdf/2509.11420#page=9) à des modèles LightGBM entraînés sur les archives locales. Elle ne fait intervenir ni modèle de langage ni apprentissage par renforcement.

À la clôture, le nouveau modèle classe les candidats à partir de cinq composantes de même poids.

1. Les probabilités de hausse nette à 3, 7 et 15 séances, pondérées à 30 %, 50 % et 20 %.
2. Le rendement prévu sur ces mêmes horizons corrigé de la volatilité passée.
3. La probabilité d’éviter le stop de 5 % pendant les trois premières séances.
4. La probabilité de conserver au moins 15 % nets à la sortie habituelle.
5. Le potentiel de rebond après une correction. Le titre a clôturé au moins 3 % sous son meilleur cours de clôture des cinq séances précédentes. On mesure alors la probabilité d’obtenir au moins 5 % nets après sept séances sans stop, comparée à sa fréquence historique sur les corrections.

Les variations futures servent à l’apprentissage et à l’évaluation. Chaque année, les modèles utilisent exclusivement les exemples dont l’ouverture T+16 était connue avant le 1er janvier. Les cibles directionnelles se mesurent d’ouverture à ouverture sans stop. Le portefeuille conserve la durée maximale habituelle de dix séances et les règles de sortie de B29. Prédire à quinze séances ne prolonge donc aucune position.

Les 70 modèles correspondent à sept cibles, deux jeux de variables et cinq années. L’apprentissage est commun aux titres. Il utilise les données Oracle, sans nom du titre ni variable issue du modèle LONG individuel. Les données du jour fournissent 9 variables, les trajectoires en fournissent 181, avec des historiques de 5, 10, 20 et 60 séances. L’apprentissage passe de 25 028 exemples sur 304 titres pour 2022 à 148 838 sur 728 titres pour 2026, hors restriction supplémentaire aux corrections pour le rebond.

**Portée du test.** On compare les scores sur les mêmes candidats Oracle, puis sur les sélections finales de B29. Dans les comptes, le filtre LONG existant reste en place. Seule la priorité change, avec 60 % du rang B29 et 40 % du nouveau rang lorsqu’un classement T3 existe. Le témoin « rang LONG » renforce ce score dans la priorité et diffère du B29 actuel. E24 ne teste donc pas le retrait complet du filtre par symbole.

[Protocole avant apprentissage](protocole.md) · [Détail des entraînements](fits.csv)

## Les comptes simulés

Capital initial de 4 000 $ en 2021. Après la période commune, les comptes valent 3 859,61 $ à 0,08 % et 3 686,93 $ à 0,18 % de frais par côté. Interventions du 4 janvier 2022 au 1er octobre 2026. Cinq places, même pilote, protection mixte, tailles et trésorerie recalculées sur chaque parcours.

| Priorité ajoutée | Solde à 0,08 % | Solde à 0,18 % | Recul maximal en séance à 0,08 % | Stops précoces à 0,08 % | Gains nets ≥ 15 % à 0,08 % |
|---|---:|---:|---:|---:|---:|
| **Aucune, B29** | **15 161 $** | **10 803 $** | −22,61 % | 30,68 % | 95 |
| Rang LONG individuel | 7 897 $ | 5 622 $ | −30,10 % | 33,33 % | 89 |
| Direction à 7 séances | 11 026 $ | 8 664 $ | −25,29 % | 31,58 % | 89 |
| Trois directions combinées | 12 903 $ | 9 355 $ | −30,43 % | 31,88 % | 91 |
| Rendement corrigé du risque | 9 768 $ | 7 227 $ | −26,88 % | 31,77 % | 86 |
| Réduction du risque de stop seule | 8 041 $ | 5 501 $ | −24,03 % | 31,25 % | 80 |
| Score complet, variables du jour | 9 153 $ | 6 234 $ | −29,11 % | 32,31 % | 87 |
| **E24 avec trajectoires** | **11 944 $** | **9 387 $** | −22,73 % | 30,78 % | 87 |

Au tarif habituel, les stops des trois premières séances concernent 265 des 861 positions clôturées pour E24 contre 262 sur 854 pour B29. L’exposition moyenne atteint 70,22 % contre 70,85 %. Au tarif élevé, le recul maximal d’E24 s’améliore à 24,50 % contre 25,54 % pour B29, mais le solde reste inférieur et le nombre de grands gains passe de 94 à 85.

[216 simulations principales](portfolios.csv) · [Résultats annuels](returns_Y.csv) · [Résultats trimestriels](returns_Q.csv)

## Le point sensible de fin 2024 et début 2025

| Période, comptes continus à 0,08 % | B29 | E24 |
|---|---:|---:|
| Décembre 2024 | −6,52 % | −4,35 % |
| Premier trimestre 2025 | −9,72 % | −0,56 % |
| Deuxième trimestre 2025 | +24,64 % | +14,64 % |
| Du 27 novembre 2024 au 8 avril 2025 | −20,57 % | −14,74 % |
| Du 8 avril au 30 juin 2025 | +32,32 % | +27,66 % |
| Ensemble du 27 novembre au 30 juin | +5,10 % | +8,84 % |

Les périodes se chevauchent. Les portefeuilles continus ont déjà des positions et des capitaux différents avant la baisse. Pour isoler cet effet, un contrôle complémentaire relance les deux stratégies depuis le même état B29, y compris les positions ouvertes, le pilote et les protections.

- Au premier trimestre 2025, E24 passe alors à −8,62 % contre −9,72 % pour B29. L’écart calculé avant arrondi tombe de 9,16 à 1,11 point.
- Sur la baisse du 27 novembre au 8 avril, E24 passe à −19,04 % contre −20,57 %. Sur le rebond, en repartant du même état au 8 avril, E24 atteint +24,59 % contre +32,32 %.
- Sur l’année 2025, E24 gagne 39,05 % contre 33,17 % en continu. Avec le même point de départ en janvier, E24 gagne 29,19 % contre 33,17 %. L’avantage annuel s’inverse.

E24 termine devant B29 sur 11 des 19 trimestres rejoués à départ identique à chaque tarif. Le quatrième trimestre 2026, limité à une séance, est exclu de ce décompte. L’historique continu favorise B29 en 2022, 2023 et 2024, et E24 en 2025 et sur la partie disponible de 2026.

[Fenêtres et positions](diagnostic/windows.csv) · [Reprises depuis le même portefeuille](diagnostic/sensitivity/common_starts.csv)

## Les trajectoires apportent-elles une information ?

Parmi 156 216 observations Oracle disposant d’un score LONG de 2022 à 2026, 153 321 sur 793 titres ont un historique valide et les résultats nécessaires. Sur les 9 472 sélections finales, 9 274 sont évaluables, dont 5 082 corrections. L’analyse prédictive exclut les données incomplètes ou non échues. Les simulations n’exigent jamais de connaître le résultat futur pour acheter.

L’AUC mesure la qualité du classement, avec 0,50 pour le hasard. Les colonnes de modèles communs utilisent la prévision dédiée à chaque cible. Le score individuel sert de référence de classement, inversé pour le risque de stop. Il n’a pas été entraîné pour chacune de ces cibles.

| Cible sur les sélections LONG | Score individuel | Modèle du jour | Modèle avec trajectoires |
|---|---:|---:|---:|
| Hausse à 3 séances | 0,511 | 0,511 | 0,505 |
| Hausse à 7 séances | 0,515 | 0,508 | 0,501 |
| Hausse à 15 séances | 0,527 | 0,505 | 0,507 |
| Stop précoce | 0,508 | 0,567 | 0,564 |
| Gain conservé ≥ 15 % | 0,502 | 0,539 | 0,562 |
| Rebond après correction | 0,495 | 0,526 | 0,512 |

Le modèle avec trajectoires distingue un peu mieux les grands gagnants. Les trois prévisions directionnelles restent proches du hasard. La corrélation des rangs entre rendement corrigé prévu et observé atteint seulement 0,0014. Le risque de stop prévu atteint 38,59 % contre 32,09 % observés sur les sélections.

Parmi les sélections du même jour, les titres en tête du score complet E24 rapportent en moyenne +0,83 % contre +0,22 % en queue, avec 31,06 % de stops précoces contre 32,95 %. Ce diagnostic compare environ un cinquième de chaque extrémité à poids égal par date, sur 1 084 séances exploitables. Sur tous les candidats Oracle avec score LONG, le même écart disparaît, avec +0,32 % contre +0,33 %. Les résultats ne justifient pas de supprimer le filtre individuel.

[Mesures par cible et période](diagnostic/metrics.csv) · [Comparaisons entre titres du même jour](diagnostic/ranks.csv)

## Pourquoi le compte finit derrière B29

À portefeuille B29 identique chaque matin, E24 change les achats à 192 dates. Sur les 189 dates évaluables au tarif habituel, les titres ajoutés rapportent +1,00 % en moyenne contre +0,18 % pour les titres écartés. Ce calcul standardisé donne le même poids à chaque date et ignore l’effet sur les achats suivants.

Dans les comptes autonomes, les achats diffèrent sur 573 dates. Sur les 95 grands gagnants de B29, E24 en manque 48, en conserve 47 et en trouve 40 autres. Les gains d’au moins 25 % passent de 21 à 19. Une substitution peut modifier les places occupées, la taille et la sélection des achats suivants.

[Substitutions](diagnostic/changes.csv) · [Détail par date](diagnostic/direct.csv) · [Gagnants conservés](diagnostic/retention.csv) · [Détail par titre](diagnostic/winners.csv)

## Contrôle des égalités et robustesse

Le premier calcul annoncé à 20 188,63 $ est invalidé. La moyenne de cinq rangs déjà divisés par l’effectif pouvait donner des valeurs différentes à des sommes mathématiquement égales. La correction additionne les rangs avant une division unique. Les 70 modèles réentraînés sont identiques octet par octet. Les écarts de score, au plus 2,23 × 10⁻¹⁶, modifiaient néanmoins 532 rangs sur 234 dates. Seules 643 entrées restent communes entre les deux parcours à 0,08 %. La version corrigée est la seule retenue. Un test dédié vérifie les égalités, même si les colonnes changent d’ordre.

Les contrôles complémentaires à 35 %, 40 % et 45 % de poids du rang E24 donnent respectivement 13 343 $, 11 944 $ et 11 290 $ au tarif habituel. Aucun ne dépasse B29. Les deux poids voisins sont des analyses de sensibilité après calcul et ne modifient pas le protocole.

Parmi 100 permutations du rang entre titres de la même date, 23 atteignent au moins le solde E24 au tarif habituel et 17 au tarif élevé, au-dessus du maximum autorisé de quatre. Aucun test de supériorité du rendement quotidien ne passe la correction de Holm sur les huit comparaisons, avec 10 000 tirages de blocs de 20 séances et contrôles à 10 et 40. Les périodes difficiles étaient connues et les mêmes archives ont servi à d’autres recherches.

[Audit des égalités](tie_audit.json) · [Poids voisins](diagnostic/sensitivity/weights.csv) · [Permutations](permutations.csv) · [Tests statistiques](bootstrap.csv)

## Reproduction

Les contrôles rechargent les 70 modèles, vérifient les prédictions annuelles et rapprochent les flux de 13 904 positions clôturées en comptant les variantes principales. Les courbes B29 sont reproduites aux deux tarifs. Les prix intrajournaliers sont partiellement complétés par des données journalières. Aucun ordre transmis, aucune modification du pipeline et aucune collecte externe.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e24_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e24_review
.\.venv\Scripts\python.exe -m scripts.research.us_e24_sensitivity
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e24_horizons.py
~~~

Archives corrigées dans `artifacts/research/us_e24_horizons/20261223-v2`. Premier calcul conservé pour audit dans `20261223-v1`, avec sources et rapport de calcul sous `first_run`.

[Manifeste](manifest.json) · [Contrôles du diagnostic](diagnostic/checks.json) · [Contrôles de sensibilité](diagnostic/sensitivity/checks.json)
