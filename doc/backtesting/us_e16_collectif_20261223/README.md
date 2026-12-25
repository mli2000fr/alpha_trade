# E16 — Les pertes simultanées des titres bien classés annoncent-elles une baisse ?

**23 décembre 2026 · E16 reste expérimental.** Le portefeuille simulé termine avec 772,14 USD de plus que B29 à 0,08 % de frais par côté. La protection de l’hiver 2024–2025 est modeste. E16 capte 20 des 21 épisodes étudiés, mais donne aussi beaucoup d’alertes pendant les rebonds. Le gain final au tarif habituel dépend de 2026 et les tests statistiques prévus ne valident pas l’avantage.

[Protocole avant calcul](protocole.md) · [222 simulations](portfolios.csv) · [Détail des périodes](diagnostic/windows.csv) · [Observations quotidiennes](diagnostic/daily.csv)

![Parcours des deux portefeuilles, réductions et écarts annuels](diagnostic/e16.png)

## Ce que mesure E16

Oracle propose 179 candidats chaque jour. À la clôture, E16 regarde les titres proposés une, trois et cinq séances auparavant. Pour chaque horizon, il reconstitue leur rendement depuis l’ouverture suivant la décision, avec stop de 5 % et frais de 0,08 % par côté. Les gains et pertes des positions encore ouvertes sont provisoires. Les titres déjà sortis au stop conservent le prix de sortie. Aucun résultat de fin de campagne ne sert à sélectionner ces observations.

E11 suivait notamment le rendement moyen des sélections. E16 ajoute la proportion de titres en perte, la proportion qui perdent au moins 2 % dans le quart supérieur du classement LONG, son rendement médian et les écarts de fréquence des pertes avec les autres groupes. Il suit aussi leur évolution sur trois et dix séances. Chaque titre compte une fois dans son groupe à une date donnée. Les titres peuvent être exposés aux mêmes événements et réapparaître les jours suivants.

**Exemple du 5 décembre 2024.** Après une séance, 93,9 % du quart supérieur perdent de l’argent, contre 79,3 % de tous les candidats Oracle. Après cinq séances, ces proportions atteignent 69,7 % et 64,2 %. Il s’agit de deux groupes décidés à des dates différentes. La règle simple qui demande deux horizons défavorables sur trois se déclenche ce jour-là. Le modèle E16, qui utilise aussi les autres données, attend le 13 décembre.

## L’hiver 2024–2025

Les épisodes commencent rétrospectivement le 3 décembre et le 22 janvier, quand la moyenne sur 20 séances des paniers décidés devient négative et inférieure à celle d’Oracle pendant au moins cinq séances. En temps réel, les résultats définitifs de ces paniers arrivent onze séances plus tard. Cette définition sert uniquement à évaluer les signaux après coup.

| Détecteur | Première alerte dans l’épisode du 3 au 24 décembre | Première alerte dans celui du 22 janvier au 7 mars |
|---|---|---|
| E10, suivi historique | 18 décembre | 6 février |
| E11, résultats intermédiaires | Déjà actif le 3 décembre | 5 février |
| Règle simple | 5 décembre | 24 janvier |
| E16 complet | **13 décembre** | **5 février** |

E16 réduisait déjà les cibles fin novembre, puis il a levé son alerte le 2 décembre. Dans l’épisode de décembre, E16 reprend ses réductions trois séances avant E10. B29 avait déjà perdu 3,86 % depuis le 27 novembre à la clôture du 13 décembre. La décision du vendredi 13 s’applique le lundi 16 si une place est disponible. Les premiers achats concernés arrivent le **17 décembre**. Dans l’épisode suivant, ils arrivent le **10 février**. E11 alerte aussi le 5 février, mais son premier achat sous alerte dans cet épisode arrive le 5 mars.

| Période | B29 | E16 | Jours d’alerte E16 | Achats sous alerte E16 |
|---|---:|---:|---:|---:|
| Décembre 2024 | −6,52 % | −6,18 % | 8 sur 21 | 3 sur 15 |
| 1er trimestre 2025 | −9,72 % | −9,27 % | 19 sur 60 | 9 sur 54 |
| 2e trimestre 2025 | +24,64 % | +23,40 % | 31 sur 62 | 17 sur 45 |

Les rendements suivent les clôtures, les alertes et achats sont regroupés par date de décision. La réduction concerne les nouvelles cibles. Le nombre d’actions dépend aussi de l’arrondi, des liquidités et des positions déjà ouvertes.

Du 27 novembre 2024 au 8 avril 2025, B29 recule de 20,57 % et E16 de 19,90 %, soit **0,66 point de perte évité** avant arrondi des rendements. À 0,18 % par côté, les pertes atteignent respectivement 22,83 % et 21,29 %. Au deuxième trimestre, 21 des 31 dates d’alerte correspondent à des paniers finalement gagnants. Les réductions freinent le rebond.

## Sur tout l’historique

Le portefeuille démarre avec 4 000 USD en 2021. Après cette année initiale commune, les variantes interviennent du 4 janvier 2022 au 1er octobre 2026. Même pilote B29 P2 brut + P4, cinq places, protection mixte, quantités entières et frais par côté. Les reculs maximaux ci-dessous sont intrajournaliers sur la période d’intervention.

| Variante | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 15 160,96 USD | −22,61 % | 10 803,00 USD | −25,54 % |
| E10 | 13 485,75 USD | −22,10 % | 10 738,81 USD | −22,93 % |
| E11 | 14 100,09 USD | −22,51 % | 10 799,55 USD | −24,03 % |
| Résultats définitifs seuls | 14 529,18 USD | −20,28 % | 11 032,22 USD | −23,29 % |
| Règle simple | 13 697,17 USD | −21,57 % | 10 233,87 USD | −24,45 % |
| Mesures à J + 1 | 14 676,31 USD | −22,34 % | 10 659,22 USD | −23,68 % |
| Mesures à J + 3 | 15 952,41 USD | −22,26 % | 11 868,18 USD | −23,78 % |
| Mesures à J + 5 | 14 595,51 USD | −23,09 % | 10 602,86 USD | −25,05 % |
| Trois horizons ensemble | 15 896,60 USD | −22,03 % | 11 571,30 USD | −23,83 % |
| **E16, trois horizons avec E11** | **15 933,10 USD** | **−21,97 %** | **11 589,17 USD** | **−24,03 %** |
| Réduction constante | 13 858,70 USD | −21,29 % | 10 299,39 USD | −23,67 % |

E16 réduit les cibles de 281 achats sur 858 au tarif bas. L’exposition moyenne passe de 70,85 % à 67,29 %. Le solde final augmente de 5,09 % par rapport à celui de B29. Cette différence est cumulée. La variante J + 3 termine légèrement devant E16 au tarif bas, mais attend le 23 décembre pour alerter sur le premier épisode. C’est une comparaison exploratoire parmi plusieurs variantes.

| Année | B29 à 0,08 % | E16 à 0,08 % | Avance cumulée d’E16 en fin de période |
|---|---:|---:|---:|
| 2022 | +30,89 % | +31,85 % | +36,94 USD |
| 2023 | +57,23 % | +52,44 % | −185,59 USD |
| 2024 | +44,09 % | +45,25 % | −176,83 USD |
| 2025 | +33,17 % | +34,14 % | −126,04 USD |
| 2026 au 1er octobre | −0,52 % | +5,42 % | +772,14 USD |

À 0,18 % de frais par côté, E16 a déjà 312,39 USD d’avance fin 2025 et finit avec 786,16 USD d’avance. [Rendements annuels](returns_Y.csv) · [Soldes](diagnostic/balances.csv) · [Trimestres](returns_Q.csv).

## Fiabilité des alertes

- **Délai.** Sur 21 épisodes complets, E16 en repère 20 contre 18 pour E11 et 17 pour E10. Le délai moyen pénalisé est de 3,29 séances, contre 3,48 et 5,00. Une alerte déjà active compte pour zéro, une absence coûte la durée de l’épisode. E16 est déjà actif au début de huit épisodes. [Épisodes](episodes.csv) · [Délais](timing.csv).
- **Fréquence.** E16 alerte 469 jours sur 1 190. Sur les dates évaluables, la moyenne des cinq prochains paniers, en incluant celui du jour, est négative dans 53,66 % des cas sous alerte et 51,22 % des cas sans alerte. Sur les 463 alertes avec un panier du jour évaluable, 206 paniers sont gagnants. Après calcul, un contrôle supplémentaire montre que 19 calendriers décalés sur 100 détectent au moins autant d’épisodes avec un délai au moins aussi court. [Contrôle des alertes](diagnostic/alert_shifts.csv).
- **Précision.** Sur 1 161 dates évaluables, l’erreur quadratique des probabilités de perte, appelée score de Brier, atteint 0,2807 pour E16, 0,2750 pour E11, 0,2737 pour les résultats définitifs seuls et 0,2674 pour la simple fréquence historique recalculée chaque année. Une valeur basse est préférable. E16 échoue au critère de précision. [Mesures](monitor.csv) · [Tests prédictifs](predictive_bootstrap.csv).
- **Rendement.** Parmi les 100 calendriers décalés, aucun ne fait aussi bien financièrement à 0,08 % et un seul à 0,18 %. En revanche, la comparaison des rendements journaliers avec B29 par rééchantillonnage de blocs de 20 séances donne une valeur p ajustée de 0,381 aux deux tarifs. Les blocs de 10 et 40 séances conduisent à la même décision. Les décalages testent le calendrier à réduction moyenne constante, tandis que le second test compare E16 à B29 sans réduction. [Décalages](shifts.csv) · [Tests de rendement](bootstrap.csv).

## Reproduction et limites

Chaque année, la régression logistique apprend uniquement sur les cibles entièrement connues avant le 1er janvier. Les variables de marché sont mesurées à la clôture. Les coefficients de taille sont 100 %, 85 %, 70 % et 50 % selon les seuils appris. Le protocole était fixé avant le calcul E16, mais la baisse et les résultats antérieurs étaient connus. Les titres, les séances et les horizons se recoupent. Cette simulation ne constitue pas un suivi prospectif indépendant.

Les courbes B29, E10, E11 et du témoin à résultats définitifs ont été reproduites aux deux tarifs. Les probabilités et décisions des 25 ajustements annuels ont été recalculées depuis les coefficients enregistrés. [Ajustements](fits.json) · [Manifeste](manifest.json) · [Contrôles](diagnostic/checks.json).

Depuis la racine du projet avec les archives locales E11 disponibles, exécuter les commandes suivantes.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e16_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e16_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e16_collectif.py
~~~

Les journaux simulés figurent dans `artifacts/research/us_e16_collectif/20261223-v1`. Aucun changement du pipeline, aucun ordre envoyé, aucune collecte externe.
