# Stabilité des portefeuilles T0, T3 et C2 selon le capital initial

Étude du 13 décembre 2026, sur les séances du 4 janvier 2021 au 1er octobre 2026 inclus. Les simulations n’ont aucune incidence sur les comptes et le pipeline.

**T3 avec un portefeuille pilote limité à cinq positions** offre le compromis le plus intéressant de cette série pour stabiliser les achats en actions entières. Le rendement médian baisse de 31,73 points et le pire drawdown observé s’améliore de 10,41 points. Le risque reste important. Même le meilleur drawdown de cette variante est de −33,56 %, au-delà de l’objectif historique de 30 %. Le portefeuille pilote limité à 20 positions, hypothèse principale, resserre encore la dispersion des rendements avec un coût de performance supérieur.

![Rendement et drawdown par capital initial](../../artifacts/research/us_capital_stability/20261213-v1/comparison.png)

## Ce que change un dollar

Le 22 février 2022 à l’ouverture, les comptes T3 initialisés à 5 999, 6 000 et 6 001 $ ont respectivement 60,55, 61,74 et 60,34 $ disponibles après les achats précédents. Aucun dividende ni vente à l’ouverture ce jour-là. Le compte du milieu peut acheter cinq actions PBT à 12,30 $ pour 61,50 $. Les deux autres peuvent acheter quatre actions pour 49,20 $, sous le minimum de 50 $. C’est la première divergence de titres. Ensuite les stops, les fonds disponibles, les positions en cours et le classement T3 peuvent tous diverger. La performance ne peut donc pas être attribuée au seul résultat de PBT.

| Rendement cumulé | 5 999 $ | 6 000 $ | 6 001 $ |
|---|---:|---:|---:|
| T3 initial | +426,51 % | +184,45 % | +346,83 % |
| T3 avec pilote, cinq positions | +285,12 % | +286,40 % | +286,34 % |
| C2 initial | +247,25 % | +376,61 % | +247,13 % |
| C2 avec pilote, cinq positions | +225,97 % | +225,97 % | +225,92 % |

Pour C2, les comptes voisins achètent une action AAP à 52,33 $ le 24 novembre 2023, alors que le compte à 6 000 $ dispose de 39,51 $. Avec le pilote à cinq positions, les trois comptes reproduisent les mêmes 1 066 achats pour T3 et les mêmes 728 achats pour C2. Les quantités continuent de dépendre de chaque solde.

## Comparaison des six règles sur T3

Les médianes de rendement, de drawdown maximal intraday, de taux gagnant net sur trades clôturés et d’exposition sont calculées séparément sur 45 montants. Le pire DD est le creux le plus profond parmi les 45 simulations.

| Règle | Rendement médian | Minimum à maximum | DD médian | Pire DD | Gagnants | Exposition |
|---|---:|---:|---:|---:|---:|---:|
| Initiale | +319,32 % | +87,21 à +477,51 % | −38,63 % | −45,87 % | 36,38 % | 88,47 % |
| Fractions, minimum 50 $ | +372,08 % | +229,22 à +470,29 % | −42,32 % | −43,02 % | 36,76 % | 89,09 % |
| Cinq positions maximum | +180,04 % | +163,30 à +414,23 % | −41,90 % | −42,50 % | 35,90 % | 87,78 % |
| Minimum de 5 % du capital | +286,12 % | +153,88 à +515,25 % | −35,81 % | −48,52 % | 36,57 % | 88,34 % |
| Pilote, 20 positions maximum | +256,24 % | +246,39 à +275,93 % | −35,14 % | −35,50 % | 36,41 % | 87,26 % |
| Pilote, cinq positions maximum | +287,59 % | +267,69 à +304,21 % | −35,16 % | −35,46 % | 36,95 % | 87,27 % |

| Départ | T3 initial, rendement / DD | Pilote cinq positions, rendement / DD | Capital final avec pilote |
|---|---:|---:|---:|
| 2 000 $ | +224,19 / −36,52 % | +292,25 / −34,20 % | 7 845,08 $ |
| 4 000 $ | +372,93 / −34,36 % | +286,59 / −34,69 % | 15 463,56 $ |
| 6 000 $ | +184,45 / −41,59 % | +286,40 / −35,16 % | 23 184,01 $ |
| 8 000 $ | +340,35 / −38,43 % | +283,93 / −35,37 % | 30 714,67 $ |
| 10 000 $ | +353,40 / −40,40 % | +293,89 / −35,41 % | 39 388,59 $ |

À 4 000 $, le pilote pénalise le rendement et dégrade légèrement le DD. Du 26 novembre 2024 au 8 avril 2025, le compte à 4 000 $ perd 32,31 % avec pilote contre 27,81 % sans pilote. La stabilité entre comptes ne protège donc pas systématiquement contre un épisode baissier.

## Mesure de stabilité

Autour de chaque départ, on ajoute ou retire 1 $, 1 %, 5 % et 10 %. Les 40 comparaisons par règle mesurent l’écart absolu avec le point central. Le recouvrement des achats compte les couples séance et symbole communs divisés par les couples distincts des deux comptes, sans tenir compte des quantités.

| Profil | Rendement médian initial → pilote cinq positions | Écart médian de rendement, points | Écart médian de DD, points | Recouvrement médian |
|---|---:|---:|---:|---:|
| T0 | +275,94 → +176,30 % | 114,51 → 1,24 | 2,40 → 0,05 | 53,80 → 100 % |
| T3 | +319,32 → +287,59 % | 73,89 → 3,67 | 2,70 → 0,04 | 50,39 → 100 % |
| C2 | +225,98 → +225,01 % | 51,16 → 1,21 | 4,25 → 0,05 | 48,49 → 100 % |

Pour T3, sur les dix comparaisons à ±1 $ uniquement, l’écart médian passe de 130,26 à 0,09 point et l’écart maximal de 242,06 à 7,32 points. Sur les 40 paires, le recouvrement minimal est de 99,62 % avec ce pilote. Jusqu’à six ordres du pilote sur 1 066 sont manqués sur un compte. Le meilleur compromis dépend de l’objectif. C2 conserve une médiane comparable à son témoin avec moins d’exposition, environ 61 %, et un pire DD de −33,93 %. Le coût de stabilisation est particulièrement élevé pour T0.

## Protocole reproductible

- 1 443 séances en continu, sans remise à zéro annuelle. Les 10 492 signaux de [B reclassé](us_b_marginal_20261213.md) couvrent 1 429 dates. Oracle H10 annuel TOP10 %, puis jusqu’à dix LONG per-symbol à 29 variables. Aucun LLM ni anti-SL. T0 classe par espérance de gain net. T3 ajuste la priorité des espérances positives selon le risque baissier marginal sur les 60 séances précédentes du portefeuille. C2 applique à T3 le filtre [espérance recalibrée positive](us_ev_online_20261213.md) et conserve les 44 cas de changement d’année sans estimation.
- Ouverture J+1, 20 % maximum par ligne, plafond de 1× sur les achats, 20 lignes sauf indication contraire. Les achats sont séquentiels, arrondis à l’entier inférieur, minimum 50 $ après arrondi. Dix entrées par titre sur 90 jours calendaires, exclusion de 90 jours après trois pertes consécutives. SL 5 %, sans TP ni trailing, sortie à l’ouverture de la 11ᵉ séance. Frais de 0,08 % par côté, financement des soldes négatifs à 6,5 % annualisés, dividendes à recevoir inclus, positions finales valorisées. La variante fractions arrondit au millionième d’action et conserve le seuil de 50 $. Elle sert de diagnostic. Le minimum relatif impose le plus élevé de 5 % du capital et 50 $.
- Pour chaque profil, un portefeuille virtuel de 100 000 $ calcule ses achats en fractions exactes, minimum de 5 % et au moins 50 $. Il suit ses propres positions pour le classement et les sorties. Le recalcul à 200 000 $ reproduit les mêmes choix et double les valeurs à moins de 0,000001 $ près. À chaque ouverture, le compte simulé suit seulement les achats du jour du pilote dans leur ordre, en appliquant les poids à son propre capital sous ses contraintes habituelles, dont le minimum de 50 $. Aucun achat de remplacement pour un ordre impossible. Les stops et sorties sont gérés séparément. Aucune remise à niveau quotidienne des positions.
- Les 25 contrôles de reproduction des courbes historiques et les rapprochements comptables ont réussi. Les rendements annuels composés retrouvent les 810 rendements cumulés. Les trois profils réutilisent les mêmes périodes. Les 45 montants mesurent la sensibilité de l’exécution sur une trajectoire donnée et ne constituent pas 45 échantillons indépendants.

## Vérification complémentaire après examen des résultats

72 replays complémentaires de T3, dont dix contrôles aux montants centraux. Neuf montants de 2 000 à 10 000 $ par pas de 1 000 $. Le pilote est recalculé aux frais du compte, puis maintenu aux frais initiaux pour isoler le coût de suivi.

| Frais par côté | T3 initial, rendement médian | Pilote cinq positions recalculé, médiane | Fourchette avec pilote recalculé | Pire DD avec pilote recalculé |
|---|---:|---:|---:|---:|
| 0,08 % | +301,33 % | +290,18 % | +283,93 à +303,02 % | −35,41 % |
| 0,09 % | +384,74 % | +276,42 % | +261,56 à +286,57 % | −35,72 % |
| 0,18 % | +168,00 % | +155,03 % | +152,34 à +160,31 % | −38,24 % |

Quand seuls les frais des comptes changent, les rendements médians avec pilote sont de +276,40 % et +155,87 %. Le pilote recalculé garde les mêmes couples date et titre aux trois tarifs. La hausse apparente de T3 initial à 0,09 % illustre le changement de composition lié aux arrondis. Aucun avantage économique des frais supplémentaires ne peut en être déduit.

La couverture à cinq minutes reste partielle, avec repli journalier. Les prix d’ouverture servent à dimensionner puis exécuter au même prix, sans glissement supplémentaire. L’univers est rétrospectif et la période a servi à plusieurs recherches. La variante à cinq positions a été retenue après comparaison. Avant toute intégration, mesurer sur de nouvelles séances les écarts de prix entre le calcul et l’exécution ainsi que les achats manqués.

## Fichiers

Exécuter depuis la racine du dépôt avec les archives historiques présentes, dans cet ordre. Pour préserver cette série, changer le dossier OUT avant une nouvelle exécution.

1. [Simulation](../../scripts/research/us_capital_stability_20261213.py) avec `python -m scripts.research.us_capital_stability_20261213`.
2. [Frais et montants intermédiaires](../../scripts/research/us_capital_stability_checks_20261213.py) avec `python -m scripts.research.us_capital_stability_checks_20261213`.
3. [Comparaison](../../scripts/research/us_capital_stability_report_20261213.py) avec `python -m scripts.research.us_capital_stability_report_20261213`.

[Synthèse](../../artifacts/research/us_capital_stability/20261213-v1/aggregate.csv) · [810 résultats](../../artifacts/research/us_capital_stability/20261213-v1/results.csv) · [Par année](../../artifacts/research/us_capital_stability/20261213-v1/annual.csv) · [Paires](../../artifacts/research/us_capital_stability/20261213-v1/pairs.csv) · [72 contrôles complémentaires](../../artifacts/research/us_capital_stability/20261213-v1/checks.csv)

