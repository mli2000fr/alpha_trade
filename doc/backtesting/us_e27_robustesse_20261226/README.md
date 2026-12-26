# E27 — La variante à cinq indicateurs d’E26 résiste-t-elle aux changements de conditions ?

**Décision du 26 décembre 2026 — retenir la variante pour un suivi prospectif séparé.** Le résultat résiste aux changements modérés de seuils et au retrait de chaque secteur pris séparément. Il dépend néanmoins de quelques titres et surtout des périodes où le marché est au-dessus de sa moyenne à 200 séances avec une volatilité faible. B29 reste inchangé. Aucun suivi automatique, aucune collecte et aucun ordre n’ont été activés.

![Avantage médian des 81 réglages et sensibilité au retrait des réductions](e27.png)

## Ce qui a été rejoué

Le modèle `matched` de [l’expérience E26](../us_e26_trimestres_20261226/README.md) utilise les cinq indicateurs du dernier rapport retenu par E25. Il prend en compte la croissance annuelle des ventes, la marge opérationnelle, sa variation annuelle, le type et l’âge du dépôt. Trois trimestres complets et comparables sont requis pour intégrer l’échantillon. Le modèle garde le dernier rapport comme entrée financière. Les trajectoires trimestrielles complètes restent celles de l’autre modèle, le modèle principal d’E26.

Les rangs sont calculés avant la sélection LONG parmi les corrections admissibles du jour. Le compte conserve 25 % de la taille B29 pour les 12,5 % les moins bien classés, 75 % pour la tranche suivante jusqu’à 25 % et 100 % dans les autres cas. Les titres restent achetables. Les contrôles de retrait rétablissent le montant B29 pour les groupes concernés sans modifier la sélection du pilote ni réentraîner le modèle.

Les 1 210 simulations incluent les deux tarifs, les témoins et les permutations. Les 860 propositions du pilote ont été reproduites dans le même ordre. B29 exécute 858 achats dont 364 admissibles. La règle touche 97 propositions sur 57 titres, correspondant à 95 achats B29 sur 56 titres. Les frais s’appliquent à l’achat comme à la vente. Les comptes ont été initialisés à 4 000 $ avant la période commune de 2021.

| Du 4 janvier 2022 au 1er octobre 2026 | Capital à 0,08 % | Recul maximal intrajournalier | Capital à 0,18 % | Recul maximal intrajournalier |
|---|---:|---:|---:|---:|
| B29 | 15 160,96 $ | −22,61 % | 10 803,00 $ | −25,54 % |
| Variante figée d’E26 | 17 169,14 $ | −21,56 % | 12 910,17 $ | −22,88 % |
| Écart | +2 008,18 $ | +1,04 point | +2 107,17 $ | +2,66 points |

Les écarts sont calculés avant arrondi. Les capitaux B29 et E26 reproduisent les clôtures archivées à moins de 0,000001 $ près. Toutes les comparaisons portent sur le même historique que celui qui a servi à choisir la variante.

## 1. Sensibilité aux seuils

Les 81 combinaisons prévues au [protocole](protocole.md) dépassent B29 en capital final et réduisent le recul maximal aux deux tarifs. À 0,08 %, le capital final le plus faible est de 15 429,22 $ et la médiane de 16 776,49 $. À 0,18 %, le minimum est de 11 451,62 $ et la médiane de 12 560,38 $. Les réglages voisins partagent une grande partie de leurs ordres. Ils ne constituent pas 81 confirmations indépendantes. Les paramètres centraux restent figés. [Grille complète](grid.csv)

## 2. Dépendance aux titres et aux secteurs

On classe les titres selon la baisse du capital final provoquée par la désactivation de leurs réductions, un à un, à 0,08 %. La liste est déterminée après observation des résultats et réutilisée telle quelle au tarif élevé. Ce scénario défavorable sert à mesurer la concentration de l’avantage.

| Réductions désactivées | Avantage restant à 0,08 % | Avantage restant à 0,18 % |
|---|---:|---:|
| Aucune | +2 008,18 $ | +2 107,17 $ |
| DAKT | +1 476,68 $ | +1 667,17 $ |
| DAKT, CECO, ROAD | +881,77 $ | +1 119,41 $ |
| Les trois précédents, AVAV et EYE | +631,38 $ | +1 054,72 $ |
| Les cinq précédents, QNST, MRVL, EXTR, TTD et RCL | −186,86 $ | +496,83 $ |

La règle reste devant B29 après chaque retrait individuel. Au tarif habituel, les cinq premiers retraits cumulés effacent environ 69 % de l’avantage. Le retrait des dix premiers inverse le résultat. [Simulations de concentration](concentration.csv)

Avec le dernier classement sectoriel, les réductions portent surtout sur la technologie (32 achats), l’industrie (23) et la consommation discrétionnaire (17). L’industrie est le secteur dont le retrait coûte le plus à 0,08 %. L’avance reste alors de 1 095,91 $. Pour le premier classement disponible de chaque titre, l’avance minimale après retrait d’un secteur est de 1 316,88 $ au même tarif.

Les classifications Business Quant débutent en septembre 2026. Neuf titres faisant l’objet de réductions changent de secteur entre les deux classements après harmonisation des noms. Six propositions non admissibles restent sans secteur. Ces catégories servent au diagnostic rétrospectif. La règle figée n’utilise aucun classement sectoriel.

## 3. Dépendance au marché

Le régime est mesuré à la clôture du signal. On compare SPY à sa moyenne sur 200 séances, puis sa volatilité annualisée sur les 20 derniers rendements au seuil de 20 %. Une position peut se poursuivre après un changement de régime.

| SPY et volatilité | Achats B29 | Achats ciblés | Effet direct estimé | Avantage restant sans ces réductions |
|---|---:|---:|---:|---:|
| Au-dessus, faible | 600 | 72 | +941,99 $ | +50,18 $ |
| Au-dessus, élevée | 27 | 1 | +10,46 $ | +2 004,49 $ |
| En dessous, faible | 65 | 7 | +28,10 $ | +1 878,56 $ |
| En dessous, élevée | 166 | 15 | +134,22 $ | +1 737,84 $ |

L’effet direct applique la fraction retranchée aux profits et pertes des achats B29, avant arrondis, réinvestissements ou modifications du financement. Il atteint 1 114,78 $ au total, dont environ 85 % dans le premier régime. Les écarts de capital du compte autonome intègrent aussi tous les achats ultérieurs. Ces écarts ne s’additionnent pas.

Le premier régime couvre près de 70 % des achats B29. À lui seul, il représente 72 des 95 achats ciblés. Quand on rétablit les montants B29 pour ces achats, il ne reste que 50,18 $ d’avance au tarif habituel et 352,36 $ au tarif élevé. Avec un seul achat ciblé dans le second régime, on dispose de trop peu d’information pour juger ce cas.

La proportion de titres au-dessus de leur moyenne à 20 séances donne un éclairage complémentaire. Quand elle dépasse 60 %, les 29 réductions coûtent directement 160,76 $ au tarif habituel. En dessous de 40 %, les 31 réductions apportent 649,48 $. Entre les deux, les 35 réductions apportent 626,06 $. Ce constat exploratoire ne justifie pas un nouveau filtre. [Diagnostics par titre, secteur et régime](groups.csv)

## 4. Le choix des dates compte-t-il ?

Les simulations redistribuent les coefficients entre propositions admissibles, puis rejouent le compte entier. Les groupes sans variation de taille conservent nécessairement leur coefficient.

| Répartition aléatoire | Simulations au moins aussi bonnes à 0,08 % | À 0,18 % | Médiane à 0,08 % |
|---|---:|---:|---:|
| Dans le même secteur et le même trimestre civil | 1 / 200 | 0 / 200 | 14 877,55 $ |
| Entre achats du même titre, toutes dates confondues | 0 / 200 | 0 / 200 | 14 726,24 $ |

Le deuxième contrôle a été ajouté après les premiers résultats. Il conserve la répartition des tailles de chaque titre et change les dates auxquelles les réductions s’appliquent. Au total, 80 des 97 propositions réduites peuvent changer de taille dans ce contrôle, contre 86 dans le premier. Ces permutations utilisent les groupes de toute la période après coup. Elles montrent que le placement des réductions dans l’historique a compté, sans établir la rentabilité future. [Permutations](permutations.csv)

## 5. Conclusion statistique et suite

À 0,08 %, le rendement journalier moyen progresse de 0,94 point de base. L’intervalle descriptif à 95 % par blocs de 20 séances va de −0,06 à +1,97 point de base. À 0,18 %, l’écart moyen est de +1,40 point de base et l’intervalle va de +0,25 à +2,65. Ces intervalles ne corrigent pas la sélection parmi les variantes d’E26. Avec la correction de Holm conservée d’E26, les deux probabilités ajustées sont de 1,000 et 0,447. [Intervalles par blocs](intervals.csv) · [Correction E26](e26_holm.csv)

Les critères de robustesse pour proposer un suivi prospectif sont remplis. **La prochaine étape utile est de figer ces paramètres et de comparer les décisions futures à B29 sur des dates inédites**, en enregistrant les données disponibles avant chaque achat, les tailles proposées et les résultats des deux comptes simulés. Le test présent ne garantit pas la disponibilité quotidienne des comptes SEC ni la qualité de leurs versions historiques. Aucune modification du batch ou des ordres n’a été effectuée.

## Reproduction hors ligne

Les archives détaillées sont conservées dans `artifacts/research/us_e27_robustesse/20261226-v1`. Les sources et le protocole sont vérifiés avant le calcul. [Empreintes et critères](manifest.json)

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e27_robustesse
.\.venv\Scripts\python.exe -m scripts.research.us_e27_timing
.\.venv\Scripts\python.exe -m scripts.research.us_e27_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e27_robustesse.py
~~~
