# E51 — Ancien modèle US et E49 sur les mêmes séances

**Sur 114 séances, le portefeuille E49 gagne 5 434 USD de plus que l’ancien.** Il achète davantage de grands gagnants alors que son taux de réussite baisse. Le gain varie fortement avec les titres et les mois. Aucun changement de configuration n’a été effectué dans E51.

![Ancien et nouveau modèles, capital quotidien](courbes.png)

## Ce que le réentraînement a changé

Le compte démarre à 100 000 USD le 5 janvier 2026 et s’arrête le 17 juin. Chaque version conserve son univers, son Oracle, son classement par espérance de gain et ses poids P2. Le reste est commun aux deux simulations, y compris les cinq places, P4, la protection mixte, les titres entiers et la sortie au plus tard à la onzième ouverture. Les frais sont appliqués à chaque achat et à chaque vente.

| Mesure à 0,08 % par côté | Ancien modèle | E49 actif |
|---|---:|---:|
| Titres dans l’univers | 1 790 | 1 788 |
| Capital final | 110 126,67 USD | **115 560,43 USD** |
| Rendement | +10,13 % | **+15,56 %** |
| Repli maximal intrajournalier | −14,18 % | −14,22 % |
| Achats | 102 | 103 |
| Positions gagnantes parmi les clôturées | 35 / 97 (36,08 %) | 32 / 98 (32,65 %) |
| Gains nets de 15 % ou plus parmi les clôturées | 9 | 13 |
| Capital final avec frais portés à 0,18 % | 106 643,68 USD | **112 003,99 USD** |

Les cinq positions ouvertes de chaque portefeuille sont valorisées dans le capital final. Les deux moteurs partagent 34 entrées à la même date sur le même titre. E49 perd cinq grands gagnants de l’ancien portefeuille, en conserve quatre et en ajoute neuf. Les achats de TER le 19 mai et de WDC le 2 avril apportent respectivement 4 757 et 4 410 USD nets à E49. Les changements de calendrier d’achat modifient ensuite les places disponibles et les protections du compte.

## Les scores LONG ont-ils progressé ?

**Les fichiers des 1 719 modèles LONG 2026 communs sont identiques octet par octet.** Le recalcul indépendant confirme les 47 594 scores communs contrôlés à 0,0000000001 près sur les titres passés au moins une fois dans une des présélections. Les deux entraînements utilisent des années déjà terminées pour prédire 2026. Pour 2027, seuls 108 fichiers sur 1 621 communs ont la même empreinte. Les résultats de ce replay ne mesurent donc pas la qualité des nouveaux modèles LONG 2027.

- Les deux Oracle partagent en moyenne 174 des 179 titres présélectionnés par jour. Les listes LONG finales diffèrent sur 63 des 114 séances. Elles ont 1 043 couples date-titre en commun sur 1 116 anciens et 1 117 nouveaux. SATS figurait dix fois dans l’ancienne sélection et EXPI aucune fois. Le compte B29 précédent n’a acheté aucun des deux pendant cette simulation.
- Sur les signaux LONG dont toute la fenêtre est observable, 372 sur 1 016 sont gagnants avec l’ancien modèle (36,61 %) et 373 sur 1 017 avec E49 (36,68 %). Les deux sélections comptent 142 résultats d’au moins +15 %. Ce calcul théorique évalue chaque titre à taille égale avec stop et frais selon les règles de labellisation. Le portefeuille privilégie certains titres et peut manquer de place.
- Entre la clôture du signal et celles de 5, 20 et 60 séances plus tôt, le score LONG des titres retenus a augmenté en moyenne de 3,33, 7,53 et 9,77 points avec l’ancien modèle contre 3,35, 7,42 et 9,54 points avec E49. Seules les séries complètes de 2026 entrent dans chaque moyenne. Les populations ne sont donc pas identiques entre horizons.

## Stabilité du résultat

Fin mars, l’ancien compte a 103 079 USD et E49 seulement 97 649 USD. Fin avril, E49 a encore 3 373 USD de retard. En mai, E49 gagne 11,82 % contre 3,28 % pour l’ancien. L’avance finale vient principalement de ce mois.

Les 77 replays d’exclusion individuelle relancent les deux pilotes en retirant le même titre avant T3. E49 reste devant dans 50 cas. Sans AU, E49 finit derrière de 31 012 USD. Sans EYE, il termine devant de 14 710 USD. Ce test inclut les réaffectations du capital et les changements de places. Les 77 cas partagent les mêmes séances et ne constituent pas 77 validations indépendantes.

## Expérience complémentaire sur la même sélection E49

L’espérance de gain (EV) sert à classer les candidats. P2 intervient dans l’ordre des achats et leur montant. Pour comprendre leur rôle, les quatre associations suivantes utilisent **exactement les mêmes 1 117 candidats E49**, puis chaque pilote évolue indépendamment. Le modèle P2 antérieur provient du fichier externe associé au lot précédent. Les résultats ont été vérifiés aux deux tarifs.

| Espérance | P2 | Capital à 0,08 % | Repli maximal à 0,08 % | Capital à 0,18 % |
|---|---|---:|---:|---:|
| Ancienne | Ancien | **131 780 USD** | −12,88 % | **126 800 USD** |
| Nouvelle | Ancien | 118 682 USD | **−11,33 %** | 113 829 USD |
| Ancienne | Nouveau | 104 182 USD | −16,12 % | 102 156 USD |
| Nouvelle | Nouveau, E49 actif | 115 560 USD | −14,22 % | 112 004 USD |

Avec l’ancien P2, conserver l’ancienne espérance améliore le capital final. Avec le nouveau P2, c’est l’inverse. L’effet des deux composants dépend donc de leur association. Parmi les 77 tests d’exclusion, le nouvel Oracle avec les deux anciens composants reste devant E49 dans 69 cas et devant l’ancien modèle complet dans 70 cas. Cette association gagne 17,53 % en mai. Le résultat est exploratoire et reste à tester sur une période indépendante avant toute décision de déploiement.

## Contrôles et limites

L’ancien lot `model-factory-20261213163023-2320eb` ne disposait en base que de cinq journées de prédictions en décembre. Les signaux de janvier à juin ont été reconstruits localement avec les poids dont la date de disponibilité précédait chaque séance. Le contrôle utilise les mêmes données brutes pour recalculer les rangs de chaque univers et reproduit les 203 604 scores Oracle de `model-factory-20261227104347-f84316`. Les 101 310 lignes de cours journaliers communes et les 2 361 séries intrajournalières communes de la simulation concordent.

Le compte précédent recourt aux cours journaliers pour 47 observations titre-séance sur 614, E49 pour 61 sur 611. Respectivement 80 et 82 autres observations sont partielles. Les pertes intrajournalières peuvent être sous-estimées. La période reste courte et l’univers a été fixé rétrospectivement. Le changement de composition et les différents entraînements interviennent ensemble. Aucune prédiction n’a été ajoutée à la base pour E51.

[Protocole](protocole.md) · [Comptes](accounts.csv) · [Courbes](equity.csv) · [Mois](monthly.csv) · [Sélections](daily.csv) · [Trajectoires et résultats LONG](signals.csv) · [Achats](purchases.csv) · [Versions](versions.csv) · [Couverture](coverage.csv) · [Exclusions](omissions.csv) · [Contrôles](checks.json) · [Empreintes](manifest.json)

[Croisement EV et P2](cross.csv) · [Capital quotidien](cross_equity.csv) · [Rendements mensuels](cross_monthly.csv) · [Exclusions individuelles](cross_omissions.csv)

Après [E50](../us_e50_combinaison_20261227/README.md), lancer les modules `scripts.research.us_e51_inputs`, `scripts.research.us_e51_replay`, `scripts.research.us_e51_sensitivity`, puis `scripts.research.us_e50_review --both`. Les fichiers de modèles et de simulation locaux sont nécessaires. Les contrôles portent sur les résultats enregistrés dans `tests/test_us_e50_e51.py`.
