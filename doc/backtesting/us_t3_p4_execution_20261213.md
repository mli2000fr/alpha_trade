# P4 — À quelle heure acheter les titres du pilote T3 ?

**P1-A à 9 h 45, heure de New York, est le meilleur candidat à une observation en parallèle de l’ouverture si l’objectif est un drawdown inférieur à 30 %.** Sur les signaux comparables avec 0,10 % de glissement et 0,08 % de frais par côté, les 4 000 $ atteignent 10 047,25 $ (+151,18 %), avec un drawdown maximal intraday de −25,47 %. P1-B réduit davantage la perte maximale, au prix d’un rendement moindre. T3 dépasse 30 % de perte. Le pipeline quotidien reste inchangé.

![Capital et drawdown des deux profils selon l’heure d’entrée](../../artifacts/research/us_t3_p4_execution/20261213-v1/comparison.png)

## Ce que le test mesure

Du 4 janvier 2021 au 1er octobre 2026, 1 443 séances continues, sans remise à zéro annuelle. On conserve les 1 066 décisions d’achat du [pilote T3](us_t3_pilot_dd30_20261213.md) et les [règles de P1-A et P1-B](P1-A_P1-B.md). P1-A module la taille selon le recul entre l’ouverture et le plus bas sur 20 séances. P1-B combine trois mesures de risque. Aucun modèle n’est réentraîné. Le changement d’horaire du portefeuille qui suit le pilote ne modifie pas les décisions futures du pilote.

- Cinq positions maximum, 20 % maximum par ligne, plafond d’achat de 1×, actions entières, minimum de 50 $. Les contraintes de capital et de détention peuvent empêcher un achat.
- Entrées à J+1. À 9 h 30 on prend l’ouverture journalière, à 9 h 35 et 9 h 45 le premier prix de la bougie correspondante. Aucune confirmation de tendance. La décision d’attendre est prise avant la séance.
- SL à 5 % du prix exécuté, arrondi au centime, actif à compter de l’achat. En cas de franchissement à l’ouverture, vente au prix d’ouverture avant glissement. Aucun TP ni trailing. Sortie à l’ouverture de la 11ᵉ séance même si l’achat est retardé. Les sorties antérieures à l’heure d’achat libèrent du capital.
- Frais de 0,08 % à chaque achat et vente. Le glissement simulé augmente le prix d’achat et réduit le prix de vente, y compris au stop. Dividendes intégrés, financement à 6,5 % annualisé sur les soldes négatifs. Le capital final comprend les positions ouvertes. Le taux gagnant porte sur les positions clôturées.
- Les tableaux donnent le rendement cumulé et le drawdown maximal intraday simulé, tous deux en %. Le drawdown est mesuré depuis le plus haut du portefeuille aux points de valorisation disponibles.

## Coûts et achats manqués sur les 1 066 signaux

Toutes les entrées sont à l’ouverture. Chaque cellule donne le rendement / DD maximum à 4 000 $. P4-E indique les médianes de 100 tirages.

| Scénario | T3 | P1-A | P1-B |
|---|---:|---:|---:|
| Référence, frais seuls | +286,59 / −34,69 | +231,50 / −27,33 | +188,36 / −23,39 |
| P4-A, glissement de 0,10 % par côté | +177,20 / −36,30 | +141,33 / −29,52 | +122,67 / −26,56 |
| P4-B, glissement de 0,25 % par côté | +34,85 / −42,36 | +27,33 / −37,09 | +27,70 / −32,25 |
| P4-E, 5 % d’achats manqués, frais seuls | +275,83 / −33,69 | +218,16 / −26,43 | +177,81 / −23,85 |

À 0,25 % par côté, les trois profils dépassent le seuil de perte de 30 % à l’ouverture. Le glissement réel reste à mesurer.

## Horaires sur les 948 signaux comparables

Sur les 1 066 signaux répartis sur 729 séances, 755 ont toutes les bougies du jour d’achat et 193 ont les trois horaires vérifiables malgré des lacunes. Cela donne 948 signaux sur 683 séances, soit 88,9 % des signaux. Les 118 exclusions comprennent 37 séries absentes, 36 ouvertures incohérentes avec le journalier au-delà de 1 %, 3 ouvertures absentes et 42 séries sans au moins un des deux prix retardés.

La disponibilité des trois prix est vérifiée a posteriori pour comparer les horaires. Cette sélection peut introduire un biais. La référence de cette section applique les mêmes exclusions et le même traitement intraday que les achats retardés. Comparer directement les résultats de cette section à ceux des 1 066 signaux mélangerait l’effet de l’horaire et celui de la couverture.

| Heure de New York | Glissement par côté | T3 | P1-A | P1-B |
|---|---:|---:|---:|---:|
| 9 h 30 | 0 % | +242,06 / −34,64 | +178,38 / −27,00 | +160,01 / −23,69 |
| 9 h 35, P4-C | 0 % | +219,05 / −35,34 | +182,81 / −27,65 | +148,77 / −24,00 |
| 9 h 45, P4-D | 0 % | +305,19 / −31,37 | +247,15 / −25,00 | +192,38 / −21,99 |
| 9 h 30 | 0,10 % | +160,98 / −36,39 | +123,22 / −29,47 | +102,24 / −28,43 |
| 9 h 35 | 0,10 % | +141,21 / −37,89 | +122,61 / −30,10 | +94,89 / −25,90 |
| 9 h 45 | 0,10 % | +179,25 / −32,49 | **+151,18 / −25,47** | +131,30 / −22,99 |

À 0,10 % de glissement, P1-A passe de 932 à 855 achats entre 9 h 30 et 9 h 45. Le taux gagnant varie de 36,57 % à 36,82 % et l’exposition moyenne de 62,87 % à 59,28 %. Un prix d’entrée différent déplace le stop, change le nombre de titres achetés et peut modifier les places disponibles les jours suivants. Le résultat du portefeuille dépend donc aussi des achats ultérieurs.

| Année | P1-A à 9 h 30 | P1-A à 9 h 45 |
|---|---:|---:|
| 2021 | −0,15 % | +8,61 % |
| 2022 | +26,65 % | +29,17 % |
| 2023 | +27,30 % | +33,75 % |
| 2024 | +1,51 % | +2,67 % |
| 2025 | +6,54 % | +6,85 % |
| 2026 au 1er octobre | +28,21 % | +22,02 % |

## P4-F — Glissement de 0,10 % et achats manqués

Chaque ordre admissible a 5 % de probabilité de manquer. Un même tirage associe les mêmes aléas aux signaux du pilote aux trois horaires. Les ordres admissibles peuvent varier. Les chiffres ci-dessous donnent les médianes sur 100 tirages à 4 000 $. La dernière colonne compte les tirages où 9 h 45 améliore simultanément le rendement et le DD face à 9 h 30.

| Profil | 9 h 30 | 9 h 35 | 9 h 45 | DD inférieur à 30 % à 9 h 45 | Double amélioration |
|---|---:|---:|---:|---:|---:|
| T3 | +155,81 / −35,18 | +135,28 / −36,63 | +167,07 / −31,60 | 13/100 | 83/100 |
| P1-A | +122,65 / −28,64 | +113,02 / −29,35 | +142,75 / −25,20 | 99/100 | 93/100 |
| P1-B | +102,55 / −27,15 | +92,06 / −25,30 | +121,05 / −22,49 | 99/100 | 91/100 |

Pour P1-A à 9 h 45, les 5ᵉ et 95ᵉ centiles de rendement vont de +109,14 % à +188,42 %. Le pire DD atteint −30,61 %. Ces tirages mesurent la sensibilité aux omissions aléatoires sur le même historique. Des problèmes d’exécution concentrés durant les séances difficiles pourraient avoir un effet différent.

## Robustesse et limites

- Pour chacun des trois profils, le retard de 15 minutes améliore les deux mesures sur les 45 capitaux testés, avec et sans glissement de 0,10 %. Ces capitaux de 1 800 à 11 000 $ partagent la même histoire de marché. Ils renseignent sur la sensibilité aux arrondis et au capital disponible.
- Sur les 755 journées d’achat complètes par titre, le résultat de P1-A à frais seuls passe de +154,22 % / −21,27 % à +202,48 % / −19,13 %. En exigeant seulement le prix retardé utile et l’ouverture cohérente, P1-A atteint +197,08 % / −27,46 % à 9 h 35 (961 signaux) et +249,24 % / −25,16 % à 9 h 45 (968).
- Sur 942 signaux avec échéance observable, simulés individuellement sans contrainte de places, le gain moyen net avec 0,10 % de glissement passe de +0,611 % à +0,721 %. L’écart moyen de +0,111 point a un intervalle empirique à 95 % de −0,111 à +0,328 point (3 000 rééchantillonnages par blocs de 22 séances). Il inclut zéro. L’avantage propre au signal reste incertain.
- En cas de bougie manquante le jour de l’achat sur une série partielle, la dernière valorisation est conservée et aucun nouveau stop ne peut être constaté dans le trou. Si la dernière bougie manque, la clôture journalière sert à la valorisation finale du jour. Les jours de détention ultérieurs incomplets peuvent recourir aux données journalières. Certains stops ou creux peuvent échapper à la simulation. Les bougies ne garantissent pas le prix réellement disponible pour un ordre.
- Les comparaisons supplémentaires à coûts identiques ont été ajoutées après les premiers résultats. L’historique a servi à plusieurs recherches. Avant toute adoption, observer en parallèle les achats de 9 h 30 et 9 h 45 sur de nouvelles séances, en conservant les mêmes signaux et en enregistrant les cotations, écarts de prix et ordres manqués.

## Reproduction et contrôles

3 330 simulations dont 1 890 déterministes et 1 440 avec omissions. Le premier lot contient 2 460 simulations, dont 135 témoins reproduits. Le complément en contient 870. Depuis la racine du projet, avec l’environnement Python du projet et les données locales figées, les modules sont exécutés dans cet ordre.

1. [Contrôle des bougies](../../scripts/research/us_t3_p4_tape_20261213.py)
2. [Simulation principale](../../scripts/research/us_t3_p4_execution_20261213.py)
3. [Témoins avec coûts et omissions identiques](../../scripts/research/us_t3_p4_paired_20261213.py)
4. [Validation et courbes](../../scripts/research/us_t3_p4_report_20261213.py)

[Plan initial](../../artifacts/research/us_t3_p4_execution/20261213-v1/plan.json) · [Couverture par titre et séance](../../artifacts/research/us_t3_p4_execution/20261213-v1/coverage.csv) · [Compte à 4 000 $](../../artifacts/research/us_t3_p4_execution/20261213-v1/account4000.csv) · [Années](../../artifacts/research/us_t3_p4_execution/20261213-v1/annual4000.csv) · [Tirages](../../artifacts/research/us_t3_p4_execution/20261213-v1/uncertainty4000.csv) · [Comparaisons appariées](../../artifacts/research/us_t3_p4_execution/20261213-v1/contrasts.csv) · [Intervalles par signal](../../artifacts/research/us_t3_p4_execution/20261213-v1/intervals.csv)

