# Audit du pipeline US : modèles, exécution et maîtrise du drawdown

État examiné le **5 décembre 2026**, heure de Paris. Marché US, comptes Alpaca PAPER.

## Conclusion

Le parcours quotidien actif est **B seul TOP10 + avis GPT et sélection humaine**, avec SL5 et sortie H10/open11. Il ne correspond ni à « Q051 Vol20 + régime », ni à C, ni à B + anti-SL. Ses plafonds de montant ne constituent pas une protection globale DD15.

Les priorités ressortant de cet audit sont :

1. Rendre visibles et traiter l'ancienneté effective des poids et la fiabilité des probabilités LONG.
2. Construire un budget de risque commun aux titres détenus et aux achats, en tenant compte de leurs mouvements communs.
3. Mesurer les écarts entre les entrées/sorties du replay et celles réellement exécutées.
4. Réserver une validation future à des règles figées, car 2021–2026 a déjà servi à sélectionner beaucoup de variantes.

Les publications citées justifient des expériences. Elles ne démontrent pas un gain futur pour Alpha Trade. Aucun paramètre de trading, modèle, ordre ou service n'a été modifié par cet audit ; aucun appel GPT payant ni nouvel entraînement n'a été lancé.

## 1. Périmètre et preuves

Lecture de `config.yaml`, `batch.yaml`, des profils versionnés, du générateur de workflow, des chemins de sélection/risque/exécution, des modèles et diagnostics archivés, du dernier batch, et du registre des expériences. Calculs supplémentaires sur les archives gelées du batch actif, avec contrôle des empreintes des 72 fichiers directionnels hors entraînement. Recherche sur des publications originales et documentations officielles.

Ce travail ne certifie pas chaque ligne de toutes les tables ni une parité complète du replay avec Alpaca. Les historiques existants annoncent eux-mêmes une couverture intraday incomplète et un univers rétrospectif.

Les résultats chiffrés supplémentaires et leurs limites sont conservés dans [le dossier de preuves](F:/projets/artifacts/operations/us_pipeline_audit_20261205). Le calcul directionnel est reproductible avec [le script d'audit](F:/projets/scripts/operations/audit_us_pipeline_models_20261205.py), sans SQL, téléchargement, entraînement ni ordre broker.

## 2. Ce que fait réellement le batch

Le lancement planifié est à 23 h 05 Paris. La séance US est fixée au départ et conservée après minuit. Les comptes supplémentaires partagent l'étape 10 puis exécutent chacun 11/12 avec leur capital, leurs positions et leurs ordres.

| Étapes | Traitement | Observation utile |
|---|---|---|
| 1–2 | Import journalier et nettoyage | Téléchargement Alpaca SIP ; sélection des lignes journalières préférant encore EODHD si deux sources existent. |
| 3–7 | Screener, quotes, résultats, univers tradable, scanner | Alimentent les données et contrôles généraux ; leur existence ne signifie pas que leurs scores entrent dans le modèle actif. |
| 8 | News et sentiment | **Absente de la liste quotidienne configurée.** Des collectes indépendantes et la recherche web GPT peuvent néanmoins fournir des informations. |
| 9 | Signal Aggregator | Ce n'est pas un entraînement. Les features de sentiment/screener sont désactivées dans le contrat Oracle actif. |
| T1 | Entraînement | Hors pipeline quotidien : les poids ne sont pas automatiquement actualisés chaque soir. |
| 10 | Oracle → LONG per-symbol → GPT/humain | Univers du modèle 1 790 ; TOP10 %, soit 179 candidats, puis jusqu'à 10 LONG, score >0,50 et AUC de calibration ≥0,50. Pas de remplacement après les veto ultérieurs. |
| 11 | Risque par compte | Quantités, capital, positions et ordres en attente, concentration et admissibilité broker. |
| 12 | Campagnes Winner et soumission | Achats DAY ; contrôles de présence du watcher, états scellés et réconciliation. Un succès avec zéro cible n'est pas un achat. |

Les étapes 13/14 ne sont pas incluses dans cette liste quotidienne. Cette observation ne prouve pas l'absence de tout autre traitement des opérations sur titres ; elle oblige à vérifier leur couverture dans le rapprochement broker/replay.

Le profil est choisi dans `us_pipeline.b_anti_sl_reference`, mais `apply_anti_sl: false` résout **`q051_b_witness_v1`**. Le nom de la section peut donc prêter à confusion. Le filtre options est désactivé ; GPT est activé et impose une validation humaine.

La page Pipeline reprend cette configuration lorsque l'option correspondante est utilisée. Un lancement manuel modifié n'est pas nécessairement identique au batch : les options et empreintes gelées du run font foi.

## 3. Modèles actifs et ancienneté réelle

Batch : **`model-factory-20261118172104-2f6a31`**.

### Oracle

- 173 features, LightGBM/CatBoost comparés selon validation ; dernier champion LightGBM.
- Cible : appartenir aux 20 % de plus fortes amplitudes, hausse **ou** baisse, pendant J+1…J+10, mesurées depuis la clôture ajustée J.
- Le TOP10 % de sélection n'est pas la même chose que la cible d'apprentissage TOP20 %.
- AUC OOF globale archivée : **0,7949**. Parmi le TOP10 % prédit, **59,31 %** appartiennent au véritable TOP20 % d'amplitude. Ce résultat ne mesure pas un taux de trades LONG gagnants.
- Facteurs activés ; sentiment, screener, fondamentaux et séries macro VIX/VXN/VIX3M/MOVE désactivés dans les options du générateur.

Le dernier fold servi commence le **8 janvier 2026**. Ses labels d'entraînement sont disponibles au plus tard le **9 juillet 2025** ; la validation va jusqu'à une disponibilité au **7 janvier 2026**. Sa période de test archivée finit le 24 juillet 2026. Le serveur peut continuer à choisir ce fold après cette date : aucun plafond d'ancienneté n'a été relevé dans ce choix.

La date demandée « fin d'entraînement 15 octobre 2026 » n'implique donc pas que les poids Oracle servis ont été réajustés sur toutes les observations disponibles jusque-là. La validation sélectionne le champion ; ce n'est pas un réentraînement final sur entraînement + validation.

### LONG/SHORT par titre

- **29 features B** : 24 variables compactes et cinq variables de volatilité longue/inhabituelle. Pas 173, ni une séquence brute des 60 derniers jours.
- LightGBM 120 arbres, profondeur 3, puis calibration logistique par titre.
- 1 761 modèles LONG 2026 et autant de SHORT ; seuls les LONG sont utilisés.
- Pour les modèles 2026 disposant de l'historique complet : apprentissage jusqu'au **13 décembre 2024**, labels disponibles avant 2025 ; calibration sur 2025, jusqu'au **15 décembre 2025**, labels disponibles fin 2025.
- Cible LONG : résultat net positif avec entrée open J+1, SL5, sinon sortie open11, frais fixes de 8 points de base par côté.

La séparation temporelle est une bonne protection contre la fuite d'information. En revanche, réserver une année entière à la calibration puis servir le modèle toute l'année suivante crée une ancienneté importante. Une actualisation fondée sur la date réelle de disponibilité des labels mérite une comparaison avec ce calendrier annuel.

## 4. Nouveau contrôle : les probabilités LONG sont-elles interprétables ?

Sur les 1 761 modèles LONG 2026, l'AUC médiane de calibration est **0,5635**, contre **0,5031** sur les observations 2026 hors entraînement. Le seuil AUC ≥0,50 laisse passer environ **94,3 %** des modèles. L'AUC utilisée par le filtre provient de la même période qui ajuste la calibration : ce n'est pas une seconde validation indépendante.

Sur **797/1 761 modèles, soit 45,3 %**, la calibration logistique a une pente négative : elle inverse le classement brut du classifieur. Ce mécanisme n'est pas intrinsèquement invalide, mais sa stabilité doit être démontrée sur une période suivante. Il peut aussi améliorer artificiellement l'impression donnée par l'AUC de calibration.

J'ai ensuite rejoint les labels directionnels avec le TOP179 Oracle OOF du **2 janvier au 24 juillet 2026** :

| Sous-échantillon évaluable | Signaux | Score LONG moyen | Résultat net positif SL5/open11 | AUC agrégée |
|---|---:|---:|---:|---:|
| Candidats du pool Oracle avec label directionnel disponible | 21 775 | 37,24 % | 29,61 % | 0,4965 |
| TOP10 des candidats évaluables, score >0,50 et AUC ≥0,50 | 1 300 | **62,93 %** | **33,46 %** | 0,4907 |

Le score ne peut pas être présenté comme une probabilité de réussite correctement calibrée dans cet échantillon. Le TOP10 a une fréquence gagnante descriptive supérieure au pool complet, mais cela ne démontre ni une augmentation du rendement du portefeuille, ni une fiabilité des scores élevés.

**Limites importantes :** 1 495 lignes du pool n'ont pas de résultat directionnel archivé évaluable. Le classement ci-dessus porte sur les cas complets : des scores inconnus auraient pu occuper une place TOP10. Ce n'est donc pas la reconstruction exacte de toutes les sélections historiques. Les actifs Alpaca alors admissibles ne sont pas reconstruits. Les horizons H10 se chevauchent ; une phase commune échantillonnée toutes les onze séances ne fournit que 12 dates et 120 signaux TOP10. Enfin, 2026 a déjà été observée lors des recherches précédentes. Les AUC agrégées incluent les différences entre sociétés et ne remplacent pas une validation par titre et par période.

La définition d'une probabilité calibrée et la nécessité de séparer ajustement et évaluation sont rappelées dans la [documentation officielle scikit-learn](https://scikit-learn.org/stable/modules/calibration.html). Les quelques centaines de labels annuels par titre, largement chevauchants, ne justifient pas de remplacer automatiquement la calibration actuelle par une méthode plus flexible.

## 5. Vérification du décalage entre cible Oracle et prix d'achat

Une hypothèse plausible était que les mouvements se produisent principalement avant l'achat J+1. J'ai reconstruit les amplitudes des **23 270** lignes TOP179 à partir des bougies gelées et vérifié leur égalité avec les labels archivés.

| Mesure ex post | Résultat |
|---|---:|
| Amplitude moyenne depuis clôture J | 17,12 % |
| Amplitude moyenne depuis ouverture J+1 | 16,82 % |
| Gap absolu moyen entre ces deux prix | 1,72 % |
| Gap représentant au moins la moitié de l'amplitude initiale | 1,94 % des signaux |
| Extrême de toute la fenêtre atteint dès la première séance | 1,76 % |

Le changement d'origine ne détruit donc pas l'essentiel de l'amplitude moyenne. Ce n'est pas une raison suffisante pour lancer immédiatement un nouvel Oracle. Ces amplitudes sont des maxima théoriques, sans SL, frais ni connaissance de l'ordre intrajournalier des hauts/bas ; elles ne sont pas des gains capturables.

## 6. Risque et Winner : ce qui est actif

| Réglage effectif du profil B | Valeur |
|---|---|
| Position initiale | Complète ; actions entières |
| Confirmation / renforcement | Aucun / désactivé |
| SL | 5 % depuis l'entrée, protections broker suivies par Winner |
| TP / trailing | Aucun / aucun |
| Durée | 10 séances de détention, objectif de vente à open11 |
| Risque budgété par entrée | 1,25 % du capital courant |
| Poids maximal par titre | 20 % |
| Positions maximales | 20 |
| Minimum | 50 USD |
| Capacité du compte / plafond sur les achats | Margin 2× / 1× |
| Vol20 / régime / B4 / liquidation globale DD | **Désactivés** |
| Facteurs / veto de corrélation / limites sectorielles | **Désactivés** |
| Concentration répétée | 10 entrées par titre sur 90 jours calendaires ; trois pertes consécutives déclenchent une exclusion de 90 jours |

Ces valeurs viennent du **profil versionné**, pas d'une nouvelle sélection de `capital_presets.yaml`. Le capital du compte change les montants. Il ne choisit pas un autre preset pour ce parcours.

À SL5, le budget de 1,25 % autoriserait théoriquement 25 % de capital sur une position, mais le plafond de poids à 20 % intervient avant : le risque initial nominal maximal est alors environ 1 % du capital par position, avant arrondis et autres contraintes. Augmenter seulement le budget de risque ne suffit donc pas nécessairement à augmenter la quantité.

La capacité margin 2× ne signifie pas que les nouvelles entrées utilisent 2×. Le plafond d'achat à 1× peut aussi être dépassé ensuite par l'appréciation des positions : il ne déclenche pas un rééquilibrage automatique.

Les champs DD15 présents dans les configurations génériques ne s'appliquent pas à cette route, qui emploie `NoDrawdownController`. Un SL individuel de 5 % ne plafonne pas le drawdown cumulé du compte : pertes successives, gaps et corrélations peuvent l'accumuler. Un stop marché ne garantit pas son prix d'exécution, comme l'indique [Alpaca](https://docs.alpaca.markets/us/docs/orders-at-alpaca).

Le contrôle de concentration utilise actuellement les différences de prix brutes pour la série de pertes ; les frais peuvent transformer une petite hausse brute en perte nette. Cette différence est déjà documentée dans les expériences et doit être harmonisée dans une future version, sans réécrire les historiques gelés.

## 7. Écarts entre replay et exploitation à traiter

**Prix d'admission.** Le risque natif reprend le prix de référence J pour dimensionner un ordre marché, sans borne de prix exécutable. Le broker contrôle sa propre buying power, mais ce contrôle ne garantit pas les plafonds économiques du profil au prix effectivement payé après un gap. Mesurer ce dépassement et tester une borne/revalidation de prix est plus pertinent que supposer une exécution au cours de référence.

**Heure d'entrée.** Le replay de référence entre à l'ouverture J+1. La politique DAY actuelle permet une soumission pendant toute J+1. Une validation GPT tardive peut donc changer le type d'entrée. Le replay comparable doit utiliser l'heure où décision et capital deviennent réellement disponibles.

**Expiration et week-end.** L'analyse du dernier vendredi expire le dimanche 6 décembre à 01 h 38 Paris, tandis que des ordres DAY acceptés sont destinés à la séance du lundi 7. L'expiration est contrôlée lors de la validation/reprise des étapes ; un ordre déjà accepté chez le broker n'est pas automatiquement annulé par cette seule échéance. Il faut définir explicitement si la durée de validité porte sur l'autorisation de soumettre ou sur la dernière exécution autorisée. Ce constat est un écart de contrat à qualifier, pas une preuve d'achat erroné déjà réalisé.

**Sortie H10.** Elle dépend du watcher et du calendrier depuis le véritable fill. Un stop GTC déjà posé reste chez le broker, mais une vente temporelle locale ne part pas si le PC/service est arrêté. Les sorties DAY et procédures de réconciliation limitent certains incidents ; elles ne garantissent pas exactement l'enchère open11.

**Sources de prix.** `market_data.bars_provider: alpaca` et `daily_bars_preferred_source: eodhd` sont deux décisions distinctes. Auditer les changements de source, ajustements et opérations sur titres fait partie de la parité, même si les doublons sont déjà dédupliqués.

## 8. GPT ne constitue pas encore une protection démontrée

Le filtre actuel demande trois probabilités H10, avec SL5 : sortie positive sans contact du stop, contact du stop, et sortie positive. Il transmet cours locaux, informations disponibles qualifiées, calendrier, extraits SEC, contexte prix/volume et fondamental ; il demande aussi une recherche web. Le prompt et le résultat sont traçables. Les trois probabilités décrivent des événements qui se recouvrent : elles ne forment pas trois cases devant totaliser 100 %.

Le contrat indique explicitement `probability_is_calibrated: false`. Il mesure la hausse **brute**, alors que le label per-symbol mesure un profit après frais. Le contexte GPT contient également le score LONG/AUC per-symbol : son avis n'est donc pas une seconde preuve statistiquement indépendante du modèle.

Au dernier run, les dix analyses n'ont produit aucune éligibilité automatique, mais une validation humaine autorisée avec preuves partielles a retenu **ASX, MKSI, TSEM, GLW, STX, WDC**. Il s'agit du fonctionnement configuré, pas d'un filtre autonome à créditer de la performance historique B. Ces titres partagent largement des risques technologiques malgré des classifications sectorielles différentes.

Les anciens essais GPT 2025 n'ont pas établi une amélioration : le veto global a dégradé le résultat du témoin ; les sous-ensembles « avis favorables » étaient petits. Ils n'utilisaient pas exactement le nouveau contrat de probabilité : on ne peut ni transférer leurs bons chiffres à v12, ni conclure définitivement que v12 échoue.

Le test utile est un suivi parallèle **mêmes candidats / mêmes prix / sans GPT contre avec les décisions réellement archivées**, en mesurant profit net, coût, occasions gagnantes exclues et délai d'exécution. Aucun backtest web historique ne doit employer des informations publiées après sa décision supposée.

## 9. Ce que disent les historiques de portefeuille corrigés

Période **1er janvier 2021 – 1er octobre 2026**, 4 000 USD continus. Frais simulés inclus. Ces historiques utilisent leurs modèles annuels ; ils ne sont pas le replay du seul batch actuel, ni du filtre GPT/humain ajouté en exploitation.

| Famille et profil | Rendement | DD maximal intraday reconstitué | Taux gagnant | Exposition moyenne / capital |
|---|---:|---:|---:|---:|
| Q051 témoin TOP10 | +201,55 % | −40,45 % | 35,48 % | 88,76 % |
| B témoin TOP10 | +297,35 % | −40,99 % | 37,63 % | 87,63 % |
| B + anti-SL | +303,52 % | −34,98 % | 38,13 % | 84,57 % |
| Q051 Vol20 + régime TOP10 | +162,74 % | **−17,58 %** | 36,24 % | 46,22 % |
| C sur Q051 TOP10 | +200,71 % | −23,77 % | 35,81 % | 63,16 % |

Le DD aux clôtures de C est −22,43 %, celui de Vol20 + régime −16,80 %. Ne pas comparer leur DD intraday avec un DD de SPY seulement aux clôtures sans préciser la différence. Le SPY de la comparaison existante est une conservation en prix, hors dividendes : ce n'est pas un benchmark total return complet.

**C n'est pas une protection universelle.** Son budget permanent Vol25, réduit à Vol20 en alerte avec priorité à la reprise, conserve presque le rendement Q051. Son transfert à B produit au contraire environ **+20,30 % / DD −45,40 %**. Les familles Oracle annuelles B et Q051 sont différentes ; leur écart n'isole pas seulement l'effet des cinq features B.

Les profits restent concentrés : sur B, les dix meilleures sociétés expliquent environ **83,3 % du PnL net des trades clôturés**, et les dix meilleurs trades 64,6 %. Cela rend dangereux les filtres qui retirent quelques rares grands gagnants. Ces ratios rapportent les gains au PnL après compensation des pertes ; ils ne signifient pas que 83 % du capital est dans dix sociétés.

La grille récente TP30/40/50 ne justifie pas un TP généralisé : 13 variantes dégradent le rendement, une est égale et une améliore C. Cette dernière ne comporte que trois sorties TP50 et modifie ensuite la trajectoire du capital. C'est une sensibilité à examiner, pas une solution robuste établie.

Les rapports portent `INCOMPLETE_COVERAGE`, `strict_pit: false`, `full_live_parity: false` : univers courant rétrospectif, replis OHLC, ajustements de prix simplifiés et fills non garantis. Le fichier `historical_comparison.json` conserve les chemins et empreintes des rapports utilisés.

## 10. Recherche externe : pistes retenues et limites

### A. Actualisation et calibration conditionnelle au périmètre Oracle — priorité 1

Conserver d'abord les features B et le moteur de risque. Comparer les modèles annuels actuels à des poids actualisés à dates fixes, avec labels H10 complètement mûrs et trois blocs temporels distincts : apprentissage, calibration, évaluation. L'actualisation doit être datée par disponibilité et versionnée, jamais choisir rétroactivement le meilleur millésime.

Tester une calibration monotone regroupée et régularisée sur le **pool Oracle historique**, avec éventuellement des corrections par titre ramenées vers la moyenne lorsque l'échantillon est faible. Ce n'est pas un nouveau Global Ranking : le classifieur par titre est conservé. Comparer explicitement le calibrateur libre actuel, y compris ses inversions, à cette alternative. Mesurer Brier/log-loss, courbes de calibration et profit après risque, pas seulement AUC.

Fondement : [documentation scikit-learn sur la calibration](https://scikit-learn.org/stable/modules/calibration.html). Application à Alpha Trade : hypothèse proposée à partir des anomalies chiffrées ci-dessus, efficacité encore non démontrée.

### B. Budget de risque commun avec covariance stabilisée — priorité 2

Le budget Vol20 existant utilise une covariance empirique sur 60 séances. Il **réduit les nouveaux achats seulement** ; il ne vend pas les positions déjà détenues lorsque leur risque devient trop élevé. Cela explique pourquoi « cible de volatilité » ne signifie pas « DD plafonné ».

Une expérience distincte du veto de corrélation >0,90 déjà défavorable consiste à stabiliser les covariances par shrinkage et limiter progressivement la contribution de chaque titre/groupe au risque total. Deux titres de secteurs administratifs différents peuvent représenter le même pari économique. On ne prédit pas leur direction avec cette méthode ; on évite de multiplier une même exposition mal estimée.

[Ledoit et Wolf](https://ledoit.net/honey_abstract.htm) proposent précisément de réduire l'erreur d'estimation des covariances. [Moreira et Muir](https://conference.nber.org/confer/2016/LTAMs16/Moreira_Muir.pdf) étudient les bénéfices de la réduction d'exposition en forte volatilité. Mais [Cederburg et ses coauteurs](https://www.lehigh.edu/~xuy219/research/COWY.pdf), sur 103 stratégies, montrent que la gestion de volatilité ne surperforme pas systématiquement en temps réel. Le mauvais transfert C → B impose cette prudence dans notre cas.

Prévoir un témoin à exposition fixe réduite : sinon on risque d'attribuer à une prévision intelligente du risque ce qui vient simplement d'avoir moins investi. Une réduction des positions déjà détenues est une expérience supplémentaire, avec coûts et délais, à distinguer du seul contrôle des nouvelles entrées.

### C. Coûts, prix d'admission et admission économique — priorité 3

Mesurer l'écart de prix entre clôture J, première décision exécutable et fill ; rejouer les mêmes occasions avec ce délai et des coûts stressés. Tester une borne de prix à l'achat avec suivi des ordres non exécutés. Une limite peut éviter un mauvais prix mais aussi manquer un gagnant : ce manque doit être compté.

[Gârleanu et Pedersen](https://www.aqr.com/Insights/Research/Journal-Article/Dynamic-Trading-With-Predictable-Returns-and-Transactions-Costs) formalisent l'arbitrage entre force/durée du signal, risque et coûts. Leur travail motive un contrôle d'admission et de rotation ; il ne valide pas nos seuils particuliers. La [documentation Alpaca](https://docs.alpaca.markets/us/docs/orders-at-alpaca) précise le compromis entre exécution marché et absence de garantie de fill d'un ordre limite.

Un taux gagnant plus élevé ne suffit pas : la valeur attendue dépend aussi du gain moyen, de la perte moyenne et des frais. Relever le seuil LONG sur une probabilité mal calibrée peut retirer les grands gagnants sans réduire les mauvaises entrées.

### D. Risque de trajectoire et validation après de nombreux essais — priorité 4

Pour juger une protection, compléter le DD maximal par durée sous le précédent sommet, pertes sur 20/60 séances et moyenne des drawdowns les plus profonds. Le [Conditional Drawdown-at-Risk de Chekhlov, Uryasev et Zabarankin](https://papers.ssrn.com/sol3/Delivery.cfm?abstractid=223323) fournit un cadre de comparaison. Optimiser cet indicateur sur tout notre historique puis publier son optimum ne créerait toutefois pas une preuve hors échantillon.

Les centaines de variantes précédentes imposent un registre des essais et une période prospective figée. Le [Deflated Sharpe Ratio de Bailey et López de Prado](https://davidhbailey.com/dhbpapers/deflated-sharpe.pdf) traite l'inflation liée à la sélection parmi plusieurs essais et à la non-normalité. Il ne corrige ni un univers survivant, ni une fuite temporelle, ni des prix erronés. Je n'ai pas calculé de DSR sans inventaire complet des essais et de leurs dépendances.

## 11. Expériences ciblées proposées

| Ordre | Comparaison | Ce qui reste fixe | Critère utile |
|---|---|---|---|
| 0 | Rejouer les décisions PAPER archivées et rapprocher les fills | Modèles, candidats, approbations humaines | Expliquer tous les écarts de prix, quantité, stop, heure et sortie H10. |
| 1 | Millésime annuel actuel / actualisation à dates fixes / calibration conditionnelle régularisée | B29, Oracle, SL5/open11, frais, risque | Calibration hors période suivante et contribution au PnL après dimensionnement. Séparer l'effet actualisation de l'effet calibration. |
| 2 | B actuel / B à exposition fixe réduite / budget Vol20 empirique / budget Vol20 stabilisé | Mêmes signaux et moteur, sans nouveau filtre directionnel | Frontière rendement-DD, concentration, coûts ; pas seulement le meilleur résultat isolé. |
| 3 | Admission actuelle / borne de prix et délais réellement observables | Modèles et sélection identiques | PnL net, achats manqués, dépassements des plafonds au fill. |
| 4 | Même sélection sans GPT / avec décisions GPT-humain archivées | Prix et heures comparables | Valeur ajoutée nette, gagnants retirés, stabilité ; pas seulement taux gagnant. |

Ces tests ne sont pas lancés dans cette mission d'analyse. Ils demandent une version de recherche isolée et des variantes préenregistrées ; aucun besoin d'une nouvelle grille de centaines de combinaisons.

Les contrôles après correction de code doivent préserver les historiques gelés. Les périodes déjà regardées restent exploratoires, même si les poids du modèle sont causalement antérieurs. Réserver les prochains mois PAPER à des décisions figées et sans retouche après observation est la validation encore disponible.

## 12. Décision proposée

Si la priorité est un DD historique proche de 15–20 %, **Q051 Vol20 + régime TOP10** reste un meilleur point de comparaison que le B quotidien non protégé. Si l'on accepte environ 24 % dans cet historique, **C sur sa famille Q051** a conservé davantage de rendement. Aucun de ces DD observés n'est une limite garantie pour l'avenir.

Pour améliorer le parcours **B** actuel, je privilégie **l'audit de calibration et d'ancienneté, puis un budget de risque commun stabilisé**, avant de toucher de nouveau au TP, à l'anti-SL ou à un seuil de régime. Le transfert raté C → B interdit de présenter une simple activation de C comme le correctif déjà validé.

## Sources locales principales

- [Configuration active](F:/projets/config.yaml) ; [profil B versionné](F:/projets/config/strategies/q051_b_reference.json) ; [résolution des profils](F:/projets/common/q051_paper.py).
- [Workflow et étapes](F:/projets/ihm/services/pipeline_runner.py) ; [batch quotidien](F:/projets/service/forward_pit/us_pipeline.py).
- [Sélection et exécution Q051](F:/projets/service/q051_paper/pipeline.py) ; [risque natif](F:/projets/service/q051_paper/risk.py) ; [probabilités GPT](F:/projets/service/q051_paper/probability_filter.py) ; [approbation humaine](F:/projets/service/q051_paper/human_selection.py).
- [Entraînement directionnel](F:/projets/modelFactory/oracle_path/directional.py) ; [choix du fold](F:/projets/modelFactory/oracle_path/predict.py) ; [labels de parcours](F:/projets/modelFactory/oracle_path/labels.py).
- [Budget de volatilité](F:/projets/risk_management/portfolio_volatility.py) ; [raccordement au replay](F:/projets/backtesting/winner_portfolio_budget.py).
- [Registre des expériences](F:/projets/doc/ml/experiences_done.md) ; [rapports corrigés](F:/projets/artifacts/research/us_q051_price_repair/20261129-v1) ; [C](F:/projets/artifacts/research/us_q051_modulated_budget/20261130-v1) ; [transfert B+C](F:/projets/artifacts/research/us_b_c_budget/20261130-v1) ; [grille TP récente](F:/projets/artifacts/research/us_q051_tp_grid/20261203-v1/comparison.json).

Les fichiers de preuve incluent les statistiques conditionnelles, le diagnostic des pentes de calibration, le changement d'origine des prix, la comparaison historique et un instantané des seules configurations utiles à l'audit. Ils ne contiennent pas de clés API ni de variables d'environnement.
