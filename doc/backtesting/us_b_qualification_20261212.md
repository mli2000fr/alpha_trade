# Alpha Trade US — classement LONG et risque de portefeuille

Étude du 12 décembre 2026, sur les archives arrêtées au 1er octobre 2026. Elle prolonge [l’audit du pipeline](../ml/us_pipeline_audit_20261212.md). Le [dossier de résultats](../../artifacts/research/us_b_qualification/20261212-v1/) contient les données des tableaux, les graphiques et les journaux de contrôle.

## Décision proposée

Conserver B comme témoin. Pour réduire le drawdown, comparer en parallèle sur une période nouvelle Q051 Vol20 + régime TOP10 et B, aux mêmes dates, avec le même capital que celui du compte à tester. Les résultats ne justifient pas un remplacement automatique du pipeline. Les deux poches, le recalibrage et le modèle commun n’améliorent pas simultanément la réussite, le rendement et le risque.

| Portefeuille | Capital final | Rendement | DD du replay | DD des clôtures | Clôturés | Gagnants | Exposition moyenne |
|---|---:|---:|---:|---:|---:|---:|---:|
| B témoin | 15 894,14 $ | +297,35 % | −40,99 % | −39,40 % | 1 419 | 37,63 % | 87,63 % |
| Q051 Vol20 + régime TOP10 | 10 509,45 $ | +162,74 % | −17,58 % | −16,80 % | 1 112 | 36,24 % | 46,22 % |
| 25 % B et 75 % protégé | 6 239,06 $ | +55,98 % | −27,20 % | −25,76 % | 2 123 | 34,95 % | 58,49 % |
| 50 % B et 50 % protégé | 9 758,00 $ | +143,95 % | −28,08 % | −26,93 % | 2 528 | 36,08 % | 66,69 % |
| Score brut | 6 605,23 $ | +65,13 % | −50,39 % | −48,07 % | 1 472 | 35,39 % | 88,36 % |
| Recalibrage monotone | 7 616,06 $ | +90,40 % | −48,87 % | −48,49 % | 1 158 | 35,15 % | 76,53 % |
| Recalibrage et AUC indépendante | 6 513,68 $ | +62,84 % | −17,29 % | −16,40 % | 312 | 37,18 % | 24,53 % |
| Logistique commune | 3 777,00 $ | −5,58 % | −38,35 % | −38,16 % | 1 508 | 34,95 % | 92,96 % |
| B, budget de volatilité de 25 % | 5 860,16 $ | +46,50 % | −41,78 % | −41,37 % | 1 323 | 36,28 % | 63,67 % |
| Idem, réduction au-delà de 30 % | 5 942,47 $ | +48,56 % | −42,59 % | −42,11 % | 1 308 | 36,09 % | 62,75 % |

SPY acheté à l’ouverture du 4 janvier 2021 et valorisé au 1er octobre 2026 donne +103,56 % hors dividendes et frais, avec un DD de −25,36 % aux clôtures. Le rapprochement pertinent est celui des clôtures. La couverture des dividendes des actions est limitée aux événements de l’archive, sans crédit observé sur les positions concernées. Ces résultats ne sont pas un comparatif exhaustif dividendes réinvestis.

![Courbes des deux témoins, des deux allocations et de SPY](../../artifacts/research/us_b_qualification/20261212-v1/pockets.png)

Le rendement 2022 de B atteint +46,16 % malgré un creux intrajournalier de −23,37 % dans l’année. Q051 protégé finit à +2,61 % avec un creux de −9,45 %. Du 26 novembre 2024 au 8 avril 2025, B perd 39,40 %, Q051 protégé 7,33 %, la répartition 25/75 perd 25,57 % et la 50/50 perd 26,89 %. La protection a donc coûté une partie de la reprise de 2022 et limité la perte de 2024–2025. Elle réduit aussi fortement l’exposition.

Les cinq titres les plus rentables de B représentent 6 134 $ sur 11 762 $ de gains nets clôturés, soit 52 %. Pour Q051 protégé, cinq titres représentent 3 226 $ sur 6 047 $, soit 53 %. Pour le modèle commun, les 1 462 opérations clôturées absentes de B perdent ensemble 1 270 $. Les 1 373 de B absentes du modèle commun avaient gagné 10 678 $. Le rapprochement se fait par symbole et ouverture d’entrée. Il inclut l’effet indirect des montants disponibles à chaque date.

## Ce que mesure le test

La question est de savoir si une meilleure sélection des candidats d’Oracle ou une modification de la taille des positions améliore le portefeuille. Les deux effets sont testés séparément. Le taux de réussite d’un signal suppose un achat possible à chaque signal. Il diffère du taux gagnant des opérations effectivement clôturées par le simulateur. Un ordre peut être refusé pour manque de budget, détention existante ou concentration. Le capital final comprend la valeur des titres encore ouverts.

De janvier 2021 au 1er octobre 2026 inclus, le capital de départ de 4 000 $ est conservé sur 1 443 séances. Les millésimes annuels d’Oracle H10 et du modèle LONG changent sans réinitialiser le portefeuille. L’Oracle classe l’amplitude. Le TOP10 % représente 179 rangs avant contrôle de disponibilité. Le portefeuille B utilise jusqu’à dix candidats LONG, score strictement supérieur à 0,50 et AUC de calibration au moins égale à 0,50. B ajoute au jeu compact de 24 variables cinq mesures de volatilité à 60 et 120 séances et d’écart aux niveaux habituels.

Le replay entre à l’ouverture suivante en actions entières, avec un minimum de 50 $, un budget par achat de 1,25 % et une limite de 20 % par position. La capacité du compte à marge est de 2×, avec un plafond de 1× sur les achats. Le stop est de 5 %, sans prise de bénéfice ni stop suiveur. La sortie restante est à l’ouverture de la onzième séance, celle de l’achat comptant pour un. Coût simulé de 0,08 % de chaque côté et financement du solde négatif à 6,5 % par an sur 252 séances. Le filtre anti-SL, GPT, le choix humain et B4 sont absents de ces replays.

Les contrôles utilisent les [prix corrigés](audit_realisme_comparaison_q051_20261129.md). Le moteur utilise aussi les bougies de cinq minutes qualifiées. En cas de série incomplète ou incompatible, il utilise les données journalières. L’heure de franchissement d’un stop devient alors inconnue. Le drawdown intrajournalier est le recul maximal constaté sur les valorisations du simulateur, avec cette limite. La courbe journalière inclut le financement. Les graphiques montrent les reculs aux clôtures.

## Signaux, score et rendement

Le périmètre commun comporte 182 171 observations titre et date, sur 1 437 dates de décision. Les six premières entrées annuelles s’appuient sur un signal de décembre précédent. Faute de disposer du même panel en décembre pour toutes les méthodes, les 44 choix concernés restent ceux du témoin dans les replays et sont exclus du diagnostic des scores. Les 10 448 autres sélections de B ont été retrouvées à l’identique. Les résultats disponibles en fin d’année s’arrêtent lorsque le label à onze ouvertures n’est plus observable dans le fichier annuel. Les 7 834 observations sans label ne deviennent jamais des échecs par défaut.

Les 174 337 labels comparables ont été recalculés avec les cours d’ouverture et les plus bas corrigés. Aucun désaccord sur la classe gagnante. Les variations à 5, 10 et 20 séances ne présentent aucun écart supérieur à un point sur le panel. Sur 181 411 prix d’entrée comparables, aucun écart supérieur à 1 %. Un plus bas diffère de plus de 1 % sur CUK le 7 mai 2026, date de la continuité avec CCL. Ce signal n’est pas dans la sélection B. Ces rapprochements ne certifient pas les 173 variables de tous les anciens entraînements Oracle.

### Ce qu’Oracle apporte

| Rang Oracle disponible | Signaux avec issue | Amplitude maximale moyenne | Stop touché | Gagnants | Rendement moyen indicatif |
|---|---:|---:|---:|---:|---:|
| 1 à 10 | 7 601 | 19,37 % | 69,00 % | 28,40 % | +0,62 % |
| 11 à 50 | 35 328 | 16,08 % | 65,03 % | 31,10 % | +0,36 % |
| 51 à 100 | 48 298 | 14,36 % | 61,57 % | 33,41 % | +0,21 % |
| 101 à 179 | 83 110 | 13,05 % | 58,72 % | 35,18 % | +0,15 % |

L’amplitude est le plus grand écart absolu atteint en dix séances par rapport à l’ouverture d’achat. Les prix continuent à être observés pour mesurer l’amplitude même après un stop théorique. Le rendement indicatif applique le stop, les gaps d’ouverture et les frais, sans arrondi du stop au centime, dividendes, contrainte de capital ni financement. Cette moyenne ne se capitalise pas. Les observations se chevauchent et un titre peut revenir souvent.

### M1 et M2

Les scores bruts et recalibrés sont comparés à nombre de candidats quotidien identique à B. Ils remplacent le classement et l’admission par score et AUC. Le contrôle indépendant est appliqué ensuite sans remplacement des titres écartés. Le modèle commun garde lui aussi le nombre de candidats de B. Ainsi, on mesure le classement dans les occasions effectivement disponibles, à fréquence de propositions imposée. L’exposition et le nombre d’achats restent libres de varier.

| Méthode | Signaux évalués | Gagnants | Score moyen sélectionné | AUC moyenne par séance sur tous les candidats | Rendement indicatif par signal |
|---|---:|---:|---:|---:|---:|
| B | 10 010 | 35,39 % | 60,70 % | 0,505 | +0,31 % |
| Score brut | 10 010 | 34,21 % | 67,02 % | 0,503 | +0,23 % |
| Recalibrage monotone | 10 019 | 32,81 % | 44,61 % | 0,507 | −0,05 % |
| Recalibrage avec AUC indépendante | 1 471 | 34,19 % | 47,57 % | 0,507 | +0,36 % |
| Logistique commune | 10 008 | 36,63 % | 37,86 % | 0,532 | +0,06 % |

Pour M1, les poids bruts B annuels restent gelés. Les observations historiques prises dans la sélection Oracle hors échantillon de l’année précédente dont les résultats sont disponibles avant juillet ajustent une régression logistique à pente non négative. Chaque titre est rapproché du calibrage commun par une pénalisation L2 de 10. Les décisions de juillet à décembre, avec issue connue avant l’année testée, servent à qualifier le score. Il faut 20 observations, au moins cinq par classe, une variation des scores et une AUC d’au moins 0,50. Le calibrage et la qualification sont séparés dans le temps, mais les rendements successifs se recouvrent.

Sur 10 448 propositions recalibrées, 6 657 ont un score constant dans le bloc de vérification malgré des effectifs suffisants, 1 078 ont moins de 20 exemples, 22 manquent d’exemples d’une classe et 1 161 ont une AUC trop faible. Il reste 1 530 propositions, dont seulement cinq en 2023 hors transition annuelle. L’AUC quotidienne du tableau est calculée avant ce filtre. Une prédiction constante ne permet pas de classer les occasions d’un même titre.

Pour M2, une régression logistique par année utilise les 29 variables B et le rang Oracle sur les anciens TOP179 hors échantillon. Les seuils de winsorisation à 1 et 99 %, la médiane des valeurs manquantes et la standardisation viennent du bloc d’entraînement. C vaut 1. Les 252 dernières dates disponibles de l’historique sont divisées en deux blocs de 126 pour le calibrage et le diagnostic indépendant. Les observations dont l’issue empiète sur le bloc suivant sont retirées. Ces dates ne sont pas exactement les semestres de M1. Les six modèles ont entre 130 341 et 132 661 lignes d’apprentissage. L’AUC de vérification avant chaque année varie de 0,456 à 0,567. La pente de calibrage est nulle en 2025. Le classement repose toujours sur le score brut de la régression, la probabilité calibrée sert au diagnostic.

L’écart de réussite de M2 face à B est de +1,24 point. Sur 2 000 rééchantillonnages, l’intervalle descriptif à 95 % est de −0,79 à +3,23 points par blocs de 22 dates et de −1,03 à +3,44 points par titre. Les deux calculs sont distincts. Les nouvelles sélections M2 ont un gain moyen d’environ 9,05 % quand elles gagnent, contre 10,66 % pour celles de B qu’elles remplacent. Le passage à un taux de réussite plus élevé réduit ici le gain moyen par signal.

![Reclassement LONG](../../artifacts/research/us_b_qualification/20261212-v1/models.png)

## Gestion du risque

R1 associe B à Q051 TOP10 compact à 24 variables avec budget de volatilité annuelle de 20 % et filtre SPY sur 200 séances, seuil baissier de −2 %. Chaque poche paie ses frais et conserve son capital. Les répartitions initiales B/protégé de 25/75 et 50/50 utilisent respectivement 1 000/3 000 $ avec 5/15 places et 2 000/2 000 $ avec 10/10 places. Aucune redistribution ultérieure. Les quantités sont additionnées pour compter les titres distincts et les valeurs des portefeuilles sont synchronisées toutes les cinq minutes. Les lots, les achats et les frais restent indépendants, même pour un titre commun. On ne suppose aucune économie liée à une compensation des ordres par le courtier.

R2 compare le même budget de volatilité annuelle de 25 % sur les nouveaux achats de B, avec et sans réduction des positions en cours. Chaque clôture donne le risque des titres détenus avec les 60 derniers rendements complets et une annualisation sur 252 séances. Au-dessus de 30 %, la quantité à conserver est arrondie à l’entier inférieur après multiplication par 25 % divisé par la volatilité prévue. À l’ouverture suivante, les stops et échéances existants sont servis en priorité. La réduction porte sur le solde. Les actions restantes conservent le même stop et la même échéance. Chaque campagne est comptée une seule fois après la vente de toutes ses actions. Une cible de volatilité ne garantit aucun plafond de drawdown.

La poche protégée de 3 000 $ et 15 places termine à 3 504,98 $. Avec 4 000 $ et 20 places, elle termine à 10 509,45 $. Sur 1 122 achats de la référence, 565 correspondent au même titre et à la même ouverture. La poche plus petite manque 557 achats et en fait 529 autres. Les refus explicites pour budget initial trop faible passent de 15 à 195. La contrainte de places change aussi, ce qui empêche d’attribuer cet écart au seul capital de départ.

La réduction de R2 a visé six positions au total, après les clôtures du 16 mars 2022 et du 9 avril 2025. La seconde décision est postérieure au creux du 7 avril 2025 de B. La volatilité mesurée sur 60 séances peut réagir après une baisse déjà réalisée. Ce test ne permet pas de choisir un meilleur seuil.

![Budget sur les achats et réduction sur les titres détenus](../../artifacts/research/us_b_qualification/20261212-v1/corridor.png)

## Avis GPT enregistrés avant l’ouverture

Les 12 sélections archivées avec le protocole v12 comptent 120 avis. Les fichiers, empreintes et horaires des validations ont été vérifiés. Les derniers prix disponibles dans cet extrait local vont au 10 décembre 2026. Seules les décisions des 19, 20, 23 et 24 novembre sont arrivées à échéance selon le calendrier au 11 décembre. Le calcul porte sur 40 signaux, 18 titres distincts, avec des trajectoires qui se chevauchent. Il utilise l’ouverture théorique de J+1 et les cours Alpaca SIP ajustés des splits.

| Sélection | Gagnants après frais | Rendement moyen indicatif |
|---|---:|---:|
| Tous les candidats | 17 / 40 | +2,45 % |
| TOP5 du classement LONG | 10 / 20 | +4,43 % |
| TOP5 GPT selon la hausse sans stop | 10 / 20 | +5,09 % |
| Titres validés par l’utilisateur | 6 / 16 | +4,94 % |

GPT estimait en moyenne 22,42 % de hausse sans stop, 59,08 % de stop et 46,02 % de hausse à l’échéance en ignorant le stop. On observe respectivement 42,50 %, 47,50 % et 72,50 %. Ces événements ne sont pas disjoints. Une seule décision sur PANW pèse davantage que l’écart entre les deux TOP5. Aucune supériorité établie ni reconstitution des achats réels. Aucun nouvel appel à GPT.

## Reproductibilité et limites

Les douze replays individuels produisent dix comparaisons après regroupement des quatre sous-portefeuilles. Les deux témoins retrouvent intégralement les transactions et les 112 194 valorisations de cinq minutes de chacun des témoins archivés. Les simulations de recherche accélérées évitent le recalcul du calendrier uniquement avant la fenêtre de préparation d’une échéance déjà fixée. Les prix de chaque achat et vente ont été confrontés à l’intervalle journalier avec la tolérance du protocole historique de 1 % et deux centimes, et de 1 % à l’ouverture. Le contrôle distinct de trésorerie a rapproché 17 316 soldes, avec un écart maximal inférieur à 0,000001 $. Le risque à 60 séances a été recalculé indépendamment sur les deux scénarios à 25 %.

Les données de cinq minutes ont nécessité le recours au journalier sur 3 285 couples titre et séance pour B, et 2 460 pour Q051 protégé. Les univers reconstitués, les prix révisés, les nombreuses expériences déjà examinées sur ces années, les frais modélisés et les hypothèses d’exécution limitent la transposition au réel. Le parcours quotidien utilise un modèle déployé, les avis GPT, la validation humaine et des ordres DAY. Les modèles annuels des replays mesurent la stratégie avant GPT. Aucune modification du batch ni des comptes.

Depuis la racine du dépôt, avec l’environnement Python du projet et les archives disponibles, exécuter les modules suivants via `python -m scripts.research.<module>` dans un espace de recherche distinct pour conserver les résultats d’origine.

1. `us_b_scores_20261212`, puis `us_b_inputs_20261212` et `us_b_pooled_long_20261212` reconstruisent les sélections et qualifient les données.
2. `us_b_qualification_20261212 B V B25 V75 B50 V50 RAW MONO QUAL POOL VOL25 BAND` lance les replays et les deux contrôles. `us_b_corridor_20261212` est chargé seulement pour les deux derniers cas.
3. `us_b_reconcile_20261212`, puis `us_b_results_20261212 scores portfolios` contrôlent et consolident les sorties.
4. `us_b_gpt_archive_20261212` évalue séparément les campagnes archivées. Il relit les prix figés si disponibles et sinon interroge la base US en lecture seule.

Dix tests ciblés réussis. L’exécution de ce sous-ensemble avec le seuil global du dépôt activé échoue sur la couverture de 4,30 % contre 70 % requis. La suite intégrale n’a pas été exécutée.

[Résultats complets](../../artifacts/research/us_b_qualification/20261212-v1/comparison.csv) · [Années](../../artifacts/research/us_b_qualification/20261212-v1/annual.csv) · [Soldes](../../artifacts/research/us_b_qualification/20261212-v1/daily.csv) · [Sélections](../../artifacts/research/us_b_qualification/20261212-v1/scores.csv) · [Tranches de score](../../artifacts/research/us_b_qualification/20261212-v1/bands.csv) · [Analyse par titre](../../artifacts/research/us_b_qualification/20261212-v1/by-stock.csv) · [Historique GPT](../../artifacts/research/us_b_qualification/20261212-v1/gpt/comparison.csv)
