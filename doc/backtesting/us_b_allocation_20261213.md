# Piste 3 — Robustesse du reclassement selon l’allocation

Les fractions améliorent simultanément le rendement et le drawdown maximal des deux portefeuilles à 2 000 $ seulement. Le budget quotidien réduit le drawdown dans neuf comparaisons sur dix, au prix d’une très forte réduction du rendement dans les dix. La répartition proportionnelle diminue le rendement dans neuf cas sur dix. Aucune variante ne justifie de modifier le batch.

## Comparaisons par capital initial

Chaque case contient le rendement cumulé et le DD maximal intraday. Les 10 témoins ont été rejoués pour contrôler la reproduction des [résultats d’origine](us_b_marginal_capital_20261213.md).

| Profil | Départ | Témoin | Fractions | Proportionnel | Budget quotidien de 10 % |
|---|---:|---:|---:|---:|---:|
| T0 | 2 000 $ | +178,32 / −44,24 % | +298,67 / −42,56 % | +158,73 / −42,55 % | +34,49 / −29,77 % |
| T0 | 4 000 $ | +364,60 / −38,60 % | +211,31 / −41,26 % | +133,08 / −42,96 % | +28,45 / −29,40 % |
| T0 | 6 000 $ | +211,12 / −41,01 % | +222,41 / −42,38 % | +170,31 / −42,29 % | +48,62 / −31,20 % |
| T0 | 8 000 $ | +401,88 / −36,42 % | +294,02 / −41,38 % | +133,73 / −40,64 % | +15,20 / −37,72 % |
| T0 | 10 000 $ | +385,98 / −40,82 % | +232,82 / −41,41 % | +141,47 / −42,08 % | +35,41 / −31,75 % |
| T3 | 2 000 $ | +224,19 / −36,52 % | +470,10 / −35,78 % | +125,34 / −42,56 % | +15,42 / −27,15 % |
| T3 | 4 000 $ | +372,93 / −34,36 % | +377,86 / −42,52 % | +169,13 / −42,26 % | +17,48 / −31,83 % |
| T3 | 6 000 $ | +184,45 / −41,59 % | +397,71 / −42,32 % | +190,15 / −42,51 % | +17,48 / −31,01 % |
| T3 | 8 000 $ | +340,35 / −38,43 % | +292,84 / −42,35 % | +167,18 / −42,24 % | +15,42 / −33,18 % |
| T3 | 10 000 $ | +353,40 / −40,40 % | +313,97 / −42,31 % | +168,96 / −42,07 % | +7,12 / −31,60 % |

![Effet du montant de départ](../../artifacts/research/us_b_allocation/20261213-v1/comparison.png)

## Ce que les variantes permettent de distinguer

- **Fractions.** Les achats restent séquentiels, dans le même ordre de priorité, avec une précision au millionième d’action par défaut inférieur. L’hypothèse s’applique à tous les titres et aux protections, sans contrôle de disponibilité chez le courtier. Le minimum de 50 $ reste fixe. Le premier écart de titres entre les cinq capitaux apparaît le 19 février 2021 sur NTRA. Après BIDU, T3 à 2 000 $ dispose de 42,58 $ et ne peut pas acheter NTRA. T3 à 4 000 $ y consacre 85,18 $. Les seuils en dollars, l’arrondi du stop au centime et la composition des positions peuvent encore modifier les rangs et le parcours ultérieur.
- **Proportionnel.** On réserve, dans l’ordre des rangs, le minimum en actions entières permettant d’atteindre 50 $ pour chaque candidat admissible et finançable. Le reliquat est réparti en proportion du montant restant pour atteindre la cible de chaque ligne, avec arrondi inférieur puis distribution des plus grands restes. La capacité et les limites sont revérifiées à chaque achat. Ce choix réduit la priorité des premiers titres. À 4 000 $, T3 passe de 1 427 à 2 034 trades clôturés, avec une exposition de 85,46 % contre 88,49 %.
- **Budget quotidien.** Plafond de nouvelles entrées égal à 10 % de la valeur du compte à l’ouverture après les ventes, hors frais et sans cumul des budgets. Ce choix correspond à un dixième pour dix séances de détention maximale. À 4 000 $, l’exposition moyenne de T3 descend à 49,38 %. La baisse du DD s’accompagne d’une perte de 355,45 points de rendement cumulé.

![Capital et drawdown à la clôture pour 4 000 dollars](../../artifacts/research/us_b_allocation/20261213-v1/curves.png)

## Règles et contrôles

Du 4 janvier 2021 au 1er octobre 2026, 1 443 séances sans réinitialisation. Les 10 492 candidatures historiques de B sur 1 429 dates sont communes aux simulations. [T0 et T3](us_b_marginal_20261213.md) partagent le reclassement par espérance nette après Oracle et le modèle par titre. T3 ajuste la priorité des espérances positives selon le risque de baisse supplémentaire, estimé sur 60 séances avec les positions réelles de chaque simulation à la clôture précédente. Les 44 signaux de transition annuelle sans espérance conservent leur rang initial. Aucun réentraînement, aucun filtre anti-SL.

Entrée à l’ouverture suivante. SL de 5 % arrondi au centime, sans TP ni trailing, sortie à l’ouverture de la 11e séance. Risque de 1,25 % par entrée, limité de fait par le poids maximal de 20 % par titre, 20 positions et plafond de 1× sur les achats. Au plus 10 entrées par titre sur 90 jours calendaires, exclusion de 90 jours après trois pertes consécutives. Frais de 0,08 % par côté, intérêts débiteurs de 6,5 % annualisés sur 252 séances, dividendes enregistrés et positions finales valorisées. Les cours 5 minutes sont remplacés par les données journalières en cas de couverture insuffisante ou de base de prix incompatible. L’heure de franchissement du stop est alors inconnue. Le DD intraday mesure les points disponibles et peut sous-estimer une perte intermédiaire.

Le simulateur de recherche spécialisé reproduit les dix témoins du moteur Winner, avec vérification des achats, des ventes, des prix, quantités, dates, résultats et valorisations à cinq minutes et quotidiennes à 0,0000001 $ près. Rapprochement du capital final avec les résultats réalisés et latents, les frais et le financement pour chaque variante. Les cinq montants partagent le même historique et ne sont pas cinq validations indépendantes. Les achats au prix d’ouverture avec calcul sur cette même ouverture restent une approximation d’exécution.

## Reproduction et données

Depuis la racine, avec les archives d’origine disponibles, exécuter dans l’ordre les modules Python suivants. Les sorties de recherche utilisent un répertoire dédié, à versionner pour préserver une ancienne exécution.

1. [Préparation des historiques](../../scripts/research/us_b_allocation_20261213_prices.py) — `python -m scripts.research.us_b_allocation_20261213_prices`
2. [Simulations et vérification des témoins](../../scripts/research/us_b_allocation_20261213.py) — `python -m scripts.research.us_b_allocation_20261213`
3. [Contrôles et graphiques](../../scripts/research/us_b_allocation_20261213_report.py) — `python -m scripts.research.us_b_allocation_20261213_report`

[Résultats et écarts par rapport au témoin](../../artifacts/research/us_b_allocation/20261213-v1/pairs.csv) · [Détail annuel, DD de clôture](../../artifacts/research/us_b_allocation/20261213-v1/annual.csv) · [Vérifications](../../artifacts/research/us_b_allocation/20261213-v1/validation.json)
