# P3 — Taille des achats selon les scores des modèles

**Conserver P1-A sans pondération P3.** Du 4 janvier 2021 au 1er octobre 2026, augmenter le poids des achats les mieux notés ne produit aucune amélioration simultanée du rendement et du drawdown sur les 360 comparaisons appariées aux frais de 0,08 % par côté. Le classement initial des titres reste commun. L’étude évalue uniquement la taille des achats après le pilote.

![Courbes du capital et du drawdown, 4 000 dollars au départ](../../artifacts/research/us_t3_p3_confidence/20261213-v1/comparison.png)

## Résultats

La médiane et le pire drawdown sont calculés séparément sur les 45 capitaux de la grille initiale. La colonne DD sous 30 % dénombre les comptes ayant subi une perte maximale strictement inférieure à 30 %. Les deux dernières colonnes donnent les résultats cumulés du compte démarré à 4 000 $.

| Règle | Cumul médian | Pire DD intraday | DD sous 30 % | Cumul à 4 000 $ | DD à 4 000 $ |
|---|---:|---:|---:|---:|---:|
| Pilote T3 à pleine taille | +287,59 % | −35,46 % | 0/45 | +286,59 % | −34,69 % |
| T3 fixe à 85 % | +228,01 % | −30,82 % | 11/45 | +219,88 % | −30,05 % |
| T3 selon score LONG | +209,50 % | −31,33 % | 9/45 | +215,44 % | −30,53 % |
| T3 selon AUC | +215,67 % | −31,67 % | 8/45 | +220,14 % | −31,05 % |
| T3 selon espérance | +222,88 % | −33,39 % | 0/45 | +222,00 % | −32,32 % |
| T3 selon les trois indicateurs | +216,45 % | −32,13 % | 8/45 | +209,29 % | −31,18 % |
| P1-A initial | +228,19 % | −29,06 % | 45/45 | +231,50 % | −27,33 % |
| P1-A selon score LONG | +215,81 % | −29,11 % | 45/45 | +213,12 % | −26,78 % |
| P1-A selon AUC | +220,92 % | −29,90 % | 45/45 | +218,71 % | −28,04 % |
| P1-A selon espérance | +222,15 % | −29,30 % | 45/45 | +212,22 % | −28,46 % |
| P1-A selon les trois indicateurs | +218,85 % | −29,28 % | 45/45 | +220,59 % | −27,35 % |

À 4 000 $, P1-A finit à 13 259,82 $ et P1-A combiné à 12 823,46 $. Les deux gagnent 36,98 % des opérations clôturées. L’exposition moyenne passe de 73,23 % à 73,35 %. La combinaison surpasse son témoin en rendement sur deux des six périodes annuelles. Sur les 45 capitaux, elle améliore le DD dans 14 cas et le rendement dans trois cas distincts.

Avec des frais de 0,18 % par côté sur 49 capitaux, P1-A initial atteint +134,75 % de rendement médian et un pire DD de −32,57 %, contre +129,84 % et −32,63 % pour la combinaison. Aucune variante P3 ne tient un DD sous 30 % sur les 49 montants à ce tarif.

## Les scores élevés correspondent-ils à de meilleures opérations ?

Diagnostic sur les opérations du pilote virtuel, à quantité neutralisée. Sur les 1 066 achats visés, 1 061 sont clôturés et 994 restent après exclusion du démarrage et des lignes sans espérance. Le groupe supérieur regroupe les rangs historiques atteignant au moins 50 %. Les tailles des groupes varient avec la distribution des signaux. Les rendements moyens sont nets des frais et incluent les dividendes attribués. Chaque opération a le même poids.

| Indicateur | Groupe | Nombre | Taux gagnant | Taux de stop | Rendement moyen |
|---|---|---:|---:|---:|---:|
| LONG | Inférieur | 461 | 39,70 % | 54,45 % | +1,19 % |
| LONG | Supérieur | 533 | 34,71 % | 59,47 % | +0,33 % |
| AUC | Inférieur | 499 | 40,08 % | 54,51 % | +1,18 % |
| AUC | Supérieur | 495 | 33,94 % | 59,80 % | +0,27 % |
| Espérance | Inférieur | 487 | 38,19 % | 55,03 % | +0,64 % |
| Espérance | Supérieur | 507 | 35,90 % | 59,17 % | +0,81 % |
| Trois indicateurs | Inférieur | 468 | 39,96 % | 52,99 % | +1,06 % |
| Trois indicateurs | Supérieur | 526 | 34,41 % | 60,84 % | +0,43 % |

L’AUC mesure la qualité du classement du modèle sur sa période de calibration. Elle ne donne pas la probabilité de réussite du signal courant. L’espérance seule montre un rendement moyen supérieur dans le groupe haut, mais cet avantage ne se traduit pas par une amélioration globale à exposition comparable. Ces observations portent sur des titres déjà sélectionnés par B et T3. Elles ne suffisent ni à invalider la sélection initiale ni à justifier une pondération inversée.

## Protocole et vérifications

- Même [pilote T3](us_t3_pilot_dd30_20261213.md) et mêmes décisions que [P1-A](us_t3_p1_risk_20261213.md). Cinq lignes au maximum, LONG uniquement, achat à l’ouverture J+1, minimum 50 $, actions entières, SL5 %, aucun TP ni trailing, sortie à l’ouverture de la 11ᵉ séance. Portefeuille continu sur 1 443 séances. Aucune modification du modèle ou de la production.
- Vérification des dates de disponibilité, du lien entre AUC et modèle LONG par empreinte et de la concordance des scores LONG sur les 10 492 signaux. Les estimations d’espérance proviennent des prédictions annuelles archivées. Les 1 066 décisions du pilote ont un score LONG et une AUC de calibration. Onze décisions de changement d’année n’ont pas d’espérance et gardent un rang neutre pour ce critère.
- Le rang historique de chaque indicateur est la fraction des valeurs inférieures parmi les décisions du pilote des 252 séances précédentes, plus la moitié des ex æquo. Ni la séance en cours ni les rendements réalisés ne participent au calcul. Rang neutre de 0,50 sous 60 valeurs antérieures ou si la donnée manque. La variante principale prend la moyenne simple des trois rangs. Les trois autres variantes les utilisent un à un.
- Pour un rang p entre 0 et 1, T3 reçoit un coefficient de 0,70 + 0,30 × p. La comparaison appariée utilise donc T3 fixe à 85 %. Sur P1-A, on ajoute 0,20 × (p − 0,50) au coefficient de risque individuel, sans dépasser la taille complète du pilote. Le témoin reste P1-A. Ces réglages ont été retenus pour garder une exposition voisine entre les deux branches et leurs témoins.
- 11 règles × 49 capitaux × trois tarifs de 0,08 %, 0,09 % et 0,18 % par côté, soit 1 617 simulations. Les 441 contrôles historiques sont reproduits. Les rendements annuels composés retrouvent les capitaux finaux. Les 45 capitaux principaux forment 8 × 45 comparaisons entre P3 et les témoins, rejouées sur les mêmes séances.
- Sur le compte à 4 000 $, 5 000 rééchantillonnages circulaires par blocs de 22 séances donnent pour P1-A combiné une croissance relative annualisée de −0,58 %, avec un intervalle descriptif à 95 % de −1,65 % à +0,58 %. Les huit intervalles incluent zéro. Ils ne simulent pas à nouveau les achats. La période a déjà servi à explorer plusieurs stratégies. L’univers est rétrospectif, la couverture à cinq minutes partielle avec repli journalier et les achats supposés exécutés au prix d’ouverture.

## Reproduction et données

Depuis la racine du dépôt avec les archives de P1, exécuter [les simulations](../../scripts/research/us_t3_p3_confidence_20261213.py) avec `python -m scripts.research.us_t3_p3_confidence_20261213`, puis [le diagnostic](../../scripts/research/us_t3_p3_confidence_report_20261213.py) avec `python -m scripts.research.us_t3_p3_confidence_report_20261213`.

[Résultats détaillés](../../artifacts/research/us_t3_p3_confidence/20261213-v1/results.csv) · [Par année](../../artifacts/research/us_t3_p3_confidence/20261213-v1/annual.csv) · [Paires](../../artifacts/research/us_t3_p3_confidence/20261213-v1/paired.csv) · [Frais et scénarios défavorables](../../artifacts/research/us_t3_p3_confidence/20261213-v1/stress.csv) · [Scores et coefficients](../../artifacts/research/us_t3_p3_confidence/20261213-v1/allocations.csv) · [Diagnostic](../../artifacts/research/us_t3_p3_confidence/20261213-v1/signal_diagnostic.csv)

