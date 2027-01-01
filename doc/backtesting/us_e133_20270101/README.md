# E133 — Pourquoi les deux modèles divergent sur B29

1er janvier 2027 · [Courbes interactives des variantes P2](comparaison.html) · [Courbes des deux lots complets](../us_e131_20270101/comparaison.html) · [Protocole initial](protocole.md)

**À partir de 5 000 $ en 2026, B29 finit à 4 830,00 $ avec le lot actif et à 4 259,24 $ avec le candidat.** L’écart atteint −570,76 $ ou −11,42 points. Les deux perdent de l’argent. Sur les 32 comptes simulés, 29 terminent plus bas avec le candidat. Les contrôles reproduisent les scores P2. Le mécanisme observé est une forte sensibilité du portefeuille à l’ordre des achats. Une variation modeste des scores peut changer le titre qui obtient la dernière place, puis les liquidités disponibles et les opérations suivantes.

**Décision de recherche.** Conserver `model-factory-20261227104347-f84316` en exploitation. Aucun changement de configuration, de modèle publié, d’ordre ou de validation E110. Les tests ne permettent ni d’isoler une erreur logicielle unique ni de prévoir lequel des deux lots sera meilleur en 2027.

## Du lot actif au candidat complet

Une comparaison dans un seul ordre peut attribuer au dernier composant un effet qui dépend des autres. Après l’expérience P2 prévue dans le protocole, nous avons donc croisé quatre changements dans les [16 configurations possibles](lots_16.csv). Pour chaque composant, nous mesurons chaque fois la différence avant et après son remplacement, puis prenons la moyenne sur les 24 ordres de remplacement possibles (méthode de Shapley). On répartit ainsi aussi les effets combinés. Les lettres présentes indiquent les composants du candidat `model-factory-20270101153028-5a75ad`. Les autres restent ceux du lot actif.

| Changement | B29 à 5 000 $ | Journalier seul à 5 000 $ | B29 à 15 000 $ |
|---|---:|---:|---:|
| M · Oracle et modèles LONG par titre ensemble | +43,47 $ | +48,75 $ | +352,21 $ |
| S · Présélection de 179 à 163 titres | −100,28 $ | −83,47 $ | −195,68 $ |
| V · Estimation du rendement attendu utilisée pour pondérer les achats | −368,67 $ | −373,37 $ | −971,37 $ |
| P · Priorité et montant selon les trois scores P2 | −145,28 $ | −159,57 $ | −288,08 $ |
| **Écart total** | **−570,76 $** | **−567,67 $** | **−1 102,92 $** |

Les montants sont calculés avant arrondi. V a la contribution moyenne la plus défavorable sur B29 dans les trois scénarios et une contribution négative pour 27 comptes sur 32 dans le scénario principal. **Revenir uniquement à l’ancienne estimation du rendement dans le candidat complet ferait pourtant baisser B29 de 149,45 $**, de 4 259,24 $ à 4 109,79 $. La contribution moyenne ne prédit donc pas l’effet d’un retour en arrière précis. M regroupe plusieurs changements dont les effets peuvent se compenser. Cette décomposition ne sépare pas les corrections de données, l’univers d’apprentissage et les paramètres appris à l’intérieur de chaque composant.

[Contributions par compte](attribution_lots.csv) · [Effets d’un seul changement dans chaque contexte](effets_conditionnels.csv) · [Expérience E132](../us_e132_20270101/README.md)

## Ce que mesurait la perte de 746,80 $ d’E132

Ici, l’Oracle et les modèles individuels sont ceux du candidat dans toutes les lignes. Les titres proposés, leurs prix et l’estimation du rendement sont identiques **au sein de chaque ligne**. Les 179 et 163 places désignent la présélection Oracle avant le filtre LONG. Le portefeuille ne détient pas autant de titres.

| Présélection | Rendement attendu | Ancien P2 | Nouveau P2 | Écart B29 | Comptes mieux / moins bien / stables |
|---|---|---:|---:|---:|---:|
| 179 | actif | 5 060,73 $ | 4 313,92 $ | −746,80 $ | 7 / 18 / 7 |
| 179 | nouveau | 5 255,21 $ | 4 392,07 $ | −863,14 $ | 3 / 22 / 7 |
| 163 | actif | 4 156,48 $ | 4 109,79 $ | −46,68 $ | 14 / 11 / 7 |
| 163 | nouveau | 3 541,88 $ | 4 259,24 $ | +717,36 $ | 16 / 9 / 7 |

La première ligne compare les témoins T et P2 d’E132. La dernière évalue le remplacement de P2 dans le contexte du candidat. Les 717,36 $ sont une **réduction de perte**. Le nouveau P2 n’a donc pas un effet défavorable systématique. Les deux lignes extrêmes gardent leur signe avec les seuls cours journaliers (−751,04 $ et +711,43 $) et avec 15 000 $ (−2 335,60 $ et +2 443,14 $).

[Quatre contextes B29](contextes_b29.csv) · [Tous les comptes](contextes.csv)

## Quels achats changent et quand

Les trois probabilités sont converties en rangs au sein de chaque liste du jour. Sur les 2 297 propositions LONG à 179 places, le rang combiné P2 change 1 621 fois, dont 176 fois d’au moins trois places. Le 5 janvier, sur la même liste de neuf titres du 2 janvier, l’ancien P2 retient BVN pour le cinquième achat et le nouveau retient ALNT. Ces positions rapportent respectivement 163,69 $ et 51,34 $. C’est le premier exemple de divergence. Les mouvements ultérieurs ne sont pas indépendants de ce choix.

| Changement apporté à l’ancien P2 | 179, rendement actif | 163, rendement nouveau |
|---|---:|---:|
| Priorité seulement | −756,23 $ | +691,96 $ |
| Montant seulement | −31,35 $ | +99,66 $ |
| Interaction des deux | +40,77 $ | −74,26 $ |
| **Les deux ensemble** | **−746,80 $** | **+717,36 $** |

On conserve le capital propre à chaque simulation. L’interaction mesure ce qui reste après soustraction des deux effets isolés. Sans P2, en revenant aux priorités et tailles P1-A avec la réduction P4, B29 finit à 3 789,57 $ et 3 685,50 $ respectivement. E53 conserve son calcul historique.

| Écart cumulé nouveau P2 moins ancien P2 | Fin mars | Fin juin | Fin septembre | Fin décembre |
|---|---:|---:|---:|---:|
| 179, rendement actif | +24,06 $ | −678,51 $ | −1 063,04 $ | −746,80 $ |
| 163, rendement nouveau | +149,19 $ | +541,59 $ | +456,44 $ | +717,36 $ |

La divergence à 179 places apparaît surtout au deuxième trimestre. L’ancien P2 gagne alors 713,02 $ contre 10,45 $ pour le nouveau. Au troisième trimestre les deux reculent et l’écart s’accentue. Le dernier trimestre en résorbe une partie.

[Journal B29](ordres_b29.csv) · [Soldes à 179 places](b29_179.csv) · [Soldes à 163 places](b29_163.csv) · [Résultats par titre à 179](contributions_179.csv) · [À 163](contributions_163.csv)

## Les trois scores de P2

Pour chaque contexte, les huit mélanges de scores anciens et nouveaux permettent de répartir l’écart sur les six ordres de remplacement possibles. Ce calcul détaille uniquement l’effet P2 dans les deux contextes indiqués. Il ne faut pas l’ajouter aux contributions des lots complets.

| Score remplacé | Événement visé | Contribution à 179 | Contribution à 163 |
|---|---|---:|---:|
| E · Early | Stop pendant les deux premières séances | −101,65 $ | +338,13 $ |
| W · Win | Résultat net positif | −34,28 $ | +230,18 $ |
| T · Tail | Gain net supérieur à 20 % | −610,87 $ | +149,06 $ |

Tail domine la perte du premier contexte. Remplacé seul, il retranche 181,05 $. Remplacé après Early et Win, il retranche 1 064,86 $. Garder l’ancien Tail avec les deux autres nouveaux scores (EW) donne 5 378,79 $ à 179 places et 4 469,56 $ à 163. À 15 000 $ et 163 places, EW finit derrière le nouveau P2 complet. Choisir EW après avoir observé 2026 exposerait à un surajustement.

[Synthèse](synthese.csv) · [Décomposition](decomposition.csv) · [Les 2 112 parcours par compte et scénario](portefeuilles.csv)

### Capacité à classer les candidats le même jour

Sur les 2 297 propositions du contexte à 179 places, 2 198 ont un résultat exploitable à dix séances. Les 97 fenêtres d’octobre écartées traversent le changement de source EODHD vers Alpaca SIP. Deux autres fenêtres sur GNRC en juin contiennent un volume non positif. Les 99 propositions restent dans les simulations. Les résultats utilisent un stop de 5 %, les frais par côté de 0,08 % et une sortie à l’ouverture suivante après dix séances si le stop n’a pas été touché.

| Événement | Fréquence réelle | Prévision moyenne du candidat | AUC du jour active → nouvelle |
|---|---:|---:|---:|
| Early | 30,30 % | 24,42 % | 0,549 → 0,551 |
| Win | 30,57 % | 33,01 % | 0,513 → 0,536 |
| Tail | 6,10 % | 4,43 % | 0,487 → 0,483 |

L’AUC du jour estime si le score classe plus haut un titre où l’événement arrive qu’un titre où il n’arrive pas. Une valeur de 0,50 correspond au hasard. Chaque séance où les deux cas existent a le même poids. Pour Tail, les valeurs trimestrielles du candidat sont 0,582, 0,518, 0,239 et 0,467. Seulement 20 cas positifs au troisième trimestre et 14 au quatrième limitent la précision. Aucune probabilité n’a été recalibrée.

[Qualité annuelle et trimestrielle](qualite.csv) · [Scores, rangs et résultats par proposition](decisions.csv)

## Contrôles et limites

- Les [six apprentissages P2](apprentissage.csv) refaits en mémoire reproduisent les scores de contrôle à moins de 10⁻¹⁰. Les prédictions archivées de 2026 et le classement du service ont été vérifiés. Les deux apprentissages s’arrêtent au 16 juin 2025 pour les poids utilisés ici, avec contrôle du 17 juin au 31 décembre 2025.
- L’ancien P2 apprend sur 130 062 exemples contre 118 433 pour le nouveau. Sur [115 269 couples titre et date communs](exemples.csv), le rang Oracle diffère 108 656 fois. Une seule cible Early, sept Win et aucune Tail changent. Les populations et leur classement ont changé bien davantage que les résultats binaires communs.
- Les 251 valorisations et journaux des trois témoins reproduisent E132 et E131 dans les trois scénarios. Les 2 112 parcours P2 couvrent 32 comptes, deux contextes, onze variantes et trois scénarios. Écart maximal de rapprochement avec les opérations inférieur à 0,001 $. Les 16 configurations réutilisent certains de ces parcours.
- La [méthode E131](../us_e131_20270101/methode.md) s’applique. Départ sans position le 2 janvier 2026, 240 séances de signal jusqu’au 15 décembre et dénouement au 31 décembre. L’intrajournalier est partiel. L’univers de 1 626 titres a été déterminé a posteriori. Les comptes ont des signaux en commun et E28-B29 reproduit B29. La période a déjà servi à d’autres recherches.
- Sur 5 000 rééchantillonnages appariés par blocs circulaires de 20 séances, les [intervalles centraux à 95 %](incertitude.csv) de l’écart de rendement dû au changement de P2 vont de −48,81 à +16,63 points à 179 places et de −2,81 à +38,63 points à 163. Tous deux incluent zéro. Ils décrivent la sensibilité aux périodes retenues. Les poids destinés à 2027 restent à évaluer prospectivement.

**Suite proposée pour E134.** Tester la stabilité du rendement attendu V sur des fenêtres chronologiques distinctes. À sélection identique, mesurer le classement prévu et les rendements réalisés, puis séparer priorité et montant. Fixer la méthode avant les calculs, sans optimiser de seuil sur 2026. Vérifier si quelques titres ou quelques semaines concentrent l’écart.

## Reproduction locale

Les archives E131 et E132 et les deux lots complets sont nécessaires. Les scripts écrivent dans `artifacts/research/us_e133` et dans le dossier du rapport. Les rendements et replis des CSV sont en fractions, les écarts en points sont déjà multipliés par cent.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m scripts.research.us_e133_scores
if ($LASTEXITCODE) { throw "Échec du contrôle P2" }
& $python -m scripts.research.us_e133_scores matched
if ($LASTEXITCODE) { throw "Échec du témoin à 163 places" }
& $python -m scripts.research.us_e133_replay E W T old EW ET WT EWT priority size simple E163 W163 T163 EWT163 EW163 ET163 WT163 simple163 oldEV_old163 oldEV_new163 priority163 size163
if ($LASTEXITCODE) { throw "Échec des simulations P2" }
& $python -m scripts.research.us_e133_report
if ($LASTEXITCODE) { throw "Échec du rapport P2" }
& $python -m scripts.research.us_e133_context V SV P SP VP SVP report
```
