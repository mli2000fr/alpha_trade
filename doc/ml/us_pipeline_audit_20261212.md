# Audit approfondi de us_pipeline — Oracle, LONG per-symbol, GPT et drawdown

Audit du 12 décembre 2026, heure de Paris. Recherche et vérifications en lecture seule ; aucun modèle, réglage de production, ordre ou table SQL modifié. Aucun appel GPT payant lancé. Les fichiers créés sont des éléments d'audit.

## 1. Conclusion et ordre de travail

Oracle conserve un pouvoir de sélection de l'amplitude dans ses archives causales. Le point faible vérifié est la qualité du score LONG **après** cette sélection, puis la concentration des pertes du portefeuille. Davantage de variables, un entraînement plus récent ou davantage de tokens GPT ne corrigent pas automatiquement ces problèmes.

Ordre recommandé :

1. Requalifier les données réellement utilisées pour les features, les labels et les prix d'exécution ; rétablir les collectes factuelles manquantes et rapprocher décisions, ordres et remplissages.
2. Séparer calibration et qualification des branches LONG ; mesurer le classement dans les candidats Oracle et non seulement dans l'univers entier.
3. Tester un portefeuille à deux poches fixes B / Q051 protégé, sans prédire les moments de bascule.
4. Évaluer prospectivement GPT v12 et, séparément, un extracteur des changements matériels entre documents SEC comparables.
5. Ensuite seulement, challenger directionnel mutualisé sur le contrat SL5/open11 et corridor de risque sur les positions déjà détenues.

Toutes ces propositions restent des hypothèses. Les années 2021–2026 ont déjà été largement examinées ; elles ne constituent plus une validation indépendante d'une nouvelle décision prise aujourd'hui.

## 2. Parcours réellement configuré

Sources : [config.yaml](../../config.yaml), [profil B](../../config/strategies/q051_b_reference.json), [résolution du profil](../../common/q051_paper.py), [filtre GPT](../../service/q051_paper/probability_filter.py).

| Élément | État observé |
|---|---|
| Modèle actif | `model-factory-20261118172104-2f6a31` |
| Oracle | H10, 173 variables, univers du modèle de 1 790 titres |
| Candidats Oracle | TOP10 %, soit 179 titres avant les contrôles de disponibilité |
| Direction | Jusqu'à TOP10 LONG per-symbol, score >0,50 et AUC de calibration ≥0,50 |
| Variables directionnelles | 29 : compact24 + cinq mesures de volatilité inhabituelle, dit « B » |
| Anti-SL | Modèles présents, mais `apply_anti_sl: false` dans le parcours quotidien |
| GPT | Activé après cette sélection ; recherche Web et données locales qualifiées ; validation humaine requise |
| Preuves partielles GPT | Choix humain autorisé ; identité, intégrité, péremption et risque restent contrôlés |
| Position | Complète, actions entières, minimum 50 USD |
| Sizing | Risque 1,25 % par entrée, poids maximal 20 %, vingt positions |
| Exposition | Plafond des nouveaux achats LONG 1× ; capacité margin 2× |
| Protection du titre | SL fixe 5 %, sans TP, trailing ni renforcement |
| Confirmation | Aucune confirmation 5 minutes |
| Horizon | Dix séances de détention, sortie préparée pour open11 |
| Validité des ordres | DAY pour les nouvelles entrées et sorties ; les anciennes campagnes conservent leur contrat figé |
| Vol20 / régime SPY | Désactivés dans B témoin |
| B4 / DD15 | Non évalués par ce profil |
| Facteurs / corrélation / limites sectorielles | Désactivés dans le profil B |
| Concentration temporelle | Dix entrées par titre sur 90 jours calendaires ; trois pertes consécutives déclenchent une exclusion de 90 jours |

Le champ JSON `max_portfolio_drawdown_pct: 0.15` demeure pour la traçabilité, mais le profil emploie explicitement un contrôleur de drawdown inactif et `force_close_on_breaker=False`. **Il n'existe donc pas un plafond DD15 actif dans ce parcours B.**

Les replays annuels historiques et le batch réel ne sont pas strictement identiques : modèles annuels causaux distincts dans les replays, modèle courant en production, GPT et choix humain supplémentaires, exécutions DAY pouvant arriver après l'ouverture, aléas de collecte et de watcher. Le rendement du témoin historique ne peut être attribué automatiquement au batch quotidien.

## 3. Oracle : avantage d'amplitude documenté, sans garantie LONG

Source : [rapport du modèle actif](../../artifacts/models/model-factory-20261118172104-2f6a31/oracle_path/report.json). Résumé reproductible : [métriques Oracle](../../artifacts/research/us_pipeline_deep_audit/20261212-v1/oracle_metrics.json).

Le label Oracle vise les 20 % de titres ayant la plus grande excursion absolue entre J+1 et J+H, depuis la clôture ajustée J. Il ne prédit pas directement le signe, la réussite SL5, ni une amplitude intégralement capturable depuis l'ouverture J+1.

Sur dix fenêtres de test causales archivées, du 2 juillet 2021 au 24 juillet 2026 :

| Mesure Oracle H10 | Résultat |
|---|---:|
| Dates / lignes OOF | 1 260 / 2 247 233 |
| AUC globale d'amplitude | 0,7949 |
| Vrais extrêmes parmi le TOP10 % prédit | 59,31 % |
| Prévalence de ces extrêmes dans l'univers | 20,01 % |
| Enrichissement | 2,96× |
| Part des vrais extrêmes capturée dans ce TOP10 % | 29,67 % |
| Excursion absolue maximale moyenne, TOP10 % | 14,70 % |
| Même excursion, univers | 8,55 % |

L'AUC des dix fenêtres varie d'environ 0,762 à 0,827 ; la précision du TOP10 % varie de 53,19 % à 68,21 %. L'enrichissement n'est donc pas limité à un seul fold. Ces résultats viennent toutefois d'un univers statique rétrospectif et des données d'entraînement archivées, non d'une certification complète des prix ou du survivorship.

Un diagnostic distinct de 2026 sur les candidats TOP179 mesure une excursion moyenne d'environ 17,12 % depuis J et 16,82 % depuis l'ouverture J+1. Il ne soutient pas l'explication selon laquelle l'Oracle ne capterait que des gaps déjà consommés avant l'achat. Ce sont des amplitudes rétrospectives, pas des rendements avec SL et frais.

Conséquence : conserver Oracle comme témoin d'amplitude et mesurer sa stabilité ; ne pas lui attribuer la probabilité de réussite LONG. Un titre très volatil peut atteindre une forte hausse **après** avoir touché SL5.

## 4. Per-symbol : fragilité concrète des scores

Sources : [apprentissage et calibration](../../modelFactory/oracle_path/directional.py), [métriques](../../modelFactory/oracle_path/directional_metrics.py), [filtre AUC](../../backtesting/per_symbol_selection.py), [audit conditionnel archivé](../../artifacts/operations/us_pipeline_audit_20261205/conditional_directional_audit.json).

La cible LONG est déjà pertinente pour le témoin : entrée open J+1, SL5, sinon sortie open11 en H10, résultat positif après huit points de base par côté. Le découpage annuel sépare entraînement, année de calibration et année test ; les labels sont purgés selon leur date de disponibilité. Il ne faut donc pas conclure à une fuite générale du test annuel.

Le problème plus précis est que le calibrateur Platt est ajusté sur une année, puis l'AUC utilisée pour qualifier le titre est mesurée sur ces mêmes observations. La qualification n'est pas indépendante de l'ajustement du calibrateur.

| Branches LONG du modèle actif | 2025 | 2026 |
|---|---:|---:|
| Nombre de modèles | 1 683 | 1 761 |
| AUC de calibration médiane | 0,5601 | 0,5635 |
| AUC annuelle OOS médiane | 0,5070 | 0,5031 |
| Branches passant AUC calibration ≥0,50 | 1 584 | 1 660 |
| Observations de calibration médianes | 241 | 239 |
| Observations OOS sans chevauchement médianes | 22 | 17 |

En 2026, le filtre AUC≥0,50 accepte 94,3 % des branches. La calibration possède une pente négative pour 797 branches sur 1 761 : elle inverse alors le classement brut. Une inversion peut être légitime ; le problème est de la qualifier sur suffisamment d'observations indépendantes. La forcer positive sans test ne constitue pas un correctif démontré.

### Le changement de population après Oracle

| Population évaluée en 2026 | AUC LONG |
|---|---:|
| Ensemble des scores directionnels évaluables | 0,5300 |
| Candidats TOP179 Oracle évaluables | 0,4965 |

Le diagnostic du TOP10 reconstitué sur les cas complets donne une probabilité moyenne de 62,93 % pour une réussite observée de 33,46 %. Cela montre une forte surconfiance dans cet échantillon.

**Limite essentielle :** le diagnostic conditionnel porte sur 130 dates, du 2 janvier au 24 juillet 2026. Sur 23 270 candidats Oracle, 21 775 sont évaluables et 1 495 manquent. Le TOP10 est recalculé après exclusion des cas incomplets : des inconnus auraient pu occuper une place dans la vraie sélection. Ce n'est ni le replay exact du portefeuille ni le taux gagnant exhaustif de production. Les labels H10 se chevauchent.

Il est donc injustifié de dimensionner un achat comme si un score 0,70 garantissait sept succès sur dix. Une meilleure calibration ne crée pas non plus un pouvoir de classement absent.

### Protocole M1 — qualification indépendante

1. Geler Oracle, B29, cible SL5/open11, sizing et coûts.
2. Produire des scores historiques causaux en réservant des blocs temporels distincts pour apprentissage, calibration et qualification. Répéter ces blocs dans le passé ; purger selon les dates de disponibilité du contrat de labels — open11 en H10, même après un SL précoce — et garder les mêmes dates de séparation pour tous les titres.
3. Comparer trois scores : actuel, brut, calibration monotone qualifiée séparément. Ne pas ajouter simultanément de nouvelles variables.
4. Mesurer l'AUC et le classement **à l'intérieur des candidats Oracle**, les probabilités par tranche, le Brier et l'espérance nette des candidats retenus.
5. Rejouer le portefeuille avec nombre de candidats et exposition comparables. Un résultat fondé sur presque aucun achat ne valide pas un filtre.
6. Mesurer l'incertitude par blocs de dates et regrouper les observations d'un même titre ; publier aussi les différentes phases non chevauchantes H10.

Cette séparation répond aux principes de [calibration scikit-learn](https://scikit-learn.org/stable/modules/calibration.html). Elle corrige la mesure de confiance ; elle ne promet pas d'augmenter le rendement.

### Protocole M2 — challenger mutualisé conditionnel, seulement ensuite

Les modèles mutualisés, hiérarchiques, pairwise et d'utilité ont déjà été essayés, souvent avec d'autres cibles et sans résultat économique stable. Le nouvel essai éventuel doit être présenté comme une variante ciblée de ces familles.

Contrat précis : candidats appartenant au TOP10 % **Oracle OOF causal**, cible LONG SL5/open11, B29 et un petit contexte Oracle/marché prédéfini. Premier challenger : régression logistique régularisée ; un LightGBM modeste seulement si ce contrôle justifie la complexité. Séparations et qualification identiques à M1 ; pas d'optimisation de poids sur 2026.

But : apprendre une relation commune dans la population effectivement tradée et rendre les scores comparables entre titres. L'intérêt possible des interactions momentum/liquidité/volatilité est documenté par [Gu, Kelly et Xiu](https://www.nber.org/papers/w25398), mais sur une autre cible et un autre horizon ; ce n'est pas une preuve d'avantage H10.

## 5. Données et fidélité des résultats

### Prix corrigés du replay ≠ modèles requalifiés

Les scripts de réparation du 29 novembre conservent explicitement modèles et scores d'origine (`models_and_scores_unchanged=True`) afin d'isoler le prix d'exécution. Certains contrôles de plafond ATR ont été recalculés causalement avec les cours corrigés. Ces réparations ne certifient pas toutes les anciennes données ML. Voir [script](../../scripts/research/us_q051_price_repair_20261129.py) et [rapport de réparation](../backtesting/audit_realisme_comparaison_q051_20261129.md).

Travail préalable : identifier les fenêtres réellement affectées par incohérences de prix, identité ou ajustements ; comparer les entrées ML archivées aux séries canoniques ; reconstruire features et labels touchés ; entraîner un témoin inchangé sur ce corpus versionné. Conserver les cours ajustés pour les usages statistiques et les quantités/prix bruts cohérents pour la comptabilité et les opérations sur titres.

Un rafraîchissement a déjà été tenté le 7 décembre, sans amélioration dans le récent replay causal corrigé : modèle actif −20,01 % / DD −24,61 %, modèle rafraîchi −31,10 % / DD −34,78 %. Les deux replays gardent une couverture incomplète. Source : [comparaison](../../artifacts/research/us_b_model_refresh/20261207-v1/price-repair-v4/comparison.json). Réentraîner simplement plus souvent ne suffit donc pas.

### Fraîcheur locale vérifiée le 12 décembre

L'[inventaire SQL en lecture seule](../../artifacts/research/us_pipeline_deep_audit/20261212-v1/freshness.json) constate :

- Dernière publication de `news_raw` : 6 novembre 2026, 23:45:49 dans la colonne UTC.
- Dernières features de sentiment : séance du 6 novembre, 878 titres.
- Dernière agrégation du checkpoint principal : 7 novembre.
- Étape 8 absente des listes de séances normales et du vendredi ; le batch autonome de news reste désactivé au motif que l'étape 8 suffit.

Il faut réparer ce raccordement et vérifier les droits du fournisseur avant de remettre la collecte en service. Les 173 variables Oracle et B29 actifs n'utilisent ni sentiment/news, ni fondamentaux, ni indices VIX : cette anomalie pénalise le contexte GPT, mais n'explique pas directement les pertes des modèles actuels.

## 6. Références historiques après réparation des prix

Du 1er janvier 2021 au 1er octobre 2026, compte continu de 4 000 USD, sans remise à zéro annuelle. Frais simulés de huit points de base par côté et financement natif. Univers rétrospectif, données 5 minutes partielles, replis OHLC et conversions simplifiées : résultats exploratoires.

| Profil | Rendement | DD maximal du replay | Gagnants | Exposition moyenne / capital |
|---|---:|---:|---:|---:|
| Q051 TOP10 | +201,55 % | −40,45 % | 35,48 % | 88,76 % |
| Q051 TOP10 Vol20 + régime | +162,74 % | −17,58 % | 36,24 % | 46,22 % |
| Q051 TOP10 Vol20 seul | +168,00 % | −20,82 % | 36,43 % | 51,54 % |
| C sur Q051 TOP10 | +200,71 % | −23,77 % | 35,81 % | 63,16 % |
| B29 TOP10 | +297,35 % | −40,99 % | 37,63 % | 87,63 % |
| B29 + anti-SL | +303,52 % | −34,98 % | 38,13 % | Non repris ici |
| C sur B29 | +20,30 % | −45,41 % | 35,54 % | 62,28 % |

Source : [registre des expériences](experiences_done.md), sections de réparation du 29 novembre, Vol20, C et B+C. Les anciens +280,94 % et +364,84 % ont été remplacés par leurs replays de prix corrigés.

Le DD du tableau est celui du replay, distinct du DD aux seules clôtures. Par exemple B atteint −39,40 % aux clôtures contre −40,99 % dans le replay mixte. Les couvertures SPY récentes ont une comparaison commune aux clôtures ; il serait trompeur de mélanger ces deux mesures.

### Pourquoi le faible taux gagnant n'annule pas les gains

B gagne moins de quatre campagnes sur dix, mais ses gagnantes rapportent en moyenne davantage que ses perdantes ne coûtent. Supprimer un grand nombre de perdantes peut aussi supprimer quelques grandes gagnantes qui expliquent beaucoup du rendement. La cible de recherche doit donc inclure l'espérance nette, la concentration des profits et le risque commun, pas seulement le taux gagnant.

## 7. Drawdown : tests encore distincts

### R1 — deux poches fixes B / Q051 protégé

Motivation descriptive : corrélation des rendements journaliers historiques d'environ 0,554 entre B et Q051 Vol20+régime. Entre le 26 novembre 2024 et le 8 avril 2025, leurs rendements aux clôtures sont respectivement d'environ −39,40 % et −7,33 %. Ce n'est pas une preuve du résultat d'un portefeuille combiné.

Protocole avant lancement :

- Quatre allocations initiales B/protégé : 100/0 et 0/100 comme contrôles, puis 25/75 et 50/50.
- 4 000 USD **au total**, répartis entre les poches ; pas 4 000 USD par poche.
- Chaque poche capitalise ses propres profits et pertes ; aucun transfert ou rééquilibrage entre poches, aucune sélection mensuelle ou déclencheur ON/OFF entre profils.
- Actions entières, minimum 50 USD, frais et financement ; sous-comptabilité des lots.
- Maximum global de vingt titres distincts. Quotas B/protégé : 20/0 et 0/20 pour les contrôles, 5/15 pour 25/75, 10/10 pour 50/50. Aucun emprunt de places. Un titre commun compte dans le quota de chaque poche, mais une seule fois dans le total global ; fusion broker avec conservation de l'origine comptable des lots.
- Même plafond total de capital et mêmes dates. La réduction des budgets peut mettre des achats à zéro : ce coût doit être mesuré.
- Rejouer les décisions et ordres. Ne pas annoncer le rendement d'une simple moyenne pondérée des courbes existantes.

Le principe d'une allocation simple évitant l'estimation de nombreux poids rejoint le problème d'erreur d'estimation étudié par [DeMiguel, Garlappi et Uppal](https://moodle.novasbe.pt/pluginfile.php/664905/mod_folder/content/0/Articles/DeMiguel_Garlappi_Uppal_2009.pdf?forcedownload=1). Leurs travaux ne valident pas ces deux stratégies ni ces allocations.

### R2 — corridor sur le risque des positions déjà détenues

Le [budget actuel](../../backtesting/winner_portfolio_budget.py) limite les quantités des **nouveaux achats**. Il ne réduit pas automatiquement les positions déjà détenues lorsque leur risque augmente.

Expérience secondaire : estimation causale à chaque clôture, cible de volatilité annuelle 25 %, bande haute 30 %. Au dépassement, réduction proportionnelle des détenus à l'ouverture suivante vers 25 %. Aucun mouvement dans la bande ; SL et échéance open11 conservés sur les lots restants ; pas de rachat automatique sans nouveau signal éligible. Comparaison obligatoire au même budget 25 % sur nouveaux achats seulement.

Les réductions sont calculées avec les seules informations de J puis exécutées open J+1, avant les nouvelles admissions. Les quantités restantes et leurs ordres de protection doivent être rapprochés. Une donnée de risque absente demeure une erreur de qualification, jamais une valeur de risque nulle. L'estimation sur soixante séances closes et l'arrondi des quantités doivent être identiques dans les deux cas comparés.

Ce n'est pas un pari sur la direction future du SPY. C'est néanmoins une vente supplémentaire susceptible de manquer un rebond. Les paramètres 25/30 sont un protocole proposé, pas un optimum. Les travaux de [Moreira et Muir](https://www.nber.org/papers/w22208) motivent l'étude d'une adaptation au risque passé, sans démontrer sa réussite sur B.

Un objectif de volatilité n'est pas une limite de drawdown. Les gaps et le délai d'exécution peuvent dépasser un seuil même avec un stop ou un coupe-circuit.

### R3 — queue des pertes, à diagnostiquer avant de construire

CVaR/CDaR peuvent formaliser les pires scénarios communs, mais ne doivent pas rebaptiser la covariance baissière déjà rejetée. Commencer par vérifier la stabilité de la mesure et le nombre d'événements extrêmes. Avec 252 séances, la queue à 95 % ne contient qu'environ douze observations. Si l'estimation n'est pas stable, rester sur le contrôle de volatilité simple.

## 8. GPT : utiliser les tokens pour les faits et la validation

Le prompt cloud v12 estime trois probabilités distinctes : sortie positive sans SL, toucher le SL, et sortie positive hypothétique. Elles ne constituent pas trois issues disjointes et ne doivent pas totaliser 100 %. Le contrat GPT est en prix brut, tandis que le label LONG historique compte les frais : les évaluations doivent publier explicitement les deux bases.

La probabilité GPT reste déclarée subjective et non calibrée. Les réponses et preuves archivées rendent possible une évaluation ultérieure, mais ne la remplacent pas.

### L1 — validation prospective du contrat v12

Conserver tous les jours les candidats **avant GPT**, même exclus manuellement, les trois probabilités, preuves reçues, version du modèle/prompt, état des données et décisions humaines séparées. À maturité H10, calculer les trois labels correspondants depuis le prix J+1 prévu, puis rapprocher les remplissages réellement obtenus.

Comparer B seul à une seule règle GPT définie avant l'observation des résultats. Laisser les cas inconnus dans une catégorie séparée. Publier calibration, taux gagnant, rendement/DD, exposition, nombre de trades et profits des gagnants écartés. Ne pas conclure sur neuf trades ni sur une poignée de dates indépendantes.

Ne pas demander aujourd'hui au GPT courant d'analyser un événement ancien en prétendant certifier un backtest historique : il peut connaître la suite par son entraînement. Le paquet historique daté et l'absence de prix futurs dans le prompt ne suffisent pas à exclure cette mémoire.

### L2 — faits nouveaux entre documents SEC comparables

Récupérer le document publié et son précédent réellement disponible. Le LLM produit des différences structurées : liquidité, litiges, risques, activité, perspectives, périodes, unités, citations avant/après et première publication. Absence d'un document ou d'une base comparable = inconnu.

Première validation sur un corpus indépendant : précision de l'extraction, rappel, identité, nouveauté et dates. Ensuite seulement un veto limité dans les candidats Oracle→LONG. Ce n'est pas du sentiment générique et cela ne remplace pas un consensus absent par une estimation inventée.

[Lazy Prices](https://onlinelibrary.wiley.com/doi/10.1111/jofi.12885) motive l'étude des changements documentaires ; ses résultats ne prouvent pas un effet SL5/H10. Les [API officielles SEC](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) permettent l'archivage des soumissions et données XBRL. Un dépôt peut arriver après le communiqué : conserver la première annonce et les heures de réception.

Une [étude d'octobre 2026](https://arxiv.org/abs/2610.24268), sur 45 964 dépôts 10-Q et treize LLM, ne trouve pas d'avantage fiable au lendemain pour les modèles spécialisés en finance ; l'ajout de contexte d'analystes n'apporte pas de gain moyen comparable à certains fondamentaux. Il n'y a pas de justification à remplacer automatiquement GPT par un LLM financier.

La publication souvent citée [Financial Statement Analysis with Large Language Models](https://arxiv.org/abs/2407.17866) a été retirée en février 2025 pour incohérences dans les données et analyses. Elle ne sert pas d'argument positif dans cet audit.

## 9. Pistes déjà testées : éviter les répétitions

| Famille | Enseignement du registre |
|---|---|
| Per-symbol avec toutes les 173 variables | Aucun avantage stable démontré face au compact dans les comparaisons pertinentes |
| Séquences / fenêtres de 60 séances | Déjà testées ; pas une nouvelle proposition |
| Per-sector et fusion avec per-symbol | Déjà entraînés et rejoués |
| Calibration commune | Résultat apparent +38,12 %, mais seulement 31 trades et 2,62 % d'exposition ; ne valide pas le nouveau score |
| Actualisation locale trimestrielle | +173,38 % / DD −44,62 %, contre B +297,35 % / −40,99 % |
| Rafraîchissement récent du modèle | Dégrade le replay causal récent corrigé |
| Pause 100 séances après SL / répétition de SL | Ne protège pas B de façon économiquement convaincante |
| Couverture SPY permanente 25/50 %, OLS/Ridge | Rendement réduit et DD aux clôtures aggravé |
| C transféré à B / allocation commune des nouveaux achats | N'a pas reproduit le compromis favorable de C sur Q051 |
| Vol20 covariance baissière / Ledoit–Wolf | Déjà testés, insuffisants sur B |
| GPT veto, Qwen et embeddings génériques de news | Aucun gain économique robuste établi ; certains historiques non certifiés disponibles au moment de la décision |
| Guidance et écarts aux attentes E21 | Suspendus faute de qualification suffisante ; rouvrir seulement si dates, unités, base et disponibilité deviennent vérifiables |

Source détaillée : [experiences_done.md](experiences_done.md), notamment les sections E2/E3, modèles mutualisés, E18/E21, GPT/Qwen, réparation des prix, budgets/calibration du 5 décembre, protections locales et couverture SPY du 10 décembre.

## 10. Mesures et conditions de décision

Chaque futur replay doit reproduire son témoin avant d'ajouter un changement. Conserver : rendement net cumulé et annuel, DD aux clôtures et DD du replay séparés, durée sous le sommet, pire fenêtre de 10/20 séances, exposition moyenne, frais/financement, gagnants supprimés, concentration par titre/date et décisions réduites à zéro.

Pour les modèles : calibration, AUC conditionnelle au TOP Oracle, précision par rang et rendement net à fréquence/exposition comparables. Une hausse du taux gagnant avec disparition des grosses gagnantes n'est pas automatiquement une amélioration.

Avant toute simulation : geler hypothèse, témoins, sources, fenêtres, coûts et critères de promotion. Ne pas lancer une nouvelle grille massive de seuils sur les mêmes années. L'[étude sur le surapprentissage des backtests](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf) explique pourquoi le meilleur résultat parmi de nombreux essais peut sélectionner la chance. Un calcul formel de PBO exigerait un inventaire complet des essais comparables ; cet audit n'en invente pas un à partir du seul registre.

La première amélioration de fiabilité consiste à rendre observable et cohérent le parcours complet : données reçues → scores → sélection → ordres → remplissages → protections → sortie H10. Le suivi en papier d'une période nouvelle, avec protocole gelé, constitue la prochaine validation indépendante.

## 11. Traçabilité de cet audit

- [État et empreintes des fichiers](../../artifacts/research/us_pipeline_deep_audit/20261212-v1/config_snapshot.json).
- [Fraîcheur SQL](../../artifacts/research/us_pipeline_deep_audit/20261212-v1/freshness.json).
- [Métriques Oracle](../../artifacts/research/us_pipeline_deep_audit/20261212-v1/oracle_metrics.json).
- Script de fraîcheur borné : [audit_pipeline_freshness_20261212.py](../../scripts/operations/audit_pipeline_freshness_20261212.py).
- Registre consulté : [experiences_done.md](experiences_done.md).

Aucune des nouvelles expériences proposées dans ce document n'a été exécutée pendant cet audit. Aucun changement de production n'est implicite dans leur description.
