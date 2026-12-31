# E23 — Peut-on sortir des futurs perdants après deux ou trois séances ?

**Décision du 23 décembre 2026 — garder les sorties B29.** Les sept règles qui ont vendu plus tôt réduisent le capital final aux deux tarifs. La huitième n’a déclenché aucune vente. La règle principale termine à 14 584,03 $ contre 15 160,96 $ pour B29 à 0,08 % de frais par côté. Elle ne modifie que 13 positions clôturées, en dessous du minimum de 50 fixé avant le calcul.

![Comptes autonomes, baisse de 2024–2025 et effets directs sur les positions B29](diagnostic/e23.png)

## Combien de pertes peut-on encore éviter ?

Le jour d’achat compte comme J1. Le modèle observe une clôture et ne peut vendre qu’à l’ouverture suivante. Sur les 854 positions clôturées de B29 à 0,08 % par côté, 457 se terminent au stop.

| Moment de la décision | Stops déjà exécutés | Stops dès l’ouverture suivante | Stops restant théoriquement évitables |
|---|---:|---:|---:|
| Clôture J1, diagnostic uniquement | 86 | 14 | 357 |
| Clôture J2 | 185 | 7 | 265 |
| Clôture J3 | 262 | 13 | 182 |

À J3, **57,3 % des stops sont déjà passés**. Même avec une alerte parfaite le soir, les 13 ouvertures au niveau du stop ou en dessous imposent le même prix de vente. Éviter un déclenchement ne suffit pas à éviter une perte, le cours peut déjà avoir fortement baissé.

[Chronologie des stops](diagnostic/timing.csv) · [Protocole avant calcul](protocole.md)

## Pourquoi la détection ne rapporte pas davantage

Prenons la règle qui vend si la position n’a pas progressé après trois séances et que le modèle estime le risque de stop à 60 % ou plus. Sur 163 positions sans progression encore ouvertes à cette clôture, elle produit 110 alertes. Neuf tombent sur un stop dès l’ouverture suivante. Les **101 ventes** qui changent le résultat se répartissent ainsi à entrées B29 identiques.

| Issue si B29 avait conservé la position | Nombre | Écart cumulé en vendant plus tôt |
|---|---:|---:|
| Stop ultérieur | 61 | +2 798,57 $ |
| Sortie à échéance | 40 | −3 714,00 $ |
| Ensemble | 101 | **−915,43 $** |

Au total, 67 opérations s’améliorent et 34 se dégradent. Les montants perdus sur ces dernières dépassent les économies. Les 40 sorties à échéance comprennent 29 positions qui auraient fini gagnantes. Deux gains de 15 % ou plus disparaissent.

La **règle principale** ajoute deux exigences pour protéger les grands gagnants. Le modèle doit estimer la probabilité d’un gain net d’au moins 15 % à moins de 5 % et le désavantage du maintien à au moins 0,50 point du montant initial. Elle améliore neuf cas et en dégrade quatre, soit −43,68 $ à achats imposés. Dans le compte autonome, l’écart atteint −576,93 $ car la trésorerie, les tailles et les achats ultérieurs évoluent.

- **PDD, achat du 18 janvier 2024** — la sortie anticipée transforme −5,15 % en +0,36 %, soit 87,49 $ de mieux.
- **ETSY, achat du 17 novembre 2022** — le modèle estime le risque de stop à 71,68 % et les chances de grand gain à 3,69 %. La vente à −1,34 % manque un rebond qui aurait rapporté +16,29 %. Cette décision coûte 144,29 $.

[Positions modifiées](diagnostic/changes.csv) · [Pertes évitées et bénéfices sacrifiés](diagnostic/attribution.csv) · [Écarts par tranche de rendement](diagnostic/outcomes.csv)

## Les trajectoires aident-elles à prévoir le stop ?

Les modèles de trajectoire utilisent la progression depuis l’achat, la comparaison avec SPY sur le même intervalle, les ouvertures, les extrêmes, le rebond après la première séance et les volumes rapportés aux vingt séances précédant l’achat. Le témoin à J3 ne connaît que la variation entre l’ouverture d’achat et la dernière clôture. L’AUC mesure la qualité du classement du risque, avec 0,50 pour le hasard. Une erreur de Brier plus basse indique de meilleures probabilités.

| Positions encore ouvertes | Nombre | Risque prévu moyen | Stops observés | AUC | Brier |
|---|---:|---:|---:|---:|---:|
| Trajectoire J2 | 669 | 48,43 % | 40,66 % | 0,701 | 0,2184 |
| Trajectoire J3 | 592 | 39,72 % | 32,94 % | 0,702 | 0,2012 |
| Variation du prix seule J3 | 592 | 40,83 % | 32,94 % | **0,721** | **0,1968** |

À J3, sur les 163 positions sans progression, le classement reste meilleur avec le prix seul, 0,676 contre 0,634. La proximité du stop initial apporte déjà beaucoup d’information. Les deux modèles surestiment le risque moyen. Ces écarts descriptifs ne prouvent pas que les trajectoires soient inutiles dans d’autres approches. Le témoin au prix seul ne prévoit aucun désavantage de maintien suffisant parmi les cas passant les autres filtres. Il ne vend donc jamais.

[Mesures prédictives](diagnostic/metrics.csv) · [Positions à J2](diagnostic/survivors2.csv) · [Positions à J3](diagnostic/survivors3.csv) · [Entraînements](fits.csv)

## Comparaison des comptes

Départ à 4 000 $ en 2021. Après la période commune, les comptes valent 3 859,61 $ à 0,08 % de frais par côté et 3 686,93 $ à 0,18 %. Les interventions portent sur les entrées du 4 janvier 2022 au 1er octobre 2026. Les deux premières colonnes chiffrées imposent les entrées B29 et comparent les seules positions clôturées par le témoin. Les autres laissent chaque portefeuille évoluer avec le même pilote. Quatre positions B29 restent ouvertes en fin d’étude.

| Règle | Positions modifiées à 0,08 % | Écart direct à 0,08 % | Solde à 0,08 % | Recul maximal en séance | Solde à 0,18 % |
|---|---:|---:|---:|---:|---:|
| B29 | — | — | **15 161 $** | −22,61 % | **10 803 $** |
| Stagnation ou baisse J2 | 239 | −4 515 $ | 8 769 $ | −25,95 % | 6 720 $ |
| Stagnation ou baisse J3 | 153 | −1 524 $ | 12 403 $ | −24,60 % | 8 896 $ |
| Sous-performance face à SPY J3 | 128 | −1 473 $ | 12 863 $ | −24,53 % | 9 332 $ |
| Trajectoire défavorable J3 | 55 | −566 $ | 14 477 $ | −22,59 % | 10 607 $ |
| Risque de stop J3 | 101 | −915 $ | 13 265 $ | −24,11 % | 9 561 $ |
| Règle complète J2 | 17 | −687 $ | 13 032 $ | −23,74 % | 9 564 $ |
| **Règle principale J3** | **13** | **−44 $** | **14 584 $** | **−22,86 %** | **10 716 $** |
| Prix seul J3 | 0 | 0 $ | 15 161 $ | −22,61 % | 10 803 $ |

La sous-performance face à SPY exige aussi une variation non positive. La trajectoire défavorable ajoute une baisse avec volume supérieur à la moyenne ou un échec du rebond après une première séance négative. Cette dernière règle conserve les 95 grands gagnants à entrées imposées. Elle sacrifie néanmoins des gains plus modestes. La vente dès J2 en l’absence de hausse élimine 13 grands gagnants et réduit l’exposition moyenne de 70,85 % à 55,08 %.

[Portefeuilles et frais](portfolios.csv)

## Fin 2024 et début 2025

| Période, frais de 0,08 % | B29 | Règle principale J3 | Trajectoire J3 | Risque de stop J3 |
|---|---:|---:|---:|---:|
| Décembre 2024 | −6,52 % | −6,75 % | −5,37 % | −4,58 % |
| Premier trimestre 2025 | −9,72 % | −9,77 % | −10,43 % | −10,35 % |
| Deuxième trimestre 2025 | +24,64 % | +24,48 % | +22,98 % | +24,47 % |
| Du 27 novembre 2024 au 8 avril 2025 | −20,57 % | −20,88 % | −19,60 % | −18,85 % |
| Du 8 avril au 30 juin 2025 | +32,32 % | +32,27 % | +29,56 % | +31,18 % |
| Ensemble du 27 novembre au 30 juin | +5,10 % | +4,65 % | +4,17 % | +6,45 % |

La règle de risque réduit la perte sur la baisse déjà connue, mais fait moins bien au premier trimestre 2025 et sur l’historique complet. Les fenêtres se chevauchent. Les comptes ne sont jamais réinitialisés entre les périodes.

[Résultats annuels et fenêtres de crise](diagnostic/windows.csv)

## Contrôles et limites

L’étude [P3](../us_hold_exit_20261213.md) avait testé une espérance de maintien quotidienne ou à cinq séances sur T0 et T3. E23 limite la décision à un seul soir sur B29 et estime séparément trois résultats. Les 45 modèles annuels mutualisent les titres, avec des paramètres E14 fixes. Seuls les candidats Oracle ayant un score LONG, encore en position à l’horizon considéré et dont l’échéance est antérieure au 1er janvier de l’année d’entrée servent à l’apprentissage. Les cibles standardisées utilisent les prix journaliers et 0,08 % par côté. Elles ignorent les ajustements de taille et les dividendes, pris en compte dans les simulations du portefeuille. Un risque prévu sur tous les candidats Oracle peut être mal calibré sur les achats plus sélectifs de B29.

Les courbes et achats B29 reproduisent E22 aux deux tarifs. Les contrôles rechargent les 45 modèles, vérifient les décisions et les dates de vente et rapprochent 30 666 clôtures simulées, répétitions comprises. La couverture intrajournalière reste partielle. Aucun avantage de rendement journalier significatif après correction de Holm sur les seize comparaisons unilatérales avec 10 000 tirages de blocs de 20 séances, ni avec des blocs de 10 ou 40. Ces tests ne couvrent pas les recherches antérieures sur le même historique. Aucun réglage après observation, aucun changement de production, aucun ordre transmis.

[Tests statistiques](bootstrap.csv) · [Manifeste](manifest.json) · [Contrôles du diagnostic](diagnostic/checks.json)

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e23_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e23_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e23_perdants.py
~~~

Archives locales dans `artifacts/research/us_e23_perdants/20261223-v1`.
