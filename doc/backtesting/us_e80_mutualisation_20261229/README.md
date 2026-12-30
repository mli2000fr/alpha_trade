# E80 · Apprendre sur plusieurs titres pour sélectionner les LONG

**C et D satisfont les critères de comparaison avec Per Symbol aux deux tarifs.** D subit le plus faible recul des trois nouvelles règles principales. C résiste le mieux quand on lui confie en juin les positions de A. Ce sont deux candidats au suivi virtuel. À 0,18 % par côté, chacun termine légèrement sous son capital de départ sur le parcours complet. Aucune activation dans les comptes, les modèles ou le batch.

## Le résultat en portefeuille

Simulation historique du 5 janvier au 16 octobre 2026. Départ avec 100 000 $, cinq positions au maximum, actions entières, 198 séances. Les frais sont appliqués à l’achat puis à la vente. Le rendement et la plus forte baisse depuis un sommet incluent les frais de 0,08 % par côté. Le recul prend en compte les mouvements en cours de séance dans la limite des cours disponibles.

| Présélection | Solde à 0,08 % | Rendement | Recul maximal | Solde à 0,18 % | Achats à 0,08 % |
|---|---:|---:|---:|---:|---:|
| A · Per Symbol E49 | 97 926 $ | −2,07 % | −21,80 % | 93 475 $ | 156 |
| B · Modèle commun | **113 331 $** | +13,33 % | −16,19 % | 108 169 $ | 152 |
| C · Commun personnalisé | 103 265 $ | +3,26 % | −16,74 % | 98 169 $ | 159 |
| D · Combinaison dynamique | 104 738 $ | +4,74 % | **−13,73 %** | 99 584 $ | 160 |
| F · Témoin E62-F, rangs Oracle et Per Symbol | 130 045 $ | +30,05 % | −19,70 % | 124 363 $ | 151 |

![Capital et pouvoir de classement quotidien](e80.png)

B obtient le meilleur solde parmi B, C et D. Il reste derrière le témoin [E62-F](../us_e62_top_long_20261228/README.md) et son avance sur A dépend fortement du départ. Pour 15 départs successifs de 40 séances, son écart médian face à A est de −4 035 $ à 0,08 %. D obtient +2 499 $ en médiane et C +2 176 $. Les fenêtres se chevauchent.

## Pourquoi mutualiser les données ?

L’historique utilisable d’un titre contient au maximum 1 247 exemples d’entraînement. Les deux modèles communs disposent de **2 198 962 exemples sur 1 788 titres**. Plusieurs actions peuvent réagir au même choc de marché. Deux signaux consécutifs sur une même action partagent aussi une partie du futur observé. Ces exemples ne sont donc pas indépendants.

Les archives E49 partent de janvier 2020. Après initialisation des indicateurs, les signaux d’entraînement vont du 29 décembre 2020 au 15 décembre 2025. Toutes les issues utilisées pour entraîner les arbres étaient disponibles au plus tard le 31 décembre 2025. Les deux modèles LightGBM sont fixes pendant le test. La cible mesure le gain net après une entrée à l’ouverture suivante, un stop de 5 % et une sortie après dix séances, frais de 0,08 % par côté. Le résultat n’est exploité qu’à la onzième séance, y compris si le stop intervient avant.

- **B** apprend une règle commune sur les 29 indicateurs directionnels, sur toutes les journées admissibles des titres, y compris hors sélection Oracle.
- **C** ajoute six mesures propres au titre. Il suit les taux de réussite et gains moyens échus sur 60 et 252 séances, puis les moyennes sur 252 séances de la volatilité et de la force relative à 20 séances.
- **D** combine les rangs de A et C selon leur capacité récente à placer les gagnants devant les perdants. Le poids de C débute à 50 % et tient ensuite compte des résultats disponibles sur 20 et 60 séances. Il vaut en moyenne 57,36 % pendant le test.

Ce protocole prolonge [E9](../us_e9_hierarchy_20261223/README.md) avec des arbres et un véritable suivi des positions. Les archives, le calendrier et la calibration diffèrent de ceux d’E9. Les écarts ne mesurent donc pas à eux seuls l’effet du choix de l’algorithme.

## Qualité des prédictions

Sur 31 079 candidatures Oracle communes, 29 421 ont une issue exploitable, réparties sur 188 séances. Les dernières sorties ne sont pas toutes connues. Les moyennes donnent le même poids à chaque journée. L’AUC mesure la fréquence à laquelle un gagnant reçoit un rang supérieur à celui d’un perdant, avec un demi-point en cas d’égalité. Un classement aléatoire vaut 0,50. L’erreur de Brier mesure l’écart quadratique entre la probabilité et le résultat binaire. Plus elle est faible, mieux c’est.

| Règle | AUC quotidienne | Erreur de Brier | Probabilité moyenne | Réussite observée |
|---|---:|---:|---:|---:|
| A | 0,5065 | 0,2253 | 37,38 % | 29,54 % |
| B | 0,5410 | 0,2079 | 32,97 % | 29,54 % |
| C | 0,5393 | 0,2081 | 33,04 % | 29,54 % |
| D | 0,5351 | — | Rang combiné | 29,54 % |

B et C réduisent la surestimation de la réussite et améliorent le classement face à A. L’ajout de l’historique local de C n’améliore pas ces deux mesures face à B.

Dans un [contrôle complémentaire](fixed_weight.csv) réalisé après le replay, combiner les rangs à parts égales donne une AUC de 0,5312. D fait mieux sur 89 séances, moins bien sur 86 et jeu égal sur 13. La pondération dynamique change 225 candidatures sur 1 893. L’écart d’AUC est faible. Ce contrôle porte uniquement sur le classement. Le gain financier propre à la pondération dynamique reste à mesurer.

## Robustesse et influence du portefeuille de départ

Les [critères fixés avant l’entraînement](protocole.md) doivent tenir avec chaque tarif. Pour passer, il faut battre A en continu, sur les deux scénarios de juin et au retrait de ses trois meilleurs titres, sans aggraver le recul de plus d’un point sur les trois parcours principaux. Il faut aussi remporter au moins huit fenêtres sur quinze.

| Règle | Reprise de A en juin | Départ en espèces en juin | Sans trois gagnants de A | Victoires sur 15 à 0,08 % puis 0,18 % | Critères aux deux tarifs |
|---|---:|---:|---:|---:|---|
| A | 97 926 $ | 82 462 $ | 84 009 $ | — | Référence |
| B | 113 921 $ | **115 134 $** | 113 331 $ | 6 et 7 | Non |
| **C** | **118 947 $** | 108 583 $ | 106 628 $ | 8 et 8 | **Oui** |
| **D** | 112 162 $ | 97 386 $ | 103 614 $ | 9 et 8 | **Oui** |
| F | 85 436 $ | 92 602 $ | 128 648 $ | 8 et 8 | Non |

Les trois colonnes en dollars correspondent aux frais de 0,08 %. La reprise commence avec 110 231 $ et les positions de A à la clôture du 17 juin. Le redémarrage du 18 juin part de 100 000 $ et réinitialise aussi le pilote. Sur ces 84 séances, D perd 2,61 % en repartant en espèces, mais gagne 1,75 % en reprenant A. C gagne respectivement 8,58 % et 7,91 %. En conservant leur propre portefeuille ouvert en janvier, C perd 2,68 % pendant ces mêmes séances et D gagne 1,41 %.

Le test de retrait porte sur le parcours complet. Il bloque les entrées du compte suiveur sur les trois meilleures contributions réalisées de A, sans remplacement. À 0,08 %, ce sont SANM, TER et VSEC. Ce diagnostic rétrospectif ne teste pas le retrait des meilleurs gagnants propres à chaque variante.

## Que se passe-t-il si on conserve les limites de sélection d’E79 ?

A reprend la liste d’E49. B, C et D choisissent chaque soir parmi 147 à 164 titres du groupe Oracle ayant un modèle Per Symbol et une AUC de calibration d’au moins 0,50. Ils conservent le nombre de candidats de A et peuvent sortir des dix premières places ou descendre sous le seuil initial de 50 %. Le pilote conserve ses variables E49, dont la probabilité brute. P2 est recalculé dans chaque liste, puis P4 et la protection mixte s’appliquent. L’expérience mesure un changement de présélection. Elle ne remplace pas tous les usages en aval de Per Symbol.

Pour X, Y et Z, on limite le choix aux vingt premiers rangs bruts avec les filtres de [l’expérience E79](../us_e79_esperance_20261229/README.md).

| Règle restreinte | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Victoires sur 15 à 0,08 % puis 0,18 % |
|---|---:|---:|---:|---:|
| X · B restreint | 121 069 $ | −11,11 % | 115 285 $ | 8 et 8 |
| Y · C restreint | 96 820 $ | −18,86 % | 91 875 $ | 7 et 7 |
| Z · D restreint | 91 194 $ | −18,29 % | 87 543 $ | 7 et 7 |

X mérite attention sur le parcours complet. À la reprise du compte A, il termine seulement 264 $ devant A et subit un recul maximal de 17,83 % contre 15,05 % pour A. Il dépasse donc la tolérance d’un point. Y et Z échouent sur le parcours complet. L’accès à un groupe plus large contribue aux résultats de C et D.

## Vérification et limites

Deux entraînements ont produit les mêmes fichiers de modèles, prédictions et listes. Les 29 indicateurs reconstruits ont été comparés aux archives sur les 31 079 lignes. Le contrôle indépendant recalcule les AUC et les poids de D selon les dates réelles de disponibilité. Les 304 simulations reproduisent les témoins A et F, avec vérification des positions reprises, des achats et des frais.

Les 1 893 candidatures de chaque règle précèdent les contrôles de cours et la décision du pilote. Pour C, 145 des 159 achats à 0,08 % concernent des titres absents de la liste de A le même soir. Pour D, ce sont 111 achats sur 160. THR le 1er juin et TOELY le 17 septembre n’avaient pas de cours d’ouverture exploitable pour quatre candidatures. Aucun achat simulé n’utilise un cours manquant.

Les cours à cinq minutes sont partiellement disponibles. Sur le parcours principal à 0,08 %, 65 des 1 005 observations titre-séance de C et 106 des 1 000 observations de D utilisent des cours journaliers de secours. Les données partielles et les journées à volume nul limitent la précision des exécutions. L’univers est fixe et la période de test a déjà servi à d’autres expériences. La validation sur de nouvelles séances reste nécessaire. Les conditions de passage sont relatives à A et ne garantissent pas une rentabilité positive.

## Reproduction et données

Depuis la racine du projet, avec l’environnement, les archives locales et la base historique disponibles, exécuter les modules dans cet ordre. La collecte des prix ouvre une transaction SQL en lecture seule. Si les prix E80 sont déjà archivés, sauter cette commande pour rejouer à données identiques.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e80_panel
.\.venv\Scripts\python.exe -m scripts.research.us_e80_train
.\.venv\Scripts\python.exe -m scripts.research.us_e80_prices
.\.venv\Scripts\python.exe -m scripts.research.us_e80_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e80_review
.\.venv\Scripts\python.exe -m pytest -q tests/test_us_e80_mutualisation.py
```

- [Effectifs d’entraînement](training.csv), [prédictions](predictions.csv), [poids et trajectoires](reliability.csv), [AUC et erreurs](skill.csv), [détail quotidien](skill_daily.csv).
- [Listes](selections.csv), [scores du pilote](scores.csv), [signaux et achats](signals.csv), [propositions](plans.csv), [ordres simulés](orders.csv).
- [Synthèse](summary.csv), [comparaisons](comparisons.csv), [comptes](accounts.csv), [soldes quotidiens](daily.csv), [couverture des cours](coverage.csv), [empreintes des fichiers](manifest.json).
