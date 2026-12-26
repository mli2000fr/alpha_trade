# E1 · Consensus B29 au dernier rang achetable

**Décision du 22 décembre 2026 — ne pas activer E1.** Information insuffisante avec 13 décisions modifiées pour un seuil de 50. Le rendement net recule dans les dix scénarios de capital et de frais. À 4 000 USD, le recul maximal en séance s’aggrave de plus de deux points aux deux tarifs. Ces données ne permettent pas de conclure que le consensus serait systématiquement défavorable. Conserver le départage actuel, sans élargir les égalités.

## Résultat net du 4 janvier 2021 au 1er octobre 2026

1 443 séances US, 4 000 USD initiaux, 8 puis 18 points de base (pb) par achat et par vente. Témoin P2 brut + P4 avec protection mixte. Les valeurs finales comprennent les positions encore ouvertes, marquées au dernier cours disponible.

| Mesure | Témoin 8 pb | E1 8 pb | Témoin 18 pb | E1 18 pb |
|---|---:|---:|---:|---:|
| Valeur finale, USD | 15 160,96 | 12 298,51 | 10 803,00 | 9 382,34 |
| Rendement cumulé | +279,02 % | +207,46 % | +170,08 % | +134,56 % |
| Moyenne journalière nette, pb | 10,46 | 9,06 | 8,10 | 7,18 |
| Recul maximal aux clôtures | −21,09 % | −24,26 % | −24,22 % | −26,88 % |
| Recul maximal en séance | −22,61 % | −25,20 % | −25,54 % | −27,81 % |
| Pire journée | −5,60 % | −5,55 % | −5,63 % | −5,72 % |
| Exposition moyenne | 68,45 % | 68,33 % | 67,98 % | 68,05 % |
| Frais, USD | 2 240,16 | 2 152,88 | 4 085,90 | 4 080,57 |
| Campagnes clôturées | 1 031 | 1 035 | 1 031 | 1 036 |
| Stops | 568 | 578 | 568 | 579 |
| Gains nets ≥ 15 % | 108 | 98 | 107 | 97 |
| Séances sous protection | 95 | 112 | 109 | 120 |

**Critère principal.** Écart quotidien E1 moins témoin sur toutes les séances, y compris les jours sans ordre. À 8 pb, −1,40 pb/jour, intervalle descriptif à 95 % [−4,83 à +1,73]. À 18 pb, −0,92 pb/jour [−4,45 à +2,29]. Les deux intervalles incluent zéro.

[20 portefeuilles](portefeuilles.csv) · [Courbes et rendements à 8 pb](quotidien_8.csv) · [À 18 pb](quotidien_18.csv) · [Rapprochement](rapprochement.csv)

## Pourquoi un bon résultat par signal n’a pas suffi

L’[audit initial](../../audit/us_pipeline_recherche_20261222/README.md) trouvait +0,958 % sur les 2 808 signaux unanimes avec résultat qualifié. E1 conserve les 10 492 signaux CONTROL, dont 2 933 unanimes avant toute vérification de rendement futur. Les votes sont établis sans lire les labels. Seule une égalité à la limite du nombre de places disponibles permet de changer le panier.

- Le témoin rencontre 52 égalités à la limite. Sur sa propre trajectoire, E1 en rencontre 50 et change le panier 13 fois, soit 0,90 % des séances. Les deux tarifs partagent les mêmes 13 interventions.
- Pour chaque intervention, une copie du compte E1 juste avant achat permet de vérifier ce qu’aurait acheté ce même compte sans le vote. La comparaison de ces deux choix isole l’effet direct. Les deux portefeuilles continus, eux, achètent des ensembles de titres différents lors de **299 séances**, effets en chaîne inclus. Ces nombres ne s’additionnent pas.
- À 8 pb, E1 reprend 82 des 108 grandes hausses du témoin au même symbole et à la même entrée. 81 restent au-dessus du seuil, soit 75 % des 108. E1 manque 26 entrées et trouve 17 autres grandes hausses. Les résultats nets sont rapportés au montant de l’achat initial, ajustements mixtes et dividendes compris.
- Sur les 2 862,45 USD d’écart final à 8 pb, les campagnes clôturées aux clés d’entrée différentes expliquent comptablement −2 358,13 USD, les campagnes communes −553,71 USD et les valorisations résiduelles +49,39 USD. Cette décomposition dépend de la taille des comptes au fil des séances.

**Exemple du premier changement.** À l’ouverture du 23 février 2022, TSLA et DDS ont le même rang combiné de 6. E1 privilégie DDS. Ses trois actions achetées 239 USD sortent sur franchissement du stop à 225,01 USD le jour même, soit −6,01 % net. Le témoin achète TSLA et perd 5,16 %. Le 24, le témoin peut acheter une action DDS à 216 USD et la revend 262,13 USD à échéance, soit +21,18 % net. E1 ne reprend pas DDS ce jour-là. Le même titre peut donc avoir deux effets très différents sur le portefeuille.

[13 changements directs](changements.csv) · [Égalités](egalites.csv) · [Capture et attribution](capture.csv) · [Grands gains à 8 pb](grands_gains_8.csv) · [À 18 pb](grands_gains_18.csv) · [Ordres témoin](../../../artifacts/research/us_e1_b29/20261222-v1/reference_8_orders.csv) · [Ordres E1](../../../artifacts/research/us_e1_b29/20261222-v1/E1_8_orders.csv)

## Répartition dans le temps

Les comptes continuent d’une année à l’autre. En 2023 les mêmes titres sont achetés, avec des montants différents. La plus forte divergence apparaît en 2025.

| Année | Témoin 8 pb | E1 8 pb | Témoin 18 pb | E1 18 pb | Interventions | Jours aux achats différents |
|---|---:|---:|---:|---:|---:|---:|
| 2021 | −4,55 % | −4,55 % | −8,82 % | −8,82 % | 0 | 0 |
| 2022 | +32,32 % | +36,70 % | +25,10 % | +32,44 % | 5 | 60 |
| 2023 | +57,23 % | +56,35 % | +48,10 % | +47,59 % | 0 | 0 |
| 2024 | +44,09 % | +39,71 % | +36,91 % | +33,48 % | 1 | 29 |
| 2025 | +33,17 % | +14,10 % | +23,30 % | +8,30 % | 3 | 122 |
| 2026 au 1er octobre | −0,52 % | −5,45 % | −5,30 % | −8,96 % | 4 | 88 |

## Contrôles de robustesse

- **100 permutations** par niveau de frais à 4 000 USD. Chaque trajectoire recalcule ses propres égalités. Avec 8 pb, la médiane vaut +213,50 % et l’étendue va de +124,21 % à +384,93 %. 53 permutations dépassent E1, 13 dépassent le témoin et 16 subissent une baisse supérieure à 30 %. Avec 18 pb, médiane +130,73 %, extrêmes +66,32 % et +252,27 %, respectivement 46, 19 et 40 permutations. Ces fréquences décrivent la sensibilité du départage sur cette histoire.
- **Capital initial** de 2 000, 4 000, 6 000, 8 000 ou 10 000 USD. E1 termine derrière dans les 10 comparaisons et creuse le recul maximal en séance dans 9 sur 10.
- **Coûts variables en complément.** Application du barème de l’étude P5 aux ordres réalisés à 8 pb, avec un coût minimal de 8 pb et un repli à 18 pb quand les données manquent. Déduction du seul supplément par jour. Témoin +275,28 %, E1 +204,12 %. Ce contrôle conserve les quantités et décisions déjà simulées. Les comparaisons principales à 8 et 18 pb recalculent réellement le compte, ses tailles et sa protection.
- **Incertitude.** Bootstrap stationnaire apparié, 5 000 tirages, longueur moyenne 20 séances, contrôles à 10 et 40, graine 20261222. Test global SPA avec recentrage cohérent sur les deux hypothèses de frais, puis Holm unilatéral. Les statistiques de gain sont toutes deux négatives, le maximum tronqué à zéro vaut zéro, p globale 1 et p ajustées 1. Aucun avantage démontré. Ces corrections ne couvrent ni la sélection initiale de l’unanimité après examen des résultats ni les recherches antérieures.

[Années](annuel.csv) · [100 tirages par tarif](permutations.csv) · [Synthèse](aleatoire.csv) · [Incertitude](incertitude.csv) · [Coûts variables](couts_variables.csv)

## Protocole et limites

1. Reconstitution à J des quatre classements CONTROL, N10, LEAF200 et ABSNET sur le même groupe Oracle de 179 titres par séance. Dix premiers LONG, probabilité strictement supérieure à 0,50, AUC locale au moins 0,50. Vérification des probabilités CONTROL, dates de disponibilité archivées, identités des modèles et sélections des [variantes du 15 décembre](../protocole_b_chevauchement_labels_20261215.md). Les 44 signaux sans espérance aux frontières annuelles gardent l’ordre de référence.
2. Rang combiné égal à l’indice T3 augmenté du rang moyen décroissant du score P2. À J+1, projection des sorties et du pouvoir d’achat du pilote avec les seules ouvertures. Exclusion des titres déjà présents avant les sorties, des titres bloqués et des limites de concentration. Priorité stable aux unanimes uniquement dans le groupe exactement à cheval sur le dernier achat. Aucun changement si le panier reste identique ou si un vote du groupe manque. Le tirage aléatoire classe le même groupe par empreinte de la graine, du numéro, de J et du symbole.
3. Chaque portefeuille pilote virtuel de 100 000 USD fonctionne à 8 pb comme dans l’étude mixte d’origine. Les comptes suiveurs indépendants à 8 et 18 pb reçoivent ses cibles, appliquent les tailles P1-A, P2 et P4 et leur propre protection mixte. Cinq places, plafond 20 %, parts entières pour le suiveur, frais à chaque mouvement, dividendes, stop 5 % avec franchissements et sortie à l’ouverture J+11. Témoin vérifié séance par séance à 4 000 USD et 8 pb contre le moteur standard. Les dix rendements et reculs maximaux témoins reproduisent l’[étude antérieure](../../audit/us_pipeline_recherche_20261222/protection.csv). Pour les quatre trajectoires principales, recalcul indépendant des 5 772 valorisations de clôture depuis les mouvements, les créances de dividendes et les cours.
4. **Limites.** Simulation historique déjà explorée sur les modèles B annuels. Elle ne valide ni le lot PAPER actuel ni l’existence de quatre prédictions publiées avant ouverture en conditions réelles. La simulation utilise les ouvertures comme le moteur historique. Les stops et le recul intrajournalier reposent sur des barres de cinq minutes, parfois partielles. À 8 pb, repli journalier pour 1 068 des 7 248 observations titre-séance du témoin et 1 035 sur 7 242 pour E1. Aucun carnet d’ordres simulé. La mesure de recul reste approximative. Les données après le 1er octobre 2026 restent réservées.
5. Les 220 trajectoires comprennent 20 comptes de comparaison et 200 comptes aléatoires. Le pilote commun aux niveaux de frais explique la dépendance des expériences. Aucune modification du batch, de P5, du courtier ou de la planification. Aucune activation d’EODHD.

## Reproduction locale

Depuis la racine, avec les archives locales. La première commande prépare les cours et exécute le moteur témoin. La seconde vérifie ou fige le protocole avant le test. La troisième vérifie les résultats et génère les tableaux. Les fichiers d’entrée volumineux restent dans les archives locales du projet.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e1_inputs
.\.venv\Scripts\python.exe -m scripts.research.us_e1_b29
.\.venv\Scripts\python.exe -m scripts.research.us_e1_report
.\.venv\Scripts\python.exe -m pytest -q -o addopts="" --no-cov tests/test_us_e1_b29.py tests/test_winner_pilot.py tests/test_winner_pilot_intraday.py tests/test_q051_virtual_p2.py tests/test_q051_mixed_paper.py
~~~

[Manifeste et empreintes](manifest.json) · [Préparation](../../../scripts/research/us_e1_inputs.py) · [Replay](../../../scripts/research/us_e1_b29.py) · [Contrôles](../../../scripts/research/us_e1_report.py) · [Tests](../../../tests/test_us_e1_b29.py)
