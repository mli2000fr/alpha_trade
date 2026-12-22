# Audit US du 22 décembre 2026

**Décision proposée — conserver P2 brut + P4 avec protection mixte comme témoin PAPER.** Ouvrir en parallèle une expérience d’accord entre modèles et mesurer le coût des places indisponibles. Lancer d’abord les contrôles de collecte et de reproductibilité. Les observations actuelles ne justifient aucune modification des ordres.

| Priorité | Fait vérifié | Décision proposée |
|---|---|---|
| 1 | Le suivi prospectif P5 compte zéro séance. Le chemin Windows, les empreintes et le modèle attendu posent trois problèmes distincts. | Sauvegarder le protocole v1 et ouvrir une cohorte v2 datée. |
| 1 | Deux échecs le 20 décembre à la synchronisation des résultats, puis deux succès. Deux collectes EODHD en erreur 401, capitalisations sous le seuil. | Suivre les données utilisables par séance et la cause initiale des échecs. |
| 1 | 727 ouvertures sous le stop sur 10 054 signaux. Le raccourci de calcul surestime le gain d’environ 22 pb par signal. | Généraliser le calcul avec franchissement du stop à l’ouverture pour les diagnostics comparables. |
| 2 | 2 808 signaux communs aux quatre variantes B29. Moyenne nette +0,958 %, très sensible aux grandes hausses. | Tester un départage limité en simulation, en conservant les grands gagnants. |
| 2 | Cinq places prises sur cinq le 21 décembre. Trois permutations sur 24 franchissent 30 % de perte maximale sur le profil sans protection mixte. | Mesurer la valeur des places et la sensibilité de la version mixte aux égalités. |
| 3 | Deux abstentions du détecteur LONG indépendant et une séance manquante d’IV. | Qualifier les options avant tout nouveau filtre. |

## Périmètre et niveau de preuve

Dépôt local à la révision `8fffec12`, branche develop. Audit ciblé sur la chaîne US, les données voisines, le passage aux comptes PAPER, les simulations et le suivi prospectif. Lecture du code, des configurations, des journaux, de la planification Windows et des compteurs MySQL en transaction de lecture seule. Le [registre des expériences](../../ml/experiences_done.md) comporte 428 rubriques de niveau 2, dont des travaux hors US. J’ai approfondi les familles pertinentes à B29 et au portefeuille, sans réexécuter chaque étude du registre. Les chiffres marqués comme recalculés sont reproductibles depuis les archives locales. Les autres résultats historiques proviennent des études indiquées.

Le périmètre exclut une certification des exécutions chez le courtier, une vérification exhaustive des autres marchés et une validation indépendante des prix. Aucun appel de trading, réentraînement, changement de configuration, de tâche Windows ou de portefeuille. Les données rétrospectives ont déjà servi à choisir des variantes. Les résultats décrivent les archives disponibles et ne constituent pas une estimation de performance future.

## 1. Du planificateur à l’ordre

### Configuration qui décide réellement

- [batch.yaml](../../../batch.yaml#L33) programme les jours ouvrés US à **23 h 50 Paris**. La tâche Windows AlphaTrade-UsPipeline vérifie toutes les heures à la minute 50. Le calendrier applicatif décide du lancement. Le texte de la notice dit encore 23 h 05. Le minimum de barres est 90 % avec SPY obligatoire, la description affiche 95 %. Il faut générer la notice depuis les valeurs actives.
- [config.yaml](../../../config.yaml#L82) et [profil actif](../../../config.yaml#L156) donnent `gpt_filter_enabled: false`, `p2_p4.enabled: true`, protection mixte active, modèle `model-factory-20261213163023-2320eb`, PAPER et validité des ordres DAY. L’[audit du 12 décembre](../../ml/us_pipeline_audit_20261212.md) décrit un état antérieur. Les performances du lot 2f6a31 ne certifient pas le lot 2320eb.
- La séquence est identique du lundi au vendredi. Barres (1), nettoyage (2), screener (3), cotations (4), calendrier de résultats (5), univers (6), Alpha Scanner (7), agrégation (9), prédiction (10), risque (11), exécution (12). Les étapes 8, 13 et 14 sont absentes de ces deux listes. Une collecte séparée d’opérations sur titres ne prouve pas l’application de ces opérations au compte. La fraîcheur des informations de sentiment doit être vérifiée pour tout futur essai qui en dépend.
- **Sans intervention, le batch peut soumettre automatiquement des ordres PAPER.** [Le contrôle avant l’étape 11](../../../service/forward_pit/us_pipeline.py#L467) appelle l’attente humaine seulement pour le profil Q051 avec filtre LLM activé, et [la sélection](../../../service/q051_paper/human_selection.py#L176) doit effectivement la réclamer. Le profil actif ne demande aucune validation après 10. Les décisions restent soumises aux contrôles de risque, de cohérence des fichiers et de démarrage du watcher. Les étapes 11 et 12 sont répétées pour test1 et test2 après default, avec la sélection commune de 10. [La file des sorties à échéance](../../../service/forward_pit/us_pipeline.py#L257) a un chemin distinct, y compris en cas d’échec du workflow. Un échec ne prouve donc pas l’absence de toute décision de sortie.
- [La sélection](../../../service/q051_paper/pipeline.py#L90) combine le classement d’amplitude Oracle à dix séances, les 10 % de tête de l’univers de référence, puis jusqu’à dix LONG B29, probabilité strictement supérieure à 0,50 et AUC locale de calibration au moins 0,50. Le modèle directionnel utilise 24 variables compactes et cinq de volatilité. Le [pilote](../../../service/q051_paper/pilot.py#L151) partage un compte théorique de 100 000 USD, cinq places et un plafond de 20 % par place. Il projette les achats de la prochaine ouverture aux prix indicatifs de clôture. Les quantités et le risque final sont propres à chaque compte.
- T3 utilise espérance et risque marginal. P1-A réduit la taille selon le recul intrajournalier. [P2](../../../service/q051_paper/virtual_p2.py#L89) combine les rangs de gain, de grande hausse et de stop précoce, module les montants et utilise un tri stable. P4 réduit de moitié la cible lors d’une dégradation conjointe du signal LONG et du rang Oracle sur cinq séances. La [protection mixte](../../../common/mixed_protection.py#L5) se déclenche si le compte recule sur dix séances, perd au moins cinq points face à SPY et compte au moins six stops sur les dix dernières campagnes clôturées. Elle réduit les nouveaux achats à 75 %, allège de moitié les perdantes à l’activation et peut tenter un rachat à la désactivation. [Traitement par compte](../../../service/q051_paper/mixed.py).
- Pour le changement d’année, les poids d’espérance 2026 et 2027 correspondent au manifeste et les deux fichiers externes P2 aux empreintes attendues. J’ai compté 1 721 fichiers LONG 2026 et 1 621 pour 2027 dans le lot actif. Vérifier la couverture effective sur les premiers univers 2027. Le nombre de fichiers ne mesure pas directement le nombre de candidats servis.

### Reconstitution de la nuit du 21 au 22 décembre

[Plan](../../../artifacts/operations/us_pipeline/us_pipeline-20261221225003-d5cd80c6/plan.json) · [journal](../../../log/batch/us_pipeline.txt#L7049) · [sélection](../../../artifacts/q051_paper/q051-d6ddce643e134934bf2341df1daf622f/selection.json) · [état du pilote](../../../artifacts/q051_paper/pilot-p2-p4-v1/2026-12-21.json).

Début 23 h 50, fin 03 h 17 Paris, soit 3 h 27 et 15 passages terminés sur 15. Les durées approximatives entre débuts successifs sont de 35 minutes pour les barres, 35 pour le nettoyage, 29 pour les cotations, 38 pour les résultats, 55 pour Alpha Scanner et 11 pour la prédiction. Avant d’optimiser l’inférence, mesurer les appels fournisseur, le temps SQL et les fichiers intermédiaires des cinq premières étapes coûteuses. Un incident de notification SMTP apparaît dans le journal. Séparer le statut de notification du statut métier.

| Filtre | Nombre | Lecture |
|---|---:|---|
| Univers initial | 1 790 | 64 exclus du périmètre négociable |
| Actifs négociables | 1 726 | 95 sans prédiction couverte |
| Prédictions couvertes | 1 631 | 94,50 %, minimum 1 606 à 93 %, marge de 25 titres |
| Pool Oracle | 179 | 1 452 hors pool |
| Avant pilote | 10 | 169 autres hors top ou branche manquante |
| Achats proposés | 0 | 10 lignes PILOT_NOT_SELECTED |
| Cibles de risque | 0 sur chaque compte | Aucun ajustement mixte ni ordre de la file à échéance signalé pour ce passage |

Les cinq places sont occupées par PLAB, NAVI, GTM, ZS et NET, issus de la décision du 18 et comptabilisés le 21 dans le pilote. Trois candidats sont déjà présents. Les sept autres sont GLW, AGNT, SANM, PRIM, TER, ASX et STX. Aucun nouveau siège disponible dans la projection et aucune exclusion spécifique enregistrée. Le [livre du pilote](../../../backtesting/winner_pilot_book.py#L133) traite les sorties avant le plafond de places. La trésorerie théorique est de −15,97 USD après frais, pour une valeur de 102 922,64 USD. Ces chiffres décrivent le pilote virtuel. Une différence de remplissage avec un compte PAPER peut durer plusieurs séances.

**Amélioration de diagnostic** — distinguer dans l’IHM « déjà détenu », « capacité épuisée », « liquidités insuffisantes », « quantité arrondie à zéro », « rejet risque » et « ordre non exécuté ». Réconcilier par compte et par séance la cible, la quantité soumise, la quantité exécutée et la position effective. Conserver un reçu explicite à zéro cible.

## 2. Exploitation et qualité des données

### Ce que montrent les exécutions

Relevé de `pit_collection_runs` du 1er décembre au 22 décembre vers 13 h 10 UTC. Les lignes incluent des reprises et n’équivalent pas à des journées indépendantes. Les décomptes s’appliquent à cette base locale. Des journaux antérieurs existent ailleurs dans le projet.

| Traitement | État observé | Conséquence pour la recherche |
|---|---|---|
| us_pipeline | 20/12 UTC à 17 h 25, 4/15 en échec. À 20 h 40, 0/11 en échec. À 22 h 16, 11/11 terminés. Le 21 à 22 h 50, 15/15 terminés. | Les [deux erreurs](../../../log/batch/us_pipeline.txt#L6802) concernent l’étape 5. Une reprise réussie reste rattachée à sa séance. |
| daily_bars_sync, public_macro_snapshot_sync, borrow_status_snapshot | 15, 13 et 14 passages terminés | Sources utilisables après vérification de la disponibilité par ligne et de l’identité du titre. |
| oracle_opening_window_sync | 13 terminés, 1 échec | Contrôler les fenêtres manquantes avant de comparer les horaires. |
| oracle_options_indicative_snapshot | 12 terminés avec avertissements, 3 échecs et 1 ligne RUNNING du 16 | Aucun passage enregistré le 18 dans cette base. Vérifier la dernière réception par titre et la ligne ancienne avant reprise. |
| options_delayed_bars_sync | 13 avec avertissements et une ligne RUNNING du 9 | Une barre retardée ne constitue pas un prix exécutable à l’instant du signal. |
| sec_edgar_incremental | 15 avec avertissements, cumul failed_count de 662 | Vérifier les dates de dépôt, réception et publication des éventuelles corrections. |
| security_master_snapshot | 3 terminés, 12 avec avertissements | Conserver une table datée des identités, des changements de ticker, des absences et des retraits. |
| eodhd_consensus_snapshot et eodhd_ipo_calendar_sync | 35 échecs chacun, derniers succès les 10 et 11 novembre. HTTP 401 sur les deux derniers appels consultés. | Contrôler l’authentification et les accès aux endpoints avant d’utiliser les révisions d’analystes ou IPO. |
| market_cap_sync | 6 échecs, dernier succès le 13 novembre. Dernier diagnostic de couverture composite 0 % pour un minimum de 50 %. | Suspendre les découpages par taille fraîche et par rotation du flottant tant que la disponibilité n’est pas démontrée. |

Le [circuit de sécurité HTTP](../../../service/_http_retry.py#L75) rejette localement les requêtes pendant le délai après des erreurs. L’exception seule ne permet pas de trancher entre quota, indisponibilité et transport. La [boucle des résultats](../../../dataIntegrityEngine/sync_earnings_calendar.py#L412) capture les erreurs par titre, enregistre les réussites par lot et conserve le signet des échecs. Un circuit ouvert peut ainsi produire de nombreuses traces secondaires. Proposer une seule attente bornée et interruptible par hôte, puis une requête de contrôle, avec reprise limitée aux titres restants. Journaliser la première erreur expurgée et distinguer refus locaux, réponses HTTP et délais. Tester aussi l’arrêt propre et l’absence de doublons. Conserver l’arrêt de la chaîne si les conditions de succès ne sont pas remplies.

### P5 est bloqué avant de produire une mesure prospective

1. **Windows** — AlphaTrade-P5-Forward-20261214 était prête, dernier lancement à 11 h 15 le 22, retour 2147942402 (0x80070002). La tâche vise `F:\projets\.venv\Scripts\pythonw.exe` et le dossier `F:\projets`. L’exécutable visé est introuvable. Celui sous E: existe. Le [journal du lanceur](../../../artifacts/research/us_p5_forward/20261213-v1/launcher.log) s’arrête le 20. Le booléen `p5_forward_enabled` est vrai.
2. **Intégrité** — le [protocole](../../../artifacts/research/us_p5_forward/20261213-v1/forward/protocol.json) fige quatre fichiers. Leurs empreintes brutes divergent toutes, les quatre correspondent après conversion CRLF vers LF en mémoire. [Détail des empreintes](gel_p5.csv). Le [contrôle](../../../scripts/research/us_p5_forward.py#L29) utilise les octets bruts avant la boucle de traitement. Un changement de chemin seul laisserait cet obstacle. Restaurer les octets gelés dans un environnement isolé pour reproduire v1. Conserver le manifeste original.
3. **Comparabilité** — [P5 v1](../../../scripts/research/us_p5_inputs.py#L48) attend le lot 2f6a31 et compare T3, P1-A, P1-B. La source actuelle emploie 2320eb. Le [bilan](../../../artifacts/research/us_p5_forward/20261213-v1/forward/summary.json) reste au 13 décembre, en attente du 14, zéro séance. Une v2 doit explicitement figer 2320eb, P2 brut + P4 avec et sans mixte et P1-A. Garder les décisions manquées comme manquantes. Les reconstitutions ultérieures sont des rejeux.
4. **Recette suggérée** — vérifier le lanceur dans son répertoire attendu, contrôler les empreintes, enregistrer une décision avant ouverture, puis la valoriser après clôture. Alerter si l’horodatage du bilan et le nombre de séances n’avancent pas pendant deux séances attendues. Un code Windows zéro en dehors du créneau métier ne suffit pas.

### Détecteur LONG indépendant

Le [détecteur](../../ml/detecteur_long_us.md) utilise qualité 15 %, rebond 35 %, maîtrise du risque 35 %, contexte 15 %. Les variables communes de taux et largeur de marché affectent le seuil de sélection, sans changer directement le classement relatif du jour. Le 21 et le 22, deux abstentions pour couverture. Le [manifeste du 22](../../../artifacts/research/long-us-v1-matin/prospectif/2026-12-22/manifest.json) recense 1 635 titres de prix, 1 548 liquides et des couvertures de volatilité implicite (IV) de 272, 0 et 1 262 titres les 17, 18 et 21. Les trois observations sont requises avant la coupure de 06 h 10 Paris. L’intersection est vide. Conserver l’abstention et son horodatage.

Sur les 50 sélections rétrospectives du 21 septembre au 3 décembre, le score complet produit +0,60 % à dix séances, contre +0,94 % pour IV avec repli et −0,67 % pour l’univers. Hors octobre, le score perd 0,87 %, IV avec repli perd 0,29 %. Qualité fondamentale exploitable sur 64 lignes parmi 35 114. La valeur neutre de remplacement masque une dimension presque absente. Publier le nombre de composantes observées et un témoin sur couverture identique. Ce détecteur sort à la clôture de la dixième séance, avec son propre coût. Pour le confronter à B29, rejouer les deux avec la même entrée, le même stop et la même sortie.

### Contrôles automatisés

Sur les 238 tests ciblés, 231 réussites au premier passage. Quatre échecs proviennent du contexte TLS bloqué par le bac à sable. Le fichier des tests de synchronisation des résultats repasse intégralement, 5/5, avec l’accès local nécessaire. Bilan dédoublonné **235 réussites, 3 échecs** dans [test_us_batch_schedules.py](../../../tests/test_us_batch_schedules.py).

- Le budget des batchs actifs omet us_watcher_services. Une tâche horaire de séance mérite une catégorie distincte de la fenêtre nocturne.
- La reprise de security_master_snapshot à 06 h 50 plus 45 minutes de marge donne 07 h 35 pour une limite testée à 07 h. C’est un risque de dépassement théorique. Le détecteur de 06 h 15 ne peut déjà pas dépendre de cette reprise du même matin.
- Les minutes attendues proviennent d’un relevé d’octobre. Les déclencheurs Windows lus le 22 correspondent notamment à :30 pour MarketCap, :50 pour SecurityMaster, :15 et :25 pour BorrowStatus, :30 pour OracleOpeningWindow et :15 et :50 pour OptionContractAdjustment. Actualiser le contrat d’installation et en vérifier la dérive automatiquement.

## 3. Ce que les expériences antérieures ont déjà appris

Les études portent généralement sur le 4 janvier 2021 au 1er octobre 2026. Vérifier le contrat de chaque famille. Les signaux se chevauchent sur dix séances et les portefeuilles ont une capacité limitée. Un gain moyen par signal, un rendement cumulé et une baisse maximale depuis un sommet (DD) répondent à trois questions différentes.

| Famille | Résultat et décision |
|---|---|
| [Oracle et B29](../../ml/experiences_done.md#L10263) | L’amplitude progresse de 8,03 à 10,15 % entre quartiles extrêmes du score Oracle, le taux gagnant baisse de 41,11 à 29,45 %. La corrélation de rang directionnelle est proche de zéro. Un score Oracle élevé renseigne surtout sur l’amplitude. |
| [Chevauchement des labels](../../backtesting/protocole_b_chevauchement_labels_20261215.md) | CONTROL +0,336 %, N10 +0,287 %, LEAF200 +0,195 %, ABSNET +0,287 % par signal qualifié. Aucune variante promue seule. L’accord conditionnel entre leurs sélections est étudié plus bas. |
| [Espérance et risque marginal](../../backtesting/us_b_marginal_20261213.md), [capital](../../backtesting/us_b_marginal_capital_20261213.md), [allocation](../../backtesting/us_b_allocation_20261213.md) | T3 est un témoin utile. Les limites de capital, les arrondis et la séquence des achats modifient fortement les trajectoires. Répliquer au capital des comptes et à plusieurs tailles. |
| [Maintien ou vente](../../backtesting/us_hold_exit_20261213.md), [chute nocturne](../../backtesting/us_p4_overnight_20261213.md) | Une sortie quotidienne peut relever le taux gagnant en amputant les hausses. Les quatre règles nocturnes réduisent le rendement à 4 000 USD. Un nouveau veto binaire de volatilité a peu de priorité. |
| [Exécution](../../backtesting/us_t3_p4_execution_20261213.md), [coûts variables](../../backtesting/us_p5_execution_costs_20261214.md) | L’entrée de P1-A à 9 h 45 New York a déjà été testée. Mesurer maintenant les écarts entre ouverture de référence, prix théorique et prix reçu sur les mêmes décisions. |
| [P2 conjoint](../../backtesting/us_p2_joint_20261214.md), [dégradation P4](../../backtesting/us_p4_signal_decay_20261214.md), [croisement](../../backtesting/us_pilot_cross_20261214.md) | 48 combinaisons × 15 scénarios = 720 simulations, puis 96 permutations. À 4 000 USD et 8 pb, P2 brut + P4 sans mixte +288,55 %, DD −23,88 %, contre P1-A +231,50 %, DD −27,33 %. En 2026 partiel, +1,08 % contre +26,07 %. |
| [MAX, Grossman-Zhou et volatilité](../../ml/experiences_done.md#L10131) | Zéro amélioration du rendement sur 80 essais MAX, zéro sur 140 Grossman-Zhou, 1 sur 120 variantes de ciblage de volatilité. [Kelly](../../backtesting/us_p6_kelly_20261213.md) et [CDaR](../../backtesting/us_p5_cdar_20261213.md) sont également documentés. |
| [Résultats d’entreprise](../../ml/experiences_done.md#L10187) | Éviter les annonces ou les placer en tête a coûté cher. La majoration près des publications améliore le gain dans 20 cas sur 20 mais aggrave le DD de crise dans les 20. 22 placebos sur 300 égalent ou dépassent la majoration testée. Toujours inclure un placebo à exposition comparable. |
| [Multiplicité](../../ml/experiences_done.md#L10227) | Sur 281 courbes distinctes, environ 94 essais indépendants équivalents selon l’étude. Sharpe de 1,07 pour P2 brut + P4. Indicateur de Sharpe déflaté à 70,6 % avec 94 essais, 59,5 % avec 281. Preuve insuffisante pour conclure à un avantage robuste. |

## 4. Recalculs réalisés pour cet audit

### A. Réconcilier deux estimations du gain de B29

Le [diagnostic du 14 décembre](../../../artifacts/research/us_b_model_diagnostic/20261214-v1/diagnostic_modeles.py#L10) fixe la perte à 5 % dès qu’un plus bas touche le stop, puis retranche 16 points de base (pb). Le [label de référence](../../../modelFactory/oracle_path/directional.py#L156) retient le plus faible du stop et de l’ouverture au premier franchissement, puis applique 8 pb sur chacune des jambes. Dans les deux cas, entrée à l’ouverture J+1 et sortie à l’ouverture J+11 si le stop n’a pas été touché. Les deux calculs sont journaliers.

| Mesure | Observations | Moyenne nette |
|---|---:|---:|
| Ancien diagnostic simplifié | 10 392 | +0,623 % |
| Lignes du diagnostic absentes du jeu qualifié | 338 | +2,543 % |
| Même population, calcul simplifié | 10 054 | +0,558 % |
| Même population, calcul avec ouvertures et frais par côté | 10 054 | +0,336 % |
| Dont premier franchissement à l’ouverture sous le stop | 727 | −8,205 % |
| Dont stops sans ouverture sous le seuil | 5 222 | −5,152 % |
| Dont sorties sans stop | 4 105 | +8,831 % |

Le changement de population explique environ 6,5 pb de l’écart initial. À population constante, l’écart vaut **22,18 pb**, dont **22,08 pb** imputables au franchissement à l’ouverture. Sur les seules 727 occurrences, le surcoût moyen est 305,36 pb. Le signe du rendement ne change pour aucune ligne commune. Un contrôle limité au taux de réussite passerait à côté de cette erreur de mesure.

J’ai recalculé la première séance de franchissement depuis les matrices historiques open et low. Le calcul corrigé reproduit les 10 054 labels à moins d’un pb. [Rapprochement](rapprochement.csv) · [décomposition](gaps.csv). Les 338 absences doivent être qualifiées avant d’extrapoler. Les deux calculs restent des conventions de simulation. Le carnet, le temps de déclenchement et les remplissages réels peuvent créer d’autres écarts.

### B. Les variantes rejetées ensemble apportent-elles une information ?

L’idée rejoint la question du désaccord entre classifieurs étudiée par [Marx, Calmon et Ustun, ICML 2020](https://proceedings.mlr.press/v119/marx20a.html). L’article ne démontre aucun effet boursier. Ici, seul compte le fait de retrouver le même titre à la même date dans une sélection. On part des 10 492 signaux CONTROL, dont 10 054 avec rendement qualifié. Les trois autres sélections sont N10 (dix sous-modèles espacés), LEAF200 (feuilles élargies) et ABSNET (pondération par amplitude nette). Elles partagent des données et ne sont pas indépendantes.

| Autres variantes qui retiennent le titre | Nombre | Gain moyen net | Gagnants | Gain ≥ 15 % | Ouverture sous stop |
|---:|---:|---:|---:|---:|---:|
| 0 | 2 038 | +0,208 % | 35,33 % | 7,80 % | 6,87 % |
| 1 | 2 690 | +0,218 % | 35,17 % | 7,70 % | 7,36 % |
| 2 | 2 518 | −0,127 % | 33,36 % | 7,74 % | 8,42 % |
| 3, soit unanimité des quatre | 2 808 | **+0,958 %** | 37,71 % | **10,47 %** | 6,30 % |

- **Pas de progression régulière.** Le premier contraste, au moins deux votes supplémentaires contre zéro ou un, donne +0,382 point par date commune sur 1 220 dates. Intervalle descriptif à 95 % [−0,130, +0,909] par blocs de 20 séances. L’écart est quasi nul en 2025 et négatif en 2022.
- **Unanimité repérée après lecture du tableau.** Sur 1 053 dates avec les deux groupes, unanimité moins reste donne +1,031 point en moyenne par date, intervalle descriptif [+0,324, +1,751]. Le seuil a été choisi après examen. Cet intervalle ne corrige ni cette sélection ni les recherches antérieures. Le test doit être répliqué sur des dates vierges.
- **Ajustement descriptif.** Régression du rendement sur l’unanimité avec effets fixes date et titre et contrôles linéaires du rang Oracle, du rang LONG, du score LONG et de l’AUC. Coefficient +0,773 point. En retirant successivement chaque année, il varie entre +0,314 sans 2024 et +1,427 sans 2025. Les contrôles sont estimés sur l’ensemble de chaque échantillon. Ils ne constituent pas une règle d’achat utilisable à la date du signal.
- **Dépendance aux grandes hausses.** Quand on retire a posteriori le meilleur 1 % des observations, la moyenne de CONTROL tombe à −0,054 % et celle du groupe unanime reste à +0,568 %. En retirant les meilleurs 5 %, même l’unanimité passe à −0,468 %. Ce stress asymétrique mesure la dépendance aux meilleurs cas. Il serait impossible de prévoir lesquels supprimer.

[Signaux](signaux.csv) · [grands gains et ouvertures](queues_votes.csv) · [effet annuel du premier contraste](accord_annuel.csv) · [régression de sensibilité](sensibilite.csv) · [intervalles](blocs.csv). Les intervalles proviennent de 5 000 rééchantillonnages circulaires par blocs de 10, 20 et 40 dates dans le calendrier des 1 443 dates du pool, graine 20261222. Les symboles d’une même date restent ensemble. Les dates sans paire occupent leur place et ne contribuent pas à la moyenne. Les moyennes par signal donnent un poids supérieur aux jours où il y a plus de candidats. L’année 2020 comporte uniquement la date du 31 décembre pour le premier contraste.

### C. Prix de la protection et sensibilité aux égalités

**Protection mixte.** Dans la [même campagne de simulation](protection.csv), sur les cinq capitaux de 2 000 à 10 000 USD et deux hypothèses de frais, le DD intraday s’améliore dans 10 cas sur 10, entre 0,74 et 2,24 points. Le rendement cumulé recule dans les 10, entre 0,30 et 13,76 points. Ces dix scénarios partagent les mêmes marchés.

| 4 000 USD | Gain cumulé sans mixte | Avec mixte | DD intraday sans mixte | Avec mixte |
|---|---:|---:|---:|---:|
| 8 pb par côté | +288,45 % | +279,02 % | −23,87 % | −22,61 % |
| 18 pb par côté | +179,49 % | +170,08 % | −27,78 % | −25,54 % |

À 4 000 USD, le passage de 8 à 18 pb par côté réduit le résultat cumulé mixte d’environ 109 points. Il faut mesurer les coûts effectivement subis. Le tableau compare deux colonnes du même moteur. La grille de croisement produit un témoin légèrement différent à +288,55 %. Éviter de soustraire des résultats issus de deux moteurs.

**Égalités de rang.** Les [24 permutations au sein de chaque profil](permutations.csv) font passer P2 brut + P4 sans mixte de +146,91 % à +346,40 %, médiane +219,04 %, contre +288,55 % en ordre de référence. Trois permutations dépassent ce rendement et trois connaissent un DD pire que −30 %, jusqu’à −34,66 %. P1-B avec rang P2 et P4 reste dans la limite dans ces 24 permutations, avec une médiane de +163,27 %. Ce sont des sensibilités au choix des titres, sans interprétation en probabilité de perte future. [Détail des coûts du croisement](couts.csv).

## 5. Programme de recherche proposé

Nouvelle hypothèse signifie ici qu’aucun test identique n’a été retrouvé dans les familles examinées. Les publications motivent les mécanismes. Les seuils de travail ci-dessous sont des propositions à figer avant les simulations.

### E1 — Départager les égalités P2 par unanimité

**À tester en premier.** Reconstituer les quatre classements sur les mêmes données disponibles à J. Au dernier rang achetable, seulement si le score combiné est exactement égal, donner priorité au candidat unanime. Conserver l’ordre courant en cas de nouvelle égalité, de modèle absent ou de candidat unique. Garder les tailles, les stops, les exclusions, la protection mixte et les cinq places. Le score de vote ne sert jamais à supprimer tout un panier.

Comparer à l’ordre de référence et à 100 permutations du seul groupe à égalité, tirages figés. Rejouer chaque portefeuille intégralement, car la place attribuée change les jours suivants. Mesurer la fréquence des décisions réellement modifiées, la part des grands gagnants conservés, les rendements journaliers nets et le pire DD. Si les quatre modèles ne sont pas calculables et horodatés avant la décision, aucun vote prospectif. Avec moins de 50 décisions modifiées, conclure « information insuffisante » et poursuivre l’observation sans élargir le seuil. Abandonner si le gain disparaît à 18 pb ou si la dispersion augmente sans amélioration nette.

### E2 — Mesurer le prix d’une place occupée

Les travaux de [Gârleanu et Pedersen chez AQR](https://www.aqr.com/Insights/Research/Journal-Article/Dynamic-Trading-With-Predictable-Returns-and-Transactions-Costs) relient la durée de l’information aux coûts. [Novy-Marx et Velikov](https://www.nber.org/papers/w20721) évaluent des seuils différents pour acheter et conserver. Le [travail de Boyd et collaborateurs à Stanford](https://web.stanford.edu/~boyd/papers/cvx_portfolio.html) motive une comparaison entre décisions successives sous contraintes. Notre problème à cinq places exige de simuler explicitement les quantités entières.

1. Quand les cinq places restent occupées après les sorties prévues, enregistrer le meilleur candidat inédit et la position dont la durée résiduelle est la plus courte. Départager par l’ordre figé. Créer une copie du livre qui remplace uniquement cette position à la prochaine ouverture, tous frais compris. Conserver l’autre livre intact.
2. Comparer les deux valeurs dix séances plus tard à capital identique, y compris les futures occasions manquées, les coûts des ventes et les changements de protection. Les copies indépendantes mesurent un coût d’opportunité, elles ne s’additionnent pas en un portefeuille.
3. Seulement si l’écart net est positif et reproductible, entraîner sur les périodes passées un modèle simple de différence de valeur sur le même horizon. Autoriser en simulation continue un remplacement maximum par jour si l’écart brut prévu dépasse les frais supplémentaires plus un tampon de 20 pb. Comparer à l’absence de rotation et au remplacement aléatoire de même fréquence. Arrêter si les frais ou l’amputation des grandes hausses absorbent l’avantage.

### E3 — Estimer séparément le coût d’un gap et le potentiel de forte hausse

Le test nocturne antérieur visait une baisse de plus de 5 %. Ici la cible est le **dépassement du stop réellement touché**. Une petite baisse nocturne suffit si le cours était déjà près du seuil. Estimer, à l’entrée, la probabilité d’un tel dépassement et sa sévérité conditionnelle, ainsi que la probabilité d’un gain net d’au moins 15 %. Utiliser la dispersion des ouvertures sur 20 séances, le repli relatif au secteur sur cinq séances, l’évolution de l’IV si disponible et les événements publiés avant la coupure. Garder un témoin fondé uniquement sur les prix.

Évaluer sur toutes les observations par score de Brier pour les événements et perte quantile pour la sévérité, avec séparation des deux queues inspirée de [Gneiting et Ranjan](https://www.tandfonline.com/doi/abs/10.1198/jbes.2010.08110). Mesurer la calibration par année. Ne pas retrancher deux fois le coût des gaps si l’espérance existante a déjà été entraînée sur les rendements corrigés. Un premier essai remplace uniquement la prévision de gain par une décomposition cohérente de la même espérance. Abandon si les scores hors échantillon ou la capture des grands gains se dégradent.

### E4 — Distinguer rebond rapide et rebond persistant dans le détecteur indépendant

[Dai, Medhat, Novy-Marx et Rizova](https://www.nber.org/papers/w30917) associent la volatilité élevée à des retournements initiaux plus rapides et une faible rotation des titres à des retournements plus persistants. Cela donne une question précise pour le score qui favorise déjà les replis et une IV faible.

À repli sectoriel comparable sur cinq séances, croiser volatilité réalisée à 20 jours et rotation moyenne à 20 jours, de part et d’autre des médianes de chaque séance. Rotation = volume en actions divisé par les actions en circulation connues à la date. Si le dénominateur est indisponible, suspendre ce volet. Une surprise de volume serait une hypothèse distincte. Comparer J+1 à J+3 puis J+3 à J+10, avec IV + repli comme témoin sur les mêmes titres. Tester d’abord la différence de vitesse de rebond. Sans variation stable selon l’horizon, ne pas introduire de règle de sortie.

### E5 — Suivre l’écart d’IV entre calls et puts comparables

[Cremers et Weinbaum](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/deviations-from-putcall-parity-and-stock-return-predictability/D9BA8F97580328AAFD7988B092FE5D50) étudient les écarts entre options appariées. Le détecteur actuel moyenne les deux côtés. Les précédents [essais sur les volumes](../../../scripts/research/alpaca_options_historical_volume_test.py) utilisent une autre mesure.

Sur des contrats de même sous-jacent, échéance, prix d’exercice et multiplicateur, appariés au même instant de collecte, calculer IV call moins IV put. Conserver les échéances de 7 à 25 jours et les strikes à moins de 5 % du spot. Mesurer la variation sur trois relevés à paire constante. Rejeter contrats ajustés ambigus, cotations périmées, spreads non mesurables ou paires incomplètes. Apparier par IV moyenne, secteur et repli. Évaluer le supplément de classement face à IV + repli sur la même couverture. Les données indicatives ne permettent pas d’inférer un arbitrage exécutable. Si moins de 50 titres sont appariables ou si les métadonnées manquent, consigner une abstention. Reporter cette piste tant que la fiabilité des captures n’est pas établie.

## 6. Protocole commun et ordre des travaux

- **Jours 1 à 3 proposés** — qualifier les collectes, l’écart pilote/comptes, les journées manquantes et l’environnement P5. Créer un manifeste par expérience avec horodatage, version de code, paramètres, seuils d’arrêt et empreintes des données. Distinguer données observées en temps utile et reconstructions.
- **Première semaine** — produire la mesure des places d’E2 et la fréquence des égalités d’E1 avant tout entraînement. Rapprocher les gains des moteurs sur les mêmes dates. Vérifier la répartition des absences par secteur, volatilité et liquidité. Ne jamais transformer une absence en rendement nul.
- **Validation historique** — apprentissage chronologique avec date de disponibilité du label antérieure à la frontière, purge des positions non échues, calibrage séparé, puis prédictions hors apprentissage. Univers en vigueur à chaque date avec titres retirés et événements connus alors. Si les archives ne le permettent pas, marquer la simulation rétrospective. La recherche passée a déjà utilisé 2021 à octobre 2026. Aucune date consultée pendant la conception ne devient un test vierge.
- **Portefeuille** — compte de référence 4 000 USD, contrôle de 2 000 à 10 000 et reproduction des montants PAPER observés si possible. Frais fixes de 8 et 18 pb par côté, puis frais variables. Même calendrier, même capital, taille entière, liquidités, stop 5 % avec gaps, sortie open J+11. Mesurer la couverture cinq minutes et l’écart avec le repli journalier. Publier DD aux clôtures et intraday séparément. Distinguer prix de SPY et indice avec dividendes.
- **Décision statistique** — métrique primaire pour E1 et E2, différence moyenne des rendements journaliers nets du portefeuille contre le témoin actif sur toutes les séances. Rapporter aussi exposition, rotations, drawdown, pertes extrêmes, frais, proportion des 15 % de gain ou plus capturée et résultat annuel. Une fois la famille de variantes figée, utiliser un test global de supériorité de type [Hansen SPA](https://www.tandfonline.com/doi/abs/10.1198/073500105000000063) sur les écarts journaliers avec rééchantillonnage adapté à la dépendance temporelle. Contrôler ensuite les comparaisons individuelles prévues par Holm à 5 %. Les intervalles de la section 4 sont exploratoires. Aucun test SPA n’a été réalisé dans cet audit.
- **Prospectif** — premier bilan opérationnel à 60 séances, contrôle statistique prévu à 252 séances avec au moins 50 décisions distinctes modifiées pour E1 ou E2. Ces horizons proposés ne garantissent pas la puissance. En cas d’échantillon insuffisant, rester en observation. Exiger une amélioration nette à 8 et 18 pb, une preuve statistique ajustée, un DD intraday inférieur à 30 % en valeur absolue et au plus deux points de dégradation face au témoin. Une promotion éventuelle relève d’une décision distincte.

## Reproduire et vérifier

Depuis la racine du dépôt, cette commande lit les archives locales et réécrit uniquement les CSV de ce dossier. Le [script](../../../scripts/research/us_pipeline_recherche_20261222.py) vérifie les quatre effectifs et gains publiés, les clés uniques, les franchissements de stop et le calendrier. Les archives volumineuses peuvent être absentes d’un clone Git. [Empreintes des sources](sources.csv) et [empreintes P5](gel_p5.csv).

```powershell
.\.venv\Scripts\python.exe scripts/research/us_pipeline_recherche_20261222.py
```

Commande de contrôle des douze fichiers de tests, distincte du script de recherche.

```powershell
.\.venv\Scripts\python.exe -m pytest --no-cov -o addopts="" -q --tb=short tests/test_us_pipeline_batch.py tests/test_us_pipeline_gpt_config.py tests/test_us_batch_schedules.py tests/test_long_us_experimental.py tests/test_q051_paper_profile.py tests/test_us_pipeline_multi_account.py tests/test_us_pipeline_horizon_queue.py tests/test_us_pipeline_llm.py tests/test_us_pipeline_watcher_startup.py tests/test_sync_earnings_calendar.py tests/test_us_p5_forward.py tests/test_us_p5_launcher.py
```

La requête d’inventaire peut être reproduite dans une transaction en lecture seule. La base évolue et certains statuts anciens peuvent avoir changé.

```sql
SELECT batch_name, status, COUNT(*) AS passages, MAX(started_at) AS dernier,
       SUM(failed_count) AS echecs_declares
FROM pit_collection_runs
WHERE started_at >= '2026-12-01' AND started_at < '2026-12-22 13:10:00'
GROUP BY batch_name, status
ORDER BY dernier DESC;
```
