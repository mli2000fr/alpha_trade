# E125 · Le filtre Per Symbol explique-t-il le décrochage de début 2025 ?

**Le décrochage est visible avant le filtre LONG.** En février 2025, sur 506 paires de titres Oracle comparables, 66 titres retenus et 64 écartés terminent en gain. La faiblesse est commune à SPY et à l’univers élargi, et plus prononcée dans la liste Oracle que dans l’univers élargi. Le filtre ne protège guère les candidats pendant cet épisode. L’inverser n’aurait pas résolu le problème.

![Évolution du taux de réussite et rendement moyen en février](comparaison.png)

## A · Distinguer une exclusion d’un score absent

Du 4 janvier 2021 au 30 septembre 2026, les listes d’[E122](../us_e122_retours_20261231/README.md) contiennent 256 585 observations sur 1 442 séances. Le filtre LONG retient 19 028 titres-dates avec probabilité supérieure à 50 % et AUC historique disponible d’au moins 0,50. Il en écarte 162 012 avec score. Les 75 545 sans score restent à part. Il s’agit de l’admissibilité avant le choix final des titres et la gestion du budget.

Sur les 1 425 séances où les deux groupes ont des résultats, les admissibles enregistrent 34,01 % de gains contre 33,47 % pour les rejetés avec score. Leur rendement net moyen est de +0,099 % contre +0,261 %. Le premier groupe gagne légèrement plus souvent mais rapporte moins en moyenne. L’écart de rendement de −0,162 point a un intervalle descriptif à 95 % de −0,539 à +0,178 point.

Chaque date pèse autant, puis chaque titre au sein de sa date. Le rendement correspond à une entrée à l’ouverture J+1, un stop à −5 % avec exécution à l’ouverture si le cours ouvre plus bas, des frais de 0,08 % par côté et une sortie au plus tard à l’ouverture J+11. Les signaux se chevauchent. Ces chiffres ne se cumulent pas en performance de compte.

## B · Comparer des titres similaires le même jour

Le [protocole](protocole.md) rapproche les titres selon le rang Oracle, le rendement et la volatilité journalière sur 20 séances terminées à la décision. Le jumelage, sans réutilisation d’un rejeté le même jour, précède toute lecture des rendements futurs. Il couvre **18 681 paires sur 1 423 dates**, soit 98,18 % des signaux admissibles. Les rendements passés moyens passent de −1,59 % contre +0,38 % avant jumelage à −1,48 % contre −1,43 % après. Les rangs Oracle moyens passent à 96,79 contre 96,24. L’écart moyen absolu des rangs centiles est proche de six points sur chacun des trois axes. Deux rangs proches peuvent masquer des écarts de prix importants aux extrêmes. Le secteur et les annonces propres aux titres ne sont pas neutralisés.

| Horizon | Retenus | Rejetés appariés | Écart en points | Intervalle à 95 % |
|:--|--:|--:|--:|--:|
| Clôture J+1 | −0,148 % | −0,118 % | −0,030 | [−0,131 à +0,066] |
| Clôture J+3 | −0,058 % | −0,024 % | −0,033 | [−0,240 à +0,163] |
| Clôture J+5 | −0,003 % | +0,067 % | −0,070 | [−0,379 à +0,200] |
| Ouverture J+11 ou stop | +0,093 % | +0,288 % | −0,195 | [−0,675 à +0,220] |

Les 18 681 paires sont observables aux trois premières échéances. Seules les 18 635 paires avec deux résultats définitifs qualifiés entrent dans la dernière ligne. La part de gains à terme est de 33,95 % contre 33,74 %. Avec un nouvel appariement limité aux rejetés ayant une AUC d’au moins 0,50, l’écart de rendement reste incertain, −0,170 point [−0,637 à +0,241]. Les deux groupes gagnent alors environ 33,88 % du temps.

### Février 2025, mois du signal

| Horizon | Rendement des retenus | Rendement des rejetés | Gains parmi les retenus | Gains parmi les rejetés |
|:--|--:|--:|--:|--:|
| J+1 | −0,67 % | −0,65 % | 41,53 % | 38,18 % |
| J+3 | −1,55 % | −1,86 % | 31,34 % | 29,07 % |
| J+5 | −2,24 % | −2,26 % | 23,88 % | 25,22 % |
| J+11 ou stop | −3,45 % | −3,37 % | 13,42 % | 13,09 % |

Les taux de 13,42 % et de 13,09 % donnent le même poids aux 19 séances. En comptant directement les 506 paires, 66 contre 64 gains correspondent à 13,04 % et 12,65 %. [E123](../us_e123_probabilites_20261231/README.md) portait sur 514 candidats ce mois-là. Le contrôle par AUC retient 505 paires et donne −3,45 % contre −3,52 %. Le petit écart change de signe, la perte commune demeure.

### Sensibilité à la pondération

Le contrôle ajouté après l’analyse donne à chaque paire le même poids. Le rendement des retenus atteint alors +0,307 % contre +0,200 % pour les rejetés, soit +0,106 point [−0,237 à +0,423]. Les années où les titres admissibles sont rares comptent moins. En 2021, l’écart moyen par date est de −1,69 point, avec 973 paires sur 248 jours. En 2025, il est de +0,17 point avec 6 082 paires sur 250 jours. Aucune des deux pondérations ne donne un avantage stable. Le calcul principal à poids égal par date reste celui du protocole.

## C · Où se situe la dégradation ?

Rendements nets moyens des signaux du trimestre sur les dates communes. SPY suit les mêmes règles d’entrée, de stop et de sortie que les titres individuels. L’univers élargi contient les titres pour lesquels E123 dispose d’une prévision, y compris hors Oracle. La colonne Oracle inclut aussi les titres sans score LONG.

| Période | SPY | Univers élargi | Oracle | Oracle avec score | Retenus appariés | Rejetés appariés |
|:--|--:|--:|--:|--:|--:|--:|
| T3 2024 | −0,09 % | +0,70 % | +0,57 % | +0,60 % | +0,36 % | +0,98 % |
| T4 2024 | +0,28 % | −0,19 % | +0,18 % | −0,01 % | +0,42 % | +0,17 % |
| T1 2025 | −1,55 % | −1,19 % | −2,00 % | −2,18 % | −2,31 % | −2,42 % |
| T2 2025 | +2,13 % | +1,46 % | +2,34 % | +2,34 % | +2,53 % | +2,14 % |

En décembre 2024, SPY, l’univers élargi et Oracle passent tous en territoire négatif. En janvier 2025, SPY et l’univers repassent en positif, alors que la liste Oracle reste légèrement négative. En février, l’univers perd en moyenne 1,94 %, Oracle 3,14 % et les deux groupes appariés environ 3,4 %. En avril, les retenus appariés rebondissent de +4,04 % contre +2,04 % pour leurs témoins. Ces écarts suggèrent une exposition commune défavorable, particulièrement marquée dans la liste Oracle. Ils ne permettent pas d’en identifier la cause ni d’isoler le rôle du secteur, du risque ou des performances passées.

## D · Une alerte précoce aurait-elle aidé ?

Le soir J, l’alerte principale utilise les résultats marqués à trois séances des signaux émis au plus tard à J−3. Elle compare l’avantage de fréquence de gain des retenus sur les rejetés des 20 séances observables aux 106 précédentes. Une détérioration de dix points déclenche l’alerte. Un retard ramené à cinq points ou moins la lève. Les 25 séances avec moins de 30 paires récentes conservent ici une alerte en cours. Les calculs remontent avant le 20 juillet 2021 pour initialiser les états.

**Aucune alerte relative à 1, 3, 5 ou 11 séances entre octobre 2024 et avril 2025.** Lorsque les deux groupes baissent ensemble, la différence reste faible. Sur les mêmes paires, l’alerte absolue à trois séances se déclenche le 24 décembre, trois séances avant [E124](../us_e124_recalibrage_20261231/README.md), puis se lève le 15 janvier. Elle ne revient que le 3 mars, après le 26 février pour E124. Elle est levée le 24 mars et se redéclenche du 22 au 25 avril, en plein rebond.

| Alerte entraînant une demi-exposition | Épisodes | Paniers concernés | Rendement moyen sur les 1 279 paniers |
|:--|--:|--:|--:|
| Aucune | 0 | 0 | **+0,314 %** |
| Écart relatif J+1 | 6 | 123 | +0,269 % |
| Écart relatif J+3 | 7 | 137 | +0,273 % |
| Écart relatif J+5 | 9 | 141 | +0,270 % |
| Écart relatif J+11 | 12 | 184 | +0,201 % |
| Taux absolu J+3 | 20 | 161 | +0,225 % |
| E124, taux absolu J+11 | 19 | 328 | +0,283 % |

Les groupes appariés et les dix premiers titres du classement brut E124 sont des populations différentes. Sur les 149 séances en alerte J+3 relative, les retenus appariés accusent en moyenne un retard de 1,17 point sur les rejetés aux dates évaluables. Hors alerte, ils les devancent de 0,11 point. L’écart entre les deux situations reste incertain [−3,30 à +0,56 points]. Les 137 paniers complets en alerte restent gagnants en moyenne (+0,764 %). Réduire les achats de moitié coûte 0,041 point en moyenne sur toutes les dates [−0,169 à +0,070]. Le solde en cash rapporte zéro. Aucun changement de production ou de portefeuille n’est proposé.

## Vérification des cours et limites

La reconstruction indépendante à partir des matrices du rejeu diffère de plus de 0,000001 en rendement de 32 des 254 619 résultats Oracle qualifiés. Neuf diffèrent de plus d’un point sur DD, MLI et MLTX. Dans l’univers élargi, 54 résultats sur 2 262 822 dépassent un point d’écart. Ces populations se recouvrent.

En juin 2026, les barres archivées du modèle f84316 montrent des ruptures d’échelle. À l’ouverture du 3 juin, DD vaut 48,38 dans ces barres et 145,14 dans le rejeu, MLI 130,47 et 65,24. Les rendements à J+11 dépendent alors fortement de la source. Le calcul principal respecte les résultats d’E122. Le contrôle complémentaire avec les matrices pour toutes les sorties qualifiées ramène l’écart par paire à poids égal entre dates de −0,195 à −0,190 point. Le résultat de février 2025 reste identique à la précision affichée. Les prix de référence restent à vérifier avant toute correction. Ce contrôle ne reconstruit pas les scores d’origine.

Les intervalles sont descriptifs, par 5 000 tirages de blocs de 20 séances. La période a déjà servi à d’autres expériences. Les alertes J+1, J+5, J+11 et absolues sont des contrôles. Les résultats restent à vérifier sur des données nouvelles. Les historiques d’entraînement, modèles, listes, portefeuilles et E110 restent inchangés.

## Reproduction

Avec les archives E122 à E124 et les matrices du rejeu disponibles à la racine du dépôt, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e125_selection
.\.venv\Scripts\python.exe -m pytest -o addopts= -q tests/test_us_e125_selection.py
```

[Groupes](groupes.csv) · [Contexte](contexte.csv) · [Trajectoires](trajectoires.csv) · [Équilibre](equilibre.csv) · [Paires](paires.csv) · [Contrôle AUC](paires_auc.csv) · [Pondération](ponderation.csv) · [Détail quotidien](quotidien.csv) · [Suivi](suivi.csv) · [Épisodes](episodes.csv) · [Alertes](alertes.csv) · [Intervalles](intervalles.csv) · [Divergences](divergences.csv) · [Sensibilité](sensibilite.csv) · [Empreintes](manifest.json)

Les CSV expriment les proportions en fractions décimales. Dans les paires, a désigne le retenu, b le rejeté, r le rendement et g l’indicateur de gain. Dans le suivi, les colonnes d’alerte n’utilisent que les résultats déjà observables. Les colonnes de résultat des nouveaux achats servent exclusivement à l’évaluation ultérieure.
