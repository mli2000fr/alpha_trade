# E34 — Validation de la règle simple d’E33

**Décision du 26 décembre 2026 — différer l’ajout d’un portefeuille virtuel E33.** Sur 100 000 $ investis en 2021, E33 simple termine 21 599 $ devant E26 au tarif habituel et réduit le recul maximal de 2,21 points. Les plafonds et la profondeur trimestrielle résistent aux variations testées. Mais rétablir les tailles E26 sur cinq titres très influents suffit à inverser le classement aux deux tarifs. Ce test de concentration est le seul critère du [protocole E34](protocole.md) qui échoue. Le suivi E28 continue sans modification.

![Écart de capital face à E26 dans les principaux scénarios](e34.png)

## Ce que l’on compare

E34 teste la variante « trajectoires seules » d’[E33](../us_e33_ventes_marges_20261226/README.md). La règle part des montants E26 à cinq indicateurs et ne change ni les titres sélectionnés par B29 ni les sorties. Elle intervient sur les hausses mesurées à la clôture sur au moins deux horizons parmi 5, 20 et 60 séances. Elle compare la croissance annuelle des ventes et l’évolution sur un an de la marge opérationnelle sur trois trimestres. Si un seul indicateur vient de reculer, elle plafonne l’achat à 75 % de B29. Si les deux reculent ou si au moins un recule deux fois de suite, le plafond passe à 50 %. Une taille E26 plus basse est toujours conservée.

Le portefeuille démarre en 2021. Après le parcours commun, les comptes valent 93 717 $ à 0,08 % de frais par côté ou 89 112 $ à 0,18 %. La comparaison couvre 1 190 séances du 4 janvier 2022 au 1er octobre 2026. Le recul maximal tient compte des variations en séance à partir de la clôture du 3 janvier 2022. Le moteur gère indépendamment les quantités, intérêts, dividendes et protections. Il utilise un repli quotidien lorsque les données intrajournalières sont incomplètes.

| Portefeuille | Capital à 0,08 % | Recul maximal | Capital à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| E26 cinq indicateurs | 444 389 $ | −22,29 % | 322 550 $ | −24,29 % |
| E31 plafond fixe | 441 094 $ | −20,38 % | 326 692 $ | −22,07 % |
| E32 progressif | 444 569 $ | −20,38 % | 331 987 $ | −22,04 % |
| **E33 simple** | **465 989 $** | **−20,08 %** | **346 232 $** | **−21,75 %** |

Les cinq trajectoires reproduisent chaque clôture de référence à 0,000001 $ près aux deux capitaux et aux deux tarifs. À 4 000 $ de départ, E33 simple termine à 17 982,71 $ contre 17 169,14 $ pour E26 au tarif habituel. Les écarts du rapport sont calculés avant arrondi. [Résultats de référence](references.csv)

## 1. La concentration fait échouer la validation

Pour les titres indiqués, la simulation conserve les achats et revient aux montants E26. Les titres sont classés d’après l’impact du retrait de leurs réductions dans E33 au tarif de 0,08 %. La liste est donc connue après observation des résultats. Elle sert à éprouver la fragilité de l’avantage et ne permet pas de choisir des titres pour l’avenir.

| Tailles E26 rétablies sur… | Propositions concernées | Capital à 0,08 % | Écart face à E26 | Capital à 0,18 % |
|---|---:|---:|---:|---:|
| Aucun titre | 0 | 465 989 $ | +21 599 $ | 346 232 $ |
| ARLO | 1 | 456 352 $ | +11 962 $ | 339 255 $ |
| ARLO, ATRO et ON | 8 | 443 170 $ | −1 220 $ | 329 009 $ |
| Les trois précédents, PBF et OUT | 16 | 432 756 $ | **−11 634 $** | 321 761 $ |
| Les dix plus influents | 28 | 416 412 $ | −27 977 $ | 309 477 $ |

Au tarif élevé, le retour aux montants E26 sur ces cinq titres donne un retard de 789 $. Au tarif habituel, le recul maximal dans ce scénario reste limité à 20,07 %. La concentration menace donc surtout l’avantage en capital. Les 16 ajustements concernés ont tous eu lieu dans un marché haussier calme.

**Contrôle complémentaire décidé après ce constat.** Si l’on tire cinq titres au hasard parmi les 63 modifiés, le capital médian atteint 462 666 $ à frais usuels. E33 reste devant dans 198 cas sur 200 et dans 200 cas sur 200 au tarif élevé. Ce contraste explique pourquoi un test sur un titre isolé ou sur des groupes aléatoires peut paraître solide même lorsque quelques décisions historiques pèsent beaucoup. [Méthode](diagnostic.md) et [tirages](five_random.csv)

## 2. Combien de trimestres faut-il regarder ?

La profondeur détermine combien de reculs consécutifs sont nécessaires pour qualifier une dégradation de persistante. À deux trimestres, seul un recul simultané des deux indicateurs déclenche le plafond fort. Toutes les variantes gardent l’admissibilité initiale à trois trimestres. Pour les extensions, les rapports consécutifs sont reliés par identifiants de dépôt et vérification des dates fiscales. Si la profondeur manque, on garde E26.

| Trimestres examinés | Hausses admissibles | Tailles modifiées | Capital à 0,08 % | Sur les mêmes 149 cas¹ | Capital à 0,18 %² |
|---|---:|---:|---:|---:|---:|
| 2 | 161 | 108 | 463 207 $ | 462 868 $ | 345 418 $ |
| **3** | **161** | **110** | **465 989 $** | **469 090 $** | **346 232 $** |
| 4 | 157 | 106 | 464 396 $ | 470 187 $ | 345 064 $ |
| 5 | 151 | 101 | 469 581 $ | 469 237 $ | 348 722 $ |
| 6 | 149 | 99 | 470 018 $ | 470 018 $ | 348 847 $ |

¹ À 0,08 %, avec ajustement uniquement sur les 149 propositions disposant de six trimestres. Les autres achats suivent E26.

² Avec tous les cas admissibles à la profondeur considérée.

À 0,08 %, passer de trois à six trimestres augmente le capital de 4 030 $ au total, dont 3 102 $ s’obtiennent déjà en limitant la règle à trois trimestres aux 149 dossiers complets. À population constante, l’écart tombe à **928 $**. Ces différences ne justifient pas de changer le réglage de trois trimestres. Les cinq profondeurs dépassent E26 sur la population commune aux deux tarifs. [Décisions par titre](decisions.csv)

## 3. Sensibilité aux plafonds

Les 25 couples de plafonds passent les deux critères de capital et de recul face à E26 aux deux tarifs. Le plafond fort varie de 40 % à 60 % et le plafond modéré de 65 % à 85 %. À 0,08 %, le capital final va de 451 478 $ à 478 284 $, avec une médiane de 465 989 $. À 0,18 %, il va de 336 190 $ à 356 230 $. Ces simulations partagent les mêmes propositions. Le meilleur couple observé ne doit pas être interprété comme un optimum futur. [Grille et autres simulations](sensitivity.csv)

## 4. Secteurs et conditions du marché

Quand on rétablit les montants E26 secteur par secteur, E33 reste devant E26 dans chaque essai. Au tarif habituel, le secteur le plus influent dépend du classement employé. La première classification donne les industries avec 449 921 $ restants. La dernière donne la technologie avec 454 319 $. Les données sectorielles datées commencent seulement en septembre 2026. Ces regroupements servent exclusivement au diagnostic rétrospectif.

Pour les conditions du marché, la simulation revient aux montants E26 sur les dates du groupe indiqué. Les autres dates conservent E33. Le marché est mesuré par le SPY à la clôture du signal. Le seuil de volatilité annualisée sur 20 séances est de 20 %.

| Régime où les ajustements sont désactivés | Ajustements | Capital restant à 0,08 % | Écart face à E26 |
|---|---:|---:|---:|
| SPY à sa moyenne de 200 séances ou au-dessus, volatilité faible | 93 | 445 430 $ | +1 040 $ |
| Même tendance, volatilité élevée | 2 | 466 231 $ | +21 841 $ |
| Sous la moyenne, volatilité faible | 4 | 460 376 $ | +15 987 $ |
| Sous la moyenne, volatilité élevée | 11 | 469 982 $ | +25 593 $ |

Sans les 93 ajustements en marché haussier calme, le recul maximal atteint 22,30 %, voisin des 22,29 % d’E26. L’essentiel de l’avantage disparaît. Il y a trop peu de cas dans les autres régimes pour en déduire une règle. En lecture complémentaire, rétablir E26 lorsque 40 à 60 % des titres dépassent leur moyenne à 20 séances donne 437 277 $ au tarif habituel. Les regroupements se recouvrent, leurs effets ne se cumulent pas.

Du 26 novembre 2024 au 8 avril 2025, la règle à trois trimestres perd 17,83 % contre 19,75 % pour E26. Selon la profondeur, la perte varie de 17,75 % à 17,97 %. Cette fenêtre est connue depuis les expériences précédentes.

## 5. Données financières absentes ou tardives

Sur les 285 propositions en hausse, **161 ont trois trimestres exploitables**, soit 56,5 %. Parmi les 124 autres, l’archive ne contient aucun dépôt antérieur pour 65, le dernier est trop ancien pour 2, le trimestre ne peut pas être isolé pour 49 et l’historique est trop court ou discontinu pour 8. Elles conservent E26. À 0,08 %, ces 124 achats clôturés comprennent 12 grands gains et un solde cumulé proche de zéro, +68 $ dans le compte E33. Sur les 161 cas documentés, la perte cumulée des achats clôturés passe de 20 325 $ chez E26 à 5 864 $ chez E33. Ces montants ne sont pas des contributions causales isolées, car les liquidités réinvesties modifient aussi les quantités. [Couverture et opérations](coverage.csv)

Pour chaque tirage, l’indisponibilité frappe les mêmes titres sur toutes leurs dates. Les pourcentages sont arrondis au nombre entier de titres le plus proche parmi les 257 proposés. Les rangs des autres sociétés restent figés.

| Données indisponibles pour E33 | Devant E26 à 0,08 % | Avance médiane | Devant E26 à 0,18 % |
|---|---:|---:|---:|
| 10 % des titres | 97 sur 100 | +18 901 $ | 100 sur 100 |
| 25 % des titres | 89 sur 100 | +16 461 $ | 98 sur 100 |
| 50 % des titres | 81 sur 100 | +9 560 $ | 90 sur 100 |

Pour 25 % de données manquantes, le pire tirage à frais usuels perd 16 073 $ face à E26. Si la panne touche en même temps E26 et E33, les deux comptes retrouvent B29 sur les titres affectés. À 25 %, E33 reste devant cette référence dégradée dans 89 cas sur 100 au tarif habituel. Une panne générale des deux règles redonne exactement la courbe B29.

Un rapport utilisable seulement à partir de sept jours après le dépôt ramène le capital à 453 333 $ et un délai de quinze jours à 447 888 $. Les dossiers trop récents conservent simplement E26. Limiter l’âge maximal à 90 jours donne 461 010 $. [Synthèse](availability.csv) et [tirages appariés](missing.csv)

## Décision et reproductibilité

Les deux tarifs satisfont sept des huit critères, y compris les deux classifications sectorielles. Le scénario des cinq titres les plus influents échoue aux deux tarifs. Les rééchantillonnages d’E33 n’établissaient déjà pas de supériorité statistique de la règle simple (probabilité ajustée de 0,353). E34 utilise le même historique. La priorité est de vérifier sur des dates inédites si les réductions restent utiles en dehors des cinq titres identifiés et du marché haussier calme. Aucune modification du batch, de l’IHM, des tâches Windows ni des comptes.

[Manifeste et décision](manifest.json) · [Synthèse des essais](summary.csv). Les courbes et empreintes des entrées sont dans `artifacts/research/us_e34_validation/20261226-v1`.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e34_validation
.\.venv\Scripts\python.exe -m scripts.research.us_e34_concentration
.\.venv\Scripts\python.exe -m scripts.research.us_e34_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e34_validation.py
~~~
