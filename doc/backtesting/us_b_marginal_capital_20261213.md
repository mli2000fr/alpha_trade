# T3 et T0 — Sensibilité au capital de départ

**Décision.** Conserver T0 comme témoin. Le supplément de rendement de T3 à 4 000 $ se reproduit à 2 000 $ uniquement parmi les quatre nouveaux montants. T3 diminue le DD maximal dans trois cas sur cinq. Aucun cas ne maintient le DD sous 30 % de perte. Le choix du montant après observation des résultats introduirait un biais supplémentaire.

## Comparaisons à capital égal

| Départ | Rendement T0 | Rendement T3 | DD max T0 | DD max T3 | T3 − T0 en dollars |
|---|---:|---:|---:|---:|---:|
| 2 000 $ | +178,32 % | +224,19 % | −44,24 % | −36,52 % | +917,39 $ |
| 4 000 $ | +364,60 % | +372,93 % | −38,60 % | −34,36 % | +333,10 $ |
| 6 000 $ | +211,12 % | +184,45 % | −41,01 % | −41,59 % | −1 600,24 $ |
| 8 000 $ | +401,88 % | +340,35 % | −36,42 % | −38,43 % | −4 922,64 $ |
| 10 000 $ | +385,98 % | +353,40 % | −40,82 % | −40,40 % | −3 258,50 $ |

![Rendement et DD maximal des dix portefeuilles](../../artifacts/research/us_b_marginal_capital/20261213-v1/comparison.png)

## Fréquence et durée des pertes

La perte pendant la baisse étudiée est la variation entre les clôtures du 26 novembre 2024 et du 8 avril 2025. La durée est le plus grand nombre de clôtures consécutives sous le précédent sommet. Elle ne mesure pas la durée moyenne des reprises.

| Départ | Baisse T0 | Baisse T3 | Durée T0 | Durée T3 | Taux gagnant T0 | Taux gagnant T3 |
|---|---:|---:|---:|---:|---:|---:|
| 2 000 $ | −43,25 % | −34,73 % | 435 | 269 | 35,95 % | 37,03 % |
| 4 000 $ | −24,70 % | −27,81 % | 438 | 303 | 36,02 % | 35,95 % |
| 6 000 $ | −39,01 % | −37,68 % | 475 | 368 | 35,61 % | 35,65 % |
| 8 000 $ | −33,30 % | −36,42 % | 438 | 269 | 36,52 % | 36,53 % |
| 10 000 $ | −36,86 % | −35,44 % | 566 | 368 | 35,31 % | 36,78 % |

Pour les cinq capitaux, T3 raccourcit la plus longue période sous le sommet de 107 à 198 séances. La moyenne des DD maximaux des 70 pires fenêtres de 63 rendements de clôture s’améliore pour quatre capitaux sur cinq. À 4 000 $, elle passe de −25,05 % à −25,35 %. Les fenêtres se chevauchent.

![Rendements et drawdowns à la clôture pour chaque montant](../../artifacts/research/us_b_marginal_capital/20261213-v1/curves.png)

## Pourquoi le résultat dépend du capital

Avec des actions entières, le solde disponible après un achat peut permettre ou empêcher l’achat du candidat suivant. Les achats et les sorties qui suivent changent alors la composition du portefeuille. Pour T3, cette composition intervient aussi dans le classement suivant. Entre 4 000 et 8 000 $, le premier candidat T3 change sur 135 dates. Sur 1 931 achats distincts identifiés par date et symbole dans l’un ou l’autre portefeuille T3, 945 sont communs, soit 48,94 %. Même pour T0, le classement est identique mais seuls 52,84 % des achats sont communs entre ces deux capitaux.

À 8 000 $, les différences de quantités sur les 889 entrées clôturées communes à T0 et T3 contribuent pour +4 069,71 $ en faveur de T3. Les transactions propres à chaque stratégie contribuent pour −8 456,22 $. L’écart unitaire sur les transactions communes est de −2,37 $. Les positions ouvertes et le financement expliquent les −533,76 $ restants. Cette décomposition décrit les comptes sans isoler des causes indépendantes.

T3 gagne davantage que T0 en 2022 aux cinq montants et moins en 2024 aux cinq montants. Les montants ne permettent donc pas d’établir une règle générale liant la supériorité de T3 à la taille du compte.

Les dix portefeuilles ont passé les contrôles sur 1 443 séances et 10 492 signaux. L’écart de rapprochement comptable maximal est inférieur à 0,000001 $. Aucun changement du batch.

[Comparaison](../../artifacts/research/us_b_marginal_capital/20261213-v1/comparison.csv) · [Détail annuel](../../artifacts/research/us_b_marginal_capital/20261213-v1/annual.csv) · [Attribution des écarts](../../artifacts/research/us_b_marginal_capital/20261213-v1/differences.csv) · [Achats communs](../../artifacts/research/us_b_marginal_capital/20261213-v1/overlap.csv) · [Validation](../../artifacts/research/us_b_marginal_capital/20261213-v1/validation.json)

## Protocole

Le 13 décembre 2026, l’objectif est de vérifier si le gain observé à 4 000 $ dans la [piste 3](us_b_marginal_20261213.md) se retrouve à 2 000, 6 000, 8 000 et 10 000 $. La comparaison principale se fait à montant identique sur le rendement cumulé net et le drawdown maximal, en comptant les cas où les deux s’améliorent. Le capital de 4 000 $ a servi à choisir T3. Les quatre autres montants éprouvent sa sensibilité au dimensionnement. Tous partagent le même marché et les mêmes modèles, donc ils ne constituent pas quatre périodes indépendantes.

Les quatre nouvelles simulations T3 reprennent les 10 492 signaux archivés après Oracle H10 et sélection LONG de B. Les contrôles T0 sont issus de [B reclassé selon l’espérance de gain](us_b_ev_capital_20261212.md) et de la piste 3. Les deux courbes à 4 000 $ sont celles de la piste 3. Les portefeuilles évoluent sans remise à zéro annuelle du 1er janvier 2021 au 1er octobre 2026. La dernière année est incomplète.

T0 achète en priorité les meilleures espérances nettes. T3 utilise le portefeuille de la veille propre à chaque compte et mesure, sur 60 séances de rendements, le risque de baisse supplémentaire lié à un achat hypothétique de 20 % du capital. Il divise les espérances positives par ce risque. Il place en tête les titres à espérance positive qui réduisent le risque ou le maintiennent. Les espérances non positives restent en fin de liste dans leur ordre initial. Les 44 signaux à cheval sur deux années conservent leur priorité B. Le classement est fixé avant l’ouverture suivante.

Le capital initial est reporté dans les trois paramètres du simulateur, de la gestion du risque et de l’exécution simulée. La quantité est recalculée en actions entières à chaque achat. Entrée à l’ouverture J+1, risque par achat de 1,25 %, poids maximal de 20 %, minimum de 50 $, 20 positions au maximum, plafond d’achat de 1×. SL 5 %, sans TP ni trailing, sortie à l’ouverture H11. Frais de 0,08 % par côté et financement inclus. Les positions encore ouvertes à la fin sont valorisées. Aucun appel au LLM ni au courtier.

## Vérifications et reproduction

Les contrôles portent sur l’identité des signaux, les prix, les frais, le capital quotidien des références, les priorités d’achat et les quantités détenues la veille. Les classements T3 sont recalculés séparément à partir des entrées et sorties. Le drawdown maximal repose sur les observations intrajournalières disponibles. Lorsque la couverture à cinq minutes est insuffisante, le moteur s’appuie sur les bougies journalières. L’univers rétrospectif, les multiples essais sur le même historique et les prix d’exécution simulés limitent la portée des résultats.

Depuis la racine du dépôt, exécuter `python -m scripts.research.us_b_marginal_capital_20261213 freeze` puis la même commande en remplaçant `freeze` par chacun des quatre montants entiers. Terminer avec `python -m scripts.research.us_b_marginal_capital_report_20261213`. Une nouvelle série nécessite de changer le numéro de version de OUT pour préserver les simulations existantes.

[Simulateur](../../scripts/research/us_b_marginal_capital_20261213.py) · [Calcul des indicateurs](../../scripts/research/us_b_marginal_capital_report_20261213.py)
