# E43 — Deux tailles pour les achats LONG

**27 décembre 2026 · Conserver E42 comme point de comparaison et B29 comme référence.** Avec les frais habituels, E43 termine 7 794 $ devant E42 sur le rejeu de janvier 2023 à octobre 2026. À frais élevés, elle termine 6 589 $ derrière. E42 limite davantage les pertes pendant la baisse étudiée. L’expérience ne confirme donc pas qu’on puisse supprimer la taille intermédiaire sans perdre en protection.

## Une seule différence avec E42

Pour un achat prévu de 10 000 $, E43 investit 5 000 $ si le signal appartient au groupe le plus risqué et 10 000 $ dans les autres cas. Le solde reste disponible. Sur les 657 propositions du pilote B29, E43 conserve les 82 réductions de moitié d’[E42](../us_e42_risque_20261227/README.md) et rétablit à 100 % les 105 achats qu’E42 réduisait à 75 %. Les 470 autres propositions sont inchangées. Aucun remplacement ni modification des sorties.

Le [protocole](protocole.md) reprend les deux modèles et les 43 variables d’E42. Le seuil fort est le 90ᵉ centile du score de prudence calculé sur l’apprentissage de chaque trimestre. La proportion effective d’alertes varie ensuite. Les [18 apprentissages](training.csv) n’utilisent que les résultats disponibles avant le trimestre. Les 7 660 scores historiques E42 ont été reproduits à 10⁻¹² près. Les 1 339 scores supplémentaires portent sur 2022. Voir les [prévisions](choices.csv) et les [propositions](proposals.csv).

## Comparaison principale

Les comptes ont 100 000 $ en 2021 et suivent B29 jusqu’à la clôture du 3 janvier 2023. Ils partent alors avec les mêmes positions et 124 249 $ à frais habituels, ou 111 147 $ à frais élevés. Les 939 séances suivantes vont jusqu’au 1ᵉʳ octobre 2026. Les soldes finaux de la variante à deux tailles étaient déjà connus après E42.

| Mesure | B29 | E42 | E43 |
|---|---:|---:|---:|
| Capital final à 0,08 % par côté | 380 035 $ | 422 200 $ | **429 994 $** |
| Recul maximal en séance | −23,34 % | **−20,57 %** | −20,63 % |
| Exposition moyenne | 73,51 % | 67,94 % | 70,44 % |
| Pertes cumulées sur les positions clôturées | 913 467 $ | **821 792 $** | 876 245 $ |
| Gains cumulés sur les positions clôturées | 1 152 110 $ | 1 104 176 $ | **1 166 452 $** |
| Gains des 65 grands gagnants de B29 | 600 077 $ | 582 522 $ | **607 428 $** |
| Frais de transaction | 48 454 $ | 44 591 $ | 47 375 $ |
| Capital final à 0,18 % par côté | 270 525 $ | **314 437 $** | 307 848 $ |
| Recul maximal en séance à 0,18 % | −25,71 % | **−22,14 %** | −22,77 % |

Aux frais habituels, les trois variantes exécutent les 656 mêmes achats dont 652 clôturés. Les 65 grands gagnants de B29, identifiés par date d’achat et symbole avec un gain net d’au moins 15 %, restent de grands gagnants. Les montants diffèrent puisque le capital disponible, les protections et les quantités évoluent. Par rapport à E42, E43 gagne 62 276 $ de plus sur les positions gagnantes mais perd aussi 54 453 $ de plus sur les perdantes. Les montants cumulés sont réinvestis au fil du temps. Le solde tient aussi compte des positions ouvertes et des autres mouvements du compte.

**Du 27 novembre 2024 au 4 avril 2025**, les trois comptes repartent exactement du portefeuille B29 du 27 novembre. E43 réduit neuf propositions sur 76, E42 en réduit 21. À frais habituels, B29 perd 20,43 %, E42 perd 17,67 % et E43 perd 18,47 %. À frais élevés, les pertes atteignent respectivement 22,33 %, 19,20 % et 19,34 %. Les écarts sont calculés avant arrondi. Voir les [résultats détaillés](accounts.csv).

## Que change un départ en avril 2022 ?

L’expérience ajoute les trois derniers trimestres de signaux de 2022 à la comparaison. L’apprentissage débute en janvier 2022 avec 398 résultats arrivés à échéance sur 34 titres pour le premier modèle, puis 828 et 1 201 résultats. Le modèle a donc peu d’exemples au début. Sur 150 propositions supplémentaires, E43 en réduit 17 et E42 en réduit 41.

| Comparaison à partir du 1ᵉʳ avril 2022 | B29 | E42 | E43 |
|---|---:|---:|---:|
| Capital initial à 0,08 % | 105 709 $ | 105 709 $ | 105 709 $ |
| Au 3 janvier 2023 à 0,08 % | 124 249 $ | 124 274 $ | **124 692 $** |
| Au 1ᵉʳ octobre 2026 à 0,08 %, sans interruption | 380 035 $ | 398 570 $ | **409 387 $** |
| Au 3 janvier 2023 à 0,18 % | 111 147 $ | 111 743 $ | **111 771 $** |
| Au 1ᵉʳ octobre 2026 à 0,18 %, sans interruption | 270 525 $ | **298 183 $** | 292 472 $ |

L’avance finale d’E43 sur B29 à 0,08 % passe de **49 959 $ à 29 351 $** quand les décisions commencent en avril 2022. Les cinq positions détenues au 3 janvier 2023 ont les mêmes symboles mais des quantités différentes. Par exemple, le signal STAA de décembre est réduit de moitié dans le compte continu. À la vente du 18 janvier, les 224 actions rapportent 5 555 $ contre 11 160 $ pour les 450 actions héritées de B29 dans le rejeu principal. Le capital disponible pour la suite change dès les premières séances. Voir les [positions à la jonction des deux périodes](carry.csv).

## La date de départ compte

Chaque fenêtre démarre au début d’un trimestre avec le même compte B29 pour les trois variantes, positions et protections comprises. Les dernières opérations d’un trimestre de signaux sont exécutées à l’ouverture suivante. Les fenêtres longues se chevauchent et ne représentent donc pas des essais indépendants.

![Écart de rendement d’E43 face à B29 et E42 selon le trimestre de départ](e43.png)

| Durée | E43 devant B29 à 0,08 % | E43 devant E42 à 0,08 % | E43 devant B29 à 0,18 % | E43 devant E42 à 0,18 % |
|---|---:|---:|---:|---:|
| Un trimestre | 9/18 | 11/18 | 9/18 | 9/18 |
| Deux trimestres | 10/17 | 11/17 | 10/17 | 8/17 |
| Quatre trimestres | 9/15 | 8/15 | 10/15 | 5/15 |

Face à E42 sur quatre trimestres, l’écart médian est de +0,18 point aux frais habituels et de −0,54 point aux frais élevés. Aux frais habituels, E42 devance E43 sur les six fenêtres annuelles commençant entre avril 2024 et juillet 2025 inclus. Les [fenêtres](windows.csv) détaillent chaque comparaison. Le [bilan](stability.csv) distingue victoires, égalités et défaites.

## L’avantage dépend-il de quelques titres ?

On rétablit les décisions d’un témoin sur chaque titre à tour de rôle puis sur les cinq titres les plus favorables à E43 ensemble. Les titres restent dans le portefeuille. Les cinq noms sont choisis après calcul, séparément par témoin et tarif. Il s’agit d’un test de sensibilité.

| Témoin et frais | Avance initiale d’E43 | Avance après rétablissement des cinq titres |
|---|---:|---:|
| B29 à 0,08 % | +49 959 $ | +18 416 $ |
| B29 à 0,18 % | +37 323 $ | +15 992 $ |
| E42 à 0,08 % | +7 794 $ | **−12 685 $** |
| E42 à 0,18 % | −6 589 $ | −23 113 $ |

À 0,08 %, rétablir les achats à 75 % d’E42 pour KURA, WDC, BVN, IRTC et XENE suffit à inverser le classement. Rétablir uniquement les décisions E42 du quatrième trimestre 2023 donne aussi un retard de 1 080 $. Voir les [314 rejeux de sensibilité](restored.csv).

## Décision et limites

Sur 10 000 rééchantillonnages des écarts quotidiens par blocs de 20 séances à frais habituels, la valeur p brute face à B29 est de 0,037. Après correction de Holm pour les deux comparaisons, elle atteint **0,073 face à B29 et 0,254 face à E42**. Les deux valeurs dépassent 0,05. Les [tests](tests.csv) incluent des blocs de 10 et 40 séances. La correction ne couvre pas la sélection de la variante après lecture d’E42. Le [bilan des critères](manifest.json) ne valide pas la simplification.

L’extension 2022 est historique et avait déjà alimenté les recherches. L’archive compatible B29 se termine le 1ᵉʳ octobre 2026. Les 46 dates de signaux ultérieures du [rejeu de décembre](../../../scripts/research/us_b_dec04_retrospective_20261208.py) emploient des poids ou calibrations appris avec des données de la période. Elles sont exclues. Les signaux virtuels disponibles en décembre ne fournissent pas la série complète nécessaire. Sur la période principale, le simulateur emploie des cours quotidiens pour 676 observations sur 4 833 lorsque les données en séance manquent.

Pour une validation indépendante, le protocole réserve les quatre trimestres de signaux de 2027 sans modifier les seuils. Ce suivi reste à réaliser. Aucune modification du batch, de l’IHM, des tâches planifiées, des portefeuilles virtuels ou des ordres Alpaca.

## Reproduction locale

Les archives de recherche antérieures sont nécessaires. Les ordres, courbes et empreintes des entrées sont dans `artifacts/research/us_e43_deux_tailles/20261227-v1`. À la racine du projet, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e43_deux_tailles
.\.venv\Scripts\python.exe -m scripts.research.us_e43_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e43_review
.\.venv\Scripts\python.exe -m pytest -o addopts= -q --no-cov --tb=short tests/test_us_e43_deux_tailles.py tests/test_us_e42_risque.py tests/test_us_e41_tailles.py tests/test_us_e40_degradation.py tests/test_us_e39_sensitivity.py tests/test_us_e19_rotation.py tests/test_us_e8_collectif.py tests/test_us_e2_capacity.py tests/test_us_e1_b29.py
```
