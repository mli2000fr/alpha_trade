# P2 — Dimensionner les achats selon les baisses nocturnes du titre

**Décision.** Conserver C sans changement. Écarter la réduction individuelle de B. Le plafond commun B2 mérite une vérification indépendante avant toute décision de déploiement. Son avantage final sur B0 est de 493,86 $ et dépend de 2026.

| Portefeuille | Capital final | Cumul | DD max intrajournalier | Gagnants | Exposition moyenne | DD moyen des 5 % pires fenêtres de 63 séances |
|---|---:|---:|---:|---:|---:|---:|
| B0 témoin | 15 894,14 $ | +297,35 % | −40,99 % | 37,63 % | 87,63 % | −28,67 % |
| B1 individuel | 12 214,00 $ | +205,35 % | −36,91 % | 37,29 % | 86,32 % | −24,79 % |
| B2 uniforme | 16 388,00 $ | +309,70 % | −37,81 % | 37,98 % | 85,86 % | −25,49 % |
| C0 témoin | 12 028,49 $ | +200,71 % | −23,77 % | 35,81 % | 63,16 % | −16,88 % |
| C1 individuel | 8 587,67 $ | +114,69 % | −27,77 % | 35,05 % | 63,81 % | −19,26 % |
| C2 uniforme | 7 151,30 $ | +78,78 % | −30,78 % | 35,06 % | 63,91 % | −21,48 % |

![Capital et perte depuis le sommet aux clôtures](../../artifacts/research/us_gap_size/20261212-v1/comparison.png)

## Lecture des résultats

Du 26 novembre 2024 au 8 avril 2025, la variation entre clôtures de B passe de −39,40 % à −29,62 % avec B1 et −33,58 % avec B2. Le pire DD de B2 se déplace au 17 décembre 2021. Sur C, la variation passe de −21,73 % à −25,58 % et −28,80 %. Les 70 pires fenêtres de 63 rendements de clôture parmi 1 381 peuvent se chevaucher.

| Année | B0 | B1 | B2 | C0 | C1 | C2 |
|---|---:|---:|---:|---:|---:|---:|
| 2021 | −13,17 % | −13,28 % | −15,38 % | +18,00 % | +2,64 % | +7,98 % |
| 2022 | +46,16 % | +40,48 % | +43,59 % | +7,55 % | −9,61 % | −12,23 % |
| 2023 | +46,95 % | +40,77 % | +52,51 % | +43,33 % | +56,20 % | +28,68 % |
| 2024 | +12,13 % | +7,39 % | −3,76 % | +14,01 % | +28,98 % | +21,01 % |
| 2025 | +14,04 % | +5,17 % | +29,97 % | +9,20 % | −12,93 % | −3,26 % |
| 2026 au 1er octobre | +66,61 % | +57,66 % | +76,74 % | +32,80 % | +31,91 % | +25,21 % |

B2 termine chacune des cinq premières années sous le capital cumulé de B0. Au 31 décembre 2025, B2 atteint 9 272,15 $ contre 9 539,46 $. Ses 110 stops déclenchés à l’ouverture sur 1 564 transactions clôturées représentent 7,03 %, contre 97 sur 1 419 pour B0, soit 6,84 %. Les dépassements à l’ouverture rapportés au montant total acheté des transactions clôturées passent de 19,14 à 18,64 points de base.

Sur les 914 entrées clôturées communes à B2 et B0, les différences de quantités contribuent pour −2 601,31 $ et les variations de gain unitaire pour +0,58 $. Les opérations propres à chaque portefeuille contribuent pour +3 023,94 $. La différence sur les opérations clôturées est de +423,22 $. Les positions ouvertes et le financement expliquent le solde. Ce calcul est une décomposition comptable et ne démontre aucun avantage prédictif.

Les contrôles ont vérifié les plafonds, les achats, les dates de signal, les sorties et les soldes sur les 1 443 séances. Écart de rapprochement maximal inférieur à 0,000001 $. La couverture à cinq minutes est incomplète et le moteur se replie sur les prix journaliers lorsque nécessaire. Univers rétrospectif, multiples essais sur la même période et cours d’ouverture simulés. Aucun changement de production.

[Comparaison](../../artifacts/research/us_gap_size/20261212-v1/comparison.csv) · [Détail annuel](../../artifacts/research/us_gap_size/20261212-v1/annual.csv) · [Attribution](../../artifacts/research/us_gap_size/20261212-v1/attribution.csv) · [Validation](../../artifacts/research/us_gap_size/20261212-v1/validation.json)

## Protocole fixé avant la comparaison

L’expérience du 12 décembre 2026 reprend les [témoins B et C vérifiés lors de P1](us_oracle_exit_h5_20261212.md). Leurs transactions et valorisations intrajournalières servent directement de références B0 et C0. Seuls les quatre nouveaux portefeuilles nécessitent une nouvelle simulation. La règle P1 de revente à H6 est absente.

Les six portefeuilles commencent à 4 000 $ et restent continus du 1er janvier 2021 au 1er octobre 2026. Chacun conserve ses modèles annuels Oracle H10 et LONG, le TOP10 % Oracle puis jusqu’à dix titres LONG, les prix corrigés, les quantités entières, les contraintes de capital et les frais de 0,08 % par achat et par vente. B exploite 29 variables par titre. C conserve la sélection Q051 et son budget de volatilité de 25 %, réduit à 20 % en alerte. Entrée à l’ouverture J+1, stop à 5 %, sans TP ni trailing, sortie à l’ouverture de la onzième séance. L’achat compte comme première séance. Les positions encore ouvertes à la fin sont valorisées.

Chaque soir J, on mesure pour chaque candidat les 60 valeurs de 1 − ouverture du jour / clôture précédente, jusqu’à J inclus. Une valeur positive mesure une baisse. La moyenne des trois plus fortes baisses, notée L, détermine la fraction du plafond conservée. Le facteur vaut 1 jusqu’à 5 % de baisse moyenne. Au-delà, il vaut 5 % / L avec un minimum de 0,50. Par exemple, pour L = 8 %, le plafond par titre passe de 20 % à 12,5 % du capital. La règle laisse le stop inchangé. Aucun cours de J+1 ne sert au calcul de L.

- **B1 et C1** appliquent la réduction individuellement.
- **B2 et C2** appliquent à tous les candidats la moyenne des facteurs du jour dans leur propre sélection. Le budget théorique total des candidats est identique avant les autres limites. Les arrondis, les titres déjà en portefeuille, les places disponibles et le réinvestissement peuvent modifier l’exposition réalisée.

Le plafond est une limite supplémentaire appliquée après les contrôles du profil. Il ne peut augmenter une quantité approuvée. Le capital non mobilisé reste disponible pour les achats suivants. La simulation ne fait appel ni au courtier ni à un LLM.

## Le signal repère-t-il les futurs franchissements du stop ?

Les 10 492 signaux B et les 9 890 signaux C ont tous 60 observations historiques. Les 90 derniers signaux de chaque profil n’ont pas dix séances complètes pour le diagnostic ci-dessous. Ils restent admis au backtest. On examine ici chaque signal indépendamment du capital. Le premier jour où le plus bas atteint le stop, on vérifie si le prix d’ouverture est déjà inférieur à 95 % du prix d’achat. Les calculs utilisent des prix journaliers sans arrondi du stop au centime.

| Profil | Plafond du titre | Signaux évaluables | Stop touché d’ici H10 | Dont ouverture sous le stop, sur tous les signaux |
|---|---|---:|---:|---:|
| B | Maintenu | 6 195 | 61,05 % | 472 · 7,62 % |
| B | Réduit | 4 207 | 55,19 % | 268 · 6,37 % |
| C | Maintenu | 5 946 | 62,02 % | 424 · 7,13 % |
| C | Réduit | 3 854 | 56,90 % | 253 · 6,56 % |

Le groupe ciblé connaît moins de franchissements à l’ouverture dans cet historique. La différence de fréquence entre plafond réduit et maintenu est de −1,25 point sur B et de −0,57 point sur C. Les intervalles descriptifs à 95 % vont de −2,80 à +0,25 points sur B et de −2,21 à +1,12 sur C. Ils incluent zéro. Ils proviennent de 5 000 rééchantillonnages circulaires par blocs de 22 séances, en conservant ensemble les signaux de chaque date. Des titres et des périodes se répètent. Cette estimation n’intègre pas la sélection entre expériences.

Le moteur distingue aussi des sauts à l’ouverture d’une bougie en cours de séance. Sur les 115 sorties STOP_GAP du témoin B, 97 interviennent à 9 h 30 à New York et 18 plus tard dans la séance. Les 97 premières représentent 2 732,29 $ de perte brute au-delà des 5 %. Les trois plus gros dépassements concernent TTD, SNAP et AGYS, pour 1 049,86 $ au total. Leurs moyennes historiques avant achat étaient respectivement de 3,02 %, 3,11 % et 1,92 %. Aucun des trois ne déclenchait une réduction individuelle.

## Reproduction

À la racine du dépôt, exécuter `python -m scripts.research.us_gap_size_20261212 B1` et répéter avec B2, C1 et C2, chaque fois dans un nouveau dossier de résultat en choisissant une nouvelle version de OUT en cas de réexécution. Puis lancer `python -m scripts.research.us_gap_size_signal_20261212` et `python -m scripts.research.us_gap_size_report_20261212`. Les historiques gelés et les deux témoins P1 sont requis.

[Simulateur](../../scripts/research/us_gap_size_20261212.py) · [Diagnostic des signaux](../../scripts/research/us_gap_size_signal_20261212.py) · [Contrôles et graphiques](../../scripts/research/us_gap_size_report_20261212.py) · [Taux par année](../../artifacts/research/us_gap_size/20261212-v1/signal_rates.csv)
