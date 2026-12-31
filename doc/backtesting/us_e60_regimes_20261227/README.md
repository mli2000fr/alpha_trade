# E60 · Peut-on reconnaître une inversion du classement Per Symbol ?

**Bilan du 28 décembre 2026. Aucune activation.** Le classement progressif mérite un nouveau test sur le modèle E49. Il termine à 543 546 $ sur l’univers élargi, contre 377 805 $ pour le classement LONG habituel. Mais sur 52 débuts d’épisode évaluables, le détecteur ne repère que 22 épisodes suivis d’une inversion moyenne sur dix sélections. Réordonner la liste déjà filtrée par B29 dégrade le portefeuille historique.

![En haut, le régime observé et les rendements connus ultérieurement. En bas, quatre simulations quotidiennes](e60.png)

## Ce que l’on peut détecter à la clôture

Dans le groupe Oracle, on compare les rendements des dix meilleurs scores LONG à ceux des dix derniers parmi les titres ayant un score. Si les premiers rapportent moins, le classement est inversé sur cette observation. L’indicateur utilise les écarts déjà observés après une et trois séances et les rendements définitifs après onze séances. Les deux mesures rapides sont lissées sur cinq séances, la mesure définitive sur dix. Les rendements futurs du graphique servent exclusivement à vérifier le diagnostic après coup.

La règle exige deux écarts supérieurs à +0,50 point pour classer le régime comme normal. Elle exige deux écarts sous −0,50 point pendant trois clôtures consécutives pour déclarer une inversion. Les autres cas sont dégradés, avec retour au fonctionnement habituel si les données sont insuffisantes. [Protocole avant simulation](protocole.md)

| Mois de sélection | Normal | Dégradé | Inversé | Écart réalisé du mois |
|---|---:|---:|---:|---:|
| Novembre 2024 | 18 | 2 | 0 | +1,10 pt |
| Décembre 2024 | 4 | 14 | 3 | +1,05 pt |
| Janvier 2025 | 1 | 14 | 5 | −1,11 pt |
| Février 2025 | 1 | 14 | 4 | −0,21 pt |
| Mars 2025 | 9 | 10 | 2 | +1,41 pt |

Après le sommet du 27 novembre, le premier avertissement de dégradation tombe le **2 décembre**. Le 11 décembre, les trois mesures passent le seuil négatif. Pourtant, sur les dix sélections quotidiennes à partir de cette date, les dix premiers font en moyenne **1,04 point de mieux**. Le 27 janvier, la mesure à onze séances reste positive tandis que les deux signaux rapides déclenchent l’inversion. Cette fois l’écart futur est de **−1,15 point**. Le détecteur distingue une période instable sans identifier de façon fiable les moments où il faudrait inverser le classement.

### Test principal sur 1 190 séances

Chaque ligne utilise la moyenne des écarts de classement sur dix sélections, en commençant par celle de la date étudiée. Les dix observations doivent être complètes. Les régimes sont décidés avant ces résultats.

| Régime annoncé | Séances | Fenêtres évaluables | Écart futur négatif | Écart moyen futur |
|---|---:|---:|---:|---:|
| Normal | 330 | 307 | 177 sur 307 (57,7 %) | −0,42 pt |
| Dégradé | 654 | 630 | 337 sur 630 (53,5 %) | +0,01 pt |
| Inversé | 206 | 202 | 94 sur 202 (46,5 %) | +0,26 pt |

La différence entre régime inversé et normal atteint **+0,68 point**, avec un intervalle à 95 % allant de −0,40 à +1,76 point. On attendait une borne supérieure négative. L’intervalle est calculé avec 2 000 rééchantillonnages conjoints par blocs de 40 séances. Les fenêtres se chevauchent. Limiter le comptage aux débuts des épisodes inversés donne 22 sur 52, soit 42,3 %. Les 71,6 % exploratoires d’E59 concernaient une autre alerte, fondée sur une moyenne de confiance sous 40. [Détail par année](detection.csv) · [Chronologie](daily.csv)

## Changer la sélection parmi les candidats Oracle

On part des 179 candidats quotidiens d’Oracle. EXPI et SATS sont retirés des achats pour les raisons documentées dans [E48](../us_e48_identite_20261227/README.md). Chaque méthode garde le nombre de titres de la sélection historique ainsi corrigée, y compris les journées vides. Les quatre règles sont identiques lorsque le régime est normal.

- **Habituel** conserve les titres LONG du lot historique et les trie par score décroissant.
- **Progressif** accorde 50 % du poids au rang Oracle en régime dégradé et 75 % en régime inversé. Le rang Per Symbol reçoit le reste. Le classement porte sur les titres disposant d’un score LONG et d’une AUC d’au moins 0,50, sans seuil de probabilité.
- **Retour à Oracle** reprend directement les meilleurs rangs Oracle dans les deux régimes défavorables, même sans modèle LONG.
- **Inversion** achète les scores LONG les plus bas uniquement en régime inversé, avec le même seuil d’AUC. Il s’agit toujours d’achats.

Simulation du 3 janvier 2022 au 1er octobre 2026, 100 000 $ par compte, ouvertures à partir du 4 janvier. Les deux colonnes de capital appliquent les frais indiqués à chaque achat et vente. Les reculs et la baisse d’hiver correspondent à 0,08 %. La baisse d’hiver compare les clôtures du 27 novembre 2024 et du 8 avril 2025.

| Méthode | Capital à 0,08 % | Capital à 0,18 % | Recul maximal en clôture | Baisse d’hiver |
|---|---:|---:|---:|---:|
| Habituel | 377 805 $ | 256 538 $ | −38,92 % | −36,05 % |
| **Progressif** | **543 546 $** | **384 903 $** | **−33,25 %** | **−30,49 %** |
| Retour à Oracle | 97 024 $ | 55 435 $ | −53,01 % | −38,11 % |
| Inversion | 200 748 $ | 136 201 $ | −49,18 % | −40,55 % |
| Oracle permanent | 299 538 $ | 206 430 $ | −37,33 % | −33,35 % |
| Inversion permanente | 335 704 $ | 238 332 $ | −34,62 % | −21,40 % |

Les comptes utilisent les cours quotidiens, cinq positions au maximum, 20 % maximum par titre, des quantités entières, un stop à 5 %, une sortie après dix séances et les protections mixtes. Les montants sont calculés à l’ouverture. Aucun dividende n’est ajouté sur cet univers faute de couverture uniforme. Les positions encore ouvertes sont valorisées à la dernière clôture. Les écarts d’ouverture importants sont consignés dans [le contrôle des prix](jumps.csv). La division par dix du cours de NVDA le 10 juin 2024 s’accompagne de la multiplication des quantités par dix.

### Ce qui explique la prudence

La méthode progressive change 853 listes quotidiennes. Sur 964 achats, **516 portent sur un titre absent de la sélection LONG habituelle du jour**, dont 367 avec un score inférieur ou égal à 0,50. L’exposition moyenne est de 85,46 % contre 85,01 % pour le témoin. En revanche, sur les 1 116 dates où les deux listes ont des résultats complets, le panier progressif à poids égaux rapporte en moyenne 0,20 % contre 0,48 % pour la liste habituelle. Le gain du portefeuille dépend donc des positions réellement prises, de leur ordre, des places libres et des réinvestissements successifs. Le gain moyen des listes ne le confirme pas.

- La méthode progressive dépasse **27 sur 29** contrôles où le calendrier des régimes est décalé, pour un seuil prévu de 28. Les décalages circulaires sont des tests de sensibilité, sans valeur de stratégie exécutable.
- En repartant de liquidités chaque année à 0,08 %, elle devance la référence en 2023, 2024, 2025 et sur la fraction disponible de 2026. En 2022, elle termine à 122 263 $ contre 147 234 $.
- Dans le [complément exploratoire](complement.md), elle devance le témoin et les deux mélanges permanents sur 25 démarrages de janvier et février 2022. Ces dates partagent presque tout le même historique. Au premier départ, les poids Oracle permanents de 50 % et 75 % donnent 182 445 $ et 188 752 $.
- Retirer TSEM, CIEN et TEAM, les trois premiers contributeurs réalisés du compte progressif, ramène l’avantage à 511 604 $ contre 462 847 $. Ces suppressions décidées après observation changent aussi les achats ultérieurs. [Sensibilités](sensitivity.csv)

## Peut-on l’ajouter directement au pilote actuel ?

Le contrôle intrajournalier conserve uniquement les titres déjà sélectionnés par B29. Le pilote historique recalcule ses propositions, le risque et les tailles P2/P4 après reclassement. Pour le mélange progressif, il combine sa priorité interne avec le rang Oracle des titres restants. Les comptes suivent les mêmes exclusions qu’E59. La courbe témoin reproduit E59 aux deux tarifs.

| Dans la sélection existante | Capital à 0,08 % | Capital à 0,18 % | Recul maximal en séance à 0,08 % |
|---|---:|---:|---:|
| B29 historique | 385 096 $ | 292 170 $ | −23,34 % |
| Progressif | 367 354 $ | 280 538 $ | −30,72 % |
| Retour au rang Oracle | 321 050 $ | 241 006 $ | −29,37 % |
| Inversion | 293 056 $ | 229 913 $ | −28,78 % |

Les deux simulations ont des univers, des règles de priorité, des sources de prix et des calculs de recul différents. Les comparer chacune à son propre témoin. Le contrôle intrajournalier utilise parfois les prix quotidiens de substitution de l’archive. Ces simulations reposent sur l’ancien lot B29. Le modèle E49 déployé n’a pas été évalué par E60.

**Prochaine vérification proposée.** Sur les archives E49, isoler le bénéfice éventuel des nouveaux candidats avant le filtre LONG et celui du changement de priorité. Comparer à nombre de places, tailles et frais identiques, avec et sans le seuil de 0,50 et avec des poids fixes. Conserver une période nouvelle pour la validation.

## Reproduction

Depuis la racine du projet et avec les archives locales, exécuter via Python et `-m` les modules `scripts.research.us_e60_regimes`, `scripts.research.us_e60_replay`, `scripts.research.us_e60_intraday` puis `scripts.research.us_e60_review`. Les listes et transactions simulées détaillées se trouvent dans `artifacts/research/us_e60_regimes/20261227-v1`.

[Simulations quotidiennes](accounts.csv) · [Soldes](equity.csv) · [Paniers](baskets.csv) · [Achats](buys.csv) · [Contrôle B29](restricted.csv) · [Empreintes et critères](manifest.json)
