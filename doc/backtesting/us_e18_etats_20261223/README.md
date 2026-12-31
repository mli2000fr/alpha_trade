# E18 — Maintien de l’alerte et reprise progressive

**23 décembre 2026 · E18 reste désactivé.** La mémoire amortit la baisse de l’hiver 2024–2025. Elle maintient ensuite les achats sous leur taille normale pendant une grande partie du rebond. À 0,08 % de frais par côté, E18 termine 2 113,70 USD derrière B29 et 2 180,89 USD derrière la règle instantanée utilisant les mêmes signaux.

[Protocole avant calcul](protocole.md) · [218 simulations](portfolios.csv) · [Détail des périodes](diagnostic/windows.csv) · [Journal des décisions](diagnostic/daily.csv)

![Parcours des portefeuilles, états et écarts annuels](diagnostic/e18.png)

## Ce que change la mémoire

Chaque soir, trois modèles expérimentaux déjà calculés donnent une taille cible. Il s’agit du modèle à trois séances d’E16, d’E16 complet et d’E17. Une alerte brute se déclenche si au moins deux réduisent leurs achats, ou si la règle collective E16 détecte des pertes étendues parmi les titres les mieux classés. Ces modèles utilisent des données communes et leurs votes sont corrélés. Une alerte est forte si deux modèles descendent à 70 % ou moins, ou si la majorité et la règle collective alertent ensemble.

La règle instantanée applique 100 %, 85 % ou 70 % en fonction de la seule alerte du jour. E18 ajoute les quatre états suivants. Les pourcentages portent sur la taille prévue de chaque nouvel achat. Les positions déjà détenues gardent leurs règles de sortie habituelles.

| État | Taille cible | Règle de passage | Séances | Achats simulés à 0,08 % |
|---|---:|---|---:|---:|
| Normal | 100 % | Aucun risque actif après la sortie de l’alerte | 321 | 223 |
| Vigilance | 85 % | Premier signal simple | 86 | 57 |
| Protection | 70 % | Signal fort, signal répété en vigilance ou rechute pendant la reprise | 629 | 459 |
| Reprise | 85 % | Amélioration après protection, avant le retour à la normale | 154 | 115 |

Deux clôtures calmes permettent de quitter la vigilance ou la protection. En sortant de protection, E18 passe d’abord en reprise. Deux autres clôtures calmes rétablissent ensuite la taille normale. Une amélioration franche accélère chaque étape lorsque le signal brut est éteint et qu’au moins deux horizons sur trois comptent au plus 40 % de titres perdants dans le quart supérieur LONG.

## Ce qui s’est passé entre novembre 2024 et juin 2025

- La première séquence de réduction autour de la baisse court du **19 novembre 2024 au 3 janvier 2025**. E18 est déjà actif au sommet du 27 novembre. Les 15 achats associés à des décisions de décembre sont sous alerte.
- E18 réduit à nouveau du 24 au 31 janvier. Après quelques séances normales, il reste sous les 100 % pendant **86 séances consécutives du 5 février au 9 juin**. Sur ces 86 séances, la règle instantanée signale un risque 61 fois. E18 passe 73 séances en protection, 12 en reprise et une en vigilance.
- Entre la clôture du 8 avril et celle du 30 juin, 29 des 37 achats sont encore sous alerte. Parmi les 43 dates avec réduction prévue, 31 paniers du jour finissent gagnants. Les 9 et 10 juin, deux améliorations franches successives rétablissent enfin la taille normale.

| Période, frais de 0,08 % par côté | B29 | Sans mémoire | E18 |
|---|---:|---:|---:|
| Décembre 2024 | −6,52 % | −5,73 % | −4,67 % |
| Premier trimestre 2025 | −9,72 % | −9,05 % | −7,51 % |
| Baisse du 27 novembre au 8 avril | −20,57 % | −19,35 % | −15,33 % |
| Rebond du 8 avril au 30 juin | +32,32 % | +29,57 % | +23,50 % |
| Ensemble du 27 novembre au 30 juin | +5,10 % | +4,49 % | +4,57 % |
| Deuxième trimestre 2025 entier | +24,64 % | +21,95 % | +18,62 % |

La protection économise 5,24 points de baisse face à B29, puis E18 capte 8,82 points de moins pendant le rebond. Ces variations se composent sur des capitaux différents. Fin juin, l’écart depuis novembre est de −0,53 point face à B29. Les rendements sont calculés de clôture à clôture. Les achats sont regroupés par date de décision, pour exécution à la séance suivante. [Périodes continues de réduction](diagnostic/runs.csv).

## Ce que coûte la protection

Simulation avec 4 000 USD en 2021, pilote B29 P2 brut + P4, cinq places, protection mixte et quantités entières. Les stratégies interviennent du 4 janvier 2022 au 1er octobre 2026. Le recul maximal est mesuré en cours de séance sur cette période. Il diffère de la perte entre deux clôtures sur l’épisode hivernal.

| Variante | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 15 160,96 USD | −22,61 % | 10 803,00 USD | −25,54 % |
| E16 à trois séances | 15 952,41 USD | −22,26 % | 11 868,18 USD | −23,78 % |
| E16 complet | 15 933,10 USD | −21,97 % | 11 589,17 USD | −24,03 % |
| E17 | 15 519,24 USD | −21,91 % | 11 279,43 USD | −23,31 % |
| Mêmes signaux sans mémoire | 15 228,15 USD | −21,21 % | 11 094,65 USD | −23,53 % |
| Sans sortie accélérée | 12 817,28 USD | −18,34 % | 10 114,50 USD | −20,34 % |
| Sans palier de reprise | 13 927,85 USD | −18,54 % | 10 645,56 USD | −22,03 % |
| **E18 complet** | **13 047,26 USD** | **−18,31 %** | **10 278,51 USD** | **−20,13 %** |
| Réduction constante | 12 227,88 USD | −18,42 % | 9 413,12 USD | −20,23 % |

À 0,08 %, l’exposition moyenne baisse de 70,85 % pour B29 à 58,05 % pour E18. Un coefficient constant fixé à la taille moyenne demandée par E18 donne une exposition de 57,24 % et un recul maximal de 18,42 %, très proche des 18,31 % d’E18. E18 termine 819,38 USD devant ce témoin. Une grande partie de la réduction du risque est compatible avec le simple fait d’investir moins.

Le retour accéléré en cas d’amélioration franche rapporte 229,98 USD par rapport à la version qui attend systématiquement deux séances. En supprimant uniquement le palier de reprise, le solde augmente de 880,60 USD et le recul maximal se dégrade de 0,23 point au tarif bas. Cette variante reste derrière B29.

| Année | B29 à 0,08 % | Sans mémoire | E18 |
|---|---:|---:|---:|
| 2022 | +30,89 % | +27,32 % | +28,55 % |
| 2023 | +57,23 % | +51,69 % | +44,66 % |
| 2024 | +44,09 % | +44,99 % | +40,38 % |
| 2025 | +33,17 % | +33,04 % | +25,92 % |
| 2026 au 1er octobre | −0,52 % | +5,91 % | +2,84 % |

[Années](returns_Y.csv) · [Trimestres](returns_Q.csv) · [Soldes](diagnostic/balances.csv)

## Pourquoi la détection rapide est trompeuse ici

- La mémoire réduit le nombre de retours à 100 % pendant une seule séance de 67 à 11. La durée médiane des séquences sous alerte passe de 2 à 8 séances. E18 reste sous les 100 % pendant 869 des 1 190 dates de décision, soit 73,0 %. Il limite 631 des 854 achats simulés au tarif bas.
- Par rapport aux mêmes signaux sans mémoire, E18 prolonge une réduction sur 306 dates supplémentaires et renforce la réduction sur 396 autres. Sur les 296 prolongations dont le panier est évaluable, le rendement moyen du panier vaut +0,80 %. Les paniers successifs se chevauchent et ces moyennes ne sont pas des gains de portefeuille.
- E18 repère 20 des 21 épisodes difficiles, en 1,29 séance en moyenne contre 3,29 pour E16. Les alertes déjà actives comptent pour zéro et les absences pour la durée de l’épisode. E18 est déjà actif au début de 16 épisodes. Parmi 100 décalages du calendrier, 44 repèrent au moins autant d’épisodes avec un délai au moins aussi court. La fréquence élevée des alertes favorise cette mesure.
- Sur 100 décalages, 11 au tarif bas et 7 au tarif haut obtiennent un rendement au moins aussi bon. Le seuil fixé avant calcul était de moins de cinq. Les tests de rendement journalier ne valident aucun avantage face à B29, E16 et au témoin instantané. Le protocole écarte E18.

[Mesures des alertes](monitor.csv) · [États et décisions modifiées](diagnostic/states.csv) · [Délais](timing.csv) · [Épisodes](episodes.csv) · [Contrôle des alertes](diagnostic/alert_shifts.csv) · [Décalages financiers](shifts.csv) · [Tests de rendement](bootstrap.csv)

## Reproduction et limites

L’hiver étudié était connu avant l’expérience. Les paramètres décrits dans le protocole ont été choisis avant le calcul E18. Aucun nouveau modèle de probabilité n’a été entraîné. Les décisions reprennent les archives E16 et E17 avec continuité au changement d’année. Les courbes B29, E16, J + 3 et E17 sont reproduites aux deux tarifs. Les transitions et la correspondance entre décisions et achats sont contrôlées.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e18_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e18_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e18_etats.py
~~~

[Manifeste](manifest.json) · [Contrôles du diagnostic](diagnostic/checks.json). Archives locales dans `artifacts/research/us_e18_etats/20261223-v1`. Aucun changement du trading en production, aucun ordre envoyé et aucune collecte externe.
