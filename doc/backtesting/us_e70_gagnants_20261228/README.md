# E70 · Peut-on reconnaître les grands gagnants avant l’achat ?

**Le consensus manque les 19 grands gagnants de B5 en 2026.** Sur les 40 achats clôturés dont E68-C a réduit la taille, le consensus en rétablit un seul à 100 %, ALNY. Cette position perd de l’argent. E70-F termine à 139 835 USD contre 140 419 USD pour E68-C. Les [critères prévus](protocole.md) ne sont pas atteints. Aucun ajout au suivi virtuel.

![Rendements des titres avant achat relativement à SPY et résultats nets des 40 achats concernés](e70.png)

## Méthode

Les trajectoires ont été calculées puis figées avant leur rapprochement avec les opérations clôturées. Les prix, volumes et prédictions s’arrêtent à la clôture du signal. Le classement Oracle et les probabilités LONG sont observés parmi les 179 premiers rangs, sans interpolation. Il faut trois observations sur cinq, dont le signal, et deux sur trois pour la pente courte. Pour la probabilité LONG, seules les observations de la même version Per Symbol sont comparées. Une observation insuffisante ne donne aucun vote.

On mesure d’abord la détection sur les opérations du compte habituel N, en gardant la définition d’[E69](../us_e69_reprise_20261228/README.md). Un grand gagnant rapporte au moins 15 % nets du montant initial à la clôture de la position. La durée dépend des sorties du simulateur. Les positions encore ouvertes sont exclues des taux. On isole ensuite les achats réduits dans le compte E68-C, au même jour et sur le même titre. Le résultat de N reste la référence pour classer les opérations.

| Vote | Condition connue avant l’achat |
|---|---|
| A · Accélération Oracle | Le rang progresse sur cinq séances, plus vite sur trois que sur cinq. |
| B · Progression Per Symbol | La probabilité LONG monte sur cinq séances et dépasse 50 % au dernier signal. |
| C · Force relative | Le rendement du titre dépasse celui de SPY sur cinq et sur vingt séances. |
| D · Prix et volumes | Le rendement sur trois séances est positif et accélère par rapport aux trois précédentes. Le volume moyen sur trois séances dépasse d’au moins 25 % la moyenne des dix séances précédentes. |
| E · Consensus | Au moins trois des quatre votes sont positifs. |
| F · Application du consensus | Lorsqu’E68-C réduit les achats, rétablir 100 % de la proposition pour le seul titre qui satisfait E, avant protection mixte. |

Les quatre variantes individuelles appliquent chacune un seul vote comme exception. Les sept comptes disposent de 100 000 USD au départ, avec cinq places et les mêmes propositions. Le pilote conserve son ordre de priorité. Chaque compte suit sa propre trajectoire après exécution.

## Détection sur E49, liste B5

Du 5 janvier au 16 octobre 2026, 148 achats ont été exécutés et 146 clôturés au tarif de 0,08 % par côté. Les règles peuvent repérer le même achat. Le rendement moyen est la moyenne des rendements nets par opération, sans pondération par les montants.

| Signal | Achats repérés | Grands gagnants | Taux | Taux sur les autres achats | Pertes | Rendement moyen |
|---|---:|---:|---:|---:|---:|---:|
| Ensemble | 146 | 19 | 13,01 % | — | 89 | +1,68 % |
| A · Oracle | 49 | 5 | 10,20 % | 14,43 % | 33 | +0,72 % |
| B · Per Symbol | 80 | 11 | 13,75 % | 12,12 % | 49 | +2,32 % |
| C · Force relative | 17 | 1 | 5,88 % | 13,95 % | 13 | −1,54 % |
| D · Prix et volumes | 5 | 1 | 20,00 % | 12,77 % | 4 | −6,31 % |
| E · Consensus | 2 | 0 | 0,00 % | 13,19 % | 2 | −4,79 % |

Le nombre de votes ne classe pas régulièrement les gagnants. Les groupes de zéro, un, deux et trois votes comptent respectivement 4 gagnants sur 38, 12 sur 67, 3 sur 39 et 0 sur 2. Aucun achat n’obtient quatre votes. Le taux de 20 % de D repose sur un seul gagnant parmi cinq achats.

Par date d’entrée, le compte N compte 13 grands gagnants sur 83 opérations clôturées avant le 18 juin, puis 6 sur 63. Le consensus repère PAAS dans la première période et ALNY dans la seconde. Les deux perdent de l’argent. PAAS avait déjà la taille habituelle.

## Les exceptions qui auraient pu aider

Parmi les 40 achats clôturés réduits par E68-C, trois sont de grands gagnants sur N, soit 7,5 %. Le vote A en repère un sur 18 achats signalés, B deux sur 25 et C aucun sur deux. D ne repère aucun de ces 40 achats. Le consensus signale uniquement ALNY.

| Achat | Écart face à SPY sur 5 séances | Sur 20 séances | Votes positifs | Rendement net ultérieur sur N |
|---|---:|---:|---|---:|
| TENB · 24 février | −22,27 points | −20,83 points | Aucun | +18,92 % |
| STX · 17 juillet | −16,11 points | −27,77 points | A et B | +24,89 % |
| ALNY · 9 septembre | +8,21 points | +20,79 points | A, B et C | −4,42 % |
| STX · 16 septembre | −13,54 points | −20,44 points | B | +17,17 % |

TENB ne dispose pas d’une trajectoire Oracle ou Per Symbol suffisante dans la fenêtre. Trois opérations gagnantes concernent seulement deux titres.

## Rejeu des portefeuilles sur B5

| Compte | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Recul maximal | Départ juin à 0,08 % |
|---|---:|---:|---:|---:|---:|
| N · Habituel | 138 078 | −16,04 % | 131 814 | −17,10 % | 93 522 |
| **E68-C · Protection de référence** | **140 419** | **−12,31 %** | **134 653** | **−13,09 %** | 93 727 |
| E70-A · Oracle | 137 740 | −14,76 % | 132 693 | −15,71 % | 95 635 |
| E70-B · Per Symbol | 139 850 | −13,54 % | 134 047 | −14,52 % | 92 852 |
| E70-C · Force relative | 138 052 | −13,79 % | 132 390 | −14,55 % | 93 422 |
| E70-D · Prix et volumes | 140 419 | −12,31 % | 134 653 | −13,09 % | 93 508 |
| E70-F · Consensus | 139 835 | −12,67 % | 133 909 | −13,57 % | 93 508 |

Les soldes sont exprimés en USD. Les écarts sont calculés avant arrondi. Le départ du 18 juin réinitialise le pilote et le compte pour 84 séances. Les reculs maximaux utilisent les observations intrajournalières lorsqu’elles sont disponibles.

**Coût de l’exception ALNY.** E68-C achète 55 actions à 257,07 USD et E70-F en achète 110. La sortie sur seuil de perte le 14 septembre donne −625,48 USD et −1 247,13 USD respectivement. L’exception coûte 621,65 USD sur ce titre. Les effets ultérieurs ramènent l’écart final à −584,42 USD. En suspendant les exceptions uniquement en septembre, F reproduit le solde d’E68-C.

**Effet du vote Per Symbol.** E70-B augmente les gains des grands gagnants de 2 750 USD et ceux des autres opérations non perdantes de 2 619 USD, mais ajoute 5 472 USD de pertes. En incluant l’écart restant de −465 USD, le compte termine 569 USD sous E68-C. Cette décomposition compare les opérations clôturées communes, groupées selon le résultat sur N. Elle inclut les répercussions des changements de capital.

E70-F dépasse E68-C sur 20 des 25 départs de janvier et février, puis sur 6 des 75 fenêtres de 40 séances de la première partie et 4 des 45 dernières. Ces dernières comptent 14 égalités et 27 résultats inférieurs. Les départs ont une date finale commune et les fenêtres glissantes se recouvrent. Les listes secondaires partagent des titres et ne constituent pas des tests indépendants.

## Ancien modèle B29

Sur les 849 opérations clôturées du 3 janvier 2022 au 1er octobre 2026, 94 sont de grands gagnants. Le consensus en retrouve deux sur 36 signaux, soit 5,56 % contre 11,07 % pour l’ensemble. Parmi les 244 achats réduits, on compte 34 grands gagnants. Le consensus repère sept achats et aucun des 34 gagnants. Il signale néanmoins trois opérations non perdantes, ce qui rappelle qu’une opération peut être rentable sans atteindre 15 %.

| Compte | Solde à 0,08 % | Recul maximal | Du 27 novembre 2024 au 8 avril 2025 | Solde à 0,18 % |
|---|---:|---:|---:|---:|
| N | 385 096 | −23,34 % | −21,22 % | 292 170 |
| E68-C | 302 245 | −25,29 % | −18,55 % | 235 363 |
| E70-A | 309 613 | −24,15 % | −19,30 % | 233 075 |
| E70-B | 350 885 | −22,11 % | −18,31 % | 269 792 |
| E70-C | 302 873 | −24,64 % | −18,47 % | 237 043 |
| E70-D | 308 039 | −23,98 % | −18,56 % | 239 679 |
| E70-F | 305 455 | −25,31 % | −18,56 % | 236 542 |

E70-B progresse de 48 640 USD face à E68-C sur B29 et reste derrière le compte N. Le résultat ne se reproduit pas sur B5 en 2026. Les deux générations de modèles restent distinctes. Les propositions historiques B29 utilisent les prix d’ouverture selon E59. Les votes supplémentaires utilisent uniquement les clôtures achevées.

## Observation après calcul pour une éventuelle E71

Les trois grands gagnants réduits de B5 avaient pris du retard sur SPY **sur cinq et sur vingt séances**. Parmi les 30 achats réduits présentant ce retard, 3 ont rapporté au moins 15 %, 16 sont perdants et le rendement moyen atteint +2,21 %. Aucun des dix autres achats n’est un grand gagnant.

Sur B29, parmi les achats réduits disposant des deux mesures, le même profil compte 30 grands gagnants sur 157 (19,11 %) contre 4 sur 86 (4,65 %) pour les autres. Une opération a des données insuffisantes. Le groupe en retard contient aussi 88 pertes sur 157, avec un rendement médian de −2,85 %.

Cette comparaison a été choisie après observation. Elle justifie de tester séparément la stabilisation après un retard et la poursuite de la baisse. Elle ne justifie pas d’augmenter automatiquement les montants. Aucune de ces observations n’a changé les règles d’E70.

## Vérification et reproduction

Deux exécutions ont produit les mêmes 21 fichiers de simulation. Les 4 200 parcours E49 et 28 B29 incluent 1 208 témoins vérifiés face à E69. Les 100 suspensions mensuelles et les comptes de contrôle à taille constante sont supplémentaires. Comme dans les études précédentes, des cours journaliers remplacent les données intrajournalières pour 15 des 148 achats du témoin B5. Les périodes ont déjà été étudiées. Aucun ordre envoyé, aucune collecte et aucun changement du batch ou des portefeuilles virtuels.

Depuis la racine du projet avec les archives locales, lancer les modules dans cet ordre.

```text
python -m scripts.research.us_e70_gagnants
python -m scripts.research.us_e70_detection
python -m scripts.research.us_e70_replay
python -m scripts.research.us_e70_review
```

[Détection](detection.csv) · [Détail des opérations](labels.csv) · [Résultats par période](periods.csv) · [Analyse exploratoire du retard](relative_exploration.csv)

[Critères](summary.csv) · [Parcours](accounts.csv) · [Capital quotidien](equity.csv) · [Propositions](decisions.csv) · [Achats](buys.csv) · [Ordres simulés](orders.csv) · [Achats modifiés](changed_buys.csv)

[Décomposition des écarts](attribution.csv) · [Opérations comparées](paired_trades.csv) · [Suspensions mensuelles](sensitivity.csv) · [Vérifications](manifest.json)

Dans les fichiers de simulation, C désigne le témoin E68-C et E70C l’exception de force relative. Les compteurs de fenêtres et de départs sont toujours mesurés à 0,08 % et répétés pour les deux tarifs.
