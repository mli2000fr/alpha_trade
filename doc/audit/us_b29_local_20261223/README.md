# Après Oracle, que vaut le modèle propre à chaque action ?

Audit du 23 décembre 2026 · États-Unis · Archives de recherche B29 · Diagnostic avant pilote

**Priorité proposée pour E7** — déterminer ce que le score du jour apporte au-delà de la fréquence historique de réussite de chaque action. Cette fréquence seule estime mieux les probabilités en moyenne, six années sur six. Il reste à vérifier si les variations du score aident à trouver les rares fortes hausses qui font le rendement.

## 1. Que s’est-il passé début 2025 ?

Oracle repère des actions susceptibles de bouger fortement. Parmi les 179 premières, B29 classe les titres couverts selon la probabilité estimée de terminer un achat en gain après frais et stop. Il retient au maximum dix noms, puis exige un score supérieur à 50 % et une AUC de calibration au moins égale à 0,50. Une exclusion laisse la place vide. Le pilote détermine ensuite les achats possibles.

| Mois du signal | Signaux B29 | Titres distincts | Score moyen | Gagnants | Stops | Gain net moyen par signal | Gain moyen de tous les candidats Oracle avec score |
|---|---:|---:|---:|---:|---:|---:|---:|
| Janvier 2025 | 198 | 31 | 64,2 % | 53 soit 26,8 % | 128 | −1,90 % | −0,70 % |
| Février | 188 | 39 | 64,0 % | 22 soit 11,7 % | 163 | −3,72 % | −3,29 % |
| Mars | 210 | 34 | 64,5 % | 47 soit 22,4 % | 156 | −1,75 % | −2,57 % |
| Avril | 206 | 44 | 62,0 % | 95 soit 46,1 % | 109 | +4,39 % | +3,35 % |

La sélection de février remplit 188 des 190 places théoriques. Les 2 930 candidats avec score ressortent eux-mêmes à 14,0 % de réussite. En nombre de signaux gagnants, le problème touche largement le groupe proposé par Oracle. La sélection aggrave la situation. Le scénario de janvier est différent, avec 33,2 % de réussite dans le groupe couvert et un écart de rendement plus marqué. Pour mesurer un achat réel, il faut aussi connaître les places disponibles, les titres déjà détenus, le prix et la taille de l’ordre.

**Test direct de l’inversion.** Chaque jour, comparer les dix meilleurs scores aux dix plus faibles dans les mêmes 179, avant seuils. Les deux groupes sont achetés fictivement en LONG dans ce calcul.

| Mois | Gagnants en haut | Gagnants en bas | Différence de rendement net haut moins bas |
|---|---:|---:|---:|
| Janvier 2025 | 27,5 % | 36,5 % | −1,11 point |
| Février | 11,6 % | 16,3 % | −0,21 point |
| Mars | 22,4 % | 14,3 % | +1,41 point |
| Avril | 46,2 % | 35,7 % | +3,06 points |

Sur le trimestre, la différence de rendement représente +0,06 point, intervalle descriptif de −0,85 à +1,24 point. Les deux groupes perdent environ 2,4 % par signal. Le trimestre contient seulement 60 séances. Une règle qui inverse les choix sur la foi de janvier et février aurait souffert dès mars.

Sur les 1 383 dates comparables de l’archive, l’écart moyen de réussite haut moins bas vaut +2,29 points, mais l’écart de gain atteint −0,28 point, intervalle de −0,77 à +0,18. Les fortes hausses nettes d’au moins 15 % sont plus fréquentes en bas (9,68 % contre 8,20 %). L’avantage de rendement d’une inversion permanente reste incertain. La corrélation de rang quotidienne moyenne entre score et gain est de 0,0027, intervalle de −0,011 à +0,016.

L’[ancienne comparaison Q051](../../ml/q051_per_symbol_taux_gagnant_annuel_20261109.md) trouvait 35,01 % de transactions gagnantes avec sélection locale contre 26,78 % en suivant Oracle. Elle opposait deux portefeuilles, avec TOP5 contre 179 candidats, des ordres et une occupation du capital différents. Le présent audit isole le classement B29 dans le groupe couvert. Ces deux mesures répondent à des questions différentes.

## 2. Combien d’expérience possède chaque modèle ?

Le [code d’apprentissage](../../../modelFactory/oracle_path/directional.py) utilise un LightGBM par action, 29 variables pour B29, puis une régression logistique propre au titre. Cette seconde étape, la calibration, transforme un score brut en probabilité. La [sélection](../../../backtesting/per_symbol_selection.py) réutilise l’AUC calculée sur la période qui sert à ajuster cette transformation. L’AUC mesure la capacité à classer un gagnant devant un perdant. Cette mesure de calibration ne fournit donc pas de validation indépendante. Les dates d’apprentissage et de calibration sont bien distinctes.

Les médianes vérifiées sont de **1 249 lignes pour apprendre et 240 pour calibrer**. Dix décisions successives partagent presque le même parcours de prix. On peut découper ces séries en environ 125 et 24 blocs de dix séances sans recouvrement. Cette illustration ne donne pas une taille statistique effective exacte. Plusieurs actions sont aussi exposées aux mêmes journées de marché.

Sur 3 089 fichiers de modèles, 3 088 empreintes distinctes, **1 409 ont une pente de calibration négative**. Pour ces modèles, une note brute plus élevée donne une probabilité finale plus faible. 1 317 de ces ajustements passent le seuil d’AUC. Cela décrit la transformation d’un score au sein d’un modèle. Cela ne démontre ni une erreur informatique ni une inversion de la tendance du marché.

En moyenne sur les signaux qualifiés, les pentes négatives donnent +0,332 % par signal contre +0,339 % pour les positives. Au premier trimestre 2025, elles donnent −2,31 % contre −2,46 %. Les groupes contiennent des actions différentes. Aucune justification pour écarter systématiquement les pentes négatives.

### Le témoin le plus simple

Comparer chaque probabilité à la réponse réelle, 1 si le gain net est positif, 0 sinon. La moyenne des erreurs au carré est le score de Brier. Plus il est petit, meilleure est la prévision de probabilité. Les résultats ci-dessous accordent le même poids à chaque séance et utilisent exactement les mêmes lignes qualifiées. Le témoin donne à une action la fréquence de succès observée dans son échantillon de calibration déjà clos, sans regarder les indicateurs du jour.

| Prévision | Brier global | Brier au T1 2025 | Corrélation de rang moyenne avec le gain, global |
|---|---:|---:|---:|
| LightGBM brut reconstitué | 0,24457 | 0,22252 | 0,0012 |
| B29 après calibration | 0,23536 | 0,21675 | 0,0027 |
| Fréquence historique du titre | **0,23044** | **0,21066** | 0,0009 |

La calibration réduit l’erreur moyenne du modèle brut. La fréquence seule fait mieux que B29 de 0,00492 en Brier, intervalle descriptif de 0,00426 à 0,00562. Même signe chaque année 2021 à 2026 partielle. Ce témoin concerne toutes les actions avec score dans le groupe Oracle, y compris celles que B29 ne retient pas. Il peut fournir des probabilités plus justes tout en étant incapable de classer les opportunités rentables.

Parmi les seuls 10 054 signaux B29 mesurables, score moyen de 60,71 %, réussite de 35,46 %, gain moyen de +0,336 % par signal. La sélection des valeurs extrêmes peut amplifier les erreurs. Le petit nombre de hausses importantes rend indispensable un contrôle de leur contribution. Une fréquence historique de 35 % peut rester intéressante si le gain moyen des gagnants dépasse suffisamment la perte moyenne des perdants.

## 3. Expériences proposées, à figer avant les simulations

Ces pistes sont des hypothèses. Les calculs précédents constituent le diagnostic. Aucun des nouveaux portefeuilles ci-dessous n’a encore été rejoué.

### E7 — Quel est l’apport du signal du jour ?

1. Reproduire B29 à l’identique. Pour chaque date, conserver le nombre K de signaux décidé par B29. Garder la même population couverte et admissible à l’AUC, y compris les scores sous 0,50 pour les classements concurrents. K peut être nul. Le but de cette première phase est d’isoler le choix des noms à volume égal. Les décisions de participation de B29 restent partagées.
2. Comparer à K constant le taux de réussite de calibration du titre seul, le score brut et une calibration partiellement mutualisée. Contrôler aussi le hasard par tirages de K titres du même jour dans des tranches comparables de rang Oracle et de volatilité. Départager les égalités par rang Oracle puis symbole. Évaluer les probabilités sur tout le groupe couvert avant de sélectionner.
3. Pour la variante principale, apprendre une relation commune entre score brut et succès, puis autoriser un niveau de base et une sensibilité propres à chaque action. Réduire les écarts locaux vers zéro quand peu d’épisodes les soutiennent. Comparer à une relation commune seule. Utiliser uniquement des scores produits hors entraînement et des résultats échus. Régler la réduction sur des années antérieures séparées. Exclure les données de l’année évaluée et les titres choisis après coup d’après leur présence future dans Oracle.
4. Mesurer séparément la stabilité du sens du score brut sur deux périodes successives et le gain marginal du filtre AUC, sur un échantillon ultérieur à la calibration. Une AUC à 0,50 ne doit pas servir de preuve sur les observations qui ont servi à ajuster son sens.

Le [test de calibration commune antérieur](../../ml/experiences_done.md#L9888) a pratiquement vidé le portefeuille en conservant le seuil de 50 %. K constant évite de confondre un changement d’échelle avec une amélioration de sélection. Si le classement progresse, tester séparément la participation avec un seuil économique fixé sur le passé et un témoin d’exposition comparable.

### E8 — Séparer le risque du groupe et le mérite du titre

Estimer à J la difficulté commune aux candidats Oracle avec la proportion de titres au-dessus de leur moyenne à 50 jours, la dispersion des rendements à cinq jours et la volatilité médiane du groupe. Comparer au taux historique du groupe seul. Apprendre séparément quelle action surpasse ses pairs de la même date après stop et frais. Tester d’abord le classement à K constant, puis une taille réduite quand la prévision commune est faible. Un modèle relatif peut choisir les moins mauvaises actions dans une séance où presque toutes perdent. La décision d’exposition doit donc rester distincte.

Pour le classement, comparer une régression régularisée du gain net relatif à un apprentissage par paires au sein de chaque date. Pondérer chaque journée également. Mesurer le rendement moyen des K premiers et les grands gagnants conservés. [E3](../../backtesting/us_e3_tails_20261222/README.md) a déjà testé des modèles de gain et de risque en aval. Ici, la comparaison porte sur les candidats d’une même séance en amont du pilote.

### E9 — Apprendre sur plusieurs titres sans effacer leurs différences

Garder les 29 variables. Comparer un modèle commun simple, le modèle local et un modèle commun avec corrections limitées par action sur trois effets définis à l’avance, repli à cinq jours, volatilité relative et force relative face au marché. Entraîner sur les historiques connus à chaque date, puis mesurer spécifiquement la performance après Oracle. Une action récente hérite du comportement commun tant que son historique ne justifie pas une correction. Vérifier le transfert sur des titres exclus entièrement de l’apprentissage commun et publier les résultats par longueur d’historique.

L’[étude hiérarchique précédente](../../ml/experiences_done.md#L4495) concernait des déciles extrêmes à 20 séances. La [fusion fixe secteur/titre](../../ml/experiences_done.md#L500) et les [variantes contre le chevauchement](../../backtesting/protocole_b_chevauchement_labels_20261215.md) ont déjà échoué. L’essai proposé estime directement les différences propres au titre sur la cible B29 à dix séances.

### E10 — Détecter une dégradation avant de réduire la confiance

Suivre en simulation, pour les 179 et pour le groupe retenu, deux écarts quotidiens face au témoin simple, erreur de probabilité et rendement relatif. Utiliser uniquement les résultats arrivés à échéance à J+11, y compris pour les stops précoces, afin de ne pas apprendre les pertes avant les gains. Comparer un poids fixe à un poids qui se rapproche progressivement du témoin quand le spécialiste se dégrade. Ne jamais retourner automatiquement un LONG en SHORT.

Évaluer les fausses alertes, le délai de détection, les pertes évitées, les grandes hausses manquées et la reprise d’avril à juin 2025. Comparer aussi à la protection mixte déjà active et à une réduction aléatoire d’exposition de même durée. Si le délai absorbe tout l’avantage, conserver un indicateur de surveillance seul.

## 4. Comment décider si une variante gagne ?

- Figer avant calcul les bras, paramètres, critères et dates. Utiliser 2021 comme démarrage si nécessaire, puis entraîner sur le passé et évaluer année après année sur 2022–2026. Purger les résultats non échus aux frontières. Interdire les séparations aléatoires de lignes et les données ultérieurement corrigées sans signalement. Comparer sur une couverture identique.
- Critère principal de présélection proposé pour E7, différence quotidienne de gain net moyen des K candidats contre B29 à 8 points de base par côté. Exiger une borne basse positive après correction de Holm des comparaisons principales, un signe positif au moins trois années sur cinq et un résultat encore positif à 18 points de base. Vérifier la sensibilité par blocs de 10, 20 et 40 séances. Les diagnostics de probabilité seuls ne suffisent pas.
- Pour les variantes retenues, rejouer cinq places, capital initial de 4 000 USD, P2 brut + P4 avec protection mixte, ordres entiers et frais de 0,08 % puis 0,18 % par côté. Recalculer les entrées du pilote sur les nouveaux noms. Vérifier que les modèles aval reçoivent des caractéristiques cohérentes. Publier capital final, recul maximal, exposition, rotation, stops, gains supérieurs à 15 % et contribution des cinq meilleurs titres. Prévoir un contrôle à exposition comparable.
- Début 2025 est déjà connu. Les archives ont servi à de nombreuses expériences. Une confirmation sur de nouvelles séances après gel sera nécessaire. Ne modifier ni P5, ni E6, ni le batch sur la base de cet audit.

## 5. Travaux consultés

- [Kuo, Ying et Seow, Journal of Forecasting](https://ideas.repec.org/a/jof/jforec/v24y2005i1p39-59.html) estiment conjointement des coefficients propres aux entreprises du Dow Jones. Leur approche hiérarchique sur données trimestrielles inspire E9. Elle ne valide pas une stratégie à dix séances.
- [Pesaran, Pick et Timmermann, Forecasting with panel data](https://arxiv.org/abs/2404.11198) étudient le compromis entre bruit des estimations individuelles et différences entre séries. Leurs exemples portent sur les prix immobiliers et l’inflation. [Cakici et Zaremba, Journal of Banking & Finance](https://ideas.repec.org/a/eee/jbfina/v186y2026ics0378426626000324.html) trouvent des avantages limités et inégaux aux données globales sur 45 marchés actions. D’où la comparaison locale, commune et partiellement partagée.
- [Poh, Lim, Zohren et Roberts, Building Cross-Sectional Systematic Strategies by Learning to Rank](https://arxiv.org/abs/2012.07149) apprennent à classer directement des instruments. Leur exemple porte sur le momentum. E8 reprend l’objectif relatif avec nos sorties et nos coûts.
- [Giacomini et Rossi, Forecast comparisons in unstable environments](https://doi.org/10.1002/jae.1177) étudient la variation temporelle des performances relatives. [Joulani, György et Szepesvári, Online Learning under Delayed Feedback](https://arxiv.org/abs/1306.0686) traitent de l’apprentissage quand les résultats arrivent en retard. Ces deux problèmes motivent E10.
- [Calibration des probabilités, scikit-learn](https://scikit-learn.org/stable/modules/calibration.html) présente les courbes de fiabilité et l’usage de prévisions hors apprentissage. Le Brier combine plusieurs propriétés et ne mesure pas à lui seul la qualité du classement économique.

## 6. Reproduction et limites

Depuis la racine du dépôt, avec les archives locales présentes, exécuter `& .\.venv\Scripts\python.exe -m scripts.research.us_b29_local_audit`. Le [script](../../../scripts/research/us_b29_local_audit.py) compare le [panel E3](../../../artifacts/research/us_e3_tails/20261222-v2/panel.parquet) aux [classements B](../../../artifacts/research/us_q051_feature_groups/20261116-lot1/variants/B/rankings.parquet), contrôle les empreintes des modèles, l’antériorité des calibrations, les AUC, les sélections et l’inversion numérique de la transformation logistique. Le score brut est reconstitué par cette inversion, sans réentraîner les arbres.

Les dates sont celles du signal du 31 décembre 2020 au 30 septembre 2026. Entrée à l’ouverture suivante, stop de 5 % exécuté au plus défavorable du seuil et de l’ouverture au premier franchissement, sinon sortie à l’ouverture J+11. Frais de 0,08 % par côté. Les résultats utilisent les cours journaliers et laissent les observations manquantes hors des moyennes. Parmi 1 443 séances, 60 n’ont aucun résultat qualifié, les dix dernières de chaque tranche annuelle de l’archive. Parmi 182 863 lignes avec score, 175 029 sont évaluables. Parmi 10 492 signaux sélectionnés, 438 restent sans résultat. Les calculs par date et par signal peuvent donc différer. Les montants ne sont pas cumulables entre signaux.

- [Signaux](signals.csv) donne les moyennes par ligne. `scored` désigne tous les candidats couverts, `top10` et `bottom10` précèdent les seuils, `B29` les applique. `big` représente la part de gains nets d’au moins 15 %.
- [Écarts](contrasts.csv) pondère également chaque date comparable. `spread` compare le haut au bas, `edge` compare B29 au groupe couvert, `long` désigne le taux de réussite. Les bornes à 95 % utilisent 5 000 rééchantillonnages circulaires par blocs de 20 séances, graine fixe, à partir de 60 dates. Ces intervalles exploratoires ne corrigent pas les recherches multiples. Trois blocs au T1 donnent une précision limitée.
- [Calibration](calibration.csv) dénombre les modèles distincts présents sur la période par empreinte, les pentes négatives et les effectifs. Les taux et rendements des fichiers sont en fractions, 0,01 vaut 1 %.

Les archives de recherche ne correspondent pas à des ordres reçus chez Alpaca ni à une validation prospective du lot actif. Aucun changement de production, de tâche Windows ou de source de données. Aucun accès EODHD.
