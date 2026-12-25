# E17 — La vitesse de propagation des pertes améliore-t-elle E16 ?

**23 décembre 2026 · E17 reste désactivé.** La trajectoire aide à distinguer certaines situations où environ 70 % des titres bien classés sont en perte. E17 repère les épisodes difficiles plus tôt en moyenne, mais cet avantage de détection ne se traduit pas par un meilleur portefeuille que celui d’E16. À 0,08 % de frais par côté, E17 termine 358,28 USD devant B29 et 413,85 USD derrière E16.

[Protocole avant calcul](protocole.md) · [218 simulations](portfolios.csv) · [Épisodes](episodes.csv) · [Périodes et achats](diagnostic/windows.csv)

![E17, comparaison des portefeuilles et des trajectoires à niveau de pertes comparable](diagnostic/e17.png)

## Quand 70 % des titres perdent, d’où viennent-ils ?

E17 observe le quart des titres les mieux notés par les modèles LONG parmi les candidats Oracle ayant un score. La part perdante est mesurée à la clôture trois séances après la décision, avec entrée à l’ouverture suivante, frais de 0,08 % par côté et stop à 5 %. Les positions encore ouvertes ont un résultat provisoire. Un titre sorti au stop reste compté à son prix de sortie.

Deux comparaisons ont été définies avant le calcul.

- **Groupes successifs.** Comparer la part perdante à trois séances du groupe observable aujourd’hui à celle du groupe observable trois clôtures auparavant. Les compositions peuvent changer.
- **Mêmes titres.** Suivre le même groupe à sa première puis à sa troisième séance. Cette mesure distingue les titres devenus perdants de ceux qui se redressent.

Le tableau retient les dates où la part finale est comprise entre 65 et 75 % et sa variation atteint au moins dix points dans un sens ou dans l’autre. Les résultats portent sur les paniers LONG décidés le jour de l’observation et les quatre séances suivantes. Une période est perdante si le rendement moyen des paniers est négatif. Les résultats définitifs de ces paniers sont utilisés uniquement pour l’évaluation ou pour un apprentissage ultérieur.

| Mesure | Trajectoire moyenne | Périodes perdantes | Rendement moyen des paniers |
|---|---:|---:|---:|
| Groupes successifs, dégradation | 37,8 % → 70,4 % | 46/85 · 54,1 % | +0,38 % |
| Groupes successifs, amélioration | 90,0 % → 68,4 % | 9/30 · 30,0 % | +1,34 % |
| Mêmes titres, dégradation | 42,8 % → 70,5 % | 44/75 · 58,7 % | −0,05 % |
| Mêmes titres, amélioration | 89,2 % → 70,0 % | 9/22 · 40,9 % | +0,74 % |

Le contraste dépasse 24 points entre groupes successifs, contre près de 18 points à titres identiques. Les périodes se chevauchent. Un contrôle descriptif supplémentaire par rééchantillonnage de blocs de 20 séances donne des intervalles à 95 % de +3,5 à +45,3 points pour les groupes successifs et de −6,0 à +43,9 points pour les mêmes titres. Le second intervalle inclut zéro.

**L’effet varie selon le niveau de pertes.** Autour de 60 %, sur les mêmes titres, la fréquence de périodes perdantes est de 42,9 % quand la part perdante monte et 55,0 % quand elle baisse. Autour de 70 %, les 69 dates où la variation reste inférieure à dix points en valeur absolue donnent 46,4 % de périodes perdantes. On ne peut donc pas généraliser l’exemple des 70 % à toutes les situations. Les rendements du tableau sont des moyennes de paniers qui se recouvrent, sans capitalisation.

[Toutes les tranches](diagnostic/direction.csv) · [Dates des groupes successifs](diagnostic/successive_days.csv) · [Dates des groupes fixes](diagnostic/fixed_days.csv) · [Intervalles descriptifs](diagnostic/intervals.csv)

## Les alertes ont-elles été utiles pendant la baisse ?

E16 et E17 repèrent 20 des 21 épisodes complets où les paniers perdent en moyenne sur vingt séances et font moins bien qu’Oracle pendant au moins cinq séances consécutives. Les dates de début sont établies après coup. Le délai moyen passe de **3,29 à 2,43 séances**. Une alerte déjà active compte pour zéro et un épisode manqué coûte sa durée complète. E17 est déjà actif au début de neuf épisodes. En décalant le calendrier d’E17, 16 décalages sur 100 repèrent au moins autant d’épisodes avec un délai au moins aussi court. [Délais](timing.csv) · [Contrôle des alertes](diagnostic/alert_shifts.csv).

- **Décembre 2024.** E17 réduit la cible le 2 décembre, revient à la normale le 3 puis réduit à nouveau le 4. Dans l’épisode du 3 au 24, la première alerte tombe le 4, contre le 13 pour E16. Les premiers achats concernés dans cet épisode sont ceux du 5 et du 17 respectivement. E17 laisse toutefois les cibles à 100 % du 5 au 12 décembre, soit six nouveaux achats à pleine cible décidés pendant cet intervalle.
- **Du 22 janvier au 7 mars 2025.** L’alerte tombe le 4 février pour E17 et le 5 pour E16. Le premier achat concerné arrive le 5 février contre le 10. Cinq achats sur 29 sont sous alerte E17 contre trois pour E16.
- **Rebond du deuxième trimestre.** E17 est en alerte sur 33 des 62 dates, dont 23 aboutissent à des paniers gagnants. E17 réduit les cibles de 16 achats sur 45, contre 17 pour E16. Le rebond reste en retrait de celui de B29.

| Période, frais de 0,08 % par côté | B29 | E16 | E17 |
|---|---:|---:|---:|
| Décembre 2024 | −6,52 % | −6,18 % | −6,12 % |
| Premier trimestre 2025 | −9,72 % | −9,27 % | −9,31 % |
| 27 novembre 2024 au 8 avril 2025 | −20,57 % | −19,90 % | −19,92 % |
| Deuxième trimestre 2025 | +24,64 % | +23,40 % | +23,64 % |

Les rendements suivent les clôtures. Les alertes et les achats sont regroupés par date de décision. Les achats éventuels interviennent à la séance suivante. [Journal quotidien](diagnostic/daily.csv).

## Portefeuille sur toute la période

Le compte démarre à 4 000 USD en 2021. Les variantes interviennent du 4 janvier 2022 au 1er octobre 2026 avec le même pilote B29 P2 brut + P4, cinq places, protection mixte et quantités entières. Seules les tailles des nouveaux achats changent. Les reculs maximaux sont intrajournaliers sur la période d’intervention.

| Variante | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 15 160,96 USD | −22,61 % | 10 803,00 USD | −25,54 % |
| E11 | 14 100,09 USD | −22,51 % | 10 799,55 USD | −24,03 % |
| Témoin E16 à J + 3 | 15 952,41 USD | −22,26 % | 11 868,18 USD | −23,78 % |
| E16 complet | 15 933,10 USD | −21,97 % | 11 589,17 USD | −24,03 % |
| E16 avec vitesse et accélération | 15 492,83 USD | −22,18 % | 11 406,92 USD | −24,16 % |
| E16 avec trajectoires des groupes successifs | 15 790,98 USD | −22,20 % | 11 849,04 USD | −23,91 % |
| E16 avec suivi des mêmes titres | 15 352,02 USD | −22,50 % | 11 340,02 USD | −24,12 % |
| **E17 complet** | **15 519,24 USD** | **−21,91 %** | **11 279,43 USD** | **−23,31 %** |
| Réduction constante | 13 848,47 USD | −21,20 % | 10 306,03 USD | −23,59 % |

À 0,08 %, E17 modifie la taille cible d’E16 sur 190 des 1 190 dates de décision, avec 97 réductions et 93 augmentations. Le portefeuille E17 compte 273 achats sous alerte sur 858. E17 rapporte moins qu’E16 chacune des cinq années étudiées à ce tarif. Fin 2025, E17 affiche encore un retard de 482,74 USD sur B29. C’est la période partielle de 2026 qui fait passer cet écart à +358,28 USD. À 0,18 %, E17 termine 476,43 USD devant B29 et 309,74 USD derrière E16. [Décisions divergentes](diagnostic/changes.csv) · [Soldes](diagnostic/balances.csv) · [Années](returns_Y.csv) · [Trimestres](returns_Q.csv).

## Pourquoi E17 reste désactivé

La précision des probabilités se dégrade. Sur 1 161 dates évaluables, l’erreur quadratique moyenne des probabilités de perte, appelée score de Brier, atteint 0,2841 pour E17, 0,2807 pour E16, 0,2698 pour le témoin J + 3 et 0,2674 pour la fréquence historique. Une valeur plus basse est préférable. E17 déclenche 475 jours d’alerte. La moyenne des paniers est négative dans 54,7 % des périodes évaluables sous alerte et 50,5 % des autres.

Sur 100 calendriers décalés, un seul égale ou dépasse E17 au tarif bas et huit au tarif haut. Les tests de précision et de rendement journalier ne passent pas les seuils du protocole pour les blocs de 20 séances. La comparaison de la rapidité est favorable, mais les rendements restent inférieurs à ceux des deux témoins E16 et J + 3. Ces archives ont déjà servi à plusieurs expériences, y compris au choix de l’épisode hivernal. Le suivi prospectif reste à faire avant toute conclusion sur une utilisation future.

[Mesures](monitor.csv) · [Tests prédictifs](predictive_bootstrap.csv) · [Tests du portefeuille](bootstrap.csv) · [Décalages](shifts.csv)

## Reproduction

Les 82 variables d’E16 sont complétées par 24 mesures de trajectoire et 9 mesures à titres identiques. Chaque année, la régression logistique utilise uniquement les cibles connues avant le 1er janvier. Les groupes restent alignés sur les séances de cotation. Les trajectoires avec données manquantes sont marquées indisponibles avant imputation. Le suivi des mêmes titres exige au moins 90 % de couverture commune. Les fréquences de pertes à 1, 3 et 5 séances sont vérifiées avec E16, les courbes de B29, E11, E16 et J + 3 sont reproduites et les 20 ajustements annuels sont vérifiés en recalculant probabilités et décisions.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e17_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e17_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e17_propagation.py
~~~

[Ajustements](fits.json) · [Manifeste](manifest.json) · [Contrôles du diagnostic](diagnostic/checks.json). Archives locales dans `artifacts/research/us_e17_propagation/20261223-v1`. Aucune activation, collecte externe ou transmission d’ordre.
