# E4 — Vitesse de rebond du détecteur LONG US

**Résultat du 22 décembre 2026.** Les titres plus volatils présentent une avance moyenne de 0,24 point sur les trois premières séances, puis un retard de 0,70 point entre la troisième et la dixième. L'avantage initial est incertain. L'historique d'actions en circulation ne permet pas de réaliser le croisement avec la rotation. Le volet volatilité est terminé, le volet rotation est en abstention pour couverture. Aucune règle de sortie E4 n'est validée.

## 1. Population et données disponibles

Le replay reprend les extraits figés et le détecteur indépendant de l'audit du 20 décembre, avec coupure à 13 h UTC, sur 53 dates d'entrée du 21 septembre au 3 décembre 2026. Le calcul du score v1 retrouve les 35 114 observations titre-date et les 50 dates de cet audit.

| Étape | Séances | Observations titre-date |
|---|---:|---:|
| Univers IV admissible du détecteur initial | 50 | 35 114 |
| Historique de 20 rendements quotidiens, secteur et IV disponibles | 40 | 27 328 |
| Repli à cinq séances plus marqué que celui du secteur | 40 | 13 642 |
| Rendement à dix séances qualifié | 40 | 13 609 |

Les archives journalières démarrent début septembre. Le premier historique complet de volatilité sur 20 rendements est disponible le 5 octobre. Les dix dates précédentes sont donc écartées. Trois autres dates avaient déjà une couverture IV insuffisante. Sur les 13 642 observations, 33 rendements futurs sont indisponibles après application des mêmes règles de qualité et de continuité que le détecteur.

La volatilité réalisée est l'écart-type des 20 rendements clôture à clôture précédant la dernière date de prix connue à la décision. Les 21 clôtures et les 20 volumes doivent être disponibles et positifs, et les ruptures connues sont exclues. Le secteur et l'IV sont ceux reconstruits par le détecteur à la date historique. La médiane de volatilité est calculée chaque jour sur l'univers commun avant le filtre du repli sectoriel.

### Actions en circulation et rotation

La base locale a été interrogée en transaction de lecture seule. La table de capitalisations historiques contient, pour la période utile jusqu'au 3 décembre, 20 781 instantanés SEC avec actions en circulation. Seulement 57 reposent sur une période de référence de moins de 200 jours à la date de l'observation. Les instantanés Finnhub ne contiennent pas le dénominateur recherché.

Les deux sources locales portant effectivement des actions en circulation ont été extraites.

- Faits SEC originaux récupérés avant le 4 décembre, datés de mars à décembre 2026. 9 401 lignes, dont 22 lignes et 20 symboles avec formulaire périodique, numéro d'accès SEC et délai entre période de référence et dépôt de 0 à 120 jours.
- Instantanés SEC_X_CLOSE du 1er septembre au 3 décembre. 20 781 lignes, dont 247 lignes et 83 symboles avec lot achevé et délai de dépôt qualifié. Les écritures issues de lots en échec ou en cours sont exclues.

À chaque date d'entrée, le calcul exige en plus un horodatage antérieur à la coupure de 13 h UTC, une période de référence de 200 jours au plus, un dépôt de 150 jours au plus et l'absence de rupture connue postérieure à la référence. La mesure de couverture est une borne supérieure. Un véritable taux de rotation quotidien nécessiterait de valider aussi le dénominateur historique pour chacune des 20 séances.

| Couverture d'au moins une source récente | Total | Maximum quotidien |
|---|---:|---:|
| Univers commun de 27 328 observations | 70 (0,26 %) | 5 |
| Replis sectoriels, 13 642 observations | 36 (0,26 %) | 4 |

La couverture reste sous le minimum de 50 titres du détecteur. Les quatre groupes volatilité haute/basse × rotation haute/basse ne sont pas calculables de façon exploitable. Le protocole E4 prévoit explicitement une abstention dans cette situation. Les volumes restent utilisés pour valider la continuité des prix. Aucune rotation n'est déduite des volumes seuls ou d'une capitalisation non qualifiée.

[Couverture détaillée](couverture.csv) · [Faits SEC extraits](../../../artifacts/research/us_e4_rebound/20261222-v1/reported_shares.parquet) · [Instantanés SEC extraits](../../../artifacts/research/us_e4_rebound/20261222-v1/derived_shares.parquet)

## 2. Test principal — vitesse selon la volatilité

On compare les titres sous et au-dessus de la médiane de volatilité du jour. Pour rapprocher les replis et l'IV, les titres sont stratifiés à chaque date par secteur, tercile de repli relatif et tercile d'IV. Il faut deux titres de chaque groupe par strate. Le poids de chaque strate correspond au plus petit effectif des deux groupes. Chaque séance pèse le même poids. Les 558 strates admissibles contiennent 4 868 observations titre-date, dont 4 854 mesurables. 557 strates avec au moins deux résultats qualifiés de chaque côté entrent dans les comparaisons.

L'entrée se fait à l'ouverture de la séance de décision (J+1 dans le protocole). La première phase se termine à la clôture de la troisième séance, la seconde à la clôture de la dixième. Les phases emploient des rendements bruts composables. Les sorties autonomes à trois ou dix séances déduisent chacune 0,20 % aller-retour sur le rendement de l'entrée à la sortie, conformément au détecteur v1. Le contraste de vitesse est l'écart de rendement logarithmique par séance entre groupes sur la première phase moins celui sur la seconde phase.

| Rendement moyen, 40 dates | Volatilité basse | Volatilité haute | Haute moins basse |
|---|---:|---:|---:|
| Ouverture initiale → 3e clôture | −0,19 % | +0,05 % | +0,24 pt |
| 3e clôture → 10e clôture | +0,43 % | −0,27 % | −0,70 pt |
| Dix séances, net | −0,01 % | −0,53 % | −0,52 pt |
| Sortie à trois séances, net | −0,39 % | −0,15 % | +0,24 pt |

Le contraste de vitesse vaut **+0,207 point de rendement logarithmique par séance**. Les intervalles descriptifs à 95 % par bootstrap stationnaire apparié, 5 000 tirages et longueur moyenne 10 séances, sont les suivants.

| Contraste haute moins basse | Moyenne | Intervalle 95 % |
|---|---:|---:|
| Phase initiale | +0,24 pt | [−0,42 ; +0,90] |
| Phase tardive | −0,70 pt | [−2,35 ; +0,81] |
| Vitesse initiale moins tardive, par séance | +0,207 pt | [−0,198 ; +0,662] |
| Dix séances nettes | −0,52 pt | [−1,72 ; +0,63] |

Les intervalles incluent zéro et les signes varient selon le mois. L'avance initiale est positive dans 22 dates sur 40. Le contraste de vitesse est positif dans 23 dates sur 40, et dans sept des dix décalages de fenêtres non chevauchantes. Chaque décalage ne comporte que trois à cinq dates.

[Strates et effectifs](strates.csv) · [Rendements quotidiens](quotidien.csv) · [Intervalles 5, 10 et 20 séances](incertitude.csv) · [Fenêtres non chevauchantes](non_chevauchement.csv)

## 3. Appariement plus fin et stabilité

Le test principal laisse un écart moyen entre groupes de −0,35 point de repli relatif et +3,24 points d'IV pour la haute volatilité. Une sensibilité définie après ce contrôle rapproche encore les titres. Pour une même date et un même secteur, chaque titre est apparié au plus une fois par minimisation de la distance, avec différence absolue de repli relatif de 0,5 point au maximum et d'IV de 3 points au maximum. La sélection des paires ignore les rendements futurs.

1 137 paires sont formées, dont 1 131 mesurables, sur 39 dates. Le déséquilibre moyen résiduel devient +0,002 point sur le repli relatif et +0,42 point sur l'IV. Les résultats restent exploratoires car l'appariement est ajouté après le diagnostic principal.

| Rendement moyen, 39 dates | Volatilité basse | Volatilité haute | Haute moins basse |
|---|---:|---:|---:|
| Phase initiale | +0,24 % | +0,52 % | +0,28 pt |
| Phase tardive | +0,74 % | −0,29 % | −1,03 pt |
| Dix séances, net | +0,74 % | −0,04 % | −0,78 pt |
| Sortie à trois séances, net | +0,04 % | +0,32 % | +0,28 pt |

Le contraste de vitesse atteint +0,255 point logarithmique par séance, intervalle à 95 % [−0,053 ; +0,596] avec blocs de 10 séances. La haute volatilité produit un avantage initial sur 22 dates sur 39, et un contraste de vitesse positif sur 25. Les écarts mensuels restent fragiles.

| Mois | Dates | Avance initiale | Écart tardif | Écart net dix séances |
|---|---:|---:|---:|---:|
| Octobre | 16 | +0,43 pt | −1,95 pt | −1,52 pt |
| Novembre | 20 | +0,22 pt | −0,37 pt | −0,20 pt |
| Décembre partiel | 3 | −0,11 pt | −0,56 pt | −0,66 pt |
| Hors octobre | 23 | +0,17 pt | −0,40 pt | −0,26 pt |

Pour le test principal, hors octobre, le contraste de vitesse tombe à +0,006 point et la haute volatilité dépasse la basse à dix séances. L'appariement fin conserve la direction initiale et tardive hors octobre mais avec des effets plus faibles. Les résultats sont insuffisants pour établir une modification stable de l'horizon.

[Paires individuelles](paires_fines.csv) · [Rendements des paires](paires_fines_quotidien.csv) · [Intervalles](paires_fines_incertitude.csv) · [Périodes appariement fin](paires_fines_periodes.csv) · [Périodes test principal](periodes.csv)

## 4. Témoin IV + repli sur la même population

Le classement témoin par IV faible et repli à cinq séances est recalculé quotidiennement sur les 13 642 replis admissibles disposant également d'une volatilité à 20 jours. Les vingt premières places donnent 800 achats expérimentaux sur les 40 dates, tous mesurables. Chaque séance pèse le même poids.

| Panier | Net à 3 séances | Net à 10 séances |
|---|---:|---:|
| IV faible + repli, 20 premiers | +0,17 % | +0,81 % |
| Tous les replis admissibles | −0,005 % | −0,82 % |
| Titres à volatilité basse | +0,04 % | +0,03 % |
| Titres à volatilité haute | −0,06 % | −1,64 % |

Les groupes bruts de volatilité présentent des compositions différentes. Le test apparié des sections précédentes est la comparaison qui répond à la vitesse de rebond. Le témoin à dix séances reste le meilleur des quatre paniers bruts. Cette comparaison mesure des signaux à horizons fixes. Elle ne modélise pas les cinq places, les stops intrajournaliers ou les achats redondants d'un portefeuille continu.

[Témoins quotidiens](temoins.csv) · [Synthèse](temoins_synthese.csv)

## 5. Conclusion et vérifications

La première partie de l'hypothèse E4 est compatible avec les moyennes observées. Les actions plus volatiles rebondissent un peu plus tôt à repli et IV comparables. L'effet dépend fortement d'octobre et les intervalles sont larges. Le témoin IV + repli sur dix séances reste préférable dans ces données descriptives. L'échantillon ne valide pas de règle de sortie à trois séances. La composante rotation reste en attente d'actions en circulation effectivement connues à la date, de qualité et de couverture suffisantes.

Treize tests ciblés passent, dont quatre tests nouveaux sur l'historique de volatilité, la coupure temporelle des actions en circulation, le rendement des deux phases et l'appariement. Les archives de recherche restent isolées de la configuration du détecteur et des portefeuilles.

### Reproduction

Les deux extraits SEC et les fichiers de l'audit LONG doivent être présents. Ils sont scellés dans le manifeste. La commande principale reproduit les strates, les rendements et la décision de couverture. La seconde reproduit l'analyse d'appariement fin.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e4_rebound
.\.venv\Scripts\python.exe -m scripts.research.us_e4_matching
.\.venv\Scripts\python.exe -m pytest -q -o addopts="" --no-cov tests/test_us_e4_rebound.py tests/test_long_us_experimental.py
```

[Manifeste](manifest.json) · [Calcul principal](../../../scripts/research/us_e4_rebound.py) · [Appariement fin](../../../scripts/research/us_e4_matching.py) · [Tests](../../../tests/test_us_e4_rebound.py) · [Données individuelles](../../../artifacts/research/us_e4_rebound/20261222-v1/panel.parquet)

