# Sensibilité du reclassement de B au capital initial

Étude du 12 décembre 2026. Le [premier essai à 4 000 $](us_b_expected_value_20261212.md) avait donné un avantage au reclassement. Sur les opérations clôturées, presque tout le supplément provenait des quantités achetées sur les mêmes titres aux mêmes dates. La question est de savoir si changer le capital initial modifie cette conclusion.

## Où intervient le modèle supplémentaire ?

**Entraînement.** Pour chaque année, l’Oracle historique classe les titres par probabilité de grand mouvement à dix séances. On conserve les 179 premiers rangs sur 1 790, uniquement quand la prédiction est hors échantillon et que les variables et l’issue du trade sont vérifiables. Des fenêtres historiques successives produisent entre 152 412 et 155 179 exemples titre-date par année d’ajustement. Ces lignes peuvent concerner plusieurs fois le même symbole.

Trois modèles LightGBM apprennent sur cette population, avec les mêmes poids pour tous les symboles d’un millésime.

| Modèle | Exemples utilisés | Estimation |
|---|---|---|
| Probabilité | Tous les exemples admissibles du TOP Oracle | Probabilité de résultat net positif |
| Gain conditionnel | Exemples positifs | Gain net moyen en proportion de la mise |
| Perte conditionnelle | Exemples nuls ou négatifs | Montant moyen de la perte en proportion de la mise |

Chaque modèle lit 30 variables, soit les 29 indicateurs de B et le rang Oracle. La branche per-symbol garde ses propres modèles. Son score n’entre pas dans les 30 variables. L’espérance nette vaut la probabilité de succès multipliée par le gain conditionnel, moins la probabilité d’échec multipliée par la perte conditionnelle.

**Décision à la clôture.** Oracle H10 → TOP 10 % → B per-symbol, jusqu’à dix LONG admissibles → tri par espérance décroissante → risque → tentative d’achat à l’ouverture suivante. Les espérances négatives restent dans la liste. L’espérance intervient uniquement dans l’ordre d’examen des achats. Le témoin utilise l’ordre de B. Les 10 492 couples titre-date proposés sont identiques, dont 44 propositions en transition annuelle qui gardent l’ordre B dans les deux cas.

**Réutilisation.** Les six jeux annuels de trois modèles existent déjà dans les [archives du premier test](../../artifacts/research/us_b_expected_value/20261212-v1/). Le test de capital réutilise leurs prédictions. Changer la taille du compte n’exige aucun nouvel entraînement. Le reclassement demeure un outil de recherche, sans activation dans le batch quotidien.

## Protocole

### Retrouver la courbe et entraîner les modèles

Dans **Backtest → Voir les courbes et leur comparaison**, cocher **B + reclassement par espérance de gain — TOP10**. La courbe représente le compte à 4 000 $ et conserve les frais et les positions ouvertes valorisées. Cocher aussi **B seul — 29 variables, TOP10** pour comparer les priorités d’achat. Les cinq choix initiaux de la fenêtre restent inchangés.

Dans **Pipeline → T1. ML Train**, choisir Oracle parcours H10, le bundle per-symbol et « Volatilité inhabituelle — per-symbol (B) ». La case **Entraîner le reclassement par espérance de gain** est alors cochée par défaut. Elle ajoute `--oracle-path-expected-value` à la commande. L’anti-SL reste indépendant. La courbe de référence a été obtenue sans veto anti-SL.

Pour chaque année LONG disponible, l’entraînement commun réserve les 126 dernières séances admissibles au diagnostic et écarte les issues qui empiètent sur ce bloc. Il faut au moins 1 000 résultats positifs et 1 000 autres observations pour ajuster les deux régressions. Le rapport liste les millésimes effectivement produits. Le fichier `oracle_path/expected_value/manifest.json` détaille les années ignorées et les contrôles. Chaque fichier `ev-AAAA.joblib` contient les trois modèles de son année. Sans millésime admissible, l’entraînement demandé signale une erreur. Allonger alors la période ou décocher l’option.

La case concerne les nouveaux entraînements. Elle ne modifie ni les signaux des anciens modèles, ni le classement appliqué automatiquement par ML Predict, le backtest ou le batch quotidien.

### Simulation

Chaque couple démarre avec la même mise, le 4 janvier 2021, et conserve son capital jusqu’au 1er octobre 2026. Huit simulations supplémentaires couvrent 2 000, 6 000, 8 000 et 10 000 $. Les deux archives à 4 000 $ sont relues après vérification de leurs empreintes. Les quantités sont recalculées à chaque achat. Les portefeuilles ne sont jamais obtenus par multiplication de la courbe à 4 000 $.

Le seul changement de configuration porte sur le capital de départ transmis au portefeuille, au dimensionnement et au simulateur d’exécution. Toutes les valeurs conservent 20 places, des actions entières, un minimum de 50 $ par ligne, un risque de 1,25 % par entrée, un poids maximal de 20 % et une limite de 1× sur les achats. Entrée à l’ouverture J+1, stop à 5 %, sans TP ni stop suiveur, vente à l’ouverture de la onzième séance. Frais de 0,08 % par côté et financement du solde négatif à 6,5 % par an sur 252 séances. Aucune intervention de GPT, de l’utilisateur, du filtre anti-SL ou du régime SPY.

Un écart positif de drawdown en points signifie que la perte maximale devient moins profonde. Le drawdown intrajournalier est celui constaté sur les valorisations disponibles du simulateur. La couverture des bougies de cinq minutes est partielle et le moteur utilise alors les prix journaliers. Les prix de clôture incluent les frais et le financement. Les positions encore ouvertes comptent dans le capital final valorisé et sont exclues du taux gagnant.

Les cinq montants utilisent les mêmes dates, les mêmes titres candidats et les mêmes modèles. Ce sont des tests de sensibilité dépendants. Les compter comme cinq échantillons indépendants donnerait une confiance excessive.

## Résultats sur 1 443 séances

| Départ | Rendement B | B reclassé | DD max B | DD max reclassé | Gagnants B | Gagnants reclassés |
|---:|---:|---:|---:|---:|---:|---:|
| 2 000 $ | +205,38 % | +178,32 % | −40,12 % | −44,24 % | 36,96 % | 35,95 % |
| 4 000 $ | +297,35 % | +364,60 % | −40,99 % | −38,60 % | 37,63 % | 36,02 % |
| 6 000 $ | +211,66 % | +211,12 % | −50,03 % | −41,01 % | 37,11 % | 35,61 % |
| 8 000 $ | +191,78 % | +401,88 % | −47,83 % | −36,42 % | 36,76 % | 36,52 % |
| 10 000 $ | +104,68 % | +385,98 % | −49,91 % | −40,82 % | 36,58 % | 35,31 % |

![Rendement et drawdown par montant](../../artifacts/research/us_b_ev_capital/20261212-v1/comparison.png)

Le reclassement améliore simultanément le rendement et le DD à 4 000, 8 000 et 10 000 $. À 6 000 $, le gain de 9,03 points sur le DD coûte 32,39 $ de capital final. À 2 000 $, le reclassement perd 541,14 $ par rapport à B et creuse le DD de 4,12 points. Le taux de réussite baisse à chaque montant. Sur la pire fenêtre de vingt séances, le reclassement aggrave la perte dans quatre cas sur cinq.

À 4 000 $, les différences de quantités sur les achats communs expliquent 2 769 $ des 2 818 $ de gains clôturés supplémentaires. À 8 000 et 10 000 $, les achats propres à chaque portefeuille expliquent respectivement 13 860 $ et 25 723 $ de l’écart de gains clôturés. Les priorités, les quantités entières et le capital disponible modifient les opérations suivantes. Le meilleur capital observé ne permet donc pas de déduire une mise optimale.

## À quoi sert la sélection per-symbol ?

Dans le [test d’espérance à 4 000 $](us_b_expected_value_20261212.md), laisser l’espérance choisir les noms parmi les titres Oracle évaluables donne +278,05 %, DD −46,03 %, réussite 29,99 %. Conserver les noms choisis par B puis les trier par espérance donne +364,60 %, DD −38,60 %, réussite 36,02 %. Les deux variantes ont le même nombre de candidats chaque jour, fixé par B, et partagent les mêmes 44 propositions de transition annuelle. Cette comparaison mesure surtout le choix des noms.

La [comparaison Q051 antérieure](../ml/q051_per_symbol_taux_gagnant_annuel_20261109.md) retirait entièrement le per-symbol. Le passage des 179 candidats Oracle bruts au TOP5 LONG filtré améliore la réussite de 26,78 % à 35,01 %, le rendement de +166,88 % à +206,51 % et le DD de −74,62 % à −36,89 %. Cette expérience change aussi le nombre de candidats et leur priorité. Elle utilise un autre profil que B TOP10.

**Conclusion.** Conserver B pour choisir les titres. Suivre séparément le reclassement à capital fixé sur de nouvelles séances avant toute activation dans le batch. L’avantage observé dépend de la mise initiale.

Les dix comptes ont passé les vérifications de configuration, de frais, de valorisation et de trésorerie. [Contrôles](../../artifacts/research/us_b_ev_capital/20261212-v1/validated.json) · [Courbes](../../artifacts/research/us_b_ev_capital/20261212-v1/curves.png) · [Synthèse](../../artifacts/research/us_b_ev_capital/20261212-v1/comparison.csv) · [Par année](../../artifacts/research/us_b_ev_capital/20261212-v1/annual.csv) · [Décomposition des écarts](../../artifacts/research/us_b_ev_capital/20261212-v1/differences.csv)
