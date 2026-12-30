# E110 · Risque de surapprentissage des stratégies LONG

**Conserver E98-B comme point de comparaison et E105-B comme hypothèse à vérifier en virtuel.** E105-B gagne davantage sur le parcours principal. Une variation de seulement 0,5 point de son stop change le solde de 5 701 à 15 610 $ au premier tarif. E98-B est moins sensible au changement de taille étudié. Aucune des deux stratégies n’a encore un rendement prospectif observable dans les journaux du 30 décembre 2026.

![Trois périodes de quarante séances et comparaison des réglages autour des références](e110.png)

## Périmètre et limites

L’[inventaire](inventory.csv) couvre les numéros E1 à E109. Le registre et les dossiers donnent 107 numéros documentés. E29 et E93 n’ont pas de dossier autonome identifié. Plusieurs travaux sont des diagnostics, des mises en place ou des contrôles. Les compter comme 109 essais indépendants serait trompeur.

Les comparaisons statistiques portent sur **22 expériences** disposant de séries homogènes entre E85 et E109. E101 et E102 n’ont pas de série quotidienne au même format. E86-C20 n’existe que sur trois départs. Le panel contient 113 variantes et témoins par tarif, dont 70 trajectoires distinctes à 0,08 % et 68 à 0,18 % après regroupement des soldes quotidiens identiques au centime. La corrélation médiane entre leurs rendements quotidiens atteint respectivement 0,951 et 0,966. De nombreuses règles prennent presque les mêmes positions.

Le parcours principal va du 3 février au 16 octobre 2026, soit 178 séances. Les études ont déjà utilisé ces dates pour choisir des règles. Les calculs suivants vérifient la sensibilité de ces choix. Ils ne constituent pas une validation sur une période inédite. L’audit porte sur les stratégies en aval des prédictions archivées. Il ne réentraîne ni Oracle ni Per Symbol et ne permet pas de mesurer isolément leur surapprentissage.

## 1. Que se passe-t-il quand on change de période ?

Après 58, 98 puis 138 séances, on classe les variantes selon le rapport entre rendement moyen et volatilité, appelé ratio de Sharpe. On relève ensuite la performance sur les 40 séances suivantes, avec un départ en liquidités de 100 000 $ pour chaque compte. Les périodes de test sont disjointes. Le classement utilise uniquement les séances précédentes. Les étiquettes répétées sont conservées dans cette comparaison pour éviter de les départager avec des observations futures.

| Test de 2026 à 0,08 % par côté | Meilleur Sharpe précédent | Gain de ce choix | E98-B | E105-B |
|---|---|---:|---:|---:|
| 28 avril au 24 juin | E104-B | +2 163 $ | +1 393 $ | −149 $ |
| 25 juin au 20 août | E105-B | +18 353 $ | +15 067 $ | +18 353 $ |
| 21 août au 16 octobre | E109-A | −8 367 $ | −3 372 $ | −9 389 $ |

Sur le dernier test, E109-A finit au 14ᵉ percentile des ratios de Sharpe. À 0,18 %, le choix retenu sur les trois périodes est E105-B, à égalité avec quatre autres étiquettes à chaque sélection. Ses résultats successifs sont −976 $, +17 516 $ et −10 388 $. Le dernier test le place au 6ᵉ percentile. Ces pertes montrent le risque d’extrapoler le meilleur résultat précédent. Les soldes de ces comptes relancés ne s’additionnent pas pour reproduire le parcours continu.

[Résultats de chaque départ](walk.csv) · [Méthode](protocole.md)

## 2. Stabilité des réglages

Après le premier diagnostic, un [test complémentaire](sensibilite.md) a rejoué les demandes figées sur 139 départs, six configurations et deux tarifs, soit 1 668 simulations. Les soldes journaliers et les ordres des deux références reproduisent E105. Les quatre perturbations servent à mesurer la fragilité des règles. Elles sont exclues de la sélection statistique initiale.

| Réglage testé | Solde à 0,08 % | Solde à 0,18 % | Écart absolu médian sur 40 séances à 0,08 % |
|---|---:|---:|---:|
| Taille réduite à 45 % | 119 898 $ | 114 649 $ | 85 $ |
| **E98-B à 50 %** | **119 292 $** | **114 071 $** | Référence |
| Taille réduite à 55 % | 116 783 $ | 113 480 $ | 87 $ |
| Stop relevé à −3 % | 117 444 $ | 114 190 $ | 247 $ |
| **E105-B à −2,5 %** | **133 054 $** | **131 896 $** | Référence |
| Stop relevé à −2 % | 127 353 $ | 125 178 $ | 518 $ |

La taille change uniquement en alerte lorsqu’un ou deux pilotes proposent un achat. Le stop est relevé une seule fois après la cinquième clôture si le titre vaut davantage que son prix d’achat. Les seuils sont mesurés par rapport à ce prix. À −2 %, la variante bat E105-B sur 82 des 139 départs de quarante séances aux deux tarifs, tout en rapportant moins sur les 178 séances. Ces fenêtres se chevauchent. Le résultat illustre l’importance de la date de départ et des places libérées par les ventes.

[Mesures de sensibilité](stress.csv) · [Tous les horizons](stress_horizons.csv)

## 3. Concentration des résultats et contexte de marché

À 0,08 %, les trois meilleures séances représentent 14 148 $ des 33 054 $ gagnés par E105-B et 9 980 $ des 19 292 $ gagnés par E98-B. Leurs trois meilleurs achats réalisés représentent respectivement 19,2 % et 15,5 % de la somme des gains positifs. Ces statistiques descriptives conservent les positions et les quantités d’origine.

Le [rejeu d’E105](../us_e105_protection_20261230/sensitivity.csv) retire les achats de SHAK, ATRO et TSEM propres à l’avantage étudié et recalcule les positions suivantes. L’avance d’E105-B face à E98-B tombe de **13 762 $ à 260 $** au tarif de base et de 17 825 $ à 4 378 $ au tarif élevé. Ces trois achats ont été choisis après observation. Le [contrôle d’E109](../us_e109_rebond_20261230/sensitivity.csv) montre aussi que l’avance d’E109-A sur E108-B disparaît en retirant l’achat de PVH du 24 juin.

Les cellules suivantes mesurent la différence de rendement moyen par jour en points de base, à 0,08 % par côté. Un point de base représente 0,01 %. Le régime utilise le mouvement de SPY sur les vingt séances achevées avant le jour étudié. Les seuils descriptifs sont +2 % et −2 %.

| Comparaison | Hausse, 64 jours | Latéral, 90 jours | Baisse, 24 jours | Ensemble | Intervalle descriptif à 95 % |
|---|---:|---:|---:|---:|---:|
| E96-C face à E87-B | −0,32 | +1,62 | +2,56 | +1,05 | −1,08 à +3,53 |
| E98-B face à E96-C | +3,55 | +2,14 | +0,70 | +2,45 | +0,56 à +4,51 |
| E105-B face à E98-B | +4,25 | +3,60 | +20,93 | +6,17 | −3,94 à +16,26 |
| E109-A face à E105-B | −0,42 | +0,57 | −0,25 | +0,11 | −0,79 à +0,92 |

Les intervalles proviennent de 5 000 rééchantillonnages appariés par blocs de dix séances. Ils gardent une partie de la dépendance temporelle. Ils ne corrigent pas la sélection des règles après de nombreux essais. Pour E105-B, l’intervalle inclut zéro aux deux tarifs. E98-B a un avantage moyen plus régulier face à E96-C, mais en régime baissier son écart passe à −0,21 point de base par jour au tarif élevé. Les 24 observations en baisse ne couvrent pas le décrochage de fin 2024.

[Régimes quotidiens](spy.csv) · [Différences et intervalles](contrasts.csv) · [Concentration et scores](scores.csv)

## 4. Combien reste-t-il de l’avantage après sélection ?

La validation symétrique découpe les 176 premières séances en huit blocs de 22 jours. Sur les 70 façons de choisir quatre blocs, on prend le meilleur Sharpe et on mesure son rang sur les quatre blocs complémentaires. Le taux PBO indique la fréquence à laquelle ce gagnant termine à la médiane ou en dessous. Les vainqueurs ex æquo se partagent le poids d’une partition. [Méthode de Bailey et collaborateurs](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf).

| Frais par côté | PBO sur 8 blocs | Contrôle sur 6 blocs | Sharpe annualisé moyen du gagnant sur la moitié de sélection | Sur l’autre moitié |
|---|---:|---:|---:|---:|
| 0,08 % | 31,4 % | 32,5 % | 2,00 | 0,98 |
| 0,18 % | 22,9 % | 25,0 % | 1,79 | 1,06 |

Le PBO décrit la sélection dans ce groupe de simulations. Il ne donne ni la probabilité de perdre de l’argent demain ni un risque propre à E105-B. Les partitions sont interdépendantes et peuvent mélanger des dates anciennes et récentes. Le contrôle utilise six blocs de 29 séances.

Le [Sharpe déflaté de Bailey et López de Prado](https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf) tient compte de la dispersion des Sharpe, du nombre d’essais supposés indépendants, de la longueur et de la forme de la distribution des rendements. À 0,08 %, le meilleur score corrigé est celui d’E109-A, de 86,6 % avec dix essais supposés indépendants à 79,2 % avec 70. À 0,18 %, E105-B atteint respectivement 82,1 % et 72,4 % avec dix et 68 essais. Aucun score n’atteint 95 % dans ces scénarios. Le nombre réel d’essais indépendants est inconnu. Les corrélations très élevées et les recherches antérieures empêchent une interprétation précise. Ces scores ne sont pas des probabilités de réussite en bourse.

[Partitions et résultats](splits.csv)

## 5. Comment interpréter les travaux antérieurs ?

Les simulations plus anciennes diffèrent par le modèle, les dates, les positions héritées ou la définition des cibles. Leurs résultats servent de contexte et restent séparés du calcul du PBO.

- [E15](../us_e15_fiabilite_20261223/README.md) documente la dégradation dès fin novembre 2024 et l’inversion surtout en janvier et février 2025. [E78](../us_e78_fiabilite_20261229/README.md) relève, sur 1 807 LONG évaluables, un score moyen de 62,86 % et une fréquence de gain de 33,26 % selon sa cible. Une bonne sélection relative et une probabilité de gain bien calibrée sont deux propriétés distinctes.
- [E33](../us_e33_ventes_marges_20261226/README.md) et [E37](../us_e37_scores_20261226/README.md) étudient respectivement la taille et la priorité. [E43](../us_e43_deux_tailles_20261227/README.md) devance E42 de 7 794 $ au premier tarif et termine 6 589 $ derrière au second sur un parcours héritant de positions B29. Comparer ces profils à leur propre témoin.
- [E53](../us_e53_decalage_20261227/README.md), [E55](../us_e55_force_consensus_20261227/README.md) et [E56](../us_e56_collectif_20261227/README.md) dépendent de la préparation des pilotes et du nombre de signaux. La variante stricte d’E56 ne déclenche aucun achat dans 90 des 120 redémarrages de quarante séances.
- [E74](../us_e74_exposition_20261228/README.md) dispose de témoins adaptés à l’exposition. [E80](../us_e80_mutualisation_20261229/README.md) montre que C et D finissent sous le capital de départ à frais élevés sur le parcours complet. [E83-D](../us_e83_pilotes_20261229/README.md) ne bat E82-B que dans 7 fenêtres sur 15 malgré un bon solde global.

## 6. Validation prospective

Le [relevé du 30 décembre](prospective.csv) recense 30 profils actifs. Les neuf plus anciens n’ont que six variations de clôture à clôture. E87-B, E96-C, E98-B et E105-B ont une seule clôture chacun et encore vingt séances de préparation. Aucun rendement commun exploitable pour ces quatre comptes. Les calculs ne conservent ici que les décomptes. Une réinitialisation effacera les journaux actifs et relancera cette préparation.

**Suivi activé le 30 décembre 2026.** La première publication commune disponible, celle du 29 décembre, est enregistrée avec les quatre profils à 100 000 $ et vingt séances de préparation restantes. Les trente portefeuilles virtuels avaient déjà le même capital de départ. Leurs journaux sont conservés.

L’étape 10 du batch US alimente le suivi après publication des groupes E83 et E98. E98-B est la référence. E105-B, E96-C et E87-B servent à comparer les résultats. Les quatre profils doivent correspondre à la même sélection. Les empreintes des fichiers de stratégie surveillés et des manifestes du lot sont enregistrées au démarrage. En cas de divergence, le suivi suspend l'ajout de clôtures et signale l’erreur dans le journal du batch. Le changement annuel de modèles déjà prévu par les mêmes manifestes reste possible. Les paramètres de trading restent inchangés.

La première clôture commune hors préparation sert de point de départ. Les deux bilans cumulatifs sont enregistrés après 60 puis 120 variations entre clôtures communes publiées. Un jour manquant ne crée aucun rendement fictif. Le recul maximal ne mesure que les clôtures disponibles. Les frais simulés sont calculés à 0,08 % du montant exécuté par côté et sont déjà déduits des soldes. Les entrées différentes comparent les couples date-titre et les écarts de quantité concernent les entrées communes. La part des trois meilleurs gains utilise les ventes clôturées en gain.

Les deux bilans sont consultables et téléchargeables en CSV dans **Portefeuilles virtuels → Suivi prospectif E110**. Le journal dédié se trouve dans `artifacts/q051_paper/e110-observation-v1-10000000c` pour ce capital. Le suivi E110 s’arrête au second bilan. Les portefeuilles continuent ensuite à fonctionner. Une réinitialisation des portefeuilles efface également les bilans et relance la préparation. Aucun bilan ne déclenche un passage en production, une modification de stratégie ou un ordre.

## Reproduction

À la racine du projet, avec les archives locales. La profondeur des journaux prospectifs est relue à chaque exécution. Le parcours des marchés et la sélection des variantes restent historiques.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e110_audit
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e110_stress
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e110_chart
.\.venv\Scripts\python.exe -X utf8 -m pytest --no-cov -o addopts= -q tests/test_us_e110_robustesse.py tests/test_virtual_reset.py
```

[Empreintes des fichiers vérifiés](checksums.json)
