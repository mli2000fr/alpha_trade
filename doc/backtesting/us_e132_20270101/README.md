# E132 — D’où vient la baisse du nouveau lot US ?

**Décision du 1er janvier 2027 — conserver le modèle actif f84316.** L’essai A dépasse le modèle actif sur 23 comptes sur 32, mais cet avantage dépend essentiellement du modèle de NVDA en fin d’année. Sur B29, le nouveau calcul P2 explique une grande partie de la dégradation observée dans E131.

[Courbes interactives des 32 portefeuilles](comparaison.html) · [Synthèse des scénarios](synthese.csv) · [Résultats détaillés](portefeuilles.csv) · [Protocole avant résultats](protocole.md)

## Quatre essais avec 5 000 USD au départ

Un portefeuille est « amélioré » quand il termine au-dessus de son équivalent avec le lot actif. Un compte peut ainsi perdre moins et rester en perte. L’écart médian est calculé sur les différences de rendement de chaque paire. Le repli est la plus forte perte depuis un sommet de la valeur du compte en clôture.

| Essai | Solde B29 | Rendement B29 | Repli B29 | Comptes améliorés | En gain | Écart médian |
|---|---:|---:|---:|---:|---:|---:|
| Actif f84316 | 4 830,00 $ | −3,40 % | −16,65 % | — | 11 | — |
| A · Ancien Oracle et nouveau modèle par titre | 4 963,12 $ | −0,74 % | −16,65 % | 23 | 15 | +1,13 pt |
| B · Nouvel Oracle et ancien modèle par titre | 4 851,20 $ | −2,98 % | −22,23 % | 11 | 11 | −2,46 pts |
| C · Nouveau lot à 179 places | 4 392,07 $ | −12,16 % | −31,58 % | 4 | 6 | −8,42 pts |
| D · Consensus strict | 4 633,70 $ | −7,33 % | −25,73 % | 7 | 10 | −4,04 pts |
| E131 · Nouveau lot à 163 places | 4 259,24 $ | −14,82 % | −33,31 % | 3 | 1 | −13,10 pts |

Oracle classe les titres par probabilité de grand mouvement, quelle que soit sa direction. Le modèle par titre estime ensuite la probabilité d’un mouvement favorable à un achat. Pour A et B, les modèles de pondération restent ceux du lot actif. C garde les pondérations du nouveau lot. D compare les listes de la référence et d’E131 natif à chaque clôture et garde les titres communs à chaque branche de décision. Les sorties suivent les règles ordinaires du portefeuille.

## A — Un résultat concentré sur NVDA

Les deux listes de base ont chacune 2 301 choix date-titre, dont 2 284 communs. Les [17 substitutions](changements_A.csv) comprennent PAAS à la place d’ATRO le 22 mai et seize entrées de NVDA entre le 23 novembre et le 15 décembre. Il s’agit de sélections avant allocation. Les 16 sélections de NVDA conduisent à trois achats de NVDA dans B29.

Un contrôle après observation conserve l’ancien modèle de NVDA dans A en laissant le titre disponible. Les 31 autres portefeuilles et B29 sont rejoués, avec recalcul des classements et des trajectoires. **25 comptes retrouvent le solde de la référence au centime, un seul la dépasse et six finissent plus bas.** B29 revient à 4 830,00 USD. E74-B5, qui passe de 6 587,01 à 6 902,64 USD avec A, retombe à 6 382,34 USD dans ce contrôle.

Les trois opérations sur NVDA dégagent ensemble 8,91 USD dans B29. L’écart total de 133,13 USD vient aussi des autres achats modifiés ou évités, dont GTM (+76,39 USD d’écart) et STLA (+41,73 USD). Le résultat d’un choix se propage aux achats suivants par les liquidités et les places disponibles. [Contributions par titre](contributions.csv)

## B, C et D — Effets du classement et du consensus

B modifie les choix de base lors de 108 des 240 dates. B29 gagne 21,21 USD par rapport à la référence, avec un repli plus profond de 5,58 points. Le résultat médian recule. C récupère 132,83 USD sur B29 par rapport à E131 natif. L’élargissement à 179 places ne suffit donc pas à retrouver la référence. D conserve 2 051 choix communs sur les 2 301 de la référence. Malgré cette sélection plus restrictive, B29 ouvre 191 positions contre 190 et le repli se dégrade. Les portefeuilles disposent à nouveau de liquidités à des dates différentes. [Comparaison des listes](selections.csv)

## Pourquoi le nouveau lot perd sur B29

Le témoin T conserve les nouveaux modèles Oracle et LONG, les 179 places et les pondérations du lot actif. T et C ont rigoureusement les mêmes 2 297 sélections LONG de base. Deux contrôles complémentaires, décidés après les premiers résultats, font varier une seule composante de la pondération à partir de T.

| Pondération à sélections identiques | Solde B29 | Écart avec T | Repli B29 |
|---|---:|---:|---:|
| T · Ancienne espérance et ancien P2 | 5 060,73 $ | — | −21,02 % |
| Nouvelle espérance seule | 5 255,21 $ | +194,49 $ | −25,21 % |
| Nouveau P2 seul | 4 313,92 $ | −746,80 $ | −30,35 % |
| C · Nouvelle espérance et nouveau P2 | 4 392,07 $ | −668,66 $ | −31,58 % |

L’espérance estime le rendement potentiel pour prioriser les titres. P2 combine trois scores de sortie précoce, de gain et de mouvement favorable important. Il intervient dans la priorité et la taille des achats. Sur B29, le nouveau P2 seul pénalise aussi les essais journalier (−751,04 USD) et à 15 000 USD (−2 335,60 USD) par rapport à T. L’effet combiné des deux changements dépend de la trajectoire et comprend une interaction de −116,34 USD dans le scénario principal.

En partant du modèle actif, les deux nouveaux modèles de sélection à pondérations inchangées ajoutent ensemble 230,73 USD. Le changement de pondération retranche ensuite 668,66 USD et le passage de 179 à 163 places retranche 132,83 USD supplémentaires. On retrouve l’écart de −570,76 USD d’E131. Cette décomposition suit cet ordre précis. [Détail des effets par compte](effets.csv)

Le contrôle avec la nouvelle espérance seule est intéressant pour B29, qui gagne 5,10 % sur l’année. Son repli atteint cependant 25,21 % et son écart médian sur les 32 comptes devient négatif à 15 000 USD. Ce résultat après examen ne justifie pas une activation.

## Robustesse et limites

| Essai | Comptes améliorés à 5 000 $ | Journalier seul | À 15 000 $ |
|---|---:|---:|---:|
| A | 23 | 25 | 24 |
| B | 11 | 12 | 13 |
| C | 4 | 5 | 6 |
| D | 7 | 7 | 10 |

Les 32 comptes partagent des signaux, et E28-B29 reproduit B29 P2-P4 mixte. Les trois scénarios reposent sur 2026. La sélection des 1 626 titres a été effectuée après cette période et crée un biais de survivance. Pour A, le rééchantillonnage de 5 000 séries de blocs appariés de vingt séances donne un intervalle de −1,07 à +11,16 points pour l’écart B29. L’intervalle couvre zéro. La répétition des recherches sur les mêmes données limite encore l’interprétation. Les poids individuels de 2027 ne sont pas testés ici.

Les règles et limites de données sont celles de la [méthode E131](../us_e131_20270101/methode.md). Les simulations commencent le 2 janvier sans position. Les 251 séances servent à la valorisation. Les 240 dates de signaux s’arrêtent le 15 décembre pour dénouer les positions jusqu’au 31 décembre. Les frais simulés sont de 0,08 % par côté. Le cours journalier sert lorsque l’intrajournalier manque ou présente une échelle incompatible. Le solde final de chacun des 960 parcours, références et contrôles compris, est rapproché du journal d’ordres à moins d’un centime.

**Suite proposée pour E133.** Examiner la calibration des trois scores P2 et comparer leurs changements de priorité et de taille sur des périodes distinctes. Conserver les paramètres actuels pendant cette étude. L’expérience E132 n’a entraîné aucun modèle supplémentaire, modifié aucune configuration de trading ni publié d’ordre ou de prédiction.

## Reproduction locale

Les archives de recherche E131 et les deux lots complets sont nécessaires. Les scripts écrivent dans `artifacts/research/us_e132` et dans le dossier du rapport. Les rendements et les replis des CSV sont exprimés en fractions. Les écarts en points sont déjà multipliés par cent.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m scripts.research.us_e132_replay A B C D T
if ($LASTEXITCODE) { throw "Échec du rejeu" }
& $python -m scripts.research.us_e132_checks NVDA EV P2
if ($LASTEXITCODE) { throw "Échec des contrôles" }
& $python -m scripts.research.us_e132_report
```
