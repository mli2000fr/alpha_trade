# E35 — Peut-on anticiper une dégradation des LONG ?

**Décision du 26 décembre 2026 — conserver E26 sans cette alerte.** Sur 100 000 $ de départ, E35 finit à 395 468 $ contre 444 389 $ pour E26, à 0,08 % de frais par côté. Le recul maximal en séance s’améliore de 0,30 point. L’alerte arrive 61 séances après le sommet de novembre 2024 et réduit davantage d’achats au rebond que pendant la baisse.

![Recul E26, votes et achats proposés de novembre 2024 à avril 2025](e35.png)

## Le retournement de fin 2024

En clôture, E26 atteint un sommet de 339 389 $ le **27 novembre 2024**. Il passe sous −10 % le 21 février 2025. Le 28 février, à la première alerte de cet épisode, la baisse atteint déjà **11,90 %**. Aucune entrée n’est proposée ce soir-là. La première réduction concerne RDNT, signal du 3 mars pour l’ouverture du 4. Le creux du 4 avril atteint −19,87 %. Le compte retrouve son sommet le 12 mai. Ces dates concernent le portefeuille E26 simulé à frais usuels, pas l’indice américain.

| Mois de sélection | LONG gagnants à terme | Gain moyen des paniers | Séances en alerte | Achats proposés sous alerte |
|---|---:|---:|---:|---:|
| Novembre 2024 | 79/200 · 39,5 % | +0,50 % | 0 | 0 |
| Décembre | 64/210 · 30,5 % | −0,86 % | 0 | 0 |
| Janvier 2025 | 53/198 · 26,8 % | −1,90 % | 0 | 0 |
| Février | 22/188 · 11,7 % | −3,73 % | 1 | 0 |
| Mars | 47/210 · 22,4 % | −1,75 % | 3 | 1 |
| Avril | 95/206 · 46,1 % | +4,26 % | 7 | 5 |

Le taux de réussite compte les titres, le rendement moyen donne le même poids à chaque panier quotidien. Ces résultats théoriques B29 sont regroupés par date de sélection et connus plus tard. Le pilote ne transforme qu’une partie des signaux en propositions d’achat. [Détail mensuel et annuel](periods.csv)

## Comment fonctionne la règle

Le [protocole](protocole.md) compare la moyenne des cinq dernières séances à celle des vingt précédentes. Une voix par indicateur dégradé. À partir de trois voix sur quatre, deux fois en trois séances, E35 divise par deux les montants des **nouveaux** achats E26 à l’ouverture suivante. Les sorties et positions existantes suivent leur fonctionnement habituel.

| Indicateur | Seuil de dégradation | Variation au 28 février |
|---|---:|---:|
| Volatilité réalisée du SPY sur 20 séances | +10 % en relatif | −9,98 % |
| Part des titres au-dessus de leur moyenne à 20 séances | −10 points | −23,07 points |
| Dispersion des rendements entre actions | +10 % en relatif | +10,16 % |
| Taux de réussite LONG à deux séances | −10 points | −16,22 points |

En décembre, deux indicateurs se détériorent ensemble pendant 13 séances sur 21, sans jamais atteindre trois voix. En janvier, trois voix ne sont réunies que le 23. Le premier double signal se produit les 27 et 28 février. Abaisser le seuil à deux voix déclenche 417 journées d’alerte sur l’historique et ramène le capital à 317 542 $.

Les trois premières séries viennent d’[E12](../us_e12_regimes_20261223/README.md), avec un univers historique de 1 790 actions et les limites de composition de cette archive. Le taux rapide d’E11 utilise les LONG proposés deux séances auparavant, valorisés à la clôture ou au stop, frais inclus. La variante à échéance attend onze séances. Les résultats futurs et les dates de sommets sont réservés au diagnostic. [Signaux au fil des séances](signals.csv) · [Décisions par titre](decisions.csv) · [Résultats différés](outcomes.csv)

## Quelle valeur prédictive ?

Une alerte est considérée comme juste si les paniers des dix dates de sélection à partir du soir de décision perdent en moyenne de l’argent. Il faut huit paniers complets et attendre l’ouverture de la vingtième séance suivante pour évaluer la fenêtre.

- **82 séances en alerte sur 1 190**, réparties en 20 épisodes. Sur 1 139 fenêtres évaluables, 555 sont perdantes, dont seulement 28 détectées (5,0 %). Les 54 autres journées d’alerte sont des fausses alertes selon ce critère. En ne gardant que le premier jour de chaque épisode, 8 sur 20 précèdent une perte.
- La fréquence des pertes vaut **34,1 % sous alerte contre 49,9 % autrement**. L’écart de −15,7 points a un intervalle à 95 % de −34,3 à +5,6 points. Les fenêtres se chevauchent. Les 5 000 tirages de blocs de 40 séances préservent une partie de cette dépendance. Les blocs de 20 et 60 séances conduisent à la même incertitude.
- Le compte E26 gagne en moyenne 4,31 % sur les vingt séances suivant une alerte, contre 2,86 % sinon. Les deux groupes comprennent des positions antérieures. Ces chiffres ne justifient pas de transformer l’alerte en signal d’achat.
- Sur sept replis distincts d’au moins 10 % en clôture, seuls deux sommets sont précédés d’une alerte dans les dix séances antérieures. Le dernier repli est encore ouvert en fin d’archive.

[Comparaison des signaux](detection.csv) · [Épisodes](episodes.csv) · [Replis](drawdowns.csv) · [Intervalles](intervals.csv)

## Résultat des simulations

Départ de 100 000 $ en 2021 et parcours commun jusqu’au 3 janvier 2022. À cette date les comptes valent 93 717 $ au tarif habituel et 89 112 $ au tarif élevé. Les 1 190 séances d’exécution vont du 4 janvier 2022 au 1er octobre 2026. Les trois références reproduisent chaque clôture d’E33 à 0,000001 $ près aux deux tarifs. Les prix quotidiens remplacent les données intrajournalières incomplètes selon les règles du moteur.

| Stratégie | Capital à 0,08 % | Recul maximal en séance | Capital à 0,18 % | Recul maximal en séance |
|---|---:|---:|---:|---:|
| E26 | 444 389 $ | −22,29 % | 322 550 $ | −24,29 % |
| E26 avec E35 | 395 468 $ | −21,99 % | 289 545 $ | −23,99 % |
| B29 | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| B29 avec E35 | 346 630 $ | −22,96 % | 248 434 $ | −25,41 % |
| E33 simple | 465 989 $ | −20,08 % | 346 232 $ | −21,75 % |
| E33 simple avec E35 | 411 585 $ | −19,74 % | 310 123 $ | −21,42 % |

À frais usuels, seules 36 des 82 séances d’alerte correspondent à des propositions. Sur 860 propositions, 55 sont réduites, pour 54 achats exécutés à taille réduite. L’écart de rendement quotidien moyen face à E26 vaut −1,08 point de base, avec un intervalle à 95 % de −2,41 à +0,13. Sur la fenêtre fixe d’E34 du 26 novembre au 8 avril, la perte passe de 19,75 % à 19,44 %. Sur les dates exactes du sommet et du creux d’E26, elle passe de 19,87 % à 19,56 %.

À 0,08 %, la comparaison d’une seule séance aux vingt précédentes aboutit à 389 869 $, celle de dix à quarante à 404 795 $, et la variante à résultats définitifs à 402 333 $. Aucune ne rejoint E26. Parmi les 199 décalages du calendrier des alertes, seuls 29 font moins bien qu’E35, avec une médiane de 425 588 $ et un 95e centile de 465 105 $. Ces décalages conservent la durée des alertes mais touchent un nombre différent de propositions. [Portefeuilles](portfolios.csv) · [Rotations](rotations.csv) · [Synthèse](controls.csv)

## Les alertes pendant le rebond

Entre le sommet de novembre et le creux d’avril, E35 ne touche qu’une proposition sur 80. Du 8 au 16 avril, elle en réduit cinq. Du 4 au 30 avril, E26 rebondit de 16,27 % et le compte avec alerte de 12,42 %.

Un [contrôle ajouté après observation](diagnostic.md) désactive une seule séquence d’alerte à la fois. Rétablir les montants E26 du 8 au 16 avril porte le capital final à 409 083 $, soit **13 615 $ de plus** réinvestissements compris. À l’inverse, la séquence du 28 février au 3 mars a préservé environ 1 618 $. Les effets de ces simulations séparées ne s’additionnent pas. [Détail des vingt séquences](influence.csv)

## Conclusion et reproduction

L’alerte réduit un peu le recul maximal aux deux tarifs, mais échoue aux critères d’anticipation, de fréquence des pertes, de capital et de comparaison aux rotations. L’historique a déjà servi aux expériences précédentes. Une piste distincte serait de tester si la dégradation progressive des LONG par rapport aux candidats Oracle précède les pertes, en distinguant dégradation initiale et reprise. Aucun changement dans le batch, les portefeuilles virtuels, les collectes ou l’IHM.

[Décision et empreintes des fichiers](manifest.json). Les courbes et le protocole horodaté sont dans `artifacts/research/us_e35_alertes/20261226-v1`. Depuis la racine du projet, avec les archives locales disponibles, exécuter dans cet ordre.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e35_alertes
.\.venv\Scripts\python.exe -m scripts.research.us_e35_episodes
.\.venv\Scripts\python.exe -m scripts.research.us_e35_review
.\.venv\Scripts\python.exe -m pytest -o addopts= --no-cov -q tests/test_us_e35_alertes.py
~~~
