# Vidéo Alpha191 : apports possibles à Alpha Trade

Analyse du 5 décembre 2026. [Vidéo Toutiao, environ7min19](https://www.toutiao.com/video/7709341182916149788/).

Titre affiché : « 量化在赚谁的钱？我把191个选股公式全测了一遍 » — à qui le quant prend-il de l'argent ? Test de191formules de sélection. Page relayée par聪慧船帆, publiée le18novembre2026.

## Ce qui a réellement été consulté

La vidéo est accessible par navigateur, malgré l'échec de l'extraction web classique. Lecture de passages, graphiques et sous-titres chinois incrustés, depuis le protocole jusqu'aux conclusions. Aucune piste de sous-titres exportable n'a été exposée par le lecteur. Il ne s'agit pas d'une transcription audio intégrale et je n'ai ni le code, ni les fichiers permettant de certifier ses résultats. Les chiffres visibles restent les affirmations de l'auteur.

Les numéros de facteurs ont été recoupés dans le [rapport original Guotai Junan du15juin2017, copie publique](https://guorn.com/static/upload/file/3/134065454575605.pdf), tableau6. Cette source explique les définitions ; elle ne valide pas le nouveau backtest2016–2026 de la vidéo.

## Messages relevés et portée

- Vers0:30–2:15 : classement en groupes et exemples de facteurs prix/volume. Le sens intuitif d'une règle ne suffit pas à démontrer sa performance.
- Vers3:00 : répéter un petit avantage statistique. Cela suppose un avantage net réel et une prise de risque soutenable ; additionner des indicateurs corrélés ou multiplier les opérations ne suffit pas.
- Vers3:30–5:00 : Rank IC et recherche d'une explication simple des scores, par exemple la volatilité, le montant échangé ou le prix nominal. Un facteur apparemment original peut surtout reproduire une exposition connue.
- Vers5:20–5:40 : prise en compte du hasard après de nombreux essais, avec mention de méthodes de comparaison multiple.
- Vers5:45–6:10 : exemple d'un facteur lié à la faible liquidité et comparaison avec le marché. Il faut examiner si l'exécution et les frais d'un titre peu liquide sont réellement reproductibles.
- Vers6:50 : un facteur de rendement récent présenté comme négativement corrélé aux rendements futurs sur2016–2025 change de signe en2026. La stabilité passée ne garantit pas la persistance.

Un Rank IC de−3 % est une corrélation de rang négative entre un score et les rendements futurs. Ce n'est ni−3 % de performance de portefeuille, ni une probabilité de réussite. Le sens d'utilisation doit être fixé avant la période évaluée.

## Facteurs : recoupement et proximité avec nos travaux

| Exemple | Idée | Conséquence pour Alpha Trade |
|---|---|---|
| 020 | Rendement récent | B utilise déjà plusieurs rendements et variations sur5/10/20séances. Redondance probable. |
| 145 | Écart entre moyennes de volume de différentes durées | Proche de nos ratios et variations de volume. Un autre jeu de fenêtres n'est pas une nouvelle information. |
| 075 | Comportement du titre pendant les séances de baisse du benchmark | Force relative et facteurs de marché déjà présents/testés ; aucune nouvelle garantie directionnelle. |
| 030 | Variabilité résiduelle après prise en compte de facteurs de risque | L'original nécessite notamment MKT, SMB, HML. Une adaptation SPY/secteur serait différente et recouperait nos travaux factoriels. |
| 070 | Variabilité du montant échangé | Normaliser par le niveau habituel avant d'attribuer le résultat à une information nouvelle. |
| 120 | Clôture comparée au VWAP, avec classements transversaux | Une mesure simple normalisée est une adaptation, pas une reproduction exacte de la formule originale. |
| 144 | Impact des variations négatives rapporté au montant échangé | Proche d'une illiquidité baissière. Utile à auditer pour le risque d'exécution ; pas un ordre automatique d'acheter les titres les moins liquides. |

La sélection quotidienne par groupes de toute la cote chinoise diffère d'Oracle US → LONG → entréeJ+1 → SL5/open11. Une relation sur l'ensemble d'un marché peut disparaître dans les titres déjà sélectionnés par Oracle.

## Vérification dans le projet

- Le batch actif est B29 ; `include_volume_features` est désactivé dans son contrat Oracle. La famille optionnelle contient déjà des variables de liquidité, d'Amihud, de stabilité du volume et de pression prix/volume dans `modelFactory/features.py`. Leur existence dans le code ne prouve pas leur utilisation dans le modèle choisi.
- Les29entrées LONG comprennent `vol_ratio_20_60` et sa variation, mais aucune variable VWAP ni Amihud.
- Oracle dispose déjà de `close_to_vwap` et de son rang transversal. Un contrôle sur le premier chunk du batch actif trouve45164valeurs non nulles et différentes de zéro sur47371lignes : on ne peut pas déclarer ce signal absent de l'Oracle.
- Le chargeur des panneaux per-symbol remplace le VWAP absent par la clôture. Les archives OHLC utilisées pour ces panneaux n'ont pas de colonne VWAP. Le B actuel n'utilise pas cette variable, mais l'ajouter naïvement à cette voie créerait une différence clôture/VWAP artificiellement nulle. Il faudrait fournir un VWAP réellement observé, ou une approximation explicitement qualifiée.
- Le registre contient déjà des essais de facteurs, retour à la moyenne résiduel, momentum et confirmation prix/volume. Il ne faut pas les présenter comme des découvertes nouvelles.

## Expérience ciblée suggérée, non lancée

La priorité nouvelle serait un audit de **pression de clôture et liquidité normalisée**, conditionné à la sélection existante :

1. Qualifier le VWAP réellement disponible, ses unités et son heure de disponibilité. Ne pas remplacer un VWAP manquant par la clôture dans cette expérience.
2. Préenregistrer au plus trois mesures : écart clôture/VWAP normalisé ; anomalie de montant échangé par rapport au niveau propre au titre ; impact baissier par dollar échangé.
3. Les examiner dans TOP179 Oracle, puis dans le TOP10 LONG ; conserver les dates et indiquer les manquants sans remplacement.
4. Mesurer la relation avec le profit net SL5/open11, le rendement net et le risque de gap. Évaluer séparément H5 si souhaité. Ne pas remplacer le parcours SL/H par le seul cours final.
5. Si un apport subsiste au-delà des scores B, de la volatilité et de la liquidité déjà connues, faire un replay apparié avec capital et frais. Au départ, considérer aussi une réduction de taille plutôt qu'une exclusion, afin de mesurer les grands gagnants perdus.

Le choix du sens et des seuils utilise uniquement le passé. Les contrôles statistiques doivent tenir compte des horizons chevauchants et des variantes essayées. Le [test SPA de Hansen](https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID264569_code244328.pdf?abstractid=264569) est une référence pour comparer de nombreuses prévisions à un témoin ; il ne corrige pas un jeu de prix biaisé, l'absence de frais réalistes ou une sélection rétrospective des variantes.

Cette analyse ne lance aucun nouveau run et ne change ni les paramètres de production, ni les expériences de calibration et de risque déjà en cours.

## Suite autorisée : expérience lancée le 5 décembre

Le statut « non lancée » ci-dessus décrit la première lecture de la vidéo. À la demande suivante, une expérience isolée a été préparée dans `artifacts/research/us_video_price_volume/20261205-v1`.

Le contrôle des sources a révélé que l'adaptateur EODHD enregistre sous le champ VWAP le prix typique `(haut + bas + clôture) / 3`. Il ne s'agit pas d'un VWAP observé. L'expérience collecte donc le champ `vw` des barres journalières historiques Alpaca SIP, ajustées uniquement des splits, sans réécrire les tables ni les prix du témoin. La fenêtre du fournisseur n'est pas certifiée comme limitée aux heures régulières. La décision expérimentale est située à 08h00 New York à J+1, avant l'entrée à l'ouverture régulière, en utilisant seulement les journées du fournisseur terminées à J.

Les trois mesures sont : l'écart normalisé VWAP/clôture, le coefficient de variation sur six séances du montant approximatif clôture × volume, et l'impact des rendements négatifs par montant échangé sur vingt séances, rapporté à son niveau médian sur cent vingt séances. Leurs rangs sont corrigés transversalement des rendements cinq séances, de la volatilité vingt séances et du montant moyen échangé. Leur orientation est fixée sur les seuls résultats SL5/open11 de 2020 arrivés à échéance avant 2021.

L'audit examine ensuite séparément 2021–2024 et 2025–octobre 2026, dans le pool Oracle puis dans B TOP10. Une seule combinaison, à poids égaux, est rejouée : parmi les signaux B, écarter ceux situés dans les 20 % inférieurs du score combiné du pool Oracle, sans remplacer les titres écartés. Le filtre exige au moins 80 % de couverture quotidienne ; les signaux non qualifiés restent ceux du témoin. Un écart supérieur à 1 % entre clôture SIP et clôture de référence rend le facteur du titre inutilisable ce jour-là.

Les modèles, les prix d'exécution corrigés, le capital initial de 4 000 dollars, SL5, open11, les frais et les limites de portefeuille restent ceux de B TOP10. Un contrôle d'identité du témoin précède toute interprétation du résultat. Les intervalles d'AUC sont calculés par blocs de mois, plutôt qu'en supposant indépendants les signaux aux horizons chevauchants.

Ce test n'est ni une réplication des formules exactes de la vidéo, ni une validation hors recherche nouvelle : les périodes ont déjà été explorées et l'univers ainsi que les historiques fournisseur comportent des biais rétrospectifs. Les résultats restent à mesurer. Aucun changement de production ni ordre broker n'est déclenché.

### Premier résultat de l'audit, avant les replays de capital

La collecte est terminée : 181 appels HTTP (dont une relance après délai dépassé), 180 pages archivées, 1 679 729 barres et 943 symboles reçus sur 960 demandés. Le contrôle initial d'accès était un appel supplémentaire. Les signaux aux facteurs non qualifiés restent dans le témoin.

| Périmètre du score combiné | AUC quotidienne moyenne 2021–2024 | AUC quotidienne moyenne 2025–2026 |
|---|---:|---:|
| Pool Oracle | 0,5049 | 0,4979 |
| B TOP10 | 0,4654 | 0,4668 |

Dans B TOP10, les intervalles par blocs de mois sont respectivement [0,4396 ; 0,4941] et [0,4372 ; 0,4974]. Ce sont des diagnostics exploratoires non corrigés pour toutes les recherches antérieures. L'orientation choisie en 2020 ne fournit pas un avantage directionnel confirmé ; elle n'est pas inversée après observation de ces chiffres.

La règle fixe écarte 1 894 des 10 492 signaux et en conserve 8 598, dont 470 conservés faute de qualification complète. Deux replays appariés sont effectivement lancés : CONTROL et COMBINED. Ils utilisent le moteur avec capital et frais ; leurs rendements et drawdowns ne sont pas encore disponibles à ce stade. Leur suivi est dans `artifacts/research/us_video_price_volume/20261205-v1/replays/progress.json`, avec un suivi par variante et un contrôle comptable avant consolidation.

### Résultats définitifs de cette expérience exploratoire

Les deux replays sont terminés et consolidés le 5 décembre à 14h40 (Paris). Les validations sont PASS : le témoin reproduit exactement l'archive B, les configurations de portefeuille restent identiques, et les prix réalisés ainsi que la comptabilité ont été contrôlés. Les limites de couverture intraday demeurent ; PASS ne signifie pas une reproduction complète du live.

Période : 1er janvier 2021–1er octobre 2026 ; 4 000 dollars au départ, sans remise à zéro annuelle, frais inclus.

| Cas | Capital final | Rendement | DD maximal intraday | Taux gagnant | Trades clôturés |
|---|---:|---:|---:|---:|---:|
| B TOP10 témoin | 15 894,14 $ | +297,35 % | −40,99 % | 37,63 % | 1 419 |
| B TOP10 + filtre prix-volume combiné | 10 914,47 $ | +172,86 % | −43,07 % | 37,42 % | 1 347 |

Le filtre diminue le rendement de 124,49 points et aggrave le drawdown de 2,08 points. Il n'améliore pas le taux gagnant. Cette combinaison, avec cette orientation et ces règles, ne justifie donc pas un raccordement en production.

Sur les 1 894 signaux écartés, 1 876 ont une trajectoire autonome évaluable : 717 auraient été profitables et 1 159 perdants avec SL5/open11 et frais. Leur rendement net autonome moyen est néanmoins positif, proche de +1,00 %. Ces simulations par signal ne s'additionnent pas en un rendement de portefeuille et ne doivent pas être confondues avec les trades effectivement financés.

Fichiers consolidés : `replays/comparison.csv`, `replays/annual-comparison.csv`, `replays/comparison.png`, `replays/validation.json`, sous le répertoire de l'expérience. Aucun paramètre de production n'a été changé. Ce résultat porte uniquement sur l'adaptation testée, pas sur l'ensemble des formules évoquées dans la vidéo.
