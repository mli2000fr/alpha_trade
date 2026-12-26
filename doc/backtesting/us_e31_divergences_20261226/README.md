# E31 — Les divergences entre fondamentaux et cours aident-elles à dimensionner les achats LONG ?

**Décision du 26 décembre 2026 — ne pas activer E31.** Au tarif de 0,08 % par côté, E31 termine avec 12 661 $ de moins qu’E26 pour 100 000 $ investis au départ. En contrepartie, le recul maximal passe de 22,29 % à 20,81 %. La piste à approfondir est plus simple. Garder les réductions E26 et plafonner les nouveaux achats quand le cours monte malgré une dégradation des indicateurs de l’entreprise.

![Capitaux simulés et baisse de novembre 2024 à avril 2025](e31.png)

## Ce que la règle observe

Chaque soir de signal, E31 utilise les trois derniers trimestres comparables disponibles. Les dépôts identifiés doivent précéder strictement le signal, le dernier d’au plus 130 jours. Pour limiter les effets saisonniers, trois mesures sont déjà exprimées en évolution sur un an. Ce sont la croissance des ventes, la variation de la marge opérationnelle et celle du flux de trésorerie d’exploitation rapporté aux ventes. E31 compare chaque mesure du trimestre récent à sa moyenne des deux trimestres précédents. Une majorité de deux détermine le sens de la trajectoire. Un ralentissement de la croissance peut donc constituer une dégradation même si l’entreprise vend davantage.

Pour les cours, deux variations de même signe parmi les 5, 20 et 60 dernières séances déterminent la direction. Les 61 clôtures doivent être disponibles et cohérentes. Le [protocole](protocole.md) fixe deux changements sur la variante E26 à cinq indicateurs suivie dans E28.

- **Comptes en amélioration et cours en baisse.** Rétablir la taille initiale B29 si E26 l’avait réduite. Cela change 35 propositions sur 26 titres.
- **Comptes en dégradation et cours en hausse.** Plafonner le montant à 50 % de B29 et conserver toute réduction plus forte déjà décidée par E26. Cela change 81 propositions sur 53 titres.

Dans les autres cas, conserver E26. Sur 860 propositions du pilote couvrant 257 titres, 515 ont les données requises et 116 changent effectivement de taille. Aucun titre n’est ajouté ni exclu. [Décisions, dates de dépôt, trajectoires et coefficients](decisions.csv)

## Portefeuilles simulés

Les simulations commencent en 2021 à 100 000 $. Elles ont un parcours commun jusqu’à la clôture du 3 janvier 2022, où chaque compte vaut 93 717 $ au premier tarif ou 89 112 $ au second. La comparaison porte ensuite sur 1 190 séances du 4 janvier 2022 au 1er octobre 2026. Les frais s’appliquent à l’achat et à la vente. Les reculs maximaux sont mesurés en séance depuis le début de la comparaison. Les comptes ont leurs propres liquidités, positions en actions entières, dividendes, intérêts et protections du moteur B29.

| Règle | Capital à 0,08 % | Recul maximal | Capital à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| E26 cinq indicateurs | **444 389 $** | −22,29 % | 322 550 $ | −24,29 % |
| E31 avec les deux changements | 431 729 $ | −20,81 % | 316 053 $ | −22,60 % |
| Rétablissement seul | 435 578 $ | −21,72 % | 312 983 $ | −24,08 % |
| Plafond seul sur E26 | 441 094 $ | **−20,38 %** | **326 692 $** | **−22,07 %** |
| Plafond seul sur B29 | 391 377 $ | −22,80 % | 287 143 $ | −23,66 % |
| E31 avec cours relatifs au SPY | 392 695 $ | −20,83 % | 287 228 $ | −22,35 % |
| Dernier trimestre et une séance | 400 778 $ | −22,56 % | 290 342 $ | −24,17 % |
| Plafond si comptes et cours baissent ensemble | 343 327 $ | −21,00 % | 260 045 $ | −22,52 % |

Les trajectoires dépassent l’instantané de 30 950 $ à frais usuels. Les deux variantes modifient des achats différents et changent simultanément les horizons financiers et boursiers. Ce test n’isole donc pas la contribution de chaque horizon. Les 95 grands gains comptabilisés au tarif usuel sont conservés en nombre par E26, E31 et le plafond seul. Les montants gagnés peuvent varier.

Les contrôles à 4 000 $ donnent respectivement 15 160,96 $ pour B29, 17 169,14 $ pour E26, 16 659,19 $ pour E31 et 16 990,25 $ pour le plafond seul à 0,08 %. Les clôtures de B29 et E26 concordent avec E30 aux deux capitaux et aux deux tarifs à 0,000001 $ près. [Tous les portefeuilles](portfolios.csv)

## Les quatre situations donnent-elles des résultats différents ?

Les rendements ci-dessous sont les moyennes simples des sorties théoriques à dix séances, frais usuels et stop de 5 % compris. Les dénominateurs comptent uniquement les résultats disponibles. Les événements peuvent se chevaucher pour un même titre.

| Comptes | Cours | Sélections LONG évaluées | Rendement moyen | Propositions du pilote évaluées | Rendement moyen | Stop en trois séances du pilote |
|---|---|---:|---:|---:|---:|---:|
| Amélioration | Baisse | 1 321 | +0,75 % | 135 | +2,22 % | 31,85 % |
| Dégradation | Hausse | 1 238 | −0,29 % | 89 | −0,13 % | 38,20 % |
| Amélioration | Hausse | 1 288 | +0,18 % | 72 | +0,07 % | 29,17 % |
| Dégradation | Baisse | 2 112 | +0,55 % | 214 | +1,56 % | 25,70 % |

Le groupe en amélioration malgré une baisse semble favorable en moyenne. Mais sur 138 propositions, E26 en laissait déjà 103 à pleine taille. Rétablir les 35 autres pèse sur le capital final. La moyenne simple traite tous les titres à égalité, alors que le portefeuille dépend du montant, de la date, de la protection et des gains réinvestis.

De même, sur les 89 hausses malgré une dégradation, les 8 propositions déjà ramenées à 25 % par E26 ont un rendement théorique moyen de −3,69 %. Les 81 réellement plafonnées par E31 sont à +0,22 %. Le risque du groupe global surestime donc celui des achats auxquels le nouveau plafond s’applique. [Groupes complets et sous-groupes modifiés](cohorts.csv)

## Fin 2024 et début 2025

| Variation aux clôtures | B29 | E26 | E31 | Plafond seul |
|---|---:|---:|---:|---:|
| Du 26 novembre 2024 au 8 avril 2025 | −21,05 % | −19,75 % | −18,42 % | **−18,14 %** |
| 2022 depuis le 3 janvier | +32,50 % | +35,33 % | +38,26 % | +36,81 % |
| 2023 | +57,99 % | +61,44 % | +60,76 % | +62,10 % |
| 2024 | +49,62 % | +54,41 % | +51,80 % | +51,88 % |
| 2025 | +31,20 % | +38,42 % | +35,70 % | +36,37 % |
| 2026 jusqu’au 1er octobre | −1,32 % | +1,54 % | +0,62 % | +2,46 % |

Le sommet local du 27 novembre 2024 est commun aux quatre comptes. Les capitaux restent investis entre les années. [Périodes et reculs aux clôtures](periods.csv)

**Exemple PRIM, signal du 3 février 2025.** L’action perd 2,14 % le jour même. Sur 5, 20 et 60 séances, ses variations sont de +8,79 %, −2,29 % et +16,77 %. La majorité reste haussière. La croissance annuelle des ventes ralentit de 12,40 % à 10,64 % puis 7,82 %. L’amélioration annuelle de la marge opérationnelle ralentit aussi. Le 4 février, E26 achète 503 actions et E31 en achète 250. Au stop du 18 février, les pertes nettes simulées sont respectivement de 1 961 $ et 975 $. Le plafond a également réduit des gains, notamment sur CALX en janvier. [Transactions concernées](changes.csv)

## Robustesse et limites

- Face à E26, la différence de rendement moyen journalier d’E31 vaut −0,31 point de base à 0,08 % par côté et −0,24 à 0,18 %. Face à B29, les différences valent +0,90 et +1,14. Aucune des quatre comparaisons n’est significative après correction de Holm aux blocs de 20 séances. Même conclusion à 10 et 40 séances. Le critère de recul est satisfait, ceux de capital et de significativité échouent. [Tests appariés](bootstrap.csv)
- À nombre de changements inchangé dans chaque groupe d’année et de taille E26, 7 redistributions sur 100 atteignent ou dépassent le capital final E31 à frais usuels et 12 à frais élevés. Ces simulations rétrospectives ne valident pas la rentabilité future. [Redistributions](controls.csv)
- **Contrôle ajouté après les premiers résultats.** À 0,08 %, l’exposition moyenne du plafond seul est de 66,52 % contre 69,79 % pour E26. En ajustant uniformément les tailles E26 pour retrouver 66,52 % d’exposition, on obtient 414 706 $ et −21,31 % de recul, contre 441 094 $ et −20,38 % avec le plafond ciblé. Mais en redistribuant les plafonds uniquement parmi les titres en hausse classés, 42 essais sur 100 atteignent au moins son capital, 22 limitent autant le recul et 11 font les deux. La part propre aux indicateurs financiers reste incertaine. [Méthode](diagnostic.md) et [résultats](extra.csv)
- L’historique a servi aux expériences antérieures. Les archives SEC permettent de reconstituer des dates publiques de dépôt, sans établir la date de réception locale. Les données intrajournalières incomplètes utilisent le repli quotidien du moteur antérieur. Aucune connexion EODHD, aucune modification du batch, d’E28 ou des comptes Alpaca.

## Reproduction hors ligne

Les observations, ordres et courbes détaillées sont conservés dans `artifacts/research/us_e31_divergences/20261226-v1`. Le [manifeste](manifest.json) récapitule la décision et les empreintes des fichiers.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e31_divergences
.\.venv\Scripts\python.exe -m scripts.research.us_e31_controls
.\.venv\Scripts\python.exe -m scripts.research.us_e31_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e31_divergences.py
~~~
