# E41 — Réduire les achats quand le signal LONG se dégrade

**27 décembre 2026 · Décision de recherche — conserver B29.** Les tailles de 75 % et 50 % préservent les 95 grands gagnants B29 à frais usuels. Les montants gagnés changent. Sur les quatre horizons d’E40, la baisse des pertes cumulées ne compense pas la baisse des gains. Sur E39, laisser quatre achats en liquidités apporte 16 069 $ supplémentaires, sans améliorer la période difficile. Aucune des quinze règles principales ne satisfait tous les [critères prédéfinis](protocole.md).

![Écarts de capital à la fin de la simulation et protection pendant la baisse](e41.png)

## Ce que signifie une réduction

Si B29 prévoit 10 000 $ pour un titre signalé, le compte vise 7 500 $, 5 000 $ ou 0 $ avant arrondi en actions entières. Le reste demeure disponible pour les séances suivantes. Aucun autre titre ne prend sa place et aucun autre poids cible n’est majoré. Une position déjà ouverte garde ses règles de sortie.

- **[E39](../us_e39_consensus_20261226/README.md)** déclenche une alerte quand le modèle actuel reste positif et que l’ancien est à 50 % ou moins, après au moins trois accords positifs sur les cinq séances précédentes.
- **[E40](../us_e40_degradation_20261227/README.md)** exige une baisse du score LONG d’au moins 5 points et au moins 60 % de variations négatives. Trois variations demandent quatre clôtures. Les quatre horizons sont testés séparément. Le seuil alternatif de 3 points sur dix variations reste exploratoire.
- **B29** conserve son classement et les 860 propositions du pilote P2/P4. Chaque compte gère indépendamment ses liquidités, quantités entières, exclusions, stops, intérêts, dividendes et protection mixte. Les comptes partent de 100 000 $ en 2021. Après l’amorçage commun, ils valent 93 717 $ à 0,08 % par côté et 89 112 $ à 0,18 % le 3 janvier 2022. Les 1 190 dates de décision vont jusqu’au 30 septembre 2026, puis le dernier rejeu s’arrête le 1er octobre. Toutes les clôtures B29 correspondent aux archives E39 et E40 à 0,000001 $ près. Les 9 472 sélections, leurs versions de modèle et leurs scores sont communs aux deux sources.

## Capital final

B29 termine à **380 035 $** avec les frais de 0,08 % par côté. Le premier nombre de la deuxième colonne compte les sélections qui signalent un risque. Le second compte celles qui atteignent le stade de la proposition du pilote. La dernière colonne rappelle l’expérience initiale où le pilote pouvait acheter le titre suivant du classement.

| Alerte | Sélections / propositions | 75 % investis | 50 % investis | 0 % investi | Exclusion avec remplacement possible |
|---|---:|---:|---:|---:|---:|
| E39 divergence | 86 / 4 | 382 883 $ | 390 235 $ | **396 105 $** | 471 972 $ |
| E40 sur 3 variations | 552 / 39 | 372 502 $ | 368 287 $ | 336 860 $ | 370 583 $ |
| E40 sur 5 variations | 556 / 40 | 373 201 $ | 365 515 $ | 321 219 $ | 251 355 $ |
| E40 sur 10 variations | 264 / 27 | 378 868 $ | 378 967 $ | 340 323 $ | 338 154 $ |
| E40 sur 20 variations | 69 / 6 | 378 662 $ | 376 826 $ | 378 706 $ | 334 260 $ |

À 0,18 % par côté, B29 termine à **270 525 $**.

| Alerte | 75 % investis | 50 % investis | 0 % investi |
|---|---:|---:|---:|
| E39 divergence | 275 642 $ | 277 657 $ | 281 889 $ |
| E40 sur 3 variations | 270 031 $ | 266 402 $ | 248 271 $ |
| E40 sur 5 variations | 266 457 $ | 263 392 $ | 231 917 $ |
| E40 sur 10 variations | 272 318 $ | 272 246 $ | 250 678 $ |
| E40 sur 20 variations | 269 536 $ | 268 646 $ | 272 015 $ |

Les écarts sont calculés avant arrondi. Les frais modifient aussi les quantités qui peuvent être achetées. Voir le [bilan détaillé](summary.csv), les [comptes](accounts.csv) et les [années](annual.csv).

## Pertes évitées et bénéfices conservés

Les montants ci-dessous portent sur les positions ouvertes et clôturées pendant la comparaison à frais usuels. Un grand gagnant est un achat dont le gain net atteint 15 %. Le rapprochement utilise la date d’entrée et le symbole. Le pourcentage de gains conservés rapporte le bénéfice obtenu sur les mêmes grands gagnants aux 700 014 $ cumulés par B29 sur ces positions. Ce capital est réutilisé au cours du temps. Il ne faut donc pas additionner ces bénéfices au solde final.

| Alerte et taille | Pertes évitées | Bénéfices sacrifiés | Grands gagnants conservés | Part de leurs bénéfices | Écart final |
|---|---:|---:|---:|---:|---:|
| E39 à 0 % | −6 641 $ | −22 711 $ | 95/95 | 101,74 % | +16 069 $ |
| E40 sur 3 à 50 % | 21 689 $ | 33 439 $ | 95/95 | 98,06 % | −11 749 $ |
| E40 sur 5 à 50 % | 42 223 $ | 56 748 $ | 95/95 | 95,49 % | −14 521 $ |
| E40 sur 10 à 75 % | 12 729 $ | 13 898 $ | 95/95 | 99,30 % | −1 168 $ |
| E40 sur 10 à 50 % | 26 494 $ | 27 563 $ | 95/95 | 98,73 % | −1 068 $ |
| E40 sur 10 à 0 % | 126 879 $ | 166 595 $ | 90/95 | 86,58 % | −39 713 $ |
| E40 sur 20 à 50 % | 11 235 $ | 14 445 $ | 95/95 | 99,06 % | −3 209 $ |

Un chiffre négatif dans les deux premières colonnes indique davantage de pertes ou de bénéfices. Les positions non clôturées, celles héritées de l’amorçage et les intérêts expliquent le résidu. Le fichier de synthèse distingue les effets directs proportionnels sur les achats B29 à quantités initiales fixes (`direct_saved`, `direct_missed`) et les différences réellement simulées avec réinvestissement (`avoided`, `sacrificed`).

**E39.** EXTR, CEVA, TREX et ATRO étaient les quatre seuls achats concernés du pilote inchangé. Tous ont perdu de l’argent, pour 10 074 $ cumulés. Après suppression, les montants réinvestis conduisent à 22 711 $ de bénéfices supplémentaires et 6 641 $ de pertes supplémentaires. Le recul maximal reste voisin de 23,34 %. L’avance de 91 936 $ de l’E39 d’origine incluait les titres de remplacement et les décisions ultérieures d’un pilote différent. La différence entre ces expériences ne permet pas d’attribuer ce gain aux quatre refus.

**E40.** À 75 % et 50 %, les 859 achats B29 sont tous conservés à frais usuels. À 0 % sur dix variations, 27 achats sont directement évités. Les règles de blocage après des pertes consécutives changent ensuite 15 autres décisions, avec 14 achats en moins et un achat supplémentaire à une date sans alerte. Exemple d’AVAV, le refus du 21 juin 2024 décale la série de pertes. Le compte est bloqué sur ce titre le 31 décembre 2025, alors que B29 réalise 36 389 $ de bénéfice sur cette position à sa sortie le 15 janvier 2026. La [liste des différences](changes.csv) distingue les refus directs des blocages ultérieurs. Voir aussi les achats de référence à [0,08 %](baseline_8.csv) et [0,18 %](baseline_18.csv).

## Baisse du 27 novembre 2024 au 4 avril 2025

On réinitialise chaque simulation aux mêmes positions, liquidités et historiques de B29 à la clôture du 27 novembre. Le compte de référence perd **20,43 %** entre ces dates à frais usuels.

| Alerte | Propositions signalées | 75 % investis | 50 % investis | 0 % investi |
|---|---:|---:|---:|---:|
| E39 divergence | 0 | −20,43 % | −20,43 % | −20,43 % |
| E40 sur 3 variations | 6 | −20,22 % | −19,31 % | **−17,44 %** |
| E40 sur 5 variations | 2 | −20,28 % | −20,11 % | −19,33 % |
| E40 sur 10 variations | 3 | −20,65 % | −20,13 % | −19,10 % |
| E40 sur 20 variations | 1 | −20,26 % | −20,09 % | −19,73 % |

Sur trois variations à 0 %, l’avantage de 2,99 points sur cette période s’accompagne d’un manque à gagner de 43 175 $ sur le rejeu complet. Le recul maximal en séance passe de 23,34 % à 23,49 %. Cette règle ne protège donc pas uniformément le portefeuille.

## Robustesse et limites

- La meilleure valeur p corrigée des quinze variantes est de 0,547 à frais usuels sur des blocs de 20 séances. Aucune ne franchit le seuil de 0,05, y compris sur 10 et 40 séances. Les [tests](tests.csv) utilisent 10 000 rééchantillonnages appariés par blocs circulaires et une correction de Holm. Ces données ont déjà servi aux études précédentes.
- E39 à 0 % conserve de 8 410 $ à 13 882 $ d’avance quand on rétablit tour à tour la taille normale sur un des quatre titres. Une des 99 répartitions aléatoires de même effectif annuel parmi les propositions couvertes fait au moins aussi bien à frais usuels. Ce diagnostic reste limité à quatre décisions, sans intervention pendant la baisse étudiée.
- Le seuil exploratoire de 3 points sur dix variations à 50 % finit à 380 515 $, soit +479 $, avec un recul maximal de 23,15 %. L’avance disparaît dans 19 des 29 retraits individuels de titres et 37 des 99 tirages aléatoires font au moins aussi bien. Le seuil figurait déjà dans les contrôles d’E40. Voir les [contrôles](controls.csv) et le [verdict par critère](manifest.json).
- Le simulateur peut utiliser les cours quotidiens quand le détail intrajournalier manque. Les niveaux de frais sont des hypothèses et le résultat n’a pas été confirmé sur des dates inédites.

## Reproduction locale

Les [propositions](proposals.csv) sont figées avant le rejeu. Les courbes, ordres et empreintes des entrées restent dans `artifacts/research/us_e41_tailles/20261227-v1`. À la racine du projet, avec les archives locales, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e41_tailles
.\.venv\Scripts\python.exe -m scripts.research.us_e41_controls
.\.venv\Scripts\python.exe -m scripts.research.us_e41_indirect
.\.venv\Scripts\python.exe -m scripts.research.us_e41_review
.\.venv\Scripts\python.exe -m pytest -o addopts= -q --no-cov --tb=short tests/test_us_e41_tailles.py tests/test_us_e40_degradation.py tests/test_us_e39_sensitivity.py tests/test_us_e19_rotation.py tests/test_us_e8_collectif.py tests/test_us_e2_capacity.py tests/test_us_e1_b29.py
```

Aucune modification de la sélection, des ordres Alpaca, des portefeuilles virtuels ou de la configuration du batch.
