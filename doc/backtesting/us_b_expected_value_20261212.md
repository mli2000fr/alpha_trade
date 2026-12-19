# Espérance nette après Oracle H10 et sélection B

Étude exploratoire du 12 décembre 2026. Elle prolonge la [comparaison des méthodes de classement LONG](us_b_qualification_20261212.md). L’historique s’étend du 4 janvier 2021 au 1er octobre 2026, soit 1 443 séances. Le test porte sur les stratégies avant intervention de GPT et de l’utilisateur.

## Résultats

| Portefeuille | Capital final | Rendement | DD du replay | DD des clôtures | Clôturés | Gagnants | Exposition moyenne |
|---|---:|---:|---:|---:|---:|---:|---:|
| B témoin | 15 894,14 $ | +297,35 % | −40,99 % | −39,40 % | 1 419 | 37,63 % | 87,63 % |
| B reclassé | 18 583,97 $ | +364,60 % | −38,60 % | −36,80 % | 1 416 | 36,02 % | 87,81 % |
| B reclassé et espérance positive | 11 224,60 $ | +180,61 % | −38,09 % | −37,40 % | 1 063 | 35,56 % | 72,05 % |
| Classement sur les candidats Oracle | 15 121,95 $ | +278,05 % | −46,03 % | −44,69 % | 1 504 | 29,99 % | 83,78 % |

![Capital et perte depuis le sommet aux clôtures](../../artifacts/research/us_b_expected_value/20261212-v1/comparison.png)

Le reclassement seul mérite un suivi parallèle et indépendant. Sa meilleure performance ne démontre pas une meilleure détection des gagnants. Les positions communes au témoin expliquent l’essentiel du supplément de gains clôturés par les quantités achetées. Les deux autres variantes ne justifient pas de modifier la stratégie.

| Année | B | B reclassé | DD annuel B | DD annuel B reclassé |
|---|---:|---:|---:|---:|
| 2021 | −13,17 % | −18,32 % | −36,47 % | −37,39 % |
| 2022 | +46,16 % | +40,28 % | −23,37 % | −26,26 % |
| 2023 | +46,95 % | +57,44 % | −12,74 % | −15,80 % |
| 2024 | +12,13 % | +32,25 % | −17,37 % | −21,22 % |
| 2025 | +14,04 % | +36,48 % | −37,83 % | −29,08 % |
| 2026 au 1er octobre | +66,61 % | +42,70 % | −14,07 % | −23,38 % |

Le DD annuel repart du capital au début de chaque année pour la mesure. Le portefeuille reste continu. B reclassé surpasse B en rendement sur trois périodes sur six. Son DD annuel est plus profond dans cinq des six périodes. Entre les clôtures du 26 novembre 2024 et du 8 avril 2025, la perte passe de 39,40 % à 24,70 %. Le pire recul intrajournalier du reclassement survient le 24 janvier 2022. Sa pire fenêtre glissante de vingt séances atteint −21,78 % contre −18,81 % pour B.

### D’où vient la différence de 2 689,84 $ de capital final ?

Les limites de capital, les actions entières et les règles de concentration permettent à l’ordre d’admission de modifier les achats et les quantités plusieurs séances plus tard. Le gain moyen d’une opération gagnante passe de 108,81 $ à 130,90 $ et la perte moyenne de 52,36 $ à 57,59 $. Le nombre de stops passe de 808 à 821.

* Sur les 614 opérations clôturées communes, identifiées par le titre et le moment d’achat, 431 changent de quantité. Toutes sortent à la même date et le gain net par action est inchangé. Le supplément lié aux quantités atteint 2 769,11 $.
* Les 802 opérations propres au reclassement gagnent 9 686,54 $ et les 805 propres au témoin gagnent 9 637,18 $. L’écart net est de 49,35 $.
* Le supplément total sur opérations clôturées atteint 2 818,47 $. Les positions ouvertes valorisées et le financement expliquent l’écart résiduel avec les capitaux finaux. Sept lignes restent ouvertes pour le reclassement et six pour B.
* TEAM et TTD contribuent ensemble pour environ 3 014 $ à la différence de gains clôturés. Cet écart comptable ne représente pas ce que donnerait un replay sans ces titres.

L’écart relatif de croissance annualisée du capital est de +2,77 %. Un rééchantillonnage des rendements journaliers appariés par blocs circulaires de 22 séances, 5 000 répétitions, donne un intervalle descriptif de −12,38 % à +20,98 %. Ce calcul ne rejoue pas les ordres dans les blocs. La sensibilité au capital initial et aux arrondis doit être mesurée avant tout changement. Ces années ont déjà servi à explorer de nombreuses hypothèses.

## Hypothèse et protocole

Un titre qui gagne rarement peut rester intéressant si ses gains compensent largement ses pertes. Pour estimer sa valeur à la clôture du jour du signal, trois modèles prédisent la probabilité de réussite, la taille du gain en cas de réussite et la taille de la perte dans le cas contraire. Les deux tailles sont des valeurs positives en proportion de la mise initiale.

**Espérance nette = probabilité de gain × gain conditionnel − probabilité de perte × perte conditionnelle.**

Par exemple, 34 % de réussite avec un gain moyen de 10 % et une perte moyenne de 5 % donnent une espérance de +0,10 % par achat. Les tailles des gains et pertes incorporent déjà les frais. Le seuil de décision ne nécessite aucune deuxième déduction.

Les travaux [E14](../ml/oracle_pre_entry_utility_e14.md) avaient déjà examiné la rentabilité prédite sur le TOP20 Oracle avec les règles de sortie de l’époque. Ce protocole décompose les montants conditionnels dans les candidats du TOP10 % Oracle et reproduit le stop et l’horizon de B.

| Cas | Sélection à la clôture |
|---|---|
| B | Sélection annuelle de référence. Jusqu’à dix LONG per-symbol, score supérieur à 0,50 et AUC au moins égale à 0,50. |
| RERANK, test principal | Exactement les mêmes titres que B. Seul l’ordre de priorité change, par espérance décroissante. |
| GATE | Même reclassement, puis exclusion des espérances nulles ou négatives, sans remplacement. |
| EV | Classement de tous les candidats Oracle sur le périmètre commun où B peut être calculé. Le nombre retenu chaque jour est celui de B. La sélection des noms dépend de l’espérance. |

Les deux derniers cas sont des diagnostics. EV conserve le nombre d’occasions de B, donc il ne mesure pas un remplacement totalement autonome de cette branche. Les ex æquo sont départagés par le rang Oracle puis le symbole. En début d’année, les signaux du dernier jour de marché de décembre précédent ne figurent pas dans les panels courants. Les 44 propositions correspondantes restent celles du témoin dans les quatre simulations et sont exclues des statistiques de prévision, y compris pour GATE.

## Modèles et exécution

Les données d’entraînement sont les candidats des anciennes prédictions Oracle hors échantillon, classées par amplitude à H10. Le rang Oracle complète les 29 variables de B. Chaque millésime annuel entraîne un classifieur LightGBM et deux régressions LightGBM sur les gagnants et les perdants respectivement. Chaque modèle utilise 80 arbres, une profondeur de 3, au plus 8 feuilles, 500 exemples au minimum par feuille et un taux d’apprentissage de 0,04. Les paramètres et les trois variantes ont été fixés [avant les simulations](../../artifacts/research/us_b_expected_value/20261212-v1/plan.json).

Un exemple d’apprentissage requiert une série complète, des identités et sources stables et un résultat disponible à l’ouverture de la onzième séance, y compris après un stop précoce. Les 126 dernières dates du passé disponible sont réservées au diagnostic. Les exemples dont l’issue empiète sur ce bloc sont exclus de l’ajustement. Les archives de prédictions hors échantillon s’arrêtent en juillet de l’année précédente. Les poids sont donc moins récents que ceux d’un modèle ajusté jusqu’en décembre.

| Année simulée | Exemples ajustés | Dernière issue connue pour l’ajustement | AUC de vérification | Corrélation des rangs en vérification |
|---|---:|---|---:|---:|
| 2021 | 152 412 | 03/01/2020 | 0,451 | −0,029 |
| 2022 | 153 061 | 04/01/2021 | 0,494 | −0,043 |
| 2023 | 153 452 | 03/01/2022 | 0,453 | −0,022 |
| 2024 | 154 245 | 04/01/2023 | 0,544 | +0,025 |
| 2025 | 154 660 | 04/01/2024 | 0,534 | +0,006 |
| 2026 | 155 179 | 03/01/2025 | 0,542 | +0,044 |

Chaque portefeuille commence avec 4 000 $ et conserve ses positions et son capital au passage d’une année à l’autre. Entrée à l’ouverture suivante sans confirmation, actions entières, 50 $ minimum, 1,25 % de risque par entrée, 20 % de poids par ligne et vingt positions au maximum. Plafond de 1× sur les achats, capacité de marge de 2×. Stop à 5 % dès la séance d’achat, avec prise en compte du gap si l’ouverture franchit le stop. Pas de TP, de stop suiveur ni de renforcement. Vente à l’ouverture de la onzième séance pour le solde. Frais simulés de 0,08 % par côté et financement annuel de 6,5 % sur 252 séances pour un solde négatif. Aucun contrôle B4, filtre de régime, budget de volatilité ou filtre anti-SL supplémentaire.

## Ce que le modèle détecte

Sur 182 171 observations titre et date, 174 337 issues sont connues dans les archives annuelles. La reconstitution des classes à partir des prix corrigés retrouve toutes ces issues. Les observations restantes, notamment aux frontières annuelles, sont exclues des moyennes. Les rendements par signal prennent en compte le stop, les gaps et les frais. Ils ne tiennent pas compte de la taille des ordres, des arrondis du stop, du financement ou de la disponibilité du capital.

| Signaux évaluables | Nombre | Espérance estimée | Rendement moyen observé | Taux gagnant | Stops | Gains ≥ 20 % |
|---|---:|---:|---:|---:|---:|---:|
| B et B reclassé | 10 010 | +0,25 % | +0,31 % | 35,39 % | 59,24 % | 439 |
| B avec espérance positive | 5 476 | +0,89 % | +0,33 % | 34,26 % | 60,68 % | 252 |
| Écartés par le filtre positif | 4 534 | −0,53 % | +0,28 % | 36,77 % | 57,50 % | 187 |
| Classement sur les candidats Oracle | 10 014 | +1,42 % | +0,27 % | 29,31 % | 66,78 % | 607 |

Le classement élargi capte davantage de très fortes hausses, mais aussi plus de stops. En moyenne, l’ordre des espérances et celui des rendements réalisés au sein d’une séance sont presque sans rapport. La corrélation de rang moyenne vaut −0,004 dans les candidats Oracle et −0,009 dans les choix de B. Une hiérarchie observée sur l’ensemble des années n’implique donc pas la capacité à choisir le meilleur achat le même jour.

Sur 1 360 dates communes, donner la priorité au premier titre par espérance au lieu du premier par score B coûte en moyenne 0,90 point de rendement théorique. L’intervalle descriptif de 95 % est de −1,61 à −0,20 point, avec 2 000 rééchantillonnages circulaires par blocs de 22 dates communes. Pour le filtre positif, sur les 649 dates comportant des titres des deux côtés du seuil, la différence de rendement moyen entre retenus et exclus vaut −0,33 point, avec un intervalle de −1,13 à +0,44. Chaque journée pèse ici autant, tandis que le tableau donne le même poids à chaque signal. Ces mesures reflètent des observations dépendantes et des années déjà beaucoup étudiées.

## Reproduction et contrôles

[Entraînement et sélection](../../scripts/research/us_b_ev_20261212.py) · [Analyse et rapprochement](../../scripts/research/us_b_ev_report_20261212.py) · [Résultats complets](../../artifacts/research/us_b_expected_value/20261212-v1/comparison.csv) · [Par année](../../artifacts/research/us_b_expected_value/20261212-v1/annual.csv) · [Attribution](../../artifacts/research/us_b_expected_value/20261212-v1/attribution.json) · [Par titre](../../artifacts/research/us_b_expected_value/20261212-v1/by-stock.csv) · [Signaux](../../artifacts/research/us_b_expected_value/20261212-v1/signals.csv).

Pour repartir des archives dans une copie de travail sans les résultats de cette expérience, conserver les sources et les répertoires relatifs du projet puis exécuter dans l’environnement Python du projet

```powershell
python -m scripts.research.us_b_ev_20261212 freeze 2021 2022 2023 2024 2025 2026 assemble
python -c "from scripts.research.us_b_ev_20261212 import ROOT,driver; driver.run('B',output_folder=ROOT/'B')"
python -m scripts.research.us_b_ev_20261212 RERANK GATE EV
python -m scripts.research.us_b_ev_report_20261212 signals portfolios
```

Le moteur indique B comme configuration commune, le répertoire et l’empreinte des signaux distinguent les variantes. Le témoin reproduit les 112 194 valorisations et toutes les transactions de l’archive. Les quatre portefeuilles ont passé le contrôle des prix et la reconstitution de trésorerie sur 5 772 soldes, avec un écart inférieur à un millionième de dollar. Sept tests ciblés passent. Le recours aux prix journaliers en l’absence de bougies de cinq minutes compatibles concerne 3 285 couples titre-séance pour B, 3 036 pour RERANK, 2 219 pour GATE et 2 594 pour EV. Le moment exact des stops peut alors manquer. Les DD du replay ne garantissent pas la perte maximale réelle. L’univers historique reconstitué et les prix révisés limitent aussi la portée de l’étude. Aucun changement du pipeline ni ordre broker.
