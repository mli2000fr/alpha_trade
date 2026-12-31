# E111-B · Rejeu des quatre portefeuilles adaptatifs

**Aucune des quatre variantes ne dépasse le Top 10 sur la période complète.** B1 obtient le meilleur solde adaptatif. B2 améliore le mélange fixe mais perd du terrain face à chacun des trois classements fixes. B3 et B4 réduisent les replis en engageant moins de capital. Le contrôle complémentaire à taille fixe explique une grande partie de ce bénéfice.

[Comparaison interactive](comparaison.html) · [Résultats des cinq scénarios](resultats.csv) · [Protocole](protocole.md) · [Diagnostic E111-A](../us_e111_fiabilite_20261231/README.md)

![Soldes et replis des variantes et du Top 10](e111b.png)

## Résultat principal

Chaque compte part de **5 000 $ le 4 janvier 2021**. Le capital est réinvesti sans remise à zéro annuelle. Les frais de 0,08 % à chaque achat et vente sont déduits. La performance de 2026 est partielle. Le dernier signal remonte au 16 octobre, la couverture Oracle devient insuffisante ensuite. Toutes les positions sont soldées au plus tard le 2 novembre. Le capital reste en espèces jusqu’au 30 décembre 2026.

| Compte | Solde final | Gain total | Par an | Repli maximal | Exposition moyenne | 2026 partiel |
|:--|--:|--:|--:|--:|--:|--:|
| Top 10 LONG, témoin B29 | 13 455 $ | +169,11 % | +17,98 % | −24,10 % | 63,1 % | −8,73 % |
| Rangs LONG et Oracle | 13 204 $ | +164,07 % | +17,61 % | −26,21 % | 62,9 % | −0,91 % |
| B5 avec pente Oracle | 12 417 $ | +148,35 % | +16,41 % | −26,40 % | 62,9 % | +19,54 % |
| Mix fixe à 50/50 | 8 794 $ | +75,89 % | +9,89 % | −22,65 % | 50,0 % | +0,20 % |
| **B1 · classement en tête** | **11 763 $** | +135,26 % | +15,36 % | −23,07 % | 60,2 % | −8,19 % |
| **B2 · mélange progressif** | **10 040 $** | +100,79 % | +12,35 % | −22,54 % | 50,8 % | −7,10 % |
| **B3 · Top 10 réduit sur alerte** | **11 442 $** | +128,84 % | +14,83 % | −19,83 % | 48,5 % | −6,73 % |
| **B4 · B2 réduit sur alerte** | **8 865 $** | +77,31 % | +10,04 % | −17,51 % | 38,1 % | −7,87 % |
| Top 10 à 75 % en permanence | 11 858 $ | +137,16 % | +15,51 % | −19,10 % | 47,8 % | −1,46 % |
| B2 à 75 % en permanence | 9 125 $ | +82,51 % | +10,57 % | −18,88 % | 38,3 % | −1,33 % |

Le repli maximal mesure la pire baisse depuis un sommet jusqu’à une clôture ultérieure. L’exposition est la valeur des positions divisée par celle du compte, mesurée chaque soir. Les deux contrôles à 75 % ont été ajoutés après la première simulation. Ils engagent trois quarts du montant proposé à chaque nouvelle entrée. Ils ne ciblent pas 75 % du capital total.

## Où les stratégies se départagent

| Rendement annuel | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 partiel |
|:--|--:|--:|--:|--:|--:|--:|
| Top 10 | −5,65 % | +20,91 % | +30,56 % | +37,44 % | +44,04 % | −8,73 % |
| B1 | −5,65 % | +20,24 % | +30,71 % | +51,35 % | +14,18 % | −8,19 % |
| B2 | −5,74 % | +22,11 % | +30,44 % | +33,84 % | +7,57 % | −7,10 % |
| B3 | +0,34 % | +13,47 % | +29,12 % | +24,84 % | +33,67 % | −6,73 % |
| B4 | +1,97 % | +11,46 % | +28,72 % | +19,15 % | +10,42 % | −7,87 % |

### B1 · Changer de classement tous les vingt jours de Bourse

B1 suit le meilleur classement sur les 20 dernières séances de résultats connus. Il a changé 36 fois de pilote. Son rendement de +51,35 % en 2024 dépasse celui du témoin de près de 14 points. En 2025, il perd près de 30 points face au même témoin. En 2026, B1 n’a choisi B5 que 3 séances sur les 61 du premier trimestre, alors que B5 avait déjà réalisé une partie de son avance au printemps. Les choix ne sont actualisés qu’aux dates de révision.

Les vingt décalages de la date de révision donnent de 9 283 $ à 13 299 $, avec une médiane de 11 066 $. **Aucun ne bat les 13 455 $ du Top 10**. Ces vingt variantes de calendrier se chevauchent et ne sont pas des validations indépendantes.

### B2 · Mélanger Top 10 et B5

À chaque clôture, la part de B5 correspond à la proportion des vingt dernières échéances observables où son panier a battu le Top 10. Les égalités valent une demi-victoire. Les budgets des deux pilotes sont pondérés et additionnés par symbole, sans doubler une position. Si un pilote ne propose rien, sa part reste en espèces. Les deux pilotes partagent cinq places dans le compte réel simulé. Le mélange ne reproduit donc pas la moyenne de deux courbes de portefeuille.

B2 gagne 1 245 $ face au mélange fixe mais termine 3 416 $ derrière le Top 10. Les rangs 11 à 20 offrent peu de choix avant 2024. En 2026, B5 reçoit en moyenne 46,6 % des poids proposés, alors que ses résultats ont beaucoup dépendu de quelques grands gagnants. Le nombre de victoires quotidiennes ne mesure pas leur ampleur. En 2026, B2 ne conserve en moyenne que 34,6 % de son capital en actions, contre 54,1 % pour le Top 10 et 55,8 % pour B5.

### B3 et B4 · Réduire les achats de moitié sur alerte

Les trois rendements moyens connus sont simultanément négatifs sur 675 des 1 454 dates de décision, soit 46,4 %. Les anciennes positions restent en place. La réduction concerne les nouvelles propositions et se cumule avec la protection mixte habituelle.

| Différence sur les entrées communes pendant une alerte | B3 face au Top 10 | B4 face à B2 |
|:--|--:|--:|
| Pertes évitées sur les opérations perdantes du témoin | +9 558 $ | +6 688 $ |
| Gains manqués sur ses opérations gagnantes | −11 501 $ | −7 963 $ |
| Solde de ces deux effets | −1 943 $ | −1 275 $ |
| Écart final, tous effets compris | −2 013 $ | −1 174 $ |

Les opérations sont rapprochées par date d’achat et symbole. Les comptes ont des capitaux et des protections qui évoluent différemment. Cette décomposition comptable inclut ces différences. Les achats non communs et ceux hors alerte expliquent le solde de l’écart.

**À exposition voisine, la réduction permanente à 75 % du Top 10 termine 416 $ devant B3**, avec un repli maximal de 19,10 % contre 19,83 %. B4 réduit davantage le repli que B2 à 75 %, mais abandonne 260 $ de capital final. Les simulations ne prouvent pas que les alertes apportent une protection durable à risque égal.

## Sensibilité aux frais, aux prix et au démarrage

Chaque colonne repart de 5 000 $, avec des positions et des pilotes neufs. Pour les démarrages tardifs, l’historique des résultats qui auraient été connus est conservé. Les frais majorés sont appliqués aux comptes, les pilotes de référence restent identiques.

| Compte | Principal | Frais de 0,18 % | Cours journaliers seuls | Départ 2024 | Départ 2026 |
|:--|--:|--:|--:|--:|--:|
| Top 10 | 13 455 $ | 9 987 $ | 12 852 $ | 10 446 $ | 5 727 $ |
| Rangs | 13 204 $ | 9 445 $ | 13 109 $ | 5 884 $ | 4 381 $ |
| B5 | 12 417 $ | 8 541 $ | 12 000 $ | 6 352 $ | 5 498 $ |
| Mix | 8 794 $ | 6 848 $ | 8 474 $ | 5 694 $ | 5 438 $ |
| B1 | 11 763 $ | 9 048 $ | 11 204 $ | 6 179 $ | 4 352 $ |
| B2 | 10 040 $ | 7 666 $ | 9 621 $ | 6 618 $ | 5 084 $ |
| B3 | 11 442 $ | 9 046 $ | 10 924 $ | 8 491 $ | 5 373 $ |
| B4 | 8 865 $ | 7 278 $ | 8 686 $ | 5 441 $ | 5 044 $ |
| Top 10 à 75 % | 11 858 $ | 9 467 $ | 11 584 $ | 8 434 $ | 5 398 $ |
| B2 à 75 % | 9 125 $ | 7 259 $ | 8 615 $ | 6 242 $ | 5 059 $ |

Le rendement 2026 d’un compte continu et celui d’un compte créé en janvier 2026 peuvent avoir des signes différents. Avec un nouveau départ, le Top 10 gagne 14,54 % alors que le compte continu perd 8,73 %. Les positions héritées, les exclusions, la trésorerie et les tailles en actions entières modifient les opérations suivantes.

## Méthode et contrôles

- Les trois pilotes observent toutes les présélections, y compris les titres non achetés. Un résultat est utilisable seulement à J+11. Les journées incomplètes sont omises à maturité et il faut dix observations sur vingt. Les indicateurs issus d’E111-A utilisent les signaux jusqu’au 30 septembre. Les décisions ultérieures exploitent les observations déjà disponibles.
- Tous les pilotes prévoient les places disponibles à J+1. Les trois courbes fixes reproduisent les [rejeux à calendrier commun](../us_virtual30_2021_2026/analyse_e74_b5.md) à moins de 0,0000001 $ près, en continu et avec démarrage en 2026. B5 désigne ici E74-B5 avec cette convention de recherche, ce qui explique la différence avec les +34,63 % du pilote d’origine. La configuration de service reste inchangée.
- Chaque compte est simulé en actions entières, cinq places maximum, 20 % maximum par nouvelle entrée, ordre minimal de 50 $, stop initial de 5 %, sortie après dix séances et mécanismes de protection mixte habituels. Les montants libérés ne déclenchent pas de réallocation forcée. Le fractionnement NVDA du 10 juin 2024 est comptabilisé pour les lots détenus.
- Sur les 50 simulations principales et de sensibilité, le journal des flux, les frais, les quantités et les gains réalisés concordent avec les soldes finaux. La simulation principale comporte 10 326 ouvertures réparties sur dix comptes. Les 19 calendriers supplémentaires de B1 sont conservés à part.
- Les limites des [archives du backtest](../us_virtual30_2021_2026/README.md) restent applicables, notamment la reconstitution de l’univers, les dividendes partiels, les historiques intrajournaliers incomplets et la fin anticipée des signaux en 2026. Cette expérience réutilise une période déjà étudiée. Elle ne constitue pas une validation prospective.

**Décision de recherche.** Ne promouvoir aucune des quatre variantes. Conserver le Top 10 comme référence et le contrôle constant à 75 % comme point de comparaison du risque. Si la recherche continue, isoler la fréquence des victoires de leur ampleur et neutraliser l’écart d’exposition avant de tester de nouvelles règles. Aucun changement de production ou d’E110.

## Fichiers

[Décisions quotidiennes](decisions.csv) · [Courbes](courbes.csv) · [Comptes et exposition](comptes.csv) · [Ordres](ordres.csv) · [Attribution des écarts](attribution.csv) · [Vingt calendriers B1](grilles_B1.csv) · [Empreintes](manifest.json)

Depuis la racine du projet, exécuter `python -m scripts.research.us_e111b_adaptatif` puis `python -m scripts.research.us_e111b_rapport` dans l’environnement du projet, avec les archives du backtest et d’E111-A présentes. Les CSV expriment les rendements en fractions décimales.
