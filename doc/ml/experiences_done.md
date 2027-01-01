# Registre des expériences ML réalisées

## 2026-11-27 — Q051 TOP10 : plafond de prix et attente courte après Oracle/per-symbol

**TERMINÉ / CONTRÔLES PASS / COMPROMIS RENDEMENT–DD, AUCUNE PROMOTION.** Même
témoin TOP10 à15 237,79USD/+280,94%/DD−40,45%, 2021–1octobre2026, 4 000USD
continus, SL5/open11. Modèles/signaux/risque/frais inchangés. Niveau figé aprèsJ :
clôtureJ+0,5×moyenne20 des true ranges. Deux variantes : plafond à l'ouvertureJ+1
seulement ; ou attente maximaleJ+1/J+2 avec entrées seulement aux vrais opens
journaliers/5m sous le plafond, jamais au seul toucher d'un low. Aucun remplacement.
Audit :9 890signaux,0ATRmanquant,9 287ouverturesJ+1 admissibles/603au-dessus.
Témoin complet validé réutilisé après96sourceséconomiques et configuration
identiques ; passage de contrôle redondant conservé séparément. Deux replays
natifs isolés, sans SQL/fournisseur/LLM/broker ; quatretests passent au lancement.
Résultats après frais/financement :

| Cas | Capital final USD | Rendement | DD max intraday | Clôtures | Gagnants |
| --- | ---: | ---: | ---: | ---: | ---: |
| Témoin | 15 237,79 | +280,94 % | −40,45 % | 1 471 | 35,62 % |
| Plafond ouverture J+1 | 9 673,96 | +141,85 % | −43,20 % | 1 447 | 34,55 % |
| Plafond attente J+1/J+2 | 18 593,49 | +364,84 % | −46,26 % | 1 444 | 34,63 % |

Plafond seul défavorable ici ; attente deux séances +83,89points de rendement
mais DD plus profond de5,81points et taux gagnant inférieur. Pas d'amélioration
simultanée rendement/DD. Exposition moyenne88,72/88,20/88,61%, capital engagé
moyen7187,51/5511,72/6842,92USD. Validation finale :ATR scalaire9890signaux,
comptes/PnL/frais/DD/horizon/open11/fenêtres d'entrée et non-doublons PASS.
Courbes et trois résultats importés dans l'historique IHM. Même assistant,
pas une revue humaine indépendante.
Qualification5m complète des seules entrées tardives connue ex post, univers
rétrospectif/repliOHLC conservés : comparaison exploratoire, pas certificationlive.
[Protocole et suivi](q051_entry_ceiling_20261127.md).
Archives : `artifacts/research/us_q051_entry_ceiling/20261127-v1`.

## 2026-11-26 — Q051 TOP10 : baisse préalable puis reprise journalière

**TERMINÉ / CONTRÔLES PASS / NO_GO DE CES RÈGLES.** Même référence
Q051 témoin TOP10 à15 237,79USD / +280,94% / DD−40,45%, 2021–1octobre2026,
4 000USD continus. Après TOP10%OracleH10→TOP10LONG per-symbol (score>.50,
AUCcalibration≥.50), conserver une baisse≤−10%deJ−22àJ−2 puis une ou deux
clôtures en hausse, entréeopenJ+1. Cas principal : deux clôtures. Témoin de
baisse seule pour séparer la baisse du début de reprise. Respectivement
9 890/3 131/1 506/722sélections avant risque ; aucun manque d'historique,
aucun remplacement. SL5/open11, frais et dimensionnement identiques, sans
B4/vol20/régime. Huit tests causaux passent, 9 890 signaux contrôlés en calcul
scalaire ; 1 443 clôtures et 1 471 trades du témoin reproduits sans écart.

| Cas | Capital final USD | Rendement | DD max intraday | Trades | Gagnants |
| --- | ---: | ---: | ---: | ---: | ---: |
| Témoin TOP10 | 15 237,79 | +280,94 % | −40,45 % | 1 471 | 35,62 % |
| Baisse seule | 7 937,66 | +98,44 % | −42,38 % | 827 | 36,03 % |
| Baisse + une clôture en hausse | 5 207,96 | +30,20 % | −41,75 % | 625 | 36,16 % |
| **Baisse + deux clôtures (principal)** | **3 969,86** | **−0,75 %** | **−42,60 %** | **401** | **34,16 %** |

Exposition moyenne88,72/60,44/47,20/30,29%. Le cas principal conserve211titres
dans les signaux, en traite203, profit factor0,995 contre1,183. Il dégrade
rendement etDD malgré moins de capital engagé. 2021–2022 plus défavorables que
le témoin et participation à2023 beaucoup plus faible. Pas de recherche de
seuils après résultat ni promotion ; période déjà étudiée, univers rétrospectif,
intradaypartiel/repliOHLC conservés. Rapporteur corrigé séparément pour le nom
`quantity` du CSV ; aucun effet sur les simulations. Quatre cas importés dans
l'historique IHM. Même assistant, pas revue humaine indépendante.
Pas E10 (pullback aprèsOracle) ni retour à la moyenne intraday. Archivesv2 :
`artifacts/research/us_q051_decline_rebound/20261126-v2`.
[Protocole et suivi](q051_decline_rebound_20261126.md).

## 2026-11-15 — Q051 simple bleu, TOP10 LONG contre TOP5 (+206,51 %)

**TERMINÉ ET VALIDÉ — PLUS DE RENDEMENT, DD PLUS PROFOND.** Demande portant
sur le Q051 simple de la capture, sans vol20/cov60, filtre SPY ou B4/DD15.
2021–1 octobre 2026, 4 000 USD continus, mêmes six modèles annuels H10,
TOP10 % Oracle (179) → TOP5 ou TOP10 LONG, score >0,50 / AUC calibration ≥0,50,
SL5/open11, entrée daily J+1 sans confirmation, position complète, risque
1,25 %, poids20 %, achats1×/capacité margin2×, mêmes contraintes et frais8pb.
Le TOP5 est rejoué en parallèle pour contrôler les évolutions d'implémentation
depuis l'archive initiale : **+206,51 % / DD−36,89 %** et toutes ses 1 443
clôtures de capital sont reproduits à l'identique.

| Cas | Capital final USD | Rendement | DD maximal | Trades | Gagnants |
| --- | ---: | ---: | ---: | ---: | ---: |
| TOP5 témoin | 12 260,32 | +206,51 % | −36,89 % | 1 234 | 35,01 % |
| TOP10 | 15 237,79 | +280,94 % | −40,45 % | 1 471 | 35,62 % |

Exposition moyenne83,43→88,72 %, capital engagé moyen5 461,32→7 187,51 USD,
frais2 024,07→2 741,00 USD. TOP10 ajoute74,44points de rendement mais3,56points
de DD ; profit factor1,19→1,18. DD annuels tous plus profonds avec TOP10,
2026 partiel +7,87 % contre +39,50 %. Aucun avantage universel ni amélioration
importante du taux gagnant. Validation indépendante PASS des configurations,
sources, comptabilité, frais, DD, choix/chronologie des entrées et open11 ;
5 811 fichiers de marché revérifiés. Réutilisation des sélections déjà
validées :6 073 /9 890signaux, sans remplissage. Pas de nouveau modèle,
Predict, fournisseur/LLM, SQLwrite, ordre ou paramètre de production modifié.
Archives partielles5m/repliOHLC, univers rétrospectif et période déjà étudiée.
Historiques `20261115_q051_classic_control_top5` et
`20261115_q051_classic_top10`.
[Protocole, courbes et résultats annuels](q051_simple_top10_20261115.md).

## 2026-11-15 — Q051 vol20/régime, TOP10 LONG ou score LONG >0,60

**TERMINÉ ET VALIDÉ — TOP10 AMÉLIORE RENDEMENT ET DD SUR CETTE PÉRIODE.**
Même témoin annuel causal 2021–1 octobre 2026, 4 000 USD continus, TOP10 %
Oracle H10 (179/1 790), AUC de calibration ≥0,50 inchangée. Deux variantes
indépendantes : TOP10 LONG au lieu de TOP5, ou TOP5 avec score strictement
>0,60 au lieu de >0,50. Portefeuilles entièrement rejoués ; configurations
numériques de capital, protections et risque identiques au témoin : SL5/open11,
position complète, entrée journalière J+1, vol20/cov60/régime, plafond achats1×,
sans B4/DD15, TP, trailing, confirmation, facteurs, corrélation ou filtre options/GPT.

Sélections reproduites/comptées indépendamment : 6 073 signaux témoin,
9 890 TOP10, 3 342 score>0,60. Aucun remplissage après rejet. Résultats :

| Variante | Capital final USD | Rendement | DD max intraday | Trades | Gagnants |
| --- | ---: | ---: | ---: | ---: | ---: |
| Référence TOP5 / >0,50 | 9 039,00 | +125,98 % | −24,29 % | 940 | 36,17 % |
| TOP10 / >0,50 | 10 035,92 | +150,90 % | −17,58 % | 1 112 | 36,33 % |
| TOP5 / >0,60 | 8 398,68 | +109,97 % | −20,29 % | 615 | 36,42 % |

Exposition moyenne 44,76 / 45,67 / 33,43 % ; frais 862,12 / 923,44 / 603,23 USD.
TOP10 gagne 24,92 points de rendement et réduit le DD de 6,71 points, sans
amélioration importante du taux gagnant. Avantage annuel non uniforme : moins
bon en 2024, meilleur en 2025–2026. Pas de preuve prospective/robustesse nouvelle.
Validation indépendante PASS des sélections, configurations, capital, P&L,
frais, DD et chronologie J+1/open11, 55 tests ciblés passent. Prix/rapports
figés, pas d'entraînement, nouveau Predict, fournisseur/LLM, SQLwrite, ordre
ou réglage de production modifié. Limites intraday/secteurs/univers rétrospectif
du témoin maintenues. Import IHM finalisé séparément après incident de statut,
sans toucher aux résultats économiques ; reçus d'incident conservés.
Historiques `20261115_q051_vol20_top10_score050` et
`20261115_q051_vol20_top5_score060`. Courbe capital/DD, données détaillées et
ventilations annuelles sous `artifacts/research/us_q051_selection_variants/20261115-v1/`.
[Fonctionnement détaillé de Q051 et résultats complets](../Q051.md).
Variables vérifiées : Oracle 173, per-symbol LONG/SHORT 24 par branche.

## 2026-11-15 — Q051 vol20 + régime, sortie H5 contre H10

**TERMINÉ ET VALIDÉ — H5 AUGMENTE LE TAUX GAGNANT MAIS DÉGRADE RENDEMENT/DD.**
Contrefactuel du témoin annuel causal 2021–1 octobre 2026, 4 000 USD continus,
mêmes 6 073 signaux TOP10 % Oracle → TOP5 LONG per-symbol, score >0,50 et
AUC de calibration ≥0,50. Unique différence de configuration : détention
10 →5 séances, vente open6 au lieu d'open11. Modèles H10 conservés, SL5,
sans TP/trailing, position complète, entrée openJ+1, budget vol20/cov60 et
régime, plafond d'achat 1×, B4/DD15 désactivés, frais 8pb par opération.
Portefeuille entièrement rejoué avec capital libéré par les sorties.

H5 : **6 523,27 USD / +63,08 % / DD −32,17 % / 1 240 trades / 44,27 % gagnants**,
contre H10 : **9 039,00 USD / +125,98 % / DD −24,29 % / 940 / 36,17 %**.
Gain moyen gagnant 40,63 contre 64,42 USD, frais 1 247,35 contre 862,12 USD.
Engagement moyen 39,91 contre 44,76 %. H5 perd 21,42 % en 2025 contre +1,84 %
au témoin. DD H5 du sommet du 29 novembre 2024 au creux du 20 novembre 2025.
Les 711 sorties temporelles sont vérifiées à open6, 480 en 5m qualifié et
231 sur repli journalier. Validation indépendante PASS des frais, du capital,
du DD et des prix/horaires, 16 tests natifs ciblés passés. Couverture intraday
partielle identique en méthode au témoin ; résultat exploratoire sur période
déjà étudiée, aucune configuration de production modifiée. Aucun entraînement,
nouveau Predict, fournisseur, LLM, SQLwrite ou ordre. Historique IHM
`20261115_q051_vol20_regime_h5`.
[Protocole, résultats annuels et limites](q051_vol20_regime_h5_20261115.md).

## 2026-11-15 — CALL/PUT + OI, couverture et direction sur TOP10 % Oracle puis TOP5 LONG

**AUDIT TERMINÉ — PETIT SIGNAL SUR ORACLE H5, AUCUN GAIN ROBUSTE APRÈS TOP5.**
Piste abandonnée par l'utilisateur le 15 novembre : pas de raccordement du
filtre options à Q051 ni de nouvelle optimisation de cette piste.
Univers tradable figé de 1 790 titres : snapshots reçus au moins une fois pour
1 652 (92,29 %), barres options 30Min pour 1 615 (90,22 %). Score combiné
qualifié au moins une fois pour 1 024 (57,21 %), moyenne quotidienne 12,21 %
sur 45 séances ; dernière séance du 13 novembre : 90 (5,03 %) avec lecture
avant décision ASOF72h, contre zéro avec le lecteur natif. Défaut identifié :
réception après minuit NY rejetée même avant la décision suivante. Correction
de qualification isolée à la recherche, production inchangée.

Modèle annuel H10 db80b0, données d'entraînement arrêtées fin 2025 ; classements
historiques reconstruits en novembre, pas un suivi prospectif. Croisement
options/rangs sur 23 dates du 14 septembre au 14 octobre ; absence de scores
de ce batch du 15 octobre au 12 novembre, aucune disponibilité inventée.
TOP179 Oracle : 848 cas couverts, 397 retenus ; direction dominante pendant
H5 **50,24 → 55,67 %**, H10 **47,82 → 51,64 %**, AUC **0,561 / 0,567**.
Trades LONG indépendants SL5, frais 8pb par côté, open6/open11 : taux gagnants
**42,81 → 46,85 % / 31,72 → 31,99 %** sur dates communes. Pas un rendement
de portefeuille Winner. TOP5 per-symbol : 36 cas couverts, dix retenus pour
huit sociétés, AUC **0,500 / 0,533** ; résultats trop petits et sensibles à la
couverture, taux gagnants retenus inférieurs à ceux des 155 TOP5 complets.
Contrôles sans chevauchement non concluants après per-symbol. Aucun filtre
ajouté à Q051. 66 exports bornés/scellés sans troncature, validation indépendante
PASS, quatre tests ciblés, zéro appel fournisseur/LLM, entraînement, nouvelle
inférence, écriture SQL ou ordre.
[Couverture, méthode, comparaisons et limites](options_top10pct_top5_h5_h10_20261115.md).

## 2026-11-15 — Après SL5, retours au-dessus du prix d'achat à H10

**AUDIT DESCRIPTIF TERMINÉ, AUCUNE SUPPRESSION DU SL SIMULÉE.** Q051 vol20/régime
annuel2021–1octobre2026 : sans TP,139/544stops (25,55 %) sont positifs à la
clôture H10 ; avec TP20,156/577 (27,04 %). À open11 :148/544 (27,21 %) et
168/577 (29,12 %). Positif=cours>achat initial, brut, pas simplement>prix du stop.
Tous les cours d'échéance observés. Pics au-dessus de l'achat à un moment du
parcours :98,16/98,44 %, incluant les mouvements avant SL et même minimes,
donc pas un taux de récupération après stop. Sur des séances postérieures au
jour du stop,49,08/52,34 % repassent l'achat avantH10, borne inférieure excluant
le jour même. Moyennes H10 de tous les stoppés−4,33/−4,18 %. Ne démontre pas
qu'ignorer le stop améliore le portefeuille. ValidationPASS1 121trades, prix
figés complétés uniquement pour les dernières échéances depuis caches de prix
qualifiés, zéro appel externe/SQLwrite/ordre ou changement de configuration.
[Détail des définitions, observations et limites](q051_stops_revenus_positifs_h10_20261115.md).

## 2026-11-15 — Q051 vol20 + régime, TP20 contre absence de TP

**TERMINÉ — TP20 N'AMÉLIORE PAS LE COMPROMIS RENDEMENT/DD.** Unique paramètre
modifié, TP null →20 %. Même référence annuelle
causale2021–1 octobre2026, 4 000USD continus, TOP179→TOP5 per-symbol avant seuils
score>.50/AUC≥.50, mêmes6 073signaux, SL5/open11, vol20/cov60/régime, frais8pb.
Pas de Global, nouveau modèle ou changement des autres contrôles de risque.
Replay de tout le portefeuille avec réutilisation du capital, pas un plafonnement
des seules anciennes sorties H10. STOP prioritaire lors de collision SL/TP dans
une même bougie sans ordre connu. Configuration témoin et seule différenceTP
vérifiées ;31tests de protection passent. Résultat TP20 : **6 909,46USD /
+72,74 % / DD−21,85 % / 990trades / 35,05 %gagnants**, contre9 039,00USD /
+125,98 % / DD−24,29 % / 940trades / 36,17 %gagnants pour le témoin sans TP.
77sorties TP dont13gaps plafonnés selon le moteur conservateur ;336sorties
temporelles et577stops. Engagement moyen43,83 % contre44,76 %. Perte de53,24points
de rendement pour2,44points de DD en moins. Gains moyens55,77/64,42USD et pertes
moyennes−25,92/−28,04USD (TP20/témoin). Validation indépendante PASS sur1 443séances,
frais, comptabilité, configurations, TP réellement exécutés et historique IHM.
Comparaison exploratoire sur la période déjà auditée, modèles annuels causaux
mais choix TP20 après observation des pics ; couverture5m partielle conservée.
Historique `20261115_q051_vol20_regime_tp20`. Aucun changement PAPER ni appel externe.
[Protocole et suivi](q051_vol20_regime_tp20_20261115.md).

## 2026-11-15 — Diagnostic des sorties H10 de Q051 vol20 + régime

**AUDIT DESCRIPTIF TERMINÉ, PAS UNE NOUVELLE STRATÉGIE.** Référence annuelle
causale 2021–1 octobre 2026 : 396 sorties open11 sur 940 trades clôturés,
193 symboles. Rendement net par trade : moyenne **+8,68 %**, médiane **+7,14 %**,
minimum−5,37 %, maximum+42,11 %. Pic de prix pendant la détention jusqu'à la
vente : moyenne **+13,83 %**, médiane **+11,63 %**, maximum+46,43 %. Pic strict
sur les dix séances hors ouverture de vente : moyenne+13,69 %, médiane+11,55 %.
340/396 gagnants (85,86 %) dans ce groupe conditionné à l'absence de sortie
sur stop ; ne remplace pas le taux global36,17 % et ne prouve pas l'intérêt
d'un TP. Même mélange 5m qualifié/repli daily que le replay, aucun cours
postérieur à la vente utilisé. Source et calendrier vérifiés, P&L réconcilié.
Zéro SQLwrite, téléchargement, ordre ou changement de configuration.
[Distributions, ventilation annuelle et méthode](q051_h10_sorties_temporelles_20261115.md).

## 2026-11-15 — Global Ranking H10 dans Q051 vol20 + régime

**TERMINÉ — SIX GLOBAL ANNUELS ENTRAÎNÉS, TROIS REPLAYS, VALIDATION PASS.**
Comparer le TOP5 per-symbol témoin, le TOP5 Global H10 et la fusion des rangs
50/50, dans le même TOP10 % Oracle ; seuils per-symbol LONG>0,50 et AUC de
calibration≥0,50 maintenus après sélection, sans remplissage. Même Q051
vol20/régime/SL5/open11, capital 4 000 USD continu entre 2021 et le 1 octobre
2026. Global absent des modèles/scores actuels : six nouveaux LambdaRank H10,
backend et réglages figés avant test ; validation chronologique passée/purgée.
Les scores ne sont pas des probabilités de hausse. Résultats :

| Classement | Capital final | Rendement | DD max intraday | Trades / gagnants | Engagement moyen |
| --- | ---: | ---: | ---: | ---: | ---: |
| Per-symbol témoin | 9 039,00 USD | +125,98 % | −24,29 % | 940 / 36,17 % | 44,76 % |
| Global H10 | 4 007,43 USD | +0,19 % | −17,70 % | 155 / 30,32 % | 9,95 % |
| Fusion 50/50 | 8 366,86 USD | +109,17 % | −23,54 % | 674 / 35,31 % | 36,45 % |

**NO-GO pour ajouter ce Global à la référence.** La fusion améliore 2021/2023,
mais dégrade les quatre autres années. Elle perd 16,80 points de rendement
pour seulement 0,75 point de DD en moins et réduit le taux gagnant. Le Global
seul investit beaucoup moins sans avantage économique. Aucun réglage de poids
recherché après résultats. Témoin reproduit exactement, 16 scores Global absents
sur 258 297 lignes Oracle sans modifier la sélection du témoin sur cohorte commune.
Onze tests passent ; causalité des six modèles, comptabilité et parité IHM PASS.
Modèles hors échantillon en chronologie ; univers contemporain, prix révisés et
replis OHLC daily gardés comme limites, sans certification PIT/live complète.
Trois résultats dans l'historique `20261115_q051_global_*`, archives sous
`artifacts/research/us_q051_global_rank_h10/20261115-v1/`. Zéro appel fournisseur,
broker ou SQLwrite, aucun changement du pipeline PAPER.
[Protocole et suivi](q051_global_rank_h10_comparaison_20261115.md).

## 2026-11-15 — Q051 vol20 + régime, même batch c59bed sur 2021–2026

**TERMINÉ — RÉTROSPECTIF AVEC ANTICIPATION EXPLICITEMENT AUTORISÉE, NON HORS ÉCHANTILLON.**
Demande utilisateur après constat que `model-factory-20261114122842-c59bed`
ne possède pas les branches annuelles LONG2021–2024 et que son Oracle causal
commence en2022. Même dernier fold Oracle et même dernière tête LONG par titre
sur toute la période2021–13novembre2026, sans réentraînement ni changement de dates.
Les poids et AUC peuvent être futurs par rapport aux décisions historiques :
ce biais reste nommé dans les fichiers, le rapport et l'historique IHM.
TOP179Oracle→TOP5LONG avant seuils score>0,50/AUCcalibration≥0,50, sans remplissage.
Q051 natif :4 000USD continus, SL5/open11 sans TP/trailing/confirmation/renforcement,
risque1,25 %, poids20 %, achats1×/capacité margin2×, minimum50USD, vol20/cov60,
SPYJ>98 %SMA200, B4/DD15/facteurs/secteurs/corrélation/options/GPT désactivés.

**11 630,38USD finaux / +190,76 % / DDintraday−28,04 % / 979trades,
365gagnants–614perdants / 37,28 %gagnants.** Moyennes gagnant/perdant
+69,43/−29,48USD ; détention14,50/5,36jours calendaires. Engagement moyen
2 607,40USD (45,49 %equitycourante), maximum8 487,22USD ; frais947,85USD,
intérêts0. Années2021→2026 :+15,90/−13,03/+28,91/+22,05/+6,43/+72,26 %,
2026 partiel jusqu'au13novembre, sans remise à zéro annuelle.

Première tentative arrêtée au19octobre2026 sur TKOMY détenu sans cours daily.
Alpaca SIP bloqué, Yahoo200 :20séances manquantes qualifiées en USD avec7ancrages
OHLC concordants (écart relatif maximal3,4e−8), aucun split, aucune ligne canonique
écrasée. Complément local explicite `yahoo_daily_research`, pas du SIP ni une preuve
PIT ancienne. Scores réutilisés ; simulation entièrement rejouée, pas de suppression
de position ni de prix inventé. Deux GET de réparation, aucun appel broker ni SQLwrite.
Statut de couverture incomplète maintenu :19dates Oracle sous93 % et repli OHLCdaily.

Validation finalePASS sur1 474séances, comptes de trades, rendement continu/annuel,
parité IHM et disclosure d'anticipation ; mêmes poids vérifiés sur2 619 007lignes,
7 098signaux. Suites initiale16tests et reprise14tests passent. Modèles d'origine,
contrôles causaux standards et pipeline PAPER inchangés ; aucun score rétrospectif
non causal injecté dans les tables servables. Historique
`20261114_q051_c59bed_retrospective`, racine
`artifacts/research/us_q051_same_batch_retrospective/20261114-v1/`.
[Protocole, limites, reprise et bilan annuel](q051_c59bed_retrospectif_20261114.md).

## 2026-11-14 — Déploiement PAPER de la référence Q051 vol20 + régime

**RACCORDEMENT ACTIVÉ — VALIDATION TECHNIQUE, PAS DE NOUVEAU RENDEMENT.**
`us_pipeline.q051_vol20_regime.enabled: true` conserve le parcours de référence :
Oracle H10 TOP10 % du modèle complet → TOP5 LONG per-symbol avant seuils
score>0,50/AUC≥0,50, sans remplissage, position complète, entrée openJ+1
sans confirmation, SL5/open11 sans TP/trailing/renforcement. Risque1,25 %,
poids20 %, achats1×/capacité margin2×, covariance60séances/volatilité20 %,
SPYJ>98 %SMA200, B4/DD15/facteurs/secteurs/corrélation/options/GPT désactivés
sur ce parcours seulement. Limites de concentration reprises du RiskConfig
réellement utilisé par la référence Winner :10entrées/90jours,3pertes puis
90jours d'exclusion. Aucun preset de capital résolu ; equity, positions et
ordres ouverts réellement lus pour chaque compte. Les anciennes campagnes
gardent leur configuration et leurs protections.

Décision utilisateur : seuil93 % sur les membres du modèle actuellement
activeETtradable chez Alpaca, sans diminuer l'univers1790 ni TOP179. Reçu
Alpaca frais, PAPER et dernière séance uniquement, listes/empreintes scellées.
Les prédictions hors périmètre négociable ne gonflent pas le numérateur.
Le contrôle standard des autres prédictions/backtests n'est pas modifié.
Lecture actuelle14novembre :1738négociables/1790,52hors dénominateur ;
1643prédictions couvertes,**94,53 %**, minimum1617. Le dénominateur est dynamique,
pas une constante1734 provenant du premier audit. Aucun prix ni score inventé.

Prédiction réelle de la séance13novembre terminée avec le modèle
`model-factory-20261107222627-db80b0` : TOP179 → cinq LONG, **CTVA,ZS,FLEX,IONS,GLW**.
Sélection `q051-7f930187d5404f26b39e1b5c94a7614e`, archives sous
`artifacts/q051_paper/` ; scores et traçabilité enregistrés dans les tables
Oracle canoniques. Contrôle READ ONLY des trois comptes default/test1/test2
PASS, données J et covariance qualifiées, aucun capital de secours.
Prévisualisation des quantités également PASS sur les trois comptes :3/3/4titres
de quantité positive après budget vol20, sans cible ni ordre publié. Reçu
`artifacts/operations/q051_paper_activation/20261114-sizing-preview/readiness.json`.
Preuves : `artifacts/operations/q051_paper_activation/20261114-readiness/`
et `20261114T123259Z-prediction/`. Aucun ordre envoyé ni watcher démarré
pendant ces vérifications.550tests de régression passent ; vérification
supplémentaire de l'indépendance vis-à-vis des presets également passée.
Le batch partage la sélection10 et isole les décisions/claims11/12 par compte,
vérifie le watcher avant12, conserve SL et échéance depuis les fills réels.
L'exécution effective dépend encore de l'admission broker et du prix d'ouverture ;
aucune reproduction du rendement historique n'est annoncée.
[Contrat opérationnel et commandes de validation](../operations/q051_vol20_regime_paper.md).

## 2026-11-09 — TOP20 % Oracle → A2 → vol20/régime : test économique

**ABANDONNÉ PAR L'UTILISATEUR LE 10 NOVEMBRE — 5/5 REPLAYS, VALIDATION PASS.** Suite à l'audit
2 452signaux après régime, variante principaleTOP358Oracle→A2, sans per-symbol,
avec SL5/open11, position complète, vol20/60séances et SPYJ>98 %SMA200.
Mêmes modèles annuelsH10,4 000USD continus2021–01/10/2026, risque1,25 %,
poids20 %, achats1×/capacité2×,B4off, pas deTP/trailing/add. Comparaisons sur
même contexte passé qualifié : openJ+1, attente10h30NY, A2 ; stress25pb sur
A2 et open contre8pb au primaire.314 028candidats communs,2 835événements A2
confirmés dont2 452après régime, sans conditionnement sur le futur PnL.
114tests passent, parité économique cohorte complète/événements seuls avec
budget actif, lecteurs de prix concordants sur548/574/576symboles de trois
journées. Correction prouvée d'un mark périmé après entrée tardive sur5m
partiels : garder le prix récent, branche journalière standard inchangée.
Référence Q051vol20/régime +125,98 %/DD−24,29 % reprise avec qualification
précédente et delta de code limité au mark programmé. Prix supplémentaires
partagés par les nouveaux contrôles ; référence différente d'univers, pas
une ablation à elle seule. Secours daily adverse après entrée tardive à compter.
Deux workers au départ, puis quatre à la demande utilisateur ; cinq imports IHM,
bilans et courbes/SPY consolidés le10novembre à03h23Paris. Reçus initiaux de
collision de réservation conservés ; aucun doublon de calcul ni échec économique.
Aucun nouveau modèle, fournisseur, écriture SQL, ordre ou changement de config.
Racine `artifacts/research/us_a2_top20pct_economic/20261109-v1/`.
Premier résultat du10novembre : A2 **4 519,04USD/+12,98 %/DD−30,24 %/
35,19 %gagnants**,824sorties (290/534),831entrées/sept positions ouvertes.
Capital moyen1 879,46USD (43,41 %équité), maximum4 676,94USD. PnL gagnant/perdant
moyen+49,93/−26,20USD, détention14,54/5,82jours calendaires. Années :
+15,53/−2,80/+5,64/−8,64/−17,42/+26,22 %. Validation préliminaire PASS : comptes,
horloges et budget ;29entrées avec borne adverse daily, couverture native
incomplète maintenue. Import IHM `20261109_a2_20pct_a2_v1`. Inférieur au repère
Q051per-symbol vol20/régime +125,98 %/DD−24,29 %, avec univers différent.
Résultats finaux appariés : openJ+1 **+8,19 %/DD−36,30 %/31,06 %gagnants**,
2 733trades ; attente10h30 **+9,01 %/DD−36,64 %/32,07 %**,2 728trades.
A2 améliore le rendement de4,78points et le taux gagnant de4,13points contre
open, avec6,06points de drawdown en moins, mais son gain absolu reste faible.
Stress25pb/opération : A2 **−15,34 %/DD−44,27 %/35,94 %**,807trades ;
open **−20,55 %/DD−46,27 %/31,34 %**,2 569trades. A2 reste relativement
meilleur, sans résistance suffisante aux coûts. Aucun avantage statistique
indépendant démontré, pas de remplacement de Q051. Validation finale PASS :
comptes globaux/annuels, horloges causales, budget vol20 et équité finale.
Couverture intraday incomplète maintenue dans les cinq rapports ; bornes daily
adverses à l'entrée A2/open/wait/stressA2/stressopen :29/0/194/31/0.
Tous les résultats et le graphique sont sous la racine ci-dessus ; aucune relance.
Vérification après abandon :114tests repassés (50,20s),16sources figées encore
identiques. Le raccordement facultatif `winner_entry_timing_source=None` reste
inactif dans les appels standards ; seuls les scripts de recherche et les tests
fournissent ce callback. Aucun raccordement de cette piste au pipeline, watcher
ou exécution réelle, aucun changement des profils/config de production.
Le replay Q051 de référence a reproduit à l'octet les six sorties économiques
archivées ; le correctif ultérieur de mark ne concerne que les entrées
programmées expérimentales. Aucune régression détectée dans ce périmètre,
sans garantie générale sur l'ensemble du projet. Code et preuves conservés,
pas de suppression ni de retour arrière global des modifications partagées.
[Protocole, contrôles, limites et suivi](a2_top20pct_backtest_20261109.md).

## 2026-11-09 — A2 : élargissement TOP20 % Oracle, fréquence

**AUDIT TERMINÉ — FRÉQUENCE SUFFISANTE EN DIRECT, PAS DE NOUVEAU PNL.** Demande utilisateur après
rareté sur TOP5 per-symbol. Variante principale : TOP358Oracle (20 % de1 790)
→A2 sans per-symbol ; comparaison sur mêmes prix avec TOP179direct, ancien
TOP5per-symbol et TOP358→TOP5per-symbol. Règles A2, seuils, régime, OraclesH10
annuels et période2021–01/10/2026 inchangés.516 594candidats/1 443séances/
1 174titres. Archives scellées existantes ; aucun nouvel entraînement,
API/SQL/ordre ou changement de production. Accélération vectorisée vérifiée
par neuf tests détecteur, dont parité scalaire201fenêtres ; conservation des
24anciens signaux exigée à la fin. Compter après régime et sans chevauchement,
présence des prix distincte d'un vrai achat, pas de promesse de rendement.
Résultats après régime, mêmes données : ancienTOP5per-symbol22signaux/21titres,
TOP10 %direct**1 243/366**, TOP20 %direct**2 452/537**, TOP20 %→TOP5per-symbol
**23/20**. Le retrait du plafonnementTOP5 explique22→1 243 ; le doublement du
pool direct explique1 243→2 452 (+97,3 %), pas un gain de rendement démontré.
Principale :314 028contextes qualifiés/516 594 (60,79 %),10 217ranges,
2 835confirmations,2 452après régime,2 190espacées11séances,2 368avec prix
qualifié. Par année après régime2021–2026au01/10 :455/181/492/411/450/463.
878séances avec signal, moyenne1,70sur1 443, maximum22. Gate de fréquence
passe pour les pools directs, échoue pour lesTOP5. Validation PASS : compteurs
annuels/candidats et**6 073décisions anciennes identiques** (rejets/couverture/
ranges/confirmations),24anciens horaires conservés. Aucun PnL/DD ou achat
A2 mesuré, aucune promotion ;202 566contextes inconnus et84preuves de prix
non qualifiées parmi les signaux après régime. Le scénario est désormais
assez fourni pour une comparaison économique exploratoire, pas encore validé.
Racine `artifacts/research/us_a2_oracle_top20pct/20261109-v1/`.
[Protocole, contrôles et suivi](a2_oracle_top20pct_frequence_20261109.md).

## 2026-11-09 — Q051 vol20/régime : raccordement A2 range M15, pilote

**RACCORDEMENT TESTÉ — FRÉQUENCE A2 INSUFFISANTE, AUCUN PNL A2.** Hook optionnel
de simulation pour entrée5m après confirmation M15+930s, prix actuel d'exécution
et budget vol20/régime revalidés ; pas de changement du flux journalier par défaut,
ni de live/config.yaml/ordre.109tests passent dont7nouveaux. Mêmes candidats
Q051/per-symbol annuels2021–01/10/2026,4 000USD continus, SL5/open11,
pas de TP/trailing/add. Range20M15 figé àJ, impulsion12avant≥2ATR, ATR14,
largeur0,8–5ATR/deux touches espacées ; rebond haussier sur support àJ+1,
invalidation si clôture sous borne−tolérance, aucune interpolation/traversée
de M15 inconnue. Seuils figés avant PnL, pas règles vidéo audio certifiées.
6 073candidats archivés ; contexte commun déterminé avantJ+1. Gate après régime :
60signaux/20titres/30nonchevauchants et4années≥5signaux. Si gate passe : témoin
original reproduit exactement, témoin contexte commun, attente10h30NY, A2 ;
stress25pb sur commun/A2. Si gate échoue, aucun rendement ni assouplissement.
Racine `artifacts/research/us_q051_range_support_a2/20261109-v1/`. Couverture5m
partielle conservée ; secours daily après entrée tardive = borne adverse, creux
possiblement antérieur à l'achat, à compter explicitement. Aucun résultat
économique annoncé au lancement. Bilanv1 :20signaux après régime/19titres,
3 906contextes qualifiés. Reprise de contexte en SQL lecture seule :73 332
bougies supplémentaires, aucun prix archivé remplacé, règles/seuils inchangés,
archivesv1 préservées. Racine active `artifacts/research/us_q051_range_support_a2/20261109-v2/`.
Sur6 073candidats :4 153contextes qualifiés,1 920encore incomplets,97ranges,
24rebonds,**22après régime sur21titres et22nonchevauchants**. Par année :
3/1/4/4/5/5. Vingt opens d'exécution avec base daily/raw compatible, EDU/SIRI
refusés pour base incompatible. Ce ne sont pas20trades exécutés/gagnants.
Gate60signaux/30nonchevauchants/4années≥5échoue ; pas de backtest économique
A2 ou de stress, pas de seuil assoupli. Validation compteurs/horloges PASS.
La reproduction intégrale du témoin Q051vol20/régime est terminée :**courbes
daily/5m, trades, événements, risque5m et décisions budget identiques à l'octet
près** ; décisions régime identiques après renommage SMA, configuration identique.
**9 039,00USD/+125,98 %/DD−24,29 %/340gagnants sur940 (36,17 %)**, pas un PnLA2.
Faux rejet du validateur mémoire vsCSV, corrigé par comparaison des exports et
parsing round-trip sans relancer la simulation. Source pré-correction et reçu
FAILED sans violation préservés ; export postvalidé dans
v1/reference-postvalidated, propre isolationCOMPLETED, métriques recomputées et
provenance runtime explicite, import IHM `20261109_a2_baseline_all_v1`.
**Pilote clos non concluant par manque de fréquence/couverture**, aucune
promotion A2 ni modification du profil Q051 en production.
[Raccordement, règles, contrôles, limites et suivi](q051_ranges_m15_a2_test_20261109.md).

## 2026-11-09 — Vidéo ranges M15 : revue de faisabilité Q051 vol20/régime

**REVUE UNIQUEMENT — AUCUN NOUVEAU TEST ÉCONOMIQUE.** Document utilisateur
`ALPHA_TRADE_SPEC_STRATEGIE_VIDEO.md` lu ; reconstitution non certifiée,
paramètres proposés et non règles audio attestées. A2 (rebond confirmé au
support après impulsion) prioritaire, aucun test strictement identique trouvé.
C2/retest proche deP03, partiels/protection proches deP02/P06 ; B symétrique
LONG proche deP07 mais autre motif, fréquence à auditer avant PnL. B SHORT ne
s'intègre pas silencieusement au témoin LONG-only.
Bougies M15 constructibles depuis trois5m complètes ; couverture à qualifier.
Budget vol20/régime actuellement limité au daily : vrai raccordement du risque
à l'entrée intraday nécessaire. OracleJ disponible après clôture, exécution
J+1 au plus tôt ; intégrer le délai SIP sans fill rétroactif. Protocole conseillé :
ne changer que l'entrée A2, SL5/open11 et budget20/régime conservés, contrôles
de couverture et d'attente, pas de TP/partiels/H4 empilés. Document relève
aussi8h de contexte proposé contre6h30 de séance et ratio inside tautologique
si bornes max/min de la même fenêtre. Aucun code moteur, configuration, SQL,
ordre ou nouvel entraînement modifié/lancé.
[Audit, antécédents et protocole proposé](q051_ranges_m15_video_faisabilite_20261109.md).

## 2026-11-09 — TOP5 fusion relative per-symbol/per-sector 50/50

**EXTENSION 2026 TERMINÉE ET IMPORTÉE** après remise du bilan 2021–2025 : mêmes quatre variantes
continues, jusqu’au 01/10/2026 pour comparaison avec Q051 vol20/régime +125,98 %.
Oracle/per-symbol annuels archivés inchangés, modèles sectoriels 2026 seuls à
préparer sur données fin2025, inférence SQL lecture seule avec reproduction
des scores per-symbol archivés exigée. Capital/positions continus depuis2021.
Racine neuve `artifacts/research/us_q051_rank_fusion/20261109-v2-2026/`, prérequis
dans `artifacts/research/us_q051_per_sector/20261109-v5-2026/`. Aucun résultat
2026 annoncé au lancement, aucune modification de production. Préparation
terminée :22 modèles sectoriels,31 209 scores per-symbol reproduits exactement,
sélections2021–2025 identiques aux archives v1 ;1 443 séances/7 215 signaux par
variante. Quatre replays terminés sans échec de calcul ; validation PASS,
courbes2021–2025 strictement identiques (écart0), compteurs annuels/globaux et
capital final rapprochés. Résultats continus2021–01/10/2026 : Q051 fusion
**+5,26 %/DD−53,38 %/33,02 % gagnants**, témoin relatif sur mêmes candidats
**+202,67 %/DD−32,74 %/36,71 %** ; avec vol20/régime, fusion
**−11,78 %/DD−41,69 %/33,44 %**, relatif **+104,00 %/DD−22,00 %/36,49 %**.
Témoins historiques avec seuils : Q051 **+206,51 %/DD−36,89 %/35,01 %**,
vol20/régime **+125,98 %/DD−24,29 %/36,17 %**. Fusion50/50 non retenue après
extension2026 également. Le relatif réduit le DD au prix d’une partie du
rendement face aux témoins, mais change population et seuils simultanément.
Quatre imports IHM et graphique disponibles ; couverture intraday incomplète
avec secours OHLC daily conservée. Aucun changement de production.

**TERMINÉ — QUATRE REPLAYS IMPORTÉS ; FUSION 50/50 NON RETENUE.** GO utilisateur pour
combiner les deux scores. TOP179 Oracle fixé, population commune de candidats
ayant deux probabilités causales disponibles ; moyenne 50/50 des percentiles
de probabilité puis TOP5, égalités par rang Oracle/symbole. Ni seuil absolu
de probabilité >0,50 ni gate AUC≥0,50 : il s’agit d’une sélection relative,
pas d’une double confirmation LONG. Cinq candidats réellement sélectionnés
sur les1 255 séances, 6 275 signaux, minimum83 candidats doublement couverts.

Deux profils : Q051 et vol.20 %/60 séances + régime SPY >98 % SMA200, mêmes
Oracles annuels2021–2025, 4 000 USD continus, SL5/open11, entrée J+1 sans
confirmation, pas de TP/trailing, achats1×/capacité margin2×, B4 off, frais et
financement conservés. Deux témoins ajoutés : TOP5 relatif per-symbol sans
seuils, sur la même population commune, avec chacun des deux profils. Ils
isolent la pondération de la suppression des seuils ; anciens témoins conservés.
Scores v4 corrigés et sources/poids/availability vérifiés, aucun nouveau
training, Predict modèle, SQL, API, LLM, ordre ou changement de production.
Cinq tests passent ; entrées scellées avant simulation. Deux workers, fusions
en premier. Racine `artifacts/research/us_q051_rank_fusion/20261109-v1/`.
Résultats 2021–2025, mêmes 4 000 USD initiaux : Q051 fusion **+2,88 % / DD−53,38 % /
33,59 % gagnants (400/1 191)**, contre témoin per-symbol relatif sur la même
population, sans seuils : **+121,65 % / DD−32,74 % / 36,66 % (441/1 203)**.
Avec vol20/régime : fusion **−10,50 % / DD−41,69 % / 34,42 % (284/825)**,
témoin relatif **+50,91 % / DD−22,00 % / 36,36 % (320/880)**.
Anciennes références per-symbol avec seuils sur ces mêmes années : Q051
+119,72 %/DD−36,89 %, protégé +60,03 %/DD−24,29 %. La fusion détériore donc
rendement, DD et taux gagnant dans les deux comparaisons appariées. Pas de
promotion ni de recherche de poids après observation. Validation terminale PASS :
empreintes, compteurs des trades/vingt bilans annuels, courbes finales,
portefeuilles identiques et 6 275 signaux par sélection. Couverture intraday
incomplète avec secours OHLC daily conservée, résultats exploratoires sans
holdout inédit. Quatre courbes/imports disponibles, aucun changement de production.
[Protocole, seuils, contrôles et suivi](q051_fusion_rangs_20261109.md).

## 2026-11-09 — Oracle H10 + LONG per-sector : Q051 et protection vol.20 %/régime

**TERMINÉ — CINQ ANNÉES SCORÉES, DEUX REPLAYS IMPORTÉS ; PER-SECTOR NON PROMU.** GO utilisateur
confirmant Q051 puis ajout du profil de risque par défaut. Cinq ensembles annuels
2021–2025 : Oracles Q051 originaux strictement conservés, nouveaux LightGBM LONG
par secteur GICS, mêmes 24 features et cible SL5/open11, frais 8 pb/opération.
Fit/calibration purgés avant l’année testée, pas de simple synthèse du rang global.
TOP10 % Oracle → TOP5 LONG, score >0,50 et AUC du titre sous modèle sectoriel
sur calibration antérieure ≥0,50 ; aucun remplissage. Millésime de l’année
précédente également préparé pour reproduire le signal au changement d’année.
1 788 titres classés dans 11 secteurs, BAR/PHYS sans score ; secteurs actuels
figés, pas d’historique GICS certifié. Benchmark 2025 absent des anciennes
archives, reconstitué depuis deux fenêtres dont 1 258 dates OHLC/volume identiques.

Deux nouveaux replays continus à 4 000 USD : Q051, puis Q051 + budget volatilité
portefeuille20 %/60 séances et régime SPY >98 % SMA200. Plafond achats1×, B4 off,
entrée journalière sans confirmation, SL5 sans TP/trailing, open11. Comparaison
annuelle et globale avec per-symbol et sans filtre existants, bornés au même
31/12/2025. Pas de changement de moteur/production, téléchargement, LLM, ordre ou
écriture SQL. Trois tests de causalité/mapping/benchmark passent.
Les 110 modèles v3 sont complets, 15 212 effectifs train/calibration rapprochés.
Prédictions v3 arrêtées sur `date` pour 2022–2025 : benchmark SPY découpé avec
un index non réinitialisé, mauvais alignement dates/cours dans les features.
Les prédictions 2021 également invalidées. Reprise locale v4 avec benchmark
réindexé, mêmes poids/AUC/Oracles vérifiés, aucun réentraînement ni changement
du constructeur de features de production. Quatre tests passent, y compris
invariance d’index, couverture 2022 et contrôle du rendement SPY cinq séances.
Racine active `artifacts/research/us_q051_per_sector/20261109-v4/` ; deux workers.
Résultats **2021–2025 uniquement** : Q051 sans filtre +51,30 %, DD −74,62 %,
gagnants26,22 % ; per-symbol **+119,72 %, DD −36,89 %, gagnants34,51 %** ;
per-sector **−23,84 %, DD −51,79 %, gagnants31,39 % (124/395)**. Avec vol/régime :
sans filtre −8,33 %/DD−43,39 %/gagnants31,71 % ; per-symbol **+60,03 %/DD−24,29 %/
gagnants35,59 %** ; per-sector **−17,87 %/DD−37,12 %/gagnants31,48 % (85/270)**.
Taux sectoriels Q051 par année : 16,67/19,78/83,33/32,61/40,32 %. Le 83,33 %
de 2023 ne représente que six sorties, cinq titres entrés en2022 et HCI entré
Jan3 sur signalDec30 : aucun signal daté2023 retenu. Variante protégée : aucun
trade2023. Faible utilisation du capital (1 002,66/597,70 USD moyens), pas de
gain confirmé face au per-symbol. Validation terminale PASS :110 modèles,
1 697 sélections, dix bilans annuels recomptés ; coverage incomplète conservée.
Ne pas confondre ce bornage2025 avec le précédent +206,51 % allant jusqu’en2026.
[Protocole, modèles, contrôles et suivi](q051_oracle_per_sector_20261109.md).

## 2026-11-09 — Q051 : taux gagnant annuel avec/sans per-symbol, recomptage sans nouveau replay

**TERMINÉ — COMPTES ET CONFIGURATIONS VÉRIFIÉS.** Deux replays Q051 continus
2021–01/10/2026, 4 000 USD, mêmes modèles annuels et configurations de portefeuille
strictement identiques : SL5/open11, entrée journalière sans confirmation,
pas de TP/trailing, B4/régime/budget volatilité off, plafond achats 1×.
TOP10 % Oracle (179) → TOP5 LONG score >0,50/AUC ≥0,50 contre TOP179 brut,
dans l’ordre Oracle, sans per-symbol. Taux gagnants avec→sans : 2021
**33,00→22,91 %**, 2022 **28,16→18,84 %**, 2023 **40,35→34,44 %**, 2024
**36,21→25,59 %**, 2025 **35,44→32,05 %**, 2026 partiel **37,77→29,68 %**.
Total **432/1 234 =35,01 %** contre **511/1 908 =26,78 %**, écart +8,23 points.
Rendements +206,51/+166,88 %, DD intraday −36,89/−74,62 %. Taux amélioré six
années sur six, rendement annuel pas systématiquement supérieur. Trades classés
par année de sortie, capital et positions transmis sans reset ; frais inclus,
intérêts de portefeuille non alloués artificiellement aux lots.
Détail par titre/année exporté, 309/256 sociétés réellement tradées. Moins de
dix trades signalés, sans sélection de nouvelles valeurs. Largeur/ordre des
candidats et occupation du capital changent : pas une mesure isolée de l’AUC
du classifieur. Couverture intraday partielle conservée, aucun nouveau run,
SQL/API/ordre ou changement de production.
[Tableaux et fichiers](q051_per_symbol_taux_gagnant_annuel_20261109.md).

## 2026-11-09 — US CALL/PUT + OI : taux gagnants H5/H10/H15/H20 contre témoins

**TERMINÉ — PAS DE GAIN FIABLE CONFIRMÉ, AUCUN CHANGEMENT DE PRODUCTION.**
Alpaca pour les deux batchs : volume `30Min` dans `stock_option_bars_delayed`
et OI des métadonnées contrats dans les snapshots `indicative` de
`stock_option_snapshots`. Yahoo ne complète que les références du sous-jacent.
SQL US READ ONLY ; TOP10/20/50 avant couverture/labels, filtre de production
50/50 volume/OI, score >0,50 et moitié supérieure, minimum quatre couverts.
Trades LONG indépendants à open J+1, SL5, sans TP/trailing, sortie open6/11/16/21,
frais 8 pb par opération. Ni portefeuille Winner complet ni vente au pic futur.

Archives H20 observables : dix classements, 33 retenus TOP20 sur sept dates,
mais seulement **14 trades / neuf sociétés / trois dates** mûrs H5 : **0 %**
après filtre contre **7,89 % (3/38)** des couverts sans filtre et **11,67 %
(7/60)** du TOP20 brut aux mêmes dates. Sans SL, les 14 restent tous perdants.
H10/H15/H20 : aucune sélection observable mûre comparable ; pas de taux inventé.
Modèles originaux supprimés depuis, métadonnées/folds et rangs archivés vérifiés ;
reproduction actuelle des poids non certifiée.

Complément annuel rétrospectif, modèles entraînés avant 2026 mais scores calculés
le 8 novembre : TOP20 Oracle H10, couverts→retenus, H5 **53,45→61,54 %**,
H10 **24,14→11,54 %**, H15/H20 **12,07→3,85 %** (58→26 cas, 14 sociétés/huit dates
retenues). Oracle H20 : **55,17→68 % / 27,59→20 % / 18,97→8 % / 18,97→8 %**
(58→25 cas, 12 sociétés/sept dates). Petit indice H5 sur septembre non confirmé
sur octobre observable, chevauchement très élevé. Pics protégés SL10 et trades
gagnants après frais conservés séparément. Cinq tests passent, 6 160 sélections
recontrôlées et 144 cohortes recomptées. Deux exports scellés, aucun API/LLM/fit,
nouveau Predict, ordre ou SQL write.
[Protocole, tableaux, TOP10/50 et limites](audit_options_taux_gagnant_20261109.md).

## 2026-11-09 — Volatilité 20 % + régime : profil IHM et cinq extensions

**TERMINÉ — CINQ VARIANTES IMPORTÉES EN IHM, AUCUN ÉCHEC.** Nouveau choix initial
du menu backtest : « Volatilité 20 % + régime », base Q051 0,50, plafond 1×,
TOP10 % Oracle → TOP5 LONG, SL5/open11, B4 off. Options de covariance 60 séances
et régime SPY transmises au moteur natif de replay, avec revalidation native
après réduction de quantité. Graphique historique Q051/profil protégé/SPY
accessible par bouton sous « Réappliquer le profil choisi », mesures daily et
intraday distinctes. Aucun changement de production.

Cinq cas figés, 2021–01/10/2026, 4 000 USD continus, mêmes modèles annuels H10 :
profil protégé avec plafond 2× ; profil protégé sans per-symbol ; Q051 sans
per-symbol ; Q088 sans per-symbol ; Q088 sans per-symbol + vol.20 %/régime.
Sans per-symbol signifie tous les candidats Oracle en ordre d’amplitude :
TOP10 % pour Q051, TOP20 % pour Q088, sans score LONG/AUC ni TOP5/TOP10.
Maximum 20 positions, frais et financement conservés. Prix d’origine figés
inchangés ; extension SQL en lecture seule pour les nouveaux couples titre/date.
Résultats rendement / DD intraday : protégé plafond 2× **+125,98 % / −24,29 %**,
strictement identique à la référence protégée plafond 1× ; protégé sans
per-symbol **−1,33 % / −43,39 %** ; Q051 sans per-symbol **+166,88 % / −74,62 %** ;
Q088 sans per-symbol **+246,94 % / −58,36 %** ; Q088 sans per-symbol + vol/régime
**+4,29 % / −39,89 %**. Le retrait du classement change aussi la largeur des
candidatures admises au risque : ces cas ne mesurent pas l’AUC directionnelle
du per-symbol isolément. Aucun nouveau cas n’améliore simultanément rendement
et DD du profil protégé initial. Les cinq bilans natifs restent
`INCOMPLETE_COVERAGE` (protections daily en secours), distinct de l’absence
d’échec technique. Graphique capital/DD avec SPY produit et vérifié.
Coordinateur : `scripts/research/us_winner_vol20_extensions_20261109.py` ;
tableaux, graphiques et sources des imports IHM sous
`artifacts/research/us_winner_vol20_extensions/20261109-v1`.
[Détails et limites](winner_q051_budget_risque_20261109.md).

## 2026-11-09 — Q051 H10 : dimensionnement réduit et budget de volatilité portefeuille

**TERMINÉ — TÉMOIN PASS, TROIS VARIANTES IMPORTÉES EN IHM.** GO utilisateur pour réduire
le DD du Q051_050 continu à +206,51 % / DD −36,89 %, mêmes modèles/signaux/prix,
2021–01/10/2026, 4 000 USD. STATIC75 : risque 0,90 %, poids 15 %, cap 0,75×.
VOL20 : quantité native plafonnée par volatilité prévue du portefeuille 20 %,
covariance 60 séances connues la veille, positions et ordres en attente inclus.
REGIME_VOL20 ajoute le filtre SPY >98 % SMA200. Nouvelles entrées seulement,
aucune liquidation des détenus, SL5/open11 conservés, B4 off. Risque natif
réappliqué après réduction ; aucun changement du moteur de comptabilité.
Témoin complet inactif reproduit sur neuf indicateurs avant les trois processus.
Huit tests passent. STATIC75 +130,01 %, DD daily/intraday −27,39/−27,40 % ; VOL20
+106,82 %, DD −23,40/−24,29 % ; REGIME_VOL20 +125,98 %, mêmes DD, 940 trades et
36,17 % gagnants, capital final 9 039,00 USD. Les deux budgets atteignent le critère
DD quotidien pas pire que SPY (−25,36 %), REGIME_VOL20 ayant le meilleur rendement
de ces deux cas. SPY hors dividendes/frais +103,56 % : pas d'alpha total-return
certifié. Aucun historique de covariance manquant, couverture intraday incomplète
conservée. Imports IHM vérifiés, aucun ordre ou fournisseur/SQL write.
Étude exploratoire, pas de plafond de DD futur garanti.
[Protocole](winner_q051_budget_risque_20261109.md).

## 2026-11-08 — Consensus EODHD avant résiliation : H5/H10/H20 et dépendances

**TERMINÉ — PAS DE GAIN DIRECTIONNEL DÉMONTRÉ, AUCUNE PROMOTION.** Snapshots réels
du 11/10 au 07/11 ; 106 067 lignes 0q pertinentes, 1 725 titres parmi 1 790,
33 875 décisions sur 20 séances. Règles séparées : EPS30 positif, révisions30
positives, hausse observée du consensus revenus à nombre d'analystes inchangé.
LONG TP10/SL10, sinon clôture H, frais 16 bps, daily adverse-first : révisions
positives 55,31 % H5, 60,09 % H10, 58,00 % H20 contre témoins 60,04 %, 65,06 %,
63,90 %. H20 n'a qu'une date mûre ; revenus aucun H20. Dominance des pics
révisions : 57,39 % / 60,11 % / 62,04 %, également sous témoins.
Contrôle TOP10/20/50 via modèle annuel H10 encore présent sur 4 dates seulement :
TOP20 révisions positives 16,33 % H5 (49 cas), 4,08 % H10 (49), 9,09 % H20 (11),
sans gain contre témoins. Ancien H20 supprimé, aucune prédiction générée.
Audit des batchs : EODHD encore configuré pour consensus US/FR, IPO US, cours et
corporate actions FR, et réseau macro volatilité US derrière SQL. Cours US et
intraday Alpaca, earnings Finnhub, capitalisation SEC/Finnhub, pas EODHD principal.
Le consensus n'alimente pas le filtre options actif ; LLM désactivé.
Snapshots et résultats figés v5, contrôle de 30 chemins et 36 synthèses, 3 tests.
Réserves de conventions fournisseur, dates corrélées et couverture maintenues.
Aucun appel fournisseur/LLM, entraînement, ordre, écriture SQL ou configuration
modifiée. [Bilan et dépendances](eodhd_consensus_utilite_et_dependances_20261108.md).

## 2026-11-08 — Q051 H10 0,50 sans B4 : régime marché ou plafond 2×

**TERMINÉ — DEUX REPLAYS IMPORTÉS EN IHM.** Témoin continu 2021–01/10/2026 à +206,51 %,
DD −36,89 %, 4 000 USD initiaux. REGIME : seul filtre d'entrée SPY activé, clôture
précédente > 98 % de SMA200, plafond d'achat 1×, sans B4 ni liquidation forcée.
Positions détenues protégées par SL5/open11, pas de remplacement des candidats.
GROSS2 : seul plafond d'achat passe à 2× le capital courant (8 000 USD de capacité
initiale), margin 2× déjà présent, sans B4 ni filtre régime. Autres paramètres et
archives identiques : TOP10 % Oracle → TOP5 LONG, score>0,50/AUC≥0,50, SL5/open11,
risque 1,25 %, poids 20 %, frais et financement inclus. Trois tests du filtre et
comparaison intégrale des configurations passent. Résultats : REGIME 10 805,53 USD,
+170,14 %, DD −30,44 %, 1 077 trades, 35,28 % gagnants ; GROSS2 13 706,18 USD,
+242,65 %, DD −49,49 %, 1 516 trades, 35,36 % gagnants. Le régime réduit le DD
de 6,45 points contre 36,37 points de rendement abandonnés ; plafond 2× augmente
le rendement mais dégrade le DD. Couverture incomplète conservée. Aucun appel
fournisseur, modèle entraîné, ordre ou écriture SQL. Imports IHM vérifiés.
[Protocole](winner_q051_regime_plafond2_20261108.md).

## 2026-11-08 — Q051 seuils 0,50 avec B4/DD15, comparaison isolée

**TERMINÉ — IMPORTÉ DANS L'HISTORIQUE IHM.** Reprise exacte du Q051_050 H10 continu à +206,51 %,
DD −36,89 %, sur 2021–01/10/2026 avec 4 000 USD. Seules différences : contrôleur
B4/DD15 activé et liquidation partielle 50 % activée. TOP10 % Oracle → TOP5 LONG,
score>0,50/AUC≥0,50, SL5/open11, entrée quotidienne J+1, risque 1,25 %, poids 20 %,
plafond d'entrée 1× et capacité margin 2× conservés. Archives et configuration du
témoin vérifiées ; aucun téléchargement, inférence, ordre ou écriture SQL.
Résultat : 4 797,17 USD, +19,93 %, DD −28,21 %, 1 290 trades, 36,05 % gagnants,
capital engagé moyen 2 190,31 USD. Contre +206,51 % / DD −36,89 % pour le témoin :
DD réduit de 8,69 points, rendement fortement diminué. Même couverture incomplète
que le témoin, sans plafond garanti à DD15. Import IHM vérifié.
[Protocole](winner_q051_050_b4_dd15_20261108.md).

## 2026-11-08 — Quatre profils continus H20, six modèles annuels

**TERMINÉ — QUATRE REPLAYS IMPORTÉS DANS L'HISTORIQUE IHM.** Modèles fournis par l'utilisateur,
fin d'entraînement N−1 pour chaque année d'entrée2021–2026.4 000 USD,
01/01/2021–01/10/2026, capital/positions conservés entre années.
Q088 TOP20 %→TOP10 et Q051 TOP10 %→TOP5, chacun en score>0,60/AUC≥0,60
et score>0,50/AUC≥0,50. SL5 sans TP/trailing, position complète, entrée J+1,
20 séances puis open21. Q088 plafond2× et B4/DD15 ; Q051 plafond1× et
contrôleur/liquidation off. Capacité margin2×, risque1,25 %, poids20 %.
Prévisions2021–2026 finalisées, données qualifiées et témoin annuel H20 IHM2021
reproduit. Les quatre simulations continues et leurs imports sont terminés sans
échec : Q051_060 +85,28 % / DD −29,88 % ; Q051_050 +94,36 % / DD −45,58 % ;
Q088_060 +23,60 % / DD −30,66 % ; Q088_050 −7,14 % / DD −49,24 %.
Pas de nouvelle formation de modèle ni ordre. Les scores sont persistés par
ML Predict ; prix SQL/replays en lecture seule. Les limites de couverture restent
visibles dans les quatre résultats natifs `INCOMPLETE_COVERAGE`.
[Protocole et modèles](winner_continu_h20_quatre_profils_20261108.md).

## 2026-11-08 — Continu Q051 0,60 et variantes Q051/Q088 0,50

**TERMINÉ — TROIS VARIANTES IMPORTÉES DANS L'HISTORIQUE IHM.** Trois demandes figées : Q051 TOP10 %→TOP5
LONG score>0,60/AUC≥0,60 ; Q088 TOP20 %→TOP10 score>0,50/AUC≥0,50 ;
Q051 TOP10 %→TOP5 score>0,50/AUC≥0,50. Même période2021–01/10/2026,
4 000 USD, six modèles annuels, SL5/open11, position complète et mêmes frais.
Q051 plafond d'entrée1× et B4/DD/liquidation off ; Q088 plafond2× et contrôleur
identique au témoin. Capacité du compte margin2× dans les trois cas.
Prix source v6 conservés ; nouveaux symboles et scores2026 récupérés en SQL
lecture seule, aucun appel fournisseur, nouvelle inférence ou ordre.
Reproduction des5 606 candidatures témoins et contrôle Q0512025 avant les replays.
Import IHM automatique à chaque réussite, résultats et limites conservés.
Sélections figées : Q051_060 :2 178 candidatures, Q088_050 :13 283,
Q051_050 :6 073.286 symboles supplémentaires archivés depuis SQL, prix de base
inchangés. Préparation v2 après normalisation des dates CSV/SQL ;6 tests passent.
Témoin Q0512025 reproduit :+31,67375 %, DD−18,03995 %, onze indicateurs
financiers identiques. Q051_060 terminé et importé en IHM :6 361,85 USD,
+59,05 %, DD−25,94 %,551 trades,34,30 % gagnants, capital engagé moyen1 958,05 USD.
Q051_050 terminé :12 260,32 USD,+206,51 %, DD−36,89 %,1 234 trades,
35,01 % gagnants, capital engagé moyen5 461,32 USD. Q088_050 terminé :
4 907,72 USD,+22,69 %, DD−50,37 %,2 525 trades,37,15 % gagnants,
capital engagé moyen5 463,75 USD. Aucun échec, trois imports IHM confirmés.
Couverture intraday incomplète conservée ; résultats exploratoires.
[Protocole et suivi](winner_continu_variantes_q051_q088_20261108.md).

## 2026-11-08 — Qwen local contre GPT et Winner sans LLM, mêmes dossiers 2025

**TERMINÉ — AUCUN FILTRE N'AMÉLIORE LE RENDEMENT DU TÉMOIN.**
204 candidatures, mêmes contextes et prompt, prix figés ; aucun nouvel appel.
Qwen : 88 réponses valides, 38 sans news, 78 invalides. Témoin reproduit :
+6,90 %, DD−10,86 %, 27/59 gagnants (45,76 %). Veto Qwen + invalides exclus :
+0,41 %, DD−15,97 %, 19/49 gagnants (38,78 %). GPT équivalent :−0,70 %,
DD−12,98 %, 21/53 (39,62 %). Favorables Qwen uniquement : 4 signaux, 3 trades,
0 gagnant,−2,27 %, DD−2,89 %, capital final3 909,34 $. GPT favorable :+2,80 %,
5/9 gagnants (55,56 %) ; avec preuves suffisantes :+3,80 %,5/8 (62,50 %).
Le petit nombre de favorables et la forte différence de couverture empêchent
une conclusion générale sur les modèles. Données rétrospectives non certifiées PIT.
[Protocole et résultats](qwen_gpt_winner_comparaison_20261108.md).

## 2026-11-08 — Winner continu 2021–2026, modèles annuels de l'IHM

**TERMINÉ — EXPLORATOIRE, COUVERTURE INTRADAY PARTIELLE.** Demande utilisateur :4 000 USD,
du01/01/2021 au01/10/2026, six bundles annuels indiqués par les runs IHM,
sans remise à zéro des positions/capital/DD/B4. SL5/open11, risque1,25 %,
poids20 %, capacité2×, DD15/B4 avec liquidation50 %, frais et financement
identiques. L'utilisateur a confirmé TOP20 % Oracle sur toutes les années,
soit 358 candidats avant TOP10 LONG, y compris en2026. Scores existants, modèles et AUC vérifiés,
prix SQL en lecture seule, aucun entraînement, téléchargement ou ordre.
Trois tests de périmètre et calendrier passent.
Les six sélections sources sont reproduites. Un coordinateur local a attendu
les prix figés puis lancé le portefeuille continu `uniform20pct`. La demande
a été actualisée avant le départ du replay, sans recommencer le gel des prix.
5 606 candidatures, dont1 078 en2026, avant risque et capital.
[Protocole et modèles](winner_continu_modeles_annuels_2021_2026_20261108.md).
v2 s'est arrêté pour TPB le18/06/2026 : ouverture rejetée avec le volume nul.
v4 a été relancé depuis2021 avec125 lignes OHLC valides à volume nul ajoutées ;
toutes les lignes initiales et autres entrées restent identiques. Aucun nouvel
appel fournisseur, modèle ou ordre. Les anciennes archives restent intactes.
v4 a ensuite échoué après1 035 séances (14/02/2025), registre de marchés vide
pendant le suivi d'EGO. Registre désormais validé/archivé une fois puis conservé
pendant le replay ;67 tests et témoin2025 identique sur18 indicateurs (+6,90 %).
v6 terminé le08/11/2026 à15h15 Europe/Paris, mêmes prix, signaux et règles.
Capital final6 186,50 USD, rendement+54,66 %, DD maximal−29,65 %,
1 254 trades clôturés dont485 gagnants/769 perdants, taux38,68 %.
Capital engagé moyen3 229,12 USD (57,36 % du capital courant en moyenne),
maximum15 266,35 USD. Frais1 123,21 USD et financement221,97 USD inclus.
Capital continu, aucune remise à zéro annuelle. Les rendements par année du même
portefeuille :2021+7,45 %,2022+0,20 %,2023+24,42 %,2024−0,88 %,2025+11,96 %,2026+4,04 %.
3 719 couples date/symbole signalent une couverture partielle ; protections OHLC
daily utilisées selon le contrat. DD15 est un déclencheur de liquidation50 %,
pas un plafond garanti. Pas de certification PIT complète ni de parité live.
Bilan : `artifacts/research/us_winner_continuous_annual_models/20261108-v6/continuous-uniform20pct/report.json`.
Résultat importé dans l'historique IHM sans recalcul, identifiant
`20261108_continu_2021_2026_v6`, libellé « Continu 2021–2026 — modèles annuels ».
Courbe, trades, bilan annuel et six modèles accessibles. Badge de couverture
incomplète conservé ;13 tests et lecture réelle des valeurs par l'IHM vérifiés.

## 2026-11-08 — GPT : favorables taille5, neutres à taille normale

**TERMINÉ — RENDEMENT AMÉLIORÉ PAR RAPPORT AUX TAILLES NORMALES, DD AGGRAVÉ.**
Clarification utilisateur :17 favorables renforcés5×,79 indéterminables et38
sans news normaux ;59 avis défavorables et11 invalides exclus.134 candidatures.
Même sélection à taille normale :−0,77 %, DD−12,98 %, capital final3 969,02 $.
Avec5× :+6,62 %, DD−18,55 %, capital final4 264,90 $,47 trades18/29, taux38,30 %,
capital engagé moyen1 504,02 $. Winner seul :+6,90 %, DD−10,86 %. Risque6,25 %
et poids100 % sur favorables, capacité2× maintenue ; SL5/open11 inchangés.
Adaptateur de dimensionnement limité au processus de replay, testé sur le moteur
natif. Aucun nouvel appel GPT, aucune modification de production. Exploratoire.
[Protocole et résultats](gpt_favorables_taille5_neutres_normaux_20261108.md).

## 2026-11-08 — GPT : achat sur avis FAVORABLE uniquement

**TERMINÉ — TAUX GAGNANT EN HAUSSE SUR UN ÉCHANTILLON TRÈS PETIT.** Demande utilisateur : comparer taux gagnant et
rendement en achetant uniquement sur avis GPT favorable.17 candidatures valides,
dont16 avec preuves suffisantes ; deux bras distincts, sans nouveau choix de
seuil ni nouvel appel. Invalides, indéterminables et absence de news exclus.
Même référence2025 TOP10 % Oracle → TOP10 LONG, score >0,70, SL5/open11, capital
4 000 USD, capacité2×, frais et financement. Témoin et veto déjà calculés réutilisés
après vérification d'identité ; replays natifs des deux nouvelles sélections.
Échantillon favorable très petit ; étude rétrospective non certifiée PIT/OOS.
FAVORABLE uniquement :9 trades,5 gagnants/4 perdants,55,56 %, rendement+2,80 %,
DD−4,58 %, capital final4 111,96 $. Avec preuves SUFFICIENT :8 trades,5/3,
62,50 %, +3,80 %, DD−3,52 %, capital final4 152,15 $. Témoin :45,76 %, +6,90 %,
DD−10,86 %. Capital engagé moyen211,31/191,20 $, contre1 334,04 $ pour le témoin.
Le taux gagnant descriptif augmente, mais la baisse d'exposition et les8/9 trades
empêchent de conclure à un avantage stable. Aucun appel GPT supplémentaire.
[Protocole](gpt_favorable_uniquement_winner_20261108.md).
Suivi : `artifacts/research/us_gpt_winner_favorable_only/20261108-v1/progress.json`.

## 2026-11-08 — Reprise Qwen local après saturation GPU

**REPRISE LANCÉE, PAS DE NOUVEAU RÉSULTAT ÉCONOMIQUE.** Serveur de nouveau
accessible ; contexte remis de4 096 à34 186 tokens, parallélisme ramené à1,
même modèle Qwen3.5-9b Q8_0, prompt, dossier et sortie16 384.
Une nouvelle tentative de la requête FLR interrompue, puis48 dossiers restants.
Cache et bilans précédents sauvegardés ; anciennes réponses et erreurs conservées.
Les56 autres erreurs de validation ne sont pas retentées. Aucun appel cloud,
ordre ou replay financier automatique avec des avis invalides. Deux tests passent.
[Protocole de reprise](qwen_local_reprise_20261108.md).

## 2026-11-08 — GPT : onze réponses invalides exclues des achats

**TERMINÉ — FILTRE DÉFAVORABLE SUR CE REPLAY 2025.** Variante demandée par l'utilisateur :
exclure les11 réponses invalides, en plus des34 vetoes validés, sans remplacement.
159 candidatures sur204 conservées, dont38 sans news. Même référence2025 que
l'expérience GPT/Qwen : TOP10 % Oracle → TOP10 LONG, score >0,70, AUC ≥0,60,
SL5/H10/open11, capital4 000 USD, capacité2×, frais et financement identiques.
Reproduction du témoin exigée avant restitution. Aucun nouvel appel LLM,
fournisseur ou broker ; sources originales inchangées. Deux tests passent.
Protocole modifié explicitement après validation technique, exploratoire sans
certification PIT/OOS. Le rejet des invalides n'est pas une prédiction baissière.
Témoin reproduit à l'identique : capital final4 275,95 $, +6,90 %, DD−10,86 %,
59 trades dont27 gagnants (45,76 %). Avec GPT et invalides exclus :3 971,82 $,
−0,70 %, DD−12,98 %,53 trades dont21 gagnants (39,62 %). Capital engagé moyen
1 334,04 $ contre1 081,80 $. Écart de capital final−304,14 $. Ce résultat mélange
les34 vetoes et11 exclusions techniques et n'isole pas leur effet respectif.
[Protocole](gpt_invalides_exclus_winner_20261108.md).
Suivi : `artifacts/research/us_gpt_winner_invalid_excluded/20261108-v2/progress.json`.

## 2026-11-07 — GPT/Qwen : filtre B avec prompt et données identiques

**GPT TERMINÉ, QUALIFICATION INCOMPLÈTE — AUCUN REPLAY ÉCONOMIQUE.** Go utilisateur
pour refaire B avec GPT et comparer Qwen, plafond2 USD ; C exclu. Même référence
2025, 204 candidatures/24 sociétés, 166 appels avec news et 38 dossiers sans news
conservés. Instructions, dossier, schéma et règle de veto identiques, aucun Web.
GPT-6 Luna, raisonnementmedium, sortie16 384, service standard ; runtime distinct
de Qwen, donc pas une expérience isolant uniquement les poids du modèle.
Réservation conservatrice1,788514875 USD avant appel, journal payant avant HTTP,
pas de retry automatique, cache OpenAI séparé. 71 tests passent ; premiers
14 appels GPT valides (technique seulement). Replays A/B GPT conditionnés à la
validation complète et à la reproduction du témoin. Le suivi des accords exclut
les absences de news et rapporte les rejets séparément. Les réserves historiques
et mémoire future du LLM empêchent une certification PIT/OOS indépendante.
Suivi : `artifacts/research/us_gpt_winner_ab/20261107-v1/progress.json`.
[Protocole et coûts](gpt_qwen_meme_prompt_winner_20261107.md).
Incident réseau à21 h02 sur VAC21/11/2025 après155 réponses. Reprise utilisateur
autorisée à22 h03 :155 reçus conservés, VAC réessayé une fois puis dix requêtes
restantes ; réserve globale1,800196250 USD incluant le coût maximal ambigu de
l'ancienne tentative. Ancien protocole et journaux conservés, onze tests de
reprise passent. Le reçu VAC est valide ; les réponses invalides ne sont pas
automatiquement rachetées ni présentées comme un comparatif financier complet.
Rattrapage achevé à22 h05 :166 réponses reçues,155 valides et11 invalides ;
38 dossiers sans news conservés, soit193/204 dossiers qualifiés et34 vetoes.
Coût estimé des reçus0,1606705 USD (borne conservatrice0,176604375 USD), hors
coût inconnu de la première tentative VAC. Les onze erreurs bloquent les
replays A/B ; Qwen encore en cours, pas de conclusion économique comparative.

## 2026-11-07 — Q051/Q088 : baisse du risque, étude ciblée en cours

**LANCÉ — PAS ENCORE DE RÉSULTAT.** À la suite de la grille 2025, les deux profils
à +57,53/+58,87 % ont un DD de −35,69/−40,02 % et leur contrôleur est désactivé.
Seize comparaisons, même sélection et mêmes protections : risque/poids
2,5/40 % contre 1,25/20 %, plafond des nouvelles entrées 2× contre 1×, B4/DD15
avec liquidation50 et perte quotidienne3 % activé ou désactivé. Deux BASE
reproduits avant les quatorze variantes. Capital4 000 USD, SL5/H10/open11,
entrée journalière sans confirmation, mêmes frais et bande figée.
DD15 est un seuil d'action, pas un plafond ; aucun nouveau filtre de sélection.
Exposition/quantités/financement et parcours complet rejoués, pas une division
arithmétique des rendements. Quatre processus, huit tests techniques passent,
aucune modification de production. Optimisation après consultation de 2025,
donc exploratoire. Suivi :
`artifacts/research/us_winner_risk_tradeoff/20261107-v1/progress.json`.
[Protocole et limites](winner_risque_q051_q088_20261107.md).

## 2026-11-07 — Qwen local après per-symbol : préparation A/B 2025

**PRÉPARÉ — AUCUN RÉSULTAT ÉCONOMIQUE NI AVANTAGE DÉMONTRÉ.** Référence Winner
`20261107_095041_0b38b8de`, Oracle H10
`model-factory-20261106203103-91b063`, TOP10 % → TOP10 LONG, probabilité >0,70,
AUC calibration ≥0,60. 204 candidatures/24 titres, pas seulement les 59 trades.
A : référence ; B : même stratégie avec veto Qwen3.5-9b après per-symbol, sans
remplacement des exclus. SL5/H10/open11, entrée J+1 sans confirmation, capital
4 000 USD, levier maximal 2×, mêmes frais et risques que la référence figée.

166 dossiers avec news sur les sept jours précédant J, 38 sans news conservés.
896 associations extraites en lecture seule ; fenêtres partitionnées, aucune
troncature SQL. Maximum six extraits par dossier, omissions explicites. Prix et
volumes passés sur soixante observations, SPY ; aucun consensus/options 2025
inventé. Prompt local dédié, appréciation séparée des preuves, citations exactes
et attribution à l'émetteur ; veto défavorable seulement si critères explicites.
Cache SQLite isolé des tables cloud/MySQL, requêtes/réponses exactes, reprise
sans rappeler les réponses valides. Un pilote réel à 8 192 tokens a terminé en
259,43 secondes : 7 005 tokens générés, dont 6 576 de raisonnement. JSON et deux
citations validés, après normalisation d'un saut de paragraphe en espace ; pas
de nouvel appel pour cette revalidation. La tentative initiale à 4 096 tokens
sans texte final reste en échec explicite. 165 analyses avec news restent à faire.
Estimation très provisoire sur un dossier : environ douze heures pour 166 appels
séquentiels ; ni campagne complète ni replay économique démarré.
Validation finale : 98 tests passent (cache, bornes temporelles, citations,
réponses tronquées, absence de repli cloud et contrats des prompts existants).
Chronométrage complémentaire, contexte réduit par l'utilisateur de 112 591 à
34 186 : même requête, mêmes tokens et même texte final, **181,91 s contre
259,43 s (−29,88 %)**. Extrapolation provisoire : 8 h 23 pour 166 appels
séquentiels, sur un seul couple de mesures ; aucun replay ni avantage économique
évalué dans cette comparaison de vitesse.

Sources rétrospectives mutables et mémoire future du LLM non exclue : **pas de
certification PIT, ni de validation hors échantillon indépendante**. Les anciens
tests de scoring/veto GPT et d'embeddings restent au registre ; ce pilote local
ne constitue pas une nouvelle information de marché. Ni entraînement, ni appel
cloud, ni ordre, ni changement du pipeline ou de la grille en cours.
Archive à poursuivre : `artifacts/research/us_local_llm_winner_ab/20261107-v6`.
Campagne **A/B lancée le 7 novembre à 16 h 56 Paris**, 165 analyses locales
restantes puis replays conditionnés à leur validation complète. Test C exclu.
Suivi dans `campaign/progress.json`, bilan terminal dans `campaign/report.json`.
Aucun résultat économique A/B disponible au lancement.
Reprise autorisée à **16 384 tokens** le 7 novembre, **18 h 29 Paris**, après
épuisement des 8 192 tokens par le raisonnement de BAND (signal 08/01/2025).
Nouveau dossier **`20261107-v7`**, délai 600 s ; trois réponses LLM valides et
38 absences de news conservées avec leurs clés exactes. 163 appels restants,
ancienne tentative conservée, corpus/prompt/risque inchangés, aucun replay lancé
avant validation complète. **101 tests passent.** Suivi désormais dans
`artifacts/research/us_local_llm_winner_ab/20261107-v7/campaign/progress.json`.
[Protocole, cache et commandes](llm_local_winner_ab_2025.md).

## 2026-11-05 — Actualisation des collectes US : options et consensus TOP10/20/50

**DIAGNOSTIC EXPLORATOIRE — PAS DE CONFIRMATION NI PROMOTION.** Extraction SQL
US en lecture seule au 5 novembre 22:09 UTC, univers tradable 1790 ; 39 jours
de réception options et 26 consensus. Oracle H20 préexistant : 25 dates avec
couverture >=90 % actuelle ; seulement dix classements intégralement présents
avant décision. Septembre reconstruit en octobre conservé séparément, pas
présenté comme validation prospective. Rangs TOP fixés avant manques/labels,
aucun remplacement ni nouvelle prédiction.

Cible : excursion dominante durant H5/H10/H15/H20 avant SL propre à chaque
sens de 10 %, ambiguïtés OHLC non forcées ; pics sans stop et clôture finale
conservés séparément. Sur les classements déjà observables, AUC quotidienne
H5 TOP10/TOP20/TOP50 : volume **0,289/0,370/0,479** ; OI
**0,375/0,304/0,461** ; mix options **0,350/0,281/0,438** ; révisions EPS30
**0,415/0,470/0,362** ; EPS/J-30 **0,438/0,460/0,415** ; variation revenus
observée **0,504/0,491/0,481**. Mix options TOP20 : 30 issues/19 sociétés,
trois dates dont deux informatives ; filtre exact 12 retenus mûrs, un parcours
dominant LONG, contre cinq/30 au départ. Ce ne sont pas des trades gagnants.
Sur intersection commune 27 cas/deux dates informatives : options 0,180,
révisions 0,367, mélange 0,157 ; aucune amélioration cumulée confirmée.

H10 récent : zéro issue options TOP20 ; cinq TOP50 sur une date. Consensus
TOP20 EPS30 AUC0,821 sur 16 cas/une date seulement. H15/H20 récents non mûrs.
L'AUC options TOP20 toutes dates H5=0,741 est portée par septembre reconstruit,
pas une preuve prospective. News mutables : seuls états modifiés avant la
décision admis ; TOP20 H5 11 cas/une date, insuffisant. Borrow/contexte/SEC
inventoriés sans fabriquer de signe directionnel.

5782 lignes consensus contrôlées sans erreur de normalisation/hash intégré,
réception/run complets ; réserves EODHD sur base EPS, devise et contributeurs
conservées. 41 tests ; 710 couples identiques aux features de production,
88 AUC recalculées par paires (écart max2,22e-16),20 parcours vérifiés et
12 fichiers scellés. Même assistant, pas revue humaine indépendante.
Aucun API/LLM/fit/ordre/écriture SQL/changement production.
Racine `artifacts/research/us_collected_directional_refresh/20261105-v2/`,
résultat final `analysis-v2/report.json` et `summary.csv`.
[Protocole, tableaux, autres collectes et limites](audit_collectes_us_directionnel_20261105.md).

## 2026-11-05 — Univers Winner automatique et champ non modifiable

**ÉVOLUTION IHM — aucun nouveau résultat économique.** Suite à la demande,
suppression du bouton de reprise de l'univers ; champ **Univers Winner** grisé,
nombre de titres dynamique selon le batch. Le replay reçoit `model-universe`
et lit la liste figée du contrat, avec ou sans per-symbol. Aucune dépendance
au fichier d'univers courant, aucune création de fichier ; anciennes saisies
ignorées. Source, symboles, nombre et empreinte enregistrés dans le protocole.
Les commandes historiques avec fichier conservent leur fonctionnement et
leur contrôle de contrat. Aucun modèle, fichier d'univers, paramètre de
production, classement N/X/Y ou ancien run n'est modifié.
Validation ciblée : **75 tests réussis**, dont changement de batch (2/5 titres),
champ grisé sans bouton, anciennes saisies ignorées, exécution isolée SQL
lecture seule sans chargeur de fichier et compatibilité des anciennes commandes.

## 2026-11-05 — Contrôle de l'univers du bundle avant lancement IHM

**CORRECTIF IHM — aucun nouveau résultat économique.** Run
`20261105_205846_3e2777e2` : batch `model-factory-20261104153034-f213a0`
entraîné sur 32 titres, mais fichier tradable 1790 titres sélectionné. Le
TOP32 demandé est une taille de classement, pas un changement d'univers.
Contrôle du contenu désormais effectué dans le formulaire avant lancement,
avec bouton **Reprendre l’univers du modèle** si un fichier compatible existe.
Vérification réelle : `universe-file:symbols_h10_auc_gt060.txt`, 32/32 symboles
identiques au contrat. Le contrôle backend est conservé, son message précise
les tailles. Aucun fichier, modèle ou classement n'est modifié ; N/X/Y et
seuil inchangés. Validation ciblée : **45 tests réussis**, dont fichier erroné,
fichier absent, bouton de restauration et maintien du mode Oracle seul.

## 2026-11-05 — Complément du signal de veille pour le backtest 2024

**RÉPARATION DE DONNÉES — aucun nouveau résultat économique.** Run
`20261105_201044_e2afa619`, batch `model-factory-20261104153034-f213a0` : signal
du 29 décembre 2023 absent, nécessaire à l'entrée du 2 janvier 2024.
Complément limité à cette date : 32 lignes Oracle, 32 de traçabilité et
32 directionnelles (31 probabilités LONG disponibles). Fold Oracle causal
`2023-01-05`, modèles per-symbol de l'année du signal **2023**, disponibles
au plus tard le 30 décembre 2022 ; aucun poids annuel 2024 appliqué avant sa
disponibilité. Contrôle READ ONLY de toute la plage 2024 : **252 dates,
8064 lignes Oracle (32/date) et 8064 lignes directionnelles validées**.
Aucun modèle réentraîné, appel LLM, téléchargement fournisseur, ordre ou
backtest économique lancé. Rapport et validation :
`artifacts/operations/oracle_prediction_repairs/20261105-dec29-98b9d8c1/`.

## 2026-11-05 — Complément du signal de veille pour le backtest 2023

**RÉPARATION DE DONNÉES — aucun nouveau résultat économique.** Le run
`20261105_184648_cec46d9c` utilisait le batch `model-factory-20261104153023-05a036`
sur 2023, mais ses prédictions commençaient au 3 janvier. Le signal du
30 décembre 2022, nécessaire à l'achat du 3 janvier 2023, était absent.
Complément local limité à cette date : 32 lignes Oracle, 32 de traçabilité,
32 directionnelles dont 30 probabilités LONG disponibles ; classement archivé
vérifié. Fold Oracle `2022-01-04` et modèles per-symbol annuels 2022 disponibles
avant le signal : aucun poids annuel 2023 utilisé sur décembre 2022.
Contrôle READ ONLY de toute la période : 250 dates de signal, 8000 lignes
Oracle (32/date) et 8000 lignes directionnelles validées. Aucun réentraînement,
appel LLM, ordre ou replay économique. Message de couverture enrichi avec
l'explication J→J+1 ; contrôle conservé.
Rapports : `artifacts/operations/oracle_prediction_repairs/20261105-dec30-48ebc2a3/`.

## 2026-11-05 — Seuil minimum LONG per-symbol dans le backtest Winner

**ÉVOLUTION TECHNIQUE — aucun nouveau résultat économique.** Champ IHM
**Score LONG minimum — strictement supérieur**, défaut **0,60**. Le classement
TOP N Oracle → TOP X LONG reste figé ; le seuil est ensuite appliqué sans
promouvoir les rangs suivants. Égalité au seuil exclue, positions détenues
inchangées, aucun SHORT automatique. Choix transmis à la CLI, figé dans le
protocole/rapport, scores et motifs conservés dans `per-symbol-ranking.csv`.
Les anciens appels sans paramètre, modèles et pipeline restent inchangés.
Validation ciblée : **130 tests réussis**, incluant égalité au seuil, absence
de remplacement, sélection vide sans achat dans le moteur réel, IHM→commande,
et régressions du replay journalier/intraday. Aucun nouveau backtest économique.
[Fonctionnement](../backtesting/winner_reference_defaults.md#seuil-long-per-symbol-avant-les-achats).

## 2026-11-05 — Plafond d'exposition du risque modifiable dans l'IHM Winner

**ÉVOLUTION TECHNIQUE — aucun nouveau résultat économique.** Le run
`20261105_173402_38dfd2c4` demandait 2× mais conservait un plafond risque à
1× (engagement moyen 2730,56 $, soit 74,96 % du capital courant). Nouveau
champ **Plafond d’exposition brute du risque (× capital)**, réglable jusqu'à
2,00 dans le formulaire. Défaut chargé inchangé, copie propre au backtest,
bornée par le compte et le levier autorisé ; indication du plafond combiné.
La sélection, la concentration, les fractions et les comptes de production
ne sont pas modifiés. Un plafond 2× n'est pas un objectif d'exposition forcé.
Réglage ultérieur demandé : défaut IHM porté à **2,00×**, y compris par migration
unique des sessions ouvertes ; les modifications manuelles suivantes restent
conservées. Rappel production : valeur configurée ; rappel référence : 2,00×.
Validation ciblée : **72 tests réussis**, dont valeur IHM→commande, validation
des bornes, dimensionnement natif 1×/2× et maintien du plafond du compte.
[Mode d'emploi](../backtesting/winner_reference_defaults.md#autoriser-réellement-2-dans-un-backtest-winner).

## 2026-11-05 — Correction : les lacunes 5m ne filtrent plus l'entrée journalière

**CORRECTIF TECHNIQUE — aucun nouveau résultat économique.** Le run IHM
`20261105_150201_dc8ec544` avait exclu 953/1255 occasions via le contrôle de
couverture intraday future, malgré son mode d'entrée J+1 daily. Ce raccordement
était trop restrictif pour la demande. Ce filtre et le rattrapage fournisseur
sont désormais désactivés en mode journalier. Entrée à l'ouverture daily,
risque et capital inchangés ; séance 5m complète/compatible sinon protections
sur les OHLC daily. SL prioritaire sur collision inconnue, cash de sortie
intraday inconnu disponible seulement à la clôture, trailing ajusté pour la
séance suivante, pas de confirmation/renforcement 5m inventé. Horizon daily
maintenu, liquidation DD sans prix intraday différée jusqu'au prochain open.
Daily et intraday manquants pour une position : arrêt explicite. Logs/table
`daily-protection-fallback.csv`, précision mixte signalée dans le rapport et
la mesure du capital engagé. Le run précédent reste inchangé ; relance requise.
Validation hors réseau : **167 tests réussis**, incluant absence totale de 5m,
lacune future, collision SL/TP, gaps, trailing sans anticipation, horizon,
capital partagé, liquidation DD différée, SQL lecture seule, IHM et régression
du mode intraday. Aucun backtest économique ni téléchargement relancé.
[Protocole et limites](../backtesting/winner_reference_defaults.md#entrée-journalière-à-louverture-j1).

## 2026-11-05 — Entrée journalière J+1 dans le replay Winner

**ÉVOLUTION TECHNIQUE — aucun nouveau rendement.** Case IHM cochée par défaut :
achat initial au cours journalier d'ouverture de la prochaine séance officielle,
sans confirmation 5m ou attente d'un prix limite. Capital partagé, frais,
dimensionnement, limites de risque et levier conservés. Aucune reprise ultérieure
d'une entrée refusée. Les bougies 5m restent utilisées pour les protections,
la valorisation et l'horizon depuis le fill ; leur journée J n'est plus requise
pour préparer l'achat. Première version : ouverture intraday absente ou base
incompatible conduisaient encore à une exclusion ; ce comportement a été
remplacé par le correctif décrit ci-dessus, sans conversion de prix inventée.
Mode figé dans protocole/rapport/fills, appels CLI antérieurs inchangés,
aucun changement de production. Validation hors réseau : **118 tests réussis**
(116 du périmètre complet puis 2 contrôles de renforcement différé), dont
commandes/rapports en SQL lecture seule, IHM, compatibilité intraday, capital,
levier, SL immédiat et horizon. [Fonctionnement et limites](../backtesting/winner_reference_defaults.md#entrée-journalière-à-louverture-j1).

## 2026-11-05 — Défauts IHM Winner de référence et contrôleur DD/B4 désactivable

**ÉVOLUTION TECHNIQUE — aucun nouveau résultat économique.** Formulaire :
confirmation 0, délai SIP 0, poids maximal 20 %, liquidation et facteurs
décochés. Nouvelle case contrôleur DD/perte quotidienne/B4, décochée par défaut :
son arrêt retire aussi la réduction d'allocation et la liquidation associée,
mais conserve la mesure du DD, le dimensionnement et les protections des titres.
Interrupteur propre au replay, tracé dans la commande et les rapports ; anciens
CLI sans flag inchangés. Boutons de rappel production/référence et migration
unique de l'état IHM. Pas de changement du live/config.yaml, ni de lancement
économique. Validation ciblée : **202 tests réussis**, dont passage IHM→commande→
rapport, contrôleur actif/inactif, SL conservé et rappel des deux profils.
Les données 5m, limites d'entrée, dates et modèles restent des
différences avec l'ancien +130,57 %. SHORT toujours isolé.
[Guide opérateur et portée](../backtesting/winner_reference_defaults.md).

## 2026-11-04 — Winner SHORT : prototype conservé isolé, raccordement différé

**PROTOTYPE TECHNIQUE — aucune performance historique.** Composants SHORT
locaux : confirmation baissière, SL/TP/trailing, renforcement gagnant, horizon,
rachat et comptabilité signée, frais d'emprunt et dividendes dus. Tests mixtes
avec le runtime LONG et le risque natif : même capital et ordre de sélection,
limites 1×/2×, comparaison LONG exacte. **18 tests dédiés**, **74 avec les
régressions du moteur et du risque**, **172 dans la validation finale incluant
IHM, classement et bundle**. La disponibilité historique de l'emprunt reste une
hypothèse non démontrée. La revue automatique refuse le raccordement au moteur
existant ; l'utilisateur choisit **« Garder le SHORT isolé pour l'instant »**.
Aucun changement du live ou du replay LONG, aucun lancement économique,
entraînement, API ou SQL. La case SHORT reste bloquante pour le lancement.
[Composants, validation, limites et reprise](winner_short_isole_20261104.md).

## 2026-11-04 — Classement per-symbol configurable dans le backtest Winner

**ÉVOLUTION IHM — aucun nouveau résultat économique.** La case fixe TOP20→TOP5
est remplacée par **per-symbol** : TOP N Oracle, cases LONG/SHORT indépendantes,
TOP X LONG et TOP Y SHORT. Défaut 20/5, LONG seul. Le replay vérifie les archives
originales puis recalcule localement le classement, sans modifier les modèles,
la sélection du pipeline ou SQL. Conflit LONG/SHORT d'un même titre : garder la
probabilité supérieure ; égalité : abstention, sans remplacement. Le classement
SHORT est testé mais son exécution reste **non raccordée au moteur Winner LONG** :
l'IHM et le CLI empêchent son lancement, sans ignorer les candidats. Aucun
backtest économique, entraînement, téléchargement ni ordre lancé pour cette
évolution. [Réglages et limite SHORT](oracle_parcours_bundle_directionnel.md).

## 2026-11-04 — Raccordement du bundle Oracle parcours H10 + per-symbol LONG/SHORT

**IMPLÉMENTATION — aucun nouveau résultat économique.** La case Oracle parcours
reste cochée par défaut, sans le suffixe « modèle séparé ». La case bundle peut
rester cochée : entraînement Oracle parcours et deux branches annuelles par titre
dans le même batch. Cibles nettes SL5/open11, calibration chronologique purgée ;
SHORT archivé seulement. Predict puis risque et replay Winner utilisent TOP20
Oracle figé → TOP5 selon la probabilité LONG, sans rang21, sans substitution
options/GPT, avec les contrôles et protections du compte. Les anciens batches
restent inchangés ; les trois Oracle seuls du 4 novembre doivent être distingués
des nouveaux bundles. Stockage SQL dédié des probabilités/rangs/motifs et
empreintes, projection `model_predictions.source=oracle_path_long`. Aucun
entraînement de production, ordre ou performance du nouveau bundle lancé.
[Réglages IHM, contrats, stockage et limites](oracle_parcours_bundle_directionnel.md).

## 2026-11-04 — Correction : Oracle TOP20 → scores LONG per-symbol quotidiens → TOP5

**TERMINÉ —72simulations vérifiées, rétrospectives ; aucune promotion.**
Après constat que les campagnes précédentes achetaient lesTOP5 d'amplitude,
l'utilisateur confirme TOP20Oracle puisTOP5LONGper-symbol. Mêmes univers32H10/
37H20,6Oracles annuels.207modèles per-symbol annuels causaux réutilisés, fit
avantY−1/calibrationY−1/labels purgés avantY ;47 555scores réinférés sur toutes
les dates de décision, sans exiger un label futur ;46 088anciens scores reproduits.
Tri LONG décroissant dans leTOP20 figé, aucun rang21, priorité d'achat LONG,
sans seuil de probabilité supplémentaire.3 357/3 510signaux H10 et2 605/3 510H20
diffèrent duTOP5Oracle seul. Cibles conservées : H10profitnetSL5/open11 ;
H20pic haussier dominant, pas probabilité de gainSL5.
Daily4kUSD/1x/frais8bps/jambe/SL5/sansTP/TR/open11ou21 : rendements annuels
H10 **+27,33/+33,62/+14,11 %**, H20 **+15,27/+55,04/−32,85 %**.
Continu H10 **9 222,83 $ /+130,57 % /DD−15,52 %**,543trades,49,36 % gagnants,
contreTOP5Oracle2 999,50$/−25,01%/DD−58,68%. H20 **5 039,42 $ /+25,99 % /
DD−36,50 %**,423trades,29,31 % gagnants, contre10 684,29$/+167,11%/DD−45,17%.
Intraday nouvelle sélection BASE/WINNER/DD15/lesdeux : H10 **+34,97/+7,94/
+34,97/+7,94 %**, DD−12,58/−10,89/−12,58/−10,89% ; aucun trip DD15 H10.
H20 **−7,79/−15,11/−0,03/−12,45 %**, DD−28,20/−22,10/−21,17/−18,04%.
64replays5m incluent32contrôlesOracle : tous les anciens contrôles reproduits
à1e−8près. Même fonction financière, mêmes données et règles entre sélections.
Couverture5m qualifiée nouvelle sélection :23,35/26,16/39,50 % H10 et
20,08/9,04/25,00 % H20 en2024/25/26 ; masque futur strict, pas univers complet.
Les listes restent choisies avec2026 : pas de validation indépendante ni de
conclusion live. 2026 limité au19octobre. Snapshot SQL lecture seule,12nouveaux
historiques SIP récupérés et caches précédents réutilisés ; aucune écritureSQL,
aucunLLM/ordre/changementconfig ou promotion. Vérification72comptes/5 767trades,
52tests ciblés passent. Même assistant, pas revue humaine indépendante.
[Protocole, tableaux, sélections quotidiennes et courbes](univers_auc_per_symbol_top5_20261104.md).
Diagnostic complémentaire daily : univers presque disjoints (WHFseul commun),
cibleH10rentabilitéSL5 contreH20picdominant sansSL. ATR20 médian des TOP5
2,83/4,25 %, SL5=1,76/1,18ATR ; sorties SL183/543 contre287/423.
Parmi233labels de parcours réellementLONGH20 matures,111trades sont perdants
avecSL5/open21 : décalage cible/exécution, pas taux d'erreur du modèle.
Pas de causalité pure de l'horizon établie ; diagnosticJSON archivé, aucun nouveau fit.

## 2026-11-04 — Univers AUC : confirmation Winner × DD15/B4, couverture intraday limitée

**32/32 simulations terminées — comparaison partielle, aucune promotion.**
Mêmes scores annuels des32titres H10/37H20, TOP5 LONG,4kUSD,1x,SL5/sansTP/TR,
open11/open21, positions complètes, frais8bps/jambe. Trois variantes demandées
(confirmation,DD15,lesdeux) plus référence5m commune ; trois années séparées
et compte continu. DD confirmé par l'utilisateur : liquidation50 % des positions
et reprise B4, pas arrêt définitif ni plafond garanti15 %.
Confirmation native : cassure du high précédent puis deux closes5m, délai930s,
un IOC à l'ouverture observée suivante plafonné+1 %, aucune exécution rétroactive.
Pas de renforcement ni de plans anciens attendant20séances : confirmation seule.
H10 continu rendements BASE/WINNER/DD15/lesdeux : **+4,44/+17,74/−3,75/+15,68 %** ;
DD **−27,10/−17,67/−22,73/−15,89 %**,190/95/185/94trades.
H20 : **+3,04/−13,80/−15,30/−19,10 %** ; DD **−30,42/−21,38/−20,66/−20,75 %**,
95/47/95/47trades. Référence recalculée sur mêmes fenêtres qualifiées :
**ne pas comparer directement aux anciens−25,01/+167,11 % daily**.
SQL SELECT-only418 092bars ;23historiques SIP manquants récupérés en recherche
(1 008 328bars régulières,379réponses), queues complétées3 240bars ; trois
transitions de split raw/split identifiées, fenêtres exclues sans faux rendement.
Malgré récupération, seulement10,52/20,64/30,90 % des occasionsH10 et
4,30/11,68/20,50 % H20 qualifiées en2024/25/26. Masque futur strict identique
entre bras : biais rétrospectif, faible exposition ; **pas de résultat des
univers complets ni de validation indépendante des listes choisies avec2026**.
Vérification PASS_WITH_MATERIAL_COVERAGE_LIMIT,32comptes/1 693trades contrôlés,
46tests ciblés passent, aucune divergence avant premier trip DD. SQL nonécrit,
zéroLLM/ordre/promotion/changementconfig. Même assistant, pas revue indépendante.
[Tableaux annuels, continus, couverture et sources](univers_auc_winner_dd15_20261104.md).

## 2026-11-04 — Univers AUC >0,60 : deux Oracles dédiés et achat TOP5 LONG

**TERMINÉ — simulation rétrospective ; aucune promotion.** Six modèles LightGBM
amplitude natifs H10/H20 sur les32/37titres des deux listes AUC>0,60.
Réentraînement avant2024/25/26 : fit avant Y−1, validation Y−1 avec labels
matures avant Y, test Y.24features archivées, TOP20 % d'amplitude dans chaque
univers, TOP5 quotidien au next open LONG imposé. Pas un modèle directionnel.
SL5/sansTP/sansTR, sortie open11/open21 confirmée par l'utilisateur.
Daily,4kUSD,1x,entiers,20 % maximum par position,20positions,50USD minimum,
frais8bps par jambe, sans rachat détenu ni remplacement depuis rang6.
Pas de confirmation Winner ni moteur risque/coupe-circuit DD15 de production.
2026 borné au19octobre, dernière date récente commune des archives.
Rendements annuels H10 : **+9,81/−28,47/+8,59 %** ; H20 : **+62,01/+65,76/−6,10 %**.
Comptes continus : H10 **2 999,50 $ /−25,01 % /DD−58,68 %**,747trades,23,69 % gagnants ;
H20 **10 684,29 $ /+167,11 % /DD−45,17 %**,534trades,17,60 % gagnants.
Capital engagé moyen2 993,11$/6 969,48$,81,34/86,37 % de l'equity courante.
Positions finales valorisées, pas de liquidation anticipée de fin.
2026/continu INCOMPLETE_COVERAGE :37exclusions H10,82annuelles/76continues H20,
toutes liées à un changement de fournisseur dans la fenêtre, pas à des trous de prix.
Gate de qualité futur par date d'entrée : réserve rétrospective supplémentaire.
Les listes sont choisies avec2023–2026 : **aucune preuve indépendante de rendement**.
Vérification PASS :6modèles,47 555scores reproduits,8replays/2 557trades contrôlés,
12tests passent, archives inchangées, zéro SQL/API/LLM/ordre/promotion.
[Protocole, résultats complets et courbes](univers_auc_oracles_top5_20261104.md).

## 2026-11-04 — Actions ordinaires : réduction des trois listes à TOP100

**TERMINÉ — aucune amélioration de fiabilité démontrée ; intersections non qualifiables.**
Variante demandée après le TOP1500 : 100 premiers des classements modèles
2023–2025 figés, deux cibles séparées, même contrôle 2026 non chevauchant
jusqu'au 2 novembre. Aucun réentraînement des 21 944 modèles ni classement sur2026.
AUC médiane TOP100 : **0,4800 H10 / 0,5000 parcours H20**, contre
0,5111/0,5000 pour TOP1500 ; 44,33 %/44,00 % des titres avec AUC>0,5.
Fenêtres LONG positives : 201/552 (36,41 %) H10, 119/271 (43,91 %) H20 ;
fréquences sans sélection 37,06 %/46,67 %. Pas de trades Winner ni de PnL de
portefeuille : H10 proxy daily SL5/open11, H20 dominance du pic haussier.
Sources options/consensus toujours sous le minimum de20 fenêtres indépendantes
matures : aucune liste de fiabilité inventée, deux intersections vides et reçus
actualisés TOP100. Listes modèles seules disponibles, aucune promotion.
Vérification PASS, métriques TOP1500 reproduites, archives et source inchangées,
aucun appel fournisseur/LLM, SQL ou ordre. Même assistant, pas revue indépendante.
[Protocole, résultats et fichiers TOP100](univers_predictibilite_top100_20261104.md).
Complément demandé : tri AUC2023–2025 des titres qualifiés, TOP10 par cible,
contrôle2026 séparé. Meilleurs historiques AG H10(0,748), LAUR H20(0,857) ;
contrôles2026 respectifs0,378/0,944. Seulement8–9 observations de contrôle H20,
10–19 H10 ; pas de taux gagnant déduit de l'AUC, pas de promotion.
Filtre supplémentaire demandé : AUC historique ET2026 strictement>0,60.
TOP100 par AUC historique :32H10/37H20 ; TOP100 initial de fiabilité :7/20.
Listes TXT et détails CSV séparés sauvegardés, égalité0,60 exclue.
Sélection rétrospective utilisant2026 : cette période ne valide plus les noms
retenus, confirmation future nécessaire. Pas de changement de production.

## 2026-11-04 — Actions ordinaires : univers de fiabilité LONG par symbole, options et consensus

**TERMINÉ — pas d'univers fiable à promouvoir ; intersections non qualifiables faute d'historique des deux autres sources.**
5 254 symboles d'action_ordinaire.txt, indépendamment du TOP Oracle. PFBC ajouté
après correction documentée du nom Preferred Bank pris à tort pour un type préféré.
21 944modèles annuels locaux, zéro erreur de modélisation. Deux cas
demandés séparément : proxy daily LONG SL5/sansTP/sansTR/H10 net positif ;
pic haussier dominant le pic baissier absolu durantH20, deux pics et ordre conservés.
Fit/calibration propres au titre renouvelés annuellement, classement sur2023–2025
OOS et contrôle2026 jusqu'au2novembre exclu de la sélection. TOP1500 au maximum
par source, intersection stricte, aucune promotion automatique.
Inventaire courant : snapshots3 021titres depuisseptembre2026 ; volume30Min3 085 ; consensus4 585
depuis11octobre2026. Borne optimiste de fenêtres matures non chevauchantes :
insuffisante pour établir une fiabilité par titre, minimum préalable20fenêtres.
Pas de classement inventé ni de faux recul via les valeursEPSJ−7/30/60/90.
Prix qualifiésOOS2 392H10 et1 996H20 ; deux listes modèles de1 500.
Contrôle2026 non chevauchant : AUC médianeTOP1500 0,5111H10 /0,5000H20,
contre0,5000/0,5000dans les autres titres qualifiés ; médiane18/9fenêtres par titre.
Deux candidats cohérents exploratoiresH10 (FTS,HOMB), mais seulement3/2signaux
LONG indépendants2026 ; pas de robustesse démontrée. Aucun candidat cohérentH20.
CHRD/WFRD en quarantaine d'identité ; dates/empreintes21 944fits vérifiées,
72probabilités reproduites, dix tests passent. Les deux symbol_trade restent
vides avec reçu nonqualifié. SQL lectureseule, aucun fournisseur/LLM/ordre.
[Protocole, couverture et suivi](univers_predictibilite_20261103.md).

## 2026-11-03 — Oracle H10 TOP20 → spécialistes LONG par symbole → TOP10 → Winner

**TERMINÉ TECHNIQUEMENT — 9/9 simulations, zéro échec ; couverture intraday incomplète.**
Oracle choisi par l'utilisateur : `model-factory-20261030213826-eda503`.
Winner config figée SL5/sansTP/sansTR/H10, positioncomplète, confirmation2×5m,
délai930s ; 4kUSD par compte/année, marge cap2x conditionnel, risque natif.
Trois bras2024/2025/2026jusqu'au29octobre : TOP20,TOP10Oracle,TOP10LONGduTOP20.
398 modèlesLightGBM indépendants avec Platt propre au titre ; refit annuel,
calibration2023/24/25 et labels connus au plus tard28déc2023/30déc2024/30déc2025.
Huit tests passent ; zéro fuite de date constatée sur les398fits.
Cibleproxy dailyLONGnetSL5/timeopen11 ; confirmationsWinner réelles au replay.
TOP20 restauré avant les anciennes exclusions globales : **+122,38% ancien
non réutilisable comme référence identique**. Lacunes5m traitées par date
d'entrée avec réserve de sélection rétrospective, pas de suppression annuelle.
Rendements2024/2025/2026 : TOP20 **−7,28/−11,44/−14,37%**, TOP10Oracle
**−15,83/−22,94/+8,29%**, TOP10parsymbole **−16,09/−4,61/−2,74%**.
DD du filtre **−20,88/−18,64/−24,09%**, tauxgagnants **36,48/31,52/22,07%**,
159/184/145tradesclos ; capitauxfinaux3356,50/3815,46/3890,32USD.
Filtre meilleur queTOP20 en2025/26 seulement, queTOP10 en2025 seulement ;
ses trois années restent négatives. **Aucun avantage économique régulier démontré,
pas de promotion.** Les neuf comptes sont `INCOMPLETE_COVERAGE` : exclusions
de dates d'entrée fondées sur disponibilité future des données, pas filtretradable.
Rapports/empreintes/isolement/vérification arithmétique contrôlés sur9comptes,
zéro violation d'isolement ; même assistant, pas revue indépendante.
Deuxworkers max ; aucunLLM/fournisseur/broker/écritureSQL/promotion/modificationconfig.
[Protocole et suivi](winner_per_symbol_top20_top10_20261103.md).

## 2026-11-02 — US TOP20 : liens clients/fournisseurs, faisabilité partielle

**COMPLETED_DOCUMENTARY_FEASIBILITY — test économique en attente de couverture.**
Audit gratuit des archives SQL/locales : TOP20 originaux du30octobre,
modèle`model-factory-20261016180250-3b0515`, cutoff1novembre09:26UTC.
32soumissions SEC vérifiées couvrent14/20sociétés. Quatre liens commerciaux
explicites sur3/20titres : UCTT→AMAT/LRCX (22,3/38,8% du CA trimestriel),
FMC→Corteva (200MUSD de prépaiement, revenu différé), TSEM→Semtech (capacité
SiGe). SITM→Avnet exclu : les13,2% concernent l'activité Renesas acquise,
pas SiTime consolidé ; continuité contractuelle non prouvée. Deux partenariats
séparés, faux alias et relations bancaires exclus. Revue24couples/10témoins,
écart au plafond initial20 documenté ; même assistant, pas revue indépendante.

60associations news pour les quatre contreparties sur7jours, sans certification
sémantique/novelty ; pas60articles distincts garantis. Preuves retenues reçues
enoctobre : **0/13780couples historiquesTOP20 2024–septembre2026 couverts à temps**.
Ce n'est ni un échec d'AUC ni un audit exhaustif des237sociétés historiques.
Différent du graphe de cours P-MATH-1 déjàNO_GO. AucunLLM/API/prixfutur/fit/
backtest/ordre/écritureSQL/changementproduction, coût0USD.20tests ciblés passent.
[Sources, périmètres, dates et limites](economic_links_feasibility_20261102.md).

## 2026-11-02 — US TOP20 : embeddings des news, petit signal H5 non confirmé économiquement

**COMPLETED_EXPLORATORY_NOT_PIT — pas de promotion.** GO payant <=3 USD,
`text-embedding-3-large`, 256 dimensions ; 24 244 extraits uniques, 11 013 120
tokens, **1,43170560 USD**, 190 lots réussis, un rejet429 repris avec reçu,
zéro appel ambigu. Cache SQLite de recherche conservé ; pas de nouvel avis GPT,
Web, collecte news, SQL de production, ordre ou modification de batch/config.

TOP20 originaux CatBoost annuels 2024/2025/2026, 13 780 couples dont5 827 avec
textes. Train2024, choix de régularisation sur2025, évaluation2026 jusqu'au
30septembre ; purge des labels et exclusion des textes exacts traversant les
splits. Cible principale : signe de l'excursion maximale absolue de J+1 à J+20,
pas seul closeH20 ; H5/H10 secondaires. Trois bras prix/rang/news-count, texte,
combinaison. Aucun réentraînement Oracle. Textes historiques non certifiés PIT,
18 377 associations déjà tronquées, périodes déjà examinées : pas de holdout vierge.

AUC prix→prix+texte H5 **0,5179→0,5485** (2 170cas), H10 **0,4475→0,5238**
(2 141), H20 **0,4577→0,4997** (2 038). Dates sans chevauchement choisies avant
outcomes : **0,5100→0,5374** (674), **0,4309→0,4670** (445),
**0,4243→0,5327** (281). Texte seul H20 **0,5072** global et0,5651 sur281 :
ne pas choisir après coup ce sous-échantillon comme preuve positive.

H5 : précision du sens LONG 52,35% tous→54,75% retenus, contrôle50,30→51,72%.
Ce n'est pas le taux de trades gagnants. Diagnostic unitaire LONG TP10/SL10,
13bps/opération : moyenne nette H5 +0,233→+0,400%, mais sans chevauchement
**+0,134→+0,096%** ; H10 contrôle+0,305→−0,003%, H20+1,085→+0,959%.
Pas de rendement/DD de portefeuille calculé, pas de replay Winner. Les petits
gains apparents ne sont pas économiquement confirmés par ce contrôle.

16tests ciblés passent ; neuf modèles/19 047 probabilités reproduits à1,12e−16
max, cache et facturation vérifiés. Même assistant, pas revue indépendante.
Artefacts `artifacts/research/us_news_embeddings/20261102-v1`, cache
`artifacts/research/us_news_embeddings/cache.sqlite` réutilisable sans API.
[Protocole, résultats, coûts et limites](news_embeddings_pilote_20261102.md).

## 2026-10-30 — US : ajout du consensus au filtre options TOP20, intersection non mûre

Nouvelle lecture SQL bornée : reçus consensus EODHD disponibles depuis11octobre,
aucun consensus disponible avant les décisions septembre de l'audit options.
Intersection récente volume30Min+OI+révisionsEPS30/EPS30 : **9/13/12cas** sur les
27/28/29octobre, soit34couples/17sociétés, dont12retenusoptions. Hash/raw,
normalisation, runs terminés, disponibilité conservative, fraîcheur72h, ancrage0q
et>=3analystes vérifiés ; réserves comptables RESEARCH_ONLY maintenues.
**Zéroissuecommune mûre H5/H10/H15/H20** : aucuneAUC ou performance combinée.
Les premières fenêtresH5 finissent aux clôturesUS3/4/5novembre. Pas de
rétrodatation des lookbacksJ−30 d'octobre vers septembre, pas d'assouplissement
du minimum4couverts du filtre. Aucunfit/LLM/API/ordre/écritureSQL/changementprod.
Troistests réussis. [Intersection et suite mesurable](options_consensus_intersection_20261030.md).

## 2026-10-30 — US : filtre CALL/PUT du batch, nouvel audit exact TOP20 H5/H10/H15/H20

Branchement effectif vérifié : dernier `us_pipeline` du 29 octobre, étape10 via
`service.options_directional.pipeline`, même run options transmis à11/12 ;
13/20couverts, BAND/COHU/UCTT/SIMO retenus. LLM désactivé. Parité des20lignes
de sélection avec la relecture, aucun écart de motifs/features/scores.

Audit SQL READ ONLY, filtre actuel réutilisé (volume30Min+OIindicative,
rangs50/50, TOP20 initial, score>0,5, moitié supérieure, minimum4couverts).
19séances Oracle qualifiées/380couples, 99doublementcouverts (26,05%),89scorés,
36retenus. Résultats mûrs : septséances22–30septembre,50issues départagées,
dont21retenus sur10sociétés. Cible : excursion dominante avant SL10 propre à
chaquesens, parcours complet Hn ; ambiguïtés OHLC non forcées.

AUCquotidiennemoyenne mélange H5/H10/H15/H20 : **0,894/0,734/0,610/0,610**.
PartLONGdominant avant→après filtre : **68→85,71% / 68→80,95% /
62→66,67% / 62→66,67%**. Ce ne sont pas des taux de trades gagnants.
Sansstop,AUC **0,817/0,738/0,527/0,545** ; l'indice ne démontre pas une tendance
haussière persistante sur20séances. Volume seul dépasse le mélange àH10/15/20.

**EXPLORATOIRE / PAS DE CONFIRMATION PROSPECTIVE / PAS DE MODIFICATION.**
Scoresseptembre recalculés enoctobre, fenêtreschevauchantes, sociétésrépétées,
trèsfaible couverture.14retenus récents nonmûrs ; zéroissuemûre avec scoreOracle
physiquement disponible avantdécision.21testsréussis ; aucunfit/LLM/téléchargement/
ordre/écritureSQL. [Résultats et limites](options_top20_actualisation_20261030.md).

## 2026-10-29 — US : quatre signaux faibles, TOP20/TOP50 titres, 2020–2024 terminés

2023 complétée128→250séances :122dates Jul10–Dec29 scorées avec le LightGBM
figéJan5 2023, train disponibleJul6 2022/validationJan4 2023. Cours/features
déjà archivés ; nouvelle extension causale explicitée, pasnouveauxfoldsOOF.
1258séances2020–24,25160candidatsTOP20/62900TOP50, rangs figés avant labels,
aucunremplacementN+1.84featuresoriginales ; déciles terminauxH20 globaux
sur1580–1790titres, couverture≥95%, pas des déciles recalculés dansTOP50.
Huitvariantes achevées sanséchec/année manquante, deuxworkers simultanés max.

AUCquotidiennesmoyennes TOP20/TOP50 : VOL60D10/D1 **0,4904/0,4926** ;
E2LONGterminalH3≥3% **0,5092/0,5170**, cinqannées>0,50desdeuxcôtés ;
E3LONGnetpositif **0,4973/0,5185**,2/5et4/5années>0,50 ;
P-MATHclassifieurD1/reste **0,4897/0,4987**. E2/E3TOP50 indices faibles,
pasdémonstrationéconomique ni promotion. HespacéE2TOP50 0,5196/409dates,
E3TOP50 0,5201/57dates ; E3TOP20 0,5528/48dates n'effacepas sa série entière
à0,4973. Six tâchesP-MATH nonopérationnelles ; Holmcommun24comparaisons,
archivesindividuellesinchangées. Pas d'inversion du score ou choixde seuil aprèsrésultats.

Campagnereconstruite, pas réplicationidentique : trainminimum252dates/val63
figés faute504+126avant2020 ; toutesmaturités purgées, modèlesannuels passés.
E3 corrigeATRduJ+1contenantdufutur etbougied'entrée ignorée : ATR14jusqu'àJ,
SL2,5ATR/TPmin3ATRou7%, entréeopenJ+1,20séancesentréeincluse,sortieclose20,
gap≤3%, coûts16pballerretour. Cibles E2/VOL/P-MATH terminales distinctes
du signe du picH20 etde l'économieE3. Pasun backtestdeportefeuille/Winner.

52tests passent ; relecture séparéeparassistant, pasrevuehumaine :20empreintes,
41preuveschronologiques,10cas/28recalculsdecibles,40AUCannuelles reproduites
écartmax1,67e−16,huit sceauxvalables. Sourcesrevérifiées, aucuneécritureSQL,
API/LLM/ordre/changementmodèle/batchdeproduction. Annéesdéjàvues, universsurvivant
etajustementsrétrospectifsréservés. Racine `artifacts/research/us_weak_topn_2020_2024/20261029-v1`,
bilansannuels/principauxdans `summary/`.
[Protocole, résultats annuels et limites](signaux_faibles_top20_top50_2020_2024_20261029.md).

## 2026-10-28 — US : spread IEX contre SIP dans TOP10/20/50 Oracle

Audit de qualité des quotes, sans entraînement/inférence/backtest économique.
Oracle parcours `model-factory-20261016180250-3b0515`, univers tradable 1790.
Classements préexistants avant ouverture, signaux16/23/26oct → quotes19/26/27oct,
09h35/12h00/15h55NY. 62titres distincts,450couples,900réponsesHTTP200 archivées,
zéroerreurtechnique ; cotations au même cutoff historique, jamais postérieures.
Critères watcher quote≤60s,tailles>0,spread≤0,50% :TOP10 SIP60/90 IEX21/90 ;
TOP20 SIP128/180 IEX35/180 ;TOP50 SIP316/450 IEX92/450. RefusIEX parmi acceptéesSIP :
65,00%/72,66%/70,89%. TOP50 224refus supplémentaires :220spread,4fraîcheur ;
zéroIEXaccepté/SIPrefusé. Sixabsences communes aux deux flux, jamais spreadzéro.
Spreads médians propres aux flux TOP50 :IEX6,18%,SIP0,27% sur444quotesvalides ;
sur412couples frais≤60s,excèsmédianIEX−SIP5,18pointsde%. Critères30/300s concordants.
Réserve :23/26oct scores92,01%univers<95%contrat. Sur seul19oct qualifié97,37%,
TOP50 SIP105/150 vsIEX36/150,69refus supplémentaires :mêmeconclusion pratique.
Troisséances répétées/corrélées,aucunPnL ni bénéfice supposé des occasions exclues.
12tests ;recalcul séparé mêmeassistant4500cellules,900réponses scellées,7sources
inchangées ;pasrevuehumaineindépendante. AucunSQLécrit/LLM/ordre/changementproduction.
**PAS_DE_REMPLACEMENT_DIRECT_SIP_PAR_IEX** pour le contrôle des entrées Oracle.
[Protocole, résultats et limites](audit_spread_iex_sip_oracle_20261028.md).

## 2026-10-27 — US : consensus dans TOP10/20/50 Oracle et complément volume/OI

Audit borné hors ligne sur les mêmes cohortes scellées que l'audit options :
16 dates de scores >=95 % de l'univers1790 ; rangs des 27982 lignes reproduits
depuis les scores bruts. Consensus disponible dans l'intersection sur une seule
entrée,19octobre. RévisionsEPS30 couvertes8/16/43cas enTOP10/20/50 ; EPSactuel
vsJ−30:8/16/42 ; variationrevenus réellementobservée:9/17/43. Reçus/hash/raw,
ancrage0q,cutoff09:25NY,comptages/valeurscohérents ; réservesEODHD conservées.
H5SIP :AUC révisions30 noncalculableTOP10(huitSHORT),0,654TOP20(16cas),
0,315TOP50(43). EPS30:noncalculable/0,821(16)/0,487(42) ; revenus:
0,563(9)/0,567(17)/0,543(42). Une seule date,TOP20seulementtroisLONGsur16,
pas validation. EODHDprimaire sansbarres19–23octdansl'archive,pasfallback.
Mélangeunique50%options/50%révisions30 :couverturecommuneSIP0/1/5cas ;
TOP50AUC0,750options→0,875mélange surCINQcas/UNEdate,nonconfirmatoire.
H10/H20:zéroissuemûre ; aucunPnL ni tauxgagnant extrapolé. Dixréférencessources
parentsontévolué:réserveexplicite,archivesintactes,ancienssceauxinchangés.
35tests(11nouveaux) ;relecturemêmeassistant:15fichiers,7680lignes,72comptages,
144AUCpairwise. AucunSQL/API/LLM/fit/inférence/ordre/changementproduction.
PAS_DE_PROMOTION_CONSENSUS_OPTIONS ;petitindiceEPS30TOP20àobserverhorséchantillon.
[Bilan, tableaux et limites](consensus_options_topn_resultats_20261027.md).

## 2026-10-26 — US : classement par périmètre, pas de relance ancienne qualifiée

37familles scientifiques classées ;288rubriques du registre indexées comme
mentions documentaires, pas autant d'expériences indépendantes ni de périmètres
certifiés. Distinction univers/TOP20POURCENT/NpremiersTITRES/GlobalRank/autre
horizon/autre instant. Nombreuses reprises déjà faitesTOP10/20/50 :direction,
antiD1/composites, sondesprix, news/GPT/lifecycle, macro et optionsprospectives.
SourcesYahoo bloquées, surpriseEPS nonPIT, E23archivesfiltréesparfutur exclues ;
18références OOFanciennes vérifiées, zéro fichier présent, aucune restauration.
Candidat janvier2025volumeATM AUCinitiale0,593 :contrôle technique AVANT nouvelles
issues, H20TOP10/20/50 seulement15/45/73paires sur2/3/4sociétés(APP/PLTR/TSLA/NVDA),
H10recherche30/53/79paires sur3/4/5sociétés. Vintagehistorique noncertifié,
couverture nonreprésentative :pas de nouvelle AUC/PnL calculée ni de reprise
présentée comme qualifiée. Pas de meilleurpoids/horizon choisi sur ces manques.
Rectification :vrais modèles parcoursH10 DE RECHERCHE existent hors catalogue
production depuis19octobre ;scores2026 arrêtés1septembre, pas de jointure directe
aux optionsprospectives mi-septembre. Leur existence ne modifie aucun résultat
de l'audit précédent sur OracleH20. Six tests passent, sources/sorties scellées.
NoSQL/API/LLM/fit/inférence/ordre/changementproduction, archives seulement.
[Classement, couverture et correction d'inventaire](anciens_signaux_perimetres_et_reprises_20261026.md).

## 2026-10-26 — US : options dans TOP10/20/50 Oracle, indice H5 TOP20 non confirmé

Audit conditionnel demandé après l'audit large :NpremiersOracle AVANT options/
labels, sans remplacementN+1. Modèles parcoursH20 existantsbc35a7septembre et
3b0515octobre, aucunOracleparcoursH5/H10 trouvé, aucun nouveau fit/inférence.
16dates de scores≥95%univers1790 ;23octobre1647/1790réservé, autres trous
explicites. OptionsEODHDcouvertes24/160TOP10,56/320TOP20,178/800TOP50.
Même cible excursion surH5/H10/H20 avant propreSL10, pas clôture ni futurTOP.
H5 AUCvolume/OI/mix50/50 :TOP10 0,625/0,875/0,750 surSEPTobservations/deuxdates
à deuxclasses(23issues totales) ;TOP20 0,778/0,792/0,894 sur44/sixdates(54total) ;
TOP50 0,577/0,651/0,658 sur151/huitdates(172total). H10mix0,750/0,705/0,602.
H20 :0issueTOP10 ;4TOP20toutesLONG ;21TOP50dont2SHORT, seuleAUCquotidienne sur
QUATREcas/UNEdate :1,0noninterprétable comme preuve. NonchevauchementH5 au plus
UNEdate informative, zéroH20. Couverture faible, répétitions et univers survivant.
Tous résultatsEODHD rétrospectifs :scoresseptembrecréésenoctobre, folds causaux
mais pas preuve physiqueas-of. SIPTOP50 cinqcasH5créésavantdécision :AUC0,75
identiqueaux troisbras, pas confirmation ;0TOP10/unTOP20,0H10/H20.
24tests, revue264scores/792parcours/114AUC, labelsparent/rangs/hashes vérifiés.
Aucunpoidsoptimisé,SQLécrit,fournisseur/LLM,ordreouproductionchangé.
INDICE_CONDITIONNEL_H5_TOP20_A_CONFIRMER, pas de modèle/filtre promu.
[Bilan et distinction Oracle H20/issues H5](options_oracle_topn_resultats_20261026.md).

## 2026-10-26 — US : mélange volume call/put et OI, pas de gain incrémental démontré

GO pour combinaison unique50/50 des rangs, sans entraînement/poids optimisés.
Univers tradable1790, pas seulementTOP10 ; deux preuves réellement reçues avant
décision09:25NY, entrée suivante, plus grande excursion avant SL10 propre à
LONG/SHORT, ambiguïtés daily réservées. Pas la cible terminale des anciens0,547.
314945snapshots/261004barres30Min exportés READ ONLY, prixEODHD/SIP séparés.
Amendement avant issues :collecte prospective30Min au lieu de backfill1Day ;
aucun mélange/fallback de prix, aucune source bloquée. EODHD4566scores as-of,
796titres :H5 4137labels/20dates, AUCvolume0,5286/OI0,5507/mix0,5482 ;
H10 3631/15dates :0,5452/0,5262/0,5436 ;H20primaire406/139titres/5dates :
0,5396/0,4926/0,5244. Mélange inférieur au meilleur composant aux trois horizons.
Contrôles H-espacés même constat, H20 seulement84observations/UNEdate.
Première observation/titre :petits gains groupés H5/H10, pasH20 ni confirmation.
SIPsecondaire415labelsH5/150titres/5dates :0,5227/0,5671/0,5594 ;0H10/H20.
16tests passent ; revue5267scores/8602parcours/135AUC, anciennes4150valeursvolume
et4045OI reproduites écart0. Sources/sorties scellées, même assistant pas revue
humaine indépendante. Aucun fournisseur/LLM/SQLécrit/ordre/modèle/batch changé.
Pas de rendement ni filtre validé ; aucune nouvelle recherche de poids autorisée
par ces résultats. [Bilan, contrôles et limites](options_volume_oi_combinaison_resultats_20261026.md).

## 2026-10-26 — FR : mélange prix/AMF figé, petit gain exploratoire seulement

Une combinaison unique sans entraînement/recherche de poids :50%prix(mom5/20
équipondérés)/50%variationAMF mêmes détenteurs. Rangs calculés avant tout filtre
par issue future ; trois comparateurs sur mêmes titres/dates, pas de zéro pour
absence AMF. H5 :287observations/50titres/6dates, AUC prix0,5769, AMF0,5292,
mélange0,5885 (+0,0116), amélioration5/6dates. Sans chevauchement :95observations,
deuxdates seulement, prix0,5945→mélange0,6151. Première observation/titre :
AUCpoolée0,6705→0,6933. Sensibilité retrait d'une date : écart moyen toujours
positif,+0,0069…+0,0252, pas une validation OOS. H10 :47titres/UNEdate,
prix0,6118/AMF0,5736/mélange0,6609, nonconfirmatoire. H20 :0label mûr.
Petit indice de complémentarité, aucun filtre ou modèle promu, poids inchangés.
Huit tests passent, sceaux source vérifiés,477scores as-of archivés. Aucun SQL/
API/LLM/entraînement/ordre/changement batch. Période déjà vue, fenêtres répétées
et biais hérités ; aucune AUC convertie en taux gagnant ou promesse de rendement.
[Protocole, détail par date et limites](../fr/p0_p1_combinaison_egale_resultats_20261026.md).

## 2026-10-26 — FR P0/P1 : audit protégéSL10, H20 nonmûr, indices courts non validés

Six collectes de marché et deux sauvegardes,293codes actifs de collecte, pas
uniquementTOP10. Sources autorisées, SQLalpha_trade_fr SELECT/rollback et archives
locales seulement ; aucun entraînement/API/LLM/ordre/changement production.
Cible : maximum favorable avant stop10% propre à LONG/SHORT, pas clôtureH20 ;
gaps/ordre intraday inconnu/mêmes bougies conservés comme bornes/ambiguïtés.
Premiers snapshots5octobre→entrée6octobre ; prix au23octobre :14séances,
**0labelH20 mûr**, première fin théorique2novembre. Pas de backdating des dates
économiques AMF/DILA. ConsensusP3/INPIP2/optionsP3 hors périmètre, sources bloquées
non utilisées. H5/H10 secondaires : variations AMF AUC0,526/0,529 sur8/3dates
informatives, mais première observation par titre0,478/0,477 ; pas confirmé.
Momentum5 AUC0,556/0,594 sur6/1dates seulement. DILA860documents/214ISIN,
métadonnées sans texte/guidance qualifiée, pas de direction attribuée.
13tests passent. Revue hors ligne conserve l'archive initiale et retire l'ancien
aliasPERR du warmup pour les décisions d'octobre (ALPER seul), sans changer
les labels valides/AUC. NO_H20_DIRECTIONAL_VALIDATION_POSSIBLE_YET, aucune promotion.
[Bilan, couverture, résultats et limites](../fr/audit_directionnel_p0_p1_resultats_20261026.md).

## 2026-10-26 — TOP10×2 arrêté à la demande humaine, TOP10×1 préservé

Arrêt des superviseur/workers×2 et de leurs reprises, sans arrêt récursif du
superviseur partagé. Les six processus×1 (wrappers et workers) sont restés actifs.
1 441 rapports×2 terminés conservés, empreintes inchangées avant/après ; aucune
suppression ni compte partiel promu. État STOPPED_BY_USER et marqueurs durables,
pas de reprise×2 autorisée automatiquement. Ordonnanceur remplacé par×1 uniquement,
avec adoption du2023×1 existant ; le superviseur/replay2026×1 original continue.
Six tests ciblés passent. Sources legacy, paramètres économiques et profils
restent inchangés ; aucun SQL/API/LLM/entraînement/ordre/changement production.
Reçus : `artifacts/operations/winner-stop-top10-2x-20261026-v1`.
[Périmètre et convention d'arrêt](winner_arret_top10_2x_20261026.md).

## 2026-10-26 — Consolidation TOP50 réparée et file des grilles reprise

Incident de sérialisation seulement : les champs facultatifs de traçabilité
absents dans les anciens comptes devenaient NaN lors de la réunion aux comptes
corrigés. Adaptateur isolé NaN→null pour ces deux métadonnées dans le seul bilan
TOP50 ; métriques financières non finies et infinis toujours refusés.
Les300rapports et tous leurs fichiers sont vérifiés avant/après, inchangés ;
le CSV financier reste identique octet par octet. TOP20/TOP50 désormais600/600,
consolidation terminée. Aucun compte rejoué, aucune tolérance économique modifiée.
25tests passent. Nouvel ordonnanceur versionné pour reprendre la file ; adoption
du worker2024×2 existant, sans interruption des deux2026. Deux nouveaux workers
au maximum et trois centimes en incluant l'adopté ; contrôle commande/PID/date
de création, verrous et garde mémoire. Les cas qualifiés reprennent, sans écraser
les comptes scellés ni relancer des échecs bloqués. Moteurs legacy exacts conservés.
Reçus : `artifacts/operations/winner-consolidation-resume-20261026-v1`.
Aucun SQL/API/LLM/entraînement/ordre ni changement de production ; pas de nouvelle
conclusion de performance. [Incident, correctif et règles de reprise](winner_consolidation_reprise_20261026.md).

## 2026-10-26 — Pause20 et repriseSL1 terminées : pas d'amélioration globale

Deux comptes TOP20 LONG,4kUSD,min70USD,complets/cap1x,sansTP/TR/open21,2020–24.
Après DD15 du cycle : liquidation puis20séances complètes de pause. RepriseSL5
simple :10 007,19USD/+150,18%,DD−66,16%,575clôtures,25,74% gagnantes.
RepriseSL1 pendant20séances puisSL5 (lotsSL1 jamais élargis) :7 034,62USD/
+75,87%,DD−41,06%,743clôtures,14,80% gagnantes ;333achatsSL5/416SL1.
21contre17liquidations de cycle. Empreintes sources/sorties revérifiées,
audits terminés et parité des courbes avant première reprise confirmée.
Les deux variantes ont moins de rendement et un DD plus profond que le témoin
SL5 sans pause13 641,66USD/+241,04%/DD−36,25%. Aucune promotion.
Le seuilDD15 local n'est pas un plafond du DD historique ; les cycles de
pertes se cumulent. Graphique six variantes terminées+SPY dans
`artifacts/research/us_winner_completed_spy_visuals/20261026-v2`.
Consolidation locale seulement, aucun nouveau replay/API/SQL/ordre/changement
production. Historique exploratoire déjà vu, biais hérités, pas holdout vierge.
[Résultats globaux et annuels, conventions et limites](winner_pause20_bilan_20261026.md).

## 2026-10-26 — DD15 : pause20 puis reprise SL1 pendant20 séances

Variante supplémentaire lancée, sans remplacer le témoin pause20/SL5 en cours.
TOP20 LONG, 4 000 USD, minimum70 USD, positions complètes, cap1x, sans TP ni
trailing, détention20 séances puis sortie open21, compte continu2020–2024.
Après DD15 du cycle : liquidation intégrale, vingt séances NYSE complètes de
pause, puis nouvelles entrées SL1 pendant vingt séances (reprise incluse).
Ensuite, seules les nouvelles entrées reviennent SL5 : les lots déjà entrés
sous SL1 le conservent. Tout nouveau DD15 recommence le cycle entier ; aucun
apport ni plafond historique caché. Les plans non tentés changent de profil
sans prolonger leur échéance. Plafond d'admission historiqueSL3 inchangé.
19 tests passent (sept dédiés et douze du témoin pause20), sources et paramètres
communs vérifiés avant lancement. Comparaison globale/annuelle aux témoins sans
pause, pause3mois et pause20/SL5 ; parité des courbes avant la première reprise
contrôlée lorsque le témoin est disponible. Résultats en attente dans
`artifacts/research/us_winner_pause20_restart_sl1/20261026-v1`.
Archives locales uniquement, aucun SQL/API/LLM/entraînement/ordre ni changement
production. Recherche exploratoire avec biais hérités, pas une validation OOS
vierge ; SL1 et DD15 ne garantissent pas une borne des pertes ou du DD total.
[Protocole et conventions des deux fenêtres](winner_pause20_restart_sl1_protocole_20261026.md).

## 2026-10-26 — DD15/min70 : pause vingt séances lancée

Un compte TOP20,4kUSD,minimum70USD,FULL/cap1x,SL5/sansTP/TR/open21,2020–24,
identique au test DD15/pause3mois sauf durée/unité de pause. Après liquidation,
jour courant exclu,20séances NYSE complètes bloquées, reprise à la21e ouverture
suivante. Fériés/week-ends exclus, séances abrégées comptées, DST respecté.
Reset local sur vrai solde sans apport, aucun plafond global caché, DDhistorique
toujours mesuré.41tests passent dont reprise native avec signal frais, corruption
audit et calendrier fériés/DST ; aucune modification des anciens moteurs/fichiers.
Configuration effective0mois/20séances, contrôleur isolé. Les témoins sans pause
et3mois audités sont réutilisés, non recalculés. Comparaison globale/annuelle
prévue dans `us_winner_cycle15_pause20_min70/20261026-v1`, résultat en attente.
Archives uniquement, aucun SQL/API/LLM/entraînement/ordre/changement production.
Exploratoire et biais hérités, pas de promotion ni garantie DD15.
[Protocole et convention de décompte](winner_cycle15_pause20_min70_protocole_20261026.md).

## 2026-10-25 — SL3/min70 : lancé pour comparaison SL1/SL3/SL5

Un nouveau replay TOP20,4kUSD,minimum70USD,2020–24,FULL/cap1x,SL3/sansTP/TR/
open21. Même B4 natif, frais et plafond d'admission historiqueSL3 ; pas de
nouvelle pause/liquidation globale dans les trois bras. Témoins SL1 et SL5
réutilisés après contrôle sources/fichiers/configurations, pas recalculés.
Dix tests passent dont stop natif3% effectif et restauration des adaptateurs.
Runner existant réutilisé sans modification de ses fichiers, processus isolé
avec moteurs archivés identiques. Run `us_winner_sl3_min70/20261025-v1` lancé,
résultat et consolidation globale/annuelle des trois cas en attente de l'audit.
Archives seulement, aucun SQL/API/LLM/entraînement/ordre/changement production.
Historique déjà observé et biais hérités, pas de promotion.
[Protocole et sorties](winner_sl3_min70_protocole_20261025.md).

## 2026-10-25 — SL5/min70 : comparaison DD15 de cycle/pause trois mois lancée

Un nouveau compte TOP20,4kUSD continu2020–24, minimum70USD, FULL/cap1x,
SL5/sansTP/TR/open21, mêmes frais8pb/jambe et paramètres hors coupe-circuit.
Témoin audité réutilisé :13641,66USD/+241,04%,DD−36,25%,1022clôtures.
Amendement : liquidation100% au DD15 observé du cycle, pause3mois calendaires,
reprise sur vrai capital restant/reset B4local, aucun apport/plafond DD25 caché.
DDhistorique conservé ; seuil15% n'est pas une perte maximale garantie.
Vingt séances de parité préalable moteur courant désactivé/témoin archivé,
avant compte complet ; pas de certification de parité moteur sur toute l'histoire.
29tests passent, configurations hors cycle et sources actuelles/archivées vérifiées.
Run `artifacts/research/us_winner_cycle15_min70/20261025-v1`, lancement séparé.
Résultat économique en attente, pas de nouveau signal prédictif ni promotion.
Archives uniquement, aucun SQL/API/LLM/entraînement/ordre/changement production.
[Protocole et limites](winner_cycle15_min70_protocole_20261025.md).

## 2026-10-25 — Anticiper les mauvaises périodes Winner TOP20 : aucun veto robuste

Audit des deux comptes SL5/SL1 min70,4kUSD continu2020–24, sans nouveau replay.
Six signaux bornés et connus avant l'entrée : SPY/SMA50, volSPY20/médiane126,
breadth20TOP20<50%, momentum20relatif, ATR20≥5%, PF des20dernières clôtures<1.
Choix d'UN signal sur2020–22 purgé avant2023 : breadthTOP20 faible. Écart net
unitaire flag−autre, développement−4,005points, mais **+0,734en2023/+6,185en2024**.
Même inversion SL1 :+1,189/+0,240point. Pas de retournement opportuniste du filtre.
PF20 faible : défavorable2024(−2,179points) mais favorable2023(+4,471points).
ATR/vol changent aussi de signe, aucun secours transversal. Le B4 réduisait déjà
le budget de177/186entréesSL5 évaluables2024 ; pas de plafond global de détention.
Cinq tests,12canaris de préfixe exacts,103recalculs santé et dates/B4 contrôlés.
Sources/archives inchangées ; années vues, OOF/couverture future/admission native,
pas holdout ni effet causal d'un capital filtré. **NO_ROBUST_EARLY_WARNING_VALIDATED**.
Aucune modification de production, SQL/API/LLM/entraînement/replay/ordre.
[Bilan complet, règles et réserves](winner_anticipation_resultats_20261025.md).

## 2026-10-25 — TOP20 SL1 sans TP/trailing H20, minimum70 : lancé

Un nouveau compte2020–2024 compare SL1 au SL5/min70 en cours, capital4000USD,
TOP20 original, positions complètes, cap1x, mêmes frais/risque/B4/concentration.
Seul le SL effectif des campagnes passe5→1%. Aucun TP/trailing, sortie open21,
pas de nouvelle pause/liquidation globale. Admission SL3/plafond de quantité
historiques conservés : pas d'augmentation artificielle de taille pour SL1.
Sept tests passent dont stop natif à1%, refus d'élargissement de quantité et
comparaison des dates de configuration sérialisées sans ignorer de différence.
Run `artifacts/research/us_winner_sl1_min70/20261025-v1`, résultat en attente.
Audit indépendant et résultats annuels prévus ; comparaison si témoin terminé,
sinon attente explicite du témoin. Archives locales seulement, aucun SQL/API/GPT/
entraînement/ordre/changement de production. Historique exploratoire/nonPIT,
pas de promesse de réduction du DD malgré le stop plus serré.
[Protocole figé](winner_sl1_min70_protocole_20261025.md).

## 2026-10-25 — Minimum de position 70 USD, compte neuf 4 000 USD : lancé

Un replay supplémentaire 2020–2024 reprend le témoin TOP20 terminé à
5 178,78 USD (+29,47 %), avec UNE modification : minimum notionnel 155 → 70 USD.
Mêmes archives, moteur historique isolé, positions complètes, cap1x, risque
1,25 %, SL5/sansTP/TR/open21, B4/DD15 original, ni pause ni liquidation globale
ajoutée. Pas de reprise des presets actuels ou d'héritage2019. Neuf tests passent ;
comparaison exhaustive de configuration et contrôle natif du minimum.
Run `artifacts/research/us_winner_min70_4000/20261025-v1`, lancé le25octobre.
Résultat encore en attente ; audit monétaire/sorties/entrées/coverage et annuel
prévu. Recherche exploratoire/nonPIT/couverture future, aucune promotion.
Aucun SQL/API/GPT/entraînement/ordre/changement de production.
[Protocole figé](winner_min70_4000_protocole_20261025.md).

## 2026-10-25 — SL5/H20 avec pauses, dépôt7980,17USD : comparaison à capital égal terminée

Un nouveau compte fixe2020–24, TOP20,FULL,cap1x,SL5/sansTP/sansTR/open21,
frais8pb/jambe et risque identiques à la référence DD15/pause4000USD.
Seul le dépôt/equity initial passe au montant EXACT7980,1667511581745USD
du témoin neuf sans pause déjà terminé à39598,15USD. Pas de positions/plans
hérités de2019, pas de sélection mensuelle ni nouveau calcul du témoin.
Liquidation totale DD15 de cycle, pause3mois calendaires, reprise au capital
restant/reset local B4 ; pas de plafond DD25 historique ni recapitalisation.
25 tests passent dont replay natif de liquidation avec dépôt7980USD.
Audit monétaire adapté explicitement au dépôt, pas d'hypothèse4000USD cachée.
Run terminé et audité sous`artifacts/research/us_winner_cycle15_matched_capital/20261025-v1`.
Avec pauses :**27196,44USD/+240,80%,DD−39,61%**,370 clôtures,96 gains/274
pertes,25,95% gagnantes, capital investi moyen7738,91USD(35,36%equity),
11 liquidations/11 reprises,7 positions finales valorisées. Sans pauses :
39598,15USD/+396,21%,DD−35,82%,1027 clôtures/22,10% gagnantes.
Écart avec pauses :**−12401,70USD**,DD plus profond3,79points. Contrairement
au test4000USD, aucune amélioration économique/réduction du DD historique
ici.377 achats/327 sorties ordinaires/43 globales, pauses/reset/cash/frais/
positions/DD audités ; sources et fichiers vérifiés après exécution.
Archives locales existantes, aucun SQL/API/GPT/entraînement/ordre/changement
production. Sensibilité au capital/trajectoire, pas de promotion ni de garantie.
[Résultats et limites](winner_cycle15_capital_7980_resultats_20261025.md).

## 2026-10-25 — Sélections mensuelles30/50/100 DD15/pause3mois terminées

TOP20,FULL,4000USD continu2020–24,cap1x,frais inclus. Liquidation DD15 de cycle,
pause trois mois, réarmement sur capital restant, sans plafond historique.
30séances :7704,43USD/+92,61%,DD−45,08%,479 clôtures/26,10% gagnantes.
50 :8698,06USD/+117,45%,DD−45,55%,408/26,96%.100 :7133,55USD/+78,34%,
DD−50,37%,399/28,57%.11 liquidations et11 reprises chacun ; positions finales
valorisées. Les références fixes à MÊMES règles DD15/pause font mieux :
SL5sansTP/TR/H20,+243,11%,DD−33,94% ; TR15,+173,60%,DD−39,45%.
Pas d'avantage démontré de la sélection mensuelle,100 non supérieur à30/50.
Seuil15 local n'est pas un DD historique plafonné. Audits complets, historique
déjà observé/nonPIT/couverture future, pas de promotion ni changement live.
[Bilan complet](winner_monthly_cycle15_30_50_100_bilan_20261025.md).

## 2026-10-25 — Audit contrôlé de l'écart départ2019/départ2020 terminé

Témoin+495,26% reproduit à l'identique :4000USDjuillet2019→23810,29fin2024,
dont7980,17USD déjà atteints fin2019. Compte neuf2020avec4000→5178,78(+29,47%,
DD−48,76%). Neuf2020avec7980,17→39598,15(+396,21%,DD−35,82%),contre+198,37%
sur2020–24 pour le compte continu hérité. Capital et état font bifurquer les
contraintes non linéaires, pas un simple multiplicateur de gains. Réinitialiser
seulement B4 fin2019 n'a AUCUN effet sur le témoin. Ne pas attribuer le résultat
aux seuls seuils155USD/6% : traces2022effectives surtout10%, pas6%.
Trois comptes audités, pas de changement de stratégie ni de garantie future.
[Résultats et limites de causalité](winner_ecart_dates_depart_resultats_20261025.md).

## 2026-10-25 — TOP50/2017 : qualification du centime et reprise prioritaires

Arrêt253/300 surSL7/TR10/H15/TP15,13,68!=13,69. Réutiliser le correctif
FIRST_FULL_FILL_AVERAGE_V1 après preuve réelle, conserver253 comptes scellés,
valider les éventuelles dérives antérieures, puis reprendre sans nouvel audit
assoupli. Nouveau superviseur adopte2022/2024 sans arrêt, troisième slot dédié
TOP50.6 tests de sélection/adoption passent. Qualification démarrée, pas encore
un achèvement300/300. Aucun SQL/API/LLM/ordre/production ni règles DD changées.
[Protocole d'incident](winner_incident_top50_2017_20261025.md).

## 2026-10-25 — Priorité à la reprise2024, sans interrompre2022

La file centimes legacy était limitée à un worker occupé par1x2022 : pas de
données ni d'autorisation fournisseur manquantes. À la demande utilisateur,
remplacement du seul ordonnanceur, worker2022 adopté et maintenu. Deux slots
au total incluant2022 ; reprise1x2024 prioritaire (214/300 déjà conservés),
puis qualification et reprise2x2024 (213/300). Anciennes sources/règles DD,
verrous annuels, comptes scellés et audit conservés.3 tests de sélection de
priorité passent. Worker2024 démarré, reçu d'adoption et suivi dans
`artifacts/operations/winner-2024-priority-20261025-v1`. Aucun SQL/API/ordre
ni changement de production. Ne pas confondre reprise active avec achèvement.
[Protocole de reprise](winner_reprise_prioritaire_2024_20261025.md).

## 2026-10-25 — Août2026 SHORT, veto GPT7–9/6–9 avec/sans confirmation

Six comptes SHORT et deux témoins LONG terminés, même cohorte237/420 TOP20,
4000USD,demi-position,cap1x,SL7/sansTP/sansTR/open21,frais8pb/jambe.
Emprunt supposé0,3%/an, non certifié ; max5 SHORT conservé du profil.
Direct sans veto/7–9/6–9 :**−0,45/−0,25/+0,09%**, DD−7,41/−6,03/−6,84%,
18/16/16 clôtures,27,78/31,25/31,25% gagnantes. Confirmés :
**−5,11/−4,68/−4,58%**,20 clôtures et1 position valorisée chacun,15% gagnantes.
130/237 excursions dominantes baissières,106 haussières,1 égalité : faible taux
LONG n'implique pas une majorité écrasante SHORT ni rentabilité du miroir.
Les22 pertes LONG Winner viennent toutes du SL ;5 positions restent ouvertes.
14 tests passent ; reproduction intégrale des2 témoins LONG (achats/sorties/
courbes5m), comptabilité/risque/loan/sorties scalaires SHORT contrôlés.
MeilleurSHORT seulement+3,57USD, aucun avantage robuste démontré, confirmation
défavorable sur ce mois. GPT nonPIT/couverture future/seuils rétrospectifs,
pas de holdout ni promotion. Aucun SQL/API/GPT/ordre/changement production.
[Résultats et limites](gpt_short_aout_2026_resultats.md).

## 2026-10-25 — Août2026 : entrée directe J+1 sans confirmation Winner, quatre filtres GPT

À la demande utilisateur après les faibles taux gagnants, suppression de la
confirmation/cassure et de l'attente d'entrée Winner. Achat proposé uniquement
à l'ouverture J+1 ; refus annulé, aucun retry ultérieur du même plan. Maintien
du sizing demi-position, capital4000USD partagé, cap1x, SL7/sansTP/sansTR/open21,
risque/frais natifs et même cohorte237/420. Pas de SQL/API/LLM ni changement live.

Sans veto :**3856,40USD/−3,59 %**, DD−13,85 %,21 clôtures/3 gains/18 pertes,
14,29 % gagnantes. Veto1–3 :**3831,55USD/−4,21 %**, DD−13,88 %,21/2/19,
9,52 %. Veto1–4 :**3941,83USD/−1,45 %**, DD−11,16 %,17/2/15,11,76 %.
Veto1–5 :**3933,41USD/−1,66 %**, DD−11,36 %,19/3/16,15,79 %.

Tous les directs sont clôturés au30septembre. Les témoins Winner à filtre
identique valent3942,06/3942,06/4019,44/3968,81USD avec encore4–5 positions
valorisées : taux clôturés non directement comparables en maturité. Rendement
direct inférieur dans les quatre cas ; retirer la confirmation ne résout pas
la faiblesse observée sur ce mois.11 tests passent,78 achats/78 sorties
scalaires, cash/frais/PnL/DD audités ;109 niveaux SL7 des comparateurs vérifiés
inchangés. GPT non PIT, couverture future et petit mois déjà observé : aucune
validation indépendante ni promotion.
[Résultats et comparaisons détaillés](gpt_veto_direct_open_aout_2026_resultats.md).

## 2026-10-25 — Winner LONG août2026 : élargir le veto GPT à1–5 n'améliore pas1–4

Un seul nouveau compte, mêmes archives GPT et237 signaux qualifiés/420,
SL7/sansTP/sansTR/H20-open21, demi-position sans renfort,4000USD,cap1x,
frais8pb/jambe et B4 natif. Les trois comparateurs sont repris après audit
des empreintes. Aucun SQL/API/LLM, entraînement, ordre ou changement live.

Veto1–5 :193 avis d'origine,86 signaux admissibles/17 sociétés exclus,
soit12 scores5 supplémentaires contre1–4. Avis invalides/sans score conservés
comme avant ; veto à la création du plan, pas à chaque fill ni sur les
positions déjà ouvertes. **3968,81USD/−0,78 %**, DD−10,05 %,25 achats,
21 clôtures (2 gains/19 pertes,9,52 %),4 positions ouvertes valorisées,
capital utilisé moyen1318,49USD.15 tests passent,25 entrées/21 sorties
scalaires et cash/frais/PnL/DD audités ; sources et résultats vérifiés.

Contre Winner seul/veto1–3 :+26,75USD/+0,67point. Contre1–4
(4019,44USD/+0,49 %) :**−50,64USD/−1,27point**, sans amélioration du taux
gagnant. PnL clôturé+3,04USD mais absence de la position MRVL contribuant
+53,67USD en latent au1–4. Les parcours de portefeuille et de concentration
diffèrent : pas une attribution directe à un seul score5. Résultat exploratoire
sur un mois GPT rétrospectif non PIT et seuil élargi après observation ;
aucune robustesse ni promotion démontrée.
[Comparaison complète et limites](winner_veto_gpt_1_5_aout_2026_resultats.md).

## 2026-10-25 — TOP20 mensuel100, DD15/pause trois mois sans plafond global (en attente des références)

Variante supplémentaire demandée : même contrat DD15 de cycle/liquidation
totale/pause trois mois calendaires/reprise sur capital restant, sans plafond
DD25. La mention initiale DD20 est interprétée selon la règle détaillée DD15,
annoncée avant lancement. Seule la fenêtre mensuelle passe à100 séances,
soit100 rendements et101 clôtures antérieures au mois évalué.

Compte évalué de janvier2020 à décembre2024,4000USD,TOP20,FULL,cap1x,frais et
profils identiques aux variantes30/50. Les six références DD15 identiques déjà
en cours sont réutilisées après audit et scellement : aucun second calcul
de ces six comptes. Le worker attend leurs rapports puis rejoue seulement
`MONTHLY_100`, sans attendre les quatre autres comptes du parent.

**33 tests passent** : causalité100 séances, calendrier complet, politiques
incompatibles rejetées, dépendances et restauration des adaptateurs, contrôles
DD15 existants. Aucun résultat économique disponible à ce stade. Pas de
SQL/API/LLM, entraînement, ordre ni changement de production.
[Protocole et suivi](winner_monthly100_cycle15_pause3m_20261025.md).

## 2026-10-25 — Sélection mensuelle TOP20 : DD15 de cycle, pause trois mois, sans plafond global (en cours)

Variante demandée après les résultats DD20/pause3m/global25. À chaque baisse
de 15 % depuis le sommet du cycle : liquidation totale au prochain prix
observable, annulation des plans, trois mois calendaires de pause, puis
nouveau cycle sur le capital restant avec remise à zéro B4/DD de cycle.
Aucun apport et aucun plafond global caché ; le DD historique reste mesuré.
Plusieurs cycles peuvent cumuler des pertes bien supérieures à 15 % ou 25 %.

Six shadows recalculés, deux sélections mensuelles30/50 et deux témoins fixes,
TOP20 original, positions complètes, cap1x, mêmes profils/frais/risques hors
amendement. Adaptateur limité au processus de recherche ; aucune source
originale scellée ni configuration de production modifiée. Pas de SQL/API/LLM,
entraînement ou ordre. **73 tests passent** et un smoke de vingt séances sur
archives réelles est audité ; il ne compte pas comme un résultat complet.
Série des dix comptes lancée dans un dossier séparé ; verdict économique
en attente. [Protocole, règles et suivi](winner_monthly_cycle15_pause3m_20261025.md).

## 2026-10-25 — Winner TOP20 : investigation contrôlée de l'écart des dates de départ (en cours)

SL5/sans TP/sans trailing/H20, position complète : le compte continu depuis
juillet 2019 termine à 23 810,29 $, contre 5 178,78 $ pour le compte neuf
de janvier 2020. Les politiques effectives et archives sont identiques,
mais pas l'état du portefeuille : 7 980,17 $ et six positions héritées à
fin 2019. Sur 2020–2024, le premier gagne encore +198,37 % contre +29,47 % :
le seul cumul de 2019 n'explique pas l'écart. En 2022, 64 contre 2 407
tentatives refusées pour risque/capacité ; ne pas les confondre avec des
titres indépendants ni attribuer tous ces refus au drawdown sans détail.

Trois replays locaux successifs lancés : reproduction intégrale du témoin,
départ neuf 2020 avec le même capital 7 980,1667511581745 $, puis compte
hérité avec seule mémoire B4 réinitialisée fin 2019. Chaque clôture/flux du
témoin doit être reproduit ; mêmes sources scellées, ancien moteur isolé,
observateurs sans changement de décision, audits cash/frais/entrées/sorties.
**13 tests passent avec le moteur historique**. Pas de SQL/API/LLM/ordre,
modèle ni modification en production. Aucun verdict causal à ce stade.
Le reset B4 est une intervention diagnostique, pas une stratégie proposée.
[Protocole, hypothèses et suivi](winner_ecart_dates_depart_audit_20261025.md).

Premier mécanisme établi dans le contrat : à allocation B4 de 6 %, le budget
de risque/SL5 réserve incluse ne finance pas le minimum de 155 $ tant que
l'equity reste sous 11 392,50 $, avant autres contraintes. Un compte de
6 000 $ est ainsi plafonné à 81,63 $ par entrée, contre 258,67 $ à 19 012 $.
Cela peut créer des trajectoires non proportionnelles, mais la contribution
effective à l'écart final reste à mesurer par les replays.
[Calcul et précautions d'interprétation](winner_ecart_dates_depart_constats_20261025.md).

## 2026-10-25 — Winner LONG : veto GPT1–4, amélioration exploratoire d'août

Extension utilisateur du veto1–3, sans nouveau GPT, SQL, fournisseur, modèle
ou ordre. Même TOP20 août2026, cohorte237/420, SL7 sansTP/sansTR, H20/open21,
demi-position sans ajout, compte4000USD, cap1x et risques/frais identiques.
Témoin scellé déjà audité réutilisé ; un seul compte nouveau, sources et
entrées vérifiées identiques. Avis VALID1–4 uniquement, veto avant création
du plan, sans annuler les plans antérieurs, sans remplacer par TOP21.

172 avis1–4 d'origine,74 admissibles (contre4 pour1–3). **4019,44USD/+0,49%**
contre3942,06USD/−1,45% au témoin : **+77,39USD/+1,93point**. DD−9,87% contre
−11,55%.26 achats,21 clôtures (2 gains/19 pertes,9,52%), cinq positions
ouvertes valorisées dans le capital final. PnL clôturé gagnant+58,02USD,
perdant−374,24USD ; capital utilisé moyen1475,57USD, frais9,94USD.

Six clôtures du témoin absentes (toutes perdantes), trois nouvelles également
perdantes : l'avantage du portefeuille n'est pas une attribution causale aux
seuls trades supprimés.26 entrées/21 sorties scalaires et cash/frais/DD
audités ;12 tests passent. GPT non PIT, petit mois, biais de couverture future
et seuil élargi après résultat1–3 : **pas de robustesse ni de promotion live**.
[Protocole, résultats et limites](winner_veto_gpt_aout_2026.md).

Complément sur **chacun des74 signaux exclus**, indépendamment du capital ou
des positions déjà ouvertes : en achat LONG systématique openJ+1, SL7 fixe,
sansTP/TR, open21 et8pb/côté, **11 gagnants /63 perdants** (14,86%/85,14%).
Après première confirmation Winner :**5 gagnants/51 perdants/18 encore ouverts**
au30septembre, aucun sans entrée. Ce ne sont pas les trades du portefeuille :
15 sociétés, cas répétés/chevauchants ; les18 ouverts ne sont pas assimilés
à des pertes.130 sorties scalaires/vectorielles et74 confirmations natives
contrôlées,2 nouveaux tests passent, aucun API/SQL. Archive `signal-outcomes-v1`
du run1–4. Le « zéro gagnant exclu » ne valait que pour les clôtures du témoin.

## 2026-10-25 — Winner LONG SL7/sansTP/sansTR : veto GPT1–3 d'août sans effet

GO utilisateur, puis amendement avant lancement : SL7 fixe, trailing et TP
désactivés dans les deux bras, H20/open21 depuis fill.420 TOP20 d'août2026,
mêmes avis GPT déjà archivés, demi-position sans ajout, compte4000USD, cap
effectif1x, risques B4/DD15 de la référence native et8pb/jambe. Ne pas confondre
avec les expériences de liquidation DD25/pause. Suivi jusqu'au30 septembre,
positions ouvertes valorisées sans sortie terminale fictive. Aucun nouvel appel
GPT, entraînement, fournisseur, SQLwrite ou ordre ; configuration inchangée.

237 signaux communs qualifiés,183 exclus pour couverture SIP ;30 avis de score3,
dont4 admissibles au veto (CCOI trois dates, MXL une). Avis invalides/null gardés,
aucun TOP21 de remplacement. Veto avant création du plan uniquement, sans
annulation d'un plan antérieur ni vente d'une position ouverte.

**Deux comptes exactement égaux** en trades et courbes :3942,06USD,−1,45%,
DD−11,55%,29 achats,24 clôtures (2 gagnantes/22 perdantes,8,33%),5 positions
ouvertes. PnL des gains/pertes clôturés+58,02/−445,77USD, capital utilisé moyen
1551,74USD. **Écart du veto0USD** ; aucun achat effectif modifié, autres plans
valides pouvant subsister. Pas de preuve que le veto au moment du fill soit
équivalent : il n'a pas été testé, ni ajouté après observation.

58 entrées et48 sorties scalaires auditées, cash/frais/DD réconciliés,10 tests
passent. Incident de consolidation `run.lock` Windows corrigé par finaliseur
séparé sans rejouer les deux comptes ; source/rapports originaux inchangés,
amendement et ancien échec conservés. Historique GPT non PIT, petit échantillon,
biais de couverture future et pas de parité live complète. **Pas de promotion.**
[Protocole et résultat](winner_veto_gpt_aout_2026.md).

## 2026-10-25 — GPT TOP20 août2026 : deux excursions H20 et ordre des extrêmes

21 séances,420 couples de37 titres, Oracle annuel2026 parcours H20 figé avant
2026. GPT `gpt-6-luna`, prompt tendance/preuves v9 plus divulgation historique,
sans Web : news publiées sur7 jours et prix/volume arrêtés à J. Consensus
collecté seulement depuis octobre exclu d'août. Entrée de référence J+1 open,
20 séances incluses, hausse maximale ET baisse minimale avec leurs premiers
timestamps5min, ordre indéterminé dans une même bougie. Pas de PnL ni d'ordre.

420 réponses archivées dans `llm_news_analysis_research_runs`, coût estimé
0,57057 USD sur plafond4 :315 valides,104 citations exactes non traçables et
une réponse incomplète, toutes conservées sans retry payé.242 parcours5min
complets,178 incomplets non promus ;164 croisements avis valide/parcours complet.
Sur107 avis orientés hors égalité, côté dominant correct42,99%, contre43,93%
toujours-LONG et56,07% toujours-SHORT sur les mêmes lignes. Sans chevauchement
par symbole :20 cas,45% corrects. Score7 :32 cas complets,9 LONG dominants,
23 SHORT ; excursions moyennes+9,66%/−18,83%, sommet avant creux81,25%.
Ce n'est ni un taux de trades gagnants ni la validation d'un filtre inversé.

Bug d'évaluation SQL Decimal comparé à float corrigé par module de reprise
séparé : source/protocole/avis initiaux scellés et inchangés, amendement explicite,
29 tests passent,242 timestamps/prix extrêmes comparés aux Decimal originaux.
Aucun appel supplémentaire. Aucune réponse valide ne franchit les seuils live
>8 LONG / <3 SHORT. **Pas d'avantage directionnel démontré** : historique
reconstruit non PIT, univers survivant, petit échantillon et horizons chevauchants.
[Protocole, bilan et réserves](gpt_top20_aout_2026_deux_extremes.md).

## 2026-10-24 — Reprise des anciennes grilles, protocole d'origine conservé

L'utilisateur demande de reprendre les autres calculs stoppés et confirme que
les anciens runs gardent leurs règles. Reprise effectivement lancée vers
23h55 Paris : grilles TOP10 1x et2x, TOP50/2017, compagnon de qualification
des centimes et ancienne sélection mensuelle. TOP20/2017 reste terminé,
non recalculé. Les deux nouvelles séries DD poursuivent séparément.

Copies scellées des deux modules moteur d'avant le changement DD chargées
dans des processus isolés et héritées par leurs sous-processus. Le moteur
courant n'est pas restauré ; aucune règle DD25/pause20 n'est ajoutée aux
anciennes combinaisons. Vérification explicite des sources effectivement
chargées et de tous les autres hashes, sans désactivation générale du contrôle.
**7 tests passent**, dont replay natif dans un sous-processus neuf prouvant
l'absence de la configuration/du moteur de liquidation nouvelle dans l'ancien.

1567/3000 et1039/3000 rapports des grilles1x/2x conservés, TOP50 à149/300,
ancien mensuel à2/10. Les combinaisons terminées sont vérifiées puis ignorées ;
une combinaison ou un compte interrompu est recalculé depuis son propre début,
sans prétendre restaurer un portefeuille intraday non checkpointé. Au plus cinq
workers anciens, pas de doublon de millésime avec le compagnon de correctif.
Les snapshots2018/2026 manquants peuvent être lus en SQL READ ONLY selon le
protocole initial ; pas d'écriture SQL, fournisseur, LLM, entraînement ou ordre.
[Isolation, reçus et suivi](winner_legacy_resume_20261024.md).

## 2026-10-24 — Winner mensuel : liquidation DD15 et deux variantes de coupure

Huit calculs précédents stoppés à la demande utilisateur, superviseurs compris,
rapports déjà terminés conservés. La première version avait le sizing B4/DD15
mais pas les ventes globales configurées : ne pas attribuer ses performances
à une liquidation réellement exécutée. Nouveau raccordement causal aux
campagnes/quantités résiduelles, annulations confirmées, cash et frais natifs.
À DD15, vente des50 % de positions les moins favorables en PnL latent dollars,
arrondi par nombre de lignes ; pas de halving répété à chaque bougie.

Deux séries autorisées de dix comptes sur les mêmes archives TOP20,4000 USD,
cap1x, position complète sans ajout, mêmes six profils et choix mensuels30/50 :
`hard25` liquide totalement à25 % de DD historique et s'arrête définitivement ;
`cooldown20` liquide à20 % de DD du cycle, attend trois mois calendaires puis
reprend avec capital restant et signaux récents, **sans effacer le cap global25**.
L'épisode B4 et le pic local sont seuls réinitialisés. Les gaps/frais peuvent
faire dépasser les seuils : aucun DD artificiellement plafonné. Chaque règle
recalcule ses propres shadows ; pas de mélange avec les anciennes courbes.

Validation ciblée et non-régression : **180 tests passent**, dont coupure15/25, priorité des stops,
absence de double vente, revente au prochain open connu avec gap, pause de
trois mois/fins de mois/DST/jour férié, reprise native avec signaux récents et
conservation du pic global. Les deux replays courts de21 séances sur archives
passent l'audit scalaire/cash/frais. Les deux séries complètes sont effectivement
relancées le24 octobre vers21h49 Paris : premiers comptes shadow en cours,
0/10 terminé par variante au démarrage. Progrès dans les deux dossiers du
protocole, reçus de tests et sources scellés séparément. Aucun résultat
économique nouveau annoncé à ce stade. Sans SQL,
fournisseur, LLM, entraînement, ordre ou modification des seuils YAML de production.
Périodes déjà examinées, secteurs non PIT et filtre de couverture future :
toujours exploratoire, pas de parité live complète.
[Protocole et deux dossiers](winner_monthly_dd15_dd25_20261024.md).

## 2026-10-24 — Winner TOP20 2020–2024 : choix mensuel sur 30/50 séances valorisées

GO pour deux portefeuilles adaptatifs avec classement sur les trente ou
cinquante derniers rendements de séance, positions ouvertes valorisées à la
clôture. Six profils fixes déclarés avant le run (SL5/H20 sans TP, avec trailing15,
avec TP20, SL3/TR10/TP7/H10, SL5/TR15/H15, SL7/H20). Six comptes shadow continus
depuis juillet 2019 alimentent les choix ; deux comptes adaptatifs et deux
témoins fixes commencent début 2020 à 4 000 USD, sans reset jusqu'à fin 2024.
Pas de modèle entraîné ni de concaténation artificielle de rendements annuels.
Profil choisi avant la première ouverture du mois, appliqué à l'entrée réelle ;
les positions financées gardent leurs protections, les plans non tentés peuvent
être réarmés sans prolongation. Position complète, cap brut 1x, vingt places,
dix entrées/180 jours, risque B4/DD15, frais et secteur/corrélation conservés.
Archives TOP100 causales déjà scellées ⇒ TOP20, 333 titres distincts plus SPY.
Lectures SQL READ ONLY si nécessaire, pas de fournisseur, SQLwrite, LLM, ordre
ou changement des autres grilles. Couverture future commune/secteurs actuels,
univers survivant et périodes déjà examinées : comparaison exploratoire,
aucun holdout neuf ou avantage présumé. **48 tests ciblés passent**, dont
replays natifs au changement de mois, profils financés immuables, horizon
effectif selon policy, cutoff/N+1 clôtures et invariance aux données futures.
Préparation terminée : 334 snapshots (333 titres et SPY). Premier replay
interrompu par un défaut de périmètre de l'adaptateur mensuel : le passage de
sortie avant ouverture traitait aussi des campagnes non échues, sans bougies.
Correction versionnée conservant le sous-ensemble demandé et ses seuls plans
de remplacement ; sources précédentes scellées inchangées, aucun profil,
risque ou frais modifié. **55 tests ciblés passent**, dont reproduction de
l'erreur et replay natif de deux positions à échéances distinctes. Reprise
effectivement relancée le 24 octobre à 15 h 46 Paris sur les archives existantes,
sans lecture SQL ni téléchargement : premier compte shadow à 2/1 386 séances
au contrôle initial, dix comptes au total. Aucun résultat économique mensuel
encore disponible.
[Correctif, amendement et suivi](winner_monthly_scope_repair_20261024.md).
[Protocole complet, paramètres, suivi et limites](winner_selection_mensuelle_30_50_20261024.md).

## 2026-10-24 — Winner TOP20 2017 : comparaison TP20 contre absence de TP

GO pour ajouter uniquement un TP à 20 % au test de capacité : position
complète, SL5, sans trailing, H20/open21, vingt positions maximum, dix entrées
par titre sur 180 jours. Rejouer séparément les deux couvertures (stricte et
assouplie) avec les mêmes archives et comparer chacune à son bras sans TP
terminé. Portefeuille entier, risque B4/DD15, frais et cap brut 1x inchangés.
Un TP peut modifier les entrées suivantes ; les pics observés ne remplacent
donc pas un replay. Gaps TP plafonnés et collision SL d'abord inchangés,
audits cash/prix/sorties stricts. Pas de qualification de données raccourcie
après une sortie TP favorable. Sources précédentes et production inchangées.
**29 tests ciblés passent**. Nouveau run séparé lancé : première variante
stricte effectivement à 7/147 séances lors de la vérification initiale, aucun
résultat TP20 présumé. Hypothèse rétrospective issue des pics observés, non holdout ; biais
de couverture future et limites OHLC/PIT hérités explicitement conservés.
[Protocole et suivi](winner_top20_tp20_2017_protocole_20261024.md).

## 2026-10-24 — Winner TOP20 2017 : capacité assouplie, test autorisé

Même SL5/sans trailing/sans TP/H20, mais position complète, vingt places LONG,
dix entrées par titre sur 180 jours. Contrôle séparé conservant la qualification
Jsignal..Jsignal+40, puis couverture moins restrictive à l'entrée jusqu'à
Jentrée+20. Baseline archivée demi-position/huit places/cinq entrées inchangée.
La vérification des données futures reste un biais de sélection déclaré,
pas un filtre causal utilisable en production ; aucune bougie ou prix inventé.
61 observations daily passées, secteur/corrélation, risque B4/DD15, frais,
exclusion après trois pertes/90 jours conservés, cap brut 1x. Audit strict de
chaque achat/sortie et du cash, avec contrôle des lacunes pendant détention.
Deux replays locaux supplémentaires seulement, archives scellées, pas de SQL,
fournisseur, entraînement, ordre ni modification des quatre runs existants.
**23 tests ciblés passent**. Le worker séparé est lancé le 24 octobre ;
lecture des archives scellées effectivement constatée, deux bras à exécuter.
À ce stade aucun rendement du nouveau protocole n'est établi.
[Protocole, limites et suivi](winner_top20_capacity_2017_protocole_20261024.md).

## 2026-10-24 — Winner : extension commune de la qualification des centimes

GO pour qualifier les autres arrêts 2020 x2, 2021/2022/2023 x1/x2, et les
éventuels autres cas du même mécanisme dans les quatre grilles. Compagnon
versionné, sources scellées et ancien correctif 2020 x1 inchangés. Reproduction
du trade fautif obligatoire, explication numérique précise, puis replay corrigé
avec audit strict inchangé. Contrôle SHA256 de tous les comptes conservés.
Un niveau initial potentiellement changé est détecté dans un compte EXPI/2022
déjà terminé : replay et parité économique obligatoires avant conservation.
Deux workers supplémentaires maximum, priorité basse, qualifications avant
reprises longues, verrous annuels partagés et finalisation globale seulement
après complétude vérifiée. Aucun succès de qualification présumé au lancement,
ni entraînement, SQL, fournisseur, ordre ou modification de production.
**46 tests ciblés passent**. Lancement du compagnon vérifié le 24 octobre :
sept cas connus dans la file ; diagnostics 2021 et 2022 x1 effectivement en
cours sur leurs archives, autres cas en attente. Cela ne signifie pas que les
sept qualifications sont déjà réussies. Le suivi vivant fait foi.
[Gates, suivi et limites](winner_qualification_centimes_commune_20261024.md).

## 2026-10-23 — Winner 2020 : correction du prix reconstitué avant protections

Incident TOP10 x1 au profil `SL5_TROFF_H5_TP20`, après 104 comptes terminés.
Rejeu ciblé reproduisant CNK : 48 actions achetées 11,30 USD le 22 septembre
2020 ; la multiplication/division du prix moyen produit 11,300000000000002,
puis stop 10,74 au lieu de 10,73 attendu. Audit strict maintenu, pas de
tolérance élargie ni de bougie supprimée. Adaptateur process-local borné aux
premiers fills complets IOC ; les sources natives scellées des quatre runs
ne sont pas éditées. Validation du profil fautif avant reprise des profils
manquants, avec conservation et vérification des rapports antérieurs.
13 539 achats antérieurs contrôlés : aucun niveau initial SL/TP modifié.
**36 tests passent**. Le rejeu correctif isolé du profil défaillant termine
les 253 séances 2020 : **132 BUY_FILL et 129 sorties scalaires vérifiés**,
statut `PASS_SCALAR_EXITS_CASH_FEES_AND_ENTRIES`. Reprise x1 de l'année
principale lancée après cette validation, avec les 104 comptes conservés.
Le suivi `year-2020.json` indique l'avancement ; seule une résolution finale
scellée autorise à considérer l'ancien incident du superviseur comme résolu.
Pas de correction live déclarée ni de résultat économique nouveau ici.
[Diagnostic, périmètre et reprise](winner_2020_correctif_centime_20261023.md).

## 2026-10-23 — Comparaison Winner TOP20/TOP50 2017 sans levier : lancement autorisé

Deux grilles exploratoires de 300 profils, mêmes règles que TOP10 et plafond
d'exposition effective 1x. Période du 2 juin au 31 décembre 2017, capital 4 000 USD,
HALF sans renforcement, 8 positions maximum, frais et risque natif inchangés.
Scores TOP100 déjà archivés, identité exacte du TOP10 vérifiée, aucune nouvelle
prédiction ni entraînement. Snapshots TOP10 conservés ; ajouts SQL READ ONLY
pour les rangs supplémentaires, aucun téléchargement fournisseur ni écriture SQL.
Comparaisons finales à profil identique, capital utilisé, DD, taux gagnant,
couverture et temps sans position. Pas de résultat économique annoncé ici.
Les deux grilles décennales continuent sans modification. Biais de couverture
future, univers survivant et 2017 partiel restent explicites.
[Protocole et suivi](winner_top20_top50_2017_protocole_20261023.md).

## 2026-10-23 — Grilles natives1x/2x : réparation du pilotage et reprise conservatrice

GO de réparation après constat de résumésglobaux figés et absence de2020
malgré2017terminé en1x. Piles des deuxpilotes lues sans injection : attente
dans `ProcessPoolExecutor.shutdown(wait=True)`. Après arrêt ciblé desquatre
workers de recherche identifiés (PID/parent/création/module), tracebackoriginal
révélé sur lesdeux : **PermissionError lisant `year-2017.json`** pendant les
remplacements atomiquesWindows. L'exception faisait sortir du pilote, mais la
fermeture du pool attendait les deuxannées, masquant l'erreur et bloquant
l'enchaînement. Aucun batch, collecte, broker ou autre modèle arrêté.

Nouveau superviseur indépendant des sources/protocoles économiques scellés :
retriesJSONbornés, statut temporairement illisible conservant dernièrevaleur,
sous-processus annuels indépendants, deuxmaximumpargrille, erreurs immédiates,
reprise des seuls comptes manquants et saut des années complètes. **18tests
passent**. Pas de changement de profils, frais, prix, risque, levier, métriques
ou classement ; pas d'écritureSQL/fournisseur/ordre.

Avant relance, vérificationSHA256 et reçu des comptes conservés : **459en1x,
407en2x**, dont300comptes2017 déjàterminés en1x. Aucunrapport terminé effacé
ou altéré. Seuls les profils interrompus, nonencore scellés, sont rejoués.
Reprise des mêmes dossiers sous amendement `supervisor-v2/amendment.json`.
Première preuve d'enchaînement : snapshot2020 démarré en1x (38/77titres au
snapshot de contrôle),2019 repris ;2x reprend2017/2019. Vérifier les compteurs
vivants pour l'état actuel, pas ces instantanés. Les reçus préservés restent
comparés au contenu lors de la finalisation.

[Cause et commandes corrigées](winner_grilles_reparation_pilotage_20261023.md).
Reprises : module `scripts.research.us_winner_grid_supervisor_repair_20261023`,
`--kind 1x` ou `--kind 2x`. Ne plus utiliser les anciens pilotes sur ces mêmes
dossiers. Le sélecteurglobal terminé et ses poids ne sont pas modifiés.

## 2026-10-23 — Sélecteur global Winner TOP100 : dataset et entraînement lancés

GO utilisateur après contrôle des deux grilles :149/3000comptes1x et20/3000
comptes2x au snapshot initial, sans erreur ; les deux calculs sont conservés.
Nouveau run séparé TOP100 causal, apprentissage02/06/2017–2024, validation2025
et test2026au30/09 sur **TOP10 primaire**. Six configurations SL/TP/trailing/
horizon fixées avant résultats ; HALF/confirmation2/attente20/sansajout fixes.
Un LightGBM global CPU, pas unmodèle parsymbole ; cible avantage netunitaire
contreREFERENCE, pas probabilitéLONG/SHORT ni rendement annuelportefeuille.

Douze tests passent ; smoke de126comparaisons de sorties vectorielles/scalaires
sur archives SIP réelles passé. Dataset parsymbole avec reprise, fenêtres
nonchevauchantes et maturité communeJ+41 ; labels tardifs fin2024/2025/2026
exclus du split concerné. Macrovintages et secteursnonPIT exclus des features :
premièreversion prix/volume du titre et contexteprixSPY, pas une qualification
implicite de toutes les tablesmacro/consensus. Attente de fin complète2018
avant les nouveaux snapshots ; aucun nouveau téléchargement.

**Construction des données lancée ; pas encore de modèle entraîné ni de
résultat validé à cette inscription.** Fit automatique seulement si effectifs
qualifiés suffisants ; paramètres fixes, référenceconstante choisie2025,
test2026sansrefit. Résultats unitaires et bootstrap mensuel avant éventuel
rejeuportefeuille séparé. Aucun SQLwrite, fournisseur/GPT, ordre, changement
YAML/Oracle ou modification des grilles actives. Réserves de survivants,
couverturefuture, OST et annéesdéjàétudiées maintenues.
[Protocole complet](winner_selecteur_global_top100_protocole_20261023.md).
Canonique : `artifacts/research/us_winner_global_selector/20261023-v1/`.
Suivi `progress.json`, logs `log/winner-global-selector-top100-20261023-v1.*.log`.

## 2026-10-23 — Grille Winner parallèle avec plafond d'exposition2x

GO utilisateur : deuxième run avec levier2x, sans arrêter ni modifier le1x.
Même300profils/3000comptesannuels, mêmeTOP10/cohorte, mêmes archives annuelles
copiées et vérifiées parSHA256 depuis le1x ; aucun appelSQL oufournisseur
supplémentaire pour ce run. Adaptateur limité au processus, sources1x scellées
inchangées. Plafondbrut risque1→2, compte margin/pouvoird'achat2x explicites.
Budget derisque partrade, sizingHALF, maxpositions/secteur, B4DD15 et frais
inchangés : **pas d'exposition2x garantie ni de quantités doublées**.

Neuf tests passent (dont la grille native initiale). Smoke20séances2017
terminé et audité :2achats/2sorties, cash/frais/confirmation. L'exposition
maximale de ce smoke n'est que0,256x : ce n'est pas une preuve d'utilisation
du levier, ni une mesure de son apport. Runcomplet lancé avec2workers distincts
en parallèle du1x. Capitalbrut/equity moyen etmax, fractiondesséances5m au-dessus
de1x, capitalemprunté et financement publiés, puis comparaison appariée des
comptes terminés. Pas deTOP3 ni de verdictglobal à ce stade.

Réserves de couverturefuture, universsurvivant, secteursactuels, OST et OHLC
inchangées. Les années nonencore archivées attendent le snapshot1x, sans
nouvelle collecte. [Protocole2x](winner_grille_native_2x_2017_2026_protocole_20261023.md).
Canonique : `artifacts/research/us_winner_native_grid_2017_2026/20261023-2x-v1/`.
Progression `progress.json`, reprise par le module
`scripts.research.us_winner_native_grid_2x_2017_2026_20261023 --phase run --workers 2`.

## 2026-10-23 — Grille Winner native 2017–2026 : lancée, pas de résultat final

GO explicite après validation du02/06/2017–30/09/2026. **300profilsLONG,
3 000comptesannuels**, moteur Winner natif, HALF sans ajout,4000USDannuels,
8bps/jambe, B4DD15 et plafond brut1x conservés (pas de2x forcé contre le risque).
SL3/5/7, trailingOFF/3/10/15/20, TP OFF/7/10/15/20, détention5/10/15/20 puis
ouverture suivante. TOP10 causal fixé avant couverture, pas de remplacement.
16tests passent ; smoke2017vingtséances avec2achats/2sorties, audit scalaire,
cash/frais et entrée passés. Calcul complet lancé avec2processus maximum.

**Réserve majeure : 213/1470signaux2017 couverts** sur la fenêtre commune
attente+détention ; les1 257autres restent exclus explicitement. Résultat sur
sous-ensemble, pas sur tout leTOP10 ni preuve de parité live totale. Couverture
future/survivants/secteursactuels/OST nonexhaustifs demeurent des biais.
2018traitée après fin du rattrapage en cours ; pas de fournisseur relancé par
la grille. Sources scellées, snapshotsSQL READONLY et checkpoints parcompte.
TOP3 choisi sur2017–2023 puis2024–2026 publié sans réajustement ; années déjà
vues, pas holdoutindépendant. **Pas deTOP3 ni de promotion à ce stade.**
[Protocole](winner_grille_native_2017_2026_protocole_20261023.md),
[suivi/reprise](winner_grille_native_2017_2026_suivi_20261023.md).
Canonique : `artifacts/research/us_winner_native_grid_2017_2026/20261023-v1/`.

## 2026-10-23 — Grille Winner : période acceptée, scores causaux figés

L'utilisateur confirme **02/06/2017–30/09/2026**, avec 2016–début2017 en
amorçage. Qualification label-free du TOP10 sur **2 345 séances / 23 450 lignes**,
347 titres distincts, aucune date attendue sans scores. OOF préférés sur
1 983 dates ; SQL avec lineage causale vérifiée sur 362 dates absentes des OOF.
Modèle `437ed1` jusqu'en2024, `102eca` en2025, `bc35a7` en2026, sans sélection
selon PnL. Disponibilité train/validation strictement antérieure ; rang1..10,
aucun doublon. Six tests passent. Snapshot valide v2 (v1 non finalisé après
erreur technique de sérialisation, corrigée avant v2).

**Grille économique non lancée, TOP3 non calculé** : qualification intraday,
daily/OST et protocole fini restent nécessaires. Rattrapage2018 relancé
séparément sur demande utilisateur, sans refresh, après HTTP429 ; il progresse.
Les six tests et les scores présents ne certifient pas la couverture des prix.
Aucun entraînement, fournisseur ni écritureSQL dans la qualification des scores.
[Périmètre validé et suite](winner_grille_2017_2026_perimetre_valide_20261023.md).
Canonique : `artifacts/research/us_winner_grid_scores_2017_2026/20261023-v2/`.

> **Reprise après téléchargement intraday 2020–2025** :
> [note complète du futur sélecteur de configurations Winner](TODO_reprise_selecteur_configurations_winner_20261021.md).
> Téléchargement annoncé d'environ trois jours ; extension 2016–2019 seulement
> envisagée. À la reprise : couverture réelle puis scores Oracle OOS, pas
> entraînement ou relance automatique. L'audit contextuel ci-dessous est terminé.

## 2026-10-23 — Grille2016–2026 : précontrôle terminé, période exacte non testable

Demande de grille longue etTOP3 après téléchargement5m. **Aucun rejeu économique
nouveau lancé, aucunTOP3 inventé.** ArchivesOOF des quatre modèles et44requêtes
indexéesREADONLY examinées ; deux tests passent. Plus ancienOracle causal au
02/06/2017 (`437ed1`), pas2016. Les archivesOOF existent avant2024 même si la
lineageSQL n'a pas de lignes2016–2023. Ne pas appliquer un modèle futur à2016.

Backfills2016–2017/2019/2020–2024 affichentCOMPLETED, mais2018 conserve un run
BLOCKED18679/23270après429 et un plan de reprise affichéRUNNING192/44750.
LeSIP2025–2026 affiche aussiRUNNING23914/39380, avec2026déjàCOMPLETEDdans un
autre plan. Compteurs reçus, pas preuve de processus vivant ou de séances
complètes ; qualification titre×séance encore à faire, pas de relance fournisseur.

Choix demandé : utiliser2016–début2017 pour amorçage et tester02/06/2017–30/09/2026,
ou étudier unOracle antérieur pour inclure réellement2016. Pas d'entraînement,
écritureSQL, changement de production ou fallback caché. Grille/critèreTOP3
à sceller après confirmation du périmètre, sans mélanger l'ancienne grilleJ+H
et le contratWinner depuis le fill.
[Préparation détaillée](winner_grille_2016_2026_preparation_20261023.md).
Canonique : `artifacts/research/us_winner_grid_history_readiness/20261023-v1/`.

## 2026-10-23 — Winner SL3/TP15/TR3/open11 : mieux queTP7 ici, 2025 toujours perdante

GO pour relever uniquement le TP7→15 %. SL3/TR3/open11, attente20, TOP10Oracle
parcoursH20, confirmation5m, HALF sans ajout, capital4000USDannuel, coûts8bps,
risqueB4DD15 et plafond effectif1x inchangés. Même cohorte1428/1027 et mêmes
archives scellées ; aucune nouvelle collecte, SQL, entraînement, ordre ou
modification de production. Différences de cash et d'activité après les premières
sorties possibles, pas de taille initiale augmentée à cause du TP seul.

**TERMINÉ ET AUDITÉ / PAS DE PROMOTION.** TP15en2025 :−7,45 %, DD10,00 %,
58gagnants/124perdants, taux31,87 %, capital3702,14USD ; TP7−8,68 %,DD9,68 %,
taux31,46 %. TP15en2026au30/09 :+7,72 %,DD3,63 %,69/104,taux39,88 %,
capital4308,79USD ; TP7+4,30 %,DD3,67 %,taux39,31 %. Rendement amélioré de
1,23/3,42points, DD2025 légèrement aggravé ; pas domination sur tous critères.

Capital brut moyen236,38/284,20USD, gains moyens14,69/19,30USD contre pertes
9,28/10,03. Le trailing reste dominant : seulement2/5sortiesTP15, aucuneopen11.
Gagnant médian+2,10/+2,82 %, pas+15 %. Une position ouverte valorisée en2026.
Ne pas interpréter la variation comme une preuve directionnelle ni « optimum ».

Adaptateur local de l'ancien lanceur ET du scalaire, sans réécrire les sources
TP7 scellées. **29tests passent**, smoke5séances11achats/11sorties, puis deux
comptes complets :356achats/355sorties vérifiés àTP15 explicite. Cash/frais/
positions/PnL/DD passent ; comparaisonTP7/TP15 et sources scellées revérifiées.
RéférencesTP7 réutilisées, pas rejouées. Années déjà vues, limitesPIT/OST/quotes
héritées, aucune nouvelle grille ou activation automatique.
[Protocole](winner_sl3_tp15_tr3_open11_protocole_20261023.md).
[Bilan et comparaison](winner_sl3_tp15_tr3_open11_bilan_20261023.md).
Canonique : `artifacts/research/us_winner_sl3_tp15_tr3_open11/20261023-v1/`.

## 2026-10-23 — Winner SL3/TP7/TR3/open11 : taux gagnant supérieur, pas de gain transversal

GO explicite après l'audit des pertes. Variante unique, pas grille : stop3 %,
TP7 %, trailing3 % sur hauts déjà connus, dix séances depuis le fill entrée
incluse puis vente open11. Mêmeattente20/mêmesTOP10/mêmeconfirmation5m/HALF,
sans ajout. Pas de nouveau modèleOracleH10 : l'Oracle d'amplitude resteH20.

Même cohorte native1428/1027 sur2510/1880signaux, mêmes4000USDannuels/coûts8bps/
risqueB4DD15/plafond effectif1x. Même formule de sizing, pas quantités identiques
quandSLchange. Référence WINNER_ONLY SL7/TR15/open21 déjà auditée réutilisée,
pas le HALF_CONTROL+12,92 %. Fichiers existants scellés, aucun nouvel accèsSQL,
provider, entraînement, ordre, batch, YAML ou moteur modifié.

**TERMINÉ ET AUDITÉ / PAS DE PROMOTION.** Variante2025 :−8,68 %, DD9,68 %,
56gagnants/122perdants, taux31,46 %, capital3652,94USD ; témoin−11,83 %,
DD15,73 %,16,98 %gagnants. Variante2026au30/09 :+4,30 %, DD3,67 %,68/105,
taux39,31 %, capital4172,07USD ; témoin+19,96 %,DD10,92 %,31,67 %gagnants.

Trailing3 coupe les grands gains : gagnant médian net+2,02/+2,94 %, pas+7 %.
Capital utilisé moyen206,65/241,62USD, contre340,90/1844,19témoin ; DD non comparé
à risque égal. Durées gagnantes1,95/1,82séances, perdantes1,46/1,44. Zéro sortie
open11 : tous les trades fermés touchent une protection avant ; une position
2026reste ouverte valorisée. Pas de causalité isolée entre les quatre paramètres.

24tests passent ; smoke5séances11achats/11sorties audités. Deux années complètes
ensuite,352achats/351sorties scalaires et cash/frais/prix/chronologie/DD passent.
Sources/rapport scellés vérifiés. Références auditées réutilisées, pas rejouées.
Risque gaps/collision stop-prioritaire/TPgap plafonné pris en compte, pas de
garantie d'exécution réelle. Aucune nouvelle grille ou activation automatique.
[Protocole](winner_sl3_tp7_tr3_open11_protocole_20261023.md).
[Bilan complet](winner_sl3_tp7_tr3_open11_bilan_20261023.md).
Canonique : `artifacts/research/us_winner_sl3_tp7_tr3_open11/20261023-v1/`.

## 2026-10-23 — Winner seul : audit des pertes, pas de filtre d'entrée confirmé

**TERMINÉ / AUDIT DESCRIPTIF / AUCUNE PROMOTION.** 179 achats archivés du
Winner natif SL7/TR15 : 173 clôtures (2025 :9gagnants/44perdants ;2026 :38/82),
six ouverts censurés. Pas un nouveau backtest ni l'ancien HALF_CONTROL+12,92 %.

12/44 et29/82pertes avaient atteint au moins+7 % avant leur sortie, avec bornes
OHLC sans supposer le high avant le stop. Flags non exclusifs de rebond après
stop à clôture+7 % :20/44 et38/76fenêtres complètes ; délais médians5,57/7,11jours
calendaires, baisse intermédiaire médiane d'au moins11,31/10,21 % depuis l'entrée.
Ce n'est pas une preuve pour élargir/supprimer le SL. Faux départ immédiat :3/44
et7/82 ; partition exclusive complète publiée, six fenêtres futures2026 censurées.

Onze sondes pré-entrée figées, médianes/AUC et couverture parannée ; pas de
confirmation stable dans le sens prévu. Exemple gap :0,659→0,481 ; faibleATR :
0,386→0,592. Pas de seuil/signe retourné après observation. Couverture titres
33/53 et109/120 ; contrôle sans chevauchement2025 seulement3gagnants, AUC réservée.
173préfixes et audit scalaire des173chemins/44cellules passent,12tests ciblés.

Inventaire OST parent VIDE, pas une preuve d'absence ; raw/PIT réservés.
P06 protégeait déjà les gains sans confirmation transversale : ne pas refaire
passer cette idée pour une nouvelle preuve. Aucun entraînement, SQL, provider,
ordre, nouvelle règle ou changement de production.
[Protocole](winner_audit_pertes_protocole_20261023.md),
[bilan et fichiers](winner_audit_pertes_bilan_20261023.md).
Correction d'horlogeV2 : STOP natif enFINde5m, pas début. Bougie de sortie
réservée pour bornes ambiguës et premierbarpostsortie récupéré. Audit scalaire
corrigé passe, mêmescatégories/effectifs/chiffresprincipaux et sondes d'entrée
exactement identiques ; une observation immédiate2025 est maintenant inconnue.
[Amendement](winner_audit_pertes_amendement_horloge_20261023.md).
Canonique : `artifacts/research/us_winner_loss_diagnostics/20261023-v2/`.

## 2026-10-22/23 — Veto Winner natif ET réplication +12,92 % : non confirmé

GO économique après l'audit de tendance : six comptes2025/2026 comparant Winner
seul à KEEP7 et KEEP5, ratio volatilité20/60 faible d'abord figé, priorité Oracle
conservée entre les retenus, aucun remplacement TOP11 ni sélection de vrais
perdants futurs. Règle déjà non validée2022/maxT ; expérience exploratoire après
lecture des périodes récentes, pas de promotion ni holdout indépendant.

Coordinateur Winner actuel, risques natifs, capital4000USD indépendant par
année/bras, SL7/TR15/sansTP, HALF, sans renforcement, deux clôtures5m ; vingt
séances depuis le fill puis vente open21. Plafond risque1x conservé malgré
levier YAML autorisé2x ; DD15, coûts canoniques et financement6,5%/252. Deux
overlays factoriels non qualifiés exclus identiquement, Pearson conservé.

Anciennes213campagnes de rangs différents non mélangées. Snapshot existant
READ ONLY :4 262 675SIP5m/131titres. Candidats initiaux2510/1880, cohortes communes
1428/1027 (attente+détention complètes) ; biais de couverture future et univers
survivant. Douze réservesJ2026. Secteurs actuels, daily split ancien, inventaire
OST non certifié exhaustif : pas parité broker/PIT intégrale.

V1 échec de staging2025 car full=1 donne HALFentier0 ; processus arrêté,
pas de PnL partiel promu. V2 adaptateur refuse seulement ces plans selon la
fonction native, sans taille/budget augmenté ; six comptes entièrement rejoués.
Cache readonly du calendrier officiel testé, code V1 scellé conservé.

**TERMINÉ / 32tests / AUDIT DES SIX COMPTES PASSÉ.** Rendements2025 témoin/Garder7/
Garder5 :−11,83/+0,51/+3,98 % ;2026 :+19,96/+1,57/+7,61 %. DD2026 :10,92/12,57/
12,21 %. Le filtre dégrade2026, y compris taux gagnant31,67→27,27/28,57 %.
617achats et65échéances vérifiés, cash/frais/PnL réconciliés. Activité2025 du
témoin réduite parB4 dès10avril : effet capital/risque, pas seule direction.

GO parallèle pour la vraie question « améliorer+12,92 % » : ancien HALF_CONTROL
SL5/TR15, compte4000continu, échéanceJ+20 depuis Oracle, risque planifié2 %, pas
B4. Seul veto modifié. Quatre tableaux de chacun des témoins8/25bps exactement
reproduits,30tests et6reconstructions passent. Frais8bps : témoin2025/2026
+12,92/+33,19 %, Garder7+13,86/+14,53 %, Garder5+15,60/+11,87 %. Capital cumulé
6016,01contre5216,21/5173,03USD ; DD plus faible via moins d'exposition. Même
non-confirmation sous25bps.416dates J connues, une laissée sans filtre.

Ni comparaison à risque égal, ni holdout indépendant ; deux années déjà vues,
sonde initiale non validée2022/maxT. Aucun seuil adapté, aucune promotion.
[Bilan des deux protocoles](winner_filtre_bas_classement_bilan_20261023.md).
Aucun entraînement, écritureSQL, téléchargement, batch, modèle, ordre ou YAML
production modifié. Aucun suivi automatique créé.
[Suivi et commandes](winner_filtre_bas_classement_suivi_20261022.md),
[protocole](winner_filtre_bas_classement_protocole_20261022.md).
Canonique : `artifacts/research/us_winner_bottom_rank_filter/20261022-v2/`.

## 2026-10-22 — TOP10 Oracle parcours : tri par tendance sur vingt séances, pas de signal stable

**AUDIT UNIVARIÉ TERMINÉ / PAS D'ENTRAÎNEMENT / PAS DE PROMOTION.** Cible différente
du seul rendement H20 : moyenne des vingt rendements de clôture depuis open J+1,
avec persistance et recul préalable séparés. TOP3/TOP5 au sein des mêmes TOP10
CatBoost parcours OOF puis modèles annuels `437ed1`/`102eca`/`bc35a7`, sans ATR,
consensus, remplacement TOP11 ni vente fictive au sommet. Dix-huit sondes prix/
force relative, cinq champs marché et rang/score Oracle en témoins ; pas les
173 features amont. Liens avec E3/E14/TP-avant-SL/filtre TP15SL7 explicités.

19 490 candidats/1 949 décisions/324 titres ; 17 230 observations sur 1 723 dates
TOP10 complètes après contrôles/purge, 317 titres. Anciens caches EODHD split,
pas nouvel audit SIP ; univers survivant et vintages PIT réservés. 2026 comparé
jusqu'au 10 septembre, maturité au cutoff archivé 9 octobre. Quatorze décisions
encore inconnues dans ce cache, douze candidats J non qualifiés excluent leurs
dates entières ; aucune substitution. 420 candidats de bord purgés.

Meilleure sonde en découverte : **volatilité20/volatilité60 faible d'abord**.
IC quotidien découverte +0,0534, validation2022 −0,0674, contrôle2023 +0,0435,
2024 −0,0337, 2025 +0,1101, 2026 +0,0880. Gain d'aire TOP3/TOP5 2025
+1,972/+1,179 points et 2026 +1,307/+1,539, mais validation −0,902/−1,425.
En 2025 le recul préalable augmente malgré meilleure aire/persistance. Aucune
sonde ne passe les gates avant confirmation ; meilleure p maxT 0,629>0,05.
Les chiffres d'aire ne sont ni taux de trades gagnants ni rendements portefeuille.
Pas de choix de nouvelle règle sur les seules années récentes favorables.

29 tests ; revue scalaire 19 161 parcours/20 métriques, 34 448 IC quotidiens,
300 politiques ; second audit reproduit 18 p maxT et 12 intervalles d'aire.
498 préfixes récents contrôlés. Même assistant, pas seconde revue humaine.
V1 format de date arrêté avant labels, V2 normalisation de lecture seulement,
sans réécrire le code gelé ni les prix. Aucun modèle, SQL, batch, API/LLM, ordre,
configuration production, entraînement ou téléchargement changé.
Verdict `NO_STABLE_UNIVARIATE_PATH_TREND_RANKING`, pas preuve d'impossibilité
multivariée. Nouvelle suite uniquement après GO distinct.
[Bilan](oracle_tri_tendance_parcours_bilan_20261022.md),
[protocole](oracle_tri_tendance_parcours_protocole_20261022.md).
Canonique : `artifacts/research/us_oracle_path_trend_ranking/20261022-v2/`.

## 2026-10-22 — Consensus : trois variations et sortie inverse, H5 non évaluable

**CALCUL BORNÉ TERMINÉ / EFFECTIF INSUFFISANT / PAS DE PROMOTION.** Même univers
1 790et13 448paires réelles ; variation seuleA contre trois variations identiquesB
sur troisopensNYSEsuccessifs/quatreobservations liées,même0q/ancrage/nombre
d'analystes≥3. C=mêmesentréesB,sortie au premier open où une variation inverse
comparable est connue aprèsH1 ; aucune vente rétroactive,stop dur maintenu.
TP10/SL5fixes du contratconsensus,sans trailing ; H5primaire,H1/H3secondaires.
12signaux/9titres/deuxdates16et19octobre,4LONG/8SHORT,contre1 299variations simples.
Pas de seuil assoupli. Prix actualisés READ ONLY restent limités au20octobre,
SIPsplitseul ; V1préparation conservée,V2validateur adapté à cette base avant résultats.

H1B/C12cas,50 %gagnants,+0,028 %brut/−0,132 %après16bpsillustratifs ; H3septcas
surune date,42,86 %,+0,377/+0,217 %,médiane−0,337 %. TroisLONGpositifs/quatreSHORT
négatifs àH3,aucune conclusion sur ce petit effectif. Contrôles mêmes protections/
entrées toujoursLONGH3+1,180 %,supérieurau résultat signé ; dates et cas appariés.
DeltaC−B0,aucune sortie inverse dans les fenêtres entièrement disponibles.
CMEinverse21octobre identifié,mais openSIP21absent,pas rendement de vente inventé.
H5zérocasB/Cévaluable :septchemins matures incomplets(prix21/22),cinqimmatures
jusqu'au23close. Aucun H10retour lu,aucune performance portefeuille/annuelle.

RéservesUTC/contributeurs/devise/trimestre/OST héritées ; doublons de positions
possibles dans les opportunités brutes,contrôle sans chevauchement séparé.
105tests passent,dont22nouveaux ; revue technique13 448séquences/1 835parcours,
même assistant,pas revue humaine indépendante. Pas de modèle,SQL,batch,API/LLM,
ordre,entraînement ou téléchargement modifié. Reprise sur nouveauGOavecprix/
maturités et observations futures réelles,sans modifier les anciennes entrées.
[Bilan et reprise](consensus_confirmation_sortie_bilan_20261022.md),
[protocole](consensus_confirmation_sortie_protocole_20261022.md).
Canonique : `artifacts/research/us_consensus_confirmation_exit/20261022-v2/`.

## 2026-10-22 — Consensus EODHD actualisé : copie fidèle, réserve UTC, direction courte non validée

**AUDIT TERMINÉ / PAS DE PROMOTION.** Cutoff22octobre20:15:54UTC, table globale
3 528 509lignes/5 743titres ; univers tradable1 790,1 778couverts chaque jour
11–21octobre.22octobreRUNNING au cutoff,57titres partiels non traités comme succès/échec.
Export proche-périodes`0q/0y`57 800lignes :57 800copies/hash/champs cohérents ;
112/112items échantillonnés dans87enveloppes.15intervalles incohérents sur
ORCL(EPS11dates)/EXE(revenus4dates),confirmés15/15dans les réponses archivées.

**Horloge ingestion non qualifiée UTC** : MySQLpar défautSYSTEM/Paris,+2h,
ingestion_at parCURRENT_TIMESTAMP contre observed/available/runUTC ;57 626lignes
terminées semblent ingérées après fin du run. Max conservateur retarde les
reçus ; retirer l'ingestion ne change aucun premier open admissible de ce
périmètre. Aucune correction SQL appliquée ni rétroactivité certifiée.

13 448paires/1 693titres/huitdates ; revenus0q même ancrage,réceptions réelles
avant deux opens,≥3analystes,nombre inchangé primaire. Prix multi-sources parent
réservés avant résultat ; enfantSIPseul immuable,mêmes features/cutoff,prix12–20octobre.
H1primaire937occasions/cinqdates,48,24 %bon sens,−0,171 %brut/−0,331 %après16bps
illustratifs ; H3 621/quatre,43,48 %,−0,423 %brut ; H5 239/deux,38,91 %,−0,950 %.
Sans chevauchement H3 217/deux etH5 27/une,seules contraintes d'échantillon,
pas PnL ni rejet universel. Contrôles mêmes cas toujoursLONG/SHORT etSPY fournis.

EPS/changements conjoints également non confirmés. DOWN7absent des57 800items
natifs,pas imputé0. Diagnostic rolling séparé **post-hoc**,cinqchampsUP30−DOWN30
etEPSactuel−J7/30/60/90 : H1sur sixdates,48,10–49,37 %corrects,moyennes signées
négatives ; H3/H5également non favorables. BasesEPS/contributeurs/devise/période
restent réservés. Aucun H10retour lu,ancienpilote19octobre attend30octobre.
83tests passent,revue technique13 448paires/38 276prixscalaires,même assistant,
pas revue humaine indépendante. Pas de modèle,SQL,batch,fournisseur/LLM,ordre,
entraînement ou téléchargement modifié. Pas de comparaison réalisé/consensus
sur base comptable certifiée inventée.
[Bilan complet et réserves](consensus_fiabilite_bilan_20261022.md),
[protocole](consensus_fiabilite_protocole_20261022.md).
Canonique : `artifacts/research/us_consensus_reliability/20261022-v1/sip-only-v2/`.

## 2026-10-22 — News : sensibilité par titre/ton, aucun sous-univers validé

**AUDIT RÉTROSPECTIF TERMINÉ / PAS DE SOUS-UNIVERS PRODUCTION.** Univers courant
1 790 titres, 1 752 avec news ; publications2025–septembre2026, 365 053 lignes,
688 heures UTC minuit réservées, 364 365 lignes horodatées/185 374 groupes titre/open.
Décision premier open strictement après publication+5min ; rendement restant
open→closeH1/5/10/20, pas prix supposé immédiatement après article. Fenêtres
réservées chronologiquement tous tons avant prix, comparaison SPY et secteur
actuel hors titre (non PIT). 2025 sélection, listes figées pour2026, années déjà explorées.

H5 primaire : 2 936 cellules titre/ton, seulement5 avec effectif minimal,
aucun candidat. H1 : cinq candidats avant correction (ATI/CAH positifs,
CCJ/OXY/UNH négatifs), 227observations2026, alignement excèsSPY53,30 %, moyenne
signée brute+0,084 %, après16bps illustratifs−0,076 % par occasion ; pas rendement
de portefeuille. UNH seul conserve un proxy positif, sans validation multiple.
H10aucun ; H20GIS négatif, joli résultat2026 mais seulement5observations contre10requises.
**Zéro candidat après BH5 % à chacun des quatre horizons.** Pas de seuil abaissé.

Zéro disponibilité historique établie avant entrée par les updated_at archivés,
pas de vintages immuables. Routage des titres d'articles par mots-clés seulement,
pas événements nouveaux/émetteurs qualifiés ni test consensus/autres features.
668lignes terminales>50 % réservées, OST/prix non entièrement certifiés ; pas
suppression opportuniste. 23tests passent ; revue technique distincte11 138cellules,
1 658rendements scalaires, même assistant/pas revue humaine indépendante.
Aucun modèle, entraînement, fournisseur/LLM, ordre, SQL écrit, batch ou téléchargement
modifié. Pas de croisementTOP10/backtest lancé faute de liste qualifiée.
[Protocole](news_sensibilite_par_titre_protocole_20261022.md),
[bilan et candidats non promus](news_sensibilite_par_titre_bilan_20261022.md).
Canonique : `artifacts/research/us_news_symbol_sensitivity/20261022-v1`.

## 2026-10-22 — FMZ P07 : rejet baissier, zéro motif couvert, pas de backtest

**TERMINÉ / INSUFFICIENT_P07_FREQUENCY_NO_BACKTEST / AUCUNE PROMOTION.**

**Décision utilisateur : P07 mise de côté dans sa forme actuelle.** Aucun
signal sur les 112 occasions couvertes ; efficacité économique non mesurée,
pas une stratégie démontrée perdante. Aucun ajustement des seuils ni intégration
en production. Reprise seulement sur un échantillon nettement plus large et
correctement qualifié, avec protocole figé et nouveau GO ; aucune relance automatique.

Phase bornée couverture/fréquence avant tout PnL : nouveau low strict sur10séances,
plus grande amplitude stricte et clôture dans quart supérieur. Puis une clôture5m
>hautJ, open suivant même séance, J1/J2 seulement, invalidation si creuxJ cassé
avant entrée ou gap de l'open sous le creux ; pas annulation avec le futur low
de la bougie d'entrée. Pas de RSI, retest, SHORT ou nouveau trailing.

213campagnes initiales de recherche,112occasions/38titres avec lookback complet (58/54paran),
101inconnues non assimilées à un faux motif. **Zéro motif et zéro signalP07**.
Sixcas cumulent creux+amplitude, mais aucun n'atteint75 % de position de clôture :
ASAN, FUTU, BLMN, CLF, TROX, MU. Aucun seuil abaissé, aucun rendement de ces cas analysé.
Le contrôle cassure sans motif émet43signaux, pas des gains démontrés.
Après espacement OracleJ40,37/36occasions mais zéro signal, contre30signaux/10titres/
6mois requis chaque année. Arrêt conforme au gate ; **aucun backtest économique,
rendement, PnL, taux gagnant ou DD calculé**. Pas preuve d'inefficacité universelle.

**272tests**, dont30P07 ; audit distinct213dossiers/112features et comptes/
inconnus/espacement. Même assistant, pas revue humaine indépendante. Cohorte
CatBoost PATH_H20 survivante/conditionnelle, pas tout le TOP10 ni LightGBM production.
Pas de filtre nouveau par maturité/cheminH20 ; biais hérités et couverture
incomplète restent.2024non simulée, années déjà explorées, PIT/identités/actions
non entièrement qualifiés. Aucun SQL, fournisseur, LLM, entraînement, ordre ou
changement de production ; téléchargements non touchés. Aucun élargissement ou réentraînement lancé.
[Protocole](oracle_rejection_p07_20261022.md),
[bilan détaillé](oracle_rejection_p07_bilan_20261022.md).
Canonique : `artifacts/research/us_oracle_rejection_p07/20261022-v1`.
Sept hypothèses FMZ traitées : cinq non confirmées, P04 effectif insuffisant, P07 arrêt fréquence,
pas sept backtests ni preuve d'inefficacité universelle. Catalogue des non-testées clôturé.

## 2026-10-22 — FMZ P04 : Dual Thrust J1, échantillon insuffisant

**TERMINÉ / INSUFFICIENT_P04_SAMPLE / AUCUNE PROMOTION.** N4séances raw
complètes jusqu'à OracleJ, `R=max(maxH-minC,maxC-minL)`, seuils à J1open±0,5R
fixes. Première clôture5m hors bande : UP→LONG au prochain open même séance,
DOWN→abstention définitive, pas inversion/réessai. TIME_LONG achète toujoursLONG
au même premier hit UP ou DOWN ; autres contrôles Winner20séances, WinnerJ1deux
clôtures, HIGH_June clôture. SL7/TR15/sansTP,20séances entrée incluse puis open21,
demi-cible,sansadd,4 000USD annuels,1x,frais8/25bps,natifs/B4DD15 inchangés.

213campagnes initiales,108/37titres communs ;101lookbacks manquants,1chemin
incomplet,3maturités réservés identiquement. P04 n'émet que **4/4signaux**, tous
exécutés en2025/2026au30septembre. À8bps : P04 **−9,70/+20,60 %**, DD **11,68/6,12 %**,
capital final **3 612,04/4 823,93USD**,0/4puis3/1gagnants/perdants. À25bps P04
**−10,00/+20,21 %**. Winner commun **+1,01/−9,00 %**, J1_WINNER **−17,04/+10,67 %**,
HIGH_J **−16,17/+18,86 %**, TIME_LONG **−11,92/+8,70 %**. Ancienne ancre séparée
reproduite à l'octet près ; ne pas confondre changement de cohorte et règle.

TTMI560,10USD contribue **68 % du gain net2026** ; très faible capital moyen
engagé77,26/362,26USD. Après espacement de toutes les occasions OracleJ40,
seuls3/4signaux sur3/4titres, contre30/10requis par an. Surplus unitaire vsWinner
**−1,19/−0,38point**, ICmensuels sans borne basse positive ; aucune validation
du beau rendement2026, mais pas preuve d'inefficacité universelle. Aucun seuil
réajusté. Pas de SHORT économique qualifié, pas de prolongation de l'horizon.

**242tests**, dont29P04 ; précontrôle213sélections avant PnL,24audits cash/
sorties/B4, quatre ancres exactes,108bandes,206signaux et412rendements revérifiés.
Même assistant, pas revue humaine indépendante. Cohorte CatBoost PATH_H20 de
recherche conditionnelle aux signaux/chemins/survivants, pas tout le TOP10 ni
LightGBM production.2024 non simulée, années déjà explorées, PIT/identités/actions/
quotes/latence non entièrement qualifiés, pas parité live complète. Aucun SQL,
fournisseur, LLM, entraînement, ordre ou production modifié ; téléchargements non touchés.
[Protocole](oracle_dual_thrust_p04_20261022.md),
[bilan détaillé](oracle_dual_thrust_p04_bilan_20261022.md).
Canonique : `artifacts/research/us_oracle_dual_thrust_p04/20261022-v1`.
P04 quitte les non-testées, reste non concluante ; seuleP07reste non lancée.

## 2026-10-22 — FMZ P03 : premier retest confirmé, pas de confirmation

**TERMINÉ / NO_GO_P03_NOT_CONFIRMED / AUCUNE PROMOTION.** Premier Winner
seulement, niveau précédent figé. Tolérance1×dernierATR20Wilder5m de la séance
précédente raw complète ; premier retest puis deux clôtures strictement après,
open contigu suivant. Low sous borne basse invalide avant reprise ; fenêtre
12bougies/une heure, même séance. Témoin attente6bougies/30minutes préfixées,
pas délai choisi depuis le futur retest. SL7/TR15/H20open21,sansTP,demi-cible,
sansadd,4 000USD annuels,1x,frais8/25bps,composants natifs/B4DD15 inchangés.

213campagnes initiales de recherche CatBoost PATH_H20 ;204/70titres communs,
5réserves de chemin et4de maturité. Ancre P01/200campagnes séparée et exacte,
car la couverture commune nouvelle diffère. À8bps2025/2026au30septembre :
Winner commun **+24,61/+1,94 %**, attente **+0,68/+6,76 %**, P03 **+5,72/−10,42 %**.
DDP03 **22,50/19,48 %**,51/37trades fermés,31,37/32,43 % gagnants, capital final
**4 228,65/3 583,16USD**. À25bps P03 **+5,52/−11,48 %**.102signaux sur204occasions,
délai médian15minutes, prix médian **+0,16 %** vsWinner : pas assurance d'acheter
moins cher. Minimums atteints :39/30signaux non chevauchants sur30/23titres.
Surplus unitaire P03−Winner **−2,77/−3,64points**, P03−attente **−0,51/−2,14point**,
ICmensuels recouvrent zéro. Aucune confirmation transversale, pas de seuil ajusté.

**213tests**, dont29P03 ; précontrôle213sélections/ATR avant PnL, quatre ancres
exactes, seize audits cash/sorties/B4,423signaux et846rendements unitaires revérifiés.
Même assistant, pas revue humaine indépendante. Cohorte conditionnelle aux signaux,
chemins futurs/survivants ; pas tout le TOP10 ni LightGBM production.2024 non simulée,
années déjà explorées, PIT/identités/actions/quotes/latence non entièrement qualifiés,
pas parité live complète. Aucun SQL, fournisseur, LLM, entraînement, ordre ou
production modifié ; téléchargements non touchés.
[Protocole](oracle_retest_p03_20261022.md), [bilan détaillé](oracle_retest_p03_bilan_20261022.md).
Canonique : `artifacts/research/us_oracle_retest_p03/20261022-v1`.
P03 quitte les pistes à tenter ; seules P04/P07 restent non lancées.

## 2026-10-22 — FMZ P05 : canal des dix creux, pas de confirmation

**TERMINÉ / NO_GO_P05_NOT_CONFIRMED / AUCUNE PROMOTION.** Même entrée Winner,
SL7 % immédiat, vingt séances depuis entrée puis open21. Remplacer seulement
TR15 par le minimum des dix dernières séances complètes, remontée monotone
après clôture et active à l'open suivant ; pas de TP, partiel, add ou filtre.
Mêmes4 000USD annuels,1x,demi-cible,composants natifs/B4DD15,frais8/25bps.

Sur200campagnes initiales,109/36titres ont l'historique nécessaire ;91 réservées
identiquement dans les deux bras, sans interpolation de prix ajustés. Ancre
complète conservée et reproduite, mais comparaison pertinente au **Winner commun**.
À8bps en2025/2026au30septembre : commun **+2,08/−8,60 %**, P05 **−10,54/−10,18 %**,
DDP05 **18,98/20,64 %** contre15,42/18,96 %. Capital finalP05 **3 578,33/3 592,94USD**,
45/33trades fermés,22,22/18,18 % gagnants. À25bps P05 **−12,90/−11,01 %**.
Unitaire non chevauchant37/33occasions : surplus **−1,61/+0,82point**, intervalles
mensuels recouvrant zéro. Minimums atteints, confirmation transversale échouée.

**184tests**, dont24P05 ; quatre ancres exactes, douze replays contrôlés
cash/sorties/B4,5 668canaux,436rendements unitaires et1 245mises à jour revérifiés.
V1 conservée non validée : arrondi vectoriel du vérificateur divergent d'un cent ;
v2 corrige l'audit scalaire, sans changer la stratégie.68fichiers d'exécution
v1/v2 identiques à l'octet près. Même assistant, pas revue humaine indépendante.
Population CatBoost PATH_H20 recherche conditionnelle aux chemins/historiques
complets/survivants ; pas tout le TOP10 ni LightGBM production.2024 non simulée,
années déjà explorées, couverture d'opérations sur titres incomplète, pas parité
live complète. Aucun entraînement, SQL, fournisseur, LLM, ordre ou production modifié.
[Protocole](oracle_low_channel_p05_20261022.md),
[bilan détaillé](oracle_low_channel_p05_bilan_20261022.md).
Canonique : `artifacts/research/us_oracle_low_channel_p05/20261022-v2`.
P05 quitte les pistes à tenter ; seules P03/P04/P07 restent non lancées.

## 2026-10-22 — FMZ P06 : protection de50 % du gain après+10 %, pas transversal

**TERMINÉ / NO_GO_P06_NOT_CONFIRMED / AUCUNE PROMOTION.** Après mise à jour du
registre P02, protocole figé P06 seule : mêmes entrées Winner deux clôtures5m,
SL7 %,20séances depuis entrée puis open21. Remplacer TR15 par le stop
`E+0,50*(P-E)` après sommet observé+10 %, arrondi au cent, sans vente partielle,
TP, renforcement ou reset d'échéance. Stop nouveau seulement après bougie close,
gap adverse au prix exécutable. Mêmes4 000USD annuels,1x,demi-cible,B4DD15,
frais8/25bps. Population200campagnes/69titres conditionnelle aux chemins futurs
complets/survivants, Oracle CatBoost PATH H20 recherche ; pas le TOP10 quotidien
complet/LightGBM production, pas de2024 simulée,2025/2026déjà explorées.

À8bps, Winner **+20,09/+1,94 %**, P06 **+7,25/+13,97 %** en2025/2026au30septembre.
DDP06 **19,30/18,93 %**, gagnants **40/56 %**,95/75trades fermés, capital final
**4 290,19/4 558,87USD**. À25bps P06 **−1,28/+9,33 %**. Surplus unitaire non
chevauchant P06−Winner **−2,03/−2,72points**, intervalles mensuels sans confirmation
positive. Effectifs suffisants, critères transversaux échouent ; pas de seuil ajusté.

**160tests**, dont19P06 ; quatre témoins reproduits exactement, huit replays
audités cash/sorties/B4,800rendements unitaires et160événements d'activation
revérifiés par arithmétique distincte. Même assistant, pas revue humaine indépendante.
Aucune modification de production/SQL/fournisseur/LLM, aucun entraînement ou ordre.
[Protocole](oracle_gain_lock_p06_20261022.md),
[bilan détaillé](oracle_gain_lock_p06_bilan_20261022.md).
Canonique : `artifacts/research/us_oracle_gain_lock_p06/20261022-v1`.
P06 quitte les pistes à tester ; quatre autres pistes FMZ restent non lancées.

## 2026-10-22 — FMZ P02 : confirmation Winner + vente50 %@+10 %, pas transversal

**TERMINÉ / NO_GO_P02_NOT_CONFIRMED / AUCUNE PROMOTION.** Entrée Winner existante
confirmée dans `config.yaml` : deux clôtures5m au-dessus du haut brut de la veille
après franchissement, open suivant ; pas simple attente5min ni deux bougies vertes.
Même entrée dans les deux bras, pas deP01. Variante : céder une fois la moitié
entière à+10 %, solde SL7/TR15,20séances depuis entrée puis open21, sans BE/add.
Mêmes4 000USD annuels,1x,demi-cible,composants natifs/B4DD15,frais8puis25bps.

Périmètre200campagnes/69titres CatBoost PATH H20 recherche, conditionnel aux
chemins/survivants ; pas le TOP10 quotidien complet ni LightGBM production.
2025/2026 déjà étudiées,2024 non simulée. À8bps, Winner **+20,09/+1,94 %**,
P02 **−7,18/+28,07 %** ; DDP02 **21,03/20,05 %**, gagnants **38,89/53,52 %**
contre33,33/36,07 %. Capital final P02 **3 712,97/5 122,95USD**,90/71campagnes
fermées ; les34/33ventes partielles ne sont pas des trades gagnants indépendants.
À25bps P02 **−7,54/+26,68 %**. B4/cash changent admissions/exposition ; sur
mêmes entrées unitaires non chevauchantes, surplus P02 **−1,46/−0,93point**.
Taux gagnant plus élevé ≠ avantage transversal : critères préfixés échouent.

**141tests** dont21P02 ; quatre témoins reproduits exactement, huit portefeuilles
audités cash/quantités/sorties/B4,800rendements unitaires vérifiés séparément.
Frais d'entrée répartis au prorata, solde/stop/peak/échéance conservés, résultat
de campagne compté une fois dans les pertes consécutives, pas de cash rétroactif.
Aucun accès SQL/fournisseur/LLM, entraînement, ordre ou changement de production.
[Protocole](oracle_partial_p02_20261022.md),
[bilan détaillé](oracle_partial_p02_bilan_20261022.md).
Canonique : `artifacts/research/us_oracle_partial_p02/20261022-v1`.
Cinq pistes FMZ non lancées restent dans le suivi ; P02 quitte la liste à tester.

## 2026-10-22 — FMZ P01 : compression puis cassure, pas de confirmation transversale

**TERMINÉ / NO_GO_P01_NOT_CONFIRMED / AUCUNE PROMOTION.** Règle figée avant
résultats : BB20/2, KC EMA20/ATR20×1,5, trois barres de compression, libération
depuis au plus six barres, puis deux clôtures de cassure du haut de la veille.
Trois bras LONG : Winner, attente/warmup seule, P01. Mêmes SL7/TR15/sansTP,
vingt séances depuis entrée puis open21, demi-cible,4 000USD annuels,1x,
composants natifs et B4DD15 ; frais8puis25bps parjambe. Pas parité live complète.

200/213campagnes,69titres communs ;8réserves de chemins et5de maturité,
sans remplacement. Cohorte CatBoost PATH H20 de recherche conditionnelle aux
chemins futurs complets/survivants, pas tout le TOP10 ni LightGBM de production.
2024 non simulée. À8bps, rendements2025/2026 : Winner **+20,09/+1,94 %**,
warmup **+21,78/−15,84 %**, P01 **+38,82/−12,22 %** ; DDP01 **16,58/18,76 %**.
P01 :48/39trades fermés,33,33/28,21 % gagnants ; capital final5 552,64/3 511,24USD.
À25bps P01 **+35,25/−12,84 %**. Amélioration face au warmup, mais dégradation
face au Winner usuel en2026. Le surplus unitaire non chevauchant P01−warmup
vaut−0,81/+0,44point : intervalles mensuels recouvrant zéro et semestre2026
juillet–septembre négatif. Minimums d'effectifs passent, confirmation échoue.

**120tests**,504signaux et1 008rendements unitaires revérifiés par arithmétique
séparée ; douze portefeuilles avec reconstruction cash/sorties/B4. V1 conservée
non validée après écart d'un cent GLW (`1-0,07` vs `0,93`) ; v2 corrige seulement
l'expression d'arrondi de l'adaptateur et rejoue tout, sans retoucher les seuils.
Aucun entraînement, fournisseur, SQL, ordre, modèle/batch/config production changé.
[Protocole](oracle_compression_p01_20261022.md),
[bilan et résultats détaillés](oracle_compression_p01_bilan_20261022.md).
Canonique : `artifacts/research/us_oracle_compression_p01/20261022-v2`.
Les six autres pistes FMZ restent non lancées ; P01 quitte la liste à tester.

## 2026-10-21 — FMZ : revue documentaire de 1 000 stratégies, pas nouveau backtest

**CRIBLAGE TERMINÉ / 24 LECTURES DE CODE CIBLÉES / AUCUNE PROMOTION.**
Plage GitHub inclusive premier1-2-3→The-Bollinger-Band, commit
`7853bb2bf262c4567ac238d3552d97f0e50cb801` :1 000 contenus intégraux/empreintes
Git vérifiés, zéro échec ; pas revue manuelle ligne à ligne des 1 000 codes.
Inventaire individuel, archives locales et annotations des24sources conservés.
Deux hypothèses proposées sans lancement :compression→expansion avant cassure,
et prise de bénéfice partielle avec stop dur/trailing du solde. Pas preuve de
direction ou de rentabilité. EMA/RSI/MACD/ATR/VWAP recouvrent largement nos
features ; E20-C/retour à la moyenne/tendance abandonnée restent négatifs,
pas relancés sous un autre nom. Écarts code/titre relevés :Donchian filtres
inutilisés/lookahead à qualifier ; dernier Bollinger moyenne à la baisse ;
script pyramiding annonçant unSL sans ordre stop ; «IA» sans modèle appris.
16marqueurslookahead_on/97multi-timeframes/878crypto :alertes textuelles,
pas autant de bugs prouvés. Huit tests ciblés ; aucun code distant exécuté,
modèle entraîné, backtest, LLM, API marché, SQL écrit, ordre ou config changé.
Téléchargements Alpaca non modifiés. Suite proposée uniquement aprèsGO et
couverture/ScoresOracleOOS qualifiés. Dossier
`artifacts/research/fmz_strategy_review/20261021-v1`.
[Pistes, limites, sources et inventaire](fmz_strategies_revue_20261021.md).

**Suite au 22 octobre : lecture du périmètre de 1 000 documents terminée.**
Lecture séquentielle texte utile+code jusqu'au 1 000 inclus, distincte du
premier criblage automatique et des 24 lectures ciblées. À la demande de
l'utilisateur, le [fichier des seules pistes à tenter](fmz_pistes_a_tester.md)
exclut les doublons/rejets. P01compression puis cassure, P02sortiepartielle,
P03premierretestconfirmé d'un niveau déjàcassé (adaptation proposée, pas
comportement certifié du script source). P04 ajoutée après lecture des lots
101–300 : Dual Thrust, seuils autour de l'ouverture calculés avec les seules
séances antérieures, distincts de la cassure du haut/bas de J déjà rejetée.
Pas reprise des inversions sans stop du bot crypto ni preuve de rentabilité.
Deux hypothèses de sortie ajoutées après lecture 301–500 : **P05 canal des
creux antérieurs avec stop dur et ratchet**, distinct du stop en pourcentage
ou ATR ; **P06 protection de 50 % du gain atteint après activation illustrative
à +10 %**, distincte de la prise partielle et du simple retard du trailing E15.
Paramètres illustratifs, aucun optimum ni rendement établi ; protocoles,
chronologie, coûts, gaps et réserves d'implémentation dans le fichier des pistes.
Lecture 501–900 : une hypothèse supplémentaire, **P07 balayage d'un creux récent,
grande fourchette, clôture dans le quart supérieur, puis reprise confirmée**,
inspirée du document 797. Pas simple changement de seuil RSI : son code n'utilise
aucun RSI. Comparaison isolée au même déclencheur sans filtre ; attente,
annulation, frais et occasions manquées à qualifier. Sept pistes au total,
aucun rendement démontré. Les variantes redondantes n'encombrent pas le suivi.
Le document 708 est le README/index du dépôt : structure et texte examinés,
pas lecture des 5 810 pages qu'il référence. Plusieurs exemples techniques
font également partie du décompte ; pas 1 000 stratégies distinctes validées.
Tranche 901–1000 : aucune nouvelle hypothèse suffisamment distincte des sept
retenues et des tests antérieurs. Fin au document 1 000
`The-Bollinger-Band-Automated-Trading-Strategy.md`.
Périmètre demandé clôturé ; les 5 807 Markdown du dépôt ne sont pas tous lus.
Paquets tronqués relus en lots réduits ; grands fichiers lus en plusieurs
parties, notamment 356/388/456/499/618/641/644/861. Images et liens secondaires
non certifiés. Sources archivées conservées ; prose promotionnelle répétitive,
tables d'arguments dupliquées et commentaires // isolés parfois omis de
l'affichage compact, instructions exécutables examinées sans les exécuter.
Aucun nouveau backtest, entraînement, appel LLM ou écriture SQL.
Checkpoint technique séparé :
`artifacts/research/fmz_strategy_review/20261021-v1/reading_progress.json`.

## 2026-10-21 — Winner intraday : facteurs de choix des protections non confirmés

**TERMINÉ / PAS D'ENTRAÎNEMENT / NO_GO_CONTEXT_NOT_CONFIRMED.** Six profils figés,
référence SL7/TR15/H20/sansTP et voisins SL5/TR10/TR20/H15/TP10. Contrat actuel :
trois bougies même séance pour la cassure, vingt séances depuis l'entrée puis
open21 ; pas ancien OracleJ+H, pas renforcement. 213 campagnes LONG CatBoost
PATH_H20 TOP10 recherche héritées, pas tout TOP10 ni champion production.
Snapshot SQL READ ONLY523941barres/72titres ; aucune API fournisseur/LLM/SQLécrit/
configuration/ordre. 204 fenêtres communes qualifiées, cinq lacunes et quatre
immatures au30septembre réservées pour tous les profils. 169 observations après
espacement par symbole :95/74 ; seulement84labels2025 disponibles avant2026.
Prix connus veille uniquement :régime SPY,ATR%,momentum relatif,vol20/60,délai.
Rendements unitaires moyens référence+4,60/+3,11% ; H15+3,70/+3,91%, PAS rendements
annuels de portefeuille. Surplus parfait rétrospectif+3,46/+5,95points ;52,63/
44,59%perdent avec tous profils. Choix par état figé sur2025 :2026régime−0,35point,
momentumrelatif−0,48,volatilité−0,58 contre constant choisi2025 ;ATR/délai choisissent
toujours référence. Frais25même signe, intervalles mensuels traversentzéro,
états rares, H22026seulement11observations. Aucun facteur ne passe la confirmation.
Macro437lignes/secteurs72courants archivés NONPIT, pas prédicteurs primaires ;
pas verdict sur toutes interactions ni modèle multivarié non entraîné.
84tests ciblés passent ; reconstruction scalaire2448chemins et204entrées,
erreurmax5,69e−14point, choix/purge/espacement vérifiés. Mêmeassistant,pas revue
humaine indépendante. Biais hérités de couverture future/survivants/prix retraités,
années déjà vues, pas sizing/cash/risque/levier/PnL portefeuille ni paritélive.
Dossier `artifacts/research/us_winner_context_headroom/20261021-v1`.
[Protocole, profils, résultats et limites](winner_protections_contexte_20261021.md).

## 2026-10-21 — LLM factuel : dossier SEC borné, sans appel fournisseur

**PRÉPARATION/REVUE TERMINÉES, PAS DE BENCHMARK LLM OU TEST ÉCONOMIQUE.**
24 dépôts de la cohorte Q1 2024 TOP10 CatBoost de recherche repris sans sélection
par rendement futur : 12 résultats, deux préliminaires dont Chemours avec réserves,
cinq déclarations de capital, deux avis calendaires, un PDF non extrait et deux
annexes manquantes. 21 dépôts lisibles, 30 citations thématiques exactes, 32 reçus
vérifiés. Bilibili : un avis de réunion pour la même période ne suffit pas à
déclarer le vrai communiqué répétitif ; correction interprétative séparée,
anciens artefacts scellés inchangés. Chemours : retard/examen interne ET chiffres
annuels préliminaires, pas un communiqué trimestriel final ordinaire.
Prompt factuel séparé, citations/offsets, unités/périodes/bases inconnues à null,
abstention, aucune recommandation LONG/SHORT. Nouveauté non établie sans paire
comparable antérieure. Requêtes séparées des annotations et sans prix/outcomes.
19 requêtes tronquées ; images/PDF/annexes/passages omis inconnus, pas preuve
d'absence. Cinq anciens tableaux/vingt cellules re-rattachés aux sources,
pas nouvelle vérité terrain indépendante ni mesure d'exactitude LLM.
24 tests ciblés passent dont 16 nouveaux ; 53 empreintes de sorties et les 24 paquets vérifiés.
Première publication mondiale/réception historique locale/identité non certifiées :
aucun événement économique admis dans ce dossier, pas un taux de réussite nul.
Comparaison réaction seule contre faits+réaction non lancée. Aucun appel payant,
SQL écrit, entraînement, ordre ou réglage de production. Même assistant,
pas seconde revue humaine indépendante. Dossier
`artifacts/research/us_llm_factual_readiness/20261021-v1`.
[Revue, contrat, exemples et limites](llm_faits_nouveaux_20261021.md).

## 2026-10-21 — Transitions de régime : diagnostic causal / pas de veto validé

**TERMINÉ /24COMPTES EXISTANTS / AUCUN NOUVEAU BACKTEST OU FILTRE.** Primaire
SL7/TR15/H20/sansTP/1x/B4DD15, cinqvoisinsensensibilité. RégimeprixSPYSMA50/200
deveille seulement, pasmacrorégimeVIX/MOVE. Warmupavant2025,reproduction437/437
contextes ; phasecausaleD0–D4depuisdernierchangement contrestable, pasgrillefenêtres.
13changements2025dont3retourssous5séances ;21en2026dont13retours, outcomesrétro.
RéférenceLONGPnLrécent/stable2025+171,16/+902,11USD ;2026−344,72/+1022,49USD.
MassepertesLONG22,33/34,84%pour22,80/35,29%desséances :pasconcentrationcalendaire
disproportionnée. LONG2026récent−435,37USDlotsdétenus,+90,65USDlotsachetéslejour ;
cohortesd'entréerécentes22,73%gagnants22tradeset−760,18USDsurviecomplète,contre
39,22%/51/+1437,95USDstables. NeconfondrepasPnLdujour etPnLdelaviedutrade.
ContrasteBULLrécent2025positif/2026négatif, CORRECTIONeffetinverse ;4/6profilsLONG
2026récentnégatifmaisSL5/TR10inverse. SHORT2025récentpresqueneutre/2026défavorable.
Unseuldes5tripsB4référencetombedansD0–D4 ;B4répondauDD,pasàuneobligationde
couperaupremierchangement. ReprisesLONG65séances2025/31en2026,censuresséparées.
Auditindépendantcash+inventaire5244compte-jours,erreurmax1,71e-12USD,14testspassent ;
mêmeassistant,pasrevuehumaineindépendante. FenêtresPREetretoursrapidesrétrospectifs,
pasfeaturesniPITinventé. Réservescohorte213/72,futurecoverage/survivants/annéesdéjàvues/
ancienhorizon/absenceparitélive. Aucunmodèle/API/LLM/SQLécrit/ordre/config changé.
Dossier `artifacts/research/us_oracle_regime_transitions/20261021-v1`.
[Protocole, résultats, positions anciennes/nouvelles et B4](oracle_transitions_regime_20261021.md).

## 2026-10-21 — Robustesse de la grille DD15 : voisinages et86contrefactuels

**TERMINÉ V2 /86REJEUX AUDITÉS / LONG CONDITIONNEL, PAS DE PROMOTION / SHORTNONRETENU.**
Tous144profils/sens relus, graphe une dimension/un cran :LONG14positifs deuxannées,
un plateau descriptif centre+75%voisinspositifs (référenceSL7/TR15/H20/sansTP).
RéférenceLONG4/5voisinspositifs, mais ampleurs instables etTP10négatif2025.
Critères déclarés avant nouveauxcalculs, annéesdéjàvues, pasvalidationexante.
Même213campagnes/72titresCatBoostPATH_H20recherche,1x/4kannuels/B4DD15,
ancienhorizonOracleJ+H, pasnouveauruntime.86rejeux bornés :4témoins,24frais25bps,
24retards5m,4stressconjoints,16suppressionsdesprincipauxcontributeurs,14trimestres
sansnouvellesentrées. Cash/sizing/admissions/B4/coûts réellement recalculés.
V1 interrompue sur comparaison datesmémoire/JSON ; conservéeavecsource/note.
V2 compareexportsdes2côtés, tous86recalculés, pasfusion. Quatretémoins exacts
transactions/marques5m/positions ; auditscash/exits/B4/coûts86/86passent,
6907lotsvérifiés séparément, erreurmaxcoûts1,34e-11USD,105tests réussis.
RéférenceLONG2025/26+26,83/+16,94% ; frais25+19,57/+4,62%, délai5m+37,51/+4,91%,
conjoint+33,58/+4,09%.3/6profilsLONGrestentpositifsauxdeuxstressindividuels,
marges parfois<1%.SansMP/PLTR/SNDXensemble2025−12,33% ; sansMU2026+0,47%,
sansMU/DOCN/QDELensemble+5,64% (interactions, pasadditivité).SansentréesT22026
−0,38%, mais2025+43,16%, pasvétosaisonnierprédictif. SHORT43/43rejeuxnégatifs.
Conclusion :LONGpasuniquepicisolémaisconcentration/cheminfragiles, pasvalidation
largeouchoixnouveauchampion. Risquesgaps/DD etbiaisfuturs/survivants/PITmaintenus.
PasLLM/API/SQLécrit/entraînement/modèle/univers/configproduction/ordre changé.
Dossierfaisantfoi `artifacts/research/us_oracle_grid_robustness/20261021-v2`.
[Protocole, tous les résultats et limites](oracle_robustesse_grille_20261021.md).

## 2026-10-21 — Construction portefeuille : contrôle de corrélation aux détenus

**TERMINÉ / 12COMPTES AUDITÉS / PAS D'AMÉLIORATION DÉMONTRÉE / AUCUNE PROMOTION.**
Point1Wayland, distinct de la tendance abandonnée. Un seuil figé issu du profil
Pearson canonique :0,90,40rendements précédant la séance,25observations communes.
Contrôle natif paire par paire contre positions détenues, LONG/SHORT séparés,
prix split-adjusted sans ffill ; insuffisance distinguée de corrélation élevée.
Mêmes213campagnes/72titres, CatBoostPATH_H20recherche,1x/4kannuels,B4DD15,
SL7/TR15/sansTP/OracleJ20/coûts figés. Témoin, filtre et taille réduite fixée
avantcalcul ; cette dernière n'est pas un témoin parfaitement exposition-apparié.
Quatre témoins reproduits exactement ;12audits cash/exits/risque passent,
112tests réussis. Audit séparé1266entrées/1053paires et heldstates chronologiques,
erreurcorr≤4,45e-16/coûts≤5,46e-12USD, mêmeassistant pas revuehumaineindépendante.
Unseulrefus :STX/WDC18février2026,rho0,910321 ; zéro refusdata. STXauraitperdu
61,56USD mais sa suppression modifie ensuite B4/capital/tailles/sorties.
LONG2025+26,83%inchangé ; LONG2026+16,94→+0,07%,DD20,32→21,88% ; SHORT2025/26
−24,72/−25,61%inchangés. Contrôle taille réduite LONG+6,73/+30,56%, DD16,96/15,34%,
pas preuve de supériorité stable. Filtre presque inactif ; moyenne corrélation
détenus2026LONG0,3267→0,3361, pas réductionglobale démontrée. Forte dépendance
de chemin, ni nouveau seuil ni activation ; facteurs/bêta/secteurs non testés.
Réserves couverturefuture/survivants/dailyretraité/annéesdéjàvues/paritéhéritées.
Aucun API/SQLécrit/entraînement/ordre ou réglageproduction changé.
Dossier `artifacts/research/us_oracle_portfolio_correlation/20261021-v1`.
[Protocole, résultats, contrôle taille et attribution STX/B4](oracle_diversification_correlation_20261021.md).

## 2026-10-21 — Oracle TOP10 : filtre de tendance persistante, LONG / SHORT

**ABANDONNÉE — décision utilisateur du 21 octobre 2026 / 8 COMPTES AUDITÉS / AUCUNE ACTIVATION.**
La règle testée n'apporte pas d'amélioration directionnelle stable : forte
réduction des occasions et des gains LONG, SHORT toujours perdant. La baisse
du drawdown accompagne une moindre exposition, sans avantage propre démontré.
Aucun nouvel essai ou ajustement de seuil prévu sur cette piste ; résultats
et artefacts conservés pour traçabilité. Cette décision concerne la règle
testée, pas toutes les méthodes de suivi de tendance.

Une règle d'entrée figée :
pour chacune des trois séances précédentes, LONG close>EMA20>EMA50, pente EMA20
sur cinq séances positive, ADX14≥20 ; SHORT miroir avec même ADX. Aucun prix
du jour d'entrée, pas de retry après refus, pas de sortie de tendance ajoutée.
Même cohorte conditionnelle213campagnes/72titres, CatBoost PATH_H20 recherche,
SL7/TR15/H20depuisOracle/sansTP, demi-position,1x,4kannuels,B4DD15/coûts figés.
Quatre témoins recalculés : reproduction exacte des transactions/positions et
métriques scellées. Huit audits cash/exits/risque passent ; second calcul
scalaire des426signaux et coûts passe,107tests réussis. Anciennes copies du
code vérifiées ; quatre évolutions dormantes depuis raccordement runtime
explicitement consignées, pas de contournement silencieux de provenance.
LONG rendement2025/2026sans→avec :+26,83→+1,29% /+16,94→+13,11%, DD22,36→14,08%
/20,32→13,93%. SHORT−24,72→−15,07% /−25,61→−2,23%, DD37,05→21,61% /27,63→5,97%.
TradesLONG100→7/73→18 ; SHORT94→28/61→6. Exposition nettement réduite,
pas d'amélioration stable du taux gagnant, SHORT encore négatif avant coûts.
Pas de témoin exposition-appariée ni holdout neuf : baisse du risque ne prouve
pas un alpha directionnel. Pas tout TOP10 historique/paritélive complète.
Aucun entraînement/API/SQLécrit/ordre ou paramètre de production changé.
Dossier `artifacts/research/us_oracle_persistent_trend/20261021-v1`.
[Règle, résultats détaillés, attribution et limites](oracle_tendance_persistante_20261021.md).

## 2026-10-21 — Attribution des pertes SHORT, sans nouveau backtest

Quatre grilles scellées ×2/×1/×1+B4DD20/×1+B4DD15 relues : aucun des
144profilsSHORT positif dans chaque année2025/2026au30septembre. Attribution
indépendante des288comptesSHORTDD15 : identités prix/frais/emprunt/MTM passent,
erreur<9e-12USD, pas erreur de signe détectée. Référence SL7/TR15/H20/sansTP
DD15 :−24,72/−25,61%, gagnants27,66/19,67%, rapportgain/perte1,66/1,70, seuil
d'équilibre descriptif37,59/37,04%. PnLprix avantcoûts−903,42/−970,01USD,
coûtsemprunt simulés3,56/1,66USD : frais nonexplicationprincipale. Seulement
3/144profils2025 marginalementpositifs avantcoûts (meilleur+16,80USD),0/144en2026.
GapsAPP/MP2025−258,91/−227,45USD corroborés temporellement par publications
émetteurs ; calendrierAPP annoncé avantentrée, MPnouvelleannoncelejourdugap,
pas preuveanticipationpossible. Pertes subsistent horsdeuxpirestrades et en
régimeSPYSLIDE ; faussesconfirmations et restitutionsdegains, aucunveto
prédictifnouveaudémontré. Oracleparcourscibleamplitude non signée, pas LONG/SHORT.
Cohorte213campagnes/72titres, couverturefutureconditionnelle ; anciencontrat
d'échéance, pas testdunouveauwatcher. Trois testsunitaires passent. Sources et
tables/modèles/paramètres/ordres inchangés. Rapportv2 corrige explicitement la
censureterminaledes11signauxSHORT2025 enfin d'année, V1conservée.
[Analyse et limites](pourquoi_short_perdant_20261021.md).

## 2026-10-21 — Campagnes gagnantes : raccordement risque watcher / replay intraday

**IMPLÉMENTATION ET TESTS HORS LIGNE ; AUCUN NOUVEAU RÉSULTAT ÉCONOMIQUE.**
Étape12 admet une cible LONG approuvée dans un plan durable, pas un achat
immédiat. Budget/quantité approuvés ne sont plus multipliés par le levier ou
l'overlay d'exposition pour ces campagnes. Watcher : signal cinq minutes puis
revalidation NativeWinnerRisk / RiskCheckerImpl / ConstraintChecker, contexte
réel frais compte/mode, SIP, daily, régime, corrélation/concentration, réserves
et capital. État B4 durable par compte/mode, pas reset du pic à chaque boucle
ni cinq-minutes comptées comme journées favorables. Outbox avant POST, reprise
sans doublon, fills partiels/protections/échéance et réarmement après rejet
confirmé de sortie testés. H20 depuis première entrée réelle, open séance21.
BacktestEngine route explicitement le mécanisme vers le même coordinateur,
cash partagé/règlement/frais/financement/plafond levier natif. CLI READ ONLY
`backtesting.winner_campaign_replay` : scores Oracle parcours déjà calculés,
lineage/hashes validés avant classement ; aucune sélection par labels futurs.
Prix raw SIP réguliers5m seulement, métadonnées actuelles nonPIT déclarées,
frais/fills hypothétiques OHLC, pas tape macro complète ni paritélivecertifiée.
Manque candidat => INCOMPLETE_COVERAGE ; manque détenu => FAILED. Dividendes
cash qualifiés traités ; split/autre lifecycle détenu non qualifié => refus.
Rapports annuels, DD5m, gagnants/perdants, durées et capital moyen engagés.
**322 tests réussis**, rapport `artifacts/tmp/winner-delivery-final-20261021-v3.xml`.
YAML `winner_pyramiding.enabled=false` conservé. Aucune nouvelle collecte,
écriture SQL de production, entraînement, LLM ou ordre. Qualification PAPER
broker/SIP réelle et disponibilité PC à l'open restent des prérequis distincts.
[Guide, commandes et périmètre exact](../execution/renforcement_gagnant.md).

## 2026-10-21 — Grille B4 15 % contre 20 % : comparaison appariée lancée

**198 TESTS PASS / QUATRE PILOTES PASS / GRILLE576 EN COURS.** Après modification
utilisateur du preset `capital_2001_5000`, seuil effectif confirmé15% ; seul
champ de contrôle différent du témoin20%, autres règles B4/liquidations
inchangées et vérifiées. Nouveau runner dédié réutilisant le ledger/les audits
et toutes les données/régimes figés du20% byte-identiques, sans modifier les
sources ou résultats précédents. Même144politiquesLONG+144SHORT parannée,
4k indépendants2025/2026au30septembre, plafond×1, frais/sizing/SL/trailing/H/TP,
213campagnes/72titres et réserves inchangés. Pas plafondDDgaranti15%, ni hardhalt
pertejour3%, ni paritélivecomplète. Tous576cas recalculés ; pas de mélange.
Nouveau dossier `artifacts/research/us_intraday_protection_grid/20261021-1x-risk-dd15-v1`.
Tableau attendu `comparison-dd15-vs-dd20.csv`, revue dédiée `threshold-review.json`.
Bilancompletàattendre ; aucun nouveau modèle/LLM/API/SQLécrit/ordre oubatchmodifié.
[Protocole, contrôles et suivi](grille_intraday_dd15_vs_dd20_20261021.md).

## 2026-10-21 — Grille ×1 avec composants de protection de production

**V2 TERMINÉE : 576/576 AUDITS PASS, ZÉRO ÉCHEC ; V1 PARTIAL_FAILED CONSERVÉE.**
187 tests passent, les quatre cas SHORT2025 auparavant rejetés et quatre
pilotes LONG/SHORT2025/2026 passent les audits stricts. Des écarts de sommation
d'environ4e-12USD provoquaient de faux nouveaux creux, reset de streak et
allocation10%au lieu de50%. Comparaisons monétaires B4/B4a stabilisées dans
la fonction partagée production/backtest, aucun arrondi de cash/PnL ni seuil
de risque changé ; audit inchangé. B0–B3 non-régression bit à bit. Sources et
résultats v1 conservés ; paramètres/entrées v1 repris byte-identiques en v2,
sans recharger YAML. **Tous les576cas recalculés**, aucune fusion572+4.
V2 terminée en21min23s ; sources/entrées/576fichiers de cas et marqueurs
revérifiés, `PASS_COMPLETED_RISK_GRID_REVIEW`, erreur max1,46e-11USD.
Référence×1 conservée, overlay via CircuitBreaker B4 et RiskCheckerImpl réels ;
configuration canonique capital_2001_5000 figée :DD20%, pertejour3%observée,
fenêtre252séances, force-close50%du nombredepositions. Facteur B4 appliqué aux
quantités, sorties natives avec frais/borrow ; ciblesindividuelles/grilleparent
conservées, **pas tous les paramètres du preset ni tout PortfolioBuilder/live**.
Cadence quotidienneàl'open après stops connus, SPY SMA50/200 de séance antérieure,
437/437régimes disponibles, état persistantparannée. Réservescode : B4is_active
ne crée pas de hardhaltjournalier3% ; passageExecutor audité journalise le facteur
sans redimensionner dans ce passage, nouveau replay le raccorde explicitement.
Exécuteur/configuration inchangés ; seule la correction numérique de la
fonction B4 partagée touche aussi le risque de production. Pas de garantie
de DD plafonné20%. Audits flux/exits/snapshotsrisque/traceB4/quantités passent
sur les8cas de contrôle et les576cas complets. LONGpositifs25/144en2025,
128/144en2026au30septembre,23politiquespositives surlesdeux ; SHORT0/144parannée.
Profil LONGdéjàsuivi SL7/trailing15/H20/sansTP : rendementavecB4+16,25/+31,67%,
capitalfinal4649,86/5266,82USDdepuis4000annuelsindépendants, DD26,93/20,88%,
gagnants36,00/36,71%, capitalmoyenengagé2317,86/2784,57USD. SansB4mêmeprofil
+33,15/+31,67%, DD30,68/20,88% : protection2025partielle auprixdumoinsderendement,
aucundéclenchement2026. 100/144LONG2025 et9/144LONG2026 voientleurDDdiminuer,
pasaméliorationuniverselle. 420/576DDdépassent20%. H15SL7/trailing15/sansTP
meilleurminimumannuelobservé LONG+20,91/+21,73%, DD26,61/19,14%, maischoix
aprèsrésultats, paschampionOOSneuf. Cohorte213/72titres et réservesdeparité/
survivants/qualitéfuture inchangées. Aucune promotionlive ou nouveaucalcul lancé.
Dossier `artifacts/research/us_intraday_protection_grid/20261021-1x-risk-v2`.
[Remédiation et preuves](remediation_numerique_b4_20261021.md).
[Protocole, limites et suivi](grille_intraday_risque_production_20261021.md).
[Résultats et métriques annuelles](grille_intraday_risque_production_resultats_20261021.md).

## 2026-10-21 — Même grille intraday sans levier : comparaison ×1 / ×2

**TERMINÉ / 576CAS PASS / COMPARAISON ×1–×2 DISPONIBLE.**
576simulations2025/2026 :144politiquesLONG+144SHORTparannée, mêmes données/
candidats/SL/trailing/H/TP/frais/borrow/maintenance/4kannuels que le×2.
Seul budgetglobal/pouvoir d'achat/gross aux nouvelles entrées passe de2xà1x ;
cible de demi-position individuelle inchangée, pas division mécanique du PnL
ou de toutes les tailles. CashLONG nonemprunté, SHORT conserve emprunt de titres
supposé/coût0,3%annual252. Dérive de ratio des positions existantes non
rééquilibrée automatiquement, mêmes stops et maintenance. Run2x scellé conservé.
Nouveau dossier `artifacts/research/us_intraday_protection_grid/20261021-1x-v1`.
576/576terminés sanséchec en19min36s, audits/hashes/admissions1xvalidés. Profil
LONGSL7/trailing15/H20/sansTP :+33,15/+31,67%, DD30,68/20,88%, capitalfinal
5325,83/5266,82USD, capitalmoyenengagé2992,38/2784,57USD. AucunSHORTpositif.
Mêmes métriques, comparaison politique par politique dans
`comparison-1x-vs-2x.csv`. Pasentraînement/SQL/API/LLM/ordre/configproduction,
ni promotionlive. [Protocole et suivi](grille_intraday_sans_levier_20261021.md).

## 2026-10-21 — Grille intraday LONG/SHORT, levier ×2, 2025–2026

**CALCUL TERMINÉ / 576 AUDITS PASS / LONG CONDITIONNEL / SHORT NON RETENU.**
144 politiques par sens : SL3/5/7, trailingOFF/10/15/20, J+H5/10/15/20,
TPOFF/10/20 ; deux années =>576 comptes annuels indépendants de4000USD.
Levier natif explicitement2x, financement6,5%ACT/360, frais8bps/jambe,
SHORT hypothétique0,3%annual252, maintenance et refus documentés. Demi-position
sans ajout, max8titres, pas rendement simplement multiplié par deux. Entrées
TOP10/cassures5m de la même cohorte213campagnes qualifiées,119/94,72titres,
CatBoost PATH_H20 de recherche, biais survivants/qualité future ; pas tout le
TOP10 original ni parité complète live. Capital moyen engagé/brut/%equity,
débit financé, levier observé, DD, gagnants/perdants, gains/pertes et détentions
séances/calendaires sauvegardés par politique/année.98tests passent, quatre
essais annuels/sens audités ; aucune promotion de stratégie. Aucun SQL/API/
LLM/entraînement/ordre/config production. Dossier
`artifacts/research/us_intraday_protection_grid/20261021-v1`.
576/576terminés,0échec,22min20s ; hashes/markers vérifiés, écart maximal
cash/equity1,82e-11USD (`final-review.json`). LONG46/144politiques positives2025,
139/144en2026,44/144surlesdeux ; SHORT0/144chaqueannée. Profil illustratif
SL7/trailing15/H20/sansTP : **+55,73/+71,76 %**, capital final **6229,38/6870,28USD**,
DD **34,64/29,56 %**, gagnants **37,25/38,10 %**, capital brut moyen engagé
**4723,41/5061,03USD**, ratio moyen **90,30/84,47 %**, levier max **1,90/1,83**.
Gains/pertes moyens **+200,25/−83,26USD** en2025, **+234,66/−88,32USD** en2026 ;
détention gagnants/perdants **15,45/5,25** puis **15,03/5,19séances**. Septpositions
2025restentMTM,aucune2026. Trailing20 mêmeSL/H/sansTP :+56,96/+64,25%,DD37,14/33,79%.
Classements choisis APRÈS lecture des576résultats, pas champion présélectionné
ni holdout neuf. Tous LONGH5 négatifs2025, tous positifs2026 ; gains concentrés
surquelquestitres. Aucune promotion live, parité historique complète nonqualifiée.
[Protocole, limites, définition des mesures et suivi](grille_intraday_long_short_20261021.md).

## 2026-10-21 — Fidélité intraday LONG/SHORT : composants natifs et inventaire

**ADAPTATEUR LIVRÉ / PARITÉ COMPLÈTE BLOQUÉE / AUCUNE OPTIMISATION NI NOUVEAU PnL.**
GO renforcer LONG et SHORT avant la grille de paramètres. Nouveau module
`backtesting/research_intraday_native.py`, sans modifier le moteur historique :
booking entrées/sorties, cash/PnL, gross/buyingpower, coûts canoniques et durée
d'emprunt natifs ; PositionSizer/ConstraintChecker, helpers directionnels et
résolution conservatrice communs. Calendrier quotidien distinct des barres5m,
vente intrabar ne finance pas open antérieur, stops/échéances avant achats,
quantités entières, anti-doublon trackers, reprise interdite après mutation échouée.
SHORT proceeds non assimilés à du capital libre ; pas de levier2implicite.
Splits ajustent quantité/niveaux sans nouveau cash ; dividendes LONG positifs /
SHORT négatifs, droit dateex et cash datepaiement distincts/idempotents. Fraction
cash-in-lieu/identité/modalités inconnues refusées. Taux emprunt strict lié à sa
convention native252 explicite, pas assimilation aux frais HTB calendrier360.

Strict : reçus quotes/contexte risque/CA, emprunt additionnel SHORT ; mode
hypothèses nommé séparément. PAS tout PortfolioBuilder intraday/regime/corrélation,
watcher/armement/partialfills ou liquidations de marge réels. Une quote historique
téléchargée maintenant peut servir à une simulation datée avec hypothèse de
latence, mais pas prouver un reçu d'application ancien : jamais antidater.

Même213campagnes parent,119/94 en2025/26,426premiers signaux LONG/SHORT audités,
pas426événements indépendants. CatBoost PATH_H20 OOS TOP10 de recherche, biais
survivants/trajectoires21séances complètes ;2024absent. READ ONLY/ROLLBACK sur72titres :
31630quotes quotidiennes,1008snapshotsborrow,0journalCA applicatif. **0/426**quote
candidate fraîche à l'entrée même au niveau timestampmarché ;1/213SHORTsnapshot
borrow candidat, pas coûts/locates qualifiés. Complément autre table stagingCA :
20événements/13titres (13cash_dividend Alpaca,7dividendBusinessQuant), pas preuve
de couverture complète/modalités/payloads/déduplication. Données inconnues≠zéro.

**83tests passent**,41nouveaux+42nonrégression,60sorties aléatoires comparées aux
flux signés ; audit scalaire signaux/compteurs/hashes PASS, même assistant pas
humain indépendant. Verdict `NATIVE_COMPONENTS_IMPROVED_HISTORICAL_FULL_PARITY_NOT_QUALIFIED`.
Dossier faisant foi `artifacts/research/us_intraday_fidelity/20261021-v2`, v1
prototype conservé/supplanté avec copie des sources. Aucun modèle/batch/config
de production modifié, aucun API/LLM/SQL écrit/ordre/entraînement ou grille288.
[Composants partagés, inventaire, preuves manquantes, tests et reproduction](fidelite_backtest_intraday_long_short_20261021.md).

## 2026-10-20 — LONG H20, capital partagé et ajout sur gagnant

**CALCUL TERMINÉ / RECHERCHE CONDITIONNELLE / PAS DE PROMOTION DU RENFORCEMENT.**
Compte unique continu 4 000 USD, 2025→30septembre2026, sans levier, cash>=0,
huit titres maximum, poids25% à l'achat, risque planifié2%equity figé par campagne.
213 campagnes parent qualifiées (119/94), Oracle PATH_H20 CatBoost OOS de
recherche TOP10, pas LightGBM production. Aucune campagne intraday2024 qualifiée.
Cohorte21séances complètes=47,98/55,29% des campagnes admises : biais de sélection
sur qualité future, survivants ; résultat PAS sur tout le TOP10 historique.

Première nouvelle cassure LONG de la borne haute de veille confirmée par deux
closes5m, entrée au prochain open. SL5/trailing15, pas TP, sortie open dernière
barreJ20, protections distinctes par lot. Entrée complète / demi-position témoin /
demi-position+un ajout après deux closes>=+5%, plafond de risque non augmenté,
pas rechargé par gains, refus conservés. Ni moyenne à la baisse ni réentrée après
sortie. Chronologie5m, cash partagé, vente intrabar ne finance pas open antérieur.
Moteur de recherche séparé : **PAS parité complète native PAPER/live**, pas secteurs/
corrélations/circuitbreakers/dividendes/taxes/fills réels. Coûts8bps/jambe et
stress25bps entièrement rejoué avec nouvelles quantités/cash, pas mêmes fills.

Rendement2025/2026, puis capital final depuis4000USD : entrée complète
**+19,76/+13,46%, 5435,25USD** ; demi-position **+12,92/+33,19%, 6016,01USD** ;
ajout **+18,20/+21,74%, 5755,91USD**. Année2026 reprend le capital/positions
fin2025, pas remiseà4000. DD annuels : complet−28,20/−21,49%, demi−14,38/−15,56%,
ajout−20,35/−24,49%. Gagnants campagnes : complet27,88/30,49%, demi28,18/35,48%,
ajout23,15/26,97%. Stress capitaux4750,13 /5336,56 /4985,44USD : même classement.

Ajout +320,66USD contre complet mais **−260,10USD contre demi**, avantage contre
demi seulement2025, pas2026. 186/203/197 campagnes initiales achetées ;91ajouts.
Exposition moyenne complète59,67/56,70%, demi37,54/36,70%, ajout46,98/45,24%.
La disponibilité du cash et les quantités entières changent les entrées ;98
quantités initiales communes diffèrent ajout/demi. Lots ajoutés+120,43USD, PAS
leur contribution incrémentale causale. Forte concentration des gains ; années
déjà étudiées, pas holdout neuf. Aucun seuil retouché sur ces résultats.

42tests (25nouveaux+17parents),80chemins aléatoires supplémentaires ; contrôle
séparé signaux/stops/sizing/cash/equity **PASS_SHARED_CASH_RESEARCH_AUDIT** :
1353lots,2706achats/ventes,203868marques,1470ordres/tentatives. Même assistant,
pas humain indépendant. Verdict `EXPLORATORY_ONLY_NO_PROMOTION`.
Archives réutilisées hors ligne, aucun API/LLM/entraînement/SQL écrit/ordre ou
changement batch/modèle/config trading.
[Protocole, bilans annuels, stress, couverture, comptabilité et limites](oracle_portefeuille_renforcement_gagnant_20261020.md).

## 2026-10-20 — Campagnes TOP10 H20, H5/H10/H15/H20 et seconde tentative bornée

**TERMINÉ / PAS D'AVANTAGE STABLE DE RÉENTRÉE / AUCUNE PROMOTION.** Même
Oracle PATH_H20 CatBoost OOS de recherche, mêmes TOP10 à J pour quatre durées
de campagne, attente comprise. 6 690 signaux, admission anticipée commune avec
blocage vingt séances par titre : 673 campagnes, dont 255/248/170 en 2024/25/26.
662 873 barres SIP 5m existantes en READ ONLY ; cohorte commune de 21 séances
J..J20 avec contrôle daily/base : **0/119/94 campagnes qualifiées**. 2024 absent,
couverture 2025/26 conditionnelle 47,98/55,29 %, pas totalité du TOP10.

Deux closes 5m de nouvelle cassure de la borne de veille, entrée au prochain
open ; SL5 %, trailing15 % mis à jour après barre complète, aucun TP, expiration
à l'open de la dernière barre de J+H. Au plus deux tentatives avec confirmations
fraîches après sortie, pas stop-and-reverse automatique. 1 000 USD indépendants
par campagne, sans levier, actions entières ; plafond planifié 20 USD, partagé
10+10 pour deux tentatives, réduit par pertes et pas rechargé par gains. Témoins
une entrée 20 USD et une entrée 10 USD pour séparer sizing et réentrée. BOTH et
LONG_ONLY figés ; SHORT hypothétique, pas de locates qualifiés. 8 bps/jambe,
emprunt 0,3 % annualisé ; stress25 bps comptable sur les mêmes fills, sans nouvelle
simulation du budget à ce tarif. Pas de compte partagé ni de rendement annuel.

**LONG_ONLY une entrée plein budget**, moyenne nette/campagne 2025→2026 :
H5 **−0,303/+0,213 %**, H10 **+0,105/+0,480 %**, H15 **+0,383/+0,495 %**,
H20 **+0,658/+0,670 %**. H20 IC95 [−0,317 ; +1,187] % / [−0,432 ; +1,778] %,
zéro inclus. H20 stress +0,532/+0,581 % ; gagnants actifs 33,05/32,00 %,
médianes négatives. Les trois meilleurs CLF/PLTR/SNDX puis DOCN/TTMI/WDC
représentent 65/90 % du solde agrégé des campagnes indépendantes : concentration,
pas PnL portefeuille. Aucun horizon choisi après observation comme champion.

Contraste principal BOTH H20 deux contre une : **+0,160 point en 2025 /
−0,244 point en 2026**, IC incluant zéro. BOTH une entrée −0,017/−0,141 %,
deux +0,143/−0,384 %. LONG_ONLY deux +0,350/+0,199 %, inférieur au plein budget ;
incrément contre une demi-taille positif +0,064/+0,095 point mais non établi.
Granularité des actions entières et non-entrées conservées : pas de confusion
entre direction et budget. Gap MP SHORT 31,92→48,10 USD en juillet 2025 :
−194,96 USD sur une allocation 1 000, pas perte plafonnée à 2 % ; demi-taille
−97,48 bloquant la réentrée. Aucun prix réparé.

17 tests dont 200 chemins aléatoires ; 5 112 bras / 4 983 fills recalculés
séparément, audit signaux/grilles/base daily/trailing/budget/ledger PASS.
Même assistant, pas revue humaine indépendante. Verdict
`NO_STABLE_PRIMARY_REENTRY_ADVANTAGE`. LONG simple à confirmer séparément,
pas stratégie prouvée ; aucun entraînement, téléchargement, SQL écrit, LLM,
ordre ou changement de production.
[Protocole, résultats H5/H10/H15/H20, couverture, sizing et risque de gaps](oracle_campagnes_h5_h10_h15_h20_20261020.md).

## 2026-10-20 — Retour à la moyenne intraday SIP : règle figée non rentable

**TERMINÉ / NO_GO DE CETTE RÈGLE / AUCUNE PROMOTION.** Nouvelle expérience à
entrée et sortie dans la même séance, pas features intraday pour prédire H20.
66 900 couples sélectionnés avant résultats, 100 candidats liquides par jour
parmi l'univers tradable actuel, 234 titres distincts. 3 238 954 barres existantes
SIP 5m extraites en transaction READ ONLY ; aucune donnée 2024 sur ce panier,
donc aucune performance 2024 calculée. Pas de SPY/ETF sectoriel intraday local :
médiane du panier sur préfixes valides, minimum 80 %/50 titres, sans élimination
d'un pair à cause d'un trou futur. Excès relatif 2 %, début de retournement,
entrée à la barre suivante, stop 1 %, objectif VWAP proxy figé, expiration à
l'ouverture de la dernière barre. Coûts 10 bps/jambe +1 USD/ordre sur 1 000 USD,
stress 25 bps. Pas de portefeuille partagé, levier ou rendement annuel composé.

11 753 signaux, 11 687 chemins initialement évaluables ; 13 réserves de prix
supplémentaires laissent **5 338 occasions 2025 / 6 336 en 2026**. Quatre lignes
appariées corrigées conservativement pour plafonner un gap final au TP ; sources
et premier rejeu conservés, supplément qualifié scellé distinct. 30 chemins
incomplets, 33 abstentions après gap au-delà de l'objectif, trois réserves de
base de prix, jamais remplacés par pertes ou autres titres.

**LONG principal : 2 719 / 3 158 occasions, net moyen −0,418 % / −0,350 %**,
gagnants 37,07 % / 40,22 %. Sans commission fixe, mêmes frictions :
−0,218 % / −0,150 %. Panier liquide ∩ TOP20 % Oracle veille LONG :
−0,448 % / −0,343 % ; ∩ TOP10 LONG : **−0,616 % / −0,086 %**, 70/182cas,
sept/douze titres seulement. Oracle PATH_H20 CatBoost de recherche OOS archivé,
pas le champion LightGBM live ; jamais le rang calculé à la clôture du même jour.
SHORT diagnostique également négatif, locates non qualifiés. Contrôles inverse
et toujours LONG/SHORT publiés, aucune inversion/optimisation après résultat.
Gates LONG stress/avantage apparié échouent en 2025 et 2026. « Toujours LONG »
identique sur le sous-groupe LONG, pas preuve indépendante de valeur du signal.

22 tests, 46 748 sorties/coûts initiales et tous les 66 900 candidats/signaux
revérifiés par autre implémentation du même assistant, pas revue humaine
indépendante. Biais de survivants, liquidité daily retraitée, pas NBBO/fills
historiques certifiés ; pas de nouveau téléchargement, SQL écrit, LLM,
entraînement, ordre, changement batch/modèle/config de trading. Clôture de
cette règle, pas réfutation de tous les arbitrages statistiques institutionnels.
[Protocole, bilans qualifiés, coûts, contrôles et 13 réserves](retour_moyenne_intraday_20261020.md).

## 2026-10-20 — Rachats à prix fixe SC TO-I : faisabilité sans trade qualifié

**RECENSEMENT/REVUE TERMINÉS / AUCUN BACKTEST / PAS DE PROMOTION.** Onze index
SEC complets réutilisés, 2024–septembre2026 : 1616lignes initiales,1612accessions
distinctes(579/577/456),2017lignes d’amendements non traitées comme offres nouvelles.
39dépôts route tradable courant1790(27émetteurs),plus12horsroute par hash avantprix,
51dossiers relus :9dettes,4échanges,7enchères,24fondsNAV/noncotés,3préférentielles,
2warrants,1rémunération salariés,1réserve Infosys. Tous39courants inclus, pas
revue contractuelle exhaustive des1561autresdépôts. CNNE/GPRK/MNST/COKE/WEX/WIX/
SCHL prix en fourchette, bornehaute jamais réputée garantie. Infosys fixe1800INR
suractionsindiennes, pasADSUS ; recorddate14novembre avant dépôt18novembre2025,
retraitADS préalable/éligibilité/canal/frais réservés. Aucun trade admis.
Alpaca publie actuellement100USD/élection volontaire :5% sur2000USDactions,
2,5% sur4000USD, horsautrescoûts ; PAS tarifhistorique/compte prouvé ni PnL.
Élection/règlementpas un ordrePAPER normal, aucun lifecyclecourtierqualifié.
50originauxcomplets+complémentHTMLprincipalKIM(après plafond20Mio),sources/citations
conservées ;53requêtesSEC/123173186octets/HTTP200 ;6tests,audit documentaire.
PasSQLécrit,prixAPI,LLM,entraînement,ordre/élection,batch/modèle/univers modifiés.
[Résultats, exclusions, frais, réserve Infosys et archives](rachats_prix_fixe_faisabilite_20261020.md).

## 2026-10-20 — Sorties d’indices / rebond : faisabilité bloquée par la source

**AUDIT DES SOURCES TERMINÉ / PAS DE BACKTEST / PAS UN NO_GO ÉCONOMIQUE.**
Listes Russell publiques repérées, mais conditions LSEG sections9–10 ne
qualifient pas notre automatisation : aucun script de téléchargement LSEG,
aucun miroir, liste extraite ou import SQL. Alternative distincte SEC : trois
premières recherches interprétaient AND/parenthèses littéralement ; zéros
conservés mais invalides comme nombres d’événements. Contrôle positif 3529
documents2025 ; requêtes simples Russell+removed :950/969/890documents
2024/25/26, seulement100parpage, explicitement tronquées, pas autant d’exclusions.
Cinq originaux SU/PSO/MTX/RGR/PIPR relus, sélection date/accession avantprix,
tous2024 : mentions non qualifiées ; PIPR annexe rémunération/pairs, pas sa
suppression. Pas de cohorte complète, ni conclusion zéro événement historique.
12requêtesSEC/5535118octets/HTTP200 ; quatretests, audit de sources séparé.
Piste en attente d’autorisation LSEG ou fournisseur adapté, sans achat ;
EODHD historique S&P ne prouve ni Russell ni première annonce ni abonnement
actuel compatible. Contrat proposé LONGaprès effet, principalH5/secondairesH10H20,
témoins taille/liquidité as-of etSPY ; AUC/PnL non calculés. Aucun modèle,
prixAPI, LLM, SQLécrit, ordre, batch/config métier modifiés.
[Bilan de faisabilité, droits, archives et prérequis](reconstitutions_indices_faisabilite_20261020.md).

## 2026-10-20 — Activisme 13D : confirmation 2025–2026 défavorable

**TERMINÉ / PAS D’AVANTAGE STABLE / AUCUNE PROMOTION.** Index complets 2025
et 2026Q1–Q3 ; 222 originaux sélectionnés avant prix, dont 70 hors route du
mapping courant par sondage hash. 26 fausses attributions déclarant/cible
évitées ; 19 interventions admises, identités historiques confirmées, quatre
dossiers documentaires réservés. PBT unités de trust explicitement séparées
dans les métadonnées ; complément EMPD après changement de ticker, avant prix.
Même LONG1000USD indépendant, entrée après date SEC, 20/60 séances entrée
comprise, 1USD/ordre +10bps/jambe, aucun TP/SL/trailing/levier.
**2025 : 9/10 évaluables, nets moyens −0,94 % / −6,67 %**, SPY −1,24 % / +2,22 %,
positifs/négatifs 4/5 puis1/8. **2026 : 5/9 puis3/9 évaluables, −13,50 % / +2,97 %**,
SPY −2,96 % / +6,80 %, 1/4 puis1/2 ; H60 médiane−14,35 %, dépendance CODI.
ANTX/EMPD/SEER/LODE sans prix dans la bande existante, conservés UNKNOWN ;
MTN H20/H60 et UMH/HGV H60 non échus à la borne figée 30septembre2026.
Pas rendement annuel/portefeuille ni couverture exhaustive des radiés ;
échantillon survivant courant et sondage limités. Aucun TOP10 évaluable,
4TOP20%2025 et3TOP20%2026 : pas solution directionnelle TOP10.
43tests ; audit sources/admissions/identités/maturités/coûts/rangs et inconnus.
Audit PASS avec réserves de couverture : 222originaux,19identités,38issues
dont26évaluables/8inconnues/4nonéchues ; 265requêtesSEC,136155856octets,HTTP200.
Même assistant, pas seconde revue humaine indépendante. Pas d’API prix/LLM,
SQLécrit, entraînement, ordre, modèle/batch/config métier modifiés.
[Résultats individuels, couverture, protocole et archives](activisme_13d_confirmation_2025_2026_20261020.md).

## 2026-10-20 — Activisme 13D : extension à toute l’année 2024

**TERMINÉ ET AUDITÉ / SEPT SOCIÉTÉS / PAS DE SIGNAL VALIDÉ.** Index complets
2024 : 1 100 accessions initiales distinctes ; 100 dossiers par route du mapping
tradable courant1790, plus40 hors route sélectionnés par hash avant prix.
140originaux obtenus/reparsés ; LUV32,47Mo récupéré séparément sous plafond40Mio
après plafond initial12Mio. SUBJECT COMPANY évite39fausses attributions au
déclarant.61ciblescourantes+40sondage ; 8interventionsprincipales, secondBJRI
bloqué60séances avantprix : **GIL/BJRI/CRTO/MTCH/ATEX/LUV/BTU**, TPLsecondaire.
SMPsection nonrécupérée/Neuraxisnomination-financement restent réservés ;
sondagehorsunivers PAS couverturecomplète desradiés ni universPIT.
Mêmecontrat LONG1000USDindépendant, nextfullopen aprèsdateSEC, close20/60séances,
1USDordre+10bpsjambe, sansTP/SL/trailing/levier. **Quatre nouveaux cas** :
H20 MTCH−1,71/ATEX−10,67/LUV+22,42/BTU−4,08%, moyenne **+1,49%**, médiane−2,90%,
SPY+0,60%, **1positif/3négatifs**. H60+9,82/−22,26/+28,43/+17,31%, moyenne
**+8,32%**, SPY+6,43%, 3positifs/1négatif. Ensemble7cas+4,16/+8,97%, SPY+1,95/
6,24%. Forte dépendanceàLUV ; sansLUV nouveauxcas−5,49/+1,62%, PAS nouveaurègle.
ZéroTOP10, seulBJRI TOP20%; **aucune solution directionnelle TOP10 démontrée**.
Lettres parfoisantérieures, ATEXnominationconsensuelle explicitée, prixajustés
proxy paslifecycle/fills/portefeuille ; Q1déjàobservé pasconfirmationinédite.
33tests ; audit140originaux/16coupleshorizons, admissions, prix/rangs et coûts,
Q1reproduitexactement.137nouvellesrequêtesSEC/121483504octets ; aucuneAPIprix/LLM,
SQLécrit/entraînement/ordre/batchmodifié. Index2025disponibles,90dossiersroute
courante repérés **non qualifiés et non testés**. Aucunrunlaisséencours.
[Résultats détaillés, réserves et reproductibilité](activisme_13d_elargissement_20261020.md).

## 2026-10-20 — Activisme13D : pilote historique après dépôt, 2024Q1

**TERMINÉ ET AUDITÉ / POSITIF SUR TROIS CAS / PAS DE SIGNAL VALIDÉ.** Index SEC
complet2024Q1 :618lignes initiales13D/313accessions,23accessions rattachées au
CIKcourant tradable1790 avant toute lecture de prix.23originaux obtenus :
13faussesattributions déclarant/cible écartées(JPM/BEN/BNTX/FHI),10Item4/annexes
nécessaires relus. Quatre interventions explicites, mais seconde entréeBJRI
bloquée60séances avant qualitéfuture :3émetteurs principaux GIL/BJRI/CRTO ;
TPL gouvernance séparé,5autresdossiers exclus(donation/acquisitions/générique/
financementpréliminaire). Couvertures annuelles préfilingBJRI/CRTO confirment
les symboles/classeADS ; GILticker dans lettre originale.27requêtesSEC,
12891411octets, archives/citations/hash conservés, aucun prixAPI/LLM.
LONGnotionnel1000USD indépendant, entréeopen aprèsdate13D, close20/60séances,
sansTP/SL/trailing/levier,1USDordre+10bpsjambe, stress25bps. Nets H20
**GIL+6,77/BJRI+10,47/CRTO+5,96%**, H60 **+14,48/+2,16/+12,84%** ; moyennes
**+7,73/+9,83%**, SPY mêmesdates **+3,75/+5,99%**, écarts **+3,99/+3,84points**.
Troispositifs sur3 mais PAS winrategénéralisable, horizons imbriqués,
universcourantsurvivant etuntrimestre ; prixajustésproxy, pasportefeuille/fills/
lifecyclebroker certifiés. Lettres GILdécembre/CRTO22février antérieuresaux13D :
aucune revendication d’alpha de premièreannonce ou réceptionlocale historique.
**ZéroTOP10**, seulBJRIrang226/1790dansTOP20%(autres805/435, TPL520).
TPLsecondaire+0,45/+18,28% nonpoolé.23testsciblés ; audit23originaux et8cas/
horizonsPASS, mêmeassistant pasrevuehumaineindépendante. Aucun entraînement,
SQLécrit, ordre, modèle/config/univers/batchmodifié ou jobderechercheactif.
[Cohorte, exclusions, sources, coûts, résultats et limites](activisme_13d_pilote_20261020.md).

## 2026-10-20 — Décomposition nuit/séance, Oracle parcours H20 TOP10 et TOP20%

**TERMINÉ ET AUDITÉ / `NO_ROBUST_OVERNIGHT_INTRADAY_IMPROVEMENT` / PAS DE PROMOTION.**
Trois règles figées avant résultats : signes des20rendements log en séance,
de nuit, ou accord sinon abstention ; CLOSE20 et toujoursLONG en références.
TOP20% ajouté explicitement par utilisateur avant calcul. OracleH20 CatBoost
annuel de recherche déjà audité, pas H10 ni modèle live courant ;1195076scores,
6690TOP10 et239074TOP20%,669séances2024–1septembre2026. OHLC ajustés sur
facteur du même jour, réserves DD/TOELY conservées, sans remplissage ni remplacement.
EntréeJ+1open, sortieclose après5/10/20séances, sansTP/SL/trailing ;10bps/jambe,
stress25bps, prêtSHORT0,3%hypothétique. Aucun rendement de capital ou paritélive.
Admission principale sans chevauchement20séances par symbole AVANT qualité/sens
futurs,673TOP10 et14662TOP20% qualifiés àH20. Séance : nets moyens par occasion
TOP10 **−3,274/−2,577/+4,571%** ; TOP20% **−0,483/+0,462/+0,953%** (2024/25/26).
Précision TOP1043,92/44,35/60,00%, bascule2026 non confirmée. Nuit/accord
échouent aussi ; aucune des six règles/périmètres ne passe les gates annuels
et IC par blocs corrigés. SensibilitésH5/H10 non transversales. LONG séance
TOP20% descriptif+0,641/+2,561/+2,986%, inférieur au LONG non filtré2024,
pas filtre ni combinaison validés. Queues D1/D10 secondaires du plein univers
scoré qualifié≥95%, conditionnelles, différentes des labelsSQL/parcoursdominant.
**21tests** ; audit245764admissions,250historiques,750issues et3484710lignes
de calcul avec variantes, pas autant de trades indépendants. AuditPASS,
même assistant, pas revue humaine indépendante. Aucun entraînement, API/LLM,
SQLécrit, ordre, production/batch/config modifié ou job de recherche actif.
[Protocole, résultats annuels, coûts, couverture et limites](decomposition_nuit_seance_oracle_20261020.md).

## 2026-10-20 — Rachats nets d’actions : pilote documentaire borné

**PILOTE DE DONNÉES TERMINÉ ET AUDITÉ / EFFICACITÉ NON TESTÉE.** Vingt symboles
du tradable courant choisis par SHA256 avant montants/prix, sans remplacement ;
premier10-K original2024,16rapports annuels en cache. Huit originaux figés pour
revue, sept obtenus, GSBD réservé au plafond8Mio ;16requêtes publiques SEC,
33871673octets lus, reçus/hash/citations conservés. **43/43montants** normalisés
rapprochés exactement des originaux. Le premier essai réseau local échoué est
conservé séparément, aucune réponse fournisseur refusée contournée.
Cash rachat≠baisse nette des actions : classes et SBC DBX/RPRX/WTTR,
financières WRB/JEF, capex CL705M sous un autre tag. HCSG candidat numérique
lisible :11,283Mrachats, actions−1,0083%, CFO−capex38,092M ; pas un trade
gagnant ni une annonce nouvelle. Zéro événement entièrement admis au comparatif
secteur/cap as-of ; aucun H20/H60, PnL, entraînement ou testTOP10 calculé.
Panel courant survivant, qualification historique reconstruite maintenant,
échantillon trop petit pour le test comparatif figé ; pas preuve de nécessité
de données payantes. Audit finalPASS, **19tests ciblés** ; même assistant,
pas revue humaine indépendante. Aucun SQLécrit, LLM, ordre, modèle/config/batch
modifié ou job laissé actif. Pilote clos, standardisation du panel requise
avant le test d’efficacité, pas rejet directionnel de la piste.
[Sélection, couverture, cas, sources et suite bornée](rachats_actions_pilote_20261020.md).

## 2026-10-20 — Acquisitions cash : pilote économique cinq opérations

**TERMINÉ ET AUDITÉ / PETIT RÉSULTAT POSITIF / PAS DE PROMOTION.**
Cinq cas figés RYZB/SNCE/CBAY/NGMpublicnon-rollover/SCTL, entrée prochaine
ouverture après jour du dépôt initial,800USD par cas sur4000USD, fractions,
LONGsanslevier,1USDparachat+10bpsfriction, pasTP/SL. Créance à clôtureSEC,
cash selonpayable_datefournisseur, pas créditbroker qualifié.01jan–30juin2024.
Tradingnet **+31,49USD**, cinqgagnants/zéroperdant, mais cinqacquisitionsachevées
etaucunerupture dans cettepetitecohorte : paswinrategénéralisable.
Sans intérêtcash :4031,49USD/+0,79%/DD−1,03%. Avec cash4%annuelHYPOTHÉTIQUE :
4097,83USD/+2,45%/DD−0,97%, dont66,34USDintérêts ; témointoutcash4079,00USD,
doncseulement **+18,83USD** d'excédent. Coûts25bps :4gagnants/1perdant ;
retardcrédit2/5séances :excédent17,52/15,68USD. Septscénariosfigés,27tests
et septrejeuxquotidiensPASS. Issuesconnuesavantconceptionéconomique, pasholdout.
Pasd'annualisation ni certifcourtier, fraisfusion0hypothèse. Aucun nouvelappel
fournisseur/LLM, entraînement, SQLécrit, ordre ou changementproduction/batch.
[Règles, cinq gains, référence cash, sensibilités et archives](arbitrage_acquisitions_cash_pilote_economique_20261020.md).

## 2026-10-20 — Acquisitions cash : treize initiales, cinq clôtures et tapes pré-clôture

**ÉTAPE DOCUMENTAIRE TERMINÉE / TEST EXPLORATOIRE PRÉPARABLE / PAS DE PNL.**
Treize dépôts initiaux SC TO-T2024Q1 revus, huit exclusions par modalités
initiales, cinq candidats figés avant dénouements : RYZB62,50/SNCE5,75/
CBAY32,50/NGM1,55/SCTL1,10USD. NGMpublicnon-rollover seulement ; EURNajustable
aux distributions et KNTEcashvariable+CVR restent exclus du pilote simple.
23dépôts ultérieurs complets,15amendements numérotés sans trou observé+8rapports8K.
Cinq acquisitions juridiquement achevées, zéro résiliée/nonrésolue dans cette
population admissible, **pas cinq trades gagnants** ni estimation du risque rare.
Clôtures26février/12mars/22mars/5avril/8avril2024 ; droits contractuels rapprochés.
AlpacaSIPraw/split :94/94séances pré-clôture valides, deux marques de clôture
CBAY/NGMvolume0transactions0 conservées en quarantaine, aucun titre retiré.
CUSIPcouverturesSEC/actionsAlpaca concordants ; six lignes cashmerger→cinqdroits,
pas doublepaiementCBAY. Cinqpayable_datefournisseur déclarées, zéro crédit
courtier réel qualifié : hypothèse de simulation future à afficher, pas T+2inventé.
18tests et auditcompletPASS,31requêtesSECnouvelles+3Alpaca ; pas d'achat.
Aucun rendement/spread/PnL, entraînement/LLM/SQLécrit/ordre ou changementproduction.
[Cohorte, cinq chronologies, sources, tapes et limites](arbitrage_acquisitions_cash_cohorte_20261020.md).

## 2026-10-20 — Arbitrage acquisitions cash : faisabilité documentaire bornée

**AUDIT TERMINÉ / DONNÉES INITIALES ACCESSIBLES / PAS PRÊT POUR BACKTEST.**
Index SEC2024Q1 complet :370321lignes,26SC TO-T initiaux,13accessions distinctes
après co-déposants. Huit premiers dépôts figés date/accession avant documents
ou issues, pas de filtre de survivants ni remplacement. Huit obtenus intégralement.
Six exclus par modalités initiales : trois REITnoncotés/offres partielles,
SVApassivepartielle, THRXcashvariable+CVR, MANUpartielle/proratisation.
Deux candidats de modalités fixes toutesactions : **RYZB62,50USD / SNCE5,75USD**,
pas deux gagnants. Cible identifiée viaSUBJECT COMPANY, pas CIKacquéreur indexé.
Zérobarre locale2023–2024pourlesdeux ; deux sondes AlpacaSIPrawasof=- rendent
5/5séances initiales chacune, dates seules examinées, pas niveaux/prix/rendements.
Issues/échecs, amendements, parcours complets, paiement effectif et identité-prix
restent non qualifiés. Ce n'est ni touteslesfusionscash ni un historiquePIT
de réception locale. Neuf requêtesSECofficielles+deuxAlpaca, aucun achat.
Neuf tests et audittechniquePASS, même assistant, pas revue humaine indépendante.
Aucun PnL, entraînement/LLM/ordre/SQLécrit ou changementproduction/batch.
[Périmètre, huit revues, archives, réserves et suite bornée](arbitrage_acquisitions_cash_faisabilite_20261020.md).

## 2026-10-20 — Tendance multi-actifs SPY/TLT/GLD/DBC, séparée de l'Oracle

**CALCULÉ ET AUDITÉ / RISQUE RÉDUIT, PAS DE SURPERFORMANCE DÉMONTRÉE.**
Règle figée 2 rendements positifs sur 63/126/252 séances, 25 % par ETF actif,
cash sinon, mensuel prochaine ouverture avec quantités de la clôture précédente.
LONG/cash sans levier, 4 000 USD, 2016–30sept2026. Friction principale 10bps par
sens, références même capital/données/frais : conservation initiale et mensuel
équipondérés. Tendance : **7 790,34 USD / +94,76 % / CAGR6,40 % / DD−11,26 %** ;
conservation 11 359,06 USD / CAGR10,20 % / DD−16,69 % ; mensuel 10 969,92 USD /
CAGR9,84 % / DD−18,55 %. Sharpe0,90 contre1,04 ; exposition moyenne65,62 %.
2024/2025/2026partiel tendance +8,77/+12,00/+8,39 %, références meilleures.
Sensibilités0/25bps ne changent pas la conclusion de rendement.

AlpacaSIP2016+, amorçage EODHD274séances, distributions avec droits au
détachement et cash au paiement, aucun double comptage. Doublon DBC2018
dans actions ET cours ajustés Alpaca écarté dans la recherche, appui SEC.
Quatre distributions in-test absentes d'Alpaca reprises d'EODHD, trois sans
corroboration de l'ajustement Alpaca : réserve explicite, pas certification
exhaustive indépendante/PIT. 16tests et neuf rejeux comptables passent.
Pas réplication AQR, ni résultat D1/D10, ni parité live, ni promotion production.
Aucun entraînement/LLM/ordre/SQL écrit/batch modifié ou job laissé actif.
[Protocole, résultats annuels, sources et réserves](multi_actifs_tendance_pilote_20261020.md).

## 2026-10-20 — TOP10 : information nouvelle contre mouvement sans cause identifiable

**FAISABILITÉ AUDITÉE / COMPARAISON CAUSALE BLOQUÉE / PAS DE RÉSULTAT FINANCIER.**
Panneau historique janvier2026 : 200 sélections TOP10, 28 titres, 110 avec
textes/90UNKNOWN ; 418 couples/409 articles, 280 extraits tronqués et zéro
version courante gardée avant décision historique. Revue bornée par SHA256 de
20 présélections et10 témoins, sans prix : 12 candidats factuels, dont six
concernant un autre émetteur. Six candidats propres à CLS/CODI/MLTX/SRPT/WDC,
pas six événements nouveaux indépendants ; disponibilité/novelty non qualifiées.
Panneau récent distinct : TOP10 Oracle16oct disponible17 avant ouverture19,
news jusqu'à clôture19, pas un Oracle19 inventé. SELECT-only des archives
versionnées : cinq couples récents,75 de contexte, cinq reçus temporels valides.
Deux reprises FMC rapprochées d'une annonce déjà archivée le15 ; agrégat
d'analystes FMC et récapitulatif FUN réservés ; association TXG vers article
Terex/TEX, sujet incorrect. Aucun nouveau fait propre au titre pleinement qualifié.
Sept titres sans article récent restentUNKNOWN, pas sans annonce. Donc pas de
groupes « information / pas d'information » comparables aujourd'hui ; pas
preuve d'inefficacité de la piste. AuditPASS, 97tests ciblés dont13nouveaux,
35couples lus au total ; même assistant, pas revue humaine indépendante.
Zéro prix, résultatH10, performance, entraînement, fournisseur/LLM, SQL écrit,
ordre ou changement de production. Aucun job ou suivi automatique laissé actif.
[Sources, comptes, réserves de sujet et suite](news_information_ou_bruit_faisabilite_20261020.md).

## 2026-10-20 — Évaluateur consensus revenus TP10/SL5 préparé

**OUTIL LIVRÉ / CONTRÔLE DE MATURITÉ TESTÉ / AUCUN RÉSULTAT D'EFFICACITÉ.**
349 membres Oracle du 19 octobre conservés, six contextes (deux initiaux,
quatre qualifiés ensuite) séparés ; strict TOP10 = deux cas. Hausse revenus
LONG/baisse SHORT, TP10/SL5 sur dix séances depuis l'ouverture d'entrée,
gaps défavorables à l'ouverture, gap TP plafonné, ambiguïté intrajournalière
SL prioritaire, expiration dixième clôture. Pas de trailing ou optimisation.
Références LONG/SHORT systématiques sur les mêmes cas et sur l'Oracle sans
filtre, avec dénominateurs stricts ; pas de taux agrégé sur un bras incomplet.
Prix/identité/devise/ajustement/actions sur titres/finalité à qualifier : aucun
manifeste automatiquement déclaré valide. SHORT purement contrefactuel,
coûts/prêt/capital non modélisés, pas de PnL portefeuille ou rendement net.
3 490 clés de prix préparées ; audit PASS. Tentative réelle le 20 octobre :
WAITING_H10_MATURITY, zéro prix lu ; maturité le 30 octobre à 20 h UTC,
21 h Paris, puis prix finaux requis. 208 tests ciblés passent, dont 44 nouveaux.
Aucun entraînement, accès fournisseur/LLM, écriture SQL, ordre ou changement
de production. Aucun calcul ni suivi automatique laissé actif.
[Règles, exigences des prix, commandes et réserves](evaluateur_consensus_revenus_h10_20261020.md).

## 2026-10-20 — Qualification publique consensus et nouvelle population annonces SEC

**REVUE BORNÉE TERMINÉE / PREUVES PARTIELLES / PAS DE TEST D'EFFICACITÉ.**
62 réserves de revenus seules examinées : 56 devises de présentation USD,
BILI CNY et STNE BRL, quatre non résolues. Quatre appuis trimestre/revenus
supplémentaires TWLO/FIVN/ENTG/AKAM (2 hausses/2 baisses numériques), soit six
contextes avec DOCN/FUN ; 58 restent réservés. Qualification réalisée maintenant,
pas disponibilité locale historique inventée ni devise Trends certifiée par ligne.
Variations nouvelles très faibles, aucune valeur directionnelle démontrée.

Les 93 cas SEC étaient déjà recalés à sept accords, avec biais de sélection.
Nouvelle cohorte Q1 2024, indépendamment de cette admission future : 610 couples
TOP10/61 séances/32 titres, 51 dépôts candidats, 24 dans le TOP10 de la séance
de réaction, cinq tableaux trimestriels appuyés. Zéro accord admissible ; TAL
a un communiqué daté avant l'acceptation SEC, HLF des comptes mixtes, ASAN/BILL/W
un désaccord entre amélioration comptable et réaction relative négative.
Ce n'est pas un résultat de backtest ni un taux de réussite nul. Trois identités
non résolues, sources et première annonce mondiale non exhaustivement certifiées.

Acquisition publique SEC bornée : SGML initial incomplet aux limites de taille,
complément HTML ciblé avec réserves maintenues. 244 reçus réussis vérifiés,
audit final PASS, 164 tests ciblés dont 26 nouveaux. Aucun ancien dossier
scellé écrasé ; même assistant, pas seconde revue humaine indépendante.
Pas de parcours après entrée, PnL, entraînement, appel LLM/payant, SQL écrit,
ordre ou changement de production. Aucun run de ce travail encore actif.
[Bilan détaillé, archives et suite](qualification_consensus_annonces_sec_20261020.md).

## 2026-10-19 — Revenus seuls : extension séparée au TOP20 % Oracle

**EXTENSION CALCULÉE ET AUDITÉE / UNE COHORTE / H10 IMMATURE.**
Même hypothèse revenus seuls, `0q` et cutoffs avant ouvertures successives,
EPS exclu, TP10/SL5 sur dix séances inchangé. Classement contemporain du
16 octobre : 1 743 scores → **349 titres**, dont TOP10 séparé des 339 suivants.
346 paires présentes, 338 techniquement cohérentes ; **64 variations à nombre
d'analystes inchangé** (36 hausses / 28 baisses), pas 64 trades qualifiés.
233 stables à nombre inchangé, 26 variations avec nombre changé séparées.
Trois paires absentes (TKOMY/HUBG/AA), huit revenus non positifs/manquants
réservés, sans remplacement par les rangs suivants.
692 lignes raccordées à 518 enveloppes déjà archivées, 346/346 paires,
aucune enveloppe invalide. Devise/période appuyées seulement pour DOCN/FUN :
les deux mêmes motifs TOP10, pas d'autres signaux promus. Maturité cohorte
le 30 octobre après clôture ; aucun prix futur, win-rate, AUC ou PnL lu/calculé.
234 tests ciblés passent, dont 23 nouveaux ; audit des 349 rangs/dates : PASS.
Extension exploratoire après examen du TOP10, pas confirmation indépendante.
Aucun appel fournisseur/LLM, entraînement, SQL écrit, changement de production
ou ordre. Ancien pilote scellé conservé.
[Protocole, groupes, réserves et suite](consensus_revenus_top20pct_20261019.md).

## 2026-10-19 — Consensus revenus seuls entre vrais snapshots `0q`

**PILOTE EXÉCUTÉ ET AUDITÉ / H10 IMMATURE / PAS DE RÉSULTAT D'EFFICACITÉ.**
Hypothèse distincte, EPS complètement exclu. Derniers états reçus avant deux
ouvertures NYSE consécutives, même fournisseur/symbole/ancrage/0q, ≥3 analystes
revenus ; nombre inchangé primaire, changé séparé. Dossier figé11–18octobre :
8 570 comparaisons, 1 724 titres et cinq dates d'entrée. 967 variations techniques
à nombre inchangé (479hausses/488baisses), pas 967 signaux qualifiés. 40paires/
80lignes vérifiées contre58enveloppes déjà archivées,80/80retrouvées. Une seule
cohorteTOP10 à classement contemporain : entrée19octobre, Oracle16octobre,
batch H20 `model-factory-20261016180250-3b0515`. Les autres dates ne récupèrent
pas ce classement futur/ancien. Motifs documentés DOCN +0,0217 % (15analystes)
et FUN −0,1736 % (13), pas probabilités de direction. CCOI réservé devise/période,
FMC hors primaire car10→5analystes, six autres stables. Aucun H10 mature :
26octobre au plus tôt dans l'univers,30octobre pour ces deux casTOP10.
211 tests ciblés passent, dont22nouveaux ; audit des8 570comparaisons.
Protocole après les entrées déjà examinées : exploratoire, pas validation
indépendante/ex-ante ni admission live. Aucun prix futur, AUC, win-rate, PnL,
entraînement, appel fournisseur/LLM, SQL écrit, modèle/config/batch modifié ou ordre.
[Protocole, compteurs, maturité et suite](consensus_revenus_observes_20261019.md).

## 2026-10-19 — Retour support EODHD : conventions Trends précisées

**DOCUMENTATION ACTUALISÉE / AUCUN NOUVEAU SIGNAL OU TEST.** Réponse du support
transmise par l'utilisateur, sans en-têtes ni heure de courriel certifiée.
Valeurs en unités complètes, USD confirmé pour DOCN/FUN seulement. Dates
normalisées : FUN 30 juin = clôture du 28 juin ; septembre = Q3 2026, sans jour
fiscal exact inventé. `0q` représente l'état courant de la période, `+1q` un
ancien état conservé quand elle était « prochaine », sans date d'origine.
Ne pas transformer `+1q` en J−7/J−30 ou en vintage historique daté. EPS le plus
souvent non-GAAP mais convention non identifiée par item : réserve maintenue.
Pas d'identité des contributeurs : variation d'agrégat, pas révision prouvée
des mêmes analystes. Une variante revenus seuls entre vrais snapshots serait
une hypothèse distincte, non lancée. Huit dates ne suffisent toujours pas à
une confirmation. Aucun accès base/API, abonnement, modèle, configuration ou
batch modifié ; anciens artefacts scellés inchangés.
[Source transmise, conséquences et réserves](consensus_eodhd_precisions_support_20261019.md).

## 2026-10-19 — Reconstitution SEC des 93 cas « publication + réaction »

**RECHERCHE BORNÉE TERMINÉE / PREUVES PARTIELLES / PAS DE TEST D'EFFICACITÉ.**
68 historiques officiels et 154 soumissions originales : 222 requêtes publiques
SEC réussies, débit limité, collecteur identifié, TLS vérifié, pas de contournement.
93 cas conservés, 70 annexes mentionnant explicitement le trimestre attendu ;
36 séances de réaction avancées, 34 identiques. 65 encore TOP10 au jour recalé.
28 rapprochements des quatre montants d'origine ; 27 dans un même tableau
cohérent, 23 avec prix utilisables et TOP10 recalé. Accord features seulement :
quatre LONG et trois SHORT, aucun trade exécuté ou rendement futur lu.
Les valeurs du 10-Q ne sont jamais supposées connues dans un communiqué plus
ancien sans preuve chiffrée. Source actuelle ≠ réception historique Alpha-Trade.
Audit arithmétique des 27 cas et des nouvelles dates ; 189 tests ciblés passent,
dont 35 nouveaux. Trois des sept accords
présentent un biais de sélection future par la présélection au TOP10 de la date
du 10-Q. Un vrai backtest exigerait une nouvelle cohorte complète choisie au
jour de la réaction, pas la suppression des trois cas. Aucun PnL, entraînement,
LLM, API payante, SQL écrit, modèle/configuration/batch modifié ou ordre.
[Dossier, compteurs, réserves et cohorte causale nécessaire](reconstitution_annonces_financieres_sec_20261019.md).

## 2026-10-19 — Publication financière + réaction prix : faisabilité TOP10

**AUDIT TERMINÉ / 24 ACCORDS POTENTIELS / EFFICACITÉ NON TESTÉE.**
Référence H20 de recherche CatBoost déjà figée, pas les anciens batchs annuels
de production : 6 690 couples TOP10, 669 séances 2024–2026 au 1er septembre,
160 titres. 156 caches SEC raccordés ; faits trimestriels directs par accession,
début/fin/tag/unité, comparatifs du même dépôt, pas fy/fp seuls ni YTD/annuel
assimilé à un trimestre. 1 510 observations, 1 161 numériquement comparables.
93 dépôts coïncident avec le TOP10 à la clôture de la première séance complète
après dépôt, 68 chiffres comparables. Accord revenus/marge et réaction relative
SPY : 10/9/5 cas en 2024/2025/2026, soit 14 LONG et 10 SHORT, 22 dates.
Pas des trades gagnants ni des signaux validés : zéro accession RAW locale
retrouvée pour ces 93 événements historiques, nouveauté et première annonce
non qualifiées. OXM illustre le risque : résultats dans le 8-K du 3 septembre,
10-Q le 4 ; tous deux reçus localement le 14, pas de réception antidatée.
Quatre documents existants contrôlés, pas une revue exhaustive indépendante.
Audit scalaire : 1 161 comparaisons et 93 réactions reproduites ; 154 tests
ciblés passent, dont 29 nouveaux. Les 24 accords
restent sous le seuil de faisabilité de confirmation ; pas d'élargissement
silencieux au TOP20 %. Aucun rendement futur, PnL, entraînement, appel
fournisseur/LLM, SQL écrit, modèle/config/batch modifié ou ordre.
[Protocole, comptes, réserves et reconstitution historique nécessaire](publication_financiere_reaction_prix_20261019.md).

## 2026-10-19 — Qualification bornée DOCN / FUN : collecte fidèle, sens du consensus réservé

**REVUE TERMINÉE / CONTEXTE PARTIEL / AUCUN SIGNAL DIRECTIONNEL PROMU.**
Huit observations 11–18 octobre : 112 lignes normalisées contrôlées contre
16 enveloppes EODHD déjà archivées, 112/112 retrouvées, zéro anomalie technique
sur ce périmètre. 66 observations de master relues ; CIK DOCN/FUN concordants
avec le contexte SEC. Quatre documents publics capturés et scellés, une
expiration Business Wire conservée sans contournement. DOCN : fin de trimestre
confirmée ; FUN : ancrage fournisseur au 30 juin contre trimestre réel au
28 juin, mapping exact de septembre non certifié. L'EPS réalisé non-GAAP du
glossaire ne certifie pas la définition du consensus. Deux horizons différents
coexistent pour une même fin fiscale : ne pas les fusionner ou choisir celui
qui arrange le signal. Devise/échelle, définition EPS et référence des horizons
restaient à préciser par EODHD au terme de cette revue initiale. L'utilisateur
a ensuite envoyé les questions et transmis la réponse ; voir l'actualisation
en tête du registre, sans changement de ce rapport scellé.
Qualification actuelle non antidatée à l'ouverture du 19 ; FMC toujours réservé.
125 tests ciblés passent, dont 12 nouveaux. Aucun rendement, entraînement,
backtest, appel LLM/API de données payante, écriture SQL, modification de
production ou ordre. Recherche publique bornée close, pas un rejet de
l'efficacité des révisions ni une justification d'abonnement supplémentaire.
[Bilan, preuves, limites et questions fournisseur](qualification_consensus_docn_fun_20261019.md).

## 2026-10-19 — Axe information : révisions EODHD réellement observées

**PILOTE DE DONNÉES TERMINÉ / QUALIFICATION ET HISTORIQUE INSUFFISANTS / PAS DE TEST D'EFFICACITÉ.**
GO premier axe professionnel : information économique nouvelle, priorité
aux changements entre collectes, pas une répétition DDR-5/Yahoo/E21.
Lecture seule : 1 778/1 790 titres, huit snapshots 11–18 octobre, 1 170 331 lignes
dans l'univers ; export proche-période de 98 600 lignes. 86 222 paires de période
et d'observation, 86 134 techniquement cohérentes ; zéro pleinement qualifiée
(fiscal/unités non validés, devise absente, statut recherche). Ces marqueurs
par défaut ne prouvent pas que tous les nombres soient faux.
Échantillon sans prix futurs : 102 paires / 204 lignes, 50 enveloppes archivées ;
204/204 items retrouvés et hashes corrects. Pas une certification de tout le corpus.
TOP10 actuel du 16 octobre : CCOI/ICHR/BAND/FUN/UCTT/FMC/MXL/COHR/TXG/DOCN,
batch parcours H20 `model-factory-20261016180250-3b0515`, une seule cohorte récente.
Dernière comparaison de week-end sans changement conjoint. Diagnostic distinct
sur toute la semaine : DOCN EPS/revenus en hausse, FUN/FMC en baisse, BAND annuel
en baisse ; tous restent non qualifiés. FMC : changement important de contributeurs,
pas assimilation automatique à une baisse de guidance. Aucun rendement futur lu,
aucun score directionnel validé, PnL, fit, API fournisseur/LLM, SQL écrit ou ordre.
113 tests passent, dont 29 nouveaux. Pièces publiques de contexte examinées,
sans lever arbitrairement les réserves. H10 éventuel de la cohorte du 19 arrive
au 30 octobre après clôture ; cela ne remplace pas les dates indépendantes requises.
[Périmètre, protocole, chiffres, réserves et suite bornée](axe_information_revisions_observees_20261019.md).

## 2026-10-19 — PCA de trois facteurs ETF contre SPY et secteur

**TERMINÉ ET AUDITÉ / `NO_ROBUST_PCA_ETF_IMPROVEMENT` / PAS DE PROMOTION.**
PCA glissante de trois composantes des onze ETF sectoriels, sur 252 rendements,
puis OLS/OU sur 60 rendements projetés dans la même base à J. Pas une PCA de
toutes les actions. Même périmètre de 1 593 titres et TOP10 Oracle H10, mêmes
seuils, sortie dix séances, perte quotidienne observée au close puis next-open,
coûts de toutes les jambes et stress. Support commun depuis le 4 janvier 2024,
épisodes sélectionnés avant qualité future, pas de données SQL/API nouvelles.
Sur l'univers retenu : **−0,160 / −0,095 / −0,077 %** nets moyens en 2024/2025/2026
(signaux jusqu'au 1er septembre), 12 655 / 12 619 / 8 202 épisodes.
TOP10 : **+0,226 / +0,196 / −0,277 %**, 75 / 35 / 8 épisodes ; coûts stressés
**−0,015 / −0,044 / −0,518 %**, aucun critère de confirmation franchi.
2026 TOP10 : 1 422 des 1 547 couples titre/date à données utilisables demandent
une couverture supérieure au plafond L1=3 ; médiane L1=5,13. Limite de cette
couverture ETF et de son plafond, pas une réfutation générale de la PCA.
170 tests passent, dont 27 nouveaux. Audit `PASS_EXPLORATORY_ETF_PCA_ONLY` :
208 134 lignes de sorties, 542 285 candidats, 3 186 estimations scalaires,
50 préfixes et 162 287 chemins titre/date. Références reproduites sur
140 946 lignes, écart net maximal 1,11e−16. Même assistant, pas une revue humaine
indépendante. Aucun Oracle,
modèle de production, batch, configuration, table SQL ou ordre modifié.
[Protocole, résultats et limites](pca_etf_retour_moyenne_20261019.md).

## 2026-10-19 — Facteur ETF sectoriel contre SPY : même OU, mêmes coûts

**TERMINÉ ET AUDITÉ / `NO_ROBUST_SECTOR_IMPROVEMENT` / PAS DE PROMOTION.** GO pour
la priorité sectorielle, pas de PCA dans ce run. Extraction SELECT-only des onze
ETF déjà en base :10 329 lignes,939 séances chacun2023–septembre2026, aucun
trou/alerte20 % sur ces séries. Mapping courant d'industrie non PIT ;1 593 des
1 790 symboles retenus,195 libellés ambigus exclus, BAR non raccordable et PHYS
sans classification. Aucun changement du mapping/univers de production.
Même prix actions et scores H10 àJ, OLS/OU60, seuils±1,25/±0,5, couverture bêta
fixe, perte observée au close5 % puis sortie next-open, dix séances,8bps/leg
et stress20bps. Support passé/futur titre+SPY+secteur identique ; signaux et
épisodes propres aux bras, pas de prétention causale à trades identiques.
Sur l'univers retenu sans chevauchement, nets moyens secteur
**−0,068/−0,126/−0,042 %** contreSPY **−0,046/+0,001/−0,148 %**.
TOP10 : secteur **+0,222/+0,784/+0,333 %**,129/99/87 occasions, contreSPY
**+0,655/+0,865/−0,105 %**,130/76/40 (2024/2025/2026 au1er septembre).
Point exploratoire positifTOP10, mais tous ses IC95 incluent zéro ; supplément
non confirmé, concentration et coûts fragiles, pas de signal D1/D10 validé.
143 tests passent, dont 28 nouveaux ; référence SPY reproduite sur 352 196 lignes à
écart net zéro, adhésions et sorties identiques. Audit final
`PASS_EXPLORATORY_SECTOR_PROXY_ONLY` : 737 874 lignes de sorties,
369 313 candidats, 6 372 estimations scalaires et 100 préfixes contrôlés.
Seconde implémentation par le même assistant, pas une revue humaine indépendante.
376 candidats inconnus sur369 313 conservés sans remplacement, aucune correction
SQL, API fournisseur/LLM, nouvel entraînement ML, ordre ou modification de production.
[Protocole, facteurs disponibles, bilans, limites et certificats](facteurs_sectoriels_retour_moyenne_20261019.md).

## 2026-10-19 — Méthodes professionnelles : retour à la moyenne résiduel couvert SPY

**TERMINÉ / `NO_ROBUST_RESIDUAL_REVERSION` / PAS DE PROMOTION.** GO pour rechercher
des méthodes professionnelles puis tester avec l'application. Revue Man AHL,
Robeco, Avellaneda–Lee et AQR ; essai distinct d'E17 momentum H120 et d'E10
pullback : résidus OLS contreSPY, OU glissant60, entrée s hors±1,25 au prochain
open, paire couverte par bêta fixé, sortie normalisation±0,5/invalidité du modèle/
perte quotidienne5 %, exécutée au prochain open, au plus dix séances. Adaptation
mono-facteur, **pas réplication** sectorielle/PCA ou des rendements d'un fonds.
Univers tradable1 790 et TOP10 H10 àJ, 2024–2026 jusqu'au1er septembre ; archives
de prix normalisées, réserves DD/TOELY conservées, coût8bps par montant exécuté
sur les deux jambes et stress20bps, emprunt hypothétique0,3 %.
199 242 signaux,199 051 chemins qualifiés ; épisodes sans chevauchement choisis
avant qualité future, sans remplacement : univers complet14 913/14 734/8 668,
nets moyens **−0,037/−0,005/−0,177 %** ; TOP10 **153/87/47**, nets moyens
**+0,598/+0,683/−0,169 %**. Tous les intervalles95 % primaires incluent zéro.
Frais absorbent la faible moyenne brute2024/2025 de l'univers ;2026 brute déjà
négative. Diagnostic LONG TOP10 **+0,527/+1,600/+0,341 %**, mais106/49/23 cas,
IC2026 incluant zéro : pas de candidat LONG validé ou de nouveau filtre promu.
Risques en gap conservés, quatre grandes pertes2026 recoupées avec les opens
SIP déjà archivés, aucune suppression de titre. Pas de rendement annuel de
capital, de marge/locate/dividendes historiques reconstitués ou de parité broker.
**115 tests passent**,19 nouveaux ;796 204 lignes,5 370 estimations scalaires et
58 préfixes vérifiés, audit `PASS_EXPLORATORY_ADAPTATION_ONLY`. Aucun SQL,
API fournisseur/LLM, nouvel entraînement ML, ordre ou changement de production.
[Sources, adaptation, résultats, coûts et limites](methodes_professionnelles_et_test_residuel_20261019.md).

## 2026-10-19 — TOP10 H10, première cassure intraday des bornes de J

**TERMINÉ / NÉGATIF SUR LE PÉRIMÈTRE QUALIFIÉ / PAS DE PROMOTION.** Nouveau GO
sur les barres 5m SIP déjà en base : TOP10 H10 figé à J, première clôture J+1
hors des bornes de J, entrée à la barre suivante, TP10/SL5, dix séances maximum,
sans trailing ou retournement. Pas la précédente confirmation quatre clôtures.
Snapshot SQL READ ONLY de650 036 barres ; aucune collecte ni écriture SQL.
2024 non testable faute d'intraday ; 1 504/2 500 fenêtres2025 et1 022/1 670
fenêtres2026 qualifiées (signaux jusqu'au1er septembre), sans remplacer les exclus.
2 022 cassures : **−0,906 % / −0,761 % nets moyens par trade**, gagnants
**32,12 % /31,94 %** en2025/2026. LONG **−0,199/−0,630 %**, SHORT
**−1,592/−0,901 %**. Sans chevauchement,248/186 occasions : **−0,493/−1,820 %**.
Contrôle toujours LONG aux mêmes heures **+0,422/+0,050 %**, sans preuve de
rentabilité robuste ; inversion de la cassure non validée non plus.
Gaps adverses conservés : stop5 % n'est pas une perte garantie à5 %, notamment
MP/SRPT, ouvertures recoupées avec les archives daily. Couverture partielle,
coûts hypothétiques, années déjà explorées, pas de rendement annuel de capital.
**96 tests passent**, dont22 nouveaux ; second calcul de13 140 lignes,
audit `PASS_EXPLORATORY_PARTIAL_COVERAGE`. V2 : même snapshot, corrections
techniques de contacts décimaux et d'horodatage intrabar, aucun rendement de
la politique cassure changé. Aucun modèle, batch, ordre ou configuration modifié.
[Règles, couverture, contrôles et résultats](oracle_top10_cassure_intraday_tp10_sl5_20261019.md).

## 2026-10-19 — Sortie première clôture pour départ raté, TOP10 LONG

**TERMINÉ / RÈGLE NON RETENUE / PAS DE PROMOTION.** Nouveau GO après audit des
états : MFE de séance d'entrée strictement<+2,202691127 % (borne2024 exacte),
sortie au prochain open seulement ; pas de nouvelle décision les soirs suivants.
Même TOP10 H10 confirmé quatre clôtures, entréeJ+3, TP10/SL5, dix séances sans
trailing. Les protections intraday et au prochain open restent prioritaires.
708 occasions identiques ; contrôle sortir tous les survivants après première
clôture, capital non réinvesti et adhésion indépendante figée sur le lifecycle
natif. Moyennes référence **+0,915/−0,756/−0,415 %** contre règle
**+0,747/−0,982/−0,470 %** (2024/2025/2026 jusqu'au1er septembre).
141 pertes atténuées mais81 gains amputés, dont40 gagnants devenus non positifs ;
les gains abandonnés compensent plus que les pertes évitées. Sans chevauchement,
écarts **+0,588/−0,176/+0,013 point** : pas d'amélioration transversale.
Contrôle de durée +0,033/−0,496/−0,710 %, également non robuste. La feature avait
déjà été choisie après observation des trois années : pas de holdout vierge,
ni de seuil réajusté sur ces résultats. Pas un rendement annuel de capital.
**157 tests passent**, 708 références reproduites et2 124 lignes vérifiées,
audit `PASS_EXPLORATORY_REPLAY_ONLY`. Aucun SQL/API/LLM, entraînement, ordre
ou changement de production ; essai clos sans nouvelle optimisation automatique.
[Règle, pertes évitées, gains sacrifiés et contrôles](oracle_top10_sortie_depart_rate_20261019.md).

## 2026-10-19 — Audit des états quotidiens TOP10 LONG avant nouveau KEEP/EXIT

**AUDIT TERMINÉ / PAS D'ENTRAÎNEMENT / PAS DE NOUVELLE POLITIQUE.** Même cohorte
Oracle H10 TOP10 confirmé jusqu'àJ+2, entréeJ+3, TP10/SL5, dix séances sans
trailing. 708 positions,536 avec1 835 clôtures observables ; les172 sorties de
séance d'entrée ne sont pas récupérables par une décision au close. Vingt
features prix/volume/SPY et état de position, deux cibles avantage de sortir au
prochain open contre conserver jusqu'à sortie native ou au plus trois séances,
sans annuler les protections. Poids1/position, contrôles sans chevauchement,
tertiledécouverte2024 purgée (777 états/190 positions), années2025/2026 déjà vues.
Un seul couple passe le screen descriptif initial : MFE observée<+2,203 %,
cible trois séances. AUC sans chevauchement0,730/0,679/0,548 ; avantages d'états
+1,540/+1,084/+0,625 points mais intervalles2025/2026 incluant zéro,21 positions
seulement en2026. Après première clôture, avantage −1,028/−2,428 points en2025/2026
sur15/4 positions ; contrôle d'âge exact négatif2025. Hypothèse faible de départ
raté, pas détection stable d'inversion. Volume, reculATR et trajectoires relatives
ne passent pas les contrôles transversaux. Pas de critère qualifié pour entraîner
un nouveau modèle maintenant, ni de PnL d'une politique de sortie calculé.
**145 tests passent**, 708 issues natives et1 835 labels vérifiés,93 contrôles
de préfixe, audit `PASS_EXPLORATORY_AUDIT_ONLY`. Aucun SQL/API/LLM, entraînement,
ordre ou changement de production. Suite uniquement après nouveau GO borné.
[États, critères, causalité et réserves du candidat](oracle_top10_suivi_quotidien_audit_20261019.md).

## 2026-10-19 — TOP10 confirmé, grille TP/SL fixes et trois variantes ATR20

**TERMINÉ / EXPLORATOIRE / PAS DE PROMOTION.** Même TOP10 H10 et confirmation
quatre clôtures J−1..J+2, entrée J+3, dix séances entrée comprise, pas de trailing.
16 profils fixes TP5/10/15/20 × SL3/5/7/10 et trois ATR20 (stop1/1,5/2×ATR,
SL borné3–10 %, TP=2×SL), ATR connu au closeJ+2 puis seuils fixés au fillJ+3.
Choix sur2024 uniquement, vérification2025/2026 sans réoptimisation ; ces années
restent historiquement déjà examinées, pas un holdout vierge.
Choix LONG2024 TP10/SL10 : **+1,699/−0,764/+0,161 %** par occasion
(2024/2025/2026 jusqu'au1er septembre), sans chevauchement
**+1,518/−0,390/−0,627 %**. ATR LONG1× **+1,070/−0,320/+0,089 %**,
1,5× **+0,524/−0,155/+0,441 %**, 2× **+0,717/−0,198/+0,693 %** ; sans
chevauchement tous négatifs2026. TP15/SL7 apparent **+0,840/+0,063/+0,013 %**
découvert rétrospectivement dans la grille, mais contrôle2026 −0,783 % : pas
de réglage robuste à promouvoir. Tous les profils SHORT et communs combinés
négatifs chaque année ; stops ATR plus larges aggravent les SHORT2026.
Choix commun2024 TP5/SL7 : −0,146/−0,882/−1,044 % ; choix par sens2024 combinés
+0,420/−1,017/−0,414 %. Taux gagnant accru ne suffit pas à la rentabilité.
6 690 couples identiques, aucun exclu par l'ATR, référenceTP10/SL5 reproduite
sur13 380 lignes ; **254 220 sorties vérifiées en scalaire**, **133 tests passent**,
audit `PASS_EXPLORATORY_ONLY`. Moyennes par occasion, pas rendements annuels
de capital. Aucun SQL, entraînement, API/LLM, ordre ou changement de production.
[Grille fixe/ATR, sélection2024, réserves et contrôles](oracle_top10_confirmation_audit_tp_sl_atr_20261019.md).

## 2026-10-19 — TOP10 H10, quatre clôtures jusqu'à J+2, entrée J+3, TP10/SL5

**TERMINÉ / EXPLORATOIRE / PAS DE PROMOTION.** Même TOP10 figé à J et mêmes
modèles H10 annuels que le test trois clôtures. LONG si C(J−1)<C(J)<C(J+1)<C(J+2),
SHORT si strictement décroissant, sinon abstention. Entrée openJ+3 après la
confirmation, dix séances entrée comprise, expiration closeJ+12, TP10/SL5,
sans trailing, mêmes frictions et gaps non plafonnés. Aucun réentraînement.
LONG **+0,915/−0,756/−0,415 %** par occasion en 2024/2025/2026 (signaux jusqu'au
1er septembre), gagnants **43,10/32,16/32,13 %** ; SHORT
**−1,296/−1,301/−2,034 %**, gagnants **31,07/28,29/23,40 %**.
Combiné **−0,396/−1,052/−1,159 %**, sans chevauchement
**−0,061/−0,690/−1,165 %**. Confirmation limitée à 22–24 % des occasions,
contre 48–52 % précédemment. Référence tous LONG avec même entréeJ+3
**+0,259/+0,358/+0,094 %**. Contrôle descriptif trois clôtures mais même entréeJ+3 :
combiné −0,404/−0,752/−0,537 %, pas de gain transversal de la quatrième clôture.
6 690 couples d'origine tous qualifiés ; **118 tests passent**, 6 690 confirmations
et 13 380 sorties vérifiées en scalaire, audit `PASS_EXPLORATORY_ONLY`.
Pas rendement annuel de capital ; prix/OST et PIT hérités restent réservés.
Aucun API/LLM, SQL, entraînement, ordre ou changement de production.
[Règle quatre clôtures, résultats et contrôles](oracle_top10_confirmation_quatre_seances_tp10_sl5_20261019.md).

## 2026-10-19 — TOP10 H10, confirmation trois clôtures J−1/J/J+1, TP10/SL5

**TERMINÉ / EXPLORATOIRE / PAS DE PROMOTION.** Périmètre précisé par
l'utilisateur : dix premiers scores du nouvel Oracle amplitude H10 à J, pas
TOP20 %. LONG si clôtures ajustées J−1<J<J+1, SHORT si strictement décroissantes,
sinon abstention. Entrée openJ+2 après confirmation ; dix séances entrée comprise,
expiration closeJ+11, TP10/SL5 sans trailing. Référence mêmes titres/entrée/risque,
sans confirmation ; mêmes frais et gaps non plafonnés. 2024/2025 et signaux2026
jusqu'au1er septembre, sans reclassement/remplacement par le futur.
LONG confirmés **+0,046/−0,679/−0,097 %** par occasion,
**37,31/32,22/34,90 %** gagnants ; SHORT **−1,208/−1,107/−0,936 %**,
**30,82/30,10/30,51 %** gagnants. Sens combinés **−0,669/−0,904/−0,500 %**.
Référence tous LONG sans filtre **+0,110/+0,232/+0,127 %** ; confirmation de sens
moins bonne que tous LONG sur les mêmes couples confirmés. Sans chevauchement,
combiné −0,381/−0,630/+0,072 % : pas de résultat transversal.
6 690 couples, tous qualifiés, 48–52 % confirmés ; stop5 dépassable par gap.
**105 tests passent**, 13 380 issues vérifiées par calcul scalaire ; audit
`PASS_EXPLORATORY_ONLY`. Pas rendement annuel de capital, pas nouveau modèle
directionnel. Aucun entraînement, API/LLM, SQL ou changement de production.
[Règles, résultats LONG/SHORT, contrôles et risques](oracle_top10_confirmation_trois_seances_tp10_sl5_20261019.md).

## 2026-10-19 — Prix suspects puis véritables modèles parcours H10 contre H20

**TERMINÉ / SIX MODÈLES DE RECHERCHE / PAS DE PROMOTION.** Qualification bornée
des ruptures KLAC/DD/MLI/SBS : 22 lectures SIP archivées, 3 420 lignes normalisées
dans une copie seulement ; base DD/Qnity et TOELY réservées, features après
rupture exclues sans supprimer globalement les symboles. Sensibilité des anciens
LONG TOP20 % filtrés inchangée ; pas de correction SQL ni de preuve absolue
indépendante pour les 711 anciennes lignes DD remises à l'échelle uniforme.
Deux modèles d'amplitude dédiés H10/H20 par année 2024/2025/2026, CatBoost figé,
mêmes 172 features, mêmes lignes, 504 dates train/126 validation et embargo21.
TOP20 % prédit avant qualité future ; TP10/SL10, LONG et SHORT séparés,
durées10 et20 pour séparer effet modèle et effet durée. Ce n'est pas un nouveau
classifieur de direction ou une reproduction des anciens scores annuels.
LONG durée10 H10 : **+0,054/+0,425/+0,112 %**, H20
**+0,078/+0,400/+0,083 %** par occasion (2024/2025/2026 au 1er septembre).
Durée20 H10 : +0,196/+0,551/+0,112 %, H20 +0,222/+0,510/+0,062 %.
SHORT moyens tous négatifs. TOP20 % communs à 95,1–95,6 % ; précision vrai TOP20 %
d'amplitude environ46–50 % pour les deux modèles, sans gain directionnel robuste.
Supplément LONG face à tous les titres observables non confirmé dans les trois
années ; faibles différences H10/H20 changent de signe après2024. Couverture
exécution ≥98,9 %, mais précision amplitude2026 seulement87,7 % des sélections
qualifiées pour le vrai H20 (vingt dates sous le seuil de couverture95 %),
sans remplacement des manquants. Moyennes après frictions hypothétiques,
pas des rendements annuels de capital ou une décision live.
**91 tests passent**, audit `PASS_EXPLORATORY_ONLY` ; modèles `serving_ready:false`.
Aucun SQL/ordre/LLM, changement de modèle, batch ou configuration de production.
[Prix, protocole, résultats, couvertures et contrôles](oracle_h10_h20_prix_et_comparaison_20261019.md).

## 2026-10-19 — Même Oracle H20, sorties H5/H10/H20 sans réentraînement

**TERMINÉ / EXPLORATOIRE / PAS DE PROMOTION / RÉSERVE PRIX.** GO pour comparer
la durée avant un éventuel nouveau modèle. Deux périmètres : TOP20 % Oracle et
univers tradable complet (1 790 titres) ; mêmes couples 2025–2026 et adhésions
H20 historiques par titre/sens figées, TP10/SL10 et TP10 sans SL. Entrée open J+1,
sortie close-N si aucun seuil, N=5/10/20 ; mêmes frais et gaps/collisions. Contrôle
sans chevauchement conserve les mêmes épisodes espacés sur vingt séances.
LONG TOP20 % SL10 : H5 +0,34/−0,19 %, H10 +0,92/−0,41 %, H20 +1,25/−0,26 %
(2025/2026). Sans SL : H5 +0,75/+0,13 %, H10 +1,66/+0,52 %, H20 +3,11/+1,10 %.
Univers complet LONG SL10 : H5 −0,03/−0,04 %, H10 +0,18/+0,03 %, H20 +0,30/+0,28 %.
SHORT filtrés restent négatifs aux trois durées ; pas de choix LONG/SHORT stable.
Sans chevauchement TOP20 % LONG sans SL, H10 +2,41/+0,81 % contre H20
+3,69/+0,36 % : pas d'horizon dominant transversal. Direction terminale LONG du
filtre sans SL en 2026 : 49,50 % à H5, 49,35 % à H10, 50,77 % à H20 ; distincte du
taux gagnant avec TP. Durée courte limite certaines pertes mais coupe des profits.
Moyennes par occasion après frictions supposées, pas des rendements annuels de
capital ; capital recyclé et réentrées H5 supplémentaires non simulés.
83 tests passent ; parité exacte H20 sur 2 964 136 lignes et audit des douze
combinaisons. Aucun SQL/API/LLM, entraînement, changement modèle/production ou
ordre. Aucun Oracle H10 dédié testé ; ne pas confondre cette comparaison de sortie
avec l'apprentissage d'une nouvelle cible ou une preuve d'impossibilité à H10.
[Résultats, conventions, risques et contrôles](oracle_comparaison_detention_h5_h10_h20_20261019.md).

## 2026-10-19 — TOP20 % Oracle contre univers complet : TP10/SL10 et TP10 sans SL

**DEUX PÉRIMÈTRES TERMINÉS / EXPLORATOIRE / RÉSERVE PRIX / PAS DE PROMOTION.**
TOP20 % des scores Oracle prédits, et non vingt titres ou TOP10 ; score DESC,
symbole ASC, `ceil(0,20 × N scorés)`, classement avant qualité future, sans
remplacement. 350–358 titres par séance, univers complet 1 790 titres. Modèles
annuels parcours CatBoost 437ed1/102eca/bc35a7 ; scores SQL existants et lineage
lus en transaction SELECT-only, rangs archivés reproduits sur les 689 séances.
2024 historique ; évaluations 2025–2026 matures jusqu'au 1er septembre 2026.
Filtre titre/sens causal inchangé, appris dans chaque périmètre et séparément
pour chaque protection ; références tous LONG/SHORT et contrôle filtre appris
sur l'univers complet puis intersecté TOP20 % fournis.
LONG TOP20 % filtrés SL10 : +1,25/−0,26 % par occasion, 58,58/50,30 % gagnantes.
Sans SL : +3,11/+1,10 %, 71,76/65,20 %, mais contrôle sans chevauchement
+3,69/+0,36 %, contre tous TOP20 % LONG +1,32/+1,29 % : supplément non confirmé
en 2026. Sens choisi combiné : SL10 −0,37/−0,83 %, sans SL −0,13/+0,06 % ;
sans chevauchement ce dernier devient −0,29/−1,42 %. Pas de signal stable.
Les résultats univers complet TP10 v2 sont réutilisés à l'identique et vérifiés.
Sans SL, baisses contraires >10 % avant barre de sortie dans au moins
34,53/47,11 % des LONG retenus ; pertes et prix/OST suspects restent réservés.
57 tests passent. Aucun nouvel entraînement, changement modèle/production,
appel fournisseur/LLM, écriture SQL ou ordre. Ce sont des moyennes nettes après
frictions hypothétiques, pas des rendements annuels de capital.
[Périmètres, résultats détaillés, risques et contrôles](oracle_top20pct_et_univers_complet_tp10_20261019.md).

## 2026-10-19 — Univers complet : TP10/SL10 et TP10 sans SL

**DEUX TESTS TERMINÉS / EXPLORATOIRES / RÉSERVE PRIX / PAS DE PROMOTION.**
Même 1 790 titres et mêmes fenêtres qualifiées que TP20/SL7. 2024 historique,
sélections mensuelles causales en 2025–2026, règles de confiance inchangées ;
labels et adhésions propres à chaque protection. « Juste TP10 » = sans SL,
expiration close20 incluant l'entrée J+1, sans trailing ni moteur de marge réel.
LONG TP10/SL10 : 52,56/53,01 % d'occasions gagnantes, moyennes nettes
+0,30/+0,28 %. LONG sans SL : 58,89/61,18 %, +0,87/+0,92 %. SHORT restent
négatifs ; sens choisi combiné : −0,69/−0,54 % avec SL10, −0,60/−0,28 % sans SL.
Moyennes par occasion après frictions hypothétiques, pas rendements annuels
de portefeuille. Contrôles sans chevauchement et ancienne sélection figée inclus.
Supplément LONG face à tous LONG incertain dans les deux années ; pertes et
mouvements contraires plus grands sans SL. Second semestre 2026 LONG négatif.
Croisement secondaire TOP10, sans SL, LONG : 454/661 occasions, 73,57/80,94 %
gagnantes, +3,42/+4,50 % ; sans chevauchement +2,34/+2,41 %, pas de supplément
robuste du filtre face à tous TOP10 LONG (+3,18/+2,57 % sans chevauchement).
À conserver comme résultat exploratoire de sortie, pas preuve directionnelle
ou autorisation live sans SL. Prix/OST suspects hérités non corrigés.
50 tests passent ; v2 corrige les touches exactes à ±10 % (tolérance numérique
relative 1e−12), v1 conservé mais supplanté. Aucune modification de modèle,
donnée SQL, univers/batch de production, aucun API/LLM, entraînement ou ordre.
[Protocoles, chiffres LONG/SHORT, risques et contrôles](univers_tradable_tp10_sl10_et_sans_sl_20261019.md).

## 2026-10-19 — Univers tradable complet : confiance historique par titre/sens

**TERMINÉ SUR LES 1 790 TITRES / EXPLORATOIRE / RÉSERVE PRIX / PAS DE PROMOTION.**
Fichier `config/univers_batch/univers_filtred_tradable.txt`, aucun filtre Oracle
dans le test principal. 1 233 310 couples séance/titre examinés, 1 192 036
fenêtres qualifiées ; chaque titre couvert chaque année. Historique initial
2024 ; sélection mensuelle 2025–2026 avec les mêmes règles que le test TOP10 :
minimum huit fenêtres sans chevauchement, maturité avant sélection, Wilson90,
net positif/supérieur au global et stabilité des deux moitiés. TP20/SL7, mêmes
coûts hypothétiques, sans apprentissage d'un nouveau prédicteur.
525 titres distincts effectivement retenus, 77–226 qualifiés par mois.
LONG qualifiés : TP-first 17,14/16,75 % mais seulement 41,07/34,98 % d'occasions
positives, moyennes nettes +1,01/−0,04 % en 2025/2026. SHORT : −1,99/−1,53 %.
Sens choisi combiné : moyennes **−0,33/−0,58 % par occasion**, contrôles sans
chevauchement **−0,35/−0,44 %**. Pas des rendements annuels de portefeuille.
Croisement secondaire avec TOP10 original : 986/775 occasions, moyennes
−0,33/−1,45 %, pas d'avantage stable par rapport au TOP10 tous LONG.
96 lignes de pertes extrêmes sur douze symboles signalées, dont KLAC à échelles
apparemment incohérentes : prix/OST non indépendamment qualifiés, aucune
correction ou suppression SQL. Omission ex post des deux lignes extrêmes
sélectionnées en 2025 : moyenne combinée reste négative ; aucune en 2026.
Univers courant survivant, sélections multiples non corrigées, années déjà
explorées : pas d'univers définitif « titres faciles » démontré par cette règle.
31 tests passent ; parité sur 13 356 parcours TOP10 et 8 316 lignes avec coûts ;
empreintes et 1 790 parties vérifiées. Aucun SQL/API/LLM, entraînement, ordre,
changement d'univers, modèle, batch ou production.
[Périmètre complet, résultats, couverture et réserve prix](univers_tradable_complet_confiance_directionnelle_20261019.md).

## 2026-10-19 — TOP10 : univers de confiance causal par titre/sens

**TERMINÉ / EXPLORATOIRE / PAS D'UNIVERS PROMU.** 2024 historique initial,
sélection mensuelle 2025–2026 sur 504 séances antérieures ; maturité complète
strictement avant sélection, minimum huit fenêtres sans chevauchement par
titre/sens, borne Wilson90 TP supérieure au global passé, moyenne nette
positive/supérieure au global et stabilité des deux moitiés historiques.
TP20/SL7 inchangés, frictions hypothétiques et emprunt SHORT ; pas de nouveau
prédicteur directionnel ni GPT. Aucun remplacement hors des dix rangs Oracle.
2025 : 158 occasions retenues (LONG MXL/APP, SHORT TXG/GPRE), TP-first 36,08 %,
moyenne nette par occasion +2,59 % ; mais seulement quinze fenêtres sans
chevauchement, TP 3/15 et moyenne −2,82 %. Second semestre : dix-sept occasions,
zéro TP, moyenne −7,14 %. 2026 : 56 occasions MXL LONG seules, TP 35,71 %, moyenne
+2,40 % ; seulement cinq fenêtres, trois TP. Pas de généralisation diversifiée ;
2026 équivaut à toujours LONG sur MXL. Couverture 6,32/3,38 % des occasions,
majorité des autres titres insuffisamment documentés, pas jugés « mauvais ».
Différences appariées 2025 incertaines ; années déjà explorées, pas de holdout
nouveau. Moyennes par occasion, **pas rendements de portefeuille**.
23 tests passent ; deux calculs mêmes adhésions/sélections ; aucune connexion
SQL/API/LLM, aucun entraînement, ordre, modification d'univers/modèle/batch.
[Protocole, contrôles de chevauchement et résultats](top10_univers_confiance_par_titre_20261019.md).

## 2026-10-19 — TOP10 Oracle : liquidité, gaps et parcours TP20/SL7

**TERMINÉ / EXPLORATOIRE / PAS DE FILTRE PROMU.** Trois modèles annuels parcours
du 14 octobre, dix rangs originaux ; 6 678 occasions matures, LONG et SHORT
séparément, sans modèle directionnel ni GPT. Entrée J+1 open, vingt séances
incluant l'entrée, TP20/SL7 fixes, collisions OHLC stop-first et gaps au prix
d'ouverture. Pas un portefeuille ni une mesure de rendement économique.
Filtre figé ADV20 ≥20 M$ + max gap absolu20 <7 % : taux TP-first LONG par date
21,39→21,12 % / 29,84→29,86 % / 27,03→26,71 % en 2024/2025/2026 ; ne conserve
que 35,00 / 32,32 / 38,72 % des occasions. SHORT : 11,67→12,30 % /
14,32→14,48 % / 18,06→18,59 %, mais intervalles appariés du combiné incluant
zéro, effets individuels instables. Parmi les LONG finalement haussiers,
37,52 / 41,15 / 52,07 % avaient été stoppés avant TP. Observation future,
pas signal causal d'entrée ni justification d'élargir le stop.
Capitalisation small/mid/large non testable proprement : aucun snapshot
admissible avant les occasions matures ; pas de substitution par les valeurs
actuelles. 2026 mature jusqu'au 1er septembre, observation jusqu'au 30 septembre.
22 tests passent ; SQL lecture seule pour l'export borné, aucun API/LLM,
entraînement, ordre, changement de modèle/batch ou écriture SQL.
[Protocole, couverture et résultats](top10_liquidite_gaps_parcours_tp20_sl7_20261019.md).

## 2026-10-19 — TOP10 Oracle parcours tous SHORT, TP20/SL7

**CALCULS TERMINÉS / EXPLORATOIRE / RÉSERVE RÉGIME 2025 — aucune promotion.**
Trois modèles annuels parcours CatBoost du 14 octobre, univers courant 1 790 ;
dix rangs d'amplitude originaux, pas de tête SHORT ni GPT, aucun entraînement.
Capital 4 000 USD par cohorte, levier d'entrée ≤2, TP20/SL7 au fill, trailing OFF,
expiration à l'open après vingt séances détenues, quantités entières et contrôles
portefeuille natifs. Emprunt hypothétique 0,3 %/an ; indemnisation des dividendes
non exhaustive, shortabilité historique non certifiée.
2024 : **−29,29 %, 2 828,29 $, DD −38,33 %, 31 gagnants/78 perdants** (queue
d'expiration jusqu'au 03/02/2025 ; au 31/12 : −27,47 %). 2025 : **+8,20 %,
4 328,16 $, DD −19,28 %, 9/16**, mais seulement 25 entrées jusqu'à mars :
177 séances NORMAL avec quota SHORT nul, transition défensive incapable de
sortir avec compteurs de calme/sortie transmis à zéro. **Pas un résultat continu
2025 validé** ; aucune correction du moteur appliquée. 2026 au 30/09 :
**−35,57 %, 2 577,06 $, DD −42,57 %, 25/67**, quatre positions ouvertes valorisées.
Expositions moyennes 0,82× / 0,19× / 0,44×. 504 empreintes revérifiées, deux
replays reproduisent les mêmes equity/trades/DD ; 18 tests préalables passent.
Pas d'API/LLM, SQL, broker, changement de modèle ou de batch de production.
[Protocole, chiffres et anomalie de régime](oracle_top10_short_tp20_sl7_20261019.md).

## 2026-10-19 — premier bilan TOP10 Oracle et consensus collecté le 11 octobre

**DESCRIPTIF / H20 NON MATURE — aucune promotion.** Classement du vendredi
9 octobre repris du run archivé (le 11 était dimanche), ancien modèle
`model-factory-20261003082853-e98332`, dix rangs originaux sans sélection GPT.
Consensus du 11 reçu avant l'ouverture du 12, prix observés jusqu'au 16 : cinq
séances. EPS J−7 amélioré : une hausse sur cinq ; dégradé : une baisse sur trois.
Concordance signe/cours 2/8 ; solde des révisions 30 j : 2/9. Neutres exclus,
aucun seuil optimisé. Pas un verdict définitif sur le consensus, ni une mesure
de l'exactitude de l'EPS réalisé, ni une validation D1/D10. Réserves fiscales/
unités maintenues ; compteur baisses 7 j absent des dix payloads, non imputé.
Hauts/bas du parcours conservés, H20 au 6 novembre ; archive et prix de référence
contrôlés. Source prix unique, SPY/opérations sur titres connus examinés.
Aucun API/LLM, SQL, modèle, batch ou ordre modifié ; 11 tests ciblés passent.
[Bilan et prix par titre](oracle_top10_consensus_11oct2026_premier_bilan.md).

## 2026-10-19 — contexte LLM frais : calendrier, SEC, prix/volume et fondamentaux

**Livraison technique, pas une validation D1/D10.** Protocole v7 pour les futures
analyses GPT/DeepSeek, local/Web : limites de réception/publication propres à
chaque famille, dernier cours de séance clôturée obligatoire, extraits bornés,
preuves provisoires distinguées des sources directionnelles recevables. SEC :
CIK/URL/hash/fin de collecte, retrait des en-têtes SGML et extraction EX-99 utile.
Pas de tables brutes, pas de promotion SQL des consensus/news non qualifiés.
DeepSeek exclut les pages périmées/non datées avant analyse ; GPT Web impose
le filtre dans le prompt puis au contrôle de réponse. Archives v4/v5/v6 préservées.
Aperçu en base, lecture seule, sélection archivée de dix titres du 16 octobre :
10 calendriers/prix, consensus provisoire, 48 news sur neuf titres, un dépôt SEC
recevable (FMC), zéro fondamental passant tous les critères sur ce périmètre.
Aucun appel LLM/fournisseur payant, entraînement, ordre ou écriture SQL.
**802 tests passent**, dont 53 contrôles v7 dédiés ; aucune performance
économique ou amélioration directionnelle revendiquée.
[Contrat, réglages et bilan](llm_preuves_fraiches_20261019.md).

## 2026-10-19 — DeepSeek Web natif, sans relais GPT

**Livraison technique, pas une validation directionnelle.** Pour les nouvelles
analyses `provider: deepseek` / `analysis_mode: web_search`, Search/Fetch DeepSeek
remplace la recherche OpenAI ; analyse par le modèle DeepSeek configuré, même
consensus local et même objectif de tendance LONG/SHORT/ABSTAIN. Clé DeepSeek seule,
appels Web bornés, aucun fallback GPT ni retry payant automatique. Requêtes,
réponses, dates et consommation archivées dans les tables LLM existantes ; URL
inventées et dates modifiées rejetées. Anciens runs hybrides v4/v5 revalidables,
pas réécrits ni renvoyés aux API. GPT Web et les deux modes locaux conservés.
Configuration actuelle GPT/local non changée. **749 tests de régression passent**,
dont les contrôles de relecture v5/v6 et du préflight sans OpenAI.
Tests simulés uniquement : aucun
appel fournisseur payant, ordre, modèle ou donnée SQL de production modifié.
[Fonctionnement et réglages](llm_modes_consensus.md#recherche-native-deepseek--19-octobre-2026).

## 2026-10-18 — anciens avantages et complémentarité sur le TOP10 Oracle parcours

**TERMINÉ / `NO_STABLE_TOP10_COMPLEMENTARITY` — aucune promotion.**
Réévaluation locale des anciens scores/règles : dix bras plus douze scores E23
descriptifs, six combinaisons figées, trois retenus parmi les dix originaux.
1 049 dates 2022–2026, dont 1 027 complètes / 3 081 sélections comparables.
D10 parcours seul : D10 **30,57 %**, D1 **23,79 %** ; combinaison équipondérée
avec anti-D1 CatBoost : **31,61 % / 22,07 %**, contre **29,11 % / 25,61 %**
pour les trois premiers Oracle. Petit gain moyen, dégradation des deux critères
en 2024 ; zéro recette passe les gates. Confirmation 2023–2026 : +0,51 point
D10, −1,67 point D1 ; p Holm 1,000 / 0,936. Momentum/ATR n'ajoute pas de gain
stable. E17 seulement 85 dates complètes, inconclusif sur toute la période.
E23 : 42 dates complètes seulement, population filtrée sur labels futurs,
descriptif interdit comme entrée de recette ; 18 archives OOF absentes non
recréées. Aucune conclusion globale contre tous les anciens modèles.
Références à effectif égal, couverture/PIT distingués ; sources bloquées non
restaurées. Aucun entraînement, SQL, fournisseur/LLM, ordre, PnL ou modèle servi
modifié ; 87 tests ciblés passent et empreintes revérifiées. Dossier v2 de
référence, v1 conservé (sélections identiques, correction Holm renforcée).
Pas de nouveau holdout indépendant, pas de performance économique démontrée.
[Protocole et bilan](complementarite_anciens_signaux_top10_20261018.md).

## 2026-10-18 — TOP10, CatBoost trois classes et score P(D10)−P(D1)

**TERMINÉ / `NO_STABLE_CATBOOST_TOP10_DIRECTION` — aucune promotion.** Un seul réglage CatBoost MultiClass figé
(profondeur 3, 200 itérations, L2 10), 24 features J/variations 5–10 séances,
train/test sur les dix candidats Oracle causaux uniquement. D1, D2–D9 et D10
présents ; score de classement P(D10)−P(D1). Témoin logistique aux mêmes trois
classes pour isoler le non-linéaire, ancienne logistique D10/rest reproduite,
ordre Oracle conservé. Shortlist trois parmi dix, cinq/dix en sensibilités.
Périodes historiques déjà vues, couverture future contrôlée sur dates communes,
pas de SQL, fournisseur/LLM, ordre, PnL ou modèle servi modifié.
Même cohorte de 1 027 dates complètes / 3 081 sélections : CatBoost D10 **29,60 %**,
logistique trois classes **29,63 %**, ancien filtre D10 **30,57 %**, Oracle
**29,11 %**. D1 respectifs **23,47 / 23,56 / 23,79 / 25,61 %**. Amélioration
Brier3 contre logistique en confirmation (p Holm 0,036), pas de gain de
concentration D10 significatif/robuste ; validation 2022 échouée et zéro période
de confirmation passe tous les gates. Anciens scores reproduits à écart zéro,
cinq modèles sauvés/rechargés et probabilités reproduites ; 80 tests passent.
Pas de balayage de paramètres, nouveau backtest ou promotion après échec.
[Protocole et bilan](direction_top10_catboost_trois_classes_20261018.md).

## 2026-10-18 — apprentissage directionnel exclusivement TOP10 Oracle

**TERMINÉ / `NO_STABLE_TOP10_DIRECTION` — aucune promotion.** Nouveau GO et périmètre explicite : les dix
premiers scores Oracle seulement, au train comme au test ; la campagne
précédente apprenait sur TOP20 %. Six bras commun/secteur/hiérarchique × J ou
trajectoires 5/10 séances. D10/rest et D1/rest sont les tâches pratiques sur les
dix, déciles intermédiaires conservés ; D1/D10 seul reste secondaire théorique.
Shortlist de recherche figée à trois parmi dix, sensibilités cinq/dix ; comparaison
aux trois premiers Oracle originaux. Archives locales, zéro SQL/fournisseur/LLM,
aucun modèle servi, ordre ou batch modifié. Même période déjà observée,
secteurs actuels non PIT : pas un nouveau holdout indépendant.
19 300 couples TOP10, dont 10 490 en évaluation 2022–2026. Zéro des douze gates
pratiques passe. Global PATH D10/rest AUC 0,5072 ; secteur PATH 0,5125 ;
hiérarchie PATH 0,5102. Global PATH choisissant trois des dix : D10 moyens
30,52 % contre 29,12 % pour les trois premiers Oracle, D1 23,84 % contre
25,59 %. Effet surtout en 2025 ; 2022 se dégrade, 2026 augmente aussi D1.
Pas de choix de fenêtre/bras après résultat. Support titre limité ; aucun
modèle servi changé, 51 tests ciblés passent, quinze fichiers de prédictions
et toutes les dates d'apprentissage contrôlés, sources revérifiées.
[Protocole et bilan TOP10](direction_top10_seulement_20261018.md).

## 2026-10-18 — diagnostic hiérarchique D1/D10 secteur/titre et trajectoires

**TERMINÉ / `NO_STABLE_GROUP_STRUCTURE` — aucune promotion.** Protocole figé avant résultats : référence
commune contre corrections sectorielles régularisées et résidus par titre ;
photographie à J contre variations sur cinq/dix séances consécutives. Trois
tâches distinctes : D1/D10 théorique, D10/rest et D1/rest dans Oracle TOP20 %.
Déciles terminaux globaux H20, pas redéfinis par secteur ni confondus avec
le signe de l'excursion. Validation 2022, confirmations historiques 2023–2026.
Archives locales, anciens scores Oracle reproduits ; secteurs actuels non PIT
et années récentes déjà observées. Aucun modèle servi, batch, ordre ou table
modifié ; petites régressions uniquement diagnostiques. Aucun appel payant.
670 602 candidats historiques TOP20 %, dont 375 754 en évaluation 2022–2026.
D1/D10 : AUC quotidienne globale J 0,4908, globale trajectoires 0,4899,
secteur trajectoires 0,4859, hiérarchie trajectoires 0,4782. Petit effet D1/reste
hiérarchique (AUC 0,5263), mais Brier dégradé dans les cinq périodes ; aucun
des douze gates ne passe. 2023 partiel ; 2026 vingt dates inconnues pour
couverture des chemins <95 %, pas assimilées à des baisses. Scores Oracle
originaux reproduits à écart zéro ; empreintes revérifiées, 32 tests ciblés
passent. Aucun entraînement spécialisé supplémentaire justifié par ce test.
[Protocole, réserves et suivi](direction_hierarchique_secteur_titre_20261018.md).

## 2026-10-16 — janvier 2026, TOP10 Oracle et avis GPT archivés, parcours TP20/SL10

**Terminé et audité**, modèle parcours `model-factory-20261014113232-bc35a7`,
fold causal `2025-12-10` : 20 séances, 200 sélections, 28 titres, pas TOP10 %.
110 lots avec textes (409 articles distincts), dont 26 BULLISH, huit BEARISH,
71 ABSTAIN et cinq réponses invalides ; 90 autres sans texte admissible.
Snapshots SQL/cache exacts contrôlés et reparsés, zéro nouvel appel payant.

Entrée J+1, 20 séances, TP20/SL10, sans trailing. Tous les 200 chemins
journaliers qualifiés, fin jusqu'au 2 mars ; aucune ambiguïté journalière.
LONG : TOP10 complet 81/200 TP avant SL (**40,50 %**), avis haussiers 9/26
(**34,62 %**) ; stops 48,50 % contre 57,69 %. Terminal J20 moyen +7,33 %
contre −4,97 %, métrique distincte d'une sortie aux barrières ou d'un PnL.
SHORT secondaire sur les huit BEARISH : 1/8 TP (12,50 %), 6/8 stops, 1/8 timeout.

Comparaison par date avec avis haussiers : −7,78 points de taux TP. Forte
concentration COHR/LMND, douze des 26 avis ; aucune exclusion postérieure.
Pas d'amélioration démontrée sur ce mois, pas de règle contrariante promue.
Histoire news/LLM non PIT strict, univers courant, chemins chevauchants :
ni holdout indépendant ni portefeuille avec coûts/capital. 11 tests dédiés
passent, 400 chemins LONG/SHORT revérifiés offline. Aucun modèle, batch,
univers actif, ordre ou table modifié. Coût API supplémentaire nul.
[Bilan historique détaillé](news_oracle_top10_janvier_2026.md).

## 2026-10-16 — test descriptif news/prix 5m réellement calculé, pas de signal validé

Périmètre distinct du financement : 27 couples avec sujet rapproché, labels
qualitatifs figés avant extraction (12 favorables, trois défavorables, 12
mixtes/neutres). Aucun score FinBERT disponible sur ces couples au contrôle ;
pas d'inférence/API ni de score de confiance inventé. Prix Alpaca SIP déjà
présents, 5m raw, calendrier réel ; zéro collecte ou écriture SQL.

10 fenêtres complètes sur deux dates : cinq favorables, deux défavorables,
trois mixtes/neutres. Après 30 minutes : moyenne −0,5494 % pour les favorables
(3/5 hausses), +0,0503 % pour les défavorables (1/2 baisse), −0,5168 % pour les
mixtes/neutres. Cas affichés intégralement, avant/gap/après distingués ; variations
de cours, pas rendements de portefeuille. Quatre des cinq favorables montaient
déjà dans la fenêtre avant ; aucune causalité démontrée.

Lecture horaire postérieure explicitement marquée : trois favorables en séance
+0,2484 % après, deux hors séance −1,7461 %, sans validation d'un filtre horaire.
Panneau après réception réelle : zéro fenêtre complète ; les dix fenêtres de
publication finissaient avant réception. Tonalité rétrospective non disponible
alors. Ni gain prédictif/PnL, ni résultat généralisable à Oracle/H20/FinBERT.
Modèles, batchs, univers actifs et ordres inchangés.
[Résultats, cas et protocole](news_prix_descriptif_20261016.md).

## 2026-10-16 — clôture du corpus de financement présélectionné éligible

Quatre dernières lectures terminées ; **40/40 textes éligibles**, 73/73
associations présélectionnées examinées, plus les 20 témoins antérieurs :
60 textes distincts / 93 couples. Trois familles de reprises (IonQ, Iambic,
Bending Spoons) regroupent sept articles et 14 associations, pas 14 émissions
des tickers associés. Leurs émetteurs ne sont pas dans le fichier figé.

Registre final des 40 articles avec citations et disponibilités réelles.
BN préférentielles, GSK shelf de plans salariés, CWT dette, AEP/SNPS anciennes
levées : aucune promotion en nouveau financement primaire ordinaire qualifié.
BN reste un candidat préférentiel distinct, pas un événement déclaré neutre.
Nouveauté/histoire antérieure non certifiées ; liste d'événements entièrement
qualifiés pour l'expérience vide. Ni absence globale d'événements dans les
6 720 articles, ni backtest négatif, ni revue humaine indépendante.

Diagnostic figé clôturé, sans nouvel élargissement. Aucune collecte, API LLM,
lecture/écriture SQL, modèle, batch, univers actif ou ordre modifié pendant
cette étape. 69 tests ciblés passent. Les collectes quotidiennes existantes
restent inchangées ; pas d'entraînement ou de test financier lancé.
[Bilan final et référentiel](news_financement_cloture_corpus_20261016.md).

## 2026-10-16 — seconde revue bornée des news de financement, sans rendement

20 textes présélectionnés et 10 témoins nouveaux, sélection figée par empreinte,
un couple par texte, exclusion des textes du premier lot. Tous les corps lus :
zéro nouveau financement primaire entièrement qualifié pour le titre associé.
GSK : shelf ADS de plans salariés, pas cash levé prouvé ; CWT : dette, pas actions ;
offres IonQ/Iambic/Bending Spoons : autres émetteurs, hors fichier courant figé.
NICE : collision TSXV Ni-Co Energy, pas émission du titre US. Mapping contextuel
non assimilé à une erreur fournisseur ; aucune suppression de news.

Un financement de Bending Spoons dans un témoin non présélectionné expose une
limite de rappel des mots-clés, sans changement après coup des règles figées.
Réserve de réutilisation signalée pour deux notices MSCI, sans avis juridique
ni modification des batchs. Total des deux lots : 56 textes distincts, dont
36/40 présélectionnés éligibles ; quatre textes nouveaux restent non lus.

Lecture SQL uniquement : une fenêtre intraday complète (TSM, sans financement
qualifié), 23 manquantes/invalides, deux trop proches d'une limite de séance,
quatre futures au cutoff inchangé. Aucun rendement, API fournisseur/LLM,
écriture SQL, entraînement ou backtest. 64 tests ciblés passent.
[Bilan, preuves et limites](news_financement_seconde_revue_20261016.md).

## 2026-10-16 — rattrapage intraday ciblé réussi, pas encore de signal qualifié

Sur autorisation explicite, 15 titres du sous-univers de recherche téléchargés
en Alpaca SIP 5m, compte `default`, du 13 au 15 octobre inclus. Lot
`intraday-8e54e4efc373af722a2c` COMPLETED à 16h18:39 Paris ; 15/15 tranches,
zéro échec/vide/rejet. Contrôle SQL READ ONLY : 4 776 lignes réellement en
`stock_bars_intraday`, bon flux/marché/dates, zéro barre synthétique.

Les 30 couples d'origine comptent maintenant 10 fenêtres complètes (contre zéro),
14 encore incomplètes, une réserve d'ouverture et cinq futures à la borne
originale. Réception des barres non rétrodatée. Zéro événement nouveau entièrement
qualifié, donc pas de mesure directionnelle, entraînement ou backtest économique.
News, modèles, prix quotidiens, univers tradable et batchs inchangés ; seul le
sous-univers de recherche est créé. Le 16 reste hors de ce téléchargement.
[Bilan, SQL de contrôle et couverture](news_financement_identites_intraday_20261016.md).

## 2026-10-16 — suite identités et cause des trous intraday, sans expérience financière

Sur les 30 symboles déjà revus : dernières barres locales au 9 octobre pour 29,
aucune pour EADSY. Les trois plans intraday existants s'arrêtent au 10 octobre :
les annonces des 14–16 sont hors téléchargement, sans preuve d'une panne fournisseur.
Garde-fou de recherche : deux collisions explicites SUN/RGLD réservées, 25
ancrages à relire, trois sans ancre ; aucune approbation d'émetteur, même avec
une mention explicite US. Pas d'intégration aux collecteurs ni aux modèles.

Demande de rattrapage technique préparée pour 15 sujets rapprochés, Alpaca SIP
5m, 13–15 octobre, pas exécutée. Le 16 reste différé par la règle de fin avant
la date NY courante. Disponibilité réelle des news non rétrodatée ; ce lot ne
constitue pas un test économique exécutable. 80 tests de recherche passent.
Zéro téléchargement, API LLM, écriture SQL, modification de batch, entraînement
ou calcul de performance.
[Bilan et demande détaillée](news_financement_identites_intraday_20261016.md).

## 2026-10-16 — collecte news complète validée, revue financement et couverture intraday

Run final `eodhd_news_ingestion_sync-20261016121131-5ed4d540` COMPLETED :
1 790 checkpoints du cycle réussis, zéro anomalie d'intégrité dans les 6 558
mappings de ce passage ; compteurs SQL/fichier concordants. Dernier passage :
1 005 titres terminés + 785 SKIP, 3 568 versions brutes nouvelles, zéro échec.

Corpus figé sans troncature : 6 720 articles / 11 399 couples, export en quatre
partitions vérifiées. Revue stable sans sélection par prix : 20 cas et 10 témoins,
26 corps lus, citations exactes, aucun nouveau financement primaire entièrement
qualifié dans cet échantillon. Collisions SUN/RGLD entre marchés, rappels anciens,
liens annexes et autres émetteurs distingués. BN : émission préférentielle
identifiée, à qualifier séparément, pas assimilation à une émission ordinaire.
Pas de conclusion d'absence dans le corpus restant ni de revue humaine indépendante.

Intraday : zéro fenêtre complète ; 24 sans barres, une trop proche de l'ouverture,
cinq non achevées à la borne. L'ingestion quotidienne séparée est correctement
prise en compte ; le scoring hebdomadaire n'est pas réputé quotidien.
Disponibilité réelle conservée : rattrapage initial, pas historique de signal.
74 tests de recherche passent ; zéro appel fournisseur/LLM, entraînement,
rendement, backtest économique, écriture SQL ou ordre pendant cette validation.
[Bilan, preuves, limites et suite bornée](news_financement_validation_revue_20261016.md).

## 2026-10-16 — corrections opérationnelles Fed et reprises news, sans nouveau test financier

H15 : date annotée `2026 Oct 12*` désormais lue strictement, note conservée,
25 observations réelles vérifiées sans SQL ; valeurs absentes non imputées.
News EODHD : retries bornés configurables 3 × 30 s/page, titre lent isolé,
pause persistante 30 min après trois titres incomplets consécutifs, pas de
faux échecs pour les titres bloqués avant appel. Compteurs structurés préservés
en SQL/notifications. 406 tests ciblés passent. Les deux sondes réelles G/GABC
restent en timeout ; pas de collecte complète, entraînement, backtest ou ordre.
[Guide opérationnel et limites](../operations/eodhd_news_ingestion_sync.md).

## 2026-10-16 — premier run news finalisé FAILED, archives partielles conservées

Run `eodhd_news_ingestion_sync-20261015223851-cf9bbe96` terminé à 01h01 Paris,
22 min 48 s : 1 790 demandés, 668 terminés + 1 SKIP, 3 échecs et 1 118 non
parcourus. 3 496 occurrences reçues, 2 738 versions brutes nouvelles, 144 titres
sans article, 676 tentatives. Timeout HTTP G.US, puis circuit ouvert pour GABC
et GAIN ; pas un dépassement du plafond run/jour ou une nouvelle panne TLS.

Validation finale READ ONLY : compteurs SQL/fichier concordants ; 3 318 mappings
du run sans reçu non scellé/référence brute manquante/autre fournisseur. Données
partielles conservées en quarantaine, 671 checkpoints réussis dans le cycle
avec les trois smokes. **`FAILED_OR_INCOMPLETE_VALIDATION`**, pas un corpus global
ni une preuve de signal D1/D10. Lectures intermédiaires non promues.

Email accepté par SMTP/Telegram ERROR consignés par le launcher. Aucun nouveau
fetch, SQL write, modèle, scoring, backtest ou ordre pendant l'audit final ;
aucune relance ni modification de batch. Suivi arrêté après bilan, tâche
quotidienne inchangée. [Bilan final et reprise proposée](news_financement_premier_passage_20261016.md).

## 2026-10-16 — premier run news complet lancé, contrôle/revue intermédiaires

Continuation : passage manuel de `eodhd_news_ingestion_sync` sur 1 790 titres,
run `eodhd_news_ingestion_sync-20261015223851-cf9bbe96`, début 00h38 Paris.
**Encore en cours à la remise**, pas un succès final annoncé. Contrôle READ ONLY
à 00h43 : 125 terminés, 1 665 restants, 600 occurrences, 530 nouvelles versions,
20 titres sans article et zéro échec ; intégrité de 563 mappings du run sans
reçu non scellé/référence brute manquante. Compteurs SQL finalisés seulement à la fin.

Revue précoce bornée : cinq couples présélectionnés/deux textes sur une seule
IPO Iambic (IAM), associés à ABBV/NVDA/TAK. Émetteur différent, cinq réservés,
zéro signal qualifié pour ces titres ; IAM hors univers, pas ajouté. Pas une
revue indépendante ni une absence d'événement prouvée. Autres articles non revus.
Validateur final préparé, 64 tests recherche passent. Aucun modèle, scoring,
LLM ou ordre ; seuls les appels/écritures news du collecteur lancé continuent.
[Suivi, lectures et contrôle final](news_financement_premier_passage_20261016.md).

## 2026-10-16 — remédiation ingestion news quotidienne livrée, pas un signal

Transport EODHD corrigé via `common.verified_http` (Certifi + racines Windows,
certificat/hostname vérifiés), sans `verify=False` ni override global.
Page UTC filtrée vide avec suite conservée ; JSON d'erreur plus assimilé à zéro news.

Nouveau `eodhd_news_ingestion_sync` activé et tâche Windows installée, 20h30
Paris sept jours/semaine sur 1 790 titres du fichier tradable ; J−7/J, namespace
quotidien séparé, plafonds tentatives/durée, reprises et compteurs préservés.
Listes/horaires du pipeline US et scoring du vendredi inchangés.

Smoke réel CSCO/IRTC/WHD : 3 appels, 48 occurrences reçues, 46 articles soumis,
18 nouvelles versions brutes, 46 mappings versionnés et 64 reçus ajoutés ;
0 erreur. Reprise du même cycle : 3 SKIP, 0 appel/écriture news supplémentaire.
Contrôle : 73 raw versions, 101 map versions, 174 observations, aucune non scellée.
350 tests ciblés passent. Aucun FinBERT, GPT, modèle, rendement ou ordre.
Pas une qualification de toutes les news/identités ni de la première collecte
planifiée complète. [Contrat et preuves](../operations/eodhd_news_ingestion_sync.md).

## 2026-10-16 — émissions primaires + réaction intraday : faisabilité bloquée

GO qualification/collecte/couverture, sans entraînement ni comparaison financière.
Archives inchangées : 55 articles, 110 reçus confirmés, 112 couples dans l'univers
tradable courant. Requalification des mêmes neuf textes/13 couples : trois
présélections = un rappel SNPS 2025, **zéro nouvelle annonce primaire qualifiée**,
pas une preuve d'absence dans le marché. Revue du même assistant, non indépendante.

Barres 5m brutes, calendrier NYSE, fenêtres avant/après 30 min sans mélange
SIP/IEX : quatre couples complets (témoins, pas des événements qualifiés), 95
manquants/invalides, 13 trop proches des bornes de séance ; zéro fenêtre complète
parmi les présélections. Aucun rendement, label D1/D10 ou PnL calculé.

Cause opérationnelle constatée : étape 8 absente du lundi–jeudi dans config et
plans US récents, présente seulement vendredi. Checkpoints `news_ingested_at`
tous NULL, statuts success anciens non probants pour l'archive. Une seule sonde
HTTPS du transport ordinaire reproduit l'erreur de certificat ; le transport
système du pilote n'avait pas corrigé la production.

**`BLOCKED_DATA_FEASIBILITY`**, pas NO_GO directionnel. Rapport V2 après correction
de sérialisation d'un compteur MySQL ; V1 partielle conservée. Zéro SQL write,
GPT, modèle, ordre ou batch/config modifié. 81 tests ciblés passent.
[Preuves, limites et prochaine borne](news_financement_faisabilite_20261016.md).

## 2026-10-15 — news prospectives : pilote réel et lecture technique terminés

Famille conservée du protocole antérieur : annonces nouvelles de financement
primaire par émission d'actions. Nouveau dossier de recherche sur les seules
archives versionnées, univers tradable courant de 1 790 titres ; aucune sélection
par résultat futur. Dépistage vers revue, réserves d'identité/date/nouveauté,
citations exactes et montants littéraux ; pas de signal LONG/SHORT automatique.

Premières lectures : archives vides, rapports initiaux conservés. Continuation
bornée : problème TLS diagnostiqué, contexte système vérifié limité au pilote,
12 titres/12 tentatives EODHD maximum dans la reprise, une page par titre.
55 versions de texte, 55 mappings versionnés et 110 observations confirmées ;
checkpoints de production inchangés. Aucune disponibilité passée reconstruite.

Qualification V3 : 112 couples article/titre ; revue technique du même assistant
sur 13 couples/neuf textes. Seul texte présélectionné : rappel d'un financement
SNPS de 2025, également associé à ses concurrents. Confusions KEYS UK/US et
SO/SCCO dans les témoins. **Zéro nouvelle annonce qualifiée**, pas une absence
prouvée dans l'univers ni une seconde revue humaine indépendante.

73 tests ciblés passent. Appels EODHD et écritures news/archives limités au pilote,
zéro GPT payant, entraînement, ordre ou batch modifié. TLS des collectes ordinaires
reste à vérifier : le pilote ne modifie pas leur configuration.
Ce n'est pas un résultat financier : sentiment versionné, réaction prix et
comparaison TP20/SL10 restent hors de cette livraison.
[Fonctionnement, résultat et reprise](news_events_prospectifs_qualification_20261015.md).

## 2026-10-15 — projection hypothétique 70 % gagnants TP20/SL10

À la demande de l'utilisateur : projeter l'effet de70 % de trades LONG gagnants.
Simulation **synthétique, sans modèle ni historique**, séparée des expériences
échouées. Scénario principal suppose70 % de TP+20 % et30 % de SL−10 % sans gap,
4 000 USD au départ,25 % du capital courant par entrée, une position à la fois,
sans levier, coûts8bps/sens et réinvestissement.20/50/100 trades donnent
6 745/14 771/54 545 USD, **sans annualisation ni promesse de rendement**.
Sensibilité aux gains moyens plus faibles et aux pertes groupées :70 % de
réussite n'interdit pas un drawdown de53,73 % dans un stress de30 pertes
consécutives. Pas de parité native/live ou de preuve que70 % soit atteignable.
Six tests passent ; zéro SQL/API/apprentissage/ordre ou changement de production.
[Hypothèses, résultats et limites](projection_hypothetique_70pct_tp20_sl10_20261015.md).

## 2026-10-15 — point 2 terminé : filtre net TP15/SL7, NO_GO

Continuation autorisée : construire les cibles, vérifier la parité native et
entraîner un seul petit filtre si les gates de données passent. Oracle parcours
CatBoost inchangé, **20 premiers titres**, LONG TP15/SL7 sans trailing, expiration
open J+21, labels disponibles J+22. Pas de recherche de nouveaux paramètres.

25 200 candidats historiques conservés avant labels, 24 852 admissibles à J,
**20 875 labels connus** dans la v2. Cibles comptabilisées par les primitives
natives sur états isolés, coûts des deux notionnels et financement de référence
50 % à 6,5 % ACT/360. 24 sondes de ledger complet et préfixes sur 293 titres
vérifiés. Les cibles ne sont pas des PnL de portefeuille.

Incident technique documenté : v1 arrêtée par couverture validation **79,98008 %**
au lieu des 80 % fixés. Un rejet flottant de gap exact CUK 6,00 → 6,18 différait
du moteur natif. V2 séparée appelle la fonction native sur **tout** l'historique,
sans epsilon ni seuil modifié : cinq cas changent (trois gains, deux pertes),
25 195 lignes strictement identiques. Couverture validation corrigée à 80 % exacts.
V1/code/manifeste/verdict conservés ; aucune retouche à partir des signes futurs.

Fit 2018–2021 : **14 201** exemples, validation 2022 : **3 642**, contrôle 2023
partiel : **2 278**, après purge J+22. LightGBM profondeur3/sept feuilles,
maximum150/early stopping15, 24 features J, poids égaux par date ; itération
retenue **1**, aucun refit. Seuil 0,50 et autres gates inchangés.

| Mesure | Validation 2022 | Contrôle 2023 partiel |
| --- | ---: | ---: |
| AUC quotidienne moyenne | **0,4656** | **0,4772** |
| Brier filtre | 0,210225 | 0,257302 |
| Brier constant témoin | 0,210094 | 0,257355 |
| Candidats acceptés à 0,50 | **0 / 3 642** | **0 / 2 278** |

**`NO_GO_CONDITIONAL_NET_PROFIT_FILTER`.** AUC sous le gate 0,53, Brier non
amélioré en validation et aucune activité. Lift inconnu, pas « gain en cash ».
Ne pas abaisser le seuil ou inverser les scores après lecture de ces résultats.
Les 24 features varient dans le fit ; scores/cash/dates recontrôlés, pas un
diagnostic fondé seulement sur une erreur technique ou des inputs constants.

55 tests ciblés passent. Audit final du fit : 268 entrées/fichiers source et
quatre sorties vérifiées, scores reproduits et métriques recalculées. Un fit,
**zéro inférence récente ou backtest 2024–2026**, aucun SQL/API/GPT/ordre ou
changement de production. Modèle de recherche archivé, piste non promue.
[Bilan, parité, incident et résultats complets](oracle_path_profit_filter_tp15_sl7_resultats_20261015.md).

## 2026-10-15 — amendement du point 2 : TP15/SL7 avant tout apprentissage

Choix explicite de l'utilisateur : **TP +15 %, SL −7 %**, à la place de TP10/SL10.
Pas d'autre changement de TOP20, durée vingt séances, absence de trailing,
features, périodes, modèle auxiliaire ou seuil 0,50. Formule du budget risque
`0,4 × SL` conservée, donc 2,8 % avant gardes natives.
Témoin sans filtre et variante filtrée devront tous deux utiliser TP15/SL7 :
nouvelle baseline exigée, aucun capital/PnL TP10/SL10 recyclé comme ce témoin.

Version initiale et scores/prix conservés, nouveau protocole de recherche et
dossier `us_oracle_path_profit_filter/20261015-tp15-sl7-protocol-v1` séparés.
Zéro nouvelle cible, entraînement, replay, accès SQL/API/courtier ou changement
de production. La population est réutilisable, pas les anciens outcomes.
Préparation exécutée, statut `PREPARED_NOT_TRAINED` ; 22 tests ciblés passent,
empreintes recontrôlées et paramètres parent TP10/SL10 conservés.
[Protocole actif TP15/SL7](oracle_path_profit_filter_tp15_sl7_20261015.md).

## 2026-10-15 — point 2 : filtre net après Oracle parcours, préparation sans entraînement

Version initiale TP10/SL10, remplacée pour la suite par l'amendement TP15/SL7
ci-dessus ; aucun des anciens résultats n'est réécrit.

**Audit/protocole terminés, pas un nouveau résultat ML.** Le principe de prédire
la rentabilité nette d'un trade après Oracle existait déjà dans E3-A et le
challenger d'entrée du 13 octobre, expirations positives incluses. Verdict
`PARTIAL_DUPLICATE_BOUNDED_REPLICATION_ONLY` : pas une nouvelle famille de signal.
Différence bornée proposée : Oracle parcours CatBoost actuel, **20 premiers
titres**, filtre LONG TP10/SL10, un seul petit LightGBM, seuil fixé 0,50.

Dix caches OOF observables contrôlés, 2 152 562 scores, reproduction des anciens
scores CatBoost avec écart maximal zéro. Population reconstruite **avant futurs
labels** : 25 200 candidats, 1 260 séances, 293 titres, juillet 2018–juillet 2023.
72 tranches de prix / 3 409 276 lignes vérifiées par empreintes. Modèles annuels
`437ed1` / `102eca` / `bc35a7` et 13 780 candidats récents contrôlés ; pas de
réentraînement ni de sélection des candidats sur leur rendement futur.

Protocole : entrée prochain open, TP10/SL10, sans trailing, expiration open J+21,
labels disponibles J+22, 24 features à J, fit 2018–2021, validation 2022 et contrôle
2023 purgés. 2024–2026 déjà explorés, jamais présentés comme holdout vierge.
Cible standardisée nette de coûts natifs et financement de référence, **pas**
le PnL exact du futur portefeuille. Parité du labeler et couverture à qualifier
avant fit ; anciens résultats TOP5/60 séances non recyclés comme nouvelles cibles.
Gates préparés et arrêt si échec, sans seuil retouché sur les pertes récentes.

Dossier `us_oracle_path_profit_filter/20261015-protocol-v1`, statut
`PREPARED_NOT_TRAINED` : zéro entraînement, label calculé, replay économique,
appel API/SQL/courtier ou changement de production. Prochaine étape sur nouveau
GO : cibles/parité native, features J, couverture et purge, puis éventuel fit.
31 tests ciblés passent ; contrôle final séparé des 235 entrées et cinq sorties,
population sans label futur, bornes/ordre vérifiés. Pas de parité de nouvelles
cibles revendiquée : elles ne sont pas encore implémentées.
[Audit des doublons, inventaire et protocole](oracle_path_profit_filter_tp10_sl10_20261015.md).

## 2026-10-15 — contrôles LONG TP10/SL10 appariés : avantage de l'inversion non stable

GO point 1 : comparer achats des avis BEARISH, achats des avis BULLISH et TOP20
entier sans filtre, **tous LONG TP10/SL10**, mêmes modèles annuels
`437ed1` / `102eca` / `bc35a7`, mêmes prix, risque, coûts et financement.
Aucun seuil de confiance ajouté. 4 000 USD par an, levier maximal x2, sans
trailing, entrée prochain open, expiration vingt séances, pas de renforcement.
734/913 avis valides bruts, 732/911 admissibles à J ; le témoin entier conserve
aussi avis inconnus/invalides/ABSTAIN. Neuf cas : trois BEARISH repris après
vérification, **six nouveaux témoins**, aucun nouvel appel GPT.

| Année | BEARISH LONG | BULLISH LONG | TOP20 entier LONG |
| --- | ---: | ---: | ---: |
| 2024 | +55,88 % | −26,04 % | −17,24 % |
| 2025 | +20,80 % | −2,35 % | +14,66 % |
| 2026 au 30/09 | −18,82 % | −14,04 % | −19,67 % |

Bornes civiles avec positions ouvertes valorisées. DD, dans le même ordre :
2024 −16,48/−30,08/−40,16 % ; 2025 −28,24/−29,40/−34,37 % ;
2026 −31,98/−28,77/−34,93 %. Après fermeture des cohortes anciennes :
2024 +62,04/−26,04/−7,40 % ; 2025 +20,89/+2,95/+26,04 %.
L'avantage civil 2025 de l'inversion contre le témoin entier disparaît après
la queue : **−5,15 points** ; 2026, avantage de seulement +0,84 point contre
TOP20 entier, mais −4,78 points contre BULLISH et perte absolue importante.

Achats 294/289/560 ; clôturées 292/287/552 ; gagnantes/perdantes
161/131,155/132,299/253, taux gagnants 55,14/54,01/54,17 %.
Deux/deux/huit positions encore ouvertes en 2026. Exposition non appariée :
2026 brut moyen/equity 0,385/0,569/0,883 ; pas de preuve d'alpha à risque égal.
**Conclusion : intérêt rétrospectif surtout en 2024, pas d'inversion GPT robuste
à promouvoir.** Les années et l'hypothèse ont déjà été examinées, news/LLM et
macro non certifiés PIT, secteurs actuels, dividendes/marge incomplets.

Neuf cas terminés sans échec économique, audités quotidiennement ; 16 tests
ciblés passent. Premier lancement bloqué avant simulation par des conversions
LF/CRLF Python : équivalence SHA256 prouvée et archivée, sans modification des
anciens manifestes ni tolérance pour un changement de contenu/configuration.
Zéro entraînement, écriture SQL, ordre courtier ou modification de production.
[Protocole, capitaux, queues, exposition et bilan](news_gpt_comparaison_long_tp10_sl10.md).

## 2026-10-15 — inversion des 734 avis BEARISH en achats LONG TP10/SL10

Demande explicite : acheter en LONG les avis GPT baissiers valides, sans seuil
de confiance ajouté. Modèles annuels `437ed1` / `102eca` / `bc35a7`, même TOP20
figé et mêmes réponses archivées. **734 avis**, 732 admissibles à J avant risque ;
pas de remplacement hors TOP20, priorité au score Oracle original.

Trois portefeuilles : 4 000 USD réinitialisés annuellement, levier d'entrée <=2,
cap de position 40 % avant gardes, budget risque `0,4 x SL`, entrée à l'open
suivant, **TP10/SL10**, sans trailing, expiration à l'open après vingt séances.
Régimes, risque, coûts et financement natifs conservés ; LONG fractionnaire
possible, aucun frais d'emprunt SHORT.

| Année | Capital à fin d'année / 30 septembre 2026 | Rendement civil | DD civil | Achats | Gagnantes / perdantes de cohorte clôturée |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2024 | 6 235,36 USD | +55,88 % | −16,48 % | 82 | 48 / 34 |
| 2025 | 4 832,07 USD | +20,80 % | −28,24 % | 130 | 75 / 55 |
| 2026 au 30/09 | 3 247,12 USD | −18,82 % | −31,98 % | 82 | 38 / 42 |

Taux gagnants des cohortes : **58,54 % / 57,69 % / 47,50 %**. Les cohortes
2024/2025 incluent leurs sorties de début d'année suivante, sans nouvelle décision :
capitaux après fermeture **6 481,76 / 4 835,69 USD**, soit +62,04 / +20,89 %.
En 2026, deux positions APP/FICO restent ouvertes, latent −63,87 USD inclus.
Total : 294 achats, 292 clôturées, **161 gagnantes / 131 perdantes**,
soit **55,14 % / 44,86 %** ; aucune addition trompeuse des rendements annuels.

**Conclusion : positif en 2024/2025, perdant en 2026 ; avantage stable non démontré.**
Hypothèse postérieure aux pertes déjà observées. Pas de témoin LONG aux mêmes
TP10/SL10 dans ce périmètre initial ; les témoins ont depuis été évalués dans
la comparaison appariée du 15 octobre ci-dessus. L'écart avec les anciens SHORT
TP20/SL5 n'isole pas l'effet de l'inversion. News/LLM non certifiés PIT, secteurs actuels, dividendes et marge
non entièrement qualifiés : recherche uniquement, pas de promotion live.

Trois cas terminés sans échec, audit journalier des comptes/protections/entrées
passé, 27 tests ciblés réussis. Zéro nouvel appel GPT, entraînement, écriture SQL,
ordre courtier ou modification du moteur partagé et de la configuration.
[Protocole, résultats et réserves](news_gpt_baissiers_achat_long_tp10_sl10.md).

## 2026-10-15 — confiance GPT et LONG >=0,90 TP20/SL10 : clôturée, non concluante

**Statut : expérience terminée et archivée ; variante non retenue pour le live.**
Aucun avantage suffisamment stable démontré. Ce bilan porte sur ce filtre et
ces protections, pas sur l'inutilité de toutes les informations des news.

Comparaison par tranche à **TP20/SL5 inchangé** : 335 positions LONG et 167 SHORT
clôturées (SHORT autorisé aussi en régime normal uniquement dans la recherche).
Jambes regroupées, positions ouvertes exclues, cinq tranches figées et aucun
balayage de seuils. Au seuil >=0,90 :

- LONG : 16/65 gagnantes, **24,62 %**, PnL −262,57 USD ; sous 0,90 : 74/270,
  **27,41 %**, +3 061,67 USD ;
- SHORT : 13/67 gagnantes, **19,40 %**, PnL −692,55 USD ; sous 0,90 : 25/100,
  **25,00 %**, +476,95 USD.

PnL net de frais de transaction/emprunt, financement non attribué aux positions.
La confiance haute améliore le taux gagnant en 2026, pas en 2024/2025 : aucune
progression stable ni calibration. Groupe >=0,95 : seulement 11 LONG / 25 SHORT.
Attribution descriptive des exécutés, pas portefeuilles de tranches à capital égal.

Test distinct demandé : **LONG uniquement, avis BULLISH/VALID et confiance
>=0,90, TP +20 % / SL −10 %**, modèles annuels `437ed1` / `102eca` / `bc35a7`.
163 avis retenus (25/53/85), puis 74 achats après risque/exécution. Départ de
4 000 USD indépendant chaque année, levier d'entrée maximal x2, sans trailing,
expiration à l'open après vingt séances ; coûts, financement et régimes natifs.

| Année | Capital final civil | Rendement | DD maximal civil | Gagnantes / perdantes clôturées | Taux gagnant |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2024 | 3 226,05 USD | −19,35 % | −25,06 % | 2 / 10 | 16,67 % |
| 2025 | 4 019,75 USD | +0,49 % | −18,55 % | 15 / 17 | 46,88 % |
| 2026 au 30/09 | 3 454,23 USD | −13,64 % | −20,61 % | 11 / 18 | 37,93 % |

Au total : **28 gagnantes / 45 perdantes**, soit **38,36 % / 61,64 %** sur les
73 positions clôturées. Une VICR encore ouverte au 30/09/2026 : latent inclus
dans le capital, exclue du taux gagnant. Effet conjoint du seuil et du SL :
aucun effet causal isolé de la confiance n'est revendiqué.

**Conclusion : pas exploitable en production en l'état.** Deux années perdantes
et une année presque à l'équilibre, avec DD de 18,55 % à 25,06 %. Ne pas chercher
le « bon seuil » après coup sur les mêmes années. Une éventuelle reprise devra
utiliser un protocole figé, des données prospectives réellement disponibles avant
décision et une période encore non examinée, contre une baseline comparable.
L'historique non certifié PIT, la mémoire future du LLM, les secteurs actuels
et les hypothèses d'emprunt SHORT restent des réserves, pas des détails résolus.

Trois nouveaux cas terminés et audités quotidiennement ; 30 tests ciblés passent.
Zéro nouvel appel GPT, entraînement, écriture SQL, ordre ou changement de production.
[Tranches, résultats annuels, comptes et réserves](news_gpt_confiance_tranches_2024_2026.md).

## 2026-10-15 — 734 avis GPT baissiers : douze backtests SHORT audités, pas de rentabilité stable

Mêmes trois modèles annuels Oracle parcours `437ed1`/`102eca`/`bc35a7`, TOP20
et réponses SQL de la campagne terminée. **734 couples BEARISH/VALID**, 150 titres,
732 admissibles à J ; pas de nouveau seuil de confiance. Direction issue du
filtre GPT, pas d'une tête SHORT entraînée. Classement par score Oracle original.

4 000 USD réinitialisés chaque année, levier d'entrée <=2, TP20/SL5, sans trailing,
expiration à l'open après vingt séances ; quantités entières, cash/risque natifs.
Deux profils séparés : permissions natives inchangées, et permission locale de
SHORT en normal, **sans changement de production**. Témoin TOP20 entier SHORT
dans chacun. 12 cas terminés, aucun échec ; 37 tests ciblés passent.

Avec SHORT autorisé en normal : capitaux à fin 2024/2025 et au 30/09/2026
**3 101,34 / 4 909,75 / 3 831,99 USD**, rendements **−22,47 / +22,74 / −4,20 %**,
DD **−27,16 / −13,39 / −23,58 %**. Entrées55/37/77 ; gagnantes/perdantes
fermées11/44,10/27,17/58 ; deux positions2026 encore ouvertes, latent inclus.
Témoin sans filtre :−35,89/−26,74/−32,26 %, DD−44,96/−31,84/−40,95 %.
Avantage relatif sur ces trois années, mais deux années perdantes, exposition
non appariée et pas de confirmation indépendante. Avec régime natif :0/5/0
entrées, capital4 000/3 799,94/4 000USD ; cinq perdantes en2025, témoin+2,07 %.

Emprunt supposé disponible à0,3 %/an, pas de recalls/dividendes compensatoires
historiquement qualifiés ; marge hypothétique. NonPIT news/LLM et secteurs actuels.
Pas une preuve de SHORT historiquement exécutable, ni promotion live.
Audit journalier cash/dette/MTM/emprunt/protections/expiration et empreintes passé.
Zéro nouvel appelGPT, entraînement, écritureSQL, ordre ou changement du moteur.
[Protocole, résultats par profil et réserves](news_gpt_baissiers_short_backtest_2024_2026.md).

## 2026-10-15 — achat des seuls avis GPT haussiers : six backtests audités, avantage non uniforme

Trois modèles annuels explicitement demandés, mêmes sélections TOP20 que la
campagne SQL. 913 couples BULLISH/VALID (126 titres), aucun seuil de confiance
ajouté ; deux entrées KLAC non qualifiées à J écartées, sans regarder le futur.
Portefeuille LONG 4 000 USD réinitialisé chaque année, levier d'entrée <=2,
TP20/SL5, sans trailing, expiration à l'open après20séances ; coûts, financement,
risque et régimes natifs. Témoin TOP20 entier avec règles identiques.

Capitaux **à fin d'année / 30 septembre2026** pour GPT :
**2 947,62 / 6 991,65 / 4 607,48 USD**, rendements−26,31%/+74,79%/+15,19%,
DD−32,61%/−15,89%/−25,16%. Témoin :2 874,82/8 086,91/4 038,88USD,
−28,13%/+102,17%/+0,97%, DD−38,14%/−26,25%/−36,60%.
Après fermeture des cohortes anciennes :GPT2 947,62/7 138,62USD contre
témoin3 001,25/8 787,65USD ; l'avantage civil2024 ne tient pas après la queue.

Achats filtrés78/115/146 ; fermées gagnantes/perdantes15/63,40/75,35/107 ;
quatre positions2026 encore ouvertes, latent inclus au30/09 sans vente fictive.
Moins d'exposition et DD plus bas, mais pas de domination régulière du rendement
ni d'appariement d'exposition. Recherche nonPIT, pas de promotion.

Six cas terminés et audités,14tests ciblés passent. Expirations contrôlées à20
séances, TP/SL et capital réconciliés. Zéro nouvel appelGPT, entraînement,
écritureSQL, ordre courtier ou modification du moteur partagé.
[Protocole, résultats détaillés et réserves](news_gpt_haussiers_backtest_2024_2026.md).

## 2026-10-15 — TOP20 Oracle + GPT 2024–2026 : campagne lancée, pas de résultat économique

Demande explicite : les trois modèles annuels `437ed1` (2024), `102eca` (2025),
`bc35a7` (2026), du 1er janvier 2024 au 30 septembre 2026, TOP20 par séance.
Préparation complète de 689 séances / 13 780 couples ; 5 827 lots avec articles,
7 953 sans texte qualifié, deux requêtes trop volumineuses. 213 anciennes analyses
du T1 sont réutilisables gratuitement. Les scores proviennent du SQL courant,
avec filiation et folds annuels pré-année vérifiés, sans réentraînement.

Campagne GPT `gpt-6-luna` lancée le 15 octobre à 00:49 Paris, **8 USD maximum de
nouveaux appels**, réservations concurrentes persistantes, pas de retry payant.
Quatre tables `llm_news_analysis_*` : réponses immédiates et snapshots mensuels
complets, y compris inconnus. 37 tests ciblés passent. Ni PnL, ordres, modèle,
batch ni configuration de production modifiés. News importées/révisables et
métadonnées actuelles : recherche exploratoire, pas certification PIT historique.
**En cours au lancement de cette entrée** : seul le bilan du run atteste la fin.
Mise à jour : collecte terminée,33mois/689séances,5 612nouveaux appels et
213réutilisations,2,502154USD sur8USD. Avis913BULLISH/734BEARISH/3 823ABSTAIN ;
355réponses invalides,7 953sans news qualifiée et2lots trop volumineux gardés
inconnus. Les33snapshots mensuels terminés et réponses sont confirmés enSQL.
[Protocole, sauvegarde, limites et suivi](news_gpt_top20_historique_2024_2026.md).

## 2026-10-15 — cache SQL des avis GPT : 221 réponses conservées, aucun nouvel appel

Demande explicite distincte après les deux pilotes. Quatre nouvelles tables
`llm_news_analysis_*` dans `alpha_trade`, schéma canonique/migration0105 et
installation ciblée sans upgrade global. 221 réponses importées,203valides et
18invalides ;912associations article/lot et2snapshots complets de recherche.
Seconde importation :221réutilisations,0doublon et0appelAPI.

Relecture autonome SQL, cléOpenAI absente du processus et HTTP bloqué :les600avis
duT1 et25dupilote septembre reproduisent décisions,veto etrangs des originaux.
Les réponses restent des lots titre/date,pas des avis unitaires inventés.
Service unitaire séparé avec clé versionnée(article/texte/symbole/modèle/prompt),
réservation atomique,RAW avant validation,absence de retry sur issue inconnue.
Ancien article présent dans un lot :pas de paiement unitaire implicite.

Ni nouvel entraînement/PnL,ordre ou collecte,batch/config/pipelineWeb modifié.
Disponibilité SQL à l'import réel,pas antidatée ;pas de promotion ou gain
directionnel démontré par le cache. Les constats financiers ci-dessous restent
inchangés.92tests isolés passent,dont27du cache.
[Tables,preuves et réutilisation](../signals/news_analysis_cache.md).

## 2026-10-14 — TOP10 + GPT T1 2025 terminé : moins de pertes, signal partiel non PIT

GO payant obtenu après la préparation ci-dessous. Plafond initial 0,50 USD porté
à 1 USD par l'utilisateur ; processus maintenu à sa limite plus stricte de 0,50.
**213 réponses payées uniques, 0 retry/Web, 0,0887963 USD**, écritures de cache
incluses. Oracle parcours CatBoost annuel2025 `model-factory-20261014113226-102eca`,
fold causal2024-12-05 inchangé. TOP10 sur60séances :600couples,35titres.

26BULLISH/26BEARISH/143ABSTAIN ;18réponses invalides (15citations,3JSON) gardées
UNKNOWN sans veto ni nouvel appel,387sans texte qualifié sans appel. Premier
arrêtPLTR après12réponses, puis continuation stricte avant toute lecture du PnL.
Réponses scellées avant les résultats futurs. Correction du budget conservateur
pour inclure la majoration de cache omise dans l'estimation initiale.

Deux portefeuilles natifs continus, LONG,4 000USD,levier<=2,TP20/SL5,sans trailing,
entrée prochainopen,expiration après20séances,risque/frais/financement identiques,
aucun renforcement ni remplacementTOP11. **Oracle seul3 509,82USD,−12,25%,DD−24,34%,
41positions7gagnantes/34perdantes ; vetoGPT valide3 751,81USD,−6,20%,DD−16,99%,
42positions8gagnantes/34perdantes.** Écart+242,00USD avantAPI,+241,91USD après.
Avantage en février(−23,02%→−16,39%),pas en janvier/mars. Dernières entrées20février,
sorties7mars ; queue prévue jusqu'au30avril sans position restante.

26veto mais seulement3achats directement présents dans la baseline :TSLA21janvier,
AOSL6février,GPRE7février, tous perdants(−162,49USD au total). Ce total ne remplace
pas l'écart final :sizing/capital/réentrées changent. Trois cas ne prouvent pas
un signal stable. Diagnostic individuel BULLISH :3TPavantSL/21trajectoires
qualifiées,contre4/20BEARISH ; pas de validation d'un classifieur directionnel.

**COMPLETED_PARTIAL_SIGNAL_EXPLORATORY_NOT_PIT**,pas de promotion. Textes importés
enmai2026,LLM susceptible de connaître la suite,références actuelles,vintage macro
réservé,univers statique,aucun holdout indépendant.65tests isolés et audit horsligne
réussis ;réconciliation exacte,TP/SL vérifiés,aucune API pendant l'évaluation.
Aucun SQL écrit,entraînement,ordre ou changement de modèle/batch/config.

Run : `artifacts/research/us_news_gpt_q1_2025/20261014-v2` ;résultat final
`q1-results.json`,audit`paid-completion-audit.json`. Le`report.json` de préparation
reste inchangé. [Protocole, mois, coûts, erreurs et attribution](news_gpt_top10_t1_2025_resultats_20261014.md).

## 2026-10-14 — TOP10 + GPT T1 2025 : état de préparation avant le GO payant

**`PREPARED_AWAITING_PAID_ANALYSIS_GO` à cette étape historique**, avant le run
payant et financier terminé dans l'entrée ci-dessus.
GO borné à préparer et chiffrer avant consommation de crédit. CatBoost annuel
2025 `model-factory-20261014113226-102eca`, fold causal `2024-12-05`, poids inchangés.
107 399 couples observables scorés à nouveau sans entraînement : TOP10 de 60 séances,
600 couples titre/date, 35 titres. Les 300 TOP5 de référence sont reproduits
exactement, scores et admission à J compris. Aucun choix sur les résultats futurs.

News existantes, fenêtre figée 24 h avant clôture, même protocole que le pilote :
213/600 cas avec news qualifiées pour le paquet ; 387 UNKNOWN ; 885 associations,
880 articles distincts, 573 extraits tronqués. Zéro texte du jour historiquement
admissible à la garde conservatrice : insertions en mai 2026. Risque de mémoire
du LLM sur 2025 explicite. Pas de certification PIT ni d'avantage prédictif établi.

**213 appels GPT préparés, 0 effectué, 0 USD consommé.** Projection empirique
environ 0,07 USD ; borne conservatrice de tokens 0,4992202 USD ; plafond futur
proposé 0,50 USD, soumis à GO distinct. Aucun prix/rendement futur dans les
paquets, ni calcul financier. Présence des seules clés futures date/symbole
vérifiée pour les 600 fenêtres, jusqu'à l'expiration maximale du 30 avril 2025 ;
ce n'est pas une qualification des OHLCV ou des actions sur titres.

41 tests isolés et audit de préparation hors ligne réussis. Arrêt technique v1
avant news sur l'emplacement de `oracle_rank`, corrigé sans changer de protocole ;
**v2 est le run de référence**. Aucun batch/config/modèle de production ou SQL
modifié, aucun téléchargement fournisseur, appel GPT/Web ou ordre courtier.

Run : `artifacts/research/us_news_gpt_q1_2025/20261014-v2`.
[Couverture, budget, réserves et prochaine décision](news_gpt_top10_t1_2025_preparation_20261014.md).

## 2026-10-14 — GPT sur news stockées de septembre : pilote terminé, aucun veto

GO explicite, crédit API réduit. TOP5 CatBoost parcours annuel2026, cinq premières
séances :1/2/3/4/8septembre. 25couples titre/date, huit titres distincts, 27articles
dans les24h avant clôture. Publication seule : import des textes2–3octobre,
zéro texte du jour qualifié PIT local. Étude exploratoire distincte de la famille
dilution-only, jamais une réparation du précédent gate historique.

GPT configuré `gpt-6-luna`, uniquement textes stockés, sans Web/outil/prix futur.
Huit appels réussis, aucune relance ;17cas sans news gardés UNKNOWN. Sept
ABSTAIN, un BULLISH (MRVL4septembre), zéro BEARISH. Citations exactes vérifiées ;
19/27extraits tronqués. Règle primaire figée : veto LONG si fait matériel baissier,
identité correspondante, citations valides et confiance>=0,75. **Aucun veto.**
19 750tokens d'entrée/796sortie, coût estimé brut **0,002373USD**, plafond avant
appel0,0176142USD<0,05USD. Ni solde interrogé ni seuils relâchés après les résultats.

Deux portefeuilles natifs appariés, capital4000USD, levier<=2, SL5/TP20 sans
trailing, expiration après20séances, frais/spread/slippage/financement identiques :
**4881,17USD, +22,03%, DD clôtures−5,27%, 9positions closes,4gagnantes/5perdantes**
dans les deux cas, courbes/trades strictement égaux. **Gain additionnel GPT nul**,
avant sa petite dépense API. Le seul avis BULLISH MRVL touche SL5 dans le diagnostic
individuel ; il n'est pas acheté dans le portefeuille sous contraintes. Les25
diagnostics ne sont pas25ordres ni un test BULLISH-only. Aucun alpha établi.

Arrêt technique initial sur la macro manquante des5–7octobre, avant PnL. Script
initial conservé ; continuation hors ligne déléguant au garde natif existant,
sans interpolation/neutralisation : toutes les positions étaient sorties
le23septembre ; ces dates sont cash-only et ne nécessitent plus de macro.
Aucun nouvel appel GPT et aucun garde de risque désactivé. 28tests isolés et
audit final hors ligne réussis. Ni SQL écrit, batch/config/modèle changé ni ordre.
Textes/mappings historiques non immuables, mémoire LLM non maîtrisée, métadonnées
actuelles et petit échantillon répétitif interdisent une conclusion prédictive.

Run : `artifacts/research/us_news_gpt_september/20261014-v1`.
[Protocole, huit avis, résultats financiers et réserves](news_gpt_septembre_pilote_20261014.md).

## 2026-10-14 — Infrastructure news : archive prospective livrée, pas de nouveau test financier

GO distinct obtenu après le blocage de faisabilité ci-dessous. Collecte existante
raccordée à `news_raw_versions`, `news_ticker_map_versions` et
`news_archive_observations` dans `alpha_trade`. Textes/payloads distincts et
associations/politique conservés, empreintes et ordre des changements A/B/A,
disponibilité UTC confirmée après commit. Doublons inchangés sans nouvelle
version, reprises non antidatées et reçus en attente exclus. Les mises à jour
partielles et relectures de lignes anciennes sont distinguées des collectes.

Trois tables créées vides par DDL ciblé, aucun backfill ni modification des
anciennes news. Marqueur local0088 conservé ; pas d'upgrade global intermédiaire.
Migration canonique0104 et guide d'exploitation livrés. Aucun appel fournisseur
supplémentaire, modèle réentraîné, planning/activation/étapes de batch modifiés
ou ordre courtier. Seule la liste des tables touchées de `us_pipeline` est complétée.
Les anciens scores de sentiment ne deviennent pas immuables. L'identité de
l'émetteur, la complétude des textes/flux et l'alpha restent à qualifier.

91 tests ciblés et smoke natif MySQL sur copies temporaires de session réussis.
Aucune fausse news persistée dans les tables réelles ; archive vide au déploiement.

[Contrat, statut, reprise, rétention et limites](../signals/news_version_archive.md).

## 2026-10-14 — News factuelles nouvelles : faisabilité terminée, historique non qualifié

**Clôturé au gate de données : `BLOCKED_HISTORICAL_TEXT_PIT`.** Une seule famille
figée avant tout rendement : annonce nouvelle de financement primaire en actions,
comme éventuel veto d'un achat Oracle. Cible envisagée TP20 avant SL5 sous vingt
séances, mais **aucune cible/prix futur/PnL chargé ni calculé** dans cette étude.
Ce n'est pas une nouvelle preuve négative du sentiment ni une optimisation du stop.

TOP5 d'origine des CatBoost annuels, janvier/juillet 2025 et janvier/juillet2026 :
420 décisions titre/séance. Lecture SQL strictement SELECT, sources autorisées
de l'étude EODHD/Alpaca, trente jours de contexte. Résultat observé EODHD seul,
10 168 associations et 8 958 articles, zéro troncature ou requête manquante en v5.
Les archives de scores de sentiment ne conservent pas les corps ; `news_raw`
les conserve mais ses upserts et ceux des mappings ne versionnent pas tout l'historique.

2025 : aucun ancien texte passant la garde stricte avant clôture. 2026 :92/210
décisions ont un ancien texte admissible au diagnostic, toutes en juillet ;
**zéro article des dernières24h qualifié sur les deux années étudiées**.
Les publications2025 ont été insérées en2026. Absence de version admissible
ne devient ni absence d'événement ni sentiment neutre.

Deux annonces présélectionnées dans le contexte, mais aucune dans la fenêtre
des TOP5 effectifs à J : Marvel Biosciences canadien associé au MRVL US, identité
à exclure ; DigitalOcean avec émission et rachat de convertibles, dilution nette
non qualifiée, pas d'étiquette baissière automatique. Échantillon de14 pièces
contrôlé techniquement ; deux aperçus payants/incomplets repérés malgré>200caractères.
Pas de revue humaine indépendante et pas d'annotation exhaustive de tous les corps.

L'extracteur d'audit a été corrigé pour les payloads stockés en chaînesJSON :
10 004 publications précises/cohérentes,164 réservées à minuit. **Ne pas utiliser
le rapport préliminairev4**, remplacé parv5. Aucun payload SQL n'a été modifié.
Les arrêts SQL bornésv1/v2/v3 sont conservés comme essais techniques, pas comme
variantes de trading. Aucun seuil ou famille ajusté après lecture de rendements.

10 tests ciblés réussis ; empreintes, panneau recalculé, extraits et clôture
NYSE anticipée vérifiés hors ligne. Aucune écriture SQL, API fournisseur/LLM,
nouvelle collecte, modification de modèle/batch/configlive ou ordre courtier.
Les données ne sont pas à jeter ; l'alpha de nouveauté n'est ni démontré ni réfuté.
Une suite demanderait d'abord versions prospectives, identités et contenu qualifiés,
avec un nouveau GO avant toute modification de collecte.

Artefacts finaux : `artifacts/research/us_news_materiality_feasibility/20261014-v5`.
[Protocole, résultats de disponibilité et réserves](news_materiality_feasibility_20261014.md).

## 2026-10-14 — TOP5 Oracle parcours : une entrée exécutée par épisode, NO_GO

**Terminé, clôturé sans intégration.** Six cas complets, zéro échec technique,
verdict`NO_GO_STABLE_EPISODE_ENTRY_ADVANTAGE`. Mêmes CatBoost annuels
437ed1/102eca/bc35a7 que les comparaisons précédentes. LONG TOP5 en ordre de
score, SL5/TP20/trailing15, budget2 % equity, capital4000USD annuel, plafond
entrée levier2, coûts/financement/risque natifs conservés. Aucun entraînement,
SQL, ordre courtier ou changementLIVE/batch.

Règle figée : une présence continue au TOP5 original = un épisode. Une absence
observée puis retour réarme. Qualité/risk refusé ne crée pas un épisode ; seul
un achat effectivement committé le consomme. Pas de remplacement par le rang6,
pas de cooldown optimisé, aucune vente imposée aux positions existantes.
Épisodes et capital réinitialisés par année, première présence censurée à gauche.

Gate opérationnel de10 réentrées par an passé27/43/44, sans sélectionner selon
leur PnL : ces réentrées contribuaient−322,89/−47,77/+507,83USD réalisés au
témoin. Leur suppression ne simule pas un gain par simple soustraction.

| Période | Rendement témoin | Une entrée/épisode | DD témoin | DD règle |
| --- | ---: | ---: | ---: | ---: |
| 2024 | −16,74 % | −47,93 % | −32,83 % | −50,75 % |
| 2025 | +33,12 % | +32,40 % | −21,79 % | −28,15 % |
| 2026 au30septembre | +36,14 % | −12,23 % | −26,19 % | −23,99 % |

Taux gagnants clos règle13,39/28,33/20,62 %, contre20,53/29,29/26,71 %.
Achats exécutés128/122/99, zéro réentrée même épisode dans le challenger ;
maximum1 fill/épisode vérifié. Trois témoins aux trades/courbes exactement
identiques aux archives FIXED_REFERENCE. Le filtre modifie aussi capital,
quantités et opportunités suivantes : l'attribution rétrospective initiale ne
prédisait pas cet effet économique complet.

50 tests ciblés réussis, dont neuf nouveaux. Épisodes/préfixes, rejets non
consommants, callbacks idempotents, causalité des compteurs de fills, stops et
réconciliation financière vérifiés. Seconde revue technique du même assistant,
pas humain indépendant. Périodes déjà inspectées et réserves de données natives
maintenues. Pas de variante sur ces pertes ni promotion du veto.

Artefacts : `artifacts/research/us_oracle_path_signal_episodes/20261014-v1`.
[Protocole](oracle_path_signal_episodes_20261014.md) ;
[résultats financiers et contrôles](oracle_path_signal_episodes_resultats_20261014.md).

## 2026-10-14 — TOP5 Oracle parcours : stop ATR contre SL5, avantage non stable

**Terminé et clôturé sans intégration.** Verdict
`NO_GO_STABLE_ATR_STOP_ADVANTAGE`. Six portefeuilles complets, zéro échec,
parité exacte des trois témoins avec les anciens FIXED_REFERENCE.

Nouveaux Oracles CatBoost annuels :2024
`model-factory-20261014113215-437ed1` ;2025
`model-factory-20261014113226-102eca` ;2026
`model-factory-20261014113232-bc35a7`. Mêmes TOP5/admissions connues à J,
LONG explicite, score d'amplitude non directionnel, pas de remplacement futur.

Règle unique figée avant calcul : SL=`clip(ATR20_J/close_J,5 %,10 %)` contre
SL5 fixe, TP20/trailing15 identiques, aucun balayage de coefficient.
Budget nominal2 % equity inchangé avant contraintes natives ; quantité adaptée
au stop, jamais hausse du budget `.4*SL` pour le brasATR. Fraction choisieJ,
ancrée au fillJ+1, jamais desserrée ensuite ; risque effectif du gap contrôlé.
Capital4000USD réinitialisé par année/bras, plafond entrée levier2, frais et
financement6,5 % ACT/360, garde-fous natifs conservés, aucune vente forcéeH20
ou terminale ; capital final avec latent des positions ouvertes.

| Période | Rendement SL5 | Rendement ATR | DD SL5 | DD ATR | Gagnants clos SL5 / ATR |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2024 | −16,74 % | −28,91 % | −32,83 % | −32,03 % | 20,53 % / 19,29 % |
| 2025 | +33,12 % | +42,02 % | −21,79 % | −18,66 % | 29,29 % / 34,06 % |
| 2026 au30septembre | +36,14 % | −26,41 % | −26,19 % | −35,44 % | 26,71 % / 21,57 % |

SL ATR exécuté médian5,87/7,30/7,85 %. Levier brut moyen
SL5→ATR :1,03→0,90 /0,83→0,85 /0,48→0,41. Le budget de risque constant
n'impose pas des capitalisations/expositions identiques à chaque date : sorties,
réinvestissements et état des garde-fous divergent. L'amélioration2025 ne
justifie pas l'ATR uniquement sur cette année connue a posteriori.

41 tests ciblés réussis ; préfixes ATR des2361 décisions de risque vérifiés,
stops/risque des fills, lots clos, cash/latent/financement/DD et témoins audités.
Seconde vérification technique du même assistant, pas revue humaine indépendante.
Les six casv2 ont exactement les mêmes trades/courbes quev1 ;v2 corrige
uniquement un libellé hérité indiquant sizing inchangé dans le brasATR.
Copie du runner originalv1 et empreinte conservées. Aucune hypothèse retunée.

Artefacts finaux : `artifacts/research/us_oracle_path_atr_stop/20261014-v2`.
[Protocole](oracle_path_atr_stop_20261014.md) ;
[résultats financiers, risques et réserves](oracle_path_atr_stop_resultats_20261014.md).
Pas d'entraînement, SQL, ordre courtier, batch ou YAMLlive modifié. Les périodes
déjà observées, prix ajustés actuels, survivants/secteurs nonPIT, dividendes
incomplets et marge/fills hypothétiques restent réservés. Le SL5 reste témoin
de recherche, pas stratégie garantie gagnante ; aucun autre multiplicateurATR
ni profil lancé automatiquement après ce NO_GO.

## 2026-10-14 — TOP5 Oracle parcours : diagnostic des stops SL5 et récupérations

**Terminé, pas de nouveau portefeuille ni d'entraînement.** Référence réelle
des portefeuilles simulés SL5/trailing15/TP20, nouveaux modèles CatBoost
annuels437ed1/102eca/bc35a7. LONG TOP5 en ordre de score ;437 lots clos,
281 sorties au stop initial (gaps compris), trailing stops séparés.

Fenêtre20 séances depuis l'entrée incluse, suivi strictement après la séance
du stop, aucun remplissage avec des prix non qualifiés ou un autre titre.

| Période | Stops qualifiés | HIGH atteint ensuite +20 % | +20 % avant SL10 depuis l'entrée, sans trailing |
| --- | ---: | ---: | ---: |
| 2024 | 101 | 14,85 % | 12,87 % |
| 2025 | 82 | 26,83 % | 15,85 % |
| 2026 partiel | 96 | 33,33 % | 18,75 % |

ATR20/prix médian des lots clos5,94/7,44/8,27 % ; stop5 % médian
0,84/0,67/0,60 ATR.81,46/99,29/99,32 % des entrées ont un stop <1 ATR.
Pas une preuve de séparation : la quasi-totalité2025/2026 appartient à cette
tranche. Recul médian post-stop dans la fenêtre20, tous stops qualifiés :
−11,57/−15,03/−13,92 % ; récupérer ultérieurement n'est pas sans risque.

À60séances : récupération45,10/51,81/61,45 %, mais seulement
21,57/24,10/20,48 % atteignent +20 % avant un SL10 depuis l'entrée, sans
trailing. Treize fenêtres2026 immatures réservées ; deux stops hors suivi20.
Coûts/sizing/réinvestissements NON recalculés : ces taux ne sont pas du PnL.
Sensibilité sans fenêtres chevauchantes, bornes intraday et motifs conservés.

31 tests ciblés réussis (huit nouveaux et23 du diagnostic réutilisé) ; seconde vérification technique du même assistant
sur547 fenêtres qualifiées, empreintes/437 ATR à J/prix/denominateurs vérifiés.
Ni SQL ni modèle/batch/live modifiés. Verdict`HINDSIGHT_RECOVERY_NOT_STRATEGY_PROFIT`.
Suite ATR à risque financier constant uniquement après nouveauGO, pas de
paramètre optimal choisi ici ni d'intégration automatique.

Artefacts : `artifacts/research/us_oracle_path_stop_recovery/20261014-v1`.
[Protocole](oracle_path_stop_recovery_20261014.md) ;
[résultats et réserves](oracle_path_stop_recovery_resultats_20261014.md).

## 2026-10-14 — Sélecteur de protections entraîné : NO_GO, équivalent au profil LARGE fixe

**Statut : expérience terminée et clôturée sans intégration.** Verdict
`NO_GO_STABLE_PERSONALIZATION`. Douze portefeuilles complets, zéro échec.
Ce résultat porte sur ce sélecteur et ces variables, pas sur l'impossibilité
universelle de personnaliser des protections.

Trois profils figés, choisis à l'entrée et conservés pendant la position :

| Profil | SL dur | Trailing | TP |
| --- | ---: | ---: | ---: |
| COURT | 5 % | 10 % | 10 % |
| REFERENCE | 5 % | 15 % | 20 % |
| LARGE | 5 % | 20 % | 30 % |

Deux petites régressions LightGBM CPU prédisent les avantages unitaires nets
COURT−REFERENCE et LARGE−REFERENCE, en points de rendement, pas des probabilités.
Profondeur 2, quatre feuilles, minimum 150 lignes/feuille, learning rate 0,03,
L1=0,1/L2=10, maximum 150 itérations, early stopping 15 sur 2022 seulement.
24 features à J, pondération égale par date, labels à 60 séances purgés.
Développement 2018–2021, validation 2022, contrôle 2023 sans refit.

Oracles annuels utilisés, sans réentraînement ni changement de champion :

| Test | Modèle | Fold causal |
| --- | --- | --- |
| 2024 | `model-factory-20261014113215-437ed1` | 2023-12-05 |
| 2025 | `model-factory-20261014113226-102eca` | 2024-12-05 |
| 2026 | `model-factory-20261014113232-bc35a7` | 2025-12-10 |

Scores recalculés sur le pool observable avant qualification future. Le fit
retient cinq itérations pour COURT et une pour LARGE. Avantages prédits COURT
tous négatifs (−1,053…−0,728 points), LARGE tous positifs (+0,290…+0,412),
REFERENCE=0 : le sélecteur choisit **toujours LARGE**, sur validation 2022,
contrôle 2023 et les 1 260/1 250/933 décisions annuelles qualifiées.
Les sorties numériques varient légèrement, mais pas le profil choisi ;
aucune personnalisation utile ni bug de choix démontré.
Le constant sélectionné uniquement sur validation 2022 est COURT.
Aucun réglage n'a été ajusté aux résultats des tests.

Portefeuilles : capital initial 4 000 USD réinitialisé par année, TOP5 LONG,
plafond de levier ×2, frais/financement/risque natifs, sans renforcement ni
expiration H20/liquidation finale. Capital final avec positions ouvertes MTM.
**2026 est partielle, jusqu'au 30 septembre.**

| Période | COURT fixe | REFERENCE fixe | LARGE fixe | Sélecteur appris |
| --- | ---: | ---: | ---: | ---: |
| 2024 | −23,10 % | −16,74 % | −33,96 % | −33,96 % |
| 2025 | +7,01 % | +33,12 % | +20,71 % | +20,71 % |
| 2026 partielle | −9,37 % | +36,14 % | −10,73 % | −10,73 % |

DD maximal du sélecteur : −40,90/−24,11/−39,84 %, contre
−32,83/−21,79/−26,19 % pour REFERENCE. Moins bon en rendement et DD que
REFERENCE dans chaque période ; ne bat COURT qu'en 2025. REFERENCE reste
perdante en 2024 : sa supériorité relative ne prouve pas une stratégie rentable.

**56 tests ciblés réussis.** Trades et courbes LEARNED exactement identiques
à FIXED_LARGE sur les trois années ; lots/protections/equity/cash/décisions
revérifiés dans `completion-audit.json`. Modifier les labels de contrôle 2023
dans une fixture ne change pas les poids appris. Aucun SQL/courtier/batch/live
touché. Périodes déjà examinées, univers actuel, historiques ajustés, dividendes
incomplets, secteur et vintages macro non PIT certifiés : réserves conservées.

**Décision : ne pas intégrer ce sélecteur, ni ajouter des profils plus fins
ou optimiser un seuil à partir de ces pertes dans cette expérience.** La marge
théorique du diagnostic précédent n'a pas été transformée en avantage appris.
Toute nouvelle hypothèse nécessitera un protocole distinct et un nouveau GO.
Run : `artifacts/research/us_oracle_path_protection_selector/20261014-v1`.
[Protocole et douze résultats financiers](oracle_path_selecteur_protections_20261014.md).

## 2026-10-14 — Protections personnalisées : dataset OOF qualifié, sélecteur pas entraîné

Suite GO à la préparation des variables à J et des exemples antérieurs.
Trois profils SL5 figés : trailing10/TP10, trailing15/TP20, trailing20/TP30.
Les dix folds de recherche CatBoost2018–2023, toujours présents, scorent le
pool observable complet avant qualité future :2 152 562 lignes,6300 TOP5.
Tous les anciens OOF reproduits avec écart zéro sur leurs2 146 823 clés.
24 variables de prix/volume/benchmark/rang recalculées causalement, archives
float32 comparées,404 canaris de préfixe exacts sur148 titres. Pas de macro
à lineage de publication inconnue, news, consensus, secteurs ou score selector
comme nouvelle feature. Le périmètre/rang de l'Oracle hérite cependant du
selector_short_score amont réservé ; pas de certification PIT fournisseur.

Fenêtre60 séances J+1 incluse, ouverte MTM, labels disponibles communément
à J+60.5115 outcomes qualifiés ;1185 exclusions conservées (1109 gaps>3 %,67
J non qualifiés,9 prix futurs inconnus),464 labels purgés aux frontières.
Splits prêts :3342 développement2018–2021,752 validation2022,557 contrôle2023.
209/65/39 exemples non chevauchants seulement : prudence sur taille effective.
35 tests ciblés réussis et revue séparée de comptes/features/targets/purges.
Verdict `READY_FOR_EXPLORATORY_PILOT_NOT_TRAINED`, aucune fit/SQL/courtier/live.

Modèles annuels fournis désormais :2024 `model-factory-20261014113215-437ed1`,
2025 `model-factory-20261014113226-102eca`,2026 `model-factory-20261014113232-bc35a7`.
CatBoost explicite, mêmes173 features et1790 titres ; poids/folds causaux
2023-12-05/2024-12-05/2025-12-10 vérifiés. Pas de nouveaux scores annuels,
backtests ou remplacement des résultats de leurs prédécesseurs dans cette étape.
Cette entrée décrit l'étape de préparation, alors sans entraînement. Le GO
suivant a depuis été exécuté : voir l'entrée du sélecteur ci-dessus, clôturée
`NO_GO_STABLE_PERSONALIZATION`. Le dataset qualifié reste conservé.
Run `us_oracle_path_protection_dataset/20261014-v1`.
[Dataset, modèles, qualification et limites](oracle_path_protections_dataset_oof_20261014.md).

## 2026-10-14 — Oracle parcours TOP5 : espace de personnalisation matériel, apprentissage non démontré

GO borné à l'audit, aucune fit/écriture SQL/ordre/évolution live. Sélections
CatBoost TOP5 archivées des trois folds annuels ; profils figés SL5 partout,
COURT trailing10/TP10, REFERENCE trailing15/TP20, LARGE trailing20/TP30.
Fenêtre principale60 séances, entrée incluse, ouverte valorisée sans vente
fictive ; contrôle20 séances. Coûts unitaires plats, pas de capital/sizing/
réinvestissement ni de PnL portefeuille. Scores avant exclusion future,
échantillon commun sans remplacer les candidats ; métadonnées de folds causales.

Six cohortes v2 terminées/vérifiées. À60 : 1 155/1 109/504 candidats qualifiés
2024/2025/2026 (2026 décisions jusqu'au16juillet). Surplus moyen du meilleur
profil connu après coup face au meilleur constant : +3,68/+3,91/+3,25 points
de rendement unitaire, **pas de rendement annuel réalisable**. Après espacement
des candidats d'un même titre : +2,36/+4,41/+2,14 points, seulement105/79/56
observations. Critère matériel préfigé atteint, pas de signal appris démontré.
Environ50 % de résultats identiques entre profils ; 63,20/62,76/62,10 %
perdent avec les trois. Le sélecteur parfait ne sauve donc pas la majorité
des perdants de cet échantillon. Peu de blocs, borne basse nulle pour le
non-chevauchant2026 ; cinq titres expliquent37–45 % du gain théorique.

51 tests ciblés passent. 437 sorties de protection CatBoost de référence
reproduites exactement en date/prix/motif, sans prétendre à la parité complète
du portefeuille. Revue séparée des six cohortes, comptes/coûts/chronologie
et empreintes présents vérifiés. Précontrôle v1 arrêté : anciens modèles
remplacés dans artifacts/models ; 18 fichiers originaux absents documentés,
aucun rescore/substitution avec les nouveaux modèles ni réécriture des anciens
hashes. Les scores archivés restent vérifiés ; poids non revérifiables aujourd'hui.
Périodes déjà vues, pas de holdout indépendant, pas de promotion.
Verdict `MATERIAL_HINDSIGHT_SPACE_NOT_LEARNABILITY` ; prochain GO nécessaire
pour qualification des features à J et données d'apprentissage OOF antérieures.
Run `us_oracle_path_protection_headroom/20261014-v2`.
[Protocole, résultats, exclusions et réserves](oracle_path_protections_apprentissage_faisabilite_20261014.md).

## 2026-10-14 — Oracle parcours : choix explicite du backend livré

IHM « Algorithme — Oracle Extreme parcours H20 » : LightGBM seul, CatBoost seul,
comparaison automatique sur validation. Défaut IHM `oracle_path.training_backend:
auto` dans config.yaml ; option dédiée `--oracle-path-backend` prioritaire sur
les flags challengers génériques. Choix gelé dans protocol/profile/report et folds,
repris par Predict/backtest/live ; aucun changement aux anciens batchs ou poids.
Compatibilité CLI legacy conservée, reprises avec changement de choix refusées,
pas de fallback silencieux à l'inférence. Petits entraînements CPU de fixtures,
widget/CLI, reprise et corruption testés ; aucun entraînement de production,
ordre, SQL ni nouveau backtest économique lancé pour cette évolution.
267 tests ciblés réussis ; trois anciens modèles annuels chargeables avec
leurs 14 folds et poids inchangés. Les empreintes des anciennes recherches
ne sont pas réécrites pour masquer cette évolution du code.
[Utilisation et contrat](oracle_path_training.md#choisir-lightgbm-catboost-ou-comparaison-automatique).

## 2026-10-14 — Oracle parcours TOP5 : avantage économique apparié CatBoost observé

Deux poids archivés de chaque fold annuel, sans réentraînement ni sélection sur
profits : six portefeuilles sur 2024, 2025, 2026 jusqu'au 30 septembre.
Même population, features, train/validation, prix, macro et risque. TOP5 LONG,
SL5/trailing15/TP20, capital 4 000 USD, plafond ×2, frais et financement inchangés.
Pas de renforcement ni expiration H20/liquidation terminale. 37 tests réussis.
Scores/membership/qualité des champions précédents reproduits exactement ;
six portefeuilles complets sans échec, sources/fichiers revérifiés et trois témoins
identiques trade/curve aux références. LightGBM / CatBoost :
2024 −34,83 /−16,74 %, 2025 +9,93 /+33,12 %, 2026 +11,11 /+36,14 %.
DD respectifs −39,44 /−32,83 %, −20,91 /−21,79 %, −25,74 /−26,19 %.
CatBoost supérieur en rendement et PnL réalisé sur trois périodes, pas en DD
partout. 2024 perdante pour les deux ; pas de solution par simple backend.
Recouvrement TOP5 : 70,48 /76,96 /73,69 % selon année. Périodes/protections déjà
inspectées, pas un nouveau holdout ; aucune promotion live ni modification SQL/batch.
Run `us_oracle_path_backend_economic/20261014-v1`.
[Protocole, modèles et contrôles](oracle_path_comparaison_economique_backends_20261014.md).

## 2026-10-14 — Oracle parcours TOP5 : protections dynamiques figées NO_GO

Une seule règle exploratoire, six portefeuilles FIXED/DYNAMIC sur 2024–2026.
Même source, modèles/folds, TOP5 LONG, frais, sizing et plafond ×2 que la grille.
SL dur 5 % partout. Profil choisi à J, ancré au fill J+1 et retenu pour la position :
DEFENSIVE trailing10/TP10 si régime/market weakness ; TREND trailing20/TP30
si tendance/breadth/force relative positives et VIX≤20 ; référence trailing15/TP20
sinon ou si données insuffisantes. Pas de mise à jour quotidienne des pourcentages.
Pas d'entraînement, SQL ni courtier ; pas de nouveau holdout car périodes déjà vues.
40 tests réussis et protocole figé avant PnL. Six cas complets sans échec ;
sources/fichiers revérifiés, trois témoins identiques trade/curve aux références.
FIXED → DYNAMIC : 2024 −16,74 →−25,96 % ; 2025 +9,93 →−1,75 % ;
2026 janvier–septembre +36,14 →−21,31 %. DD −32,83/−20,91/−26,19 %
→−35,26/−28,40/−39,68 %. Moins bon sur les trois périodes, aucun avantage
transversal. NO_GO pour cette règle, pas de promotion ni d'ajustement après pertes.
Artefact `us_oracle_path_dynamic_protections/20261014-v2`.
[Règles, temporalité, contrôles et réserves](oracle_path_protections_dynamiques_20261014.md).

## 2026-10-14 — Oracle parcours TOP5 : grille levier ×2 terminée, aucun profil positif trois ans

GO reçu pour les trois modèles `a4bd20` (2024), `155d09` (2025), `4df571`
(2026 jusqu'au 30 septembre). Folds causaux vérifiés : validation disponible avant
chaque année ; champions CatBoost / LightGBM / CatBoost archivés, sans sélection
sur les profits. Univers commun 1 790 titres, mêmes 173 features.
TOP5 LONG, pas de renforcement du titre détenu, pas de sortie forcée H20/fin annuelle.
48 profils par année : SL5/7/10, trailing OFF/10/15/20, TP OFF/10/20/30.
Capital 4 000 USD, plafond d'entrée ×2, intérêts simulés 6,5 % ACT/360, coûts natifs,
garde-fous conservés ; equity terminale inclut les positions ouvertes.
144/144 cas terminés sans échec à 09:47 Paris dans
`us_oracle_path_top5_leverage/20261014-v3`, sources/fichiers revérifiés.
Meilleurs observés par année : 2024 SL10/trailing20/TP20 +4,83 % (DD −39,29 %) ;
2025 SL5/trailing20/TP30 +184,83 % (DD −19,26 %) ; 2026 SL10/sans trailing/sans TP
+77,62 % (DD −38,39 %), essentiellement latent : huit positions ouvertes,
PnL réalisé −1 247,82 USD contre latent +4 548,28 USD.
Meilleure moyenne SL5/trailing20/TP30 : −33,96 / +184,83 / −10,73 %.
Aucun profil positif sur les trois périodes ; 1/48, 34/48 et 13/48 positifs
respectivement. Meilleure pire année observée SL5/trailing15/TP20 :
−16,74 / +9,93 / +36,14 %, DD pire −32,83 %. Pas de trailing stable démontré,
pas de promotion du meilleur profil sélectionné sur les mêmes résultats.
Dividendes et marginabilité historique réservés :
ce n'est pas une parité courtier ni un rendement total certifiés.
[Protocole détaillé, sources et suivi](oracle_path_top5_levier_grid_20261014.md).

## 2026-10-14 — News après entrée : confirmation et sortie négative

GO et douze cas hors ligne terminés. Dernière baseline Oracle parcours LightGBM,
mêmes trades/quantités/fills, capital libéré non réinvesti, TP20/SL10 sans trailing.
TOP10 primaire, TOP20/50 secondaires, 2025 et 2026 décisions jusqu'au 2 septembre.
Toutes les nouvelles news scorées doivent être négatives >0,9 pour une sortie
au prochain open ; positives → conserver, sans annuler stop/TP. Publications
après clôture/week-end consommées à la clôture suivante ; pas d'heure inventée.
Stops/TP/expiration/régime prioritaires ; aucune position ressuscitée.
Courbes sans changement et coûts de sortie reproduits exactement sur six cas.
2025 rendement TOP10/20/50 −5,54/−4,49/−2,98 % → −6,69/−6,30/−8,80 %.
2026 +9,23/+10,44/+9,01 % → +8,99/+11,83/+10,43 %. Pas de gain stable.
Premières positives TOP10 : conserver mieux 41,67 % (12 cas) / 53,33 % (15 cas),
écart apparié PnL/âge/mois change de signe. Petit corpus dépendant, non validé.
Diagnostic updated_at : zéro signal fort historiquement admissible sur positions,
courbes identiques à la baseline ; pas de certification PIT des scores.
Pas un rerun des risques après modification d'equity. Aucun SQL/API/fit/ordre
ou batch modifié ; sources vérifiées. Artefact `us_news_post_entry_exit/20261014-v1`.
[Protocole, PnL, drawdowns et limites](news_post_entree_sortie_20261014.md).

## 2026-10-14 — News positives : excursions H0…H20 et retards J−1/J−2

367 851 observations article/titre archivées, univers actuel 1 790 titres.
Règle figée : tous les articles scorés >0,9, au moins un par journée exigée.
J, J−1 seul, J−2 seul, fenêtres J−1/J et J−2/J ; dates NY, séances NYSE.
Maximum HIGH depuis l'open J jusqu'à J20, avec seconde vue open J+1…J20.
2025 complet ; 2026 mature jusqu'au 11 septembre, prix jusqu'au 9 octobre.
Petite hausse pendant le parcours ~99 % aussi sans filtre. H1/J seul : +20 %
atteint dans 7,50 % / 10,01 % des cas 2025/2026, univers 7,29 % / 10,15 %.
Pas d'avantage stable des retards/répétitions ; règle trois jours 41/45 cas.
Témoins par date/volatilité/momentum pré-J, bootstrap descriptif de blocs 21.
Zéro observation admissible avec le diagnostic des dernières mises à jour
avant l'entrée ; pas de certification PIT historique. Maximum ≠ PnL ni TP
avant SL. Aucun SQL/API/fit/ordre/batch modifié ; calcul hors ligne terminé.
V2 canonique : `us_news_positive_path/20261014-v2`.
[Résultats et limites](news_positives_parcours_h20_20261014.md).

## 2026-10-14 — Réutilisation des anciens signaux directionnels faibles

Audit de E2/E3, volatilité/momentum, surprise EPS, révisions EPS, options et prix
d'ouverture. Les confirmations sont négatives, insuffisantes ou sur une autre
cible/horaire. Combinaison OOF et complémentarité déjà NO_GO ; 17 anciens chemins
OOF absents après remise à zéro, pas de restauration. DDR-5 : la jointure sur
earnings_date ne démontre pas disponibilité/vintage PIT, réserve documentée.
Consensus EODHD : 959 094 lignes mais trois snapshots 11–13 octobre, qualifications
fiscales/unités/PIT encore fausses, pas d'issue H20 mature. Pas de stacking lancé.
[Inventaire et qualification](signaux_directionnels_faibles_audit_20261014.md).

## 2026-10-14 — Oracle parcours : filtre d'entrée univarié NO_GO

GO après audit des pertes. 173 features figées + score de référence + neuf
macro, TOP10 primaire et TOP20/50 robustesse. TP20 avant SL10, entrée J+1,
vingt séances, disponibilité J22 ; expiration positive reste « autre issue ».
Dix folds LightGBM originaux rescored sur toute la population observable,
sélection TOP avant labels, pas sur les anciens OOF filtrés par qualité future.
Orientation 2018–2021, validation purgée 2022, confirmation 2023–2026 ; gates
0,55/0,53/0,52, couverture 90 %, maxT en blocs 63 séances, 999 tirages figés.
Macro/lineage dérivé réservés, pas de veto promu ni de training/backtest/SQL écrit.
v1 arrêté sur le type nullable d'identifiants du tape récent, scores historiques
reproduits ; adaptation locale de lecture corrigée, données/modèles intacts.
v2 lancé à 00:16 Paris, PID 38888 ; 27 tests ciblés passent.
**Terminé à 00:18 Paris**, sources finales vérifiées. 96 500 candidats TOP50,
1 930 dates ; dix anciens OOF reproduits exactement sur leurs 2 146 823 lignes,
scores recalculés sur 2 152 562 lignes observables avant labels. 183 colonnes,
549 fiches feature/TOP : zéro piste sélectionnée avant confirmation. Meilleure
AUC quotidienne orientée découverte TOP10 0,5321, validation 2022 0,4986 ;
p maxT minimale 0,817. Verdict `NO_STABLE_UNIVARIATE_ENTRY_SEPARATION`.
Macro descriptive non certifiée PIT, RVX absent. Pas d'entraînement ni nouveau
replay ; piste univariée clôturée, aucune conclusion globale sur le multivarié.
[Protocole, source et suivi](oracle_path_filtre_entree_separabilite_20261014.md).

## 2026-10-13 — Oracle parcours : audit des pertes terminé

Neuf portefeuilles d'amplitude LightGBM archivés, aucun nouveau replay ou fit.
1 388 positions/cas avec chemins internes qualifiés ; portefeuilles recouvrants,
pas observations indépendantes. TOP10 2025 : 81 pertes, 62 baisses dominantes
sans TP20, six TP20 ultérieurs mais après SL. PnL brut −174,99 USD, coûts 46,74,
net −221,73 ; onze gaps sous SL, excès 159,72 USD. Les remises en entrée et
SLIDE perdants en 2025 sont positifs en 2026 : pas de veto uniforme justifié.
TOP20/TOP50 2024 : trades/décisions/courbes identiques, rang max exécuté 12.
26 tests ciblés passent. État `COMPLETED_RETROSPECTIVE_AUDIT` à 23:54 Paris,
sources vérifiées avant/après calcul ; aucun SQL/API/ordre/règle modifié.
Résultats dans `us_oracle_path_loss_audit/20261014-v1` (identifiant de dossier),
[interprétation et limites](oracle_path_audit_pertes_20261013.md).

## 2026-10-13 — Oracle parcours LightGBM : replay économique lancé

GO utilisateur après comparaison d'amplitude et challenger LSTM. LightGBM
original figé, dernier fold 2023-01-05 ; CatBoost reste le champion de validation
de ce fold, LightGBM est ici un choix opérationnel explicite. TOP10/20/50 titres
par score, LONG-only non appris, TP20/SL10, sans trailing, vingt séances depuis
l'entrée J+1. Neuf portefeuilles annuels de 4 000 USD, moteur partagé et coûts.
Univers figé de 1 790 titres, aucune intersection ATR ; sizing ATR natif conservé.
2024/2025 avec leurs queues de liquidation ; 2026 limité aux décisions jusqu'au
2 septembre, sorties jusqu'au 2 octobre, faute de macro du 5 au 9 octobre.
Pas de filtrage sur labels futurs ni remplacement des candidats non qualifiés.
66 tests passent ; lancement vérifié à 23:24 Paris, PID lanceur 34616.
**Terminé à 23:34 Paris, neuf cas vérifiés** : rendements TOP10/20/50 2024
−1,07/−1,84/−1,84 %, 2025 −5,54/−4,49/−2,98 %, 2026 partiel
+9,23/+10,44/+9,01 %. Pas d'avantage LONG annuel constant ni de promotion.
Pas de SQL écrit,
d'entraînement, d'ordre ou de promotion ; suivi et réserves dans le
[protocole économique](oracle_path_backtest_economique_20261013.md).

## 2026-10-13 — Oracle parcours : challenger LSTM terminé, pas d'avantage stable

GO après confirmation LightGBM/CatBoost 2024–2026. LSTM global avec attention,
40 séances/173 features + masques, hidden 64, une couche, seed 42, max 10 époques,
patience 3, meilleure AUC validation. Dix folds identiques, cibles/rangs inchangés.
Copies LightGBM/CatBoost réentraînées sur les mêmes endpoints de séquences,
originaux intacts. Puis modèles du dernier fold figés pour 2024–2026.
Données des archives existantes uniquement, pas de SQL/ordre/promotions.
Population commune et couverture explicites ; pas une comparaison d'architecture
pure ni un PnL. 121 tests ciblés passent, dont un entraînement GPU réel.
Lancement vérifié à 21:28 Paris, PID 17772 ; cache construit, dix folds reconstitués,
premier fold apparié engagé. Aucun résultat LSTM historique encore conclu.
v1 interrompu après sauvegarde de l'époque 1 par une erreur du callback
de progression (`epoch` transmis deux fois). Correction de suivi seulement,
test ajouté ; reprise **v2 à 21:34**, cache/checkpoints contrôlés, protocole
scientifique inchangé. Le statut actif est dans `oracle_path_lstm/20261013-v2`.
PID actif 6284, premier fold/époque 3 vérifié RUNNING ; 122 tests passent après correctif.
État final v2 **COMPLETED à 22:54 Paris** : dix folds, 2 136 465 lignes OOF et
1 237 285 scores de confirmation. Hashes/source/causalité valides, scores finis,
zéro doublon. TOP10 précision (copies appariées) LightGBM / CatBoost / LSTM :
2024 **70,67 / 71,23 / 71,19 %** ; 2025 **78,32 / 78,08 / 79,96 %** ;
2026 partiel **76,54 / 76,54 / 72,16 %**, sur 153/173 dates matures communes.
Amplitude TOP10 LSTM : **21,00 / 28,16 / 27,11 %** pour ces trois années.
Bénéfice limité au TOP10 de 2025, pas TOP20/50 ; recul sur toutes les tailles
en 2026. Époque 1 retenue dans chaque fold, arrêt après 4 : compatible avec
surapprentissage/optimisation inadéquate, pas bug démontré. Une seule seed et
architecture testées ; pas de généralisation à tous les LSTM, aucun PnL.
**Pas de promotion du LSTM**, aucune nouvelle expérience lancée après audit.
[Protocole, budget, checkpoints et suivi](oracle_path_lstm_comparaison_20261013.md).

## 2026-10-13 — Oracle parcours : confirmation 2024–2026 lancée, résultats en attente

GO reçu après comparaison 2018–2023. Modèles fixes du fold 2023-01-05 : LightGBM,
CatBoost et champion de validation CatBoost. Dernières disponibilités des labels
train 2022-07-06 et validation 2023-01-04 : pas de fit sur toute l'année 2023.
Univers/profil figés 1 790 titres/173 features. Lectures SQL uniquement, aucun
training, recalibration, ordre, promotion ni nouvelle sélection sur le test.
Décisions 2024-01-01 → 2026-10-09 ; as-of 2026-10-09, maturité J+21 théorique
jusqu'au 2026-09-10. TOP10/20/50 d'origine conservés avant exclusions de
résultats manquants ; couverture et métriques conditionnelles séparées.
Calcul lancé à 20:50 Paris, PID 1752, progression dataset vérifiée (18/72).
280 tests ciblés passent. Aucun résultat empirique encore conclu.
[Protocole détaillé et suivi](oracle_path_confirmation_2024_2026.md).

## 2026-10-13 — Oracle parcours : comparatif tabulaire terminé, avantage CatBoost non stable

LightGBM/CatBoost sur mêmes features, labels et folds ; champion par AUC de
validation uniquement, égalité exacte LightGBM. Les deux poids et diagnostics
OOF sont conservés, tailles 10/20/50 titres distinguées des TOP10/20 %.
Calcul terminé à 20:32:52 Paris : 10 folds, 173 features, 2 146 823 lignes et
1 260 séances OOF (2018-07-05 → 2023-07-07), zéro doublon, hashes vérifiés.
Sur les 10 premiers titres : précision LightGBM **85,51 %**, CatBoost **86,89 %** ;
amplitude moyenne **35,29 % / 36,08 %**. Ce sont des vrais TOP20 % d'amplitude
capturés, pas trades gagnants ou direction. AUC agrégées **0,7991 / 0,8088**.
CatBoost gagne seulement 5/10 folds sur précision/amplitude TOP10 ; avantage
moyen principalement porté par le second semestre 2020. Sur les neuf autres
folds, delta précision −0,106 point et amplitude −0,351 point. Diagnostic
rétrospectif, pas une règle d'exclusion. Champions de validation : 6 CatBoost,
4 LightGBM, précision TOP10 agrégée 85,33 % ; pas d'amélioration de cette politique.
SQL en lecture seule, sans promotion de modèle ni ordre. Aucun test 2024–2026
ni PnL encore réalisé avec ces modèles. Pas de LSTM initial.
[Protocole et suivi](oracle_path_comparaison_20261013.md).

## 2026-10-13 — Oracle parcours H20 : raccordement technique, pas une nouvelle performance

Case parcours cochée par défaut, TP avant SL décochée. CLI predict, sélecteurs
IHM, table des scores + lineage compagnon, adaptateur `oracle_path_policy`,
gate risque exact date/batch/tradable et backtest `extreme_gate` raccordés.
Validation finale : 631 tests ciblés passants, dont vingt tests serving dédiés
avec LightGBM local. Deux tests de configuration obsolètes corrigés sans
changer l'horaire du batch ni restaurer un modèle supprimé.
Un modèle d'amplitude unique, aucune direction LONG/SHORT apprise. Politique
`long_only` explicite ou `abstain`, LLM séparé/PAPER uniquement. Kelly interdit
pour la force de rang. Aucun nouveau training réel, PnL, ordre broker ni
promotion de batch lancé pendant l'intégration.
[Contrat, utilisation et tables](oracle_path_training.md).
Ancien test de reset dangereux corrigé et garde de production ajoutée ;
[incident, attribution et limites](securisation_tests_reset_20261013.md).

## 2026-10-13 — Nouveaux modèles annuels TP20/SL10 : neuf cas vérifiés

Après la remise à zéro, modèles `f62825` (2024), `f1b59f` (2025), `9be3d2`
(2026) fournis par l'utilisateur. Contrats TP20/SL10 vérifiés : 1 790 titres,
173 features identiques. Folds retenus respectivement 2023-12-05, 2024-12-05
et 2025-12-10, fit et validation disponibles avant toute décision testée.
LONG uniquement, TOP10/20/50, capital annuel 4 000 USD, sans trailing,
2026 partiel jusqu'au 3 septembre. Aucun entraînement, SQL ou ordre broker.
Quatorze tests passent ; neuf cas terminés, zéro échec. Audit final
`NINE_CAUSAL_ANNUAL_CASES_VERIFIED`, cash réconcilié, aucune position résiduelle.
Contrats enregistrés : fins 2024-11-30 et 2025-11-30 pour les deux premiers,
contrairement aux 31 décembre annoncés ; troisième fin 2026-09-30 conforme.

| Année | TOP10 | TOP20 | TOP50 |
| --- | ---: | ---: | ---: |
| 2024 | +1,29 % | −7,06 % | −7,06 % |
| 2025 | +2,68 % | −4,53 % | +10,44 % |
| 2026 partiel | +9,73 % | +11,40 % | +11,40 % |

Amélioration 2025 face à l'ancien `6d6569`, mais forte dégradation TOP20/50
en 2024 et perte de rendement sur toutes les tailles en 2026. Pas de domination
stable ni promotion ; pas de nouveau challenger entraîné. Rapport détaillé
par année : gains/pertes, taux gagnants/perdants, capital final et DD maximal.
[Protocole, suivi et réserves](oracle_modeles_annuels_20261013.md).

## 2026-10-13 — Remise à zéro des modèles US

Suppression autorisée de tous les modèles US et des données ML associées :
seize tables ciblées vidées, 33 campagnes SQL, 19 dossiers de modèles US,
champions Oracle et poids de recherche identifiés. Suppression directe,
aucune nouvelle archive de modèles. Sources, CN/FR, ordres/fills/positions
et rapports historiques conservés. Les essais ci-dessous conservent leurs
conclusions mais ne disposent plus des poids supprimés pour une reprise.
Configuration d'entraînement TP20/SL10 ; ancien serving/configuration figée
retiré. Aucun nouveau training ou test économique lancé.
[Périmètre, contrôles et réserves de récupération](remise_a_zero_us_20261013.md).

## 2026-10-13 — Trois challengers TP20/SL10 terminés : aucun avantage robuste à promouvoir

GO explicite pour `model-factory-20261012183840-6d6569`, dans l'ordre :
filtre d'entrée avec TP20/SL10 inchangés ; sortie quotidienne avec stop dur ;
choix TP/SL prédéfini et sizing adapté. **Pas de réduction progressive
d'exposition**, pas de cumul des challengers ni modification live.
Fit OOF 2018–2021, validation 2022, trois années exploratoires 2024–2026
partiel ; TOP10 primaire, TOP20/TOP50 secondaires. 36 nouveaux replays
terminés, zéro échec en version finale :27 cas des trois expériences et9
contrôles de sizing. 59 tests ciblés, audit `THREE_CHALLENGERS_VERIFIED`.

| Année | Baseline TOP10 | Sortie quotidienne | TP/SL personnalisés |
| --- | ---: | ---: | ---: |
| 2024 | −2,26 % | −2,01 % | +14,22 % |
| 2025 | −12,01 % | +4,96 % | −12,23 % |
| 2026 partiel | +28,71 % | +1,83 % | +5,67 % |

Le filtre au seuil figé0,50 n'ouvre aucun trade ; AUC de validation0,50021,
scores de test0,4121–0,4286. Aucun gain démontré par cette abstention totale.
Sortie quotidienne avec SL10/TP20 durs : DD TOP10 réduit sur les trois années,
mais fort sacrifice de gains en2026 et pertes nouvelles sur TOP20/50 en2024.
TP/SL personnalisés : avantage2024 TOP10,2025 non corrigée, gains2026 sacrifiés.
Les profils choisis sont presque toujours TP10/SL7 ; pas de preuve que la
personnalisation apporte plus qu'un tel profil fixe. Aucun test supplémentaire
de profils/seuils lancé après lecture des résultats.

Le contrôle TP20/SL10 avec sizing adapté reproduit exactement les neuf
baselines, trades compris. Inférences des cinq heads, profils exécutés,
chronologie, candidats, disponibilité des labels, cash et sourcehashes vérifiés.
V1 bloquée par une queue de features vide ; V2 corrige seulement l'alignement
d'index du benchmark. Poids d'entrée/sortie et labels OOF inchangés, canaris
et causalité par préfixe vérifiés. Versions échouées conservées.
Pas d'entraînement de l'Oracle original, SQL, broker, batch ou configuration
live modifiés. Aucun challenger promu ou empilé ; tests déjà observés,
réserves survivants/secteurs/prix/vintages inchangées.
[Protocole et résultats détaillés](oracle_challengers_20261013.md).
Artefacts : `artifacts/research/us_oracle_challengers/20261013-v2`.

## 2026-10-13 — Garde progressive Oracle TOP50 : NO-GO intégration

GO utilisateur « fait ton choix » : une seule règle figée, pas de modèle
supplémentaire. TP20/SL10 `6d6569`, TOP50 LONG, mêmes scores/prix/coûts/lifecycle
que la baseline. À J, rendement cinq séances d'un panier composé des TOP50
connus chaque veille ; baisse absolue et relative SPY confirmée deux/quatre
séances → risque de nouvelles entrées plafonné à 50/25 %, reprise confirmée.
Régime macro/B4, stops, TP et échéance vingt séances inchangés. Cinq séances
initiales de warmup à 25 %, historique continu, capital annuel 4 000 USD.

| Année | Rendement baseline → garde | DD baseline → garde |
| --- | ---: | ---: |
| 2024 | +16,44 % → +5,02 % | −8,46 % → −9,16 % |
| 2025 | −6,05 % → −3,00 % | −16,26 % → −18,25 % |
| 2026 partiel | +21,43 % → +7,38 % | −9,10 % → −7,92 % |

La baisse de perte annuelle 2025 ne valide pas la protection : signaux de
février −482,42 USD contre −424,27 USD, DD aggravé, réduction B4 retardée du
3 au 27 mars par la trajectoire différente du portefeuille. L'exposition
effectivement atteinte peut augmenter malgré des tailles plafonnées, car
les entrées/slots et protections de portefeuille sont dépendants du chemin.
Forte perte de rendement en 2024/2026 : règle non intégrée ni réoptimisée.

Trois nouveaux replays terminés, 46 tests ciblés passent. Audit des trois
années, des candidats, de la causalité par préfixe, protections, cash et
empreintes : `THREE_YEARS_AND_CAUSAL_TAPE_VERIFIED`. Années déjà observées,
réserves survivants/secteurs actuels/prix et vintages non certifiés inchangées.
Aucun training, SQL, broker, configuration live ou batch modifié ; aucun
challenger ML suspendu lancé. [Protocole et résultats](oracle_exposure_guard_20261013.md).
Artefacts : `artifacts/research/us_oracle_exposure_guard/20261013-v1`.

## 2026-10-12 — Trois nouveaux modèles Oracle, TOP50 : neuf cas comparables

Identifiants utilisateur : `834576` **parcours H20**, pas Oracle terminal ;
`a769bb` TP20/SL7 ; `6d6569` TP20/SL10. Même univers de 1 790 titres, mêmes
173 features et fold 2023-01-05, poids figés. Aucun nouveau training, SQL,
batch, ordre broker ou challenger d'entrée/sortie/sizing lancé.

Comparaison des classements, **LONG uniquement, TP20/SL10 commun aux trois**,
trailing OFF, vingt séances, 4 000 USD réinitialisés par cas, contraintes et
coûts natifs, mêmes inputs réparés et lifecycle. Les noms SL7/SL10 décrivent
les labels d'entraînement, pas des protections différentes dans cette expérience.
2026 : décisions jusqu'au 3 septembre puis dénouements ; pas une année complète.

| Année | Parcours H20 | Training TP20/SL7 | Training TP20/SL10 |
| ---: | ---: | ---: | ---: |
| 2024 | +6,00 % | +2,03 % | +16,44 % |
| 2025 | −7,84 % | −13,98 % | −6,05 % |
| 2026 partiel | +8,64 % | +17,36 % | +21,43 % |

TP20/SL10 meilleur rendement des trois cohortes, mais 2025 reste perdante.
TP20/SL7 a le DD minimal 2026 (−5,79 % contre −9,10 % pour TP20/SL10), pas
sur les deux années précédentes. Neuf cas achevés et audités : mêmes candidats
avant inférence/prix/macro/lifecycle, protections et cash contrôlés ; les trois
références TP20/SL10 reproduisent exactement la baseline précédente.
Réserves communes survivants/secteurs actuels, vintages macro non certifiées,
prix ajustés fournisseur et corporate actions simulées ; aucune promotion LIVE.

Artefacts : `artifacts/research/us_three_oracle_comparison/20261012-top50-v1`,
rapports par année et global avec gains/pertes, compteurs, DD, tapes par cas,
`completion-audit.json`. [Protocole et résultats complets](comparaison_trois_oracles_top50_20261012.md).

## 2026-10-12 — Nouveau batch TP20/SL10 : baseline 2024–2026, neuf cas vérifiés

Modèle utilisateur `model-factory-20261012183840-6d6569`, deux têtes entraînées
TP20/SL10 ; dernier fold archivé utilisable 2023-01-05, pas un refit implicite
de tout 2023. Baseline **LONG uniquement**, TOP10/20/50, 4 000 USD par année,
TP20/SL10 au fill J+1, trailing OFF, sortie à l'ouverture de la 21e séance.
Décisions 2026 arrêtées au 3 septembre ; cohortes dénouées ensuite.

V1–V5 conservent les échecs AVB/TOELY. Features AVB et volumes BAND/GPRE/ATEX
raccordés aux prix locaux, rangs recalculés sans fit : scores 2024/2025 inchangés.
V6 qualifie TOELY → TELWY via les corporate actions Alpaca et les prix EODHD
archivés du successeur ; aucun titre retiré, aucune imputation de prix manquant.
Neuf cas terminés, contrats SL/TP/expiry et cash vérifiés, portfolios clos,
six références 2024/2025 reproduites exactement sur trades et compteurs.

Rendements TOP10 / TOP20 / TOP50 :

- 2024 : **−2,26 % / +16,44 % / +16,44 %**.
- 2025 : **−12,01 % / −7,03 % / −6,05 %**.
- 2026 partiel : **+28,71 % / +21,43 % / +21,43 %**.

TOP10 2026 : capital final 5 148,37 USD, net +1 148,37 USD, 140 positions,
51,43 % gagnantes, DD maximal −8,66 %. TOP20/50 identiques en 2024 et 2026
sur les trades exécutés, pas seulement les chiffres arrondis.
Recherche réservée : survivants/secteurs actuels, données ajustées actuelles,
macro/selector vintage non certifiée, migration de protections simulée et
exécutabilité historique Alpaca des ADR OTC non démontrée. La perte 2025
empêche de déclarer un avantage stable ou une promotion LIVE.

**Arrêt demandé par l'utilisateur après baseline : aucun challenger lancé.**
Les pistes filtre d'entrée, sortie quotidienne et TP/SL personnalisés restent
des protocoles préparatoires, nécessitant nouveau GO et qualification lifecycle.
Résultats : `artifacts/research/us_oracle_tp20_sl10_new/20261012-v6`, rapports
annuels, `baseline-report.md/json`, `completion-audit.json` et tapes par cas.
[Protocole, chiffres et limites](oracle_tp20_sl10_new_baseline_and_challengers_20261012.md).

## 2026-10-12 — Oracle SHORT forcé TP20/SL10 : six cas, NO-GO promotion

Demande utilisateur : forcer SHORT uniquement sur la tête SHORT figée, TOP10,
TOP20, TOP50, mêmes inputs réparés 2025 et décisions 2026 jusqu'au 3 septembre.
TP20/SL10 depuis le fill J+1, sans trailing, rachat à l'ouverture de la 21e
séance détenue ; 4 000 USD réinitialisés par cas. Aucun entraînement, SQL,
appel fournisseur, ordre broker ou changement de réglage PAPER/LIVE.
Contrôle natif TOP10 2026 : zéro trade, SHORT autorisé seulement sur deux dates
CP. Scénario forcé distinct : permission SHORT en NORMAL ajoutée explicitement
pour cette recherche, sans bypass des autres contraintes/cash-only/close-only.
Cap natif cinq SHORT, actions entières, emprunt supposé disponible et 0,3 %/an ;
locates/rappels/taux historiques/dividendes compensateurs non modélisés.
RARE exposait un défaut de partial fills synthétiques : 9 → 8,999999999 → 8
au commit. Contrôles V1/V2 conservés FAILED ; remplissages SHORT entiers corrigés,
pas de modification du chemin LONG par défaut. 240 tests ciblés passent.
Grille finale `short-forced-grid-20261012-v1` : **6/6 terminés exploratoires**, 347
positions auditées, empreintes vérifiées, cash max 2,73e-12 USD. TOP10 2026
reproduit exactement le contrôle V3 sur trades économiques.
Rendements 2025 / 2026 : TOP10 **+1,54 % / −14,50 %**, TOP20 **+1,21 % /
−14,10 %**, TOP50 **+1,21 % / −10,64 %**. DD 2026 −16,09 / −16,11 / −15,91 %.
Le profit LONG antérieur ne s'inverse pas simplement pour produire un SHORT.
NO_GO_FORCED_SHORT_PROMOTION_TP20_SL10 ; ni avantage stable, ni emprunt historique
qualifié, ni serving promu. Pas d'optimisation sur les pertes 2026.
[Protocole, résultats, comptes et limites](oracle_short_tp20_sl10_20261012.md).

## 2026-10-12 — Trailing Oracle TP20/SL10 : 35 cas vérifiés, NO-GO promotion

Précision utilisateur avant lancement : TP20/SL10 fixe. Trailing10 primaire,
sensibilités 5 et 15 %, deux modèles déjà figés, TOP10/20/50, 2025 et décisions
2026 jusqu'au 3 septembre. 36 nouveaux cas face aux références OFF déjà auditées.
Activation uniquement lorsque le stop suiveur ne relâche plus le SL initial ;
plus haut observé en J applicable à partir de J+1, gaps et collisions conservateurs,
vingt séances détenues puis sortie à l'ouverture de la 21e séance.
Recherche LONG seule : aucune production, SQL, entraînement ou ordre courtier.
24 tests nouveaux passent ; quatre cas de contrôle V2 terminés, deux OFF reproduits
exactement, 296 sorties trailing contrôlées avec les plus hauts antérieurs.
Campagne terminée dans `trailing-grid-20261012-v1` : 35 cas stricts vérifiés,
un cas ancien TOP50/trailing5 2026 bloqué par LBRDK/20 juillet à volume nul.
Statut global conservé FAILED/PARTIAL_FAILED ; aucun PnL du cas arrêté n'est publié.
8 565 transactions et 6 227 sorties trailing auditées contre high antérieur,
activation sans relâcher le SL et gap au prix d'ouverture ; cash max 5,00e-12 USD.
Tous les 18 cas du nouveau modèle terminent : trailing moins rentable dans 17/18,
DD amélioré dans seulement 2/18. TOP10 nouveau sans trailing +12,39 % / +18,93 %,
trailing10 −0,09 % / +7,90 % ; trailing15 +0,84 % / +15,97 %.
Ancien trailing5 meilleur en 2025, non confirmé sur les cas 2026 terminés.
Piste SIP LBRDK archivée mais OHLC différents aussi : pas de volume opportuniste
ajouté ; identité/chemin, inputs et scores communs à qualifier avant reprise.
Régression ciblée complète : 192 tests passent.
NO_GO_TRAILING_PROMOTION_TP20_SL10 ; ni optimum, entraînement, SQL ou live.
Rapport indépendant partiel : `partial-summary.json` / `partial-summary.md`.
[Protocole et suivi](oracle_trailing_grid_20261012.md).

## 2026-10-12 — Grille TP/SL 2025–2026 terminée, 2026 débloqué

Warm-up AVB/SPY archivé en SELECT uniquement. Contrôle de 380 dates × 129 features
antérieures à l'anomalie sans écart ; 405 lignes AVB régénérées et rangs quotidiens
communs recalculés, mêmes modèles entraînés. Scores 2025 strictement inchangés ;
AVB ne figure plus dans TOP10/20/50 du nouveau modèle, sans exclusion de l'univers.
Deux contrôles stricts TOP10 2026 terminés, cash réconcilié, aucune fraction
inconnue : TP20/SL7 ancien +9,03 %, nouveau +21,20 % après les dernières sorties.
Trois corrections de volume fournisseur déjà archivées, BAND/GPRE/ATEX le 18/06,
intégrées également aux features et rangs communs : 365 dates × 129 features
par titre avant correction sans écart. Scores 2025 inchangés ; 172 anciens scores
2026 changent, aucune nouvelle tête ne change. Ces preuves restent non PIT.
Campagne de cinq couples TP/SL + référence commune, deux années, deux modèles
et TOP10/20/50 : **72 cas terminés strictement, aucun échec**, V2 finale. Les
36 cas 2025 sont réutilisés après preuve exacte des inputs jusqu'à la queue
du 30/01 ; tous les cas 2026 repartent de zéro. V1 conservée : six échecs BAND.
14 119 transactions et cash vérifiés, erreur maximale 6,37 × 10⁻¹² USD ;
168 tests ciblés passent. Nouveau LONG supérieur dans 35/36 comparaisons,
exception TOP50 2026 TP10/SL7. TOP10 nouveau TP20/SL5 : +17,11 % en 2025,
+11,21 % en 2026 ; TP20/SL10 : +12,39 % / +18,93 % ; référence +7,33 % / +21,20 %.
Pas de couple dominant tous les nombres/périodes, ni GO LONG/SHORT ou live.
Aucun entraînement,
SQL écrit, modèle modifié, changement de production ou ordre courtier.
[Protocole, résultats complets et réserves](oracle_tp_sl_grid_20261012.md).

## 2026-10-12 — Rejeu AVB 2026 : lifecycle livré, validation prédictive réservée

État historique du premier scénario ; remédiation et grille finales ci-dessus.

Six scénarios LONG terminés, mêmes scores figés et TOP10/20/50 ; trois contrôles
stricts restent bloqués par la valeur/date inconnues des fractions. AVB converti
une fois en 2,793 actions du successeur, protections et expiry conservés ; aucun
prix post-radiation AVB fabriqué ni titre retiré. 657 dates rapprochées en SIP :
632 prix d'origine inchangés, seulement 25 dates de base mixte restaurées.
**Une contamination des features est confirmée** : fausse baisse AVB −63,69 %
le 13/07 contre +1,40 % en prix d'origine. Les sélections du nouveau modèle sont
donc réservées malgré le raccordement d'exécution. Son scénario cash + actions
entières, créance non valorisée exclue, donne +18,60 % / +17,47 % / +17,47 % après
sorties ; ce n'est ni une validation prédictive ni un rendement complet du
patrimoine. Aucun entraînement, score modifié, SQL écrit ou ordre courtier.
15 nouveaux tests spécifiques réussis ; erreurs de réconciliation cash <10⁻¹¹ USD.
[Rapport qualifié, réserves et traitement d'une exclusion AVB](oracle_merger_replay_2026_20261012.md).

## 2026-10-12 — Comparaison figée ancien/nouveau Oracle : TOP10/20/50

État historique, avant correction des features AVB/volumes ; la grille finale
ci-dessus remplace les résultats 2026, sans effacer les premières archives.

Nombres de titres, pas pourcentages. Deux branches figées, même univers de
1 790 titres et même archive de features, période externe 2025 → 03/09/2026.
Ancien Oracle H20 corrigé contre tête LONG TP-avant-SL du batch `867a1e`.
Même SL 7 %, TP 20 %, entrée J+1, expiry 21e séance à l'ouverture, sans trailing.
Mesures par candidat terminées : aucune des six comparaisons annuelles/count
ne démontre un taux TP supérieur pour le nouveau modèle. Direction automatique
0,55 : uniquement quelques SHORT 2025 sans TP, abstention complète en 2026.
**Six portefeuilles 2025 terminés** : cohorte close ancien/nouveau LONG,
TOP10 −5,42 % / +7,33 %, TOP20 −3,61 % / +12,05 %, TOP50 −4,91 % / +17,37 % ;
drawdowns plus faibles pour le nouveau. La queue ajoute janvier 2026 ; les
rendements au 31/12 sont distingués dans le rapport. **2026 non confirmé** :
remédiation cash-only terminée ; neuf portefeuilles complets / trois bloqués.
Ancien 2026, cohorte close : TOP10 +6,11 %, TOP20 −1,01 %, TOP50 +4,53 %.
Nouveaux replays bloqués par
la conversion réelle AVB → VMRK au 17/08. Pas de titre retiré après observation,
de liquidation fictive, de prix remplis, de promotion ni changement en production.
Une révision de `selector_short_score`
en SQL est documentée ; les inputs communs archivés ne sont pas écrasés.
130 tests ciblés réussis (64 modèle/audit, 66 comparaison/replay).
Bootstrap descriptif par blocs de vingt séances, inconnus conservés avec bornes.
Aucun entraînement, SQL écrit ou ordre courtier. Diagnostic borné AVB via
Alpaca SIP en GET uniquement et preuves publiques émetteur de la fusion.
[Protocole et résultats](oracle_barrier_comparison_top10_20_50_20261012.md).

## 2026-10-12 — Oracle TP avant SL : première campagne réelle et audit TOP10

Batch utilisateur `model-factory-20261011221400-867a1e` terminé : 1 790 titres,
173 features, 12 folds, OOF 2018-07-05 → 2024-07-09 (2025/2026 non testées).
Audit sur les dix premiers titres par séance, pas TOP10 % ; TP 20 % avant SL 7 %,
vingt séances, entrée J+1, seuil et modèles inchangés, inconnus non remplacés.
TOP10 LONG : TP 24,41 %, SHORT : 16,42 %. Maximum des deux scores puis argmax
sans seuil (diagnostic séparé) : 22,05 % contre 24,18 % toujours LONG sur les
mêmes observations qualifiées. Politique figée seuil 0,55 : 403 choix / 15 120,
24,63 % de TP contre 25,87 % toujours LONG sur les mêmes 402 choix qualifiés.
Argmax dégradé en 2023 et 2024 partielle ; en 2024, 1 241 SHORT / 59 LONG,
TP 8,15 % contre 20,38 % toujours LONG sur les mêmes candidats. Scores SHORT
surestimant globalement la fréquence TP 2024, sans preuve que la calibration
résoudrait le problème. Aucun calibrateur appris sur le test, aucun bug déclaré.
Contrôles de checksums, chronologie et comptages ; 64 tests ciblés passent.
Aucun réentraînement, modèle modifié, SQL écrit, ordre ou PnL portefeuille.
Verdict : classement par sens informatif, choix LONG/SHORT **non promu**.
[Protocole, résultats annuels/folds et suite](oracle_barrier_top10_audit_20261012.md).

## 2026-10-11 — Collecteur consensus EODHD prospectif

Souscription Calendar & News signalée par l'utilisateur ; compte et Trends HTTP 200.
194 lignes reçues sur deux titres en un appel par le nouveau collecteur, sans
écriture SQL pendant ce smoke. Nouvelle table dédiée et migration 0099 ;
aucune table Yahoo utilisée. Batch `eodhd_consensus_snapshot` initialement livré
désactivé, puis activé à la demande utilisateur ; 22h15 Paris / secours
conditionnel 4h15, notifications. Collecte élargie aux symboles de stock_bars_daily.
Dates fiscales conservées sans leur attribuer une disponibilité historique PIT.
Révisions baisse 7 jours absentes : NULL, non zéro. Aucun nouveau résultat ML.
Remédiation du même jour : le seuil de consensus 95 % est limité au fichier
tradable (1 778/1 790 déjà couverts, 99,33 %), les réponses vides et symboles
invalides sont distingués des pannes techniques. Un symbole 404 ne coupe plus
les sous-lots suivants ; smoke sans SQL sur ACHR.WS + ALLO : un identifiant
invalide, ALLO reçu avec 84 lignes, zéro panne technique. Compteurs d'échec
partagés entre module importé et CLI `python -m` ; anciens runs non réécrits.
[Mise en service et contrat](../operations/eodhd_consensus_snapshot.md).

## 2026-10-11 — Audit de remplacement des barres US EODHD par Alpaca SIP

Deux études de recherche, sans SQL écrit ni changement de production :
[échantillon de 24 titres et sensibilité du champion Oracle au volume](us_daily_alpaca_eodhd_oracle_audit.md), puis
[univers entier, janvier–septembre 2026](us_sip_daily_universe_2026_audit.md).
1 790 titres interrogés, 1 692 avec historique SIP, 313 408 barres comparées aux lignes locales toutes marquées EODHD.
99,501 % des couples titre/date ont leurs quatre prix à moins de 1 % ; 98 absences, dont 96 OTC identifiés actuellement.
1 563 couples sur 148 titres divergent de plus de 1 % ; contrôle raw/split des vingt principaux cas effectué.
Volumes quasi figés locaux repérés ; aucun prix ni volume corrigé.
436 correspondances supplémentaires par remapping sont archivées séparément, non intégrées automatiquement.
Verdict : candidat sérieux à la substitution sur un périmètre qualifié, pas remplacement intégral validé ni résiliation EODHD.
L'effet économique et les classements Oracle complets ne sont pas testés dans l'audit étendu.

## 2026-10-10 — Nouvelle désactivation de la collecte analystes Yahoo US

L'utilisateur a de nouveau désactivé `analyst_snapshot_collection`.
État vérifié dans `batch.yaml` : `enabled: false`,
`BLOCKED_YAHOO_AUTOMATED_ACCESS`. La réactivation temporaire et le retrait
de l'expiration décrits plus bas sont historiques, plus l'état courant.
Les données restaurées et les analyses sont conservées ; aucun effacement,
appel fournisseur ou changement de tâche Windows effectué pour cette mise à jour.
EODHD Calendar & News envisagé pour la collecte prospective, sans activation
ou achat confirmé. [État actuel](yahoo_analyst_pit.md).

## 2026-10-10 — Restauration consensus Yahoo et premier test directionnel

Sauvegarde du 4 octobre : 1 080 167 lignes réinjectées dans les six tables
analystes, sans écrasement ; contrôle ultérieur, zéro ligne archivée manquante.
Analyse sur les 1 790 titres tradables actuels, disponibilité PIT validée,
entrée prochaine ouverture, H3/H5/H10/H20 sans entraînement.
Révisions EPS nettes 30 jours : H10 AUC 0,679 sur dix dates ; TOP20 des scores,
D10 16,53 % contre 10,47 %, D1 6,59 % contre 10,23 %. Pas encore de révisions
matures à H20. Objectifs H20 instables et augmentant aussi D1 ; recommandations
sans gain de sélection TOP20. Échantillon court et chevauchant, aucune promotion
ni preuve économique. Quatre tests ciblés passent.
[Protocole, restauration et résultats](analyst_archive_restore_directional_20261010.md).

Suite du même jour : contrôle de momentum20 et des secteurs actuels non PIT,
sans entraînement. Sur la même couverture H10, AUC révisions30 brutes 0,695,
neutralisées 0,595 ; le TOP20 neutralisé donne D10 7,16 % contre baseline
11,26 %, malgré une AUC supérieure à 0,5. Les dix dates H10 ne fournissent
qu'une date sans chevauchement. Aucun GO économique : continuer la collecte
et confirmer sur de nouvelles périodes. Objectifs/recommandations testés sans
avantage de sélection convaincant ; niveaux EPS/revenus, nombre d'analystes et
références EPS J−7/30/60/90 non testés isolément. Un mois de snapshots ne crée
pas quatre mois de décisions PIT. Un test de contrôle supplémentaire passe.

## 2026-10-10 — Historique : réactivation temporaire Yahoo US, arrêt manuel

Sur GO explicite de l'utilisateur, `analyst_snapshot_collection` avait été réactivé
depuis le 10 octobre : statut
`ACTIVE_RESEARCH_RIGHTS_UNCONFIRMED`, permission Yahoo toujours non confirmée.
Tâche `AlphaTrade-AnalystSnapshot`, 22h Paris / secours conditionnel 4h, univers
`config/univers_batch/univers_filtred_tradable.txt`, notifications existantes.
Sur demande ultérieure de l'utilisateur, la borne du 10 novembre est retirée :
arrêt manuel via `enabled: false`, sans réinstallation de la tâche.
Pas de modèle ni de décision de trading raccordés.
133 tests ciblés passent ; tâche Windows vérifiée Ready, actions masquées,
timezone machine Romance Standard Time. Aucun téléchargement immédiat lancé
dans cette réactivation, aucun nouveau résultat directionnel. Bilan à faire après
un mois (couverture, vraies révisions, rollover, rendements à maturité), puis
arrêt ou nouvelle décision explicite. Les autres blocages US/FR/CN restent inchangés.
[Détails et suivi](yahoo_analyst_pit.md).

<!-- doc-status:start -->
> Statut documentaire au 2026-10-10 — Recherche / preuve datée : protocole et résultats conservés. Implémentation expérimentale ≠ promotion ML/LIVE ; les commandes restent à confronter aux droits et au catalogue actuels. [Référence actuelle](experiences_done.md).
<!-- doc-status:end -->

Repère de lecture du **10 octobre 2026** : ce registre conserve les résultats
et lancements **datés**. Une section « en cours » décrit son état au moment
de l'inscription, pas nécessairement un processus encore actif aujourd'hui.
Pour les paramètres/branches actuellement raccordés, voir
[l'état de l'implémentation](../ETAT_ACTUEL_IMPLEMENTATION.md). La présente
mise à jour documentaire ne requalifie aucun résultat ni ne promeut un modèle.

## US — Collectes prospectives : audit de couverture et direction courte

10 octobre 2026 : audit terminé sur les **1 790 titres** du fichier tradable.
Options indicatives : 231 519 lignes / 1 651 titres ; barres options retardées :
188 444 / 1 569 ; disponibilité short : 36 554 / 1 751 ; news/sentiment du mois :
11 581 / 1 268. Consensus analyste et short volume FINRA vides/suspendus.
Contrôle figé sans entraînement : AUC D1/D10 H5 volume call/put 0,547,
H3 OI call/put 0,547 ; associations faibles, chevauchement, recul trop court,
aucune promotion ni PnL. Aucune option encore mature H20 au 9 octobre.
Deux réserves SEC identifiées : extraction 8-K/6-K très insuffisante et
`issuer_symbol` 13F alimenté avec le symbole du déclarant ; non corrigées ici.
Aucune écriture SQL, configuration modifiée, collecte externe ou ordre.
Cinq tests de recherche passent. Voir
[audit détaillé et suites bornées](us_collectes_prospectives_direction_audit_20261010.md).

## US — TOP10 Oracle H20 corrigé : backtests annuels 2020–2026 en cours

7 octobre 2026 : lancement de sept années × quatre variantes de sortie,
LONG-only, SL initial fixe 7 %, portefeuille partagé, coûts/risques/régimes.
Capital remis à 4 000 USD chaque année ; 2026 limitée au 3 septembre.
Classement par score prédit exclusivement, sans filtre positif/futur ni ATR.
1 677 séances couvertes, dix candidats chaque jour ; second semestre 2024
complété avec les features archivées et le dernier modèle déjà figé, sans
réentraînement. Contrôle court réussi sur les sept années ; ces contrôles de
trois séances ne sont pas des rendements annuels. 53 tests ciblés passent
(`--no-cov`, pas une validation de toute la suite). Résultats économiques
complets à lire uniquement après statut terminé de chaque variante ; toute
anomalie de prix/volume reste bloquante et explicite. Secteurs actuels NON-PIT
acceptés, univers reconstruit et macro non certifiée par vintage restent des
limites. Pas d'écriture SQL ni de changement de serving/batch existant.
Voir [protocole, suivi et limites](oracle_top10_annual_2020_2026.md).

## US — TOP10 Oracle H20 corrigé : audit terminé, pas de gain stable

7 octobre 2026 : vérification offline des **dix premiers titres**, classés par
score, pas des 10 % ni des dix meilleures amplitudes futures. Archives appariées
OOF 2018-07-05–2024-07-09 (1 512 séances), externe figée 2025–2026-09-03
(419 sélections quotidiennes, 418 évaluables). Capture Oracle TOP10 avant →
corrigée : 61,17 → 59,85 % en OOF, 55,74 → 55,26 % en externe. Amplitude
moyenne absolue corrigée 20,91 % / 17,51 %, pas un gain de portefeuille.
Les dix premiers corrigés sont déjà tous dans Oracle TOP20 ∩ ATR TOP20 :
les deux politiques choisissent exactement les mêmes titres sur chaque date.
En externe, 53,44 % de hausses, 46,41 % de baisses ; aucune direction démontrée.
La capture recule historiquement (intervalle descriptif de différence excluant
zéro) ; avantage externe des correctifs non démontré. Concentration, ex æquo,
prix extrêmes et dix labels absents du 3 septembre explicités. 27 tests ciblés
passent, sans certification de la suite complète. Aucun entraînement, SQL,
changement de serving ni PnL. Conserver les calculs justes.
Voir [audit détaillé, rangs, résultats annuels et limites](oracle_h20_corrected_top10_audit.md).

## US — Oracle H20 : effet des correctifs mesuré, pas de gain net démontré

7 octobre 2026, GO : deux bras réentraînés sur les mêmes 1 790 titres et caches
2016–2024, anciennes features archivées contre features corrigées. 173 colonnes,
12 folds de référence, 24 entraînements, mêmes paramètres Oracle et purge H20.
24 entraînements terminés, 1 512 dates OOF du 2018-07-05 au 2024-07-09 :
capture Oracle TOP20 40,379 % → 40,435 % (+0,056 point) ; intersection ATR
42,186 % → 42,115 % (−0,071 point). Intervalles descriptifs par blocs incluant
zéro ; aucun gain net de capture démontré. ATR témoin inchangé à 38,601 %.
AUC moyenne des folds 0,708763 → 0,711081, 9/12 améliorés, sans avantage net
du TOP20. Aucune écriture SQL, aucun remplacement du serving ni PnL.
239 tests ciblés passent (dont 40 sur les protocoles/audit/corrections).
Confirmation figée 2025-01-01–2026-09-03 terminée (419 séances), chaque modèle
recevant son propre calcul numérique ; commit legacy et empreintes archivés.
Capture externe Oracle 39,825 % → 39,748 % (−0,077 point), intersection
41,132 % → 41,240 % (+0,108 point). Intervalles descriptifs incluant zéro,
amplitude moyenne non améliorée. Conserver les calculs justes, sans promotion
automatique ni promesse d'alpha. 2026 déjà examinée, pas de holdout vierge.
Voir [protocole, limites et suivi](oracle_h20_numeric_effect.md).

## US — Correction facteurs CAPM et ratios EXPERT : code et audit comparatif VALIDÉS

7 octobre 2026, GO utilisateur : rendements benchmark dérivés des prix ajustés,
alignement exact sans rendement imputé ni variation multi-séance présentée comme
quotidienne, OLS sur paires finies et momentum relatif corrigé. Six ratios
EXPERT neutralisés si dénominateur ≤ 1e−8/non fini, sans plafond de sortie choisi
sur les performances. Version numérique du fingerprint EXPERT/facteurs mise à
jour ; colonnes inchangées, anciens modèles à réentraîner avant usage corrigé.
224 tests ciblés passent, incluant FR/CN. Aucun titre supplémentaire retiré ni
SQL écrit. Audit corrigé v2 lancé ; v1 partiel arrêté volontairement et conservé.
Comparaison des 72 lots de features terminée : mêmes 3 787 770 clés date/titre,
aucune ligne supplémentaire perdue ; RSI/volatilité >1 million de 870 à 0 et
log-return/range >1 million de 50 058 à 0, sans plafond imposé aux ratios valides.
La consolidation annuelle est terminée (9/9) : aucune nouvelle violation des
contrôles de labels ni feature émise non finie. SPY contre lui-même retrouve
R²=1 et momentum relatif=0. Une amélioration prédictive reste à mesurer.
Voir [détails, limites et suivi](oracle_numeric_feature_corrections.md).

## US — Audit complet du contrat Oracle H20 : TERMINÉ, corrections recommandées

7 octobre 2026 : audit de recherche terminé sur 1 790 titres, features 2016–2024,
profil du batch `model-factory-20261003082853-e98332`. 173 features, dont 44 rangs
cross-sectionnels reconstruits sur l'univers complet après assemblage des lots.
Labels H20 existants contrôlés séparément sur leur univers original, sans les
réécrire. 3 787 770 lignes de features émises ; 72 579 barres sans ligne (1,88 %),
aucun titre totalement absent. Zéro incohérence détectée dans les contrôles
réalisés sur 3 873 149 labels valides du batch original. Défaut confirmé : les
3 023 rendements SPY persistés sont NULL, transformés en zéro par le module
factoriel ; beta/alpha/R² restent aux défauts et le momentum relatif est affecté.
Ratios EXPERT dégénérés : 870 RSI/volatilité et 50 058 log-return/range dépassent
un million en amplitude, tous avec dénominateur ≤ 1e−8. Short score zéro sur
99,249 % des lignes (valeur par défaut possible). 28 tests ciblés passent. Aucun
entraînement, correction applicative, modification de modèle ni écriture SQL.
Voir [protocole, contrôles, limites et surveillance](us_oracle_h20_dataset_quality_audit.md).

## US — Recontrôle après huit exclusions : 1 790 titres

7 octobre 2026 : scan terminé sur 4 950 873 barres ; 14 grandes variations
sur 11 titres subsistent, contre 18 sur 14 avant le dernier retrait. Maxima :
rendement MFA +216,67 %, gap REPX +178,21 %, volatilité20 MFA 0,564659.
Les contextes événementiels documentés ne prouvent pas les cours exacts, mais
interdisent de classer tous les grands mouvements comme erreurs. Trois dates
supplémentaires EVVTY/REPX/KALV relues : sauts reproduits par le fournisseur.
21 tests passent. Aucun nouveau retrait, entraînement ni écriture SQL.
Audit limité à trois calculs de prix, pas certification de toutes les features.
Voir [résultats et limites](us_oracle_remaining_discontinuities_audit.md#contrôle-après-huit-exclusions--1-790-titres).

## US — Exclusion complémentaire BASFY / PECO / FBRT

7 octobre 2026, décision utilisateur : retrait des trois titres des fichiers
d'univers US, sans correction des historiques. Huit fichiers modifiés ; univers
tradable/equities de 1 793 à 1 790, univers large de 2 691 à 2 688. Contrôle des
24 fichiers : aucun des huit titres exclus depuis KNTK/AMTB ne subsiste ; autres
symboles et ordre conservés. Aucun modèle, batch ou ligne SQL modifié. L'audit
précédent reste celui des 1 793 titres, pas une certification des 1 790 restants.
Voir [décision et effectifs](us_oracle_remaining_discontinuities_audit.md#décision-ultérieure--exclusion-basfy--peco--fbrt).

## US — Contrôle des 1 793 titres après cinq exclusions

7 octobre 2026 : scan de 4 957 887 barres terminé ; 18 grandes variations sur
14 titres, avec une relecture fournisseur bornée pour chaque titre. BASFY
(ratio ADR), PECO (classes pré-IPO/IPO) et FBRT (échange CMO/FBRT avec espèces)
restent prioritaires. EVVTY et ASTH conservent des réserves de liquidité/identité.
Les événements documentés d'autres titres ne permettent pas de classer toutes
les grandes variations comme erreurs. 21 tests ciblés passent. Aucun retrait
supplémentaire, entraînement, écriture SQL ou changement de batch.
Voir [périmètre, chiffres, sources et réserves](us_oracle_remaining_discontinuities_audit.md).

## US — Exclusion complémentaire DEC / TALO / INDV

7 octobre 2026, décision utilisateur : retrait des trois titres des fichiers
d'univers US plutôt que réparation de leurs historiques. Neuf fichiers
modifiés ; univers tradable/equities de 1 796 à 1 793 et univers large de
2 694 à 2 691. Les 24 fichiers des trois répertoires US ne contiennent plus
KNTK, AMTB, DEC, TALO ou INDV ; autres symboles et ordre conservés. Aucun
modèle ni donnée SQL modifié. Le scan précédent reste celui de 1 796 titres,
pas une nouvelle certification des 1 793 restants. Maintenir les exclusions
aux prochains renouvellements d'univers.
Voir [détail de la décision](us_oracle_post_exclusion_price_audit.md).

## US — Contrôle des features après exclusion KNTK / AMTB

7 octobre 2026 : scan terminé sur 1 796 titres et 4 964 562 barres, sans SQL
en écriture ni entraînement. Les anciens maxima disparaissent, mais DEC
présente un saut local de +1 907 % au regroupement 20:1 du 5 décembre 2023 ;
la relecture split-only le ramène à +0,35 %. TALO (+811 % en 2016) et INDV
(+572 % en 2022) conservent leurs sauts chez le fournisseur : identité,
prédécesseurs, ADR et ajustements restent à qualifier. 23 grandes variations
sur 17 titres ne sont pas une liste de 23 erreurs certifiées. Quinze tests
ciblés passent. Aucun retrait supplémentaire de symbole.
Voir [résultats, sources et prochaines vérifications](us_oracle_post_exclusion_price_audit.md).

## US — Retrait KNTK et AMTB des fichiers d'univers

7 octobre 2026 : décision utilisateur de retirer ces titres plutôt que de
réparer leurs historiques à ce stade. Sept fichiers modifiés dans
`config/univers`, `config/univers_batch` et `config/univers_bis`. Univers
tradable/equities : 1 798 → 1 796 titres ; univers large : 2 696 → 2 694.
Vérification des 24 fichiers de ces répertoires : aucune occurrence restante,
autres symboles et ordre conservés. Aucun modèle, processus, prédiction ou
ligne SQL modifié. Les anciens modèles ne sont pas réparés rétroactivement.
Maintenir l'exclusion lors des renouvellements d'univers.
Voir [l'audit et les limites](us_oracle_feature_outliers_audit.md).

## US — Futurs positifs du TOP10 réel H20, SL initial 7 % : LANCÉ

7 octobre 2026 : TOP10 figé d'abord par amplitude absolue réalisée, puis seuls
les positifs qualifiés conservés, sans remplacement. 3 133 occurrences retenues
sur 4 189 qualifiées (419 dates, univers 1 798 titres). Même archive de barres,
stop initial 7 %, quatre variantes et refus de budget explicite. 17 tests ciblés
passent, smoke trois séances terminé. Chaque variante est tentée indépendamment,
sans contourner un éventuel défaut de prix/volume. Connaissance du futur volontaire,
pas une validation prédictive ou une stratégie déployable ; aucun SQL ou entraînement.
Voir [protocole et suivi](us_realized_top10_positive_fixed_sl7.md).

## US — TOP10 des mouvements réels H20, SL initial 7 % : RELANCE APRÈS CORRECTIF

7 octobre 2026 : classement clairvoyant par amplitude absolue sur l'univers
1 798 titres, deux signes achetés LONG. 419 dates matures, 4 190 candidats,
dont un endpoint KLAC non qualifié exclu sans remplacement. Onze tests ciblés
passants. Smoke arrêté au premier achat J+1 sur PGNY : budget insuffisant pour
la quantité approuvée ; aucun PnL complet ni quatre runs lancés. Politique de
refus/redimensionnement à qualifier avant reprise ; aucun contournement.
Voir [protocole et blocage](us_realized_top10_fixed_sl7.md).

Après GO : refus explicite de l'ordre devenu incompatible avec le budget à
l'ouverture, sans resize ni débit, diagnostic détaillé. Mode strict inchangé
par défaut. Smoke v2 quatre variantes réussi ; 72 tests ciblés passants.
V2 : référence TOP10 prédit terminée, résultats inchangés, zéro refus.
Réel TOP10 : deux variantes avec TP terminées à +89,97 % (4 000 → 7 598,63 USD),
drawdown −36,65 %, 520 trades, 19 refus explicites. Trajectoires identiques
avec/sans échéance 20 séances. Sans TP/stop fixe bloqué après 365/437 séances :
ATEX volume nul le 18 juin 2026. Sans TP/trailing non lancé. Aucun résultat
complet pour ces deux dernières variantes ; qualification de volume requise.

## US — TOP10 complet, stop initial fixe à 7 %

7 octobre 2026 : quatre variantes terminées sur janvier 2025–septembre 2026.
TOP10 Oracle sans filtre futur ; stop initial à 93 % du fill réel, sizing,
TP et trailing inchangés. Les gaps peuvent dépasser 7 % de perte.
Comparateur : TOP10 complet ATR précédent, pas référence à labels observables.
Sans TP/sans trailing/échéance vingt séances après entrée : **+27,88 %**
(ancien ATR −2,52 %), 4 000 → 5 115,19 USD, drawdown −13,30 %, 300 trades,
28 % gagnants. Sans TP/avec trailing : +21,57 % (ancien +4,23 %).
Avec TP : encore perdant. Forte concentration des profits sur les meilleurs
trades ; variante exploratoire, pas de validation directionnelle ni promotion.
63 tests ciblés passants ; aucun entraînement ni SQL ni changement de production.
Voir [protocole et suivi](us_oracle_top10_fixed_sl7.md).

Suite Oracle × ATR TOP10 : quatre variantes terminées à SL initial 7 %.
L'intersection TOP20 % puis dix meilleurs Oracle donne exactement les mêmes
4 370 occurrences que le TOP10 Oracle seul sur ces 437 séances. Replay de
contrôle terminé : trajectoires quotidiennes, trades et métriques strictement
identiques au TOP10 Oracle seul. Aucun bénéfice additionnel de ce filtre sur ce jeu.
Deux nouveaux tests de sélection passent avec les huit tests de stop.

## US — Oracle TOP10 avec direction positive parfaite (contrefactuel)

7 octobre 2026 : huit replays terminés, référence TOP10 à labels observables contre
les seuls futurs positifs H20 du TOP10 initial, sans remplacement des exclus.
4 190 occurrences évaluables sur 4 370, dont 2 290 positives. Quatre sorties
figées, portefeuille réel simulé à 4 000 USD avec coûts et risque.
**Connaissance du futur volontaire : aucune capacité D1/D10 démontrée ni stratégie
déployable.** Sans TP, stop initial et échéance 20 séances après entrée :
−3,29 % pour la référence contre +195,62 % avec filtre positif parfait
(4 000 → 11 824,71 USD, drawdown −6,49 %, 148 trades). Les autres sorties
parfaites donnent +121,80 % à +141,98 %. Potentiel économique, pas signal validé.
Smoke terminé ; 17 tests ciblés passants. Aucun entraînement ni SQL.
Voir [protocole et résultats](us_oracle_top10_perfect_direction.md).

## US — Ancien bundle : diagnostic mensuel de la dégradation 2026

5 octobre 2026 : diagnostic des prédictions récupérées et labels H20 reconstruits
en lecture seule. Janvier est mauvais ; février et mars ne montrent pas une
dégradation uniforme. **Audit descriptif du contexte terminé, aucun veto robuste :
régime normal en janvier et forte concentration TTD. Attribution
portefeuille bloquée par les rapports anciens absents.** Aucun entraînement,
veto macro ou changement de production.
Voir [méthode, chiffres et limites](us_degradation_commune_2026q1_audit.md).

Suite du 5 octobre : [répétition et fiabilité LONG](us_bundle_repetition_fiabilite_long_audit.md)
terminées. Un signal par titre toutes les 20 séances ne résout pas janvier.
AUC opérationnelles globales 0,439–0,516 selon fenêtre, sans classement stable.
Scores presque constants sur certains titres : réserve technique à vérifier,
pas de bug démontré ni nouveau filtre promu. Dix tests ciblés passent.

Suite technique : [scores constants PENN/ROKU/GH](us_bundle_probabilites_constantes_diagnostic.md).
LONG CatBoost/vector, 501 dates par titre ; calibration fortement aplatie plausible,
mais artefacts absents des quatre sauvegardes : cause historique non certifiée.
Défaut séparé reproduit sur états à température négative : incohérence fit/predict.
Audit initial : 17 tests ciblés passants. Après GO, correctif de positivité et de
validation des états appliqué à Temperature/Vector Scaling : 89 tests ciblés
passent. États positifs compatibles ; anciens modèles et SQL inchangés. Ce correctif
ne certifie pas la cause et ne promet pas de résoudre les scores constants.

## US — Ratio D10/D1 et contexte macro : validation chronologique

**Décision du 5 octobre 2026 : EN VEILLE — corrélations confirmées,
exploitation prédictive et économique non démontrée.** Pas de suite immédiate,
pas de filtre LONG/SHORT ni de veto ajouté au régime de production. Cette
décision ne rejette pas définitivement toute information macro directionnelle.

Conditions de reprise :

- Historique prospectif macro/sentiment avec disponibilités et versions
  traçables, et lineage Oracle qualifié.
- Nouvelle période suffisamment longue avec labels H20 maturés ; la
  suffisance doit être définie dans le protocole, pas décidée après résultats.
- Hypothèse, variables, références et critères de validation figés avant
  consultation des nouveaux résultats, puis nouveau GO explicite.

Ne pas chercher davantage de seuils sur le même historique pour corriger les
périodes perdantes. Les corrélations restent descriptives ; leur intégration
au trading nécessiterait un avantage OOS stable puis une validation économique
avec coûts et risque. Aucun nouveau calcul ou entraînement n'est programmé.

Suite : [audit PIT/lineage](us_d10_d1_ratio_audit_pit_lineage.md). Aucun champion
futur observé dans 3 618 577 lignes ; agrégats macro/sentiment largement
reconstruits tardivement, versions historiques non certifiées. Pas de correction
attestée ni rejeu artificiel, aucune modification de production.

4 octobre 2026 : [rapport et protocole](us_d10_d1_ratio_validation_chronologique.md).
Corrélations du document GPT reproduites sur 1 676 ratios. Features macro
décalées d'une séance et entraînement purgé par maturité des labels H20.
La combinaison VIX/structure/variation/sentiment n'améliore pas stablement
les références en 2023–2025 ; 82 dates 2026 favorables mais non vierges et
couverture clairsemée. `NO_STABLE_INCREMENTAL_REGIME_SIGNAL`, aucun GO de
production ni bénéfice économique démontré. SQL en lecture seule.

## US — Intégration optionnelle du filtre Oracle × ATR

4 octobre 2026 : [contrat backtest et live](oracle_atr_amplitude_gate.md).
Filtre d’amplitude activé par défaut, désactivable par
`cascade.oracle_atr_enabled: false`. Aucun changement d’entraînement ni des
prédictions persistées. L’intégration ne constitue pas une validation de la
direction D1/D10 ou de la rentabilité économique ; les conclusions de l’audit
historique ci-dessous restent celles d’un enrichissement d’amplitude.

## US — Désaccord Oracle × ATR H20, audit figé

4 octobre 2026 : [protocole](us_oracle_atr_desaccord_protocole.md),
[résultats](us_oracle_atr_desaccord_resultats.md). 3 196 186 observations,
1 821 séances, 2019–2025 + T1 2026. BOTH/Oracle seul/ATR seul/NEITHER :
41,76/34,37/25,70/14,08 % vrais extrêmes. À strates date/ATR/vol60 communes,
Oracle ajoute +11,34 points d'extrêmes, positif dans chaque année, mais
augmente aussi D1. Oracle seul T1 2026 : D10 15,73 %, D1 19,35 %, H20
moyen −0,59 %. Avantage amplitude historique, pas de solution directionnelle
ni de GO production. Deux tests passent ; aucun fit ni SQL write.

## US — Actualisation macro 2026 du régime LONG

4 octobre 2026 : [recalcul détaillé](us_2026_regime_macro_actualise.md).
Couverture VIX/VXN/VIX3M/MOVE complète janvier–juin (123 lignes), analyse
des candidats figés du T1 uniquement. Modes archivés et build_snapshot
séquentiel/hystérésis concordent : blocage LONG le 30 mars, 29 exclusions.
H20 moyen +8,29 % après régime contre +8,68 % avant ; janvier/février
inchangés. Aucun réentraînement ni SQL write ; couverture ancienne absente
supersédée, réserves de vintage et de backtest économique maintenues.

## US — Confirmation figée secteur/breadth et régime LONG

4 octobre 2026 : [protocole](us_confirmation_secteur_breadth_protocole.md),
[résultats](us_confirmation_secteur_breadth_resultats.md). Huit variantes
sans fit ni SQL write. Le régime archivé n'exclut aucun des 502 candidats
de février 2025 (−13,74 % H20 moyen). RS+breadth ne confirme pas un gain
stable : 2023–2025 D10 24,69 % contre 24,78 %, D1 24,11 % contre 22,71 % ;
T1 2026 rendement +0,65 % contre +8,68 %, seulement 17,79 % des D10
conservés. Secteurs actuels non PIT, macro incomplète en 2026, pas de parité
intégrale régime ni de PnL économique. Deux tests ciblés passent. Aucun
GO production, aucune recommandation de retirer les protections existantes.

## US2025-COMBINATION — blocs momentum/volatilité/sentiment : exploratoire

4 octobre 2026 : [protocole et résultats](us_2025_combinaison_features_d10.md).
Sept scores de blocs à poids égaux,TOP10/TOP20 du pool ATR20×Oracle.
M+V TOP10 :6 814couples,32,05 %D10/20,08 %D1,+4,91 %rendementH20brut
contre22,18 %D10/+2,51 %pourlepool. Mseul/Vseul≈29 %D10 ; l'ajout de
sentiment dégrade M+V. Février :44,42 %D1 et−13,74 %brut ; M+V dépasse les
deux blocs en rendement seulement3mois/12. Piste à confirmer multi-années,
pas de validation indépendante sur2025, aucun PnL net/fit/SQL/GOlive.

## US2025-FEATURES — comparaison D1/D10 de 281 features : exploratoire

4 octobre 2026 : [audit détaillé et interprétation](us_2025_features_separation_d1_d10.md).
Intersection ATR20×Oracle :12 177D1/14 877D10. Momentum120 relatif meilleur
en H2 (AUC0,5730) qu'en H1 (0,5154), signe brut instable. Volatilité60 plus
régulière :AUC relative0,5329/0,5395,11mois/12positifs ; effet faible.
Sentiment agrégé≈hasard.14colonnes constantes,28constantes par date ;
consensus forward absent, valeurs imputées non assimilables à une source.
Rangs initiaux parmi futurs extrêmes corrigés sur tous les candidats à J ;
utiliser le rapport `feature-separation-review-20261004-v1/report.json`.
PIT/multiplicité/secteur/symboles non qualifiés :aucun GO trading, fit ou SQL.

## US2025 — ATR × Oracle H20 et news à sentiment > 0,9

Lancement du 4 octobre 2026 : [protocole et surveillance](us_2025_atr_oracle_news_sentiment.md).
Univers `univers_filtred_tradable.txt`, batch `model-factory-20261003082853-e98332`.
Expérience descriptive terminée : recouvrement TOP20 ATR14/ATR20 et Oracle
74,07 % / 74,54 %, aucune séance >=90 %. P(TOP20 | news >0,9 avant J)
19,12 % positif / 24,37 % négatif, base20,02 %. Parmi Oracle+news avant J,
hausses H20 57,36 % positif / 56,62 % négatif : négatif ≠ signal SHORT.
206 409 observations sentiment datées 2025 mais créées après 2025 : PIT non
certifié, résultats rétrospectifs sans causalité/GO trading. Pas de fit ni SQL.
Rapport : `artifacts/research/us_atr_oracle_sentiment/audit-20261004-v1/report.json`.
Compléments terminés le même jour : intersection ATR20 × Oracle =14,92 %
de l'univers ; vrais D1/D10 =18,15 %/22,18 %. Quatre variantes sentiment
comparées dans cette intersection : maximum à J, maximum sur chacune des
quatre séances J−3/J, tous les articles scorés sur quatre séances, puis
tous les articles scorés à J uniquement. Cette dernière retient 1 610
couples positifs (25,78 % D10 ; 18,88 % D1) et 1 948 négatifs (17,56 % D1 ;
21,61 % D10). Quatre séances avec tous les articles :0positif/5négatifs,
support non interprétable. **Enrichissement positif modeste, pas de signal
SHORT démontré ; aucun GO économique/PIT.** « Tous » porte sur le corpus
scoré, pas sur les éventuels articles sans inférence. Les variantes explorées
sur la même année ne sont pas des confirmations OOS indépendantes.
Règles exactes, tableaux D1–D10, artefacts, reproduction et limites dans la
[synthèse dédiée](us_2025_atr_oracle_news_sentiment.md#synthèse-des-variantes-testées--mise-à-jour-du-4-octobre-2026).
Seuil >0,95 à J (tous articles scorés) :447positifs/25,06 %D10 et
1 334négatifs/17,62 %D1. Cap dix par séance, classement par minimum du
jour :447positifs inchangés et1 270négatifs/17,80 %D1. Pas d'amélioration
directionnelle convaincante ; détails/reproduction section16 du même doc.
Ajout SMA5/10/20/50/100 au seuil >0,9 à J :576positifs au-dessus des cinq
moyennes,26,74 %D10 et20,31 %D1 ;757négatifs au-dessous,15,19 %D1 et21,40 %D10.
Petit enrichissement D10 sans amélioration démontrée, dégradation D1.
Moyennes ajustées incluant J, corpus scoré/PIT toujours réservés ; section17.
Ce lancement ne commence pas le Sprint 13 France.

## FR12-F — priorités fiscales Oracle et opérations sur titres, partiel

4 octobre 2026 : [dossier détaillé](../fr/sprint_12f_priorites_fiscales_operations_titres.md).
Classement de 40 titres affectant les intentions Oracle, sans lecture des
rendements. Rapports officiels X-FAB archivés : siège/action ordinaire et
absence de dividendes 2024–2025 documentés. Continuité fiscale annuelle et
autres familles CA non qualifiées ; Nexity 403. Aucun changement modèle,
serving ou table ; aucun alpha démontré. 11 tests ciblés 12-E/12-F passent.

## FR12-D — levée gratuite des blocages, partielle

Actualisation :137/209positifs,72inconnus sur47titres ; ADP2cas etArtois1cas
ajoutés par archivesEuronext/AMF. Overlay de refusArtois qualifié pour1intention,
sans tape économique réelle.28tests ciblés passent. Dividendes/couvertureCA
et revue juridique des autres cas toujours ouverts ; aucun achat/backtest.

[Bilan et travail restant](../fr/sprint_12d_levee_blocages_gratuits.md).
Revue des97inconnus initiaux :22positifs supplémentaires,134/209qualifiés,
75inconnus sur49titres ; aucune exonération déduite. Refus causal sans ouverture
implémenté et testé, pas encore de tape réelle promue. Pièce Ipsos archivée
confirmant paiement1,85EUR le3juillet2025, ex-date toujours inconnue. STIF :
paiement proposé, archive403, aucune admission.26tests ciblés etRuff passent.
**0chemin promu, aucune performance, aucune demande payante.** Les recherches
gratuites ne sont pas déclarées épuisées ; réserves de couverture CA maintenues.

## FR12-C — preuves fiscales et économiques, qualification partielle

[Bilan détaillé](../fr/sprint_12c_qualification_preuves_execution.md).
112/209couples titre/année TTF positifs rapprochés deBOFiP/ESMA,97inconnus.
Calendrier standardEURT+2 documenté, pas des règlements réellement observés.
Termes Planisware et paiement/montant Virbac corroborés séparément.
Euronext confirme Artois sans ouverture/transaction ;4autres dates2024 hors
fenêtre publique. Aucun chemin promu ni PnL, aucune réparation source ou fit.

## FR12-B — moteur de rejeu économique, données réelles bloquées

[Contrat et fonctionnement](../fr/sprint_12b_moteur_rejeu_economique.md).
Moteur LONG EUR indépendant US/CN, sizing frais inclus, coûts distincts,
cash/trades réconciliés, créances dividendes après vente et splits simples.
Audit des21 379 chemins :0qualifié, pas de fill ni PnL historique calculé.
Fiscalité ISIN/date, règlement, prix/statuts et preuves CA encore requis.
Tests synthétiques uniquement pour la mécanique ; pas de résultat ML ni GO live.

## FR12-A — qualification coûts/taxes/CA partielle

[Bilan et conditions de rejeu](../fr/sprint_12a_couts_taxes_operations_sur_titres.md).
Coûts génériques utilisateur configurables, composantes séparées. TTF historique
0,3 % puis0,4 % au1er avril2025 vérifiée BOFiP ; mappingISIN non qualifié.
21 379 chemins/118 titres :20 932 sans événement déclaré,388 champs dividendes
complets à revoir,50 bloqués dividendes,9 bloqués prix. Zéro modification source,
fit, SQL/live ou performance2026. Scénario de coûts prêt ; rejeu économique toujours bloqué.

## FR 11-A économique — préflight réalisé, rejeu bloqué

[Protocole et preuves](../fr/sprint_11a_references_economiques.md).
Tests6/7 :21 379 candidats disponibles,52 scores OOF absents selon labels futurs
complétés avec les fits arbres gelés, sans réentraînement. Scores connus identiques
à1e−12 ; intentions ATR/Oracle/contrôle uniforme exportées, aucun fill.
`BLOCKED_ECONOMIC_REPLAY` : PIT/CA économique non qualifiés, coûts/taxes FR inconnus.
Pas de résultat net, SQL/live/évaluation2026. Le Sprint11 événementiel reste distinct.

## FR Sprint 10-C1 — réparation fold3 : `BLOCKED_NO_VERIFIED_SOURCE_REPAIR`

14 997 candidats sur177 séances non utilisables tracés vers le manifeste ; six
publications ESMA non retrouvées (index0, noms directs testés404), 138 dates
touchées, écarts de prix indépendants également présents. Masque des14 features
identique au recalcul. Aucune donnée forcée, aucune correction source vérifiée :
fold3 toujours705/882. 105 tests FR passent ; zéro fit/SQL/évaluation2026.
[Rapport et conditions de déblocage](../fr/sprint_10c1_reparation_fold3.md).

## FR Sprint 10-C — qualification OOF : aucune extension admise à ce stade

Huit folds H5 revus sous train cumulatif et glissant504 : seuls4/5/6 complets
dans les deux plans, 459 séances potentielles, zéro nouveau fit/score. Fold3
cumulatif705/882 (79,93197 %, manque1 séance qualifiée) ; fold7 test99/126
(manque2), lacunes mars/avril2025. Exports détaillés par séance pour réparer à
la source sans assouplir les gates. 102 tests FR passent, 2026 intacte.
[Audit et plan de réparation](../fr/sprint_10c_qualification_historique_oracle_oof.md).

## FR Sprint 10-B — mutualisé H5 : `LIMITED_PILOT_INSUFFICIENT_OOS_FOLDS`

Oracle arbres fixé, scores VAL/test hors fit dédupliqués causalement : 7 385
événements / 459 séances. Folds directionnels4/5 bloqués, seul6 entraînable
(219 séances, 3 438 lignes). Logistique choisie sur VAL AUC0,5383 ; test0,5023
contre momentum20 0,5245, LONG brut −0,495 %. Arbres test0,5556 non retenus
sur VAL : ne pas les promouvoir a posteriori. Un seul OOS, zéro évaluation2026,
aucun SQL/serving. 95 tests ciblés FR passent. Voir le
[rapport et protocole 10-B](../fr/sprint_10b_modele_directionnel_mutualise_h5.md).

## FR Sprint 10-A — direction H5 après Oracle : `NO_GO_FROZEN_REFERENCE`

5 362 candidats OOF Oracle sur 339 séances / 3 folds, 75 UID FR. AUC D10/D1
aléatoire 0,4838, momentum 5 jours 0,4887, momentum 20 jours 0,5194.
Le dernier score donne IC +0,0712 mais reste sous le gate AUC 0,53 ;
LONG perdant sur un fold, janvier 2025 partiel négatif. Support suffisant,
deux déciles inconnus dans le pool conservés au classement. Aucune direction
exploitable démontrée ; aucun modèle directionnel entraîné, aucun test 2026,
aucun SQL/serving. Voir le [rapport Sprint 10-A FR](../fr/sprint_10a_diagnostic_directionnel_h5.md).

## Pilote US H20 ATR contre Oracle — `HISTORICAL_AMPLITUDE_INCREMENT / QUALITY_RESERVE`

Archive OOF E22 O0, 12 folds, 1 512 séances (juillet 2019–juillet 2025),
2 557 086 lignes communes : précision TOP20 Oracle 44,19 %, ATR20/prix
42,54 %, aléatoire 20,02 %. Oracle gagne 12/12 folds, écart +1,65 point,
recouvrement 81,16 %. Hors 80 séances autour des splits NVIDIA : +1,61 point.
Les archives du réentraînement corrigé sous `work/` sont absentes ; ce test
historique ne valide pas le dernier Oracle corrigé ni la direction D1/D10.
Aucun entraînement, serving ou changement SQL. Voir le
[protocole et rapport détaillés](us_h20_atr_vs_oracle.md).

## Pilote borrow PIT après Oracle — `SAMPLE_READY / BLOCKED_NO_PROVIDER_HISTORY`

Un échantillon déterministe de 50 titres, 29 267 événements Oracle TOP20,
huit années et cinq quintiles de liquidité est prêt. Le contrôle PIT exige
frais d'emprunt, quantité disponible, identifiant permanent et disponibilité
avant 09:25 ET à la séance suivante. Aucun extrait fournisseur n'est présent :
pas de couverture réelle, d'entraînement ou d'AUC. L'historisation Alpaca
prospective fournit 22 734 lignes sur 13 jours seulement et aucun fee/quantité.
Un audit des RAW retrouve 156 statuts faussement non shortables sur 12 tickers,
causés par des doublons d'actifs ; le collecteur est corrigé pour les prochains
runs, les lignes passées restant à corriger ou exclure. Voir [le protocole de
faisabilité](borrow_pilot_feasibility_20261001.md).

## Oracle O0 corrigé, 14 folds OOF, puis P0g — `REFIT_COMPLETE / NO_GO_DIRECTION`

L'Oracle d'amplitude O0 a été réentraîné hors base sur ses 14 folds gelés après
reconstruction des prix NVIDIA et des cibles Oracle. Ses 2 908 295 prédictions
OOF donnent AUC 0,758141 et précision TOP10 50,435 %, proches du P0f publié.
Le TOP20 conserve 582 700 événements mais échange 9 041 entrées et sorties.
P0g a été rejoué sur ce nouveau gate, avec ses 84 features recalculées et ses
neuf fenêtres gelées : AUC D1/D10 0,481115 sur 179 475 observations OOS et
IC quotidien −0,029740. Sur 176 598 événements communs avec le rejeu à gate
fixe corrigé, l'AUC recule de 0,488053 à 0,480660. Pas de promotion ni
d'écriture SQL. Voir [le rapport complet](oracle_split_corrected_oracle14_p0g_replay_20261001.md).

## Replay P0g après correction des splits NVIDIA — `FIXED_ORACLE_GATE / NO_GO_DIRECTION`

Prix NVIDIA reconstruits sur base post-2024 pour 2 014 barres réelles, avec
facteurs 1/40 avant le split 2021 puis 1/10 avant celui de 2024. Les 40 labels
H20 traversant ces dates sont recalculés : rendement −4,27 % à +43,05 %, aucun
ne reste D1, 17 deviennent D10. Sur 69 136 labels valides des 40 dates,
304 déciles et 80 cibles Oracle extrêmes changent. Le jeu P0g à gate Oracle
OOF historique contient les mêmes 582 700 événements TOP20, 84 features et
neuf fenêtres de test que le P0g publié. Dans un replay apparié avec mêmes
features corrigées et même environnement, l'AUC D10/D1 passe de 0,5004
(anciens labels, 179 605 lignes OOS) à 0,4882 (labels corrigés, 179 612 lignes).
IC directionnel quotidien −0,0107 → −0,0212. Les scores Oracle amplitude
n'ont pas été réentraînés : résultat de sensibilité, pas un replay complet
Oracle → P0g. Aucun changement en base ou en serving. Voir
[le rapport de replay](oracle_split_corrected_p0g_replay_20260930.md).

## Audit des splits Oracle du 30 septembre 2026 — `QUARANTINE_RESEARCH / P0G_AUC_UNRECOMPUTED`

Sur 2 493 symboles et 4,93 M de barres réelles, 390 événements de split
Alpaca dédupliqués sont comparés aux prix locaux : 356 cohérents avec un
ajustement, 31 indéterminés, trois candidats non ajustés (NVDA 2021/2024,
SBS 2026). Quarante labels H20 NVIDIA précédemment valides et D1 traversent
les deux splits ; SBS n'a pas de label exposé. Un override de recherche met
ces 40 lignes en quarantaine et recalcule les rangs sur 40 dates. Dans le
TOP20 Oracle, 21 lignes sont écartées, 32 autres changent de décile, et le
nombre net D1 passe de 4 435 à 4 429 sur le panel de 56 dates étudié ; D10
reste à 3 635. UCO est testé séparément comme cas incertain. Un écran des
ruptures extrêmes trouve aussi 47 sauts sans split Alpaca proche, dont neuf
touchent des labels valides ; ils ne sont pas supprimés automatiquement.
L'AUC P0g 0,4904 ne peut pas être recalculée sans ses prédictions/artefacts
absents ; `NO_GO_DIRECTION` reste le verdict publié. Voir
[l'audit détaillé](oracle_split_label_audit_20260930.md).

## Recouvrement Oracle et dates officielles du 30 septembre 2026 — guidance

Statut : `INCONCLUSIVE / ZERO_PIT_ELIGIBLE`.
Les cinq révisions du pilote ont une ligne OOF, mais aucune n'entre dans le
TOP20 % brut d'Oracle ; leurs déciles réalisés sont D4/D7/D9/D8/D8. Sur 38
publications, trois seulement entrent dans ce TOP20 %, toutes `GROWTH_ONLY`.
Un second tirage figé avant lecture des sources et des labels compte 12 couples
émetteur/date : sept dates du calendrier sont décalées par rapport aux sources
officielles ; dix restent dans le TOP20 % à la date corrigée, sans remplacement.
Jointure temporelle stricte prototypée et testée, zéro événement réel admissible
faute d'horloges de décision/disponibilité et de revue indépendante.
Suivi : BBWI est un premier candidat de révision de ventes parmi les titres
Oracle présélectionnés (milieu −1,75 point), mais le score pertinent avant sa
publication matinale serait celui du 27/08, non celui du 28/08. Les labels
clôture→clôture existants passent de D3 à D8 en décalant la date d'un jour :
cible à reconstruire depuis l'entrée effective, aucune preuve prédictive.
GEO fournit un contrôle négatif : malgré une annonce de guidance « mise à jour »,
le revenu annuel annoncé reste environ 2,4 Md USD dans les deux publications.
Prototype de label ouvert→ouvert H20 exécuté sur BBWI, score du 27/08 puis
entrée théorique le 28/08 : −9,12 %, D1 provisoire dans 1 847 titres. Un
report d'une séance donne −1,42 %, D3 provisoire sur une autre cohorte.
Dans la base locale, seulement une barre quotidienne et aucun instant historique
de réception validé : résultat descriptif, pas backtest PIT.
Suivi intrajournalier : 60 minutes historiques Alpaca SIP BBWI récupérées
rétrospectivement pour le 28/08/2024. Rendement brut H20 selon ouverture
09 h 30 / 09 h 45 / 10 h 00 : −9,12 % / −5,94 % / −6,81 %, sans décile
transversal aux deux heures retardées. Les tables PIT locales commencent en
septembre 2026, donc aucune réception 2024 prouvée. E20-D reste NO_GO agrégé.
Tri supplémentaire des dix sources encore TOP20 % à la date officielle :
BBWI seule baisse chiffrée des ventes annuelles, BFH et GEO contrôles de
revenu inchangé, GL hausse de bénéfice opérationnel par action, MAC retrait
de guidance EPS/FFO, AR révision de prime gazière, AAL maintien de l'EPS,
HP capex à comparer, PEGA ACV et EBC outlook bancaire à résoudre. Familles
de métriques à garder séparées ; aucune nouvelle ligne PIT-éligible ni
entraînement D1/D10.
Autre tirage figé de 12 titres sur scores TOP20 % du calendrier et de sa
veille supposée, sans labels : 9/12 dates de calendrier sont décalées, donc
leurs scores sélectionnés ne précèdent pas la vraie date de publication.
Après correction, 11/12 restent TOP20 % ; LUV en sort. Le symbole PRKS en
2023 désigne un émetteur coté alors SEAS ; le contrôle local voit le même
instrument_id 23592 avant/après, soit un alias historique à dater.
Deux autres baisses de ventes annuelles figées avant les cibles : HAYW
−1,5 point et FMC −0,20 Md USD. Leurs proxies ouvert→ouvert H20 donnent
+2,95 % / D9 et +3,87 % / D8, contre −9,12 % / D1 pour BBWI. Le signe
de la révision ne suffit pas ; zéro nouvelle ligne PIT-éligible.
Audit des attentes historiques : 218 068 snapshots Yahoo REVENUE mais première
observation le 29/08/2026 ; zéro pour HAYW/FMC/BBWI avant leurs annonces,
zéro ligne REVENUE dans l'autre table de consensus. Le gap de l'ouverture
après annonce est positif pour HAYW/FMC et négatif pour BBWI, diagnostic
postpublication non utilisable pour une entrée à cette même ouverture.
Jointure as-of étendue aux guidances de croissance des ventes via une base
annuelle positive et comparable, avec abstention si elle manque ; 12 tests.
Audit du panel prospectif : Oracle OOF s'arrête au 30/06/2026, les dépôts SEC
locaux commencent le 13/09 et les barres journalières SPY s'arrêtent au 10/07.
Le canary ne possède pas d'artefact dans ce checkout. Les 54 517 lignes Yahoo
de revenu `CURRENT_YEAR` sont toutes à horizon relatif, sans exercice fiscal
identifié ; une surprise de guidance FY ne peut pas y être jointe telle quelle.
Statut inchangé : zéro décision Oracle + guidance + consensus PIT-éligible.
Journal prospectif P0j ajouté : timestamp UTC post-calcul, batch, champion,
score et rang TOP20 en JSONL sans label futur ; un replay ancien est exclu.
Les tests du journal passent. Aucun run courant ici : barres SPY arrêtées
au 10/07 et artefacts de champions/baseline absents de ce checkout.
Précontrôle P0j ajouté : un run quotidien implicite sur date ancienne est
bloqué avant écriture. L'audit du prix alternatif trouve 1 660 titres Business
Quant `raw` au 28/09, mais zéro SPY ; aucune insertion canonique ajustée.
Champions et baseline non retrouvés ; cinq tests du journal/précontrôle passent.
Pilote Alpaca SIP quotidien (lecture seule) : 60/60 couples titre-séance
SPY/AAPL/BBWI/HAYW/FMC communs avec EODHD ont la même clôture, et sept
séances de septembre sont accessibles pour les cinq titres. Contrôle de
splits : NVIDIA juin 2024 n'est pas ajusté dans `stock_bars_daily` malgré le
marquage `split`. Dix-neuf labels H20 du batch Oracle sont D1 avec rendement
−85,70 % à −89,72 % et qualité marquée valide ; l'ajustement 10:1 du prix
de départ donne +2,77 % à +43,05 % avant recalcul des déciles. Trois autres
fenêtres de split contrôlées concordent. Pas de switch fournisseur ni de
réécriture des labels ; audit global des ruptures nécessaire.
Voir [rapport et protocole](guidance_oracle_overlap_and_calendar_20260930.md).

## Vérification SEC du 30 septembre 2026 — cinq candidats guidance

Statut : `BLOCKED_FOR_ML_EVIDENCE_IMPROVED`.
Index 8-K et EX-99.1 retrouvés pour les cinq candidats ; anciennes valeurs
Autodesk corroborées. Sous convention horaire New York, trois acceptations
SEC sont postérieures à 16 h et deux antérieures à 09 h 30. Aucun cutoff
réel de batch Oracle certifié ; acceptation distincte de diffusion/réception.
Accès direct SEC : HTTP 403, aucun brut SEC archivé. Comparabilité comptable
Autodesk et change COLM documentés ; revue indépendante encore absente.
Contrôles locaux et frontières temporelles vérifiés, zéro événement ML-éligible.
Voir [preuves et limites](guidance_pit_followup_20260930.md).

## Pilote de référence du 30 septembre 2026 — guidance, dix émetteurs

Statut : `REVIEW_READY_PARTIAL_EVIDENCE_NOT_ML_READY`.
Sur deux fenêtres avril–août 2023/2024 : 38 publications inventoriées,
20 bruts archivés, 18 téléchargements échoués avec lecture web complémentaire.
13 objectifs annuels absolus chez trois émetteurs ; cinq révisions nominales
candidates (trois OLD/NEW explicites, deux comparaisons entre publications),
trois comparaisons inchangées. 37 propositions de classement et un cas CAT
en revue incomplète. Pas de vérité terrain humaine indépendante, de PIT validé,
de mesure prédictive ou d'événement ML-éligible. Aucun réglage du parseur.
Voir [rapport et inventaire sourcé](guidance_reference_pilot_20260930.md).

## Audit documentaire du 30 septembre 2026 — guidance

Statut : `DOCUMENTARY_FEASIBILITY_ONLY / DATA_NOT_READY_ML`.
Relecture E21-B4 à B8 et audit statique du collecteur, du parseur et de
l'appariement. Les artefacts historiques E21 ne sont pas présents dans ce
checkout. Sur six publications officielles de DECK/ULTA/ETSY sélectionnées
avant lecture : deux révisions explicites de ventes chez ULTA, un objectif
ponctuel nominalement inchangé chez DECK avec périmètre à vérifier, aucune
paire annuelle de revenus en dollars identifiée chez ETSY. Zéro événement
ML-éligible : revue humaine indépendante et disponibilité historique non
validées. Aucun rendement utilisé, aucun entraînement, aucune B9 ou modification
de production. Voir [audit et sources](guidance_feasibility_audit_20260930.md).

## Objet et règle de lecture

Ce document est l'index central des expériences ML et des recherches directement
liées à la sélection Oracle, à l'amplitude, à la direction et à leur
monétisation. Il doit être complété après chaque nouvelle campagne, y compris
lorsque son résultat est négatif.

Les documents historiques décrivent le protocole et les résultats observés à
leur date. Le code source, les contrats d'artefacts et les prédictions OOF restent
les sources de vérité pour reproduire une expérience. Un `GO_RESEARCH` autorise
une étape de confirmation ; il n'autorise jamais automatiquement le serving.

### États employés

| État | Signification |
|---|---|
| `GO` | gates de l'étape franchis ; la portée exacte est précisée |
| `GO_RESEARCH` | signal à confirmer, non déployable |
| `WEAK_SIGNAL` | information faible ou instable, sans promotion |
| `NO_GO` | hypothèse rejetée dans le contrat testé |
| `INCONCLUSIVE` | données, couverture ou période insuffisantes |
| `IN_PROGRESS` | campagne en cours, aucune conclusion définitive |
| `PROPOSED` | protocole préparé mais non exécuté |
| `STANDBY_ABONNEMENT` | protocole prêt, suspendu jusqu'à disponibilité du forfait requis |
| `ABANDON_COÛT` | source ou expérience volontairement arrêtée car l'accès requis est payant |
| `BLOCKED_NO_PIT_HISTORY` | hypothèse non rejetée, mais aucune source historique PIT suffisante |

## Résumé décisionnel actuel

1. **Oracle Extreme détecte réellement l'amplitude** : E6-A passe ses six
   gates OOF avec une relation monotone entre score et excursion future.
2. **La direction reste non résolue** : les formulations statiques,
   per-symbol, mutualisées, pairwise, path-aware, first-touch, régime et
   screener n'ont pas produit un avantage LONG/SHORT stable.
3. **Le long straddle est rejeté, y compris avec DTE adapté à l'horizon** :
   E6-B2 reste négatif à H3/H5/H10/H20. Les moyennes vont de `-14,39 %` à
   `-29,68 %`, les médianes sont toutes négatives et seulement 0 à 2 dates sur
   8 sont positives selon l'horizon.
4. **Aucune famille Eroya testée n'est promue**. Quelques effets descriptifs 
   existent, mais pas de gain directionnel Walk-Forward suffisamment stable.
5. **La surface Options directionnelle 45 DTE est rejetée** : aucune feature ne
   passe les gates préfixés. Les deux effets descriptifs H10/H20 sont instables
   et défavorables au SHORT ; le volume historique est non testable.
6. **Temporal D1/D10 V2 est fermé en `NO_GO_DATASET_A`** : sur 399 symboles,
   T0 Logistic reste meilleur à 0,5143 d'AUC same-date. Le meilleur T2
   logistique tombe à 0,5112 ; le plus grand delta T2 est +0,0066 mais avec une
   AUC absolue de 0,4961 et des buckets inversés. Dataset B/C n'est pas ouvert.
7. **E9 ferme la confirmation directionnelle post-signal** : attendre le close
   J+1/J+2/J+3/J+5 puis entrer à l'open suivant ne révèle pas le sens restant.
   La politique primaire D2 atteint 49,40 % de précision et -0,309 % net par
   date ; les groupes désignés SHORT continuent en réalité de monter.
8. **E10 rejette l'interprétation pullback LONG** : l'avantage découvert dans
   E9 ne se confirme pas du 10 juillet 2024 au 11 juillet 2025. Le delta
   quotidien contre Oracle LONG au même open vaut -0,056 point, IC95
   [-0,603 ; +0,436], avec 1/2 folds et 1/3 semestres favorables.
9. **Le diagnostic J+N sépare la reconnaissance du décile final du gain restant** :
   sur 582 306 signaux Oracle TOP20 OOF, le signe du prix atteint environ 80 %
   de reconnaissance D10 parmi les futurs vrais D1/D10 à J+8, mais seulement
   35,9 % de probabilité D10 parmi tous les candidats haussiers. Sur les D10
   reconnus, l'attente a déjà consommé environ 11,6 points de rendement net ;
   aucune règle LONG/SHORT J+1…J+19 ne bat le LONG Oracle immédiat dans ce
   diagnostic descriptif. Voir [révélation et coût d'attente](oracle_revelation_jn_vs_cost_of_waiting.md).

## Campagnes directionnelles récentes après Oracle

| ID | Expérience | Population/cible | Résultat essentiel | État | Documentation |
|---|---|---|---|---|---|
| D0 | Bundle Oracle + deux modèles Per-Symbol | Oracle Extreme puis branches ternaires LONG et SHORT par ticker | Architecture entraînement/prédiction/backtest rendue cohérente, mais la direction per-symbol conditionnelle n'a pas généralisé à 2026H1 | `NO_GO` ML pour le batch étudié ; capacité technique conservée | [Bundle Oracle + Per-Symbol](per_symbol/07_bundle_oracle_long_short.md) |
| D1 | Classifieur mutualisé D1/D10 | D1 contre D10 dans Oracle TOP20 OOF | Sans contexte : AUC 0,503 et IC quotidien +0,004 ; contexte symbole/secteur dégrade | `NO_GO` | [Modèle mutualisé](shared_directional_oracle_events.md#campagne-initiale-du-5-septembre-2026) |
| D1-P | Ranker pairwise D1/D10 | PairLogit groupé par date | AUC 0,500, IC +0,006 ; faible purification instable | `NO_GO` | [Objectif pairwise](shared_directional_oracle_events.md#objectif-pairwise) |
| E1 | Rendement signé continu multi-horizons | Rendements H3/H5/H10/H20 dans Oracle TOP20 OOF | IC proche de zéro, signe correct inférieur à 50 %, branche SHORT négative | `NO_GO` | [E1](shared_directional_oracle_events.md#e1--rendement-signé-continu-multi-horizons) |
| E2 | Deux probabilités indépendantes | `P(Hx >= +3%)` et `P(Hx <= -3%)` | SHORT rejeté partout ; petit signal LONG H3, AUC moyenne 0,544 et 9/9 folds > 0,50, mais probabilités mal calibrées | `GO_RESEARCH` LONG H3 uniquement | [E2](shared_directional_oracle_events.md#e2--deux-probabilités-directionnelles-indépendantes) |
| E2-B | Calibration imbriquée et confirmation LONG H3 | Platt sur validation de chaque fold, test OOF puis confirmation 2026H1 | Confirmation AUC 0,536 mais aucun lift top10 suffisant ; gates de confirmation et développement non franchis | `NO_GO` | [E2-B](shared_directional_oracle_events.md#e2-b--confirmation-long-h3-avec-calibration-imbriquée) |
| E3-A | Rentabilité path-aware binaire | Replay LONG et SHORT séparé, stop 2,5 ATR, TP 3 ATR/7 %, H20 | LONG AUC moyenne 0,541 mais lift économique -0,064 point ; SHORT AUC 0,508 et top10 -0,624 % | `NO_GO` | [E3](shared_directional_oracle_events.md#e3--deux-têtes-de-rentabilité-conditionnelles-au-chemin) |
| E3-A2 | Utilité économique path-aware | Rendement net prédit moins pénalité de perte extrême | IC fold LONG +0,009, SHORT -0,010 ; aucun côté ne passe les gates | `NO_GO` | [E3-A2](path_aware_economic_utility.md) |
| E3-R | Veto de risque path-aware | Rejeter les événements au risque extrême prévu | Réduit certains risques mais conflit avec la sélection de tête ; stabilité insuffisante | `NO_GO` production | [E3-R](path_risk_veto.md) |
| E3-D | Direction par asymétrie du tail-risk | Comparaison du risque prévu LONG contre SHORT | Décision correcte 49,9 %, lift négatif, aucun avantage au meilleur côté statique | `NO_GO` définitif pour cette formulation | [E3-D](path_risk_direction.md) |
| E4 | Première barrière symétrique touchée, quatre classes | `UP_FIRST`, `DOWN_FIRST`, `AMBIGUOUS`, `NO_TOUCH` | Surabstention et absence d'avantage directionnel stable | `NO_GO` | [E4](first_touch_directional.md) |
| E4-B | Première barrière, contrôle binaire | `UP_FIRST` contre `DOWN_FIRST`, cas ambigus retirés | AUC fold 0,501 ; couverture 4,10 %, précision 41,09 %, rendement -2,36 % | `NO_GO` | [E4-B](first_touch_binary.md) |
| E5 | Direction quotidienne du régime Oracle | Choisir un côté commun pour tout le panier du jour | Ridge Spearman 0,000 ; CatBoost -0,008 ; aucune stabilité exploitable | `NO_GO` | [E5](oracle_daily_regime_direction.md) |
| R1 | Ranker conditionnel au TOP20 Oracle | Ranking de rendement réel uniquement dans le pool Oracle | Retest batch corrigé : H3 IC +0,0148/spread +0,12 % ; H20 IC +0,0260/spread +0,67 %, mais stabilité insuffisante et LONG/SHORT `NO_GO` | `NO_GO` confirmé | [Ranker conditionnel](conditional_oracle_ranker.md) |
| C1 | Consensus des modèles OOF existants | Moyenne équipondérée de rangs quotidiens, 2 à 7 familles selon H3/H5/H10/H20, sans réentraînement ni optimisation | IC -0,0014 à +0,0118, inférieur au meilleur composant ; SHORT signé négatif partout ; unanimité et régime E5 ne sauvent pas la direction | `NO_GO` | [Audit de consensus OOF](oof_consensus_audit.md) |
| E9-A | Confirmation directionnelle après Oracle | Observer le prix à J+1/J+2/J+3/J+5, puis entrer LONG/SHORT au prochain open ; seuils choisis sur folds antérieurs | Primaire D2 : 49,40 % de précision, -0,309 % net quotidien, 1/12 folds positifs ; les signaux SHORT montent encore de +1,8 % à +3,2 % | `NO_GO`; E9-B fermé | [E9](oracle_post_signal_confirmation.md) |
| JN-H20 | Révélation progressive vs coût d'attente | Oracle TOP20 OOF, observation du rendement J→J+N pour N=1…19, entrée open suivant et sortie H20 d'origine | Reconnaissance parmi vrais tails 70 % à J+4, 80 % à J+8, 90 % à J+13, mais gain D10 consommé et aucune supériorité économique de la règle simple | `DIAGNOSTIC_NO_GO`, sans promotion | [Courbe J+N](oracle_revelation_jn_vs_cost_of_waiting.md) |
| E10 | Pullback LONG après Oracle | Seuil choisi sur E9 puis gelé à -0,25 % ; confirmation Oracle H20 OOF du 2024-07-10 au 2025-07-11, entrée LONG open J+2 | +0,732 % net quotidien mais benchmark +0,788 % ; delta -0,056 point, IC95 [-0,603 ; +0,436], 1/2 folds positifs | `NO_GO`; E10-B fermé | [E10](oracle_pullback_long.md) |
| T-V2-A | Temporal D1/D10 V2 — Dataset A | État J contre trajectoires `[J-N,...,J]`, N=3/5/10, Logistic/CatBoost/PairLogit, labels H20 autoritatifs | 21 variantes, 399 symboles ; T0 Logistic 0,5143, meilleur T2 Logistic 0,5112 ; aucun gain T2 >= +0,01, aucun candidat servable | `NO_GO_DATASET_A` final | [Temporal D1/D10 V2](temporal_d1d10_v2.md) |
| S1 | Règles screener PIT post-Oracle | Signaux screener LONG/SHORT H3/H10/H20 | Couverture fraîche 10,44 %, meilleurs effets instables ; aucun gate LONG/SHORT | `NO_GO_PREDICTIVE` | [Screener post-Oracle](screener_post_oracle.md) |
| S1-D | Recontrôle screener sur panel dense | Six signaux quotidiens recalculés sur tout le pool | Couverture réparée mais verdict prédictif inchangé | `NO_GO_PREDICTIVE` | [Panel dense](panel_screener_dense.md), [résultat](screener_post_oracle.md#source-dense-recommandée) |

## Campagnes directionnelles antérieures retrouvées dans les archives ML

Ces campagnes précèdent la série E1–E6. Elles sont importantes car plusieurs
hypothèses récentes en sont des reformulations. Elles ne doivent pas être
relancées sans information nouvelle.

| ID historique | Expérience | Résultat essentiel | État | Documentation |
|---|---|---|---|---|
| GD-H20-V1 | GlobalDirection binaire D1/D10 | Modèle partagé avec features directionnelles minimales ; purification non monotone, seulement 2/3 folds favorables | `NO_GO` | [GlobalDirection H20](../experiences/archives_recherche/global_direction_h20.md#v1-binaire-seul-2026-08-26-premier-run) |
| GD-H20-C1/C2/C3 | Cibles binaire, ordinale et rank | D1 parfois réduit mais D10 non monotone ; rendement inférieur aux baselines | `NO_GO` intermédiaire | [Comparaison C1/C2/C3](../experiences/archives_recherche/global_direction_h20.md#c1-binaire--c2-ordinal--c3-rank-2026-08-26) |
| GD-H20-C4 | Ajout des features sectorielles | Échec des cinq critères pré-enregistrés contre B1 ; BAD5 augmente et GOOD5 diminue | `NO_GO` final | [Test sectoriel](../experiences/archives_recherche/global_direction_h20.md#étude-de-séparabilité-étapes-7-8--2026-08-26) |
| GD-SEP | Séparabilité univariée des features existantes | IC maximum 0,033, AUC direction maximum 0,515 ; les meilleures features expliquent davantage l'amplitude | `NO_GO` | [Séparabilité GlobalDirection](../experiences/archives_recherche/global_direction_h20.md#étude-de-séparabilité-étapes-7-8--2026-08-26) |
| GD-T0 | Audit de couverture temporelle | Historique `stock_scores_history` initialement trop discontinu pour les trajectoires | `INCONCLUSIVE_COVERAGE` initial | [Audit temporel](../experiences/archives_recherche/global_direction_temporal.md#audit-de-couverture-stock_scores_history-2026-08-26--insuffisant) |
| GD-T1 | Backfill PIT puis dérivées J-3/J-5/J-10 | 252 résultats : 0 GO, 108 NO-GO et 144 couvertures insuffisantes ; meilleure AUC environ 0,51 | `NO_GO` | [GlobalDirectionTemporal](../experiences/archives_recherche/global_direction_temporal.md#construire-la-couverture-via-le-backfill-pit-2026-08-27--résultat-inchangé) |
| DDR-1 | Estimates et révisions fondamentales | Données de consensus historiques absentes ; proxies trailing sans signal | `NON_TESTABLE` / `NO_GO` proxies | [DirectionalDataResearch — famille 1](../experiences/archives_recherche/directional_data_research.md#famille-1--estimateearnings-revisions-2026-08-26) |
| DDR-2 | Sentiment news événementiel | IC maximal absolu 0,028, AUC autour de 0,49–0,50 | `NO_GO` | [DirectionalDataResearch — famille 2](../experiences/archives_recherche/directional_data_research.md#famille-2--news-sentiment-événementiel-2026-08-26) |
| DDR-3 | Short interest et short volume historiques | Huit features, AUC maximum 0,501 et IC maximal absolu 0,044 | `NO_GO` | [DirectionalDataResearch — famille 3](../experiences/archives_recherche/directional_data_research.md#famille-3--short-interest--short-volume-2026-08-26) |
| DDR-4 | Options skew et insiders, premier audit | Options absentes de la base historique à cette date ; insiders non exploitables proprement | `NON_TESTABLE` historique | [DirectionalDataResearch — famille 4](../experiences/archives_recherche/directional_data_research.md#famille-4--options-skew--insiders-2026-08-26) |
| DDR-5 | Surprise earnings et distance aux résultats | `earn_surprise_eps_prev` AUC 0,519 et IC +0,034 stable, mais lift de tête nul et AUC sous le gate ; relecture 14 octobre : disponibilité/vintage PIT non démontrés par la jointure sur earnings_date | `WEAK_SIGNAL`, non promu, PIT à requalifier | [DirectionalDataResearch — famille 5](../experiences/archives_recherche/directional_data_research.md#famille-5--analyst-surprise-earnings--days-to-earnings-2026-08-27) |

Attention : l'ancien indicateur `dir_vs_amp` de
`modelFactory/global_direction/temporal.py` possède une définition amplitude
incorrecte. Les AUC directionnelles des campagnes GD-T restent utilisables, mais
leur comparaison direction/amplitude doit être recalculée avant réutilisation.

## E6 — amplitude Oracle et monétisation direction-neutral

| ID | Expérience | Résultat essentiel | État | Documentation |
|---|---|---|---|---|
| E6-A | Audit OOF de l'amplitude Oracle | 600 717 observations ; TOP20/REST80 environ +86 % d'excursion relative ; Spearman quotidien 0,551 à 0,570 ; 6/6 gates | `GO` amplitude, pas direction | [Audit amplitude](oracle_amplitude_audit.md) |
| E6-B0 | Faisabilité historique des options | Snapshot local insuffisant ; REST historique utilisable, flat files bulk non autorisés dans le trial | `GO` pilote REST ciblé, `NO_GO` bulk actuel | [Faisabilité options](oracle_options_feasibility.md) |
| E6-B1 | Long straddle ATM fixe ~45 DTE | 588 événements, entrée NBBO 67,52 % ; rendement ask→bid négatif à H3/H5/H10/H20, jusqu'à -29,68 % à H20 | `NO_GO` pour 45 DTE fixe | [Résultat E6-B1](oracle_options_feasibility.md#résultat-e6-b1--straddle-45-dte) |
| E6-B2 | DTE adapté à chaque horizon | 588 événements sur 8 dates. Couverture H3/H5/H10/H20 : 43,71/42,35/23,13/41,33 %. Rendement net moyen : -15,76/-14,39/-22,33/-29,68 % ; médiane : -17,49/-19,31/-25,21/-33,22 % ; dates positives : 1/8, 2/8, 0/8, 0/8 | `NO_GO` ; adapter le DTE ne répare pas le straddle long | [Résultat E6-B2](oracle_options_feasibility.md#résultat-e6-b2--dte-adapté-à-lhorizon) |
| E6-B3 | Confirmation options indépendante | Était conditionnée au franchissement des gates E6-B2, qui ont échoué | `NO_GO` pour l'escalade du straddle long ; non exécutée | [Décision E6-B2](oracle_options_feasibility.md#verdict-e6-b2) |

## Nouvelles données directionnelles — campagnes Eroya et autres sources

Toutes ces expériences utilisent ou visent la population Oracle TOP20 OOF. Les
effets exploratoires ne sont pas des règles de production.

| Famille | Données testées | Conclusion actuelle | État | Documentation |
|---|---|---|---|---|
| Short volume | ratio quotidien, variations et niveaux disponibles | Pas de signal directionnel stable H3/H10/H20 | `NO_GO` | [POC Eroya — Short volume](eroya_directional_poc.md#short-volume) |
| Short interest | niveaux et observations PIT disponibles | Fréquence/couverture insuffisante et absence de lift robuste | `NO_GO` | [POC Eroya — Short interest](eroya_directional_poc.md#short-interest) |
| Analyst Insights | scores et observations analystes | Quelques candidats descriptifs, aucune confirmation intacte | `INCONCLUSIVE` | [Analyst Insights](eroya_directional_poc.md#analyst-insights) |
| Analyst revisions Yahoo | révisions et objectifs | Aucun signal durable dans le harnais historique | `NO_GO` | [Synthèse historique des données directionnelles](../experiences/archives_recherche/directional_data_research.md) |
| Form 4 / insiders | transactions d'initiés avec date de dépôt PIT | Effets LONG descriptifs non stables ; ablation modèle ne passe pas les gates | `NO_GO` | [Form 4](eroya_directional_poc.md#résultats-form-4-pit) |
| News/sentiment multi-source | sentiment et événements Eroya comparés aux données internes | Contenu partiellement nouveau mais aucune preuve historique directionnelle | `NO_GO` historique ; collecte prospective possible | [News Eroya](eroya_directional_poc.md#news-multi-source-eroya-versus-sentiment-existant) |
| Earnings/surprise EPS | résultats trimestriels, surprise brute, distance earnings | Surprise brute rejetée comme signal autonome | `NO_GO` | [Earnings](eroya_directional_poc.md#résultats-trimestriels-et-surprises-eps) |
| Dépôts 8-K | catégories structurées et compteurs événementiels | Information descriptive, mais répétitions et concentration interdisent une règle | `INCONCLUSIVE`, non promu | [8-K](eroya_directional_poc.md#dépôts-8-k-structurés) |
| Options directionnelles | prix, skew, profondeur et volume put/call sur surface 45 DTE | 625 événements/8 dates, 323 surfaces complètes. Mapping volume `v` corrigé : 129 surfaces quatre jambes, 119 avec cible. H3 AUC 0,619/IC 0,032 mais stabilité 1/4 années et LONG brut perdant ; H10/H20 incohérents | `NO_GO`, volume désormais testé | [Protocole et résultat E7](options_directional_poc.md#volume--mapping-eroya-corrigé-et-réévaluation-complète) |
| Quotes de clôture IEX | dernière quote quotidienne, spread, imbalance, microprice, profondeur et âge de quote | Couverture 88,8 %, mais aucun signal directionnel stable sur H3/H5/H10/H20 ; le niveau de profondeur H20 est un confondant de liquidité | `NO_GO` pour le snapshot quotidien | [Microstructure de clôture](closing_quote_microstructure.md) |
| Intraday 5 minutes de séance complète | barres Eroya ajustées, segmentation matin/après-midi, VWAP, volume et volatilité | 393 dates, 330 séances exploitables. Direction rejetée ; volatilité amplitude AUC 0,56/IC 0,18/6 sur 8 semestres, mais p Bonferroni 0,30. Aucun profil promu | `FAIT_NO_GO` | [Trajectoire de séance](intraday_session_path_pilot.md) |
| Trades/quotes séquentiels riches | NBBO/SIP, flux signé, trajectoire prix et liquidité | Collecte Eroya validée puis hypothèses rejetées : signed-flow simple/accéléré `NO_GO`; épuisement prix 5 min non répliqué sur 400 dates disjointes (AUC 0,490) | `FAIT_NO_GO` | [Flux signé](signed_trade_flow_pilot.md), [prix/liquidité tick](tick_price_liquidity_audit.md) |
| Déséquilibres d'enchère MOC/LOC | messages historiques d'auction imbalance disponibles avant la clôture | Aucun endpoint ou dataset correspondant dans le catalogue officiel Eroya au 8 septembre 2026 ; trades/NBBO ne remplacent pas ce flux | `BLOCKED_NO_DATA_SOURCE` | [Prix/liquidité tick](tick_price_liquidity_audit.md) |
| Chaîne Options OPRA complète | minute aggregates de tous les contrats ; idéalement trades+quotes signés | Plan Pro autorise `us-options-minute-aggs`; ticks OPRA exigent Premium. REST quatre jambes trop clairsemé. `flatfiles/list` a répondu 502 deux fois, donc aucun téléchargement | `STANDBY_ARCHIVE_SERVICE` | [Options E7 — chaîne complète](options_directional_poc.md#piste-suivante--chaîne-opra-complète) |
| Contexte intraday marché | trajectoires SPY/QQQ/IWM et VXX sur séance J | 364 événements alignés/305 tails. Meilleur directionnel IWM-SPY AUC 0,52 ; meilleurs amplitude SPY vol/VXX abs AUC 0,53. Toutes p Bonferroni=1, aucun gate complet | `FAIT_NO_GO` | [Contexte intraday marché](intraday_market_context_pilot.md) |
| Borrow fee / utilization / shares available | statut Alpaca actuel et disponibilité des sources historiques | Aucun historique PIT pluriannuel local ou Eroya ; FINRA SLATE repoussé à septembre 2028. La compatibilité live Alpaca `borrow_status` a été sécurisée | `BLOCKED_NO_PIT_HISTORY` | [Audit de faisabilité borrow](borrow_lending_data_feasibility.md) |
| 13F | positions institutionnelles trimestrielles retardées | Non testé, priorité faible pour H3/H10/H20 | `PROPOSED` faible priorité | [Limites options et ticks](eroya_directional_poc.md#options-tradesquotes-et-13f) |

## Expériences historiques Per-Symbol

| Campagne | Axes testés | Verdict durable | Documentation |
|---|---|---|---|
| S7 — whitelist de features | Réduction contrôlée des features per-symbol, comparaison architecture/champion | Mécanisme conservé, gain OOS rejeté | [S7 Feature whitelist](../experiences/archives_ml/synthese_s7_feature_whitelist_2026-08-18.md) |
| Per-Symbol Directional V2 F0/F1/F2/F3a/F3b | Familles directionnelles, architectures LSTM/LightGBM/CatBoost, champion et stabilité | Aucun gain OOS stable ; `NO_GO` | [Synthèse Per-Symbol V2](../experiences/archives_ml/synthese_per_symbol_v2_2026-08-19.md) |
| Sélection des tickers par F1 LONG/SHORT | Gates par côté, folds valides, listes STRICT et DISCOVERY | Outil de screening disponible ; ne prouve pas la performance portefeuille | [Sélection des candidats](per_symbol/06_selection_candidats_directionnels.md) |
| Entraînement conditionnel aux événements Oracle | Branches LONG/SHORT entraînées dans le bundle sur les événements Oracle | Technique fonctionnelle ; généralisation directionnelle rejetée sur le batch étudié | [Population conditionnelle](per_symbol/07_bundle_oracle_long_short.md#population-dentraînement-conditionnelle--étape-3) |

## Persistance, confirmation prix et filtre DIP

Ces expériences concernent principalement Global Ranking. Elles ne doivent pas
être attribuées à Oracle Extreme par erreur.

| Expérience | Population et résultat | Verdict actuel | Documentation |
|---|---|---|---|
| Persistance + confirmation prix après Oracle TOP10 | Taux GOOD resté pratiquement plat autour de 50,2–50,3 % | `NO_GO` pour Oracle | [Persistent tail price](../experiences/archives_recherche/persistent_tail_price.md#oracle-top10--hypothèse-non-soutenue) |
| Persistance Global Rank TOP10 + hausse | GOOD rate 0,521 → environ 0,556 sur un échantillon viable | Signal historique soutenu, distinct d'Oracle | [Persistent tail price — LONG](../experiences/archives_recherche/persistent_tail_price.md#global-rank-top10-long--hypothèse-soutenue) |
| Persistance Global Rank BOTTOM10 + baisse | GOOD SHORT environ 0,512 → 0,529 | `WEAK_SIGNAL` SHORT | [Persistent tail price — SHORT](../experiences/archives_recherche/persistent_tail_price.md#global-rank-bottom10-short--faible-gain) |
| TOP10 persistant + baisse récente | Rebond observé avec GOOD rate autour de 0,567 | Découverte exploratoire, non assimilable à une direction Oracle | [Inversion TOP10](../experiences/archives_recherche/persistent_tail_price.md#inversion-top10--baisse--signal-le-plus-fort) |
| DIP N4/X2 Global Rank | Filtre DIP puis veto de régime ; +5,5 % en 2025 OOS et +4,3 % en 2026H1 contre baselines négatives | `GO` historique dans son contrat Global Rank ; paramètres gelés | [Persistent TOP10 DIP](../experiences/archives_recherche/persistent_top10_dip.md#phase-3--audit-de-parité-reclaim-validation-oos-et-implémentation-2026-08-27) |
| DIP reclaim R50/R100 | Attendre la reprise consomme le rebond et dégrade D0 | `NO_GO`, garder entrée directe | [Reclaim](../experiences/archives_recherche/persistent_top10_dip.md#32-reclaim-r50r100--no-go) |
| Tiebreaker `dip_quality` | Amélioration mécanique et métriques favorables, mais seulement 18 substitutions OOS | `INCONCLUSIVE_LOW_SAMPLE` | [Tiebreaker DIP](../experiences/archives_recherche/Tiebreaker.md) |
| Smart sector cap | Cap exposition 20 % et hybride count/exposition/corrélation retirent ou ajoutent de mauvais ensembles de trades | C0 count=2 conservé ; C1/C2 `NO_GO` | [Smart sector cap](../experiences/archives_recherche/smart_sector_cap_verdict_2026-08-27.md) |

## Calibration et transformation des scores Oracle

| Expérience | Résultat | Statut | Documentation |
|---|---|---|---|
| Percentile quotidien `rank` | Transformation déterministe, sans cible ni fit ; préserve l'ordre relatif | Contrat adapté au gate percentile | [Calibration Oracle](../experiences/archives_recherche/calibration_oracle_exterme.md#rank--percentile-intra-jour-relatif) |
| Calibration isotonic | Mapping score → fréquence d'extrême ; améliore la sémantique probabiliste mais pas l'AUC ou le classement | Non utilisable en backtest strict sans artefact calibré PIT gelé | [Isotonic](../experiences/archives_recherche/calibration_oracle_exterme.md#isotonic--proba-calibrée-absolue-pav), [contrat actuel](oracle/04_train_walk_forward_et_calibration.md#calibrationcombinaison) |
| Oracle brut `none` | Score OOS brut utilisé lorsque le consommateur reclasse quotidiennement et qu'aucun calibrateur PIT antérieur n'est disponible | Contrat actuel du backtest strict | [Entraînement/calibration Oracle](oracle/04_train_walk_forward_et_calibration.md#calibrationcombinaison) |

## Oracle Extreme — campagnes de construction et d'ablation

| Campagne | Axes testés | Conclusion conservée | Documentation |
|---|---|---|---|
| Oracle historique TOP/BOTTOM | Deux modèles directionnels au-dessus du ranking | Les deux côtés apprenaient surtout une magnitude commune ; architecture remplacée | [Synthèse Oracle](../experiences/oracle_extreme.md) |
| Oracle O0 binaire | `D1 ∪ D10` contre le milieu, sans Global Rank comme entrée | Contrat actuel : magnitude uniquement, gate percentile quotidien | [Concept Oracle](oracle/01_concept_et_architecture.md) |
| Diagnostics hard negatives/confounders | Faux positifs, sévérité, features, fondamentaux, cas catastrophiques | Diagnostics utiles, pas de gate live automatiquement validé | [Diagnostics Oracle](oracle/06_diagnostics_et_historique.md) |
| Ablations Oracle 01–11 | Ranks XS, raw simple, momentum, tendance, volatilité, volume, RSI, régime, transformations et z-scores | Comparaison corrigée terminée : l'AUC seule donne un classement trompeur ; le meilleur gain d'amplitude TOP20 est seulement +0,0215 point/jour apparié | `config/features/oracle/` et [comparaison corrigée](oracle_ablation_corrected_comparison.md) |
| Combinaisons Oracle 12–14 | Retraits combinés marché/régime, engineered transforms et momentum | Aucun profil promu ; corrélations 0,974–0,980 avec la baseline et seulement ~3 % de décisions TOP20 modifiées, donc aucun ensemble justifié | [Comparaison corrigée](oracle_ablation_corrected_comparison.md) |

## Global Ranking et Per-Sector — historique B0 à B44

Les campagnes B0–B44 ont testé les familles de features, backends, objectifs de
ranking, profondeur historique, taille d'univers et volume. Le dossier suivant
contient les rapports détaillés batch par batch :
[campagnes Global Ranking](../experiences/campagnes_global_ranking/README.md).

| Série | Variantes documentées | Documentation |
|---|---|---|
| B0–B3 | baseline, sentiment, scores screener, short score | [B0](<../experiences/campagnes_global_ranking/test/B0 Baseline.md>), [B1](<../experiences/campagnes_global_ranking/test/B1 sentiement.md>), [B2](<../experiences/campagnes_global_ranking/test/B2 scores screnner.md>), [B3](<../experiences/campagnes_global_ranking/test/B3 scores short.md>) |
| B4–B14 | SPY, VIX/VXN/VIX3M/MOVE, fondamentaux, CAPM, macro, historique de scores, secteur et stacking | [B4](<../experiences/campagnes_global_ranking/test/B4 Short + SPY.md>), [B5](<../experiences/campagnes_global_ranking/test/B5 Short + SPY + Vix.md>), [B6](<../experiences/campagnes_global_ranking/test/B6 Short + SPY + Vxn.md>), [B7](<../experiences/campagnes_global_ranking/test/B7 Short + SPY + Vix3m.md>), [B8](<../experiences/campagnes_global_ranking/test/B8 Short + SPY + Move.md>), [B9](<../experiences/campagnes_global_ranking/test/B9 Short + SPY + Fondamentaux.md>), [B10](<../experiences/campagnes_global_ranking/test/B10 Short + SPY + CAPM.md>), [B11](<../experiences/campagnes_global_ranking/test/B11 Short + SPY + Macro.md>), [B12](<../experiences/campagnes_global_ranking/test/B12 Short + SPY + Score histo.md>), [B13](<../experiences/campagnes_global_ranking/test/B13 Short + SPY + sectoriel.md>), [B14](<../experiences/campagnes_global_ranking/test/B14 Short + SPY + stacking.md>) |
| B15–B19 | transformations T1/T2/T3 et profondeur/folds | [B15](<../experiences/campagnes_global_ranking/test/B15 Short + SPY + T1.md>), [B16](<../experiences/campagnes_global_ranking/test/B16 Short + SPY + T2.md>), [B17](<../experiences/campagnes_global_ranking/test/B17 Short + SPY + T3.md>), [B18](<../experiences/campagnes_global_ranking/test/B18 Short + SPY + from 2011 + max 8 slits.md>), [B19](<../experiences/campagnes_global_ranking/test/B19 Short + SPY + from 2011 + max 16 slits.md>) |
| B20–B27 | YetiRank, QueryRMSE, QuerySoftMax, puis variantes CAPM | [B20](<../experiences/campagnes_global_ranking/test/B20 Short + SPY + YetiRank.md>), [B21](<../experiences/campagnes_global_ranking/test/B21 Short + SPY + QueryRMSE.md>), [B22](<../experiences/campagnes_global_ranking/test/B22 Short + SPY + QuerySoftMax.md>), [B25](<../experiences/campagnes_global_ranking/test/B25 Short + SPY + CAPM + YetiRank.md>), [B26](<../experiences/campagnes_global_ranking/test/B26 Short + SPY + CAPM + QueryRMSE.md>), [B27](<../experiences/campagnes_global_ranking/test/B27 Short + SPY + CAPM + QuerySoftMax.md>) |
| B30–B34 | P1–P3, fondamentaux, historique scores, secteur, screener avec YetiRank | [B30](<../experiences/campagnes_global_ranking/test/B30 Short + SPY + YetiRank +  P1-3.md>), [B31](<../experiences/campagnes_global_ranking/test/B31 Short + SPY + Fondamentaux + YetiRank.md>), [B32](<../experiences/campagnes_global_ranking/test/B32 Short + SPY + Score histo + YetiRank.md>), [B33](<../experiences/campagnes_global_ranking/test/B33 Short + SPY + sectoriel + YetiRank.md>), [B34](<../experiences/campagnes_global_ranking/test/B34 scores screnner + YetiRank.md>) |
| B35–B39 | univers 196/300/393 et challenger XGBoost rank | [B35](<../experiences/campagnes_global_ranking/test/B35 B25 + symbols 196.md>), [B36](<../experiences/campagnes_global_ranking/test/B36 B20 + symbols 196.md>), [B37](<../experiences/campagnes_global_ranking/test/B37 B25 + symbols 393.md>), [B38](../experiences/campagnes_global_ranking/test/B38%20B25%20avec%20300%20symblos%20%28parmi%20les%20400%29.md), [B39](<../experiences/campagnes_global_ranking/test/B39-B25-XGBoost-rank-ndcg-P3-3.md>) |
| B40–B44 | volume features, configurations B4/B20/B25 et extension train 2024 | [B40](<../experiences/campagnes_global_ranking/test/B40-B4-volume-features-P3-5.md>), [B41](<../experiences/campagnes_global_ranking/test/B41-B25-volume-features-P3-5.md>), [B42](<../experiences/campagnes_global_ranking/test/B42-B20-volume-features-P3-5.md>), [B44](<../experiences/campagnes_global_ranking/test/B44-B41-config-global-only-train-end-2024-12-31.md>) |
| Synthèse Global/Per-Sector | comparaison de tous les horizons, champions, splits, régimes et backtests | [Rapport comparatif](<../experiences/campagnes_global_ranking/test/test_global_per_sector.md>), [synthèse durable](../experiences/global_ranking_et_per_sector.md) |

## Expériences risque, exécution et lifecycle liées à l'interprétation ML

Ces campagnes ne cherchent pas directement D1/D10, mais elles déterminent si un
signal ML observé peut être monétisé sans biais d'exécution.

| Campagne | Conclusion | Documentation |
|---|---|---|
| Audit du backtest historique | Biais pullback et propagation TP découverts puis corrigés ; nécessité de la parité production | [Audit backtest](../experiences/archives_recherche/backtest_audit.md) |
| TP / risk-execution | Plusieurs TP testés ; amélioration locale non confirmée OOS | [Synthèse TP/risk](../experiences/archives_ml/synthese_tp_risk_execution_2026-08-18.md) |
| Time-stop/parité | Différence entre lifecycle de recherche et production mise en évidence | [Synthèse risque/lifecycle](../experiences/risque_execution_lifecycle.md) |
| Drawdown controller B4 | Contrôleur et gates paper validés dans son contrat historique | [B4 paper](../experiences/archives_recherche/c2_b4_breaker_go_paper_2026-08-21.md) |
| Force-close catastrophe | `CLOSE_ALL` et `CLOSE_LONGS` à -8 % rejetés | [E44](../experiences/archives_recherche/b4_force_close_side_attribution.md) |
| Validation/recalibration | Séparation entraînement, calibration, promotion et OOS | [Synthèse validation](../experiences/validation_et_recalibration.md) |

## Pistes préparées mais non encore exécutées

| Priorité actuelle | Piste | Question | Statut | Protocole |
|---:|---|---|---|---|
| 1 | Flux signé trades/NBBO Eroya proche de la clôture | L'agression bid/ask et le déséquilibre NBBO ajoutent-ils une direction dans Oracle TOP20 ? | `FAIT_NO_GO` : agrégat 5 min instable ; accélération 30 min AUC 0,567 et 5/7 semestres, mais p=0,149 et p Bonferroni=1. Aucun modèle autorisé | [Flux signé trades/NBBO](signed_trade_flow_pilot.md) |
| 2 | Modèle temporel multi-horizon | Un apprentissage commun H3/H5/H10/H20 régularise-t-il la direction ? | `PROPOSED`, conditionnel à V2 | À formaliser |
| 3 | Portefeuille relatif | Un spread dollar-neutral peut-il monétiser un faible ranking sans direction absolue ? | `FAIT_NO_GO` : H3 net quasi nul ; H20 +0,304 % net par cohorte mais seulement 4/9 folds positifs, queue SHORT encore haussière | [Pré-gate portefeuille relatif](oracle_relative_portfolio.md) |

## Audit des 49 méthodes de la roadmap professionnelle

Cette section confronte
[la roadmap des méthodes quant](alpha_trade_quant_professional_methods_roadmap.md)
au code et aux expériences réellement présents au 6 septembre 2026. Les états
ont le sens suivant :

- `ACTIF` : méthode intégrée et utilisée dans l'application ou ses harnais ;
- `FAIT_NO_GO` : expérience exécutée, hypothèse non promue ;
- `EN_COURS` : campagne actuellement exécutée ;
- `PARTIEL` : une partie seulement du contrat a été testée ou industrialisée ;
- `À_FAIRE_CONDITIONNEL` : pertinent uniquement si son prérequis passe ;
- `À_FAIRE_PRIORITAIRE` : information nouvelle potentiellement utile ;
- `DIFFÉRÉ` : intérêt possible mais rapport signal/complexité faible maintenant ;
- `À_ÉVITER` : non justifié dans l'état actuel des preuves.

### 1–10 — formulation du signal et trajectoires

| N° | Méthode | État réel | Décision et preuve |
|---:|---|---|---|
| 1 | Tail Classification D1/D10 | `FAIT_NO_GO` statique et temporel | GlobalDirection, le modèle mutualisé statique et Temporal V2 ont échoué. V2 trouve au mieux 0,5143 avec l'état statique ; les trajectoires ne l'améliorent pas. Voir [GlobalDirection](../experiences/archives_recherche/global_direction_h20.md), [shared directional](shared_directional_oracle_events.md) et [Temporal V2](temporal_d1d10_v2.md). |
| 2 | Temporal Feature Engineering | `FAIT_NO_GO` ancien et V2 | Après l'ancien test sur scores clairsemés, V2 a testé proprement 27 séries locales denses, N=3/5/10 et T0/T1/T2. Aucun T2 ne gagne +0,01 contre T0 ; N10 dégrade Logistic. Voir [historique temporel](../experiences/archives_recherche/global_direction_temporal.md) et [Temporal V2](temporal_d1d10_v2.md). |
| 3 | Meta-Labeling | `PARTIEL` | La cascade Oracle → spécialistes LONG/SHORT existe techniquement. L'entraînement directionnel conditionnel Oracle a échoué en généralisation ; le méta-label temporel n'est pas validé. Conserver l'architecture, pas la considérer comme alpha démontré. Voir [bundle](per_symbol/07_bundle_oracle_long_short.md). |
| 4 | Cross-Sectional Ranking | `ACTIF` global ; `FAIT_NO_GO` post-Oracle | Global Ranking est une brique complète. Le ranker restreint au TOP20 Oracle n'a pas franchi les gates ; PairLogit est retesté dans V2 sur les trajectoires. Voir [Global Ranking](global_ranking/README.md) et [ranker conditionnel](conditional_oracle_ranker.md). |
| 5 | Cross-Feature Divergence | `PARTIEL`, `FERMÉ_CONDITIONNEL` | Plusieurs divergences existent déjà parmi les features EXPERT. L'ablation supplémentaire était conditionnée à un signal V2 ; Dataset A étant NO_GO, elle n'est pas ouverte. |
| 6 | Relative Trajectory | `PARTIEL`, `FERMÉ_CONDITIONNEL` | Les niveaux de force relative et leurs deltas/pentes sont inclus dans V2. Une trajectoire stock moins secteur autonome n'est pas lancée, car le gate Dataset A préalable a échoué. |
| 7 | Multi-Horizon Agreement | `PARTIEL`, `FERMÉ_CONDITIONNEL` | Les features multi-horizons et l'audit de consensus existent. Le test directionnel supplémentaire était conditionné à un V2 informatif ; il n'est pas ouvert. Voir [consensus OOF](oof_consensus_audit.md). |
| 8 | Persistence | `ACTIF` ailleurs ; `FAIT_NO_GO` D1/D10 V2 | V2 a inclus la fraction de variations positives sur N sans améliorer T0. Ne pas confondre ce résultat avec la persistance Global Rank/DIP. Voir [DIP historique](../experiences/archives_recherche/persistent_top10_dip.md). |
| 9 | Velocity / Acceleration | `FAIT_NO_GO` D1/D10 V2 | V2 a testé pentes, dispersion, persistance et accélération canonique dans T2. Aucun T2 ne franchit le gate de gain ; pas d'ablation séparée justifiée. |
| 10 | Change-Point Detection | `DIFFÉRÉ` | Aucun test causal dédié CUSUM/PELT n'a été trouvé. À envisager seulement si V2 montre qu'une dynamique simple existe mais reste mal captée ; sinon ce serait du feature mining supplémentaire. |

### 11–19 — conditionnement, spécialistes et modèles séquentiels

| N° | Méthode | État réel | Décision et preuve |
|---:|---|---|---|
| 11 | Event-Conditioned Models | `PARTIEL` / majoritairement `FAIT_NO_GO` | Earnings, Form 4, news, analystes et 8-K ont été audités. Form 4 et earnings ne passent pas ; 8-K et Analyst Insights restent inconclusifs. Un nouveau modèle conditionné exige une série PIT plus dense ou une source nouvelle. Voir [POC Eroya](eroya_directional_poc.md). |
| 12 | Regime-Conditioned Models | `FAIT_NO_GO` pour la direction | Les régimes sont disponibles comme features et dans le risque. Le modèle directionnel quotidien de régime Oracle n'a produit aucun avantage stable. Ne pas créer maintenant des experts séparés par régime. Voir [E5](oracle_daily_regime_direction.md). |
| 13 | Mixture of Experts | `DIFFÉRÉ` | Aucun ensemble de patterns directionnels validés ne justifie encore un gating model. Requis : au moins deux experts complémentaires ayant chacun un avantage OOF. |
| 14 | Trajectory Clustering | `À_FAIRE_CONDITIONNEL` diagnostique | Non exécuté pour D1/D10. Autorisé uniquement après un signal V2, pour comprendre plusieurs formes de D1/D10 ; pas pour réoptimiser la même période. |
| 15 | Contrastive Learning | `À_ÉVITER` maintenant | Non implémenté et disproportionné sans séparabilité tabulaire préalable. |
| 16 | 1D-CNN / TCN | `NON_OUVERT` | Le prérequis T2 >= +0,01 d'AUC same-date contre T0 a échoué. Ajouter un réseau ne répondrait pas à l'absence de signal tabulaire. |
| 17 | LSTM séquentiel | `ACTIF` per-symbol générique ; `NON_OUVERT` D1/D10 | LSTM existe dans ModelFactory, mais le challenger mutualisé de polarité n'est pas lancé après le NO_GO tabulaire V2. |
| 18 | Transformer temporel | `À_ÉVITER` | Séquences de 4 à 11 observations et absence actuelle de signal ne justifient ni paramètres ni complexité supplémentaires. |
| 19 | Calibration | `ACTIF`, application conditionnelle | Platt/isotonic/temperature-vector et la gouvernance existent. E2-B a montré qu'une calibration correcte ne sauve pas un ranking faible. Calibrer Temporal uniquement après Dataset C et stabilité du classement. Voir [recalibration](recalibration_et_promotion.md). |

### 20–29 — protocole scientifique et traitement des données

| N° | Méthode | État réel | Décision et preuve |
|---:|---|---|---|
| 20 | Feature Ablation | `ACTIF` et largement `FAIT` | Campagnes Global Ranking B0–B44, Oracle 01–14, Per-Symbol S7/V2 et sources Eroya. Continuer seulement par familles préfixées sur mêmes lignes, pas par suppression opportuniste. |
| 21 | Direction vs Amplitude Audit | `ACTIF` / `FAIT` | E6-A valide l'amplitude Oracle ; tous les harnais directionnels récents séparent rendement signé et amplitude. V2 recalcule correctement tail-vs-middle, contrairement à l'ancien `dir_vs_amp`. Voir [E6-A](oracle_amplitude_audit.md). |
| 22 | Same-Date Evaluation | `ACTIF` | Métrique centrale des modèles mutualisés, rankers, consensus et V2. Elle évite qu'un régime de date soit pris pour une séparation cross-sectionnelle. |
| 23 | Pairwise Ranking | `FAIT_NO_GO` statique et temporel | R1 PairLogit sur le pool Oracle a échoué. Dans V2, PairLogit reste sous 0,50 d'AUC same-date avec des buckets non monotones malgré les trajectoires. |
| 24 | Purged Walk-Forward | `ACTIF` | Oracle, Global Ranking, Per-Symbol et recherches partagées utilisent le WF. V2 impose `oracle_available_date < test_start`, donc les targets H20 du train sont connus avant le test. |
| 25 | Embargo / Leakage Controls | `ACTIF` | Assertions de features interdites/futures, garde de disponibilité target, Oracle OOF, preprocessing train-only et contrôles PIT sont présents. La confirmation finale V2 reste déclarée indisponible car 2018–2025 a déjà été observé. |
| 26 | Missingness as Information | `PARTIEL` | `is_filled`, âges de snapshots et âges d'événements existent dans plusieurs datasets. V2 local n'ajoute pas mécaniquement des centaines de flags. À compléter seulement pour les sources irrégulières réellement retenues. |
| 27 | Event Recency | `PARTIEL` / sources testées non promues | Distance aux earnings, récence Form 4/news/événements ont été testées dans les POC correspondants sans signal suffisant. Garder comme contrat standard pour toute nouvelle source événementielle. |
| 28 | Ensemble Models | `ACTIF` pour championnat ; `FAIT_NO_GO` pour consensus directionnel | La sélection de champion LSTM/LightGBM/CatBoost existe. Le consensus OOF des modèles directionnels n'améliore pas le meilleur composant ; ne pas rechercher des poids post-hoc. Voir [C1](oof_consensus_audit.md). |
| 29 | Feature Neutralization | `ACTIF` / `FAIT` | Features SPY/secteur, CAPM et cibles résiduelles ont été testées. Les campagnes Global Ranking montrent leur utilité contextuelle ; les cibles directionnelles résidualisées n'ont pas résolu D1/D10. Voir [campagnes Global](../experiences/campagnes_global_ranking/README.md) et [E1](shared_directional_oracle_events.md). |

### 30–39 — risque, portefeuille et formulations alternatives

| N° | Méthode | État réel | Décision et preuve |
|---:|---|---|---|
| 30 | Risk Overlay | `ACTIF` | Moteur risque/exécution séparé, stops, TP, drawdown, volatilité cible et protections sont implémentés et documentés. Le risque ne doit pas être utilisé pour masquer un signal directionnel absent. Voir [risque/lifecycle](../experiences/risque_execution_lifecycle.md). |
| 31 | Portfolio Constraints | `ACTIF` ; portefeuille relatif `FAIT_NO_GO` | Max positions, exposition sectorielle, exposition brute/nette, drawdown et liquidité sont consommés par le backtest/production. Le pré-gate dollar-neutral dans le TOP20 Oracle obtient +0,304 % net par cohorte H20, mais seulement 4/9 folds positifs ; aucun replay n'est autorisé. Voir [portefeuille relatif Oracle](oracle_relative_portfolio.md). |
| 32 | Transaction Cost Awareness | `ACTIF` | Commission, slippage, spread, intérêt de marge et replay d'exécution font partie des contrats canoniques. Les diagnostics ML purs restent avant coûts ; tout GO doit ensuite passer le backtest net. |
| 33 | Probability Thresholding | `FAIT`, non promu | Les seuils 0,55/0,80/0,85/0,90 ont été comparés sur le bundle directionnel ; aucune politique robuste n'en est sortie. Ne pas reprendre un sweep fin sans nouveau modèle validé. |
| 34 | Symbol-Specific Thresholds | `À_ÉVITER` | Les gates de sélection de candidats per-symbol sont des contrôles de qualité, pas des seuils de trading optimisés par ticker. L'échantillon de tails reste trop faible pour cette recherche. |
| 35 | Per-Symbol Fine-Tuning | `FAIT_NO_GO` pour la mission Oracle | Les spécialistes LONG/SHORT et leur population conditionnelle Oracle sont implémentés. L'amélioration développement ne s'est pas généralisée. Capacité technique conservée, hypothèse ML non promue. |
| 36 | Hierarchical Models | `PARTIEL`, `DIFFÉRÉ` | Global, Per-Sector et Per-Symbol existent comme modules distincts, mais pas comme modèle hiérarchique joint avec shrinkage. Inutile avant un signal partagé stable. Voir [Per-Sector](per_sector/README.md). |
| 37 | Survival / Time-to-Event | `PARTIEL`, `FAIT_NO_GO` proche | First-touch, rentabilité path-aware et veto de risque ont étudié le chemin et l'ordre des barrières ; ils ont échoué. Un vrai modèle de durée n'est pas prioritaire tant que H20 reste le contrat. |
| 38 | Régression directe des rendements | `FAIT_NO_GO` | E1 a prédit le rendement signé H3/H5/H10/H20 ; IC proche de zéro et branche SHORT négative. Ne pas relancer sans données nouvelles. |
| 39 | Ordinal Classification | `FAIT_NO_GO` | GlobalDirection ordinal D1/milieu/D10 et objectif rank ont été testés sans battre les baselines. Dataset C V2 sera un audit de scoring du milieu, pas une réouverture opportuniste de cette cible. |

### 40–49 — méthodes avancées, robustesse et données alternatives

| N° | Méthode | État réel | Décision et preuve |
|---:|---|---|---|
| 40 | Multitask Learning | `À_ÉVITER` maintenant | Aucun avantage à remélanger amplitude, direction et rendement après avoir clarifié leurs rôles. Une future tête multi-horizon directionnelle serait une expérience distincte, pas un modèle end-to-end. |
| 41 | Reinforcement Learning | `À_ÉVITER` | Ne résout ni la faiblesse informationnelle D1/D10 ni les problèmes de couverture. |
| 42 | Genetic Programming / Symbolic Search | `À_ÉVITER` | Risque de data mining excessif sur une période déjà largement observée. |
| 43 | SHAP Pattern Discovery | `À_FAIRE_CONDITIONNEL` diagnostique | Feature importance existe dans plusieurs entraînements, mais une analyse SHAP de trajectoires n'est utile qu'après un GO OOF V2. Elle n'est jamais une preuve autonome d'alpha. |
| 44 | Counterfactual Analysis | `PARTIEL` | Des contrefactuels de lifecycle/stops et de risque existent. Aucun contrefactuel directionnel de trajectoire n'est justifié avant un modèle V2 informatif. |
| 45 | Placebo Tests | `NON_DÉCLENCHÉ` pour V2 | Le placebo était obligatoire avant promotion d'une variante. Aucun T2 n'ayant passé le gate primaire, l'exécuter ne changerait pas la décision NO_GO et Dataset B reste fermé. |
| 46 | Bootstrap par Date | `NON_DÉCLENCHÉ` pour V2 | Le bootstrap du delta T2-T0 était prévu pour une variante candidate. Tous les deltas sont sous +0,01 ; aucun N n'est sélectionné et le contrôle n'est pas requis pour rejeter l'hypothèse. |
| 47 | Stability Selection | `PARTIEL` | Les gates fold/année et ablations par famille existent. La stabilité des rangs d'importance feature par fold n'est pas encore produite dans V2 ; à ajouter seulement pour une variante candidate. |
| 48 | Data Source Incrementality | `FAIT` sur les sources disponibles | Form 4 a eu une ablation modèle, les autres familles ont été comparées sur des populations communes lorsque la couverture le permettait. Aucune source Eroya testée n'est promue. Réouvrir seulement avec une série PIT réellement nouvelle et dense. |
| 49 | Alternative Data Families | `PARTIEL / NO_GO_TICKS_OPTIONS_VOLUME` | Flux signé, prix/liquidité et séance intraday sont rejetés. Le mapping Options `v` a été corrigé : le ratio volume call/put est enfin testable mais instable, H3 AUC 0,619 portée uniquement par 2022. Aucun feature n'est promu. Borrow fee/utilization et auction imbalance restent bloqués faute de source. Voir [Options E7](options_directional_poc.md), [flux signé](signed_trade_flow_pilot.md) et [prix/liquidité tick](tick_price_liquidity_audit.md). |

## Correctif transversal de qualité des labels Oracle

L'audit D10 a découvert 36 faux rendements issus des restructurations WFRD/CHRD
et 103 targets utilisant un prix D+H forward-fillé. Le correctif fail-closed est
implémenté : barres réelles aux deux extrémités, registre de ruptures d'identité,
quarantaine des sauts inexpliqués, traçabilité du rendement brut et segmentation
des features rolling. Le dry-run complet isole exactement 139 lignes sur
890 928. Voir [audit D10 et contrat corrigé](d10_corporate_action_anomaly_audit.md).

## P0 — audit de l’univers Oracle 400

L’univers statique du batch `model-factory-20260907170018-0e94ac` est audité
dans [P0 — univers Oracle 400](oracle_universe_p0_audit.md). Le biais de
sélection est confirmé : 112/400 symboles commencent après le début de la
période et 60 en 2020 ou après. Les 20 % de symboles les plus contributeurs
créent 41 % des tails ; leur fréquence est corrélée à 0,895 avec la volatilité
et 0,918 avec le range médian. Les snapshots PIT existants sont trop dégradés
pour servir immédiatement de gold standard. Statut : `FAIT_BIAIS_CONFIRMÉ`,
avec P0b bar-only/PIT qualifié comme prochaine étape avant tout réentraînement.

P0b est maintenant terminé. L'admission bar-only quotidienne depuis les 2 696
candidats produit 3,93 M de lignes et un univers médian de 1 550 titres.
Seulement 67,7 % des anciennes lignes passent les nouveaux gates quotidiens et
9,9 % des appartenances extrêmes changent. Les 20 % de symboles les plus
contributeurs produisent désormais 52,2 % des tails : sélectionner les titres
les plus volatils est explicitement rejeté. Voir
[P0b — univers dynamique](oracle_universe_p0b_dynamic.md). Statut :
`FAIT_DYNAMIC_BAR_ONLY`, avec capitalisation/type/pays historiques et titres
radiés restant à qualifier.

P0c compare ensuite, sur les mêmes 3,93 M lignes, le rendement brut, le
vol-scaled, le rang intra-quintile de volatilité et le rang sectoriel. Aucune
variante ne franchit tous les gates. `vol_strata` réduit la concentration de
52,2 % à 42,3 %, mais conserve 89,86 % de l'amplitude contre un gate préfixé à
90 %. Le seuil n'est pas relâché a posteriori ; le label brut reste canonique.
Voir [P0c — cibles Oracle](oracle_universe_p0c_targets.md). Statut :
`FAIT_NO_PROMOTION`, challenger `vol_strata` réservé à une confirmation future.

P0d construit ensuite, sans utiliser labels ni performances futures, un nouvel
échantillon de recherche de 400 titres depuis les 2 696 candidats. Après gates,
995 titres sont éligibles. La sortie respecte exactement les quotas : 260 mid,
100 large, 40 small ; volatilité 60/80/100/100/60 ; bêta 80 par quintile. Elle
couvre 44 secteurs, avec un maximum de 16 titres par secteur, et ne partage que
101 symboles avec l'ancien univers 400. Le fichier est reproductible par
cutoff/seed/hash, mais reste `RECONSTRUCTED_GRADE_B` et ne rend pas 2026H1 OOS.
Voir [P0d — univers équilibré 400](oracle_universe_p0d_balanced400.md). Statut :
`FAIT_BALANCED_400`, prochaine étape préfixée P0e de comparaison OOF à contrat
Oracle identique.

P0e compare ensuite le témoin `model-factory-20260907170018-0e94ac` au batch
Balanced 400 `model-factory-20260908183941-7826b4` sur 14 folds et 1 764 dates
OOF communes. Le nouvel univers augmente marginalement l'AUC (0,6851→0,6882),
mais diminue la précision TOP20 (40,00→38,94 %), le rappel
(41,37→39,14 %) et le lift d'amplitude (1,591→1,515). Les IC 95 % par blocs de
21 séances sont entièrement négatifs pour ces quatre mesures TOP20. Il ne gagne
que 2/15 semestres en AUC et 3/15 en lift d'amplitude. Statut :
`FAIT_NO_PROMOTION_PERFORMANCE`. L'ancien 400 reste un témoin biaisé et le
Balanced 400 un échantillon de recherche ; la suite est P0f sur l'univers large
dynamique. Voir [P0e — comparaison OOF](oracle_universe_p0e_comparison.md).

P0f est `FAIT_GO_RECHERCHE_AMPLITUDE`. Le batch de confirmation
`model-factory-20260909051302-323684` produit 3,93 M de labels, 14 folds et
2,91 M de prédictions OOS du 5 juillet 2018 au 11 juillet 2025. Sur les 1 512
dates communes avec le premier batch 12-fold, les prédictions et métriques sont
strictement identiques. Sur 1 764 dates face à l'ancien 400, les deltas TOP20
sont +4,08 points de précision, +2,74 points de rappel, +0,095 de lift amplitude
et +3,23 points de rétention ; tous les IC 95 % par blocs restent positifs. Face
au Balanced 400, les quatre deltas sont aussi positifs. P0f devient donc le
contrat de recherche recommandé pour l'Oracle d'amplitude. Il ne résout pas la
direction : son TOP10 contient 25,5 % de D1 et 25,0 % de D10. Le batch reste
`serving_ready=false` jusqu'à l'adaptation et la validation du serving. Voir
[P0f — entraînement dynamique](oracle_universe_p0f_dynamic_training.md).

P0g est `FAIT_NO_GO_DIRECTION`. Le témoin directionnel mutualisé figé,
sans contexte symbole/secteur, a été réentraîné sur les 582 700 événements
TOP20 OOS du batch P0f confirmé. Sur neuf folds et 179 605 observations D1/D10,
il obtient AUC 0,4904 et IC quotidien −0,0147. Le TOP LONG contient 46,88 % de
D10 contre 53,12 % de D1 ; le TOP SHORT produit −1,43 % de rendement signé.
Le dernier fold 2025 est favorable, mais les autres folds sont instables et
l'agrégat reste inférieur au hasard. Les variantes lourdes E1/E2 ne sont donc
pas relancées sans information PIT nouvelle. Le correctif technique reconstruit
désormais le cache directionnel manquant des batchs Oracle autonomes à partir
des seules lignes persistées traçables par `fold_start`. Voir
[P0g — impact directionnel](oracle_universe_p0g_directional_impact.md).

P0h est `IMPLÉMENTÉ_SHADOW_ONLY`. Le batch P0f dynamique peut désormais
calculer son admission PIT quotidienne, ses features, ses rangs et ses scores
Oracle en dehors des tables de serving. Les fragments Parquet portent
`prediction_mode=shadow`, `champion_t_start` et le gate TOP20 ; le rapport
porte `trading_eligible=false`. Sans `--oracle-shadow`, le batch reste
bloqué. L'IHM active automatiquement la case shadow lorsqu'elle détecte un
profil `pit_dynamic_bars`. Une première collecte 2025-07-14→2026-06-30
reste à exécuter, puis à évaluer lorsque les rendements H20 sont disponibles.
Voir [P0h — serving shadow dynamique](oracle_universe_p0h_shadow_serving.md).

P0i est `FAIT_GO_AMPLITUDE_SHADOW_NO_GO_TRADING`. Le run holdout dynamique
compte 462 461 labels H20 valides sur 230 séances. L'AUC atteint 0,7742 et le
lift d'amplitude TOP20 1,757 ; en 2026H1 ils restent respectivement à 0,7727 et
1,709. Les déciles du score sont parfaitement monotones sur le rendement
absolu. En revanche, parmi les vrais extrêmes retrouvés en 2026H1, 51,27 % sont
positifs : la direction reste pratiquement équilibrée. P0i valide donc le
détecteur d'amplitude, pas une stratégie LONG/SHORT. La suite autorisée est un
canary shadow P0j, sans alimentation des tables de trading.

Voir [P0i — évaluation holdout shadow](oracle_universe_p0i_shadow_evaluation.md).

P0j est `IMPLÉMENTÉ_CANARY_SHADOW`. Le canary quotidien choisit la dernière
séance EOD disponible, exécute l'admission P0b et l'Oracle dans des Parquet
isolés, contrôle couverture/distribution contre la baseline P0i, puis évalue
automatiquement les runs arrivés à H20 en reconstruisant les labels en dry-run.
Le registre est local, idempotent par date et protégé contre deux exécutions
simultanées. La tâche Windows est fournie mais n'est pas installée
automatiquement. P0j reste `research_only` et n'alimente aucune table ML.

Voir [P0j — canary quotidien](oracle_universe_p0j_daily_canary.md).

Premier run P0j réel : `FAIT_WARN_AGE_ONLY` au 10 juillet 2026. Les 2 097
scores et le TOP20 de 420 titres ont été écrits uniquement en Parquet. Le PSI
de 0,0182, la moyenne des scores et la couverture restent dans les bandes P0i ;
le seul avertissement est l'âge du champion, 548 jours. Les deux tables de
prédictions contiennent zéro ligne pour ce batch et cette date. L'évaluation
réalisée reste en attente des vingt séances futures.

La branche d'évaluation retardée a été validée séparément au 9 juin 2026 :
2 033 labels exploitables, AUC 0,8044, précision TOP20 47,17 % et lift
d'amplitude 1,884. Le registre a correctement basculé à une date évaluée sur
vingt requises, sans écrire en base.

La source EODHD étant volontairement arrêtée, `stock_bars_daily` se termine au
10 juillet 2026. P0j reste optionnel : sans nouvelle barre, la tâche quotidienne
est idempotente et ne produit aucune observation supplémentaire. Elle peut être
désinstallée sans supprimer les artefacts. Voir la section
[caractère optionnel et retrait propre](oracle_universe_p0j_daily_canary.md#caractère-optionnel-et-retrait-propre).

P0k est ouvert pour répondre à une limite de P0g : seul le classifieur D1/D10
direct a été revalidé sur le nouvel univers dynamique. Une campagne courte et
préfixée recontrôle les trois formulations réellement sensibles à la population
quotidienne — probabilités indépendantes E2, ranker conditionnel R1 et régime
quotidien E5. E4-B et les variantes lourdes ne sont autorisés que si ce premier
écran produit un signal stable. Voir
[P0k — revalidation directionnelle ciblée](oracle_universe_p0k_directional_revalidation.md).

## Pistes encore intéressantes après cet audit

### Priorité P0 — Temporal V2 fermé

Dataset A est terminé en `NO_GO_DATASET_A`. Bootstrap et placebo n'ont pas été
déclenchés, car aucune variante n'était éligible à une promotion. Dataset B/C,
N20, divergences, trajectoire relative, multi-horizon et réseaux séquentiels
restent fermés. Cette décision évite de chercher a posteriori un sous-groupe ou
un hyperparamètre favorable dans une hypothèse déjà rejetée.

### Priorité P1 — information véritablement nouvelle après l'échec V2

1. **Intraday 5 minutes de séance complète Eroya — `FAIT_NO_GO`** : 393 dates
   OOF ont été collectées et 330 séances passent la qualité. Aucun signal
   directionnel ne passe. La volatilité réalisée est descriptive pour
   l'amplitude (AUC 0,56, IC 0,18, 6/8 semestres) mais échoue Bonferroni à 0,30.
   Aucun modèle, profil ou stockage applicatif. Voir [trajectoire intraday de
   séance](intraday_session_path_pilot.md).
2. **Borrow fee/utilization/shares available — `BLOCKED_NO_PIT_HISTORY`** :
   piste squeeze/pression short pertinente, mais aucun historique PIT dense
   n'est disponible localement ou via Eroya. FINRA SLATE est repoussé à 2028.
   Voir [audit de faisabilité borrow](borrow_lending_data_feasibility.md).
3. **Capital flow signé — `FAIT_NO_GO`** : sur 200 événements, le flux agrégé
   échoue la stabilité. L'audit temporel préfixé ne le sauve pas : la meilleure
   accélération atteint AUC 0,567 et 5/7 semestres, mais p brute 0,149 et p
   Bonferroni 1,0. Aucun modèle ni découpage additionnel. Une famille séparée
   prix/spread/liquidité peut être auditée comme découverte sur les ticks déjà
   acquis, avec confirmation ultérieure obligatoire. Voir [flux signé
   trades/NBBO](signed_trade_flow_pilot.md).
4. **Épuisement du prix à la clôture — `FAIT_NO_GO`** : l'observation
   contrariante du premier échantillon ne se reproduit pas sur 400 dates
   disjointes. Le score fixe `-return_5m` obtient AUC 0,490, IC 0,005, p=0,627
   et 4/7 semestres favorables. La piste est fermée sans modèle. Une tentative
   initiale concentrée sur le ticker alphabétiquement premier a été interrompue
   avant rapport ; le correctif hash intra-date est testé. Voir [audit tick prix
   et liquidité](tick_price_liquidity_audit.md).
5. **Auction imbalance MOC/LOC — `BLOCKED_NO_DATA_SOURCE`** : cette donnée
   serait distincte des trades/NBBO et pertinente avant la clôture, mais le
   catalogue Eroya ne publie ni endpoint ni archive de messages de déséquilibre.
   Ne pas l'approximer à partir du dernier trade ou de la profondeur NBBO.
6. **Contexte intraday SPY/QQQ/IWM/VXX — `FAIT_NO_GO`** : 364 événements
   alignés et 305 tails. IWM-SPY atteint seulement AUC 0,52 ; volatilité SPY et
   mouvement VXX plafonnent à AUC amplitude 0,53. Tous les tests corrigés sont
   non significatifs. Voir [contexte intraday marché](intraday_market_context_pilot.md).

### Priorité P2 — uniquement après découverte d'un signal stable

- cross-feature divergence contrôlée ;
- trajectoire relative secteur/SPY ;
- cohérence multi-horizon ;
- SHAP et stability selection diagnostiques ;
- séquence aplatie puis TCN/1D-CNN ;
- intégration séparée dans LONG et SHORT, puis calibration et backtest net.

### Faible priorité ou arrêt actuel

- change-point avancé, clustering et mixture of experts sans patterns validés ;
- 13F/institutionnel pour des décisions H3–H20 ;
- LSTM D1/D10 avant TCN et avant preuve tabulaire ;
- Transformer, contrastive learning, multitask end-to-end, RL, genetic
  programming et seuils spécifiques par symbole.

## Multi-Horizon Oracle + Rolling Confirmation — `FAIT_WEAK_SIGNAL`

Quatre Oracle OOF H5/H10/H15/H20 sont alignés sur une coupe quotidienne
commune. Le POC pré-enregistré mesure MH0–MH3, la continuation après
J+5/J+10/J+15, la valeur incrémentale du consensus restant et une entrée
retardée symétrique S6-LS. Il est strictement `research_only` : aucune table,
aucun backtest et aucun flux live ne sont modifiés avant `GO_RESEARCH`.
L'univers courant `univers_filtred_equities.txt` implique un biais de survivance
et interdit `STRONG_GO`. Le run couvre réellement 284 symboles de juillet 2018
à juillet 2024. H5/H10/H15/H20 sont très corrélés (0,926–0,970), la sélection
multi-horizon contre REST n'est pas significative et S6-LS est négative. Un
signal exploratoire subsiste pour H20 seul + gagnant J+5 + Oracle restant
confirmé (écart quotidien +1,41 %, IC95 [+0,24 % ; +2,74 %]), mais il est
concentré dans les extrêmes et instable selon les années. Verdict `WEAK_SIGNAL` ;
phase 2 générale fermée, petit challenger OOS ciblé seulement. Voir
[protocole et mode d'emploi](multi_horizon_oracle_rolling_confirmation.md)
et [prompt de campagne](../../prompt/multi_horizon_oracle_rolling_confirmation_prompt.md).

Le challenger ciblé **Variante 2 — maintien rolling H5 jusqu'au TP** est
`FAIT_NO_GO`. Sur 30 566 entrées appariées, H20 fixe donne `+0,109 %` net/trade,
l'extension passive H60 `+0,120 %` et le rolling prix + H5 `-0,097 %`. Le rolling
perd `-0,217 %` par trade contre l'extension passive ; son delta quotidien
apparié vaut `-0,286 %`, IC95 `[-0,568 % ; -0,043 %]`. La cause principale est
le veto prix non positif, qui coupe 11 219 trades avant des récupérations
partielles. Le veto H5 seul est légèrement favorable sur sa sous-population,
mais trop faible et instable pour être promu. L'extension H60 seule n'est pas
significative et 95,5 % des trades sont inchangés face à H20. Aucun changement
du backtest ou du live. Voir la section résultat du
[protocole](multi_horizon_oracle_rolling_confirmation.md).

## E7 — Surveillance quotidienne KEEP / EXIT — `FAIT_NO_GO`

E7-A construit, pour chaque position H20 encore ouverte à une clôture, un état
PIT exécutable au prochain open. Il sépare strictement identité, features
observables et labels futurs (`KEEP`, avantage contre sortie immédiate, TP avant
stop, rendements et excursions futurs). `trade_id` est la future clé de groupe
anti-fuite et `label_end_date` la borne de purge. Le premier run a révélé puis
permis de corriger deux défauts avant entraînement : états de liquidation H20
obligatoire et historique technique tronqué à l'entrée. Son artefact est
supersédé ; E7-A doit être relancé. Aucun entraînement n'est autorisé avant le
nouvel audit de couverture, de distribution et de stabilité semestrielle. Voir
[E7 KEEP/EXIT](daily_position_keep_exit.md).

Le run E7-A corrigé contient 199 677 états sur 29 449 trades, une cible KEEP à
51,14 %, aucune décision H20 forcée et une couverture quasi complète. La forte
dérive semestrielle interdit une règle statique, mais l'état de position possède
assez de structure pour ouvrir E7-B. Trois modèles research-only sont prêts :
logistique calibrée, LightGBM calibré et LightGBM Huber sur l'avantage. Le gate
est le delta économique OOS de la première sortie contre H20, pas le F1.

E7-B est terminé sur six folds et 16 609 trades OOS. La meilleure politique,
LightGBM Huber sur l'avantage, ajoute `+0,080 %` par trade mais seulement
`+0,013 %` par date, IC95 `[-0,484 % ; +0,516 %]`, avec 2/6 folds positifs et
une corrélation score/avantage de `-0,016`. Les classifiers obtiennent AUC
environ 0,64 sans valeur économique stable. Le mécanisme évite fortement les
pertes de 2022H1 en sortant presque tout, puis détruit les gains de 2022H2 avec
la même réaction. Verdict `NO_GO` : aucun seuil ou modèle n'est promu.

## E8-A — Historique options PIT — `BLOCKED_NO_DENSE_PIT_HISTORY`

L'audit local reproductible ne trouve aucune table options en base. La meilleure
collecte comporte 625 événements, 155 symboles et 323 surfaces complètes
(51,68 %), mais seulement huit dates entre mai 2022 et juillet 2025, contre 504
requises. Les snapshots courants possèdent IV/Greeks/open interest sur quelques
contrats mais ne sont pas historiques. Il manque des quotes entrée/sortie
quotidiennes, IV/Greeks/OI historiques observés, taux, dividendes et ajustements
de contrats. E8-B n'est pas autorisé. Voir
[audit historique options PIT](options_pit_history_audit.md).

## E8-A2 — Source et coût d’acquisition — `ABANDON_COÛT`

Le TOP20 Oracle représente 28 736 événements sur les 504 dernières séances
éligibles, environ 57 par jour. Une collecte REST ciblée nécessite 363 511
tentatives pour une paire 45 DTE valorisée à H3/H5/H10/H20, soit environ
4,06 Gio bruts selon les hypothèses prudentes ; télécharger l’OPRA complet est
écarté. Un pilote de 60 dates réparties dans le temps représente 3 421 événements
et 43 276 tentatives. Le fournisseur techniquement préféré était ThetaData
Options Value, avec Massive Options Advanced comme repli opérationnel. Le
10 septembre 2026, la décision a été prise de ne souscrire à aucune source
payante : la campagne d'acquisition est donc fermée en `ABANDON_COÛT`.
Eroya n’est pas retenu tant que les droits de livraison des données américaines
ne sont pas confirmés. E8-B reste bloqué avant les gates du pilote. Voir
[source, coût et plan d’acquisition](options_acquisition_cost_audit.md).

## E8-A3 — Connecteur ThetaData et smoke — `ABANDON_COÛT`

Le connecteur REST v3 local et le smoke préfixé sont implémentés. Dix événements
Oracle TOP20 sont préparés sur cinq dates réparties de 2022 à 2024, avec un titre
faible et un titre fort en dollar-volume par date. Le premier run s’est arrêté
proprement avant tout appel : aucun Theta Terminal n’écoute sur le port 25503 et
`THETADATA_API_KEY` est absente. Ce résultat ne rejette pas la source. Après
démarrage du terminal, le même smoke doit vérifier contrats expirés, paire ATM
35–55 DTE et NBBO entrée/H3/H5/H10/H20. Artefact canonique du blocage :
`artifacts/research/thetadata_options/thetadata-options-smoke-20260910185522/report.json`.
Les 15 tests ciblés E8-A1/A2/A3 passent et le contrôle statique est propre.

La bibliothèque Python officielle publiée en 2026 permettrait aussi d'appeler
directement `option_list_contracts()` et `option_history_quote()` sans Theta
Terminal ni Java. Elle ne supprime toutefois pas l'obligation d'un abonnement
Options Value ou supérieur. La piste est donc abandonnée pour raison économique,
sans rejet scientifique de la donnée. Le connecteur research-only reste inactif,
aucun paquet ThetaData n'a été installé et E8-A4 n'est pas ouvert. Voir
[connecteur et procédure E8-A3](thetadata_options_smoke.md).

## E11 — Oracle H20 × Global Ranking H20 — `FAIT_NO_GO`

Le nouveau Global Ranking H20 strictement OOF contient 4,23 M de rangs sur
2 696 symboles et 13 folds. Son IC global CatBoost vaut `+0,0237`, mais aucun
candidat du championnat n''est éligible à cause de l''instabilité temporelle.
Le croisement propre avec l''Oracle P0f couvre 543 153 événements, 1 625 dates
et 1 461 symboles, soit 93,21 % des événements TOP20.

Dans le pool Oracle, l''IC tombe à `+0,0101`. Le haut du ranking pris en LONG
ajoute seulement `+11,8 bp` contre l''Oracle entier, IC95
`[-24,3 ; +45,8] bp`. Le bas reste haussier en valeur absolue et donne
`−1,329 %` net lorsqu''il est pris en SHORT. Le portefeuille LONG/SHORT vaut
`+8,4 bp`, IC95 `[-20,9 ; +36,6] bp`. Les trois verdicts sont `NO_GO` : le
ranking trie faiblement les rendements relatifs, mais ne distingue pas D1 de
D10. Aucun changement du serving, du backtest ou du live. Artefact canonique :
`artifacts/research/oracle_global_rank_cross/oracle-global-rank-cross-20260911141556`.
Voir [E11 — croisement Oracle H20 × Global Ranking H20](oracle_global_ranking_cross_e11.md).

## E12 — Pont de monétisation Oracle H20 — `FAIT_NO_GO_OR_BLOCKED`

E12 relie l'étude d'événements Oracle au contrat exécutable : open J+1,
sortie H20, déduplication, huit positions, comparaison priorité Oracle /
liquidité / 200 tirages aléatoires, filtre tradable PIT et lifecycle PROD. Sur
582 700 événements OOF, le rendement net fixe moyen reste positif à `+1,103 %`.
Après capacité, la priorité Oracle vaut `+2,540 %` et bat le 95e percentile de
tous les tirages aléatoires, mais son IC95 recouvre zéro.

Le replay PROD dynamique exécute 2 013 trades sur 1 160 dates et ne conserve que
`+0,276 %` moyen, IC95 journalier `[-0,290 ; +0,900] %`. Le lifecycle enlève
`2,119 points` aux mêmes événements H20, avec un IC95 du delta entièrement
négatif. Les 686 trailing stops perdent `-10,93 %` en moyenne ; 707 candidats
sont rejetés par le gap 3 %. Enfin, les snapshots tradables stricts ne couvrent
que 60/1 764 dates. La sensibilité `degraded` devient négative (`-0,791 %`),
mais ne constitue pas une preuve PIT canonique. Aucune promotion n'est
autorisée. Artefact canonique :
`artifacts/research/oracle_monetization_bridge/oracle-monetization-bridge-20260911154131`.
Voir [E12 — pont de monétisation Oracle H20](oracle_monetization_bridge_e12.md).

## E13 — Veto pré-entrée Oracle — `FAIT_NO_GO_OR_BLOCKED`

E13 entraîne un CatBoost mutualisé à prédire le futur motif `trailing_stop`
avec uniquement des variables disponibles au close J ou à l'open J+1. Les 13
folds sont strictement expanding et purgés : toute sortie d'un exemple train
précède le début du fold test. Sur 32 314 événements OOF, l'AUC vaut `0,6259` et
le taux de trailing progresse de 21,84 % dans le décile faible risque à 58,14 %
dans le décile fort risque.

Cette discrimination ne se transforme pas en avantage portefeuille. Le veto
primaire 20 %, dont le seuil est appris uniquement sur chaque train, donne
`+0,357 %` moyen contre `+0,328 %` pour la baseline, mais son delta journalier
est `-0,052 %`, IC95 `[-0,185 ; +0,087] %`. Le trailing sélectionné ne baisse
que de 33,35 % à 32,82 %, le Q05 se dégrade et la stabilité semestrielle échoue.
L'ATR% porte 26,48 % de l'importance : le modèle apprend surtout la mécanique
du stop proportionnel à l'ATR, pas une perte évitable. Les snapshots tradables
stricts ne couvrent que 53 dates. Aucun seuil n'est promu. Artefact canonique :
`artifacts/research/oracle_pre_entry_veto/oracle-pre-entry-veto-20260911155716`.
Voir [E13 — veto pré-entrée après Oracle](oracle_pre_entry_veto_e13.md).

## E14 — Cible économique pré-entrée — `FAIT_NO_GO_OR_BLOCKED`

E14 remplace le motif mécanique de sortie d'E13 par deux cibles OOF : rendement
net PROD winsorisé sur train et probabilité de perte nette. Sur 32 314
événements, l'IC utilité global vaut `+0,0364` et le score de non-perte
`+0,0592`. Le décile d'utilité supérieur rapporte `+1,162 %` avec 30,60 % de
pertes, contre `+0,433 %` et 49,20 % pour le décile inférieur, mais la relation
n'est pas monotone et l'IC quotidien moyen n'est que `+0,0047`.

Le veto primaire 20 % échoue : `+0,149 %` par date contre `+0,360 %` pour la
baseline, delta `-0,188 %`, IC95 `[-0,545 ; +0,132] %`, Q05 dégradé et seulement
6/14 semestres améliorés. L'hybride diagnostique Oracle/utilité 50/50 atteint
`+0,460 %` par date et améliore le Q05, mais son delta de `+0,063 %` est non
significatif et positif sur seulement 7/14 semestres. Aucun seuil ni poids n'est
promu. Les snapshots tradables stricts restent limités à 53 dates. Artefact :
`artifacts/research/oracle_pre_entry_utility/oracle-pre-entry-utility-20260911162146`.
Voir [E14 — cible économique pré-entrée](oracle_pre_entry_utility_e14.md).

## E15 — Audit structurel du lifecycle — `FAIT_NO_GO_OR_BLOCKED`

E15 croise quatre règles figées de trailing (PROD, activation après +0,5R,
après +1R, aucun trailing) avec TP PROD ou aucun TP. Le candidat primaire +0,5R
avec TP donne `+0,0419 %` par date sur événements appariés, IC95 recouvrant zéro,
puis `-0,0830 %` après capacité. Il dégrade Q05/Q01 et la confirmation depuis
2023 vaut `-0,2327 %`. Retarder le trailing transforme principalement les 686
trailing stops PROD en 457–498 stops initiaux plus profonds.

Le diagnostic sans TP révèle une convexité importante sur l'univers large :
`prod_no_tp` atteint `+1,810 %` moyen et un delta portefeuille de `+0,711 %`,
IC95 `[+0,078 ; +1,277] %`. Mais le delta passe de `+1,380 %` avant 2023 à
`-0,489 %` depuis 2023 ; sur les snapshots tradables dégradés, ce contrat tombe
à `-0,360 %`. Les 20 meilleurs trades portent 69 % du gain et la couche PIT
`full` ne couvre que 60 dates. Aucun contrat n'est promu et le lifecycle PROD
reste inchangé. Artefact canonique :
`artifacts/research/oracle_lifecycle_structural_audit/oracle-lifecycle-audit-20260911164445`.
Voir [E15 — audit structurel du lifecycle](oracle_lifecycle_structural_audit_e15.md).

## E16 — Reconstruction PIT de l’univers tradable — `FAIT_NO_GO_OR_BLOCKED`

E16 explique la couverture trompeuse d’E12/E15 : 1 750 dates ont un ancien run
`full`, mais 60 seulement restent canoniques après des publications `degraded`.
Ces anciens `full` ne couvrent ni `history_days`, ni `bars_available`, ni
`close_price`, ni `adv_usd`, et seulement 17,81 % des spreads : ils ne sont pas
requalifiés. La reconstruction bar-PIT couvre 1 764/1 764 séances et
582 698/582 700 événements. Le H20 fixe sous capacité vaut `+2,808 %`, mais le
lifecycle PROD seulement `+0,544 %`, IC95 recouvrant zéro.

`prod_no_tp` est globalement positif avec un IC95 de delta portefeuille > 0,
mais échoue depuis 2023 (`−0,2277 %`) et dégrade Q05 (`−15,44 %` à `−16,91 %`)
ainsi que Q01 (`−22,18 %` à `−22,65 %`). Le trailing après `+0,5R` reste
négatif après capacité et depuis 2023. Aucun contrat n’est promu. Artefact :
`artifacts/research/oracle_tradable_pit_reconstruction/oracle-tradable-pit-reconstruction-20260911192318`.
Voir [E16 — reconstruction PIT et réplication E12/E15](oracle_tradable_pit_reconstruction_e16.md).

## E17 — Bibliothèque d’alphas directionnels price-only H60/H120 — `FAIT_NO_GO`

E17 sort entièrement du pipeline Oracle et évalue six signaux price-only plus
un composite figé sur 1 798 actions, du 2018-07-01 au 2025-12-31. Le contrat est
PIT au close J, entrée open J+1, sortie open J+H+1, filtre de liquidité à J,
top/bottom 20 %, portefeuille 50/50 dollar-neutral, rebalance 20 séances et
6 bps aller-retour par jambe. Le rapport confirme `oracle_used=false`.

Le composite primaire H60 possède un IC positif (`+0,0138`, IC95 entièrement
positif), mais le rendement long/short de `+0,414 %` n’est pas significatif
(IC95 `[-0,430 ; +1,102] %`), seuls 46,67 % des semestres sont positifs et la
jambe SHORT perd `−2,288 %`. Verdict : `NO_GO` pour une stratégie directionnelle
symétrique.

Le momentum résiduel 120–10 à H120 est un `DISCOVERY_CANDIDATE` : IC `+0,0474`,
long/short `+1,664 %`, IC95 `[+0,552 ; +2,527] %`, 80 % de semestres positifs.
Mais la jambe SHORT reste perdante (`−4,368 %`) et le candidat a été identifié
après lecture des diagnostics. Il suggère un alpha de classement relatif ou
long-only à confirmer sur données nouvelles, pas une solution D1/D10. Les
métadonnées actuelles non historisées ajoutent un risque de survivorship bias.
Aucune promotion n’est autorisée. Artefact :
`artifacts/research/directional_alpha_book/directional-alpha-book-20260911194051`.
Voir [E17 — bibliothèque d’alphas price-only](directional_alpha_book_e17.md).

## E17-B — Confirmation prospective momentum résiduel H120 — `BLOCKED_DATA_UNAVAILABLE`

E17-B fige avant nouvelles observations le seul candidat exploratoire d’E17 :
momentum résiduel 120–10, H120, long-only TOP20, entrée open J+1, sortie open
J+121, rebalance 20 séances et 6 bps de coûts. La première date admissible est
le 14 septembre 2026 ; 2018–2025 est définitivement exclu de la confirmation.
Le contrat JSON est protégé par une empreinte canonique SHA-256.

Un verdict exige au moins 24 cohortes matures, quatre semestres d’entrée et 50
titres sélectionnés en moyenne. Il faut ensuite battre en moyenne et avec un
IC95 positif l’univers éligible et SPY, rester positif en absolu, être positif
sur au moins 60 % des semestres et respecter le gate de concentration. Les
seuls verdicts possibles sont `PENDING_DATA`, `NO_GO` et
`GO_RESEARCH_SHADOW_ONLY`. Le rapport initial est logiquement `PENDING_DATA`.
La base disponible s’arrêtant au 30 juin 2026, aucune observation postérieure
au début prospectif du 14 septembre 2026 n’existe. L’expérience est bloquée
jusqu’à reprise de l’alimentation des barres. Aucune promotion production n’est
autorisée.

Voir [E17-B — confirmation prospective](directional_alpha_book_confirmation_e17b.md).

## E17-C — Robustesse historique momentum résiduel H120 — `FAIT_NOT_ROBUST`

E17-C applique des contrôles verrouillés au candidat E17 sans revendiquer un
nouvel OOS. Sur 95 cohortes, le LONG net vaut `+7,696 %` et l’excès contre
l’univers `+2,294 %`, avec IC95 `[+0,959 ; +3,463] %`. Les cinq sous-univers
hash, les quatre calendriers et 14/21 secteurs sont positifs ; les 20 principaux
symboles ne portent que 13,36 % des contributions positives.

Le verdict reste `NOT_ROBUST` : l’excès contre SPY de `+1,194 %` a un IC95
`[-1,279 ; +4,093] %`, et le bloc 2021–2022 perd `−0,770 %` contre l’univers.
Le signal est donc un classement relatif diversifié mais dépendant du temps,
pas un alpha autonome universel ni une solution D1/D10. Aucun serving n’est
modifié. Artefact :
`artifacts/research/directional_alpha_book_robustness/e17c-robustness-20260911201018`.
Voir [E17-C — robustesse historique verrouillée](directional_alpha_book_robustness_e17c.md).

## E18-A — Attribution bêta, secteurs et régimes — `FAIT_MARKET_OR_SECTOR_EXPOSURE`

E18-A conserve exactement le momentum résiduel H120 et les 95 cohortes E17,
puis attribue la performance avec des informations PIT à J. Le portefeuille a
un bêta moyen de `1,021`. Sur `+7,696 %` nets par cohorte H120, la contribution
estimée du marché vaut environ `+6,990 %`. Le rendement beta-hedged tombe à
`+0,645 %`, IC95 `[-1,955 ; +3,263] %`.

La sélection n’est pas un simple pari sectoriel : l’excès sector-neutral contre
l’univers reste `+1,402 %`, IC95 `[+0,429 ; +2,239] %`. Mais la combinaison
sector-neutral + beta-hedged vaut `−0,238 %`, IC95 `[-2,360 ; +2,168] %`.
2021–2022 reste négatif sous toutes les décompositions et 2023–2025 devient
`−1,068 %` après neutralisation combinée. Aucun des quatre régimes SPY figés ne
présente à la fois IC95 positif et réplication temporelle. Verdict :
`MARKET_OR_SECTOR_EXPOSURE`, principalement marché. Aucun filtre de régime ni
serving n’est autorisé. Artefact :
`artifacts/research/directional_alpha_attribution/e18a-attribution-20260911201902`.
Voir [E18-A — attribution de l’alpha H120](directional_alpha_attribution_e18a.md).

## E19-A — Audit de disponibilité PIT des fondamentaux — `FAIT_PARTIAL_CONTRACT_BLOCKED`

E19-A audite 1 798 actions sur 2018–2025 et reconstruit une disponibilité SEC
conservatrice à la séance suivant le dépôt. Les 45 132 lignes SEC couvrent
1 621 symboles (`90,16 %`). Sur 2 369 379 lignes tradables, 89,57 % possèdent
au moins une comptabilité fraîche de moins de 180 jours ; l’âge médian est 50
jours. ROA, ROE, marges, croissance et revenue ont une couverture suffisante.
Les estimations forward, PEG et forward PE sont totalement absentes.

Le training reste interdit car le loader expose cinq défauts : utilisation le
jour même du filing, absence de période fiscale/form/accession, aucune priorité
multi-fournisseur, pas de prédécesseur antérieur au début et remplacement des
NaN par des constantes. Des incohérences sémantiques touchent aussi
debt/equity, EBITDA, dividend yield et estimate revision. Verdict :
`PARTIAL_CONTRACT_BLOCKED`, pas un manque de volume. Artefact :
`artifacts/research/fundamental_pit_availability/e19a-fundamental-pit-audit-20260911203804`.
Voir [E19-A — disponibilité PIT des fondamentaux](fundamental_pit_availability_e19a.md).

## E19-A2 — Correction du contrat PIT fondamental — `COMPLETE_DATA_READY`

Le loader applique désormais une date effective conservatrice : dépôt SEC à
J+1 et snapshots non-SEC au plus tôt le lendemain de leur collecte. Les
collisions utilisent une priorité déterministe, le dernier dépôt antérieur au
début de fenêtre est conservé et les absences sont encodées par des masques au
lieu de constantes sémantiques. La migration 0074 ajoute date de disponibilité,
période fiscale, formulaire, accession et dividende par action. Le mapper SEC
utilise désormais la dette financière, ne confond plus operating income et
EBITDA et sépare dividend/share du yield.

Le rafraîchissement SEC 2016–2025 a ensuite traité 1 798 symboles et persisté
59 358 lignes. Le nouvel audit canonique couvre 1 622 symboles SEC (90,21 % de
l’univers), 89,57 % des lignes quotidiennes avec une comptabilité fraîche de
moins de 180 jours et 99,28 % de lineage complet. Tous les gates passent ; le
verdict est `DATA_READY` et E19-B est désormais autorisée. Artefact :
`artifacts/research/fundamental_pit_availability/e19a-fundamental-pit-audit-20260912085103`.
Voir
[E19-A2 — contrat PIT fondamental](fundamental_pit_contract_e19a2.md).

## E19-B — Bibliothèque d’alphas fondamentaux PIT — `FAIT_VALUE_CANDIDATE_ONLY`

E19-B a été pré-enregistrée avant lecture des résultats puis exécutée sur
1 798 actions, 2018–2025, avec disponibilité SEC J+1, fraîcheur maximale de
180 jours, cinq folds OOF, 63 cohortes et neutralisation quotidienne secteur +
taille. Le composite qualité/valeur/croissance/levier/amélioration possède un
IC positif, mais aucun spread exploitable : à H60, IC `+0,46 %`, LONG
`+3,25 %`, SHORT `-3,32 %` et LONG/SHORT `-0,03 %`; depuis 2023 le spread vaut
`-0,28 %`. Son `GO_LONG` mécanique est expliqué par le rendement absolu : la
jambe LONG fait `-0,09 %` contre SPY à H60. Verdict scientifique composite :
`NO_GO`; aucun serving modifié.

La famille valeur, testée dès le protocole initial, ressort seule : à H60,
IC `+4,47 %` [borne 95 % `+3,31 %`] et spread net `+1,00 %` [borne
`+0,06 %`], avec 80 % des folds et semestres positifs. À H120, IC `+6,58 %`
et spread `+2,18 %` [borne `+0,33 %`], 100 % des folds positifs. Elle reste
positive depuis 2023. C’est un candidat de recherche relatif, pas encore une
stratégie short absolue. Prochaine action permise : confirmation E19-C valeur
seule, verrouillée et sans retuning. Artefact :
`artifacts/research/fundamental_alpha_book/fundamental-alpha-book-20260912112042`.
Voir [E19-B — bibliothèque fondamentale PIT](fundamental_alpha_book_e19b.md).

## E19-C — Confirmation verrouillée du facteur valeur — `FAIT_NO_GO`

E19-C a figé sans retuning le score valeur E19-B et l’a évalué sur deux blocs
qui n’avaient pas contribué aux métriques OOF précédentes : 2018-07-02 à
2020-07-01 et 2025-07-10 à 2025-12-31. Sur 33 cohortes H60, l’IC vaut
`-3,61 %` [IC95 `-5,15 ; -2,01 %`] et le spread net `-0,99 %`. À H120,
l’IC vaut `-5,23 %` et le spread `-1,59 %`. Le LONG sous-performe SPY de
`-2,16 %` à H60 et `-2,70 %` à H120.

Le holdout ancien est fortement négatif (`-1,63 %` H60 ; `-2,71 %` H120),
alors que 2025H2 est positif (`+1,35 %` ; `+3,25 %`). Les cinq sous-univers
hash sont négatifs aux deux horizons. Verdict `NO_GO` : le facteur est dépendant
de période et ne doit être ni promu, ni inversé, ni filtré a posteriori par un
régime choisi sur ces résultats. Aucun serving n’a changé. Artefact :
`artifacts/research/fundamental_value_confirmation/fundamental-value-confirmation-20260912114827`.
Voir [E19-C — confirmation valeur](fundamental_value_confirmation_e19c.md).

## E20-A — Audit PIT Opening Window après Oracle — `BLOCKED_NO_OPENING_WINDOW_DATA`

E20-A audite la matière nécessaire à une confirmation directionnelle au
prémarché et dans les 15/30/60 premières minutes de J+1. La population de
référence P0f compte 582 306 événements TOP20 OOF, 1 763 dates et 1 472
symboles entre juillet 2018 et juillet 2025. La table
`stock_opening_window_bars` existe mais contient zéro ligne : aucun événement,
aucune date et aucun symbole Oracle ne possèdent une ouverture appariable.

Le seul run de collecte a été correctement ignoré un dimanche fermé. E20-A ne
rejette donc pas le signal : elle bloque E20-B/C faute de données. Les règles
simples exigent au moins 126 dates et 5 000 événements ; un modèle exige 378
dates, 20 000 événements et quatre semestres. Une collecte future doit être
jointe à de nouveaux scores Oracle shadow ; elle ne chevauchera pas
automatiquement l’ancien OOF arrêté en juillet 2025. Aucun modèle, règle ou
serving n’a changé. Artefact canonique :
`artifacts/research/oracle_opening_window_availability/e20a-opening-availability-20260913211726`.
Voir [E20-A — disponibilité Opening Window](oracle_opening_window_availability_e20a.md).

## E20-B — Confirmation Opening Window price-only — `GO_RESEARCH_VOLUME_ABLATION`

Politique primaire figée : variation à 30 minutes, abstention sous ±0,50 %, OHLC uniquement. Sur 1 763 séances : 559 513 événements observés, couverture 96,09 %, précision globale 53,96 %, précision D1/D10 56,91 %, rendement cible signé quotidien +1,414 % avec IC95 [+1,226 % ; +1,619 %], 65,63 % de folds et 100 % de semestres positifs. Tous les gates passent. Ce n'est pas encore un PnL d'entrée à 10:00. E20-C volume incrémental est autorisée. Artefact : `artifacts/research/oracle_opening_price_confirmation/e20b-opening-price-only-20260914051444`. Voir [E20-B](oracle_opening_price_confirmation_e20b.md).
## POC Alpaca options trades versus barres — `GO_RESEARCH_ONLY`

Sur la séance du 11 septembre 2026, 10 contrats CALL/PUT ATM proches de DTE 10 sur AAPL, MSFT, NVDA, TSLA et AMD ont été comparés entre l'endpoint transactions et les barres une minute Alpaca. Les 10 volumes et compteurs de transactions concordent exactement ; ratios médians 1,0 et erreur relative médiane du VWAP recomposé 2,64 × 10⁻⁹.

Le POC autorise des features ML prospectives fondées sur transactions/volume Alpaca, mais ne prouve pas l'exhaustivité OPRA puisqu'il compare deux endpoints du même fournisseur. Provenance `UNVERIFIED_OPRA`, serving interdit et confirmation multi-jours requise avant activation d'un batch transactions complet. Artefact : `artifacts/research/options_delayed_trade_poc/poc-20260912224359/report.json`. Voir [Options retardées Alpaca et ajustements OCC](options_delayed_alpaca_occ.md).


## NYSE Auction History POC — `SMOKE_OK_RESEARCH_ONLY`

Le batch officiel `auction_imbalance_sync` demeure désactivé : Nasdaq NOII, NYSE live et NYSE TAQ historique complet sont commerciaux. Une route JSON non documentée utilisée par l'interface Web NYSE a été confirmée sur IBM le 11 septembre 2026 : six agrégats minute 09:25–09:30 avec imbalance, paired quantity et book clearing price.

Le mode univers a audité 1 798 symboles : 1 015 étaient présents dans les 2 273 symboles de l'interface NYSE. La collecte d'une séance a été limitée par le serveur après 51 réponses. Le POC sauvegarde désormais les résultats partiels et sait les reprendre sans doublon, mais la collecte quotidienne complète gratuite est jugée non fiable. Les données restent post-auction ; aucun serving, table ou batch planifié. Voir [POC NYSE Auction History](nyse_auction_history_poc.md).


## Procédure de mise à jour du registre

Après chaque expérience, ajouter ou mettre à jour une ligne avec :

```text
ID / nom
hypothèse falsifiable
population exacte
target et horizon
protocole OOF/PIT
artefact canonique
métriques principales
gates passés/échoués
verdict séparé LONG, SHORT et AMPLITUDE si applicable
lien vers le document détaillé
prochaine action autorisée
```

Ne jamais remplacer un `NO_GO` par une nouvelle interprétation sans nouvelle
information, nouveau contrat pré-enregistré et nouvelle validation. Conserver
les résultats négatifs : ils empêchent de répéter les mêmes recherches sous un
autre nom.

### E20-C — Ablation incrémentale du volume d'ouverture — NO-GO

Comparaison OOF appariée sur 354 967 événements, neuf folds temporels avec
embargo H20 : LightGBM prix seul contre le même modèle augmenté du volume SIP,
du nombre de transactions, de la taille moyenne et du VWAP aux checkpoints
5/15/30 minutes. Le volume augmente légèrement l'accuracy (+0,41 point) et
l'accuracy D1/D10 (+0,65 point), mais dégrade l'AUC (-0,0021), le rendement
cible signé (-0,047 point) et le rendement des décisions de confiance >= 0,55
(-0,123 point). L'AUC ne progresse que dans 4/9 folds et 3/10 semestres. Les
gates de stabilité et d'utilité économique échouent : ne pas intégrer ces
features et ne pas lancer de confirmation IEX. Artefact :
`artifacts/research/oracle_opening_volume_ablation/e20c-opening-volume-ablation-20260914170421`.
Voir [E20-C](oracle_opening_volume_ablation_e20c.md).

### E20-D — Replay économique price-only à 10:00 — NO-GO symétrique

Le replay de 2 259 trades après capacité rejette la politique LONG/SHORT :
le lifecycle donne -0,120 % par trade, IC95 journalier recouvrant zéro, et
7/15 semestres positifs. L'attribution montre +1,697 % en entrée contrefactuelle
à l'open mais -0,689 % en maintien H20 depuis l'entrée réellement possible à
10:00. Le retard coûte -2,386 points, avec IC95 entièrement négatif. Le SHORT
est structurellement mauvais (-4,015 % H20 depuis 10:00). Le LONG conserve
+2,822 % H20 et 10/15 semestres positifs, mais son IC95 recouvre zéro ; cette
découpe est post-hoc et exige une confirmation indépendante pré-enregistrée.
Artefact : `artifacts/research/oracle_opening_price_economic_replay/e20d-opening-price-economic-20260914175418`.
Voir [E20-D](oracle_opening_price_economic_replay_e20d.md).

### Meta Oracle A/B — veto des faux extremes : NO_GO F1

A : les scores Oracle seuls n'ajoutent rien au tri Oracle ; placebo et hasard
restent inferieurs. B : les 168 features d'origine ne donnent aucun gain
incremental a quota identique. Precision quotidienne Oracle keep80 47,01 %,
F1 Logistic 46,95 %, F1 CatBoost 46,97 %. Delta CatBoost -0,0398 point,
IC95 [-0,1675 ; +0,0955] ; seulement 4/9 folds et 1/6 annees positifs.
Le controle inverse universe-wide est significativement inferieur a Oracle.
Le holdout n'est pas charge et aucune promotion n'est autorisee. F2/F3 et
les variantes avancees ne sont pas testees ; ce NO_GO porte sur F1.
L'anomalie de reporting des bandes Oracle est corrigee : diagnostics A/B
recalcules en quatre bandes fixes 80-85/85-90/90-95/95-100 %, sans entrainement
ni changement des candidats, selections, rapports primaires ou verdicts.
Onze tests cibles passent ; les AUC par bande restent descriptives.

### Audit de complementarite directionnelle — HISTORICAL_DIAGNOSTIC_ONLY

Sur le nouvel Oracle `323684`, seules deux familles presentes sont alignables
sans selection future : dual-threshold et ranker conditionnel H3/H10/H20.
402 017 evenements et 1 134 dates par horizon ; anciens sept experts absents,
D1/D10 tail-only et observations d'ouverture exclus du panel principal.
Les correlations de scores sont faibles (0,10 a 0,22) mais aucun des six IC
residuels n'a un IC95 strictement positif avec blocs de 21 dates. H3 ranker
+0,0160, IC95 [-0,0008 ; +0,0295] ; H20 pratiquement nul. Ni ensemble supervise,
ni PnL, ni promotion. Le run v1 est supplante par v2, qui tient compte du H20
de selection Oracle et compare les scores sur les memes dates. Neuf tests passent.
Artefact : `artifacts/research/directional_complementarity/audit-20260914-v2`.
Voir [audit de complementarite, inventaire et limites](directional_complementarity_audit.md).

### E21 — Révisions chiffrées de guidance PIT — CLOSED / SUSPENDED_DATA_NOT_READY

**Décision finale du 15 septembre 2026 : piste fermée et suspendue.** Les
expériences E21-A à E21-B8 ont établi que l'information existe dans les
documents SEC, mais que la chaîne gratuite actuelle ne fournit pas une
couverture documentaire et sémantique suffisamment stable pour produire des
labels ML. Ce statut n'est pas un rejet de l'hypothèse économique : aucun test
directionnel propre n'a pu être autorisé.

Conséquences : aucun E21-B9 planifié, aucun entraînement, aucun branchement au
Meta Oracle, aucun backtest et aucun usage live. Le code de recherche,
les annotations et les artefacts sont conservés uniquement pour traçabilité.

Réouverture autorisée seulement si au moins une condition change
matériellement :

- source structurée de guidance historique réellement PIT et suffisamment
  couverte ;
- collecteur SEC démontré exhaustif par dépôt et annexe ;
- extracteur validé sur un nouveau corpus avec zéro faux intervalle, précision
  classée >=95 %, couverture NEW >=80 % et rappel de détection mesuré ;
- annotation humaine indépendante de la référence.

Les sections ci-dessous constituent l'historique de la piste fermée.

### E21-A — Revisions chiffrees de guidance PIT — BLOCKED_DATA_NOT_READY

Audit en lecture seule sur l'univers de 1 798 titres : 2 050 depots locaux du
3 au 11 septembre 2026, 203 lies a l'univers, 1 311 annexes referencees mais
zero contenu d'annexe telecharge. Le collecteur reconstruit mal les href et
perd le repertoire d'accession SEC, expliquant les 404. Correctif a faire,
non applique dans cet audit. Sur 100 documents bornes, 23 contiennent 69
passages candidats ; revue qualitative : vraies perspectives, realises et
boilerplate melanges. Aucune paire ancienne/nouvelle guidance confirmee.
Les depots sont posterieurs aux cours disponibles : pas de test directionnel
possible avec cet echantillon. Hypothese non rejetee ; pas d'entrainement,
de backtest ou de modification des batchs. Quatre tests cibles passent.
Artefact : `artifacts/research/guidance_pit_availability/e21a-20260914-v1`.
Voir [E21-A : contrat, exemples, blocages et prochaines etapes](guidance_pit_availability_e21a.md).

Suite E21 : URL SEC corrigées et smoke historique janvier–juin 2025 terminé.
14 annexes distinctes / six émetteurs ; neuf comparaisons numériques revues
sur cinq paires de publications. Les 18 fourchettes correspondent aux textes
locaux. ABM exclu pour changement de définition non-GAAP. 60 tests ciblés
passent. Statut : SMOKE_MANUEL_OK, toujours DATA_NOT_READY pour une expérience
directionnelle (disponibilité PIT et extraction sémantique non validées).
Voir [résultats détaillés et exclusions](guidance_historical_smoke_e21.md).

### E21-B — Extraction structurée — CLOSED / SUSPENDED_DATA_NOT_READY

Socle de recherche implémenté : suggestions sémantiques, champs validés
séparés, contrôle des hashes, revue avec sources immuables, comparabilité
fail-closed et prédécesseur observé. Smoke : 14 documents, 85 candidats,
zéro erreur, zéro paire automatiquement approuvée. Disponibilité historique,
corpus multi-années exhaustif et validation indépendante restent à acquérir.
Pas d'entraînement ni de modification des batchs quotidiens.
Voir [contrat E21-B et procédure de revue](guidance_structured_e21b.md).

Suite : archives submissions SEC et progression ajoutées ; 80 tests ciblés
passent. Collecte bornée ABM/TTC 2022-10 à 2024-12 lancée dans
`artifacts/research/guidance_historical_backfill/e21b-historical-2023-2024-v1`.
Résultat non encore analysé au lancement ; dates nouvelles mais émetteurs
connus, pas une confirmation indépendante par émetteur.

Résultat analysé : 19 dépôts/19 annexes, zéro erreur, zéro troncature ; pages
anciennes non nécessaires dans cette fenêtre. Extraction : 65 candidats,
18 avec suggestion de mesure unique. Revue nominale : 16 fourchettes annuelles
d'EPS ajusté retrouvées 16/16, sans revendication de rappel global ou de signal
boursier. Douze comparaisons nominales : trois hausses, quatre baisses de milieu,
cinq inchangées. Statut toujours DATA_NOT_READY : sémantique et preuve PIT
non approuvées. Référence dans `guidance_structured/e21b-2023-2024-v1/manual_reference.json`.

E21-B2 : rôles NEW_FORECAST/PRIOR_FORECAST/REALIZED_RESULT/AMBIGUOUS
implémentés avec abstention. Validation figée sur nouveaux émetteurs A/ADBE
2023 : huit annexes, zéro erreur, 71 candidats. Revue assistant : 66 prévisions
actuelles et cinq faux intervalles. 25/66 prévisions classées (37,9%),
46/71 abstentions. Classes prior/réalisé absentes de la référence, donc non
validées empiriquement. Couverture tableaux insuffisante ; DATA_NOT_READY.
89 tests ciblés passent. Aucun entraînement ni backtest.
Voir [protocole et résultats E21-B2](guidance_role_validation_e21b.md).

E21-B3 : lecteur de tableaux HTML implémenté avec provenance cellule/ligne,
en-têtes de période et colonnes ancien/actuel. Sur le corpus de développement
A/ADBE : couverture des prévisions détectées de 25/66 à 63/66 (95,5 %), trois
prévisions et cinq faux intervalles en abstention. Ce corpus ayant servi au
développement, ce n'est pas une validation indépendante. Aucun rendement,
entraînement, backtest ou batch quotidien modifié. Voir
[lecteur et limites E21-B3](guidance_table_extraction_e21b.md).

E21-B4 — validation indépendante CRM/BBY/FDX 2024 : 14 annexes, 12
publications productrices, 99 candidats, zéro erreur de collecte. Référence :
76 NEW, neuf PRIOR, 14 faux intervalles, zéro vrai réalisé. Règles figées :
précision classée 94,1 %, couverture NEW 14,5 %, PRIOR 55,6 % avec support
insuffisant, un faux intervalle accepté à cause d'une note inline XBRL.
Échec des trois gates pré-enregistrés ; aucun ajustement post-résultat.
Conclusion DATA_NOT_READY, pas d'entraînement/backtest. Voir
[protocole, matrice et diagnostic E21-B4](guidance_table_validation_protocol_e21b4.md).

E21-B5 — notes inline rejetées et headings Guidance/Forecast/Targets
généralisés. Confirmation gelée ABBV/ANF/CPB 2024 : 23 candidats, 15 NEW,
sept PRIOR, un réalisé. NEW reconnu 15/15 mais PRIOR 0/7, précision classée
68,2 %, gate échoué. Le réalisé unique reste en abstention. Cinq annexes ANF
manquées car leurs noms `pressrelease` ne contiennent pas EX99 : couverture
des dépôts complète mais couverture des annexes incomplète. Verdict FAIL,
DATA_NOT_READY ; aucun entraînement/backtest. Voir
[résultats E21-B5](guidance_table_validation_protocol_e21b4.md).

E21-B6/V3 — OLD→NEW, td/colspan et pressrelease implémentés. Confirmation
BWA/CCK/BJ 2024 : 52 candidats ; référence 34 NEW, huit PRIOR, dix faux
intervalles. NEW 33/34, PRIOR 7/8, mais sept paires de résultats multi-périodes
classées à tort REALIZED. Précision 85,1 %, gate zéro faux intervalle échoué.
REALIZED véritable absent et non validé. Verdict FAIL/DATA_NOT_READY ; aucun
entraînement/backtest. Voir [rapport E21-B6](guidance_table_validation_protocol_e21b4.md).

E21-B7/V4 — grammaire stricte des intervalles réalisés et rejet des paires
multi-périodes. Confirmation TDG/PH/KFY 2024 : 73 candidats, 58 NEW et 15
PRIOR. Les 51 décisions sont exactes (100 %) et PRIOR atteint 15/15, mais NEW
seulement 36/58 (62,1 %). Quatre vraies fourchettes KFY utilisant 'in the
range of X and Y' sont aussi manquées : rappel détecteur audité 73/77 (94,8 %),
rappel NEW bout en bout 36/62 (58,1 %). Verdict FAIL/DATA_NOT_READY, sans
entraînement/backtest. Voir [rapport E21-B7](guidance_table_validation_protocol_e21b4.md).

E21-B8/V5 — restauration de 'in the range of X and Y', flexions des verbes de
prévision et portée bornée des listes. Le smoke TDG/PH/KFY atteint 50/62 NEW
(80,6 %) et 15/15 PRIOR. La confirmation APOG/SYY/EL échoue : 44 candidats,
41 NEW et trois faux candidats correctement laissés ambigus ; précision 100 %
mais couverture NEW 17/41 (41,5 %). Le rappel de détection est non mesurable :
APOG ne couvre qu'un dépôt sur six et au moins 22 paires EL en notation
'$.xx' sont ignorées. Verdict FAIL/DATA_NOT_READY, sans entraînement/backtest.
Voir [rapport E21-B8](guidance_table_validation_protocol_e21b4.md).
Artefacts : `artifacts/research/meta_oracle/meta-oracle-a-20260914194645`
et `artifacts/research/meta_oracle/meta-oracle-b-20260914201547`.
Voir [protocole](meta_oracle.md) et [resultats et limites](meta_oracle_execution.md).

### E22 — Trajectoire pré-signal Oracle J−5 à J — NO_GO_H20

Trois variantes pré-enregistrées : O0 canonique, 35 lags ordonnés J−1 à J−5,
et 14 descripteurs compacts de la trajectoire J−5 à J. Le smoke H20 sur 50
symboles et 91 155 lignes termine sans écriture en base ni changement du
serving. Les lags bruts échouent ; la forme compacte améliore AUC (+0,0227) et
average precision (+0,0240), mais pas suffisamment la précision du TOP20
(+0,0022) et manque les gates de stabilité. Ce résultat n'est pas interprétable
scientifiquement sur 50 symboles.

Le smoke a détecté une faiblesse de protocole : les 12 premiers folds
s'arrêtaient à mi-2024. Avant le run complet, E22 a été corrigé pour conserver
les 12 folds valides les plus récents et couvrir la fin 2025. Une erreur neutre
de comptage du premier changement de signe a aussi été corrigée.

Le second smoke technique confirme les 12 folds récents du 8 juillet 2019 au
11 juillet 2025. E22 est prêt pour le run H20 complet sur 2 493 symboles ; aucun
résultat de smoke n'est utilisé pour promouvoir une variante.

Run complet terminé : 2 493 symboles, 2 557 086 prédictions OOS et 1 512 dates.
Les lags J−1 à J−5 n'ajoutent que +0,000519 d'AUC, +0,000809 d'average
precision et +0,000225 de précision TOP20 ; ils ne gagnent que 7/12 folds et
échouent quatre gates sur cinq. La forme compacte ajoute +0,000063 d'AUC,
+0,000019 d'average precision et perd 0,000027 de précision TOP20 ; 6/12 folds
gagnants. Verdict NO_GO_H20 : aucune modification de `oracle.json`, du serving,
des prédictions ou du backtest. Le signal du smoke 50 était un effet
d'échantillon.

Artefact complet :
`artifacts/research/oracle_trajectory/e22-h20-20260915190508`.

Voir [protocole, variantes, gates et smoke](oracle_trajectory_e22.md).

### E23 — D10 one-vs-rest avec trajectoires J−10 à J — NO_GO

Nouvelle formulation LONG-only dans le TOP20 Oracle OOF : D10 réel à H20 vaut
1 et tous les déciles D1 à D9 valent 0. Quatre variantes isolent l'état J, la
trajectoire price/volume, les onze scores quotidiens de sentiment J−10 à J et
leur combinaison. Les lags utilisent les séances globales exactes ; absence de
news et sentiment neutre restent distincts. Logistic et LightGBM contrôlent le
CatBoost primaire. Recherche uniquement, aucun serving ou SQL modifié.

Voir [contrat E23 et commandes](oracle_d10_trajectory_e23.md).

Smoke final : 50 symboles demandés, 33 dans le pool, 12 537 événements et deux
folds récents. Couverture news : 24,04 % à J, 67,58 % sur J−10 à J. Les quatre
variantes CatBoost terminent ; aucune métrique n'est interprétée sur ce petit
échantillon. Le chargement dense des lags a été séparé de la disponibilité des
labels futurs afin d'éviter une fuite par missingness. Dix-sept tests ciblés
passent. Artefact :
`artifacts/research/oracle_d10_trajectory/e23-smoke50-20260915-v2`.

Run complet : 582 700 événements, 1 472 symboles, neuf folds OOS de janvier
2021 à juillet 2025. Toutes les variantes et les trois modèles échouent aux
gates absolus ; toutes les trajectoires échouent aussi aux gates incrémentaux
contre l'état J. La meilleure AUC est LightGBM prix + sentiment à 0,5250, mais
son TOP10 gagne +0,727 %, sous le pool Oracle à +0,787 %. La meilleure sélection
économique est la baseline Logistic à J (+1,019 %, précision D10 25,22 %),
elle-même inférieure au classement par amplitude Oracle (+1,198 %, précision
D10 28,62 %) et instable. CatBoost sentiment est le meilleur signal
incrémental partiel (AUC +0,0098, AP +0,0117), sans amélioration économique
(+0,002 point) ni stabilité suffisante. Aucun serving ni SQL modifié. Artefact :
`artifacts/research/oracle_d10_trajectory/e23-d10-20260915203334`.

## P-MATH-0 — séparabilité non paramétrique — `NO_STABLE_SEPARATION`

Audit de l'espace d'information à J dans le pool Oracle OOF TOP20. Trois tâches
sont isolées : D1 contre D10, D10 contre D1–D9 et D1 contre D2–D10. Le
protocole combine MMD-RBF scalable, Energy Distance projetée,
Henze–Penrose/Friedman–Rafsky et classifier two-sample Logistic sur folds
chronologiques. Normalisation train-only, équilibrage et permutations
intra-date, combinaison Fisher et correction Holm empêchent les principaux
faux positifs. Aucun SQL ni serving modifié. Voir
[P-MATH-0](pmath0_nonparametric_separability.md).

Smoke technique validé sur 50 symboles demandés, 33 présents, 12 537
événements, 84 features et deux folds récents. Les trois tâches et les quatre
familles statistiques terminent ; cinq tests ciblés passent. Les métriques de
ce sous-univers alphabétique ne sont pas interprétées. Artefact :
`artifacts/research/pmath0_separability/pmath0-smoke50-20260916-v2`.

Run complet : 582 700 événements, 1 472 symboles, 84 features et neuf folds
OOS de janvier 2021 à juillet 2025. D1/D10 obtient une AUC Logistic médiane de
0,5077 et D10/reste 0,5096. D1/reste atteint 0,5380, mais seulement 5/9 folds
dépassent 0,53, contre le minimum gelé de 67 %. HP détecte une différence
multivariée stable sur les trois tâches ; MMD et Energy ne donnent pas les deux
confirmations stables exigées. Les trois verdicts restent donc
`NO_STABLE_SEPARATION`. Le faible signal asymétrique D1 ne doit pas être
promu ni servir à relâcher les gates ; P-MATH-1 devra ajouter une source
cross-asset réellement nouvelle. Aucun SQL ni serving modifié. Artefact :
`artifacts/research/pmath0_separability/pmath0-20260915232426`.

## P-MATH-1 — lead-lag cross-asset résiduel — `NO_GO_INCREMENTAL_LEAD_LAG`

P-MATH-1 teste une source d'information absente de P-MATH-0 : les mouvements
retardés des autres actions. Dans chaque fold, les rendements sont résidualisés
par SPY et le secteur avec des coefficients appris exclusivement sur le train.
Les leaders sont choisis sans labels et les arêtes J−1/J−2/J−3/J−5 doivent
conserver le même signe dans les deux moitiés chronologiques du train. Le test
compare pression seule, variables d'état seules et état augmenté de la pression.

Les gates ont été enregistrées avant le run : AUC pression médiane ≥ 0,53,
delta AUC médian ≥ +0,01, delta positif dans au moins 67 % des folds et gain de
rendement signé du top décile ≥ +0,25 %. Aucun lag 0, aucune écriture SQL et
aucun changement de serving. Voir
[P-MATH-1](pmath1_cross_asset_lead_lag.md).

Smoke technique validé sur 50 symboles demandés, 33 présents dans le pool,
12 537 événements et deux folds récents. Le graphe contient 448 arêtes
cumulées. Les cinq tests ciblés passent. Les AUC de ce petit sous-univers ne
sont pas interprétées. Artefact :
`artifacts/research/pmath1_cross_asset_lead_lag/pmath1-smoke50-20260916`.

Run complet : 582 700 événements, 1 472 symboles et neuf folds OOS. La
couverture pression atteint environ 93–94 % et chaque fold contient plus de
11 000 arêtes. Malgré cela, les AUC pression médianes valent 0,4956 pour
D1/D10, 0,4998 pour D10/reste et 0,4977 pour D1/reste. Les deltas AUC médians
sont compris entre +0,00001 et +0,00007, très loin du +0,01 requis ; les lifts
économiques médians sont également sous le gate. Le signal est nul OOS et la
piste est fermée sans tuning post-hoc. Artefact :
`artifacts/research/pmath1_cross_asset_lead_lag/pmath1-full-20260916-v2`.

## P-MATH-2 — signatures de trajectoire titre/marché/secteur — `NO_GO_INCREMENTAL_PATH_SIGNATURE`

Audit indépendant du graphe P-MATH-1. Le chemin J−19…J contient le temps, le
rendement du titre, SPY et le rendement médian du secteur. Les signatures
tensorielles exactes de profondeur 1, 2 et 3 sont testées avec une Logistic L2.
La profondeur 2 est primaire et la profondeur 3 confirmatoire. Même pool Oracle
OOF, mêmes trois tâches et mêmes folds que P-MATH-0/P-MATH-1. Aucun SQL ni
serving modifié. Voir [P-MATH-2](pmath2_low_depth_path_signatures.md).

Smoke technique validé sur 50 symboles demandés, 33 présents, 12 537
événements et deux folds. Couverture des chemins : 100 %. Les six tests ciblés
passent. Le témoin d'état chute lui-même sous 0,48 sur ce petit sous-univers ;
ses métriques ne sont donc pas utilisées pour statuer. Artefact :
`artifacts/research/pmath2_path_signatures/pmath2-smoke50-20260916`.

Run complet : 582 700 événements, 1 472 symboles, neuf folds et 100 % de
couverture des chemins. La profondeur 2 primaire obtient des AUC signature de
0,4996 (D1/D10), 0,4932 (D10/reste) et 0,5115 (D1/reste) ; ses deltas AUC sont
respectivement −0,0046, +0,00003 et +0,0016. La profondeur 3 confirmatoire ne
passe aucun gate non plus. Son meilleur signal, D1/reste, atteint AUC 0,5199 et
delta +0,0064 dans 6/9 folds, mais dégrade le rendement signé. La famille est
fermée sans recherche post-hoc de profondeur ou de fenêtre. Artefact :
`artifacts/research/pmath2_path_signatures/pmath2-full-20260916`.

## P‑MATH‑3 — quantiles conditionnels du rendement H20 — `NO_GO_DISTRIBUTION` / `NO_GO_DIRECTION`

Sept quantiles LightGBM pré-enregistrés (q05/q10/q25/q50/q75/q90/q95) sur les
événements Oracle OOF TOP20. Deux verdicts distincts : qualité de distribution
contre quantiles constants du train et séparation D1/D10 contre la Logistic
directe. Score primaire sans labels directionnels : `(q10 + q90)/2` ; q50 et
asymétrie sont secondaires. Même calendrier OOS et purge PIT que P‑MATH‑0 à 2.
Voir [protocole P‑MATH‑3](pmath3_conditional_quantiles.md). Aucun SQL ni
serving modifié.

Smoke technique : 50 symboles demandés, 33 présents, 12 537 événements et
deux folds ; les sept quantiles et les diagnostics terminent. Les résultats du
petit sous-univers ne sont pas interprétés. Artefact :
`artifacts/research/pmath3_conditional_quantiles/pmath3-smoke50-20260916`.

Run complet : 582 700 événements, 1 472 symboles, neuf folds OOS. Le pinball
moyen se dégrade de 1,67 % en médiane contre les quantiles constants du train
et n'est meilleur que dans 2/9 folds. La couverture q10/q90 est acceptable
(erreur médiane 2,40 points) mais insuffisante pour un GO distributionnel.
Le score primaire `(q10 + q90)/2` obtient AUC D1/D10 0,4793, contre 0,4890
pour la Logistic directe ; delta −0,0100 et lift du top décile quotidien
−0,527 point. Les gates directionnels échouent tous. q90/q95 ont des pinballs
individuels légèrement meilleurs dans 6/9 folds, indication exploratoire non
promue. Aucun serving ni backtest modifié. Artefact :
`artifacts/research/pmath3_conditional_quantiles/pmath3-full-20260916`.

### FR — Sprint 10-C2 : source officielle pour les clôtures litigieuses

Suivi économique au 4 octobre 2026 :
[passe publique gratuite et demande de preuves](../fr/demande_preuves_historiques_manquantes.md).
118 symboles, 21 379 fenêtres candidates, 212 intervalles CA ; quatre barres
officielles restent à corroborer, 97 couples fiscaux restent à revoir et un
refus causal sans ouverture est nécessaire pour Artois. Annonces émetteurs
partiellement corroborées, dont une erreur de paiement fournisseur pour ABC
Arbitrage. Aucun GO économique ni PnL ni serving ; aucun achat lancé.

Complément prioritaire : [Sprint 10-C3, réparation du fold7](../fr/sprint_10c3_reparation_fold7.md).
**Bilan final exécuté :** reconstruction ciblée98OHLC, aucune correction de prix,
fold7 admis126/126. Oracle OOF4/5/6/7 : NO_GO_INCREMENTAL_PILOT vsATR.
Direction sur deux folds6/7 : AUC0,5088, IC0,0272, spread brut−1,032 %,
**NO_GO_DIRECTIONAL_PILOT**. Réparation/confirmation terminée ; pas de serving,
SQL, performance2026 ni validation économique. Les statuts antérieurs de manque
de support ci-dessous sont historiques et dépassés pour le fold7 seulement.
Les 27 séances test manquantes n'ont pas de lacune ESMA dans les fenêtres
auditées. 104 couples titre/date nécessitent une corroboration de prix, dont
90 le 26 mars 2025. Collecte Euronext ciblée terminée, TLS vérifié : 90 titres
récupérés, 98 couples concordant sur les quatre OHLC EODHD et six non résolus.
Aucune admission, aucun nouvel entraînement, aucun serving modifié. Le Sprint10
reste ouvert ; reconstruire les preuves puis requalifier avant génération OOF.

Audit au 3 octobre 2026, sans entraînement ni mutation de données :
[rapport détaillé](../fr/sprint_10c2_audit_prix_independants.md).
Le fichier officiel Euronext de correction du 19 octobre 2020 est accessible
gratuitement. Sur 84 titres concernés par les lacunes du fold 3, 78 clôtures
corroborent EODHD seul, quatre les deux fournisseurs et deux aucun.
48 titres ont aussi des différences open/high/low, 83 de volume ; le XLSX ne
résout pas ces champs. **Fold toujours bloqué**, sans modification des seuils
ou sélection du modèle. Les preuves ESMA manquantes restent requises.
Rapport de référence :
`artifacts/fr/research/official_close_audit/euronext-20201019-audit-20261003-final/report.json`.
# Actualisation FR — Sprint 11-C, 4 octobre 2026

**Sprint 12-E :** [périmètre économique exploitable](../fr/sprint_12e_perimetre_exploitable.md).
Audit local exécuté sur 21 379 chemins, 16 032 contrôles partiels favorables,
zéro chemin entièrement qualifié. Fort biais de couverture entre intentions
Oracle (30,24 %) et contrôle uniforme (74,99 %). Aucun rendement consulté pour
sélectionner les preuves, aucun PnL ni nouveau fit. 31 tests ciblés passent.

**11-H :** [arbitrage préparatoire et disponibilité PIT](../fr/sprint_11h_arbitrage_et_disponibilite_pit.md).
38 preuves PDF intègres ; 33 décisions indépendantes PENDING et aucune
disponibilité historique Web qualifiée dans le dossier. Corroborations officielles
Nexans/SMCP repérées, sans promotion de label ni antidatation. Aucun fit.

**11-G :** [seconde passe documentaire, non indépendante](../fr/sprint_11g_seconde_passe_documentaire.md).
33/33 fiches relues ; contradiction Nexans et cas mixte Aramis maintenus en réserve.
Économies Maisons du Monde et TCAM Exosens distingués de la cible annuelle.
32 pages inspectées visuellement pour 27 fiches ; six fiches textuelles seulement.
Réserves de périmètre Klépierre et de sémantique SMCP/Arcure documentées.
Seconde passe technique achevée, 33 décisions indépendantes encore PENDING.
Pas de nouveau fit ni de backtest.

**Dernier état 11-F v4 :** [sources gratuites, comparabilité et seconde revue](../fr/sprint_11f_sources_gratuites_et_seconde_revue.md).
151 PDF extraits sans échec ; 23 paires proposées (13 UP/10 DOWN), 6 cas complexes
et 4 autres classifications. Seconde revue PENDING, pas d'autorisation ML.
Quatre annonces recoupent 26 observations Oracle à 1j/30j ; 4 observations train
exposées par fold externe, aucun D10 train exposé. Aucun fit guidance ; aucun
NO-GO statistique guidance. 61 tests ciblés passent. Gratuit non déclaré épuisé,
payant indispensable non démontré ; Sprint 11 reste ouvert.

**Suite11-E :** [complément gratuit guidance et seconde revue](../fr/sprint_11e_completion_gratuite_guidance.md).
126 PDF supplémentaires sans échec,143 avec11-D ;15 annonces proposées
(9 UP/6 DOWN) et deux cas réservés. Trois anciennes cibles retrouvées. Sur
9661 observations Oracle, seules deux annonces recoupent la fenêtre30j,
21 observations et zéro train exposé dans folds directionnels6/7. Aucun fit,
aucun NO-GO statistique guidance. Seconde revue autorisée encore PENDING,
support/vintage bloquants.57 tests ciblés passent. Pas de payant indispensable
démontré ; sources gratuites non déclarées épuisées, Sprint11 reste ouvert.

Suite documentaire **11-D** : [corpus guidance élargi et revue](../fr/sprint_11d_corpus_guidance_elargi.md).
105 nouveaux candidats, 17 PDF de 16 nouveaux émetteurs collectés et revus ;
quatre nouvelles annonces avec paire prospective chiffrée comparable (3 UP/1 DOWN).
Cumul avec la première revue : sept annonces (6 UP/1 DOWN), pas un dataset ML
admis. Anciennes prévisions manquantes, changements de périmètre, confirmations,
résultats passés, cible climatique et republication séparés. **Aucun modèle
AMF/DILA refait** ; pas de gain D1/D10 testé ni revendiqué. Guidance reste ouverte,
petit support, deuxième revue et disponibilité Web historique encore bloquants.

[Disponibilité, guidance et ablation AMF/DILA](../fr/sprint_11c_evenements_guidance_ablation.md) :
deux folds Oracle OOF H5, logistique fixe, délais de publication1/2 jours.
AMF AUC0,4788 ; DILA compteurs0,5143, delta+0,0036 mais spread brut négatif ;
combinaison0,4806 : NO-GO incrémental exploratoire. Pas de preuve PIT stricte
du vintage/Web, ni de backtest économique. Guidance : trois révisions
prospectives toutes UP, support insuffisant ; ce n'est pas un NO-GO statistique
de la guidance. 33 tests ciblés passent à la vérification finale cumulée,
aucun serving/SQL/2026.
## Audit US des régimes MV — 4 octobre 2026

[Résultats complets 2019–2026 T1](us_2019_2026_audit_regimes_combinaison.md) :
intersection ATR20 TOP20 × Oracle H20 TOP20, puis combinaison figée
momentum120 + volatilité60/ATR20, TOP10 du pool. Sept années et T1 2026
terminés : 27 mois négatifs sur 87 ; MV dépasse M et V en rendement moyen
sur seulement 2 années sur 7. D10 2025 32,05 % / D1 20,08 % ; T1 2026 D10
36,13 % / D1 11,19 %, rendement H20 brut +8,68 %, mais février ≈0 %.
Marché/macro/secteurs décrivent des variations, aucun veto prédictif stable
validé. VIX/VXN/VIX3M/MOVE absents au T1 2026, secteurs actuels non PIT,
bêta ancien souvent constant par défaut. Pas de nouveau fit, serving,
backtest économique ni écriture SQL. Suivi automatique clôturé à livraison.

## US — Capture des mouvements H20 ≥50 % — 6 octobre 2026

[Protocole et résultats](us_extreme50_capture.md). Audit descriptif figé,
batch `model-factory-20261003082853-e98332`, univers tradable courant,
2020–septembre 2026. Seuils absolus 50/100 %, Oracle/ATR/intersection et
10/20/50 premiers titres. Comparaison de précision et capture, hausses/baisses
séparées, fenêtres chevauchantes regroupées, contrôles des prix d'extrémité
et chemins des plus grands cas. Aucun fit, modèle, exits, batch planifié
ou SQL modifié. Run `artifacts/research/us_extreme50_capture/audit-20261006-v1`
terminé. 14 316 fenêtres ≥50 %, 2 366 groupes titre/signe après regroupement
des chevauchements ; 2020 représente 59,5 % des fenêtres. Oracle TOP20 :
précision 1,629 % / capture 67,71 % ; intersection 1,875 % / 60,55 % ;
10 premiers scores Oracle 6,557 % / 7,68 %. En 2025/2026, précision de
ces dix premiers 3,88 % / 4,52 % ; captures 10,08 % / 5,54 %.
2026 évaluable jusqu'au 2 septembre, pas septembre entier. INDV +603 % en 2022 comporte un saut
et des volumes nuls : qualité native du label insuffisante pour certifier
un gain réalisable. 58 tests ciblés passent. Pas de signal directionnel,
profit net ou nouveau modèle démontré ; prix/identités à qualifier avant
un éventuel test économique séparé. Ce n'est pas un NO-GO statistique d'une
nouvelle cible ≥50 %, qui n'a pas été entraînée.

### US — Qualification des prix suspects des sélections concentrées (6 octobre 2026)

[Dossier de qualification et sources primaires](us_extreme50_price_qualification.md).
100 chemins / 19 titres relus ; six réponses EODHD archivées pour INDV,
KNTK et REPX. INDV octobre 2022 : +534,50 % local contre +26,90 % ajusté
fournisseur, composante mécanique de split confirmée ; novembre reste
réservé (rupture reproduite par le fournisseur, volumes nuls, identité ADR
à résoudre). GRND traverse une combinaison d'entreprises. KNTK et REPX
conservent leurs rendements après comparaison des échelles de prix. Un
cours CLDX du 10 juin 2020 est corroboré exactement par la SEC (4,80 $).
Sensibilité rétrospective sans remplacement : 886 labels rendus inconnus,
25 occurrences ≥50 % retirées de l'évaluation ; dix premiers Oracle toujours
1 099 occurrences, précision ≈6,57 %. Qualification partielle seulement,
pas de certification de tous les chemins, pas de signal directionnel ni
profit démontré. Run `artifacts/research/us_extreme50_capture/price-qualification-20261006-v2`.
Aucun prix/label/modèle/SQL corrigé ; aucun rejeu économique lancé.

### US — Préparation figée du replay des sélections concentrées (6 octobre 2026)

[Protocole, couverture et réserves](us_concentrated_replay_protocol.md).
Période principale 2025–30 septembre 2026, après fin d'entraînement
au 31 décembre 2024 ; période déjà explorée, pas confirmation indépendante.
156 835 candidats / 818 titres / 437 séances, 408 884 barres archivées.
Oracle TOP10 et TOP10 dans Oracle ET ATR TOP20 sont strictement identiques
(4 370 occurrences / 138 titres). Réserves TOP10 : 17 fenêtres sur un saut
MP du 10 juillet 2025 (annonce officielle corroborée, prix non entièrement
certifiés), huit sur une barre BAND de volume nul le 18 juin 2026 ;
maturité de fin septembre et open après fin d'observation distingués des
anomalies. Aucun candidat remplacé ou supprimé selon son rendement futur.
Script SELECT-only, extraction annuelle reprenable, quatre tests nouveaux.
Run `artifacts/research/us_concentrated_replay/prepare-20261006-v1` terminé.
Pas de PnL calculé, pas de modèle/production/SQL modifié. Reste à qualifier
les réserves et la parité complète du contrat économique avant le replay.

### US — MP/BAND et contrat d'exécution des sélections concentrées (6 octobre 2026)

[Audit détaillé et réserves](us_concentrated_contract_qualification.md).
MP +50,616 % : événement officiel et clôture 45,23 $ corroborés ; ne pas
exclure automatiquement. BAND 18 juin 2026 : EODHD relu fournit volume
1 997 781, contre zéro local, OHLC inchangé ; correction non injectée.
Contrat de recherche explicitement résolu/empreinté ; CLI equity explicite
reprise dans l'adaptateur. Parité complète encore bloquée : defaults H20 /
trailing / time-stop distincts du protocole historique ; convention demi-spread
partagé contre spread complet du simulateur et pénalité d'entrée supplémentaire.
Tapes bout-en-bout et borrow SHORT restent à qualifier. Aucun PnL, changement
de modèle, moteur de production ou SQL. Rapport retenu :
`artifacts/research/us_concentrated_replay/qualification-contract-20261006-v2/report.json`.

**Suite après GO — contrat technique corrigé** : fallback full-spread égal
à deux fois le demi-spread partagé ; frais monétaires aux deux jambes, sans
pénalité canonique d'entrée de 5 bps ; coût RT forcé non doublé ; borrow en
séances. Contrat historique explicite sans modifier les défauts live, gardes
effectives contre sizing/protections de secours. 37 fixtures passent, dont
chaîne réelle PortfolioBuilder → Phase3/4/5/7 → BacktestEngine en LONG/SHORT
pour TP, stop initial et trailing. Overlay BAND d'une ligne archivé, pas SQL.
329 tests ciblés élargis passent sur la version finale ; avertissements pandas
et dépréciations de `--fees` non bloquants.
Attestation retenue : `artifacts/research/us_concentrated_replay/contract-validation-20261006-v3`.
Ce n'est pas un résultat de stratégie ni une certification de tous les chemins
live : tapes historiques, autres réserves TOP20, liquidation terminale explicite
et borrow SHORT restent à traiter. Aucun PnL historique ni modèle entraîné.

### US — Assemblage des tapes historiques concentrées (6 octobre 2026)

[Méthode, fichiers, suivi et réserves](us_concentrated_historical_tapes.md).
Pilote terminé : 360 candidats/côté, 352 tapes unitaires/côté, huit refus de gap
par côté. 45 tests ciblés passent. Les tapes emploient les phases 3/4/5/7 réelles,
avec une unité technique explicitement non approuvée par PortfolioBuilder.
Réserves nouvelles du pilote : 71 gaps au-delà du stop, 75 gaps favorables au TP
(convention conservatrice à revoir, pas forcément une anomalie), neuf transitions
watcher prévues après une sortie. Aucun de ces flags n'entraîne un remplacement
par un candidat rétrospectivement gagnant.
Traitement complet LONG/SHORT lancé sur 437 séances, avec shards quotidiens,
empreintes et reprise, dans `artifacts/research/us_concentrated_replay/tapes-history-20261006-v1`.
**Terminé, vérifié le 7 octobre 2026** : 437 séances, 874 shards, 3 496 fichiers
vérifiés par SHA256 sans écart ; 142 414 tapes unitaires par côté, soit 284 828.
20 144 chemins présentent un open au-delà du stop ; 11 130 une transition watcher
effective prévue après sortie ; 6 036 restent ouverts à la borne finale.
Ce sont des réserves à arbitrer, pas des pertes mesurées ; les drapeaux peuvent
se recouvrir. Les dix premiers Oracle donnent 3 547 tapes/côté, avec 148/188
gaps de stop LONG/SHORT et 481/392 transitions watcher après sortie.
Aucun PnL/entraînement/SQL. Prochaine action : parité des gaps et chronologie
watcher/OCO, puis portefeuille stateful et liquidation terminale. Qualification
des chemins, tradabilité/lineage et borrow restent des gates économiques.

### US — Variantes LONG sans TP, vingt séances après entrée (7 octobre 2026)

[Protocole et suivi](us_concentrated_exit_variants.md). Convention utilisateur :
sortie à la clôture entrée+20 séances, donc J+21 depuis le signal à J.
Quatre variantes figées : témoin actuel sans échéance, référence avec échéance,
sans TP/stop fixe, sans TP/trailing. Entrées unitaires identiques, aucun sweep.
Résolveur de recherche chronologique : gaps de stop à l'open, TP gappé au prix
limite conservateur, pas de watcher après sortie. Fonctions moteur partagées et
anciens artefacts inchangés ; parité économique encore à valider.
54 tests passent, pilote 352 entrées/variante terminé. Run complet lancé dans
`artifacts/research/us_concentrated_replay/exit-variants-history-20261007-v1`,
437 dates, reprise quotidienne. Aucun PnL, SQL ou modèle modifié. La future
comparaison exige portefeuille stateful, coûts, liquidation et qualification
des chemins/lineage ; une unité technique n'est pas un trade approuvé.

Reprise du 7 octobre après verrou Windows sur `progress.json` : 282 lots
vérifiés intègres (compteur bloqué à 281), aucune règle de variante changée.
Écriture atomique renforcée par temporaire unique et retries bornés ; 56 tests
passent. Lots achevés réutilisés ; journal de reprise `stderr.retry1.log`.

**Clôture du run variantes le 7 octobre** : 437/437 séances, 437 parquets
vérifiés SHA256, 569 656 lignes, quatre variantes pour chacune des 142 414
entrées LONG techniques. Pas d'événement ni activation effective après sortie
sur les trajectoires résolues contrôlées. La proportion atteignant l'échéance
est 4,4 % (référence TP), 59,5 % (sans TP/stop fixe), 29,6 % (sans TP/trailing).
Ce ne sont pas des win rates ni des rendements. Sur les dix premiers Oracle,
3 547 entrées/variante, zéro chemin bloqué par les seuls contrôles locaux.
Le témoin reconstruit change date/prix dans 8 617 cas versus l'ancienne tape :
parité moteur à raccorder avant PnL. Préparation terminée ; aucune supériorité
économique démontrée. Suite : portefeuille stateful, coûts et liquidation,
sans sélectionner après coup uniquement les futurs gagnants ou chemins propres.

**Raccordement portefeuille, 7 octobre 2026** — [Protocole et résultats détaillés](us_concentrated_portfolio_replay.md).
Adaptateur de recherche avec PositionSizer natif, equity/cash continus, huit
positions au plus, coûts aux deux jambes et sorties explicites validées sur gaps.
66 tests ciblés passent. Aucun entraînement, aucune écriture SQL, aucun changement
live. TOP10 = dix titres par jour : quatre variantes perdantes, respectivement
−10,08 %, −9,42 %, −11,81 %, −6,17 % ; pas de promotion de la meilleure variante
après observation. Réserves secteurs non PIT (bucket commun 50 %), contexte macro
non rejoué et absence de parité complète PortfolioBuilder/live. TOP20 % terminé :
−10,57 %, −10,85 %, −11,85 %, −8,21 %. Les premiers essais s'arrêtaient trop tôt
sur LBRDK, avant le sizing ; le contrôle final intervient après approbation d'une
quantité positive. LBRDK est non finançable le 7 juillet selon les règles PIT,
indépendamment de son volume nul/prix répété à partir du 20 juillet. Aucun
remplacement sur information future. Suite : qualifier les réserves historiques
avant résultat certifié ; aucune variante profitable à promouvoir ici.

**Raccordement au builder commun et ledger natif, 7 octobre 2026 — EN COURS.**
[Audit, hypothèses acceptées et reste à faire](us_concentrated_live_parity_audit.md).
Contrat confirmé : Oracle pur LONG-only, secteurs actuels explicitement acceptés
comme hypothèse non-PIT. Précontrôle : 156 835 couples date/symbole couverts en
secteurs, 437 séances couvertes en dates macro (pas une preuve de vintage).
Session de risque persistante + ledger natif incrémental : sizing commun,
fills J+1, frais aux deux jambes, règlements T+1, intérêts, watcher/lifecycle
masqués aux dates observées et gaps de sortie prioritaires. **209 tests ciblés
passent**, dont 13 fixtures du ledger ; aucune performance historique nouvelle.
L'orchestrateur macro/breaker/transitions, les ordres protecteurs et la qualité
des chemins détenus restent à qualifier avant certification et lancement
historique. Aucun modèle, batch en cours ou contenu SQL modifié.
# Mise à jour — raccordement portefeuille concentré, 7 octobre 2026

**Relance v2** : TOP20 v1 bloqué sur GPRE/2026-06-18, volume local nul.
Nouvelle réponse EODHD : volume 3 495 268, OHLC identiques. Overlay de recherche
versionné, non-PIT, sans écriture SQL ; contrôle maintenu. TOP10/TOP20 relancés
dans `live-portfolio-oracle_top10-20261007-v2` et
`live-portfolio-oracle_top20-20261007-v2`, avec les quatre sorties chacun.
Voir la section « Arrêt GPRE et relance versionnée » de l'audit lié ci-dessous.

Orchestrateur chronologique raccordé au builder commun, phases 3/4/5/7 et
comptabilité native : [audit détaillé](us_concentrated_live_parity_audit.md#raccordement-historique-et-lancement--7-octobre-2026).
235 tests ciblés passent ; quatre variantes validées sur un smoke de trente
séances. Backtests TOP10 (dix titres) et TOP20 % lancés sur 2025–septembre 2026,
quatre sorties par sélection, dans `artifacts/research/us_concentrated_replay/live-portfolio-oracle_top10-20261007-v1`
et `live-portfolio-oracle_top20-20261007-v1`. **EN COURS**, aucun verdict économique
à ce stade. Secteurs actuels non-PIT acceptés, macro archivées non certifiées
par vintage, fills OHLC simulés : ne pas présenter ce run comme des fills live.

## Audit qualité Oracle e98332 — 7 octobre 2026

[Chronologie et reproductibilité](us_oracle_reproducibility_audit.md), puis
[localisation des features extrêmes](us_oracle_feature_outliers_audit.md).
**ANOMALIE LOCALE IDENTIFIÉE, PAS DE RÉENTRAÎNEMENT.** Balayage lecture seule
de 4 967 964 barres / 1 798 titres. KNTK, 13 novembre 2018 : 0,002 → 91 dollars
en base reproduit daily_return=45 499, gap=47 749 et volatilité20≈10 173,89.
Reconstruction split-only EODHD actuelle : 99 → 91 dollars, −8,08 %. AMTB,
18 octobre 2018 : 0,108 → 30 local contre 26,25 → 30 reconstruit, +14,29 %.
Historiques suspects présents dans les deux tables de barres, identifiants
constants insuffisants, pollution des fenêtres longues. Preuves archivées,
neuf tests ciblés passent. Aucune écriture SQL ou modification des modèles/live.
Réparation ciblée, garde-fous features et comparaison après réentraînement
versionné restent à autoriser ; aucune garantie d'amélioration D1/D10.
# Suite de l'audit des prix Oracle — plan ciblé KNTK / AMTB

Le 7 octobre 2026, préparation en lecture seule d'un plan pour 309 dates dans
les deux tables de barres (265 KNTK, 35 AMTB anciennes, 9 AMTB en 2023 à revoir
séparément). Sauvegardes, empreintes et diff OHLCV disponibles ; huit tests
ciblés passent. Aucune réparation SQL ni aucun entraînement lancé.

La sensibilité hors base supprime les maxima aberrants KNTK, mais la relecture
EODHD conserve un rendement AMTB de +518 % le 4 septembre 2018. Ce mouvement
n'est pas certifié ; pas de réimportation aveugle ni de filtre automatique des
fortes variations. Suite : validation distincte des dossiers avant correction.
Voir [l'audit détaillé](us_oracle_feature_outliers_audit.md), section « Suite :
plan de réparation et sensibilité hors base » et les artefacts `repair-plan-v2`.

Qualification supplémentaire : 108 clôtures KNTK de 2017 compatibles avec les
fourchettes de bid du 10-K officiel ; deux splits confirmés par l'émetteur.
Les neuf dates AMTB figées avec volume nul en 2023 commencent au transfert
officiel Nasdaq→NYSE. La prise d'effet en séance du split AMTB est confirmée
au 24 octobre 2018 par Nasdaq, mais le +518 % reste non certifié. Périmètre
de correction proposé séparément : 265 dates KNTK + 9 AMTB 2023 ; AMTB 2018
reste en revue. Treize tests ciblés passent ; toujours aucune écriture SQL.

## 2026-10-08 — Filtre prospectif Oracle → GPT + Web (non évalué)

Implémentation optionnelle : TOP N Oracle par score prédit → recherche Web pour
chaque titre → 0 à K LONG documentés → risque canonique → compte principal PAPER.
N/K sont configurables, 10/5 par défaut. Toutes les réponses et les rejets sont
archivés ; évaluations H5/H10/H20 séparées, aucune fausse probabilité ni Kelly.
Statut : infrastructure et tests, **pas de résultat directionnel/économique**.
Accès au modèle confirmé par HTTP 200 le 8 octobre après un premier contrôle
`401 invalid_api_key` : blocage levé. Aucune analyse payante ni ordre lancé ;
le premier cycle Responses/Web reste à valider. Le batch planifié 1–9 est inchangé.
Voir [le fonctionnement complet](oracle_llm_directional_filter.md).

## 2026-10-10 — Consensus EODHD / macro producteurs publics / short volume

[Qualification, preuves, exploitation et limites PIT](consensus_eodhd_macro_publics_20261010.md).
Consensus : compte EODHD HTTP 200, `/calendar/trends` AAPL.US HTTP 403 ; aucun
achat, aucun payload de consensus archivé, produit/droits à confirmer.
Macro : première tranche BLS/H15, 4+5 séries, **107 versions persistées** ;
seconde exécution **0 nouvelle version / 107 inchangées**. Nouvelle table US,
SQL/Alembic 0096, batch public actif installé à 23:15 Paris lun–ven, TLS vérifié,
timestamps réels et révisions append-only. Pas de reconstitution historique PIT,
pas de raccordement automatique aux modèles ; VIX/VXN/VIX3M/MOVE inchangés.
BEA/G17/Census et indices privés restent hors première tranche.
Short volume laissé désactivé : droits non levés, aucun bénéfice directionnel
stable démontré justifiant une dépense. **Pas une nouvelle expérience D1/D10**,
pas d'entraînement ni de trading lancé.

## 2026-10-10 — Pilote historique options Alpaca : volume call/put

[Protocole, accès et limites](alpaca_options_historical_volume_pilot.md).
Accès du compte principal confirmé : catalogue expiré AAPL et 12 barres de
janvier 2025 reçus en HTTP 200. Le paramètre `feed=opra` est refusé par
l'endpoint bars ; provenance laissée `UNVERIFIED_OPRA`, pas de NBBO imputé.
Pilote figé sur janvier 2025 et 40 titres liquides sélectionnés avec les volumes
de décembre 2024 dans l'univers tradable actuel ; paires ATM à 20 DTE,
H3/H5/H10/H20, labels D1/D10 du plein univers qualifié. Aucun entraînement,
écriture SQL, ordre, modification de batch ou promotion live. Ce premier test
ne récupère pas de série historique OI/IV/Greeks. Résultats dans
`artifacts/research/alpaca_options_history/20261010-volume-pilot/report.json`.

Résultat terminé : **174 391 barres**, **719 paires titre/jour**, **37 titres**,
20 dates d'entrée, aucune erreur API. AUC H3/H5/H10/H20 :
**0,510 / 0,493 / 0,475 / 0,593**. H20 : 145 observations extrêmes, moitiés
0,566 / 0,625, mais forte superposition des rendements et aucune date avec assez
d'extrêmes pour l'AUC quotidienne (minimum 20). **Accès historique confirmé,
avantage stable non démontré**. Le signal apparié ATM n'est pas une réplication
du volume agrégé de l'audit prospectif ; pas de conclusion économique.

Sondage du début d'historique : **18 janvier 2024** observé pour chacun de
12 contrats CALL/PUT AAPL/MSFT/SPY, échéances février/mars 2024 ; 300 barres
journalières, première barre minute à 14:30 UTC, zéro barre sur la requête
antérieure depuis janvier 2023, réponses HTTP 200. Date plus ancienne que
février 2024 annoncé par la documentation, mais uniquement une frontière
observée sur cet échantillon et ce compte, pas une garantie exhaustive.
Preuves : `artifacts/research/alpaca_options_history/20261010-first-day/report.json`.

### Suite opérationnelle autorisée — backfill options US

[Backfill SQL, périmètre, contrôles et reprise](alpaca_options_history_backfill.md).
Demande distincte : remplir `stock_option_bars_delayed` du 20/01/2024 au
09/10/2026 sur les 1 790 titres du fichier tradable ; première séance le 22/01.
Barres **1Day**, paires ATM aux DTE 5/10/20 (tolérance 5), pas une chaîne complète.
Premier contrôle réel : 54 lignes A/AA insérées et relues ; cinq tests passent.
**Backfill complet lancé, pas déclaré terminé** : 60 860 tranches symbole/mois,
progression/RAW archivés, reprise et insertions courtes sans écraser l'existant.
`available_at` garde la réception réelle ; pas de snapshots/OI/IV/Greeks
rétrospectifs, pas de nouvelle conclusion directionnelle ni d'ordre.

## 2026-10-10 — Vidage demandé des six tables consensus Yahoo US

Collecte désactivée, aucun collecteur actif et dépendances vérifiées. Suppression
transactionnelle des seules six tables du batch `analyst_snapshot_collection`,
schémas conservés : **1 115 261 lignes supprimées**, six contrôles post-commit
à zéro. Sauvegarde ciblée préalable avec DDL, lignes JSONL compressées et hashes :
`backups/db/yahoo_consensus_before_clear/20261010T215706Z/manifest.json`.
Anciens dumps, résultats d'expériences et données options non supprimés. Aucun
autre batch modifié ou blocage levé ; ne pas réinjecter les archives automatiquement.

## 2026-10-11 — Filtre Oracle : choix GPT / DeepSeek

> Contrat historique du 11 octobre ; remplacé pour les nouveaux runs Web
> DeepSeek le 19 octobre par Search/Fetch natifs, sans OpenAI. Archives conservées.

Livraison technique, pas une nouvelle validation directionnelle : paramètre
`llm_directional_filter.provider`, libellés IHM dynamiques, décisions et protections
PAPER inchangées. DeepSeek analyse les preuves Web OpenAI, les deux API sont
nécessaires et facturées ; pas de recherche Web native DeepSeek supposée.
Configuration, requêtes et RAW des deux fournisseurs archivés ; anciens runs GPT
compatibles, aucun fallback automatique. Tests simulés, aucun appel LLM payant,
ordre ou écriture SQL de production pour cette livraison.
**519 tests passent** ; accès réel DeepSeek non testé avec la clé utilisateur.
[Guide et limites](oracle_llm_directional_filter.md#choix-du-fournisseur--mise-à-jour-du-11-octobre-2026).

## 2026-10-11 — Comparaison réelle GPT / DeepSeek, 11 titres

Diagnostic demandé, recherche uniquement, mêmes entrées parent et mêmes preuves
Web GPT réutilisées par DeepSeek ; pas une comparaison indépendante aveugle.
GPT : 11 réponses valides, **1 LONG / 3 SHORT / 7 ABSTAIN**. DeepSeek : neuf
réponses valides, **1 SHORT / 8 ABSTAIN**, deux réponses tronquées (FICO/FMC,
budget 6 000 tokens partagé avec le raisonnement). **Aucun candidat éligible**.
Résultat global PARTIAL_FAILED ; aucun retry, risque ou ordre. Le budget DeepSeek
reste à qualifier avant usage opérationnel, aucun avantage prédictif démontré.
[Protocole, tableau par titre et erreurs](llm_gpt_deepseek_comparison_11.md).

## 2026-10-11 — Options historiques février–mars 2024 × TOP20 Oracle

Audit SELECT seulement des barres déjà téléchargées, sans interrompre le backfill.
Signal figé volume CALL moins PUT en log, paire ATM même strike/échéance proche
de vingt jours. 10 994 observations sans Oracle ; 2 714 dans le TOP20 prédit
H20, déciles réels conservés sur l'univers complet. H20 AUC **0,519 → 0,509** ;
conditionnel février **0,502**, mars **0,535**. Aucun gain directionnel stable
démontré, aucun modèle ou filtre promu. Disponibilité PIT/provenance non certifiées,
lacune options le 2 février, deux mois et rendements chevauchants.
[Méthode, horizons et limites](alpaca_options_feb_mar_2024_directional_audit.md).

## 2026-10-11 — News/sentiment et mouvement du même jour, US 2025–2026

Audit SELECT uniquement de 367 851 observations article/titre, univers tradable
actuel de 1 790 titres. Seuil >0,9, groupes positifs/négatifs/mixtes distincts,
publications séparées avant ouverture, en séance et après clôture. Association
clôture veille→clôture : positif +0,611 % / +0,535 %, négatif −0,547 % / −0,569 %
(2025/2026). Avant ouverture, relation principalement dans le gap ; continuation
après ouverture faible et instable. Aucune vue PIT admissible avec les dernières
dates de mise à jour : **association descriptive, pas GO prédictif/trading**.
Aucune API, écriture SQL, modification de modèle ou batch. Trois tests passés.
[Résultats, protocole et limites](us_news_same_day_sentiment_audit.md).

## 2026-10-11 — P-PATH-0 : D1/D10 du mouvement dominant pendant vingt séances

Audit terminé, lectures SQL seulement, aucun entraînement ni modification de
modèle, label SQL, batch ou ordre. Depuis la clôture ajustée J, retenir la plus
grande excursion absolue parmi les high/low J+1…J20, avec son signe ; égalités
ambiguës exclues. Déciles calculés sur l'univers complet quotidien scoré avant
l'étude du pool Oracle TOP20 % ∩ ATR TOP20 %, pas sur le seul pool sélectionné.

2 743 313 observations, 1 790 titres, 1 555 dates ; 419 168 observations appariées
dans le pool sur 1 533 dates. 174 entrées du profil : 129 features + score Oracle
et 44 alias de rang monotone. Développement 2020–2022, orientations figées avec
labels déjà disponibles, confirmation 2023/2024 partielle/2025/2026 partielle.

Environ **15 % des observations changent de signe**, mais la majorité des D1/D10
reste dans la même queue. **Aucune des dix pistes choisies sur le développement
ne passe la confirmation**. AUC D1/D10 parcours 2025→2026 : score Oracle
0,5321→0,4929 ; ATR20 0,5357→0,4996 ; volatilité60 0,5360→0,4898.
Sensibilités sur les clôtures, grandes plages intraday et horizons non superposés
archivées. Verdict `NO_STABLE_UNIVARIATE_DOMINANT_PATH_SEPARATION` : pas un verdict
sur un nouveau modèle multivarié ou toutes les données de l'application.

2026 non vierge et couverture conditionnelle : 21 dates mai/juin sous 95 %,
labels archivés non qualifiés le 3 septembre ; aucune réparation SQL ici.
News/sentiment, consensus et VIX ne sont pas dans ce profil, donc non testés.
**41 tests ciblés passent**. Un éventuel Oracle entraîné sur l'amplitude du
parcours reste un protocole distinct, non lancé.
[Contrat, résultats et limites](oracle_dominant_path_separability_h20.md).

## 2026-10-11 — Oracle parcours H20 : mode séparé livré

Implémentation du training LightGBM et checkbox Pipeline, **pas un résultat de
performance sur l'univers réel**. Nouvelle cible TOP20 % des amplitudes maximales
HIGH/LOW entre J+1 et J20, disponibilité J21, WF purgé, checkpoints par tranche
et fold. Artefacts `oracle_path`, sans écriture dans les tables Oracle terminal.
L'Oracle actuel reste inchangé ; nouveau mode décoché par défaut et non servable.
Un entraînement minuscule sur données synthétiques valide techniquement les
modèles/OOS et la reprise, sans base externe. La campagne utilisateur reste à lancer.
[Guide d'entraînement IHM](oracle_path_training.md).

## 2026-10-12 — Oracle TP avant SL : mode LONG/SHORT séparé

Implémentation autorisée avec direction, **pas un résultat prédictif ou économique**.
Deux classifieurs LightGBM globaux distincts : TP 20 % avant SL 7 %, entrée J+1 open,
vingt séances, expiration à l'open J21 ; paramètres configurables et archivés.
La chronologie des contacts prime sur le signe terminal et le maximum absolu.
Gaps résolus à l'open, double contact intrabar exclu par sens, SL jamais ressuscité,
disponibilité conservatrice J22, WF purgé et abstention sur scores faibles/égaux.
Les rapports comparent aussi aux baselines directionnelles toujours LONG/SHORT.
Artefacts `oracle_barrier`, sans remplacer Oracle terminal/parcours ni leurs tables.
Case Pipeline décochée par défaut, recherche non servable, aucun ordre ni campagne
utilisateur lancé. Validation technique sur données synthétiques seulement.
[Guide et protocole](oracle_barrier_training.md).

<!-- RESULTS_173_20261116 -->

# Q051 TOP10 — résultats 24 contre 173 variables

2021-01-01–2026-10-01 ; 4 000 $ continus ; modèles annuels hors entraînement ; LONG uniquement.
Oracle TOP10 % (179) → TOP10 LONG ; score >0,50 ; AUC de calibration ≥0,50 ; sans remplacement.
SL5/open11 ; pas de confirmation, TP, trailing ou B4 ; plafond d’achat 1×, capacité margin 2×.
Frais et financement inclus. Vol20 + régime : budget covariance 60 séances et filtre SPY/SMA200.

| Profil | Capital final | Rendement | DD intraday max | Trades | Gagnants | Capital engagé moyen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 — témoin | 15237.79 $ | +280.94 % | -40.45 % | 1471 | 35.62 % | 7187.51 $ |
| 173 — témoin | 8666.59 $ | +116.66 % | -46.97 % | 1422 | 34.95 % | 3556.40 $ |
| 24 recalculé — témoin | 22795.18 $ | +469.88 % | -39.12 % | 1467 | 35.92 % | 7289.63 $ |
| 24 — vol20 + régime | 10035.92 $ | +150.90 % | -17.58 % | 1112 | 36.33 % | 2532.37 $ |
| 173 — vol20 + régime | 3928.36 $ | -1.79 % | -41.81 % | 1046 | 33.08 % | 1432.08 $ |
| 24 recalculé — vol20 + régime | 5699.96 $ | +42.50 % | -22.26 % | 1128 | 35.99 % | 2123.88 $ |

Courbes : `capital-comparison.png`. Détails : `comparison.csv` et `annual-comparison.csv`.
Les références à 24 entrées sont les TOP10, pas le témoin TOP5 à +206,51 %.

Les témoins « 24 recalculé » utilisent exactement le même Oracle recalculé et les mêmes archives
de prix que les branches à 173 entrées. Ils servent à isoler le changement de branche par titre.
Les anciennes courbes à 24 entrées sont conservées comme comparaison historique distincte.

Les cibles et réglages des estimateurs sont conservés. Le nombre de colonnes change aussi les dates
où 80 % des entrées sont disponibles : les échantillons et titres qualifiés peuvent donc différer.
Les comptes exacts figurent dans `comparison-method-audit.json`. Écart maximal des nouvelles
probabilités Oracle contre les anciennes : 0.135210004913.

Limites : univers contemporain, cours ajustés/révisés, secteurs actuels et archives 5m partielles.
Les protections OHLC de repli sont conservées et comptées. Ce test reste exploratoire ; il ne
certifie pas une disponibilité historique parfaite, des exécutions réelles ou un rendement futur.
Aucun changement des réglages ni du modèle de production.

Protocole détaillé : `doc/ml/q051_features173_20261116.md`.

<!-- PRICE_QUALIFICATION_173_20261116 -->

> **PRIX NON QUALIFIÉS — comparaison économique provisoire.** Un mélange de niveaux de prix sur DD produit un gain artificiel proche de +200 %. Les validations arithmétiques ne suffisent pas ; ne pas utiliser les rendements bruts ci-dessous pour choisir un modèle. Requalification en cours.

Voir `doc/ml/q051_features173_20261116.md`.

<!-- SIP_REPLAY_173_20261116 -->

# Q051 — 173 variables par titre : replays avec prix recoupés SIP

2021-01-01–2026-10-01 ; 4 000 $ continus ; Oracle TOP10 % → TOP10 LONG ; score >0,50 ; AUC calibration ≥0,50.
SL5/open11 ; entrée J+1 ; positions complètes ; plafond d’achat 1× ; capacité margin 2× ; sans B4/TP/trailing.
Les deux cas protégés ajoutent seulement le budget de volatilité 20 % et le filtre SPY/SMA200.

| Profil | Capital final | Rendement | DD intraday max | Trades | Gagnants | Capital engagé moyen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 173 — témoin | 8666.57 $ | +116.66 % | -46.97 % | 1422 | 34.95 % | 3556.37 $ |
| 173 — vol20 + régime | 3505.77 $ | -12.36 % | -41.81 % | 1069 | 33.12 % | 1447.98 $ |
| 24 — témoin recalculé | 14948.25 $ | +273.71 % | -39.12 % | 1466 | 35.61 % | 6887.30 $ |
| 24 — vol20 + régime recalculé | 5716.71 $ | +42.92 % | -22.26 % | 1118 | 36.49 % | 2118.97 $ |

## Qualification

Le premier replay brut utilisait une série DD alternant entre environ 48 $ et 145 $, ce qui créait un faux gain proche de +200 %.
Il est conservé et marqué non qualifié. Les historiques SIP ont été lus pour les 11 titres de la liste déjà signalée par l’audit antérieur,
puis substitués sur leurs dates exactes disponibles, sans suppression de titre, modification des signaux, réglage de risque ou réentraînement.
Source officielle du regroupement DD 1 pour 3 effectif le 24 juin 2026 :
https://www.dupont.com/news/dupont-announces-reverse-stock-split-and-reaffirms-2026-financial-guidance.html

État des contrôles : **ARITHMETIC_PASS_PRICE_RESERVES_REMAIN** ; réserves de fenêtres : 2.
Les contrôles concernent les données recoupées et les positions réellement observées, pas une certification de tout le corpus.
Les variables d’entraînement et les probabilités restent celles des archives initiales : ce replay isole la réparation des prix d’exécution/valorisation,
il ne constitue pas un nouvel entraînement sur un historique intégralement requalifié.

La période a déjà été explorée. Les poids sont annuels et hors entraînement pour leurs signaux, mais le protocole n’est pas une période de validation inédite.
Limites : univers contemporain, révisions des prix, secteurs actuels, archives 5m partielles et repli OHLC ; frais forfaitaires et quantités historiques en unités ajustées.
Les anciennes références à +280,94 % / +150,90 % et les nouveaux résultats bruts ne doivent pas être mélangés à ce tableau.

Détails : `comparison.csv`, `annual-comparison.csv`, `validation.json`, `inputs/normalization-ledger.csv`.

**Réserves encore présentes : ne pas conclure à une performance économiquement qualifiée sur les fenêtres signalées.**
Les 2 mentions correspondent à 1 trade(s) clôturé(s) concerné(s) ; détail dans `validation.json`.
- SIMPLE : TOELY, 2026-08-18 13:30:00+00:00 → 2026-09-01 13:30:00+00:00, PnL enregistré -70.68 $. Ce PnL n'est pas une correction contrefactuelle du capital final.

Archives : `artifacts\research\us_q051_features173\20261116-v3-sip`.

<!-- CONCLUSION_173_SIP_20261116 -->

Conclusion de la comparaison appariée : **173 variables par titre n’améliorent pas le test**. Les quatre replays sont terminés et publiés dans l’IHM. La seule réserve de prix spécifique concerne un trade TOELY du témoin à 173 variables (PnL enregistré −70,68 $) ; les deux mentions de réserve ne représentent pas deux trades. Les paramètres et modèles de production restent inchangés. Détails : `doc/ml/q051_features173_20261116.md`.

<!-- Q051_FEATURE_GROUPS_LOT1_LAUNCHED_20261116 -->

## Q051 — ajouts ciblés aux 24 variables par titre : premier lot lancé

Le premier lot T0/A/B est lancé : T0 conserve les 24 entrées exactes, A ajoute quatre variables de lien au marché (28), B ajoute cinq variables de volatilité (29). Les trois variantes partagent les dates d’entraînement/calibration et la population qualifiée. Oracle H10 et TOP10 % → TOP10 LONG, score >0,50/AUC ≥0,50, restent figés. Six replays 2021–1er octobre 2026 sont prévus : les trois branches avec et sans vol20 + régime. Entraînement LONG uniquement, recherche isolée, aucun changement de production, ordre ou appel fournisseur/LLM. Ce n’est pas un résultat économique terminé. Les deux tests ciblés et le pilote réel sur A passent.

Protocole : `doc/ml/q051_feature_groups_proposal_20261116.md`. Suivi : `artifacts/research/us_q051_feature_groups/20261116-lot1/progress.json`.

<!-- Q051_FEATURE_GROUPS_REPLAY_RECOVERY_20261116 -->

Q051 ajouts ciblés T0/A/B : entraînement terminé (431 blocs, 9 267 modèles). Incident de lanceur corrigé après entraînement, sans refit ni changement des sélections : constante d’extension et dossier d’isolation de la préparation. Quatre tests ciblés passent. Préparation du marché terminée en SQL lecture seule ; les six replays s’enchaînent par groupes de trois. Aucun bilan économique final à cette reprise. Suivi : `artifacts/research/us_q051_feature_groups/20261116-lot1/progress.json`.

<!-- Q051_FEATURE_GROUPS_LOT1_RESULTS_20261116 -->

# Q051 — ajouts ciblés aux 24 variables : premier lot terminé

Six replays terminés et publiés dans l’historique IHM. Production inchangée.
2021-01-01–2026-10-01, capital continu 4 000 $, Oracle TOP10 % → TOP10 LONG, probabilité >0,50 et AUC de calibration ≥0,50, sans remplacement.
Entrée J+1, position complète, SL5/open11, sans TP/trailing/confirmation/B4 ; plafond d’achat 1×, capacité margin 2× ; frais et financement inclus.

| Profil | Capital final | Rendement | DD max | Taux gagnant | Trades | Capital engagé moyen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 24 — témoin | 9162.34 $ | +129.06 % | -39.12 % | 34.23 % | 1420 | 5475.08 $ |
| 24 + marché — témoin | 10408.83 $ | +160.22 % | -32.96 % | 35.47 % | 1418 | 6558.37 $ |
| 24 + volatilité — témoin | 15894.14 $ | +297.35 % | -40.99 % | 37.63 % | 1419 | 6401.43 $ |
| 24 — vol20 + régime | 6652.63 $ | +66.32 % | -21.25 % | 36.53 % | 1136 | 2185.46 $ |
| 24 + marché — vol20 + régime | 5229.86 $ | +30.75 % | -28.94 % | 33.70 % | 1101 | 1994.78 $ |
| 24 + volatilité — vol20 + régime | 3780.78 $ | -5.48 % | -41.91 % | 35.69 % | 1076 | 1667.39 $ |

## Lecture

A (bêta, R², alpha et momentum relatif au marché sur 252 séances) améliore le témoin simple : +160,22 % contre +129,06 %, DD −32,96 % contre −39,12 %.
B (cinq variables de volatilité longue et normalisée) augmente davantage le rendement simple : +297,35 %, mais le DD se dégrade à −40,99 %.
Avec vol20 + régime, A et B font moins bien que T0 à la fois en rendement et en DD : conserver les 24 variables pour ce profil à ce stade.
Les expositions brutes moyennes rapportées au capital courant sont proches entre témoins simples (environ 88 %) et entre cas protégés (environ 46 %).
Les trois références ont été réentraînées sur une population et des lignes communes ; ces chiffres ne remplacent pas rétroactivement les anciennes références à 24 variables.

## Rendements annuels

| Année | T0 témoin | A témoin | B témoin | T0 vol20/régime | A vol20/régime | B vol20/régime |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2021 | +5.82 % | +26.53 % | -13.17 % | -11.27 % | +11.93 % | -9.60 % |
| 2022 | -9.20 % | +10.64 % | +46.16 % | +3.31 % | -5.28 % | -14.83 % |
| 2023 | +67.36 % | +44.03 % | +46.95 % | +29.56 % | +4.35 % | +24.83 % |
| 2024 | +28.26 % | +2.23 % | +12.13 % | +3.93 % | +0.68 % | -14.77 % |
| 2025 | -14.20 % | +31.68 % | +14.04 % | -2.34 % | -5.84 % | +1.91 % |
| 2026 | +29.44 % | -4.13 % | +66.61 % | +37.97 % | +24.67 % | +13.22 % |

## Contrôles et limites

431 blocs et 9 267 modèles LONG vérifiés après entraînement ; les trois branches partagent les mêmes lignes fit/calibration, avec 24, 28 et 29 entrées.
Quatre tests ciblés passent. Les six bilans passent les vérifications de PnL, de capital annuel et de drawdown. Les prix d’exécution communs sont figés avant les replays.
Qualification ciblée de prix : **OBSERVED_PRICE_SCOPE_PASS_RESEARCH_ONLY**, réserves observées : 0. Voir `price-window-validation.json` (positions clôturées et ouvertes).
Cette revue porte uniquement sur la liste préexistante de titres signalés et ses fenêtres réellement détenues, pas sur la qualification de tout le corpus.
Intraday partiel avec repli OHLC, prix historiques révisés et unités ajustées, univers contemporain. Aucune certification PIT ni parité d’exécution live.
Les années 2021–2026 ont déjà été explorées dans d’autres expériences ; pas de nouvelle validation indépendante. Les gains observés ne justifient pas une activation automatique.
La contre-performance sous vol20 + régime ne permet pas à elle seule de séparer l’effet du budget de volatilité de celui du filtre de régime.
Les erreurs de préparation ont été corrigées sans réentraînement ; anciens protocoles et journaux conservés. Aucune modification de production, aucun ordre, appel fournisseur/LLM ou écriture SQL.

Archives : `artifacts/research/us_q051_feature_groups/20261116-lot1/`.
Courbes : `capital-comparison.png`. Détails : `comparison.csv`, `annual-comparison.csv`, `classification-by-year.csv`, `history.json`.

<!-- Q051_FEATURE_GROUPS_CD_LAUNCHED_20261116 -->

## Deuxième lot C/D lancé

C ajoute `sma20_minus_sma50`, `sma50_minus_sma200` et `ema20_minus_sma20`
aux 24 entrées exactes : 27 variables. D ajoute `cmf_20`, `volume_ratio_20`,
`volume_zscore_20` et `daily_return_times_volume_ratio_20` : 28 variables.
Chaque variante est testée séparément, avec et sans budget de volatilité 20 %
et filtre de régime. Période 2021–1er octobre 2026, capital continu 4 000 $,
Oracle TOP10 % → TOP10 LONG, score >0,50/AUC calibration ≥0,50,
SL5/open11 et autres réglages du premier lot inchangés.

La référence T0 n’est pas réentraînée. Les dates et les valeurs de ses entrées
sont reproduites pour chaque titre, et les signatures fit/calibration doivent
correspondre exactement. Les modèles C/D sont entraînés uniquement dans la
cohorte des modèles T0 déjà qualifiés ; une calibration constante propre à une
nouvelle variante produit une abstention documentée, sans élargir les candidats.
Le masque de disponibilité utilisé au premier lot est conservé.

Huit tests préalables passent. Le premier bloc réel produit 14 modèles C/D et
reproduit les prédictions T0 sans différence, sur les mêmes dates de scoring.
Les modèles et les anciens résultats du premier lot sont préservés.
Les réponses intraday vides déjà connues du premier lot ne sont pas remplies
rétroactivement ; seuls les nouveaux couples titre/séance sont lus en SQL,
dans une transaction lecture seule. Aucun appel fournisseur/LLM, ordre ou
changement de configuration/modèle de production.

Lanceur : `scripts.research.us_q051_feature_groups_cd_20261116 --phase all`.
Suivi : `artifacts/research/us_q051_feature_groups/20261116-lot2-cd/progress.json`.
Les modèles et audits sont dans `jobs/`, les sorties dans `variants/C` et
`variants/D`. Les quatre nouveaux backtests seront publiés dans l’historique
IHM après validation et consolidés avec T0/A/B dans le bilan final.
Aucun rendement final C/D n’est encore disponible au lancement.

<!-- Q051_FEATURE_GROUPS_AB_LAUNCHED_20261116 -->

## Variante complémentaire A+B — témoin uniquement

Lancée le 16 novembre 2026 à 18 h 59 Europe/Paris, en parallèle de C/D.
Un nouveau modèle LONG par titre reçoit les 24 entrées compactes exactes,
les quatre variables marché A et les cinq variables volatilité B : 33 variables
uniques. Il ne s’agit pas d’une moyenne de scores ni d’une addition de rendements.

Une seule variante économique est prévue : témoin sans vol20 ni filtre de régime,
2021–1er octobre 2026, 4 000 $ continus, TOP10 % Oracle → TOP10 LONG,
score >0,50 et AUC calibration ≥0,50, SL5/open11 et autres réglages du premier
lot inchangés. Les références T0, A et B sont réutilisées sans réentraînement.
Les dates fit/calibration et les valeurs des entrées communes doivent être
identiques à T0 ; ses prédictions sont vérifiées pour chaque modèle annuel.

Douze tests ciblés passent après validation de l’accès local aux liens de fichiers.
Le pilote réel produit sept modèles AB et reproduit T0 sans écart. Deux processus
entraînent le lot, puis un seul replay AB_SIMPLE est enchaîné. Les publications
IHM partagent le verrou de fichier des cas C/D pour éviter des écritures concurrentes.
Le lot C/D et ses sources restent inchangés. Aucun ordre, appel fournisseur/LLM,
écriture SQL ou changement de production.

Lanceur : `scripts.research.us_q051_feature_groups_ab_20261116 --phase all`.
Suivi : `artifacts/research/us_q051_feature_groups/20261116-lot3-ab-temoin/progress.json`.
Le bilan comparera T0/A/B/AB après validation. Aucun résultat économique AB
n’est encore disponible au lancement.

<!-- Q051_SL_RECURRENCE_AUDIT_20261116 -->

# Q051 — répétitions des SL par symbole

Audit des six portefeuilles T0/A/B terminés, 2021–1er octobre 2026, LONG SL5/open11, trades clôturés uniquement.
`STOP` et `STOP_GAP` comptent comme SL. Une perte à open11 est comptée séparément. Aucun filtre, entraînement, ordre ou nouveau backtest n’est appliqué.

| Cas | Trades | Titres | SL | Taux SL | Titres ≥2 SL | Toujours perdants ≥5 trades | Toujours perdants ≥10 trades |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T0 témoin | 1420 | 350 | 852 | 60.00 % | 188 | 6 | 0 |
| T0 vol20/régime | 1136 | 308 | 656 | 57.75 % | 166 | 0 | 0 |
| A marché témoin | 1418 | 326 | 827 | 58.32 % | 188 | 7 | 1 |
| A vol20/régime | 1101 | 289 | 660 | 59.95 % | 162 | 3 | 0 |
| B volatilité témoin | 1419 | 339 | 808 | 56.94 % | 182 | 4 | 0 |
| B vol20/régime | 1076 | 296 | 631 | 58.64 % | 149 | 7 | 0 |

## T0 témoin — titres avec le plus de SL

| Symbole | Trades | SL | Gagnants | Résultat net | Série SL max | Années perdantes / actives |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| NVDA | 21 | 17 | 19.05 % | +15.05 $ | 11 | 1/5 |
| YPF | 23 | 12 | 47.83 % | +969.25 $ | 3 | 2/3 |
| Z | 21 | 11 | 38.10 % | -19.40 $ | 5 | 2/4 |
| PBT | 18 | 11 | 33.33 % | +260.79 $ | 4 | 0/1 |
| STX | 16 | 11 | 25.00 % | +769.08 $ | 3 | 1/2 |
| HOV | 15 | 10 | 33.33 % | -87.21 $ | 5 | 2/3 |
| MMYT | 15 | 10 | 33.33 % | -143.74 $ | 4 | 2/2 |
| AMR | 17 | 9 | 41.18 % | -289.12 $ | 4 | 2/2 |
| BOOT | 14 | 9 | 28.57 % | -323.23 $ | 3 | 2/2 |
| CAR | 12 | 9 | 25.00 % | +294.08 $ | 6 | 0/1 |
| BBWI | 15 | 8 | 46.67 % | +116.92 $ | 2 | 1/3 |
| DDS | 15 | 8 | 46.67 % | +241.48 $ | 3 | 0/1 |

### Tous les trades perdants, au moins cinq entrées

| Symbole | Trades | SL | Résultat net | Années actives |
| --- | ---: | ---: | ---: | ---: |
| ALGN | 6 | 6 | -300.62 $ | 1 |
| VET | 6 | 6 | -195.89 $ | 1 |
| NEO | 6 | 6 | -124.86 $ | 1 |
| FUTU | 5 | 3 | -249.01 $ | 1 |
| AMKR | 5 | 5 | -140.43 $ | 3 |
| TREX | 5 | 5 | -136.67 $ | 1 |

## B volatilité témoin — titres avec le plus de SL

| Symbole | Trades | SL | Gagnants | Résultat net | Série SL max | Années perdantes / actives |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Z | 22 | 13 | 31.82 % | -30.23 $ | 5 | 1/3 |
| RARE | 19 | 12 | 26.32 % | -140.64 $ | 5 | 1/3 |
| PBT | 17 | 11 | 29.41 % | +86.64 $ | 4 | 2/3 |
| FN | 16 | 11 | 31.25 % | +53.37 $ | 3 | 1/2 |
| TAL | 13 | 11 | 15.38 % | -304.17 $ | 9 | 1/1 |
| STX | 15 | 10 | 33.33 % | +2216.15 $ | 3 | 0/1 |
| BOOT | 14 | 10 | 28.57 % | -185.21 $ | 3 | 2/2 |
| MMYT | 19 | 9 | 47.37 % | +34.21 $ | 2 | 0/1 |
| ANF | 17 | 9 | 47.06 % | +46.09 $ | 4 | 2/3 |
| ETSY | 16 | 9 | 43.75 % | +50.15 $ | 6 | 1/2 |
| EDU | 12 | 9 | 25.00 % | -425.63 $ | 4 | 2/2 |
| FTAI | 18 | 8 | 50.00 % | +559.51 $ | 3 | 2/4 |

### Tous les trades perdants, au moins cinq entrées

| Symbole | Trades | SL | Résultat net | Années actives |
| --- | ---: | ---: | ---: | ---: |
| PRIM | 7 | 7 | -503.01 $ | 2 |
| AGYS | 6 | 6 | -654.44 $ | 2 |
| SNAP | 5 | 5 | -476.09 $ | 1 |
| BJRI | 5 | 5 | -195.12 $ | 1 |

## Persistance après 2024

Les listes ci-dessous sont établies exclusivement avec les trades sortis avant le 1er janvier 2025, puis observées sur les entrées 2025–2026.
Règle 1 : au moins cinq trades historiques, aucun gagnant. Règle 2 : au moins dix trades, ≥80 % de SL et PnL historique négatif.
Cela mesure les trades observés ensuite sur ces titres, pas le capital final d’une stratégie les excluant. Aucune réallocation, nouvelle entrée ou capital libéré n’a été rejoué.

| Cas | Règle historique | Titres signalés | Titres revus ensuite | Trades futurs | Gagnants futurs | PnL futur observé |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| T0 témoin | zero_win_min5 | 4 | 0 | 0 | — | +0.00 $ |
| T0 témoin | sl80_min10_negative | 1 | 1 | 4 | 25.00 % | +103.59 $ |
| T0 vol20/régime | zero_win_min5 | 2 | 1 | 9 | 33.33 % | -2.59 $ |
| T0 vol20/régime | sl80_min10_negative | 0 | 0 | 0 | — | +0.00 $ |
| A marché témoin | zero_win_min5 | 4 | 0 | 0 | — | +0.00 $ |
| A marché témoin | sl80_min10_negative | 2 | 1 | 1 | 0.00 % | -14.27 $ |
| A vol20/régime | zero_win_min5 | 2 | 0 | 0 | — | +0.00 $ |
| A vol20/régime | sl80_min10_negative | 0 | 0 | 0 | — | +0.00 $ |
| B volatilité témoin | zero_win_min5 | 2 | 0 | 0 | — | +0.00 $ |
| B volatilité témoin | sl80_min10_negative | 1 | 0 | 0 | — | +0.00 $ |
| B vol20/régime | zero_win_min5 | 4 | 0 | 0 | — | +0.00 $ |
| B vol20/régime | sl80_min10_negative | 0 | 0 | 0 | — | +0.00 $ |

## Unités et limites

Les 7570 lignes des variantes correspondent à 4867 épisodes cohérents distincts et 0 épisodes à issues divergentes, exclus du résumé dédupliqué.
Une même entrée apparaît dans plusieurs variantes : ces observations ne sont pas des preuves indépendantes. Les dollars des variantes ne sont jamais additionnés en un portefeuille fictif.
Le PnL par titre reprend les frais et dividendes attribués aux trades, sans réaffecter les éventuels frais globaux de financement du portefeuille.
Le résumé par épisode dédupliqué utilise un rendement net normalisé, pas un cumul de PnL en dollars. Ce périmètre réunit des sélections qui ne seraient pas toutes détenues simultanément dans un seul compte.
Un titre sans gagnant sur une ou deux entrées n’est pas établi comme durablement perdant. Les seuils descriptifs de 5/10/20 trades sont fournis explicitement.
Les pertes sont dépendantes des dates, du marché et de la sélection Oracle ; les séries de SL comptent uniquement les trades de ce titre, et non les pertes consécutives de tout le portefeuille.
Pour les statistiques conditionnelles, seuls les résultats strictement connus avant l’entrée suivante sont utilisés ; les sorties à l’instant exact de l’entrée sont écartées de cette connaissance préalable.
L’audit porte sur les symboles des archives : changements d’identité/ticker, univers contemporain, cours révisés et repli OHLC restent des limites. Les positions encore ouvertes ne sont pas déclarées gagnantes ou perdantes.
Les règles historiques sont descriptives, préspécifiées pour cet audit ; 2025–2026 a déjà été observé dans les expériences antérieures. Aucun univers d’exclusion n’est activé.
Détails : `per-symbol.csv`, `per-symbol-year.csv`, `sl-count-distribution.csv`, `conditional-prior-sl.csv`, `frozen-history-check.csv` et `unique-episodes.csv`.

Archives : `artifacts\research\us_q051_sl_recurrence\20261116-v1`.

<!-- Q051_SL_RECURRENCE_SUPPLEMENT_20261116 -->

## Synthèse complémentaire — épisodes distincts et persistance

Après déduplication des entrées communes entre les six variantes : **21 titres**
ont uniquement des trades perdants sur au moins cinq épisodes distincts, avec
5 à 9 épisodes par titre ; aucun n’atteint dix épisodes tous perdants dans cette
union. La liste complète est dans `always-losing-unique-min5.csv`.
FIZZ et SAM comptent chacun 9 pertes/9 SL, BIDU 7/7, TFIN 7/7. Les pertes de
FIZZ, SAM et BIDU se concentrent sur 2021. Ce constat est rétrospectif, sur les
entrées sélectionnées par ces stratégies, pas sur toutes les entrées possibles.

En figeant la liste **avant 2025** sur les épisodes distincts (au moins cinq
trades, aucun gagnant), on trouve 17 titres. Seulement trois reviennent sur des
entrées en 2025–2026 : CCL, MRVL et TREX, pour **8 trades dont 4 gagnants**.
Leurs rendements nets normalisés cumulés représentent +4,33 points de pourcentage
à poids égal par trade, et non un rendement de portefeuille ou un PnL en dollars.
Cette faible couverture ne valide pas une exclusion durable par symbole.
TREX avait 10 SL/10 entrées avant 2025, puis un gagnant sur trois entrées futures.

Dans T0, après au moins trois SL consécutifs déjà résolus pour ce même titre,
les 101 trades suivants observés ont 41,58 % de gagnants et +2 345,06 $ de PnL
comptabilisé. Une interdiction générale après trois SL retirerait donc aussi
des gagnants ; aucune stratégie après exclusion ou réallocation n’a été rejouée.

Autre exemple : STX dans B a 10 SL sur 15 trades, mais +2 216,15 $ nets cumulés.
Un grand nombre de stops ne suffit pas à condamner le titre.

Compléments : `unique-episodes-history-check.csv`, `unique-episodes-history-symbols.csv`,
`always-losing-unique-min5.csv`, `always-losing-by-case-min5.csv` et
`sl-repetition-distribution.png`. Les quatre tests ciblés passent.
Aucun filtre ou fichier d’univers de trading n’est modifié.
<!-- Q051_SL30_PAUSE100_STARTED_20261116 -->

**Bilan terminé le16 novembre2026** : contrôles sans pause exactement reproduits.
2021–1er octobre2026,4000$, TOP10% Oracle H10 → TOP10 LONG, SL5/open11,
sans vol20/régime/B4, plafond achats1×, frais et financement inclus.

| Cas | Rendement | DD max | Gagnants | Trades |
| --- | ---: | ---: | ---: | ---: |
| T0 témoin | +129,06% | −39,12% | 34,23% | 1420 |
| T0 +2 SL/30 séances → pause100 avant Oracle | +73,90% | −52,41% | 35,76% | 1373 |
| B témoin | +297,35% | −40,99% | 37,63% | 1419 |
| B +2 SL/30 séances → pause100 avant Oracle | +178,25% | −37,03% | 37,18% | 1342 |

T0 détérioré ; sur B, gain de3,97 points de DD contre perte de119,11 points
de rendement cumulé. Pas d’activation. Audits des exclusions et des durées PASS,
207 pauses/180 titres T0,200/175 B. Prix ciblés T0 PASS recherche ; B réserve
TOELY du1er au16 septembre2026 (base ADR non qualifiée, preuve SIP absente).
Intraday partiel/repli OHLC et absence de certification PIT/parité live.
Détails : [note et résultats](q051_sl30_pause100_20261116.md),
`post-run-review.json` dans chaque dossier de campagne. Aucun changement de production.

Variante B ajoutée : même pause100 après deux SL dans30 séances, avant Oracle,
sur B seul (29 variables), contre B_SIMPLE +297,35% / DD−40,99%. Cache432 lots
réutilisé, aucun nouvel entraînement. Contrôle B distinct ; démarrage de la
variante B en parallèle de T0 quand son contrôle sans pause est validé. Onze
tests ciblés passent. Pas de changement de production ni de résultat nouveau
à ce stade. Archives :
`artifacts/research/us_q051_sl_pause/20261116-B-30sessions-pause100-v1/`.

Mise à jour du16 novembre vers20h43 : 432/432 lots terminés, sélections sans
pause reproduites. Premier CONTROL interrompu par une écriture de progression
hors de son dossier isolé. Corrigé et testé (7 tests), reprise du témoin puis
de la variante, sans recalcul des modèles. Protocole antérieur et tentative
échouée conservés ; détails dans la note SL30/pause100.

## Q051 — deux SL consécutifs dans30 séances → pause100 avant Oracle (lancé)

16 novembre2026 : protocole demandé, préparation des scores lancée. Comparaison
au témoin `T0_SIMPLE` du lot1, 2021–1er octobre2026, 4000$, TOP10% Oracle H10 →
TOP10 LONG, score>0,50/AUC calibration≥0,50, SL5/open11, sans vol20/régime/B4.
Deux SL du même titre dans30 séances NYSE déclenchent une pause de100 séances
suivantes ; exclusion avant classement Oracle et recalcul du TOP10% sur les
membres éligibles. Aucun blacklist anticipé à partir des résultats futurs.
Garde-fous existants conservés. Six tests ciblés passent ; pilote :494
prédictions archivées reproduites. Pas encore de résultat de rendement ni de
changement de production. Le contrôle intégral sans pause précède la variante.

Détails : [protocole](q051_sl30_pause100_20261116.md).
Suivi : `artifacts/research/us_q051_sl_pause/20261116-30sessions-pause100-v1/progress.json`.


<!-- Q051_FEATURE_GROUPS_CD_RESULTS_20261116 -->

# Q051 — C/D après T0/A/B

Quatre nouveaux replays C/D terminés, comparés aux six résultats T0/A/B conservés. Aucun réentraînement de la référence.
2021-01-01–2026-10-01 ; 4 000 $ continus ; TOP10 % Oracle → TOP10 LONG ; score >0,50 ; AUC calibration ≥0,50 ; sans remplacement.
Entrée J+1, SL5/open11, position complète, aucun TP/trailing/confirmation/B4 ; plafond achat 1×, capacité margin 2× ; frais et financement inclus.

| Variables | Gestion | Capital final | Rendement | DD max | Gagnants | Capital engagé moyen |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 24 — référence | Témoin | 9162.34 $ | +129.06 % | -39.12 % | 34.23 % | 5475.08 $ |
| 24 — référence | Vol20 + régime | 6652.63 $ | +66.32 % | -21.25 % | 36.53 % | 2185.46 $ |
| 24 + marché | Témoin | 10408.83 $ | +160.22 % | -32.96 % | 35.47 % | 6558.37 $ |
| 24 + marché | Vol20 + régime | 5229.86 $ | +30.75 % | -28.94 % | 33.70 % | 1994.78 $ |
| 24 + volatilité | Témoin | 15894.14 $ | +297.35 % | -40.99 % | 37.63 % | 6401.43 $ |
| 24 + volatilité | Vol20 + régime | 3780.78 $ | -5.48 % | -41.91 % | 35.69 % | 1667.39 $ |
| 24 + structure de tendance | Témoin | 7626.59 $ | +90.66 % | -43.66 % | 35.43 % | 4113.63 $ |
| 24 + structure de tendance | Vol20 + régime | 4972.47 $ | +24.31 % | -21.61 % | 36.12 % | 1877.76 $ |
| 24 + volumes | Témoin | 6933.40 $ | +73.33 % | -39.88 % | 33.56 % | 4822.82 $ |
| 24 + volumes | Vol20 + régime | 5963.11 $ | +49.08 % | -22.07 % | 34.95 % | 2189.87 $ |

## Méthode et limites

C ajoute trois écarts entre moyennes mobiles (27 entrées), D quatre indicateurs de volume (28). Les deux conservent les 24 entrées exactes du compact.
Pour chaque titre et année, les dates et valeurs communes sont comparées au premier lot, les signatures fit/calibration sont identiques et les probabilités T0 sont reproduites à 1e-12 près.
Seule la population disposant déjà d’un modèle T0 qualifié est utilisée. Une éventuelle calibration constante de C ou D produit une abstention propre à cette variante, comptabilisée dans les audits.
Les archives du premier lot sont inchangées. Les nouvelles requêtes SQL de préparation sont en lecture seule et ne remplissent pas rétroactivement ses réponses vides connues.
Qualification ciblée des fenêtres de prix C/D : PRICE_RESERVES_REMAIN ; réserves : 3. Voir `price-window-validation.json`.
L’intraday reste partiel avec repli OHLC. Univers contemporain, cours révisés et période déjà explorée : aucune certification PIT, parité live ou validation future indépendante.
Aucun ordre, appel fournisseur/LLM ou changement du modèle/configuration de production.

Archives : `artifacts/research/us_q051_feature_groups/20261116-lot2-cd/`. Détails : `comparison.csv`, `annual-comparison.csv`, `capital-comparison.png`, `history.json`.

<!-- Q051_FEATURE_GROUPS_AB_RESULTS_20261116 -->

# Q051 témoin — ajout conjoint de A et B

Un seul nouveau modèle LONG à 33 variables : les 24 entrées exactes + les quatre variables marché A + les cinq variables volatilité B.
Aucune moyenne des scores existants et aucune addition des rendements. Modèles annuels passés, même Oracle, cohorte T0, dates fit/calibration et seuils.
2021–1er octobre 2026, 4 000 $ continus, TOP10 % Oracle → TOP10 LONG, score >0,50/AUC calibration ≥0,50 ; SL5/open11 ; sans TP/trailing/confirmation/B4/vol20/régime ; plafond achat 1×, capacité margin 2× ; frais inclus.

| Modèle | Capital final | Rendement | DD max | Gagnants | Trades |
| --- | ---: | ---: | ---: | ---: | ---: |
| 24 — référence | 9162.34 $ | +129.06 % | -39.12 % | 34.23 % | 1420 |
| 24 + marché | 10408.83 $ | +160.22 % | -32.96 % | 35.47 % | 1418 |
| 24 + volatilité | 15894.14 $ | +297.35 % | -40.99 % | 37.63 % | 1419 |
| 24 + marché + volatilité | 9923.95 $ | +148.10 % | -42.76 % | 36.42 % | 1436 |

Contrôle de prix ciblé : OBSERVED_PRICE_SCOPE_PASS_RESEARCH_ONLY, réserves : 0.
Les références T0/A/B et le lot C/D ne sont pas modifiés. Intraday partiel avec repli OHLC, univers contemporain, prix révisés et période déjà explorée ; aucune certification PIT ou parité live.
Aucun ordre, appel fournisseur/LLM, écriture SQL ou changement de production.
Archives : `artifacts/research/us_q051_feature_groups/20261116-lot3-ab-temoin/`. Détails : `comparison.csv`, `annual-comparison.csv`, `validation.json`, `capital-comparison.png`.
<!-- Q051_B_TRAINING_UI_PROFILE_20261116 -->

## B seul — raccordement entraînement et profil de backtest

16 novembre2026 : option « Volatilité inhabituelle — per-symbol (B) » cochée
par défaut pour les nouveaux bundles Oracle parcours.24+5 variables, LONG/SHORT,
H10/H15/H20 ; mode figé `compact_volatility`. Prédiction et diagnostic raccordés,
historique de normalisation aligné à l’entraînement. Anciens contrats24/173
préservés. Profil B seul ajouté au backtest, réapplication opérationnelle,
courbe B et témoin apparié ajoutés à la fenêtre de comparaison avec SPY.
Le profil ne transforme pas les anciens modèles ; un batch29 variables est requis.
80 tests ciblés et contrôle visuel. Aucun entraînement réel, ordre ou changement
de configuration de production lancé par cette évolution.
Détails : [note du raccordement](q051_b_pipeline_backtest_20261116.md).
<!-- Q051_B_EARLY_SL_STARTED_20261116 -->

Pilote complémentaire technique : quatre têtes SLJ/SL10 effectivement entraînées
sur cinq chunks, pour les signaux2020/2021, avec les mêmes lignes fit/calibration
dans chaque paire et les dates de disponibilité passées vérifiées. Pas de
conclusion sur leurs scores ; le lot complet poursuit ses calculs.

## B — trajectoire dix séances et filtre de SL première séance (lancé)

GO du16 novembre2026 : quatre cas sur2021–1er octobre2026,4000$ continus,
mêmes Oracle et portefeuille B_SIMPLE SL5/open11 : B inchangé ; nouveau LONG
par titre B29+15 descripteurs dix séances ; B +filtre commun de SL àJ ; B +même
filtre avec trajectoire dix séances. Les modèles SL apprennent uniquement sur
le TOP179 Oracle OOF historique, cible touché du SL arrondi pendant la première
séance d’achat. Seuil au90e percentile de la calibration passée, strictement
supérieur ; pas de balayage ni remplacement. Unknown conserve B, avec couverture
consignée. Aucune donnéeJ+1 dans les entrées du modèle.

Sept tests passent ; pilote : sept modèles LONG10,494 probabilités B reproduites.
431 lots restants lancés sur quatre travailleurs, puis modèles SL annuels,
contrôle B exactement reproduit et trois replays. Aucun résultat économique
nouveau, ordre, appel fournisseur/LLM ou changement de production à ce stade.
Les périodes sont rétrospectives et déjà explorées ; réserves prix/intraday
et labels seront contrôlées avant conclusion. Détails :
[protocole et suivi](q051_b_early_sl_20261116.md).
Archives : `artifacts/research/us_q051_b_early_sl/20261116-v1/`.

<!-- Q051_B_EARLY_SL_RESULTS_20261116 -->

# B — trajectoire dix séances et détection de SL première séance

2021–1er octobre2026,4000$ continus, TOP10% Oracle → TOP10 LONG, score>0,50/AUC calibration≥0,50, entrée J+1, SL5/open11, plafond achats1×, frais et financement inclus. Sans vol20/régime/B4/pause100.
Les périodes sont rétrospectives et déjà explorées. Aucun modèle, ordre ou réglage de production modifié.

| Cas | Capital final | Rendement | DD max | Gagnants | Trades | SL première séance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| CONTROL | 15894.14$ | +297.35% | -40.99% | 37.63% | 1419 | 152 |
| LONG10 | 7443.38$ | +86.08% | -45.04% | 35.10% | 1470 | 174 |
| SLJ | 11070.73$ | +176.77% | -40.22% | 37.37% | 1314 | 137 |
| SL10 | 16140.82$ | +303.52% | -34.98% | 38.13% | 1356 | 142 |

Revue : ARITHMETIC_CONTROL_PASS_WITH_PRICE_OR_EVENT_RESERVES. Réserves de prix : 0. Écarts de labels première séance : 4/5549.
Les labels gagnants écartés sont des occasions théoriques sans contraintes de capital, pas des trades exécutés. La différence économique vient du replay complet avec réallocation du capital. Intraday partiel/repli OHLC, univers contemporain et prix révisés ; pas de certification PIT ou parité live.
Archives : `artifacts\research\us_q051_b_early_sl\20261116-v1`. Voir `comparison.csv`, `filter-diagnostics.csv`, `post-run-review.json`, `capital-comparison.png`.
<!-- Q051_B_TOP5_VS_TOP10_STARTED_20261117 -->

## B et B +anti-SL10 — TOP5 contre TOP10 (lancé)

GO du17 novembre2026 : deux nouveaux replays TOP5 sur2021–1er octobre2026,
4000$ continus, comparés aux TOP10 archivés B+297,35%/DD−40,99% et B+anti-SL10
+303,52%/DD−34,98%. Même TOP179 Oracle, mêmes poids B et modèles/seuils SL10,
SL5/open11 et portefeuille identique. TOP5 du rang LONG original avant les
seuils ; filtre après TOP5, sans remplacement. Pas de fit ou recalibration.
Dix tests passent ; filtre TOP10 reproduit,6286 signaux TOP5,5467 retenus
après anti-SL (signaux, pas trades). Deux replays en parallèle, aucune nouvelle
lecture SQL, fournisseur/LLM, ordre ou modification de production.
[Protocole et suivi](q051_b_top5_20261117.md).
Archives : `artifacts/research/us_q051_b_top5_vs_top10/20261117-v1/`.

<!-- Q051_B_TOP5_VS_TOP10_RESULTS_20261117 -->

# B seul / B + anti-SL10 — TOP5 contre TOP10

2021–1er octobre2026,4000$ continus, TOP10% Oracle inchangé, mêmes modèles et seuils calibrés. Seul le TOP LONG passe de10 à5, avant le filtre anti-SL et sans remplacement. SL5/open11, entrée J+1, mêmes frais/financement et portefeuille ; sans vol20/régime/B4/pause100.
Les deux TOP10 sont les archives validées, sans recalcul ni modification.

| Cas | Capital final | Rendement | DD max | Gagnants | Trades | SL première séance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B seul — TOP10 | 15894.14$ | +297.35% | -40.99% | 37.63% | 1419 | 152 |
| B + anti-SL10 — TOP10 | 16140.82$ | +303.52% | -34.98% | 38.13% | 1356 | 142 |
| B seul — TOP5 | 7199.54$ | +79.99% | -44.71% | 35.72% | 1201 | 152 |
| B + anti-SL10 — TOP5 | 5783.59$ | +44.59% | -50.45% | 36.30% | 1113 | 111 |

Revue des nouvelles détentions : ARITHMETIC_CONTROL_PASS_WITH_PRICE_OR_EVENT_RESERVES. Prix : 0 réserves ; labels première séance : 2/2310 écarts.
Intraday partiel/repli OHLC, univers contemporain, données et périodes déjà explorées ; recherche sans certification PIT ni parité live. Les labels gagnants écartés sont des occasions théoriques, pas des trades réellement exécutés. Aucun ordre ou changement de production.
Archives : `artifacts\research\us_q051_b_top5_vs_top10\20261117-v1`. Voir `comparison.csv`, `annual-comparison.csv`, `filter-diagnostics.csv`, `capital-comparison.png`.

<!-- Q051_B_SL10_VOL20_REGIME_STARTED_20261117 -->

### 2026-11-17 — B + anti-SL trajectoire dix séances : ajout volatilité 20 % + régime

Un nouveau replay TOP10 LONG est préparé sur 2021–1er octobre 2026, capital 4 000 $, avec les 8 992 signaux archivés SL10 identiques et les modèles/seuils annuels inchangés. Seuls ajouts : budget de volatilité portefeuille 20 % sur 60 séances antérieures et régime SPY J > 98 % SMA200 pour les entrées J+1. SL5/open11, position complète, plafond achats 1× et capacité margin 2× ; sans B4/DD ni pause100. Aucun ordre, téléchargement, accès SQL ou changement de production.

13 tests ciblés passés ; identité des signaux et du portefeuille de base vérifiée. Résultat économique en attente. Les quatre TOP5/TOP10 déjà validés restent immuables. La consolidation inclura les cinq courbes, les résultats annuels, le drawdown, les taux gagnants et le capital engagé. Limites : intraday partiel/repli OHLC et univers contemporain ; recherche rétrospective.

Protocole : `doc/ml/q051_b_sl10_vol20_regime_20261117.md`. Archives et suivi : `artifacts/research/us_q051_b_sl10_vol20_regime/20261117-v1`.

<!-- Q051_B_SL10_VOL20_REGIME_STOPPED_USER_20261117 -->
Nouvelle variante anti-SL10 + vol20/régime arrêtée à la demande de l’utilisateur avant extinction du PC. Quatre résultats TOP5/TOP10 terminés préservés ; reprise du nouveau replay depuis le début après archivage de son dossier partiel. Voir doc/ml/q051_b_sl10_vol20_regime_20261117.md et stop-receipt.json.

<!-- Q051_B_SL10_VOL20_REGIME_RESULTS_20261117 -->

# B + anti-SL10 avec volatilité 20 % et régime — TOP10

2021–1er octobre 2026, 4 000 $ continus. Modèles annuels et signaux SL10 TOP10 identiques ; aucun réentraînement ni changement de seuil. Seul ajout : covariance des 60 séances antérieures pour limiter les nouveaux achats à un budget annualisé de 20 %, et SPY J > 98 % de sa moyenne 200 séances pour autoriser une entrée J+1. Aucun filtre de rendement futur.
Portefeuille inchangé : risque 1,25 %, poids 20 %, 20 positions, minimum 50 $, plafond achats 1×, capacité margin 2×, position entière, SL5 %, sans TP/trailing, sortie open11, frais 8 pb par côté et financement 6,5 % annualisé. Sans B4/DD ni pause100.

| Cas | Capital final | Rendement | DD max | Gagnants | Trades |
| --- | ---: | ---: | ---: | ---: | ---: |
| B seul — TOP10 | 15894.14 $ | +297.35 % | -40.99 % | 37.63 % | 1419 |
| B + anti-SL10 — TOP10 | 16140.82 $ | +303.52 % | -34.98 % | 38.13 % | 1356 |
| B + anti-SL10 + vol20/régime — TOP10 | 3526.98 $ | -11.83 % | -37.36 % | 36.18 % | 1031 |
| B seul — TOP5 | 7199.54 $ | +79.99 % | -44.71 % | 35.72 % | 1201 |
| B + anti-SL10 — TOP5 | 5783.59 $ | +44.59 % | -50.45 % | 36.30 % | 1113 |

Revue des nouvelles détentions : ARITHMETIC_CONTROL_PASS_WITH_PRICE_OR_EVENT_RESERVES. Prix : 0 réserves ; labels première séance : 1/1029 écarts.
La volatilité cible n’est pas un plafond de drawdown. Les règles limitent les nouvelles entrées, sans liquider les positions existantes. Intraday partiel/repli OHLC, univers contemporain et prix révisés ; périodes déjà explorées, sans certification PIT ni parité live. Aucun changement de production.
Archives : `artifacts\research\us_q051_b_sl10_vol20_regime\20261117-v1` ; courbes, comparaison annuelle et reçus des décisions dans ce dossier.

<!-- Q051_B_SL10_DRAWDOWN_AUDIT_20261117 -->

# Audit de la baisse B + anti-SL10 TOP10 fin 2024 / début 2025

Drawdown intraday : -34.98 %, de 2024-11-11 20:40:00+00:00 à 2025-04-07 13:35:00+00:00.
Attribution distincte en clôture : 2024-11-06 → 2025-04-04, 12764.63 $ → 8414.42 $, soit -4350.20 $ (-34.08 %).
124 trades clôturés, 29.84 % gagnants ; 86 stops dont 14 pendant la séance d'entrée et 72 plus tard. 13 stops sur gap : -1830.47 $ de PnL total de ces trades, pas une attribution indépendante des autres pertes.
Exposition brute/capital moyenne intraday de la fenêtre : 90.19 %. Financement : 0.001558 $. Résidu de rapprochement des flux, marques et dividendes : 0.0000000000 $.

Le modèle anti-SL prédit un SL5 pendant la première séance seulement. Dix séances décrit son historique de features, pas dix séances protégées contre les stops. Il ne garantit ni une absence de gap après la première séance, ni un rendement positif à H10. Les scores sont des estimations non garanties.
La règle SL5 est un seuil de déclenchement ; une ouverture sous ce seuil est exécutée au cours disponible, donc une perte supérieure à 5 % est possible. Le portefeuille continue à prendre de nouvelles entrées : aucun B4/DD, régime ou budget de volatilité ne protège ce témoin.

Les PnL des trades clôturés ne sont pas la variation de capital : celle-ci inclut les positions détenues aux deux bornes. symbol-attribution.csv rapproche exactement les deux. Les secteurs sont ceux du référentiel contemporain, sans garantie historique PIT.
Les gaps de début de séance sont comparés aux ouvertures journalières et aux impressions 5 minutes disponibles ; les gaps intraday aux seules ouvertures des bougies 5 minutes correspondantes. Cela contrôle la cohérence interne, pas une confirmation indépendante par un autre fournisseur. Couverture intraday partielle, repli OHLC, prix révisés, aucune certification live.

## Comparaison sur la même fenêtre

| Cas | Variation de capital | DD clôture dans la fenêtre | Taux gagnant des sorties |
| --- | ---: | ---: | ---: |
| B seul TOP10 | -31.16 % | -38.25 % | 24.44 % |
| B + anti-SL10 TOP10 | -34.08 % | -34.08 % | 29.84 % |
| B + anti-SL10 + vol20/régime TOP10 | -24.58 % | -25.72 % | 29.73 % |
| SPY prix seuls | -14.51 % | -17.56 % | nan % |

Archives : `artifacts\research\us_q051_b_sl10_drawdown_audit\20261117-v2`.


## Répétition des pertes et détail du contrôle existant

ROAD subit sept sorties sur la fenêtre, dont cinq stops, pour -459,81 $ de PnL réalisé. AGYS, DECK et PRIM subissent chacun trois stops. La pause100 expérimentale n'est pas activée dans ce témoin.

Point de sémantique vérifié dans le contrôle natif `execution_engine/winner_live_risk.py::concentration_allowed` : le compteur de pertes consécutives utilise les différences de prix brutes, avant frais. Sur ROAD, le trade du 28 janvier au 11 février 2025 gagne 0,75 $ avant frais, mais perd 2,479 $ net. Il remet donc le compteur natif à zéro après les deux pertes précédentes. L'entrée du 12 février reste autorisée. Un contrôle diagnostique avec frais intégrés la refuserait ; aucun replay de ce changement ni correctif de production n'a été lancé. Ce point n'explique pas à lui seul la baisse et ne permet pas de soustraire les pertes suivantes à rendement constant.

La comptabilité de la fenêtre est rapprochée exactement : -4 350,20 $ dont les cinq premiers contributeurs AGYS, ROAD, MMYT, DECK et ARLO expliquent 50,67 % de la baisse nette. Selon les secteurs contemporains, Industrials et Consumer Cyclical contribuent respectivement -1 944,29 $ et -1 579,35 $. Ce classement ne prouve pas une corrélation historique ni un filtre prédictif.

Le témoin n'est protégé ni par B4/DD, ni par régime SPY, ni par budget de volatilité. La moyenne de l'exposition brute sur capital est 90,19 %, les frais de financement de la fenêtre sont de 0,00156 $ : l'endettement n'explique pas la baisse. Les stops, l'exposition persistante, les réentrées et le manque de trades gagnants dominent.

La comparaison avec SPY (-14,51 % sur les mêmes clôtures) montre un contexte de marché défavorable, mais la stratégie perd déjà du terrain quand SPY reste relativement stable en novembre-décembre 2024. Le marché n'explique donc pas tout ; la sélection et le parcours des titres amplifient la perte. Cette lecture est rétrospective et ne démontre pas un mécanisme d'anticipation.

La nouvelle variante vol20/régime est terminée : -24,58 % sur cette fenêtre, mais -11,83 % sur tout 2021–2026 avec DD intraday -37,36 %. La réduction de cette seule baisse ne suffit pas à valider cette variante.

<!-- Q051_B_SPY_SWITCH_STARTED_20261117 -->

## 2026-11-17 — B / B + anti-SL10 TOP10 : bascule SPY de la protection vol20 + régime

Six nouveaux replays autorisés sur 2021–1er octobre2026, capital4000$ continu : deux familles × moyenne SPY20/50/100. Seuils figés : deux clôtures sous98% de la moyenne pour activer, cinq clôtures au-dessus de101% pour désactiver ; état conservé entre les deux, calcul sur toutes les séances avec warmup2019, décision à J pour J+1. Protection active uniquement sur les nouvelles entrées : budget volatilité20%/covariance60 et filtre existant SPY>98% SMA200. Positions détenues : SL5/open11 inchangés. Aucun réentraînement ni réglage de production.

Prévol PASS : portefeuille de base et signaux strictement identiques, trois contrôles de causalité par préfixe, quatre témoins archivés validés arithmétiquement. Dix-sept tests ciblés passés, dont passage natif strictement identique quand la protection est inactive et vérification des confirmations, de la mémoire d'état et des cours futurs. Trois simulations simultanées au maximum. Aucun SQL, fournisseur/LLM ou ordre. Résultats économiques en attente ; six courbes, témoins, SPY, statistiques annuelles et basculements à consolider automatiquement. Années déjà explorées, intraday partiel/repli OHLC et univers contemporain : recherche rétrospective, pas validation indépendante.

Protocole : `doc/ml/q051_b_spy_switch_20261117.md`. Archives et suivi : `artifacts/research/us_q051_b_spy_switch/20261117-v1`.

<!-- Q051_B_SPY_SWITCH_RESULTS_20261117 -->

# B / B + anti-SL10 TOP10 — bascule SPY vol20 + régime

2021–1er octobre2026, 4000$ continus. Six nouveaux replays figés : deux familles × moyennes SPY20/50/100. Activation après deux clôtures SPY sous98% de la moyenne ; désactivation après cinq clôtures au-dessus de101%. Entre les seuils : état conservé. État calculé sur chaque séance, même sans candidat, depuis le warmup2019. Données arrêtées à J pour les nouvelles entrées J+1. Aucune liquidation des positions détenues.
En mode actif seulement : covariance60 séances/budget annualisé20% et filtre SPY>98% SMA200. Mode normal : approbation native inchangée. Modèles, signaux TOP179 Oracle→TOP10 LONG et veto anti-SL10 éventuel identiques. SL5/open11, sans TP/trailing, risque1,25%, poids20%, plafond achats1×/capacité margin2×, frais8pb/côté et financement6,5%. Sans B4/DD/pause100. Les quatre témoins sont archivés et non recalculés.

| Cas | Capital final | Rendement | DD intraday | Gagnants | Trades |
| --- | ---: | ---: | ---: | ---: | ---: |
| B sans protection | 15894.14$ | +297.35% | -40.99% | 37.63% | 1419 |
| B protection permanente | 3780.78$ | -5.48% | -41.91% | 35.69% | 1076 |
| B + anti-SL10 sans protection | 16140.82$ | +303.52% | -34.98% | 38.13% | 1356 |
| B + anti-SL10 protection permanente | 3526.98$ | -11.83% | -37.36% | 36.18% | 1031 |
| B bascule MA20 | 6414.84$ | +60.37% | -44.87% | 36.10% | 1227 |
| B bascule MA50 | 4436.18$ | +10.90% | -51.22% | 36.30% | 1190 |
| B bascule MA100 | 8080.68$ | +102.02% | -43.90% | 36.66% | 1203 |
| B + anti-SL10 bascule MA20 | 5419.72$ | +35.49% | -44.78% | 35.04% | 1170 |
| B + anti-SL10 bascule MA50 | 4767.51$ | +19.19% | -39.33% | 36.19% | 1166 |
| B + anti-SL10 bascule MA100 | 5510.46$ | +37.76% | -42.37% | 36.67% | 1140 |

Revue des nouvelles détentions : ARITHMETIC_CONTROL_PASS_WITH_PRICE_OR_EVENT_RESERVES, 0 réserves de prix, 6/7081 écarts de labels première séance.
Recherche rétrospective sur des années déjà explorées, intraday incomplet avec repli OHLC, univers contemporain et prix révisés. Un seuil retenu ici ne sera pas une validation indépendante. Aucun modèle réentraîné, accès SQL, appel fournisseur/LLM, ordre ou changement de production.
Les comparaisons dans la baisse utilisent la même fenêtre clôture6novembre2024–4avril2025 ; elles ne remplacent pas le DD intraday global. La volatilité cible20% ne plafonne pas le DD. Lire les résultats annuels et les basculements avant toute conclusion.
Archives : `artifacts\research\us_q051_b_spy_switch\20261117-v1`.

<!-- Q051_B_MARKET_WARNING_AUDIT_20261117 -->

# B / B + anti-SL10 — audit des alertes de marché et de stratégie

17 novembre 2026. Audit terminé, sans nouveau replay, entraînement, SQL, fournisseur/LLM, ordre ou changement de production.

## Pourquoi le rendement et le DD se dégradent

La bascule SPY a été appliquée à toutes les séances de 2021 au 1er octobre2026, pas à une fenêtre choisie après observation. Pour MA50, elle reste active sur 371/1443 séances (25,71%), dont 66,93% des séances2022 et 30% de celles de2025. Pour MA20/100, les parts2022 sont62,15/80,48%.
En2022, B+anti-SL10 sans protection gagne48,60%, contre -5,49/-11,72/-14,96% pour les bascules20/50/100. La stratégie LONG sélectionnée peut gagner pendant que SPY est baissier ; un filtre de marché coupe alors aussi ses gagnants. En2023 et2026, les rebonds sont également moins capturés.
Les reçus natifs confirment le mécanisme : pour SL10/MA50 en2022, 60 des86 décisions de budget de volatilité actif aboutissent à zéro action (69,77%). Il s’agit des vérifications actives enregistrées, pas de69,77% de tous les signaux Oracle. Les contraintes de portefeuille changent aussi les autres achats et le chemin du capital.
Le DD maximal se déplace : SL10/MA50 descend de son sommet du16février2021 au9août2022 (-39,33%), alors que le témoin a son DD maximal du11novembre2024 au7avril2025 (-34,98%). Réduire une baisse donnée ne suffit pas à réduire le DD maximal de toute la stratégie. Aucun achat nouveau n’est garanti gagnant, aucune position détenue n’est liquidée par ce commutateur.

## Données et règles contrôlées avant l’entrée

Dix mesures individuelles et deux conjonctions figées, sans recherche de seuil : SPY/SMA50 et200 ; rendement SPY20 ; volatilité SPY20 au-dessus de sa médiane126 ; part de l’univers au-dessus de SMA50<40% ; part du TOP179 Oracle avec rendement passé20 positif<50% ; momentum médian Oracle20 inférieur au SPY ; profit factor des20 dernières clôtures connues<1 ; rendement passé20 du compte<-5% ; DD du compte sur63séances>10% ; SPY<SMA50 ET PF20<1 ; pool Oracle faible ET compte<-5% sur20.
Features arrêtées à la clôture du signal J et reliées aux vrais reçus d’entrée J+1. Aucune sortie future dans la santé du compte. Égalités de préfixes : trois pour les prix et six pour la santé des comptes ; quatre tests passent, dont ordre stable de clôtures simultanées. Les cas sans données restent inconnus. Les pools sont les179 candidats causaux initiaux, avant toute qualification future.
L’audit historique du25octobre2026 sur un ancien TOP20/H20 n’avait déjà validé aucun avertissement transversal. Le présent audit vérifie les règles sur les nouveaux comptes B/H10/TOP10 exacts ; il ne constitue pas une nouvelle source indépendante d’alpha.

## Alertes sur la fenêtre demandée

Fenêtre cible des entrées : 1ernovembre2024–30juin2025. Les dates suivantes sont les premières occurrences dans cette fenêtre, pas des seuils choisis après observation : PF20 du compte SL10 faible dès8novembre ; compte en baisse20<-5% dès5décembre ; univers breadth50<40% et SPY<SMA50 dès18décembre ; SPY<SMA200 seulement10mars2025. Ces premières occurrences peuvent être brèves, et ne garantissent pas une alerte continue.
Le pool Oracle faible apparaît dès le début de la fenêtre et le5décembre se combine avec la faiblesse du compte. Il se manifeste aussi pendant des périodes profitables : ce n’est pas un détecteur spécifique de la crise2024/25.

## Compromis pertes/gains — B + anti-SL10

Statistiques sur les trades effectivement acceptés, classés par date d’entrée, avec maturité H10 commune connue au1eroctobre2026. PnL net des frais par trade ; financement non artificiellement affecté aux lots. Ce ne sont pas les rendements d’un portefeuille après filtrage.

| Alerte | Trades signalés dans la fenêtre | Pertes ciblées dans la fenêtre | Gains aussi ciblés dans la fenêtre | Gains ciblés hors fenêtre |
| --- | ---: | ---: | ---: | ---: |
| SPY sous SMA50 | 44 | 27.05% | 23.18% | 29.25% |
| Univers : moins de40% au-dessus SMA50 | 43 | 29.74% | 23.91% | 22.48% |
| Oracle : moins de50% positifs sur20séances | 92 | 71.28% | 41.86% | 59.47% |
| PF20 du compte <1 | 122 | 81.58% | 69.70% | 43.24% |
| Compte : rendement20 <-5% | 65 | 46.46% | 29.77% | 13.40% |
| Oracle faible ET compte faible | 56 | 43.55% | 24.45% | 12.26% |

Le signal Oracle faible seul distingue mieux les pertes de cette fenêtre que SPY, mais il toucherait59,47% des gains effectivement réalisés hors fenêtre. Les trades ainsi signalés hors fenêtre totalisent +10903,20$ sur ce compte. Ce chiffre mesure des opportunités du témoin, pas le capital qu’un replay filtré perdrait exactement.
La conjonction Oracle faible ET compte faible est plus ciblée : elle touche43,55% de la masse des pertes de la fenêtre et24,45% de ses gains ; hors fenêtre,9,90% des pertes et12,26% des gains. Ses trades signalés hors fenêtre restent rentables (+2714,18$ cumulés). Leur rendement net moyen est supérieur de1,18point à celui des autres trades hors fenêtre ; un veto automatique n’est donc pas validé.
Les signes annuels s’inversent. Par exemple, Oracle faible signalé−autre sur SL10 : +1,57point2022, -2,59en2023, +1,14en2024, -1,64en2025, +1,15en2026. La faiblesse peut précéder la continuation de la baisse OU un rebond profitable. Les tableaux annuels détaillés sont conservés, sans choisir le sens du filtre après coup.

## Macro et périmètre

VIX/VIX9D/VIX3M/VXN/MOVE/taux10ans sont présents dans une archive locale pour163 dates de la fenêtre. Ces lignes ont été créées en juillet2026 ; la disponibilité et le vintage exacts pour une décision2024/25 ne sont pas qualifiés ici. Elles ne sont pas présentées comme des snapshots disponibles à l’époque et ne participent pas aux règles principales. Voir macro-inventory.json. Les prix SPY/univers sont également des historiques rétrospectifs révisés, pas une certification PIT.
IWM, QQQ, RSP et les ETF de crédit ne sont pas dans la matrice figée commune à ces comptes. Aucune série nouvelle n’a été téléchargée ou inventée. Les news, options et consensus d’aujourd’hui ne sont pas rétroprojetés en2024.

## Conclusion

**Aucun indicateur audité ne valide simultanément une bonne détection de la fenêtre2024/25 et un faible coût hors de cette fenêtre.** Les mesures du pool Oracle et de la santé réelle du compte sont plus pertinentes à examiner que SPY seul, mais les observations ne justifient pas encore une règle de trading.
Un éventuel prochain replay pourrait évaluer une réduction partielle des nouvelles entrées sur la conjonction pool faible/compte faible, plutôt qu’un arrêt complet ou un budget covariance20% très contraignant. Ce serait une hypothèse supplémentaire à tester, sans promesse d’amélioration et sans seuil choisi pour épouser la période défavorable. Aucun replay de ce type n’a été lancé.

Les fichiers warning-diagnostics.csv et warning-calendar.csv séparent fenêtre cible, reste, années et données inconnues. budget-impact-by-year.csv, switch-episodes.csv et switch-max-dd-dates.csv expliquent les six simulations existantes. Ne pas soustraire des PnL de trades pour annoncer un rendement ou DD alternatif : la réallocation et le chemin du capital nécessitent un replay complet.
Limites : période choisie après observation, douze règles examinées, années déjà vues, dépendances titres/dates, univers/secteurs contemporains, intraday incomplet avec repli OHLC, échantillon de trades acceptés conditionné par le capital du témoin. Aucun holdout ou avantage causal indépendant établi.

Archives : `artifacts\research\us_q051_b_market_warning_audit\20261117-v2`.


## Audit complémentaire des sorties de protection

La sortie n'avait pas été validée séparément : règle figée de cinq clôtures SPY au-dessus de101% de MA20/50/100. Audit a posteriori uniquement, pas de nouveaux seuils ni de replay. Les résultats20 séances suivants utilisent les clôtures SPY et les capitaux des témoins B/SL10 sans protection, pas le profit causal d'une reprise du compte protégé. Échantillons faibles et dates corrélées entre moyennes.

| Moyenne | Désactivations | SPY positif20séances après | Témoin B positif20 après | Témoin SL10 positif20 après | Retour en protection sous20séances |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 | 16 | 9/16 | 10/16 | 9/16 | 4 |
| 50 | 11 | 7/11 | 6/11 | 7/11 | 2 |
| 100 | 6 | 4/6 | 5/6 | 5/6 | 1 |

Référence descriptive : sur toutes les 1423 dates communes mûres2021–2026, SPY est positif20séances plus tard dans 65.99% des cas. Les occurrences ne sont pas indépendantes ; ce n'est pas un test statistique apparié.

Exemple de fausse reprise : OFF MA50 au signal20février2025, puis SPY -7,35% sur20séances, B -13,07% et SL10 -8,66% sur leurs comptes témoins. Réactivation8séances plus tard le4mars. Reprises postérieures : OFF MA20 le30avril (+6,40% SPY20), MA50 le13mai (+2,47%), MA100 le16mai (+1,43%). Ces exemples sont constatés après coup, sans détecteur permettant de les distinguer à l'avance. Aucun signe de sortie fiable confirmé.

<!-- Q051_WINRATE_RECOVERY_AUDIT_20261117 -->

# Taux de réussite internes et reprise du compte — audit activation/sortie

17 novembre2026. Audit de cinq cohortes : pool Oracle TOP179, sélections B TOP10, sélections B+anti-SL TOP10, trades acceptés des comptes témoins B et B+anti-SL. Aucun nouveau replay, fit, SQL, fournisseur/LLM, ordre ou changement de production.

## Définition précise du taux gagnant

Oracle détecte une amplitude ; le taux mesuré ici est la rentabilité LONG de ses sélections avec SL5/open11 et frais8pb/côté, pas la précision de son amplitude. Pour les sélections, les labels qualifiés déjà archivés sont utilisés ; ils sont théoriques et ne sont pas tous des trades réellement finançables. Les trades effectivement acceptés sont une cohorte différente.
Tous les résultats attendent la maturité commune J+11 (ouverture11 de détention après entréeJ+1), y compris les stops précoces. Cela évite de faire baisser artificiellement le taux récent en comptant les perdants rapides avant les gagnants encore en cours. Les inconnus ne sont ni des pertes ni des gagnants. Certaines fins d’année manquent dans les archives de labels : des fenêtres, notamment janvier, restent non qualifiées.
Taux récent :20 séances de maturité. Référence :120 séances de maturité précédentes, sans recouvrement avec les20récentes. Couverture de labels≥80%, minimum40 labels récents/160 de référence pour les sélections ;20/80 pour les trades réellement acceptés. Fenêtre complète140séances, warmup exclu. Les observations peuvent partager un titre et des horizons chevauchants.

## Règle de taux figée, sans recherche de seuil

Activation : taux récent inférieur de5points à la référence, trois clôtures consécutives. La référence est figée lors de cette activation. Désactivation : taux récent revenu à référence figée moins2points, cinq clôtures consécutives. Une référence qui baisserait continuellement pendant la crise pourrait annoncer une fausse reprise ; elle reste donc fixe jusqu’à la sortie.
Les dates sont des signaux de clôtureJ pour application possibleJ+1. Préfixes reconstruits :15 égalités de taux et15 d’états, trois tests passent. Il s’agit d’un audit de conditions, pas d’un replay de portefeuille appliquant cette protection.

## Résultat sur la baisse ciblée

| Cohorte de sélections | Activation interne | Désactivation interne |
| --- | --- | --- |
| Oracle TOP179 | 6janvier2025 | 16mai2025 |
| Per-symbol B TOP10 | 24décembre2024 | 16mai2025 |
| Per-symbol B+anti-SL TOP10 | 20décembre2024 | 12juin2025 |

Ces alertes sont plus tardives que les premières pertes de novembre. La maturité H10 impose un délai ; elles pourraient réagir à la dégradation, pas l’anticiper totalement.
Après la désactivation B du16mai, le compte témoin SL10 sans protection gagne6,24% sur les20séances suivantes, mais recule temporairement jusqu’à4,64% sous son niveau de ce jour. Après la désactivation SL10 du12juin, ce témoin gagne7,28% à20séances. Une reprise finale positive n’exclut pas une baisse intermédiaire.

## Fiabilité descriptive sur toutes les années

Résultat mesuré : hausse du capital du témoin SL10 non protégé20séances après le signal OFF. Ce n’est pas un taux de trades gagnants ni le rendement causal d’un compte qui aurait effectivement repris à ces dates.

| Détecteur | Sorties | Témoin positif20 après | Contrôle sans fenêtres chevauchantes |
| --- | ---: | ---: | ---: |
| ORACLE179 | 12 | 8/12 (66.67%) | 8/12 |
| PER_B10 | 13 | 10/13 (76.92%) | 9/12 |
| PER_SL10 | 15 | 11/15 (73.33%) | 10/14 |
| TRADED_B | 6 | 4/6 (66.67%) | 4/6 |
| TRADED_SL10 | 7 | 3/7 (42.86%) | 3/7 |

Pour comparaison descriptive, le témoin SL10 est positif20séances plus tard dans56,99% des1423dates mûres de toute la période. Les sorties per-symbol B donnent10/13positives (76,92%), mais l’intervalle Wilson approximatif95% s’étend de49,74% à91,82%, avant même de corriger les dépendances temporelles. Échantillon insuffisant, années déjà vues, plusieurs indicateurs examinés : pas de fiabilité prédictive établie.
Les faux signaux existent : sortie B le16juin2022 suivie de-6,23% du témoin SL10 sur20séances, creux intermédiaire-8,94%. Sortie SL10 le20août2026 suivie de-4,83%. Les bons cas ne suffisent pas à garantir le déclencheur.

## Activation : un avantage encore faible

Le régime dégradé issu du taux per-symbol B signale, sur les trades SL10 évaluables de toutes les années, un rendement net unitaire inférieur de0,82point à celui des autres trades. Hors de la fenêtre novembre2024–juin2025, cet écart reste seulement-0,52point. Mais il concernerait47,58% des gains effectivement réalisés hors fenêtre : ce n’est pas une justification d’arrêt complet. Le taux des seuls trades du compte a encore moins de support et peut rester longtemps en protection.

## Reprise du compte supérieure à5% sur20séances

Condition testée : cinq clôtures consécutives avec rendement20>+5%, après les activations SPY50 existantes. Un compte protégé peut rester presque à plat ; attendre son propre +5% est tardif et peut se bloquer si aucune position n’est détenue. Un compte témoin virtuel indépendant continue la stratégie et évite ce cercle. En backtest, les comptes B/SL10 sans protection déjà calculés remplissent ce rôle ; ce sont des simulations, aucun ordre supplémentaire.
En2025, le témoin B confirme+5% le8mai, et le témoin SL10 le19mai. Le compte protégé SL10/MA50 ne le confirme que le12juin. Le signal19mai du témoin SL10 est suivi de+5,54% sur20séances dans ce même compte témoin.
Après dédoublonnage des reprises communes à plusieurs activations SPY, la condition+5% du témoin SL10 donne7reprises positives à20séances sur10dates distinctes (70%). Le critère tiré du compte réellement protégé donne5/8. Cohortes petites, activations SPY préexistantes, pas un test indépendant ou directement comparable aux dates OFF des taux.
Revenir au taux observé juste avant une protection déjà déclenchée tard peut être trop facile : après ON SPY du4mars2025, le taux B antérieur n’était que20,2%; son retour à ce faible niveau donnerait31mars, avant une nouvelle chute. La référence120 antérieure figée est plus exigeante. Aucun seuil n’a été optimisé pour éviter cet exemple.

## Conclusion

**Les taux de réussite per-symbol mûrs et la reprise d’un compte témoin virtuel sont des candidats plus encourageants pour la sortie que le seul seuil SPY. Ils ne sont pas encore validés comme fiables.** Pour l’activation, le signal du taux apparaît après une partie de la baisse et touche encore beaucoup de gains hors période. L’effet économique sur rendement/DD exige un replay dédié, non réalisé ici.
Ne pas confondre AUC des modèles, taux LONG profitable de sélections, taux gagnant des trades réellement acceptés, et fréquence de reprise positive du capital. La réussite d’amplitude Oracle n’est pas une réussite directionnelle.

Archives : `artifacts\research\us_q051_winrate_recovery_audit\20261117-v1`. Voir cohort-coverage.csv, recovery-summary.csv, activation-trade-diagnostics.csv, on-off-future-shadow-diagnostics.csv, account-return20-plus5-recovery.csv et les timelines.
Limites héritées : rétrospectif, univers contemporain, labels journaliers qualifiés parfois manquants, intraday partiel avec repliOHLC, aucun holdout nouveau ni parité live.

<!-- Q051_INTERNAL_HALF_PROTECTION_STARTED_20261117 -->

## 2026-11-17 — B / B + anti-SL TOP10 : protection interne, demi-taille des nouveaux achats

Quatre replays autorisés, 2021–1er octobre2026, capital4000$ continu : B et B+anti-SL, sortie par taux ou par compte témoin virtuel. Déclencheur commun aux deux familles : taux LONG profitable des sélections B TOP10 avant anti-SL, vingt séances mûres contre les120précédentes ; activation après baisse>5points pendant3clôtures. Sortie A : retour à référence figée moins2points pendant5clôtures ; sortie B : témoin continu de la famille>+5% sur20séances pendant5clôtures.

Protection : moitié entière de la quantité approuvée nativement, puis revalidation native. Positions détenues SL5/open11 inchangées, sans TP/trailing. Pas de paquet SPY/vol20/B4/DD/pause100 supplémentaire. Modèles, signaux, risque de base, frais et financement inchangés. Les labels manquants restent inconnus, warmup qualifié en août2021 ; aucune protection inventée avant.

Prévol PASS : portefeuille/signaux identiques,12contrôles de causalité par préfixe et2équivalences de la règle RATE avec l’audit. Dix tests ciblés passent, dont entrée native divisée une seule fois, limites et SL conservés, passage désactivé strictement identique et indépendance du mode RATE par rapport au choix de témoin. Quatre simulations parallèles au maximum. Aucun SQL, téléchargement, LLM, ordre ou changement de production. Résultats économiques en attente ; consolidation automatique des courbes, rendement/DD, taux gagnant, capital engagé, années, basculements et fenêtres de baisse. Recherche rétrospective, pas validation indépendante.

Protocole : `doc/ml/q051_internal_protection_20261117.md`. Archives et suivi : `artifacts/research/us_q051_internal_protection/20261117-v1`.

<!-- Q051_INTERNAL_HALF_PROTECTION_RESULTS_20261117 -->

# B / B + anti-SL TOP10 — protection interne, nouvelles entrées à demi-taille

2021–1er octobre2026,4000$ continus. Quatre replays natifs. Déclencheur commun : taux LONG profitable du TOP10 per-symbol B avant anti-SL, 20 séances mûres contre les120précédentes. Baisse>5points pendant3clôtures pour activer. Sortie A : retour à référence figée moins2points pendant5clôtures. Sortie B : compte témoin virtuel de la famille >+5% sur20séances pendant5clôtures. Décisions àJ pourJ+1 ; étiquettes connues à maturité complèteopen11. Taux inconnu : pas de nouvelle activation ; état existant conservé.
Protection : floor(quantité approuvée native/2), puis revalidation native ; minimums et quantités entières conservés. Elle ne divise pas nécessairement l’exposition globale par deux : positions existantes, candidats suivants et capital disponible restent dans le moteur. Positions détenues : SL5/open11 inchangés. Sans TP/trailing, sans SPY/vol20/B4/DD/pause100 supplémentaires. Modèles/signaux/risque de base, frais et financement identiques aux témoins.

| Cas | Capital final | Rendement | DD intraday | Gagnants | Trades | Capital engagé moyen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B témoin | 15894.14$ | +297.35% | -40.99% | 37.63% | 1419 | 6401.43$ |
| B + anti-SL témoin | 16140.82$ | +303.52% | -34.98% | 38.13% | 1356 | 7069.05$ |
| B — demi-taille / sortie taux | 8489.41$ | +112.24% | -38.00% | 35.65% | 1742 | 4524.90$ |
| B — demi-taille / sortie témoin+5% | 10315.79$ | +157.89% | -33.96% | 34.72% | 1754 | 4646.06$ |
| B + anti-SL — demi-taille / sortie taux | 8678.67$ | +116.97% | -40.43% | 36.59% | 1607 | 4144.02$ |
| B + anti-SL — demi-taille / sortie témoin+5% | 6606.19$ | +65.15% | -42.67% | 35.64% | 1574 | 3557.28$ |

Revue : ARITHMETIC_CONTROL_PASS_WITH_PRICE_OR_EVENT_RESERVES. Réserves prix 0, écarts de labels première séance 4/6664.
Les deux témoins continus existaient avant ce test et servent aussi de comptes virtuels pour la sortie B ; leurs cours/capitaux futurs ne sont jamais lus à une décisionJ. Les labels de fin d’année manquants restent inconnus ; le warmup qualifié débute en août2021, sans inventer une protection sur le début2021. Les taux sont des proportions de LONG profitables parmi les sélections, pas la précision d’amplitude Oracle ni l’AUC du modèle.
Recherche rétrospective sur années déjà explorées, univers contemporain et prix révisés ; intraday partiel avec repli OHLC. Aucun nouvel entraînement, label, SQL, fournisseur/LLM, ordre ou changement de production ; pas de holdout neuf ou de parité live.
Archives : `artifacts\research\us_q051_internal_protection\20261117-v1`. Voir comparaisons annuelles, fenêtres de baisse, basculements et reçus de dimensionnement.

<!-- ORACLE_B_ANTI_SL_NATIVE_20261118 -->

# B + anti-SL témoin — support natif entraînement / filtre automatique

18 novembre 2026. Raccordement demandé, sans nouvelle mesure de performance. Pipeline T1 propose **Ajouter le filtre anti-SL — trajectoire dix séances**, coché par défaut pour le bundle Oracle H10 + per-symbol B29, avec possibilité de décocher. L’entraînement archive une tête mutualisée à 44 variables (B29 + 15 résumés J−9..J), cible SL5 première séance, pool TOP10 % Oracle OOF causal, fit/calibration annuels et seuil Q90 de calibration. Les années sans tête qualifiée sont documentées ; zéro tête entraînable fait échouer le batch.

ML Predict persiste les risques et empreintes dans `oracle_path_anti_sl_predictions`. Les lecteurs natifs, le classement personnalisé du backtest et Q051 PAPER détectent automatiquement la tête et appliquent le veto après le TOP LONG, sans remplissage. Absence de tête pour une année / variables insuffisantes : abstention explicite avec maintien du candidat B, conformément à la recherche ; poids/manifeste déclaré manquant ou corrompu et scores non persistés : erreur. Les batchs sans anti-SL gardent leur comportement. Les routes options/GPT d’amplitude seules refusent ce nouveau contrat pour ne pas contourner son classement LONG.

La case per-symbol du backtest reste activée pour un batch anti-SL. Risque, seuil, statut et exclusions sont visibles. Les protections Winner ne sont pas remplacées par la tête. La cible entraînée reste SL5 première séance ; modifier SL/entrée change l’interprétation. L’horizon des variables passées ne correspond pas à dix séances futures de protection.

Tests : apprentissage LightGBM/Platt et labels synthétiques, parité avec le protocole de recherche, causalité, OOF, calibration Q90, seuils/empreintes corrompus, transaction et relecture SQLite en lecture seule, absence de remplacement, re-classement personnalisé/PAPER, commande T1 et interface. Régressions Oracle/B/risque/sélection/options/LLM contrôlées. Un test annexe TLS (`test_verified_tls_cannot_be_disabled`) rencontre une PermissionError sur le canal de journalisation SSL de l’environnement Windows ; aucune désactivation TLS ou modification de ce contrôle.

Aucun entraînement sur les données réelles, appel fournisseur/LLM, ordre, changement de config.yaml ou de compte effectué. Le profil PAPER courant reste TOP5 / vol20 + régime : l’ajout automatique du veto n’en fait pas le témoin TOP10 sans protections. Pas d’import automatique des poids de recherche, ni de nouvelle revendication de rentabilité ou de parité live. Guide : `doc/ml/oracle_path_anti_sl_pipeline_20261118.md`.

## 18 novembre 2026 — profil IHM B + anti-SL témoin par défaut

La liste des profils du backtest ajoute **B + anti-SL témoin**, désormais sélectionné par défaut. Même portefeuille B TOP10 : TOP10 % Oracle H10 → TOP10 LONG B29, score>0,50/AUC≥0,50, puis veto anti-SL sans remplacement, SL5/open11, sans TP/trailing/renforcement, vol20/régime/B4/DD/facteurs/corrélation/secteurs désactivés, plafond achats1×/capacité margin2×. Le profil exige un batch H10/B29 avec tête anti-SL native entraînée ; il ne fabrique pas le modèle ni ses scores. La réapplication restaure aussi TOP et seuils, sans changer le modèle ni les dates. Les anciens profils restent sélectionnables et les modifications manuelles sont conservées après l’initialisation du nouveau défaut.

La fenêtre de comparaison présente huit courbes avec le cas archivé SL10 de `artifacts/research/us_q051_b_early_sl/20261116-v1` : 16 140,82 $, +303,52 %, DD intraday−34,98 %, taux gagnant38,13 %, 1356trades. Courbe quotidienne et capital final recoupés, validation du pool OOF et sélection sans remplacement, revue arithmétique avec réserve explicitée : 1écart de label sur1354trades qualifiés pour ce cas. Aucun nouveau replay ou entraînement, aucune nouvelle validation hors échantillon. Ce profil témoin n’active pas la protection interne à demi-taille.

90tests ciblés passent, dont interface complète, réapplication, migration du défaut, refus des modèles incompatibles et présence effective de la huitième courbe. Aperçu vérifié : `artifacts/ui_checks/b_anti_sl_profiles_20261118.png`. Aucun changement de production, SQL, compte ou ordre.

<!-- Q051_INTERNAL_LIQUIDATION_RESULTS_20261118 -->

# B / B + anti-SL — liquidation puis vol20 + régime

2021–1er octobre2026, 4000$ continus, deux témoins rejoués identiques aux archives. Activation/reprise figées comme les tests demi-taille ; liquidation à l’ouverture suivante, puis vol20/covariance60 et filtre SPY>98%SMA200 seulement en protection. À OFF : retour aux règles habituelles. Rachat à la même ouverture possible après liquidation si les limites passent.

| Cas | Capital final | Rendement | DD intraday | Gagnants | Trades | Engagé moyen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B témoin | 15894.14$ | +297.35% | -40.99% | 37.63% | 1419 | 6401.43$ |
| B + anti-SL témoin | 16140.82$ | +303.52% | -34.98% | 38.13% | 1356 | 7069.05$ |
| B — liquidation / vol20+régime / sortie taux | 6196.90$ | +54.92% | -48.00% | 37.81% | 1251 | 2766.33$ |
| B — liquidation / vol20+régime / sortie témoin+5% | 8190.38$ | +104.76% | -39.12% | 36.37% | 1284 | 3224.83$ |
| B + anti-SL — liquidation / vol20+régime / sortie taux | 7933.75$ | +98.34% | -44.81% | 37.35% | 1178 | 3306.87$ |
| B + anti-SL — liquidation / vol20+régime / sortie témoin+5% | 7667.96$ | +91.70% | -42.19% | 36.48% | 1198 | 3260.23$ |

Revue : ARITHMETIC_CONTROL_PASS_WITH_PRICE_OR_EVENT_RESERVES. Réserves prix 0 ; écarts de labels 6/7667.
Frais et financement natifs, capital partagé, quantités entières, SL5/open11 et mêmes signaux. Aucun appel fournisseur/LLM, entraînement, SQL ou ordre réel ; pas de changement de production. Historique déjà exploré, univers contemporain, prix révisés et intraday incomplet/repli OHLC : résultat exploratoire.
Archives : `artifacts\research\us_q051_internal_liquidation\20261118-v1`.

Revue finale : deux témoins reproduits ; `liquidation-validation.json` PASS pour les 14/13/14/15 liquidations à l’ouverture officielle suivant ON, quantités et frais natifs rapprochés des trades. SPY et covariance consultés uniquement en protection, sans donnée future ni augmentation de la taille approuvée. Le DD maximal des quatre variantes nouvelles tombe en2022 (14juillet,24janvier,15juillet,3novembre), contre7avril2025 pour les témoins. Le DD de la fenêtre novembre2024–juin2025 baisse, mais cela ne suffit pas à améliorer le compromis global : quatre rendements fortement réduits et trois DD globaux aggravés. Réserve de label identique BIDU26février2021 dans les six cas. Aucun seuil réoptimisé ni déploiement.

Contrôle des phases : première activation10août2021, aucune différence avec les témoins jusque-là, première liquidation11août2021. Le24décembre2024 était un épisode ultérieur.3266sélections OFF sans veto supplémentaire, aucun budget vol20 en OFF ; les différences de capital/positions/historique persistent. Réactivations communes28octobre2025,24février2026,17juin2026, et épisodes additionnels SHADOW. En2026, B_SHADOW reprend+64,49% contre+66,61% pour le témoin mais avec environ moitié moins de capital initial ; les deux variantes anti-SL restent réellement plus faibles en pourcentage. Archives complémentaires : `phase-validation.json`, `post-off-normalized.png`, `protection-2026-summary.csv`, `post-mid2025-transitions.csv`. Aucun nouveau replay ou réglage modifié pour cet audit.

<!-- Q051_PROTECTION_FEATURES_SENTINELS_20261118 -->

# B / B + anti-SL — audit des indicateurs et titres sentinelles pour activer/désactiver la protection

18novembre2026. Audit rétrospectif2021–septembre2026, sans nouveau replay économique. Variables Oracle173, B29/anti-SL44, distributions univers/TOP179/B10/anti-SL10, marché/SPY, taux mûrs d’amplitude et LONG, fréquence distincte deSL première séance, probabilités/AUC, risques/veto anti-SL et comptes témoins virtuels. 1815mesures de base,5581colonnes après scores/distributions/variations/moyennes ; mesures très corrélées, pas autant de sources indépendantes.

Sentinelles :1759titres admissibles,8indicateurs,2cibles =28144tests. Sélection uniquement2021–2022 puis paniers5/10figés. AUC d’alerte du panier10 :0,85/0,85 sur les années de sélection, puis0,49 en2023,0,55 en2024,0,31 en2025,0,33 en2026. Panier10 de reprise :0,66/0,35/0,53/0,62 sur2023–2026. Pas de liste de titres fidèles confirmée, pas d’inversion du sens après lecture des mauvaises années.

Cible principale : risque de baisse>5%du compte témoin anti-SL dans les20clôtures suivantes ; reprise =rendement20positif sans ce passage sous−5%. Ce ne sont ni des labels directionnels par titre ni un DD intraday. Taux LONG utilisés seulement àJ+11 ; SL première séance àJ+2 séparément ; données inconnues conservées. Découverte2021, confirmation2022, calibration2023, nomination2024 purgée des diagnostics connus seulement2025, évaluation2025–2026. Historique déjà exploré : aucun nouveau holdout indépendant.

Six combinaisons de niveaux bruts ne déclenchent jamais après2023 : décalage de distribution/calibration. Quatre combinaisons de rangs passés253séances avec confirmation supplémentaire2023 ne passent pas la nomination2024 ; AUC combinée2025–2026 proche0,50. Une première analyse relative ayant retenu un compteur de couverture est exclue ; reprise qualifiée sans variables de disponibilité. Sensibilité macro :120colonnes supplémentaires à partir de VIX/VIX9D/VIX3M/VXN/MOVE/taux10ans, historique SQL1696dates2020–octobre2026, versions historiques non certifiées. Quatre règles supplémentaires, aucun candidat nommé. Contrôle final des14règles sur la nomination2024 purgée : zéro succès. Sensibilité5/10séances à variables/sens figés et comparaison des anciens basculements archivées.

La combinaison relative illustrative manque la baisse fin2024–avril2025 puis se réactive9juillet2025. Les sentinelles ne corrigent pas ce calendrier. L’ancien contrôleur peut sortir sur une reprise positive mais trop tard ; quelques sorties positives ne suffisent pas à qualifier le rendement/DD.

Inventaire SQL38tables en lecture seule : historiquesSEC significatifs présents (106836lignes/5720symboles avec disponibilité2020–octobre2026), mais signal fondamental dédié non testé avant qualification accession/versions/unités/prix ; options/borrow/documents observés surtout depuis septembre2026, consensus sans plage globale prouvée dans cet audit (requête bornée échouée), news/sentiment non assimilés à un historique PIT certifié. Ni absence de donnéesSEC ni pouvoir prédictif des tables brutes supposés. L’ancien inventaire macro partiel163dates est corrigé par le complémentSQL.

Conclusion : **pas de combinaison suffisamment fiable trouvée pour remplacer le contrôleur, pas d’impossibilité générale démontrée**. Pas de nouveau seuil retenu pour expliquer uniquement2024/25.15tests ciblés passent, contrôles de préfixe et empreintes archivés. Aucun entraînementOracle/per-symbol, téléchargement, appelLLM, écritureSQL, ordre ou changement de production. Les témoins sources conservent leurs limites de prix révisés, univers contemporain et intraday partiel/repliOHLC.

Rapport : `doc/ml/q051_protection_feature_audit_20261118.md`. Archives : `artifacts/research/us_q051_protection_feature_audit/20261118-v1`, dont `sentinel-stability.png`, `warning-timing-diagnostic.png`, `nomination-2024-purged.csv` et `final-audit-status.json`.

<!-- B_ANTI_SL_PAPER_CONFIG_20261118 -->

# B / B + anti-SL témoin — profil quotidien PAPER et interrupteur de veto

18novembre2026, raccordement demandé par l’utilisateur au batch `model-factory-20261118172104-2f6a31`, encore en entraînement. `us_pipeline.b_anti_sl_reference.enabled=true`, ancien `q051_vol20_regime.enabled=false`. `apply_anti_sl=true` choisit `q051_b_anti_sl_witness_v1` ; false choisit `q051_b_witness_v1`. Deux profils statiques distincts ; choix figé dans la sélection et transmis aux étapes10/11/12 de chaque compte, sans conversion des campagnes déjà ouvertes. Pas d’ajout de filtre options/GPT.

TOP10%OracleH10 → TOP10LONG B29, score>0,50/AUC calibration≥0,50, puis veto optionnel sans remplacement. Position complète, entréeJ+1sans confirmation5m, SL5/open11, sans TP/trailing/renforcement. Risque archivé1,25%, poids20%,20positions, minimum50$, plafond achats1×/capacitémargin2×. Sans budget vol20, régimeSPY, B4/DD, facteurs/corrélation/secteurs ; contrôles compte, capacité, prixJ, réservations, verrous et protections broker conservés. Le contexte B n’exige plus de SPY ni de covariance inutilisés.

Nouveaux profils dérivés de la configuration de rechercheSL10, empreintes archivées ; ancien JSON vol20/régime inchangé. Winner global aligné0confirmation/validité1/horizon10. Pour les futurs entraînements, fractionOracle0,10résolue sur l’univers complet et TOP LONG10. Le contrat TOP20/TOP5 du modèle actuellement entraîné reste inchangé ; le profil PAPER reclasse ses probabilités179→TOP10. Entraînement incomplet : arrêt explicite avant appel broker, aucun fallback vers l’ancien modèle.

263tests ciblés distincts passent : profils nouveaux/anciens, ON/OFF sans remplissage, seuils/lineage conservés, routage multi-comptes, tailles/capital, capture sans SPY/covariance, revalidation native au watcher avec profil de campagne, soumission OPG/SL5/open11 sur faux broker, couvertures et entraînement. Prévol de la configuration réelle archivé, sansSQL ni fournisseur. Aucun entraînement supplémentaire, interruption du run, redémarrage de service ou ordre effectué ; aucune nouvelle performance revendiquée et pas de certification de parité live.

Guide : `doc/ml/b_anti_sl_paper_20261118.md`. Prévol : `artifacts/operations/b_anti_sl_profile_setup/20261118-v1/validation.json`.

Mise à jour le18novembre : batch terminé et contrat complet vérifié en lecture seule ; OracleH10/173variables/10folds, B29 avec1761LONG+1761SHORT pour2026, anti-SL44 avec tête2026 disponible2025-12-31. Aucun score ou ordre lancé ; reçu `model-ready-validation.json`. CorrectionIHM : un ancien lecteurSettings resté en mémoire refusait `oracle_top_fraction`. Le formulaire utilise désormais un lecteur de configuration versionné qui recharge uniquement le moduleIHM nécessaire lorsque la version est ancienne, sans redémarrer l’interface ou les processus de calcul.16tests ciblés passent, dont reproduction exacte de l’import ancien puis correction et rendu du formulaire aux trois horizons.

<!-- Q051_B_SHORT_ONLY_20261118 -->

# B — SHORT seul, 2021–2026

18 novembre 2026. Test demandé sans LONG : mêmes Oracle H10 annuels et univers 1 790 du témoin B, TOP10 % (179) → TOP10 SHORT B29, score >0,50/AUC calibration ≥0,50, sans remplissage. Modèles annuels causaux par titre : 431 lots, 3 089 têtes entraînées, 945 skips explicites ; 11 660 signaux retenus avant contraintes. Nouveaux modèles de recherche, aucune réutilisation rétroactive de la tête fin 2026. Anti-SL LONG désactivé.

4 000 $ continus du 4 janvier 2021 au 1er octobre 2026. Positions entières complètes, entrée J+1 à l'ouverture, SL5 % au-dessus du fill, sans TP/trailing/confirmation/renforcement, rachat open11. Risque 1,25 %, poids 20 %, 20 slots SHORT, minimum 50 $, plafond nouvelles entrées 1×, capacité margin 2×. Concentration 10/90 jours et pause 90 jours après trois pertes consécutives, côté SHORT. Sans B4/DD, régime, budget vol20, facteurs, corrélation ou secteurs.

**Capital final 341,97 $, rendement −91,45 %, DD maximal de clôture −92,09 %, 1 460 trades, 31,58 % gagnants.** 461 gagnants (+6 960,43 $) et 999 perdants (−10 619,80 $), profit factor 0,655 ; gain/perte moyens +8,41 %/−5,26 %. 926 stops dont 104 gaps ; cinq positions encore ouvertes, valorisées. Toutes les années ont un rendement du compte négatif, y compris 2022. AUC de test SHORT sur le pool Oracle scoré : 0,503–0,512 selon l'année.

Frais 8 bps/côté (457,07 $) et emprunt **supposé 3 % annuel** (199,93 $), inclus. Emprunts/locates/recalls historiques et inventaire exhaustif de dividendes non certifiés. Notionnel brut de clôture moyen 966,09 $, soit 81,12 % du capital courant en moyenne. Coordinateur OHLC journalier utilisant le `ShortReplayBroker` isolé ; moteur Winner LONG/live inchangé. Les DD comparables de clôture des témoins archivés sont B LONG −39,40 % (+297,35 %) et B LONG + anti-SL −34,08 % (+303,52 %) ; ne pas confondre avec leurs anciens DD intraday −40,99 %/−34,98 %. Les témoins LONG n'ont pas été rejoués ici.

29 tests ciblés passent ; modèles/dates/sélections/plafonds/J+1/open11/stops et PnL des trades vérifiés, identité comptable quotidienne avec dette SHORT/frais/emprunt/dividendes connus. Zéro position dans les réserves DD/Qnity/TOELY identifiées ; pas de certification générale des corporate actions. Résultat exploratoire, historique déjà exploré et univers contemporain, aucun nouveau holdout indépendant. **Variante non retenue pour le trading**, aucun réglage réoptimisé après résultat. Aucun appel fournisseur/LLM, écriture SQL, ordre ou changement de production.

Rapport : `doc/ml/q051_b_short_20261118.md`. Archives : `artifacts/research/us_q051_b_short/20261118-v1` ; bilan `final-status.json`, courbe `capital-comparison.png`, comparaisons annuelles et métriques de classification incluses.

<!-- B_SHORT_CURRENT_BATCH_20261118 -->

# B — SHORT seul avec le batch actuel, 2025–2026

18 novembre 2026, précision de l'utilisateur : **2025–2026 avec `model-factory-20261118172104-2f6a31`**, distinct du test annuel 2021–2026 ci-dessus. Aucun nouveau fit : Oracle H10 causal du batch et têtes SHORT B29 2025/2026 natives. TOP10 % de l'univers 1 790 (179) → TOP10 SHORT, score >0,50/AUC calibration ≥0,50, sans remplacement et sans anti-SL LONG. 72 lots d'inférence, 933 têtes utilisées, 69 771 probabilités comparables aux archives OOS natives : écart maximal **0**. Les archives OOS ne déterminent jamais les observations admissibles avant décision.

4 000 $ continus de janvier 2025 au **1er octobre 2026**, premières transactions le 3 janvier faute de tête 2024 pour le signal du 31 décembre. Entrée quotidienne J+1 sans confirmation, position complète entière, SL5 % au-dessus du fill, sans TP/trailing/renforcement, rachat open11. Risque 1,25 %, poids 20 %, vingt slots SHORT, minimum 50 $, plafond nouvelles entrées 1×/capacité margin 2×, concentration 10 entrées/90 jours et pause 90 jours après trois pertes consécutives par titre/côté. Sans B4/DD, régime/vol20/facteurs/corrélation/secteurs. Même coordinateur SHORT isolé et même matrice d'exécution de recherche que l'essai précédent, sans modifier Winner LONG/live.

**Final 2 027,45 $, rendement −49,31 %, DD de clôture −57,73 %, 554 trades, 27,98 % gagnants** : 155 gagnants (+6 378,52 $) et 399 perdants (−8 405,38 $). Gain/perte moyens +9,71 %/−5,31 %. 375 stops, dont 41 gaps ; cinq positions ouvertes valorisées. En 2025 : −29,49 % (304 trades, 28,95 % gagnants) ; en 2026 jusqu'au 1er octobre : −28,12 % (250 trades, 26,80 % gagnants). Frais 8 bps/côté, 365,16 $, et emprunt supposé 3 % annuel, 164,97 $, inclus. Notionnel brut moyen 2 646,60 $, soit 85,82 % du capital courant. AUC SHORT mûre sur le pool Oracle scoré : 0,5065/0,5112 ; pas d'avantage directionnel solide démontré. **Variante non retenue pour le trading.**

Réparations locales documentées après deux arrêts explicites : GWRE 18 juin 2026, volume seul corrigé depuis 78 bougies SIP ; LBRDK 20/21 juillet 2026, OHLCV figés remplacés par les agrégats des 78 bougies SIP/séance, base corroborée le 17 juillet. Six lectures SQL, preuves/valeurs avant-après et amendement archivés ; modèles, scores, variables d'entrée, paramètres et SQL partagé inchangés. Aucun filtrage d'entrée d'après un prix futur absent, aucune clôture gratuite. Couverture des variables Oracle au minimum 92,18 % de l'univers complet, pool 179 fixe ; aucune modification du contrôle de couverture PAPER.

Dates causales, empreintes, sélection, plafonds, J+1/open11 et PnL rapprochés indépendamment ; comptabilité quotidienne via le coordinateur déjà couvert par les 29 tests précédents. Zéro détention dans les réserves DD/Qnity/TOELY identifiées. Historique déjà exploré, univers contemporain, prix révisés, inventaire dividendes/corporate actions et emprunts/locates non exhaustivement certifiés. DD journalier de clôture, pas de parité intraday/live revendiquée. Aucun téléchargement fournisseur, entraînement, appel LLM, écriture SQL, ordre ou changement de production. Le rendement n'est pas directement comparable au test 2021–2026, dont le début et les modèles diffèrent.

Rapport : `doc/ml/b_short_current_batch_20261118.md`. Archives : `artifacts/research/us_b_short_current_batch/20261118-v1`, courbe `capital-comparison.png`, bilan `final-status.json` et amendement `replay-amendment.json`.

<!-- B_ANTI_SL_PARTIAL_TIMING_20261118 -->

# B + anti-SL TOP10 — protection partielle, reprise progressive et nouvelles conditions ON/OFF

19 novembre 2026, tests demandés après abandon du SHORT. Six comptes continus 4 000 $, 2021–1er octobre 2026, mêmes signaux annuels causaux B29 + anti-SL44 : TOP10 % Oracle H10 (179/1 790) → TOP10 LONG, score >0,50/AUC calibration ≥0,50, veto anti-SL sans remplissage. Position entière complète, entrée daily J+1 sans confirmation, SL5 %, sans TP/trailing/renforcement, open11. Risque 1,25 %, poids 20 %, vingt positions, minimum 50 $, plafond nouvelles entrées 1×/capacité margin 2× ; concentration native conservée. Sans B4/DD/facteurs/corrélation/secteurs. Frais 8 bps/côté et financement natif inclus.

Quatre cas initiaux, mêmes quinze dates ON de l'observateur indépendant : taux LONG mûr récent20 vs référence120, −5 points pendant trois clôtures. Croisement liquidation totale/partie pilotée50 % et ancienne reprise (compte témoin virtuel >+5 % sur20séances/cinq clôtures)/reprise progressive (retour10positif deux clôtures → moitié du budget piloté ; cinq confirmations au-dessus d'une ancre → normal). En partiel, base ceil(N/2) conservée et reste piloté ; pas deux comptes et **pas un plafond strict de50 % d'exposition**. Protection = vol20 + régime SPY sur la seule partie pilotée.

| Cas | Capital final | Rendement | DD maximal intraday | Taux gagnant des campagnes clôturées |
| --- | ---: | ---: | ---: | ---: |
| Témoin sans cette protection | 16 140,82 $ | +303,52 % | −34,98 % | 38,13 % |
| Totale / ancienne sortie | 7 667,96 $ | +91,70 % | −42,19 % | 36,48 % |
| Partielle / ancienne sortie | 7 006,97 $ | +75,17 % | −39,96 % | 36,74 % |
| Totale / reprise progressive | 5 819,44 $ | +45,49 % | −36,43 % | 36,20 % |
| Partielle / reprise progressive | 7 217,88 $ | +80,45 % | −37,38 % | 36,60 % |
| Partielle / nouvelles conditions locales | 8 365,90 $ | +109,15 % | −36,83 % | 35,19 % |

Sixième cas secondaire, déclaré après diagnostic historique déjà connu, sans modifier les quatre premiers : ON si DD20 du compte virtuel ≤−8 % et retour5négatif/deux clôtures ; après trois séances et retour5positif/NAV>EMA10/deux clôtures, reprise partielle ; cinq nouvelles confirmations avec retour10positif → normal, sans ancienne ancre. Nouvelle dégradation peut réactiver depuis reprise/normale. Vingt-cinq activations sur toute la période ; sur2021–2023, une seule des seize alertes précède une clôture sous−5 % dans les dix séances suivantes. Cible future séparée, diagnostic seulement, fenêtres chevauchantes et pas une preuve d'indépendance.

Fin2024–mi2025 : ancienne alerte24décembre/sortie19mai ; nouvelle10décembre, reprises partielles6janvier/19mars puis rechutes12février/4avril, reprise8mai et retour normal16mai (exécutable19mai). Rendement6novembre–30juin : témoin−24,27 %, ancienne totale−23,43 %, nouvelle partielle−24,21 %. La reprise progressive avec ancienne ancre reste en PROBE du6janvier au27octobre2025. Après retour normal16mai, le nouveau cas réengage bien97,93 % du capital en moyenne sur dix séances : pas de verrou technique résiduel. Les positions et le capital antérieurs diffèrent du témoin.

Diagnostics bornés distincts des replays : DD20/EMA10 et accumulation normalisée, puis croisement2×2 ; dix-huit contrôles de préfixe, pas d'optimisation des seuils, analyse croisée explicitement secondaire après inspection2024/25. Pas de sélection d'une règle à partir du seul bon calendrier visuel. **Aucune protection économique n'améliore le rendement et le DD du témoin ; variantes non retenues pour activation PAPER.** Pas d'impossibilité générale démontrée.

Deux contrôles reproduisent exactement les archives (trades et équités daily/intraday, tolérance1e−8). Douze tests ciblés passent ; correction recherche de la quantité déjà stoppée à la même ouverture, anciens essais interrompus archivés puis variantes rejouées sans changer leurs paramètres. Cash/PnL/frais/financement rapprochés (<2e−10 $), ventes à l'ouverture suivante, quantités partielles et réarmement open11, covariance passée, comptes identiques avant première activation, absence de survente et plafond vingt positions vérifiés. Taux gagnant par campagne, pas par fragment. Expositions PROTECTED : ancienne totale42,45 %, ancienne partielle74,62 %, nouvelle locale58,96 % ; aucune garantie de volatilité globale20 %.

Réserves : divergence connue du label première séance BIDU dans chaque cas, intraday partiel/repliOHLC, prix révisés, univers contemporain, pas de nouveau holdout. Écran supplémentaire des détentions : ALNT/QTWO18juin2026 volume daily nul malgré trades en cache ; ouvertures/extrêmes corroborés, caches68/77bougies et clôtures différentes, aucune substitution/certification exhaustive. Aucun chevauchement avec les anomalies GWRE/LBRDK de l'étude SHORT. Aucun entraînement, téléchargement, appelLLM, écritureSQL, ordre ou changement de production.

Rapports : `doc/ml/b_anti_sl_partial_protection_20261118.md` et `doc/ml/b_anti_sl_protection_timing_20261118.md`. Archives : `artifacts/research/us_b_protection_partial/20261118-v1`, `artifacts/research/us_b_protection_timing/20261118-v1`, `20261118-v2-cross`, et `artifacts/research/us_b_protection_timing_replay/20261118-v1`. Ce dernier contient `completion.json`, comparaisons complètes/annuelles, exposition/reprise, diagnostics/événements et courbes `capital-comparison-all.png`, `capital-summary.png`, `activation-recovery-2024-2025.png`.

<!-- B_ANTI_SL_ONE_STOP_PAUSE100_20261119 -->

# B + anti-SL TOP10 — après un seul SL, pause de 100 séances par titre

19 novembre 2026. Deux comptes continus 4 000 $, 2021–1er octobre2026 : témoin B+anti-SL et veto après chaque STOP/STOP_GAP effectivement exécuté dans le compte variante. Reste de la séance puis100séances NYSE suivantes bloqués, reprise possible à la101e. Stop intrabar connu à la clôture5m, gap à l'ouverture ; double contrôle préouverture/exécution, aucun futur stop du témoin utilisé. Sortie open11 sans pause ; aucun arrêt général des autres titres.

**Même liste figée de8992candidats**, TOP10% OracleH10/TOP179 de1790 → TOP10 LONG B29, score>0,50/AUC calibration≥0,50 → anti-SL44, sans remplacement. Veto **après sélection**, pas un reclassement de l'univers avant Oracle ; convention annoncée pour isoler l'effet. Différent de l'ancien essai2SL/30séances→pause100 avant Oracle sur T0/B sans anti-SL. Aucun nouvel entraînement ou score ajouté.

Entrée dailyJ+1, position entière complète, SL5%, aucun TP/trailing/renforcement, open11. Risque1,25%, poids20%, vingt positions, minimum50$, plafond achats1×/capacité margin2× ; contrôles natifs de concentration conservés. Sans B4/DD/régime/vol20/facteurs/corrélation/secteurs. Frais8bps/côté et financement natif inclus.

| Cas | Capital final | Rendement | DD intraday | Trades clôturés | Taux gagnant | Exposition moyenne |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B + anti-SL témoin | 16 140,82 $ | +303,52 % | −34,98 % | 1 356 | 38,13 % | 84,57 % |
| Un SL → pause100 | 4 497,60 $ | +12,44 % | −36,93 % | 807 | 35,44 % | 59,30 % |

469pauses sur305titres ;6169occurrences candidat/date bloquées, pas autant de vrais trades supprimés. Baisse6novembre2024–4avril2025 réduite de−34,08%à−17,93% (DD de clôture de fenêtre−34,08/−21,41%). AGYS3→1stops, ROAD5→1, DECK/PRIM3→1 chacun, mais quantités et chronologies diffèrent après rejeu du capital. Le pire DD se déplace à22février2021–24octobre2022. En2022, témoin+48,60%contre−11,18% ; en2026jusqu'au1eroctobre+68,99%contre+6,26%.

Diagnostic des occasions du témoin pendant les pauses connues de la variante :822trades,315gagnants/507perdants, soit60,93%des gagnants et60,43%des perdants ; PnL net cumulé+9957,40$. Ne pas ajouter/soustraire ce PnL au rendement du compte : capital, quantités et achats alternatifs dans la liste figée changent. **Pas de sélectivité utile démontrée ; variante non retenue dans ce protocole sans remplacement.** Aucun seuil optimisé après résultat et aucune impossibilité générale affirmée.

Témoin rejoué exactement : transactions, courbes daily/intraday à1e−8 ; six tests ciblés passent. Équité/PnL/frais/financement rapprochés(<2e−10$), quantités/positions finales et vingt positions maximum, échéances101séances et absence d'achat pendant les pauses contrôlées. Réserves : labelBIDU connu dans le témoin, aucun dans les805trades qualifiés de la variante ; volume daily nul ALNT/GNRC/QTWO18juin2026, ouvertures/extrêmes corroborés dans cache5m68/78/77barres, clôtures différentes, aucun remplacement/certification indépendante. Univers contemporain, prix révisés, intraday incomplet/repliOHLC, historique déjà exploré sans nouveauholdout. Aucun entraînement, fournisseur/LLM, SQL, ordre ou changement de production.

Rapport : `doc/ml/b_anti_sl_one_sl_pause100_20261119.md`. Archives : `artifacts/research/us_b_one_sl_pause/20261119-v1`, bilan `completion.json`, comparaisons complètes/annuelles et fenêtre, occasions manquées, pauses et courbe `capital-comparison-and-zoom.png`.

<!-- Q051_CEILING_OVERLAYS_20261128 -->

# Q051 TOP10 — plafond deux séances, anti-SL et vol20 + régime

2021–1 octobre 2026 ; 4 000 USD, portefeuille continu. Même Oracle et LONG per-symbol classiques ; SL5 %, sans TP/trailing, sortie à l’ouverture de la 11e séance détenue. Aucun changement de production.

| Variante | Capital final $ | Rendement | DD max | Gagnants | Trades | Capital engagé moyen $ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Plafond, attente deux séances — témoin | 18593.49 | +364.84 % | -46.26 % | 34.63 % | 1444 | 6842.92 |
| Plafond, attente deux séances + anti-SL | 6119.53 | +52.99 % | -43.28 % | 33.06 % | 1352 | 5042.75 |
| Plafond, attente deux séances + vol20 et régime | 7299.69 | +82.49 % | -23.30 % | 35.89 % | 1134 | 2368.58 |

Anti-SL : poids annuels SL10 figés, seuil passé percentile90, appliqués à J après TOP10 et avant attente, sans remplacement. Le modèle vise le SL de J+1 ; sa pertinence pour une entrée retardée est précisément une limite testée ici.
Vol20 + régime : covariance 60 séances passées, cible annualisée 20 %, SPY > 98 % SMA200 à la veille de chaque entrée effective. Réduction des nouvelles entrées uniquement.
Limites : période déjà étudiée, univers rétrospectif, prix révisables et couverture 5m partielle. Les entrées tardives sont limitées ex post aux séances complètes qualifiées ; aucune parité live certifiée.

Archives : `artifacts\research\us_q051_ceiling_overlays\20261128-v2`. Témoin conservé à l’identique par réutilisation vérifiée ; validation arithmétique PASS.


## Lecture de la comparaison et contrôles finaux

Le témoin est une **réutilisation vérifiée de l’archive**, conservée à l’identique, et non une nouvelle simulation. Les deux variantes ont été rejouées sur les mêmes prix, modèles Oracle/LONG et configuration de portefeuille.

Le transfert anti-SL SL10 réduit très peu le DD (−46,26 % → −43,28 %) et dégrade fortement le rendement (+364,84 % → +52,99 %) et le taux gagnant. Ce résultat concerne ce transfert de têtes figées, pas toutes les configurations anti-SL possibles.

Vol20 + régime réduit approximativement de moitié le DD maximal (−23,30 %) mais diminue aussi fortement le rendement (+82,49 %). L’exposition moyenne / equity passe de 88,61 % à 45,97 %. Aucun refus pour historique de covariance manquant : les 4 244 décisions proviennent du budget qualifié ; 167 concernent des ouvertures 5 minutes et 4 077 des ouvertures journalières.

Les SL de première séance représentent 10,96 % des achats pour le témoin, 10,38 % avec anti-SL et 10,04 % avec vol20 + régime. Ces taux sont calculés sur les achats réellement simulés, après réallocation du capital ; ils ne sont pas les labels de tous les signaux exclus.

Validation supplémentaire **PASS** : frais/PnL/capital/DD réconciliés, fenêtres J+1/J+2 et plafonds respectés, sorties horizon à open11, absence d’achat d’un signal exclu, régime admissible et budget vol20 raccordé aux deux chemins d’entrée. Les trois résultats sont importés dans l’historique IHM.

Voir [protocole détaillé](q051_ceiling_overlays_20261128_protocol.md).

<!-- Q051_WINDOW60_20261129 -->

# Q051 TOP10 — fenêtres de 61 séances

2021–1 octobre 2026 ; 4 000 USD continus. Même Oracle classique ; score LONG>0,50 / AUC calibration≥0,50, SL5/open11, sans TP/trailing, plafond1x, sans B4/vol20/régime.
Deux nouveaux entraînements : LONG par titre sur 61×29 valeurs (24 indicateurs+OHLCV), puis tête commune anti-SL sur 61×49 valeurs (44 indicateurs+OHLCV). Fit/calibration annuels causaux ; les mêmes constructeurs de fenêtres servent en prédiction.

| Cas | Capital final $ | Rendement | DD max | Gagnants | Trades |
| --- | ---: | ---: | ---: | ---: | ---: |
| Q051 témoin TOP10 — 24 variables | 15237.79 | +280.94 % | -40.45 % | 35.62 % | 1471 |
| Q051 TOP10 — LONG fenêtre J-60..J | 14365.65 | +259.14 % | -37.32 % | 35.54 % | 1421 |
| Q051 TOP10 — LONG et anti-SL fenêtre J-60..J | 5426.19 | +35.65 % | -30.55 % | 34.85 % | 1366 |

Sources/poids/fenêtres : protocol.json, jobs/*/models.json, heads/*/models.json. Prix historiques supplémentaires figés en lecture seule ; aucun remplacement de prix ou couverture dans les fenêtres du témoin. Période déjà étudiée, aucune nouvelle validation indépendante et aucune certification PIT/live. Aucun changement de production.

<!-- Q051_WINDOW60_20261129_POSTFLIGHT -->

Interprétation : la fenêtre J-60..J seule réduit le DD maximal de 3,13 points, mais le rendement cumulé recule de 21,80 points face au témoin. Le taux gagnant est pratiquement inchangé. L’anti-SL supplémentaire abaisse davantage le DD mais dégrade fortement le rendement et ne relève pas le taux gagnant. Ces deux variantes ne démontrent donc pas de supériorité sur le témoin dans cet échantillon. Le DD du tableau est mesuré intraday ; le panneau inférieur du graphique montre le DD aux clôtures. Contrôles de chronologie, comptabilité, horizon et conservation des sélections : PASS. Les deux cas sont inscrits dans l’historique IHM ; aucun changement de production.

Reprises documentées CUK→CCL et TOELY→TELWY : voir doc/ml/q051_window60_20261129.md.

<!-- Q051_REALISM_AUDIT_20261129 -->

Audit des neuf courbes Q051/SPY : anomalies d’échelle DD/MLI identifiées dans Q051 TOP10, Vol20 TOP10 et plafond/attente2. Les chiffres restent archivés mais nécessitent un replay corrigé. Les deux tests LONG60/ANTI60 sont aussi touchés sur DD. Vol20 TOP5 et famille B : aucune de ces anomalies identifiée par le contrôle ciblé, sans certification de tout le corpus. Détails : ../backtesting/audit_realisme_comparaison_q051_20261129.md. Aucun profil de production modifié.

<!-- Q051_PRICE_REPAIR_20261129 -->

# Comparaison Q051 après correction des prix

Replays du 29 novembre 2026 : 2021 au 1er octobre 2026, 4 000 USD continus. Même modèles et signaux ; prix quotidiens cohérents communs. Le plafond est recalculé causalement avec les prix corrigés.

| Cas | Rendement initial | Rendement corrigé | DD corrigé | Capital final | Gagnants |
| --- | ---: | ---: | ---: | ---: | ---: |
| Q051 témoin TOP5 | +206.51 % | +206.50 % | -36.89 % | 12260.16 $ | 35.01 % |
| Vol20 + régime TOP5 | +125.98 % | +126.71 % | -24.29 % | 9068.41 $ | 35.79 % |
| Q051 témoin TOP10 | +280.94 % | +201.55 % | -40.45 % | 12061.85 $ | 35.48 % |
| Vol20 + régime TOP10 | +150.90 % | +162.74 % | -17.58 % | 10509.45 $ | 36.24 % |
| Témoin apparié B, 24 variables | +129.06 % | +129.06 % | -39.12 % | 9162.34 $ | 34.23 % |
| B seul, 29 variables TOP10 | +297.35 % | +297.35 % | -40.99 % | 15894.14 $ | 37.63 % |
| B + anti-SL TOP10 | +303.52 % | +303.52 % | -34.98 % | 16140.82 $ | 38.13 % |
| Q051 TOP10 plafond, attente 2 séances | +364.84 % | +242.70 % | -46.26 % | 13708.10 $ | 34.39 % |
| LONG fenêtre J-60..J | +259.14 % | +126.74 % | -37.32 % | 9069.62 $ | 35.25 % |
| LONG et anti-SL fenêtre J-60..J | +35.65 % | -10.01 % | -35.23 % | 3599.49 $ | 34.58 % |

Les huit courbes de stratégies de la popin sont désormais ces replays corrigés. SPY conserve sa courbe en cours seuls, sans dividendes ni frais.

Les choix par défaut ne dépendent plus du rendement : SPY, Vol20 + régime TOP5, Vol20 + régime TOP10, Q051 témoin TOP5, B seul. SPY sert de benchmark simple ; Vol20 est candidat prudent ; B reste offensif. Le témoin B sert au contrôle expérimental ; anti-SL et plafond/attente comportent des réserves spécifiques.

La correction supprime les mélanges de base DD/MLI identifiés dans les exécutions ; elle ne certifie pas toutes les anciennes données ML. Les scores sont conservés pour isoler l’effet des prix du replay. Contrôles de chaque entrée/sortie réalisée contre les OHLC corrigés, de comptabilité, frais et cumul annuel : PASS. L’univers est rétrospectif, la période a déjà été utilisée pour de nombreux choix, les remplissages sont simplifiés et les protections sont partiellement journalières. Les prix ajustés ne reproduisent pas complètement les quantités brutes, fractions et délais de conversion du broker. Le plafond garde une restriction de couverture 5m connue ex post. Aucun replay n’est certifié identique au live.

Aucune configuration de trading, aucun modèle, aucune donnée SQL et aucun ordre réel modifiés. Les anciens résultats sont conservés. Les nouvelles archives et validations sont dans artifacts\research\us_q051_price_repair\20261129-v1.

<!-- Q051_REGIME_ONLY_CORRECTED_20261129 -->

## Q051 TOP10 régime SPY seul sans Vol20

2021 au 1er octobre 2026, 4 000 USD continus, prix corrigés, mêmes modèles/signaux et configuration. Seul le budget de volatilité externe est retiré ; filtre SPY conservé. Résultat : 4 799,51 USD, +19,99 %, DD intraday −39,78 %, gagnants 34,41 %, 1 264 trades clôturés, exposition moyenne 77,25 %. Référence Vol20 + régime : +162,74 %, DD −17,58 %, gagnants 36,24 %, exposition 46,22 %. Témoin sans les deux : +201,55 %, DD −40,45 %. Contrôles de retrait du seul Vol20, comptabilité et prix réalisés : PASS. Le régime seul est défavorable dans ce replay ; aucune conclusion sur Vol20 seul sans régime, non testé ici. Historique IHM : 20261129_q051_regime_only_top10. Rapport : ../backtesting/q051_regime_seul_20261129.md. Exploratoire, aucun changement de production.

<!-- Q051_VOL20_ONLY_CORRECTED_20261129 -->

# Q051 TOP10 avec Vol20 sans régime SPY

2021 au 1er octobre 2026, 4 000 USD continus, mêmes modèles, signaux, prix corrigés et règles du portefeuille. Le budget de volatilité 20 % est conservé ; seul le filtre d’entrée SPY est désactivé. Risque 1,25 %, poids 20 %, plafond des achats 1×, capacité margin 2×, position complète, entrée open J+1, SL5 %, aucun TP/trailing/renforcement, sortie open11, sans B4.

| Variante | Capital final | Rendement | DD max intraday | Gagnants |
| --- | ---: | ---: | ---: | ---: |
| Vol20 + régime TOP10 | 10509.45 $ | +162.74 % | -17.58 % | 36.24 % |
| Vol20 seul TOP10 | 10719.97 $ | +168.00 % | -20.82 % | 36.43 % |
| Régime seul TOP10 | 4799.51 $ | +19.99 % | -39.78 % | 34.41 % |
| Sans Vol20 ni régime TOP10 | 12061.85 $ | +201.55 % | -40.45 % | 35.48 % |

Le DD du graphique est aux clôtures. Univers rétrospectif, période déjà étudiée, scores conservés, prix ajustés, conversions et remplissages simplifiés, couverture 5m partielle. Aucun changement de production ni ordre broker.

<!-- Q051_ADAPTIVE_BUDGET_20261130 -->

# Protection adaptative de Q051 TOP10

2021 au 1er octobre 2026, 4000 USD continus, prix corrigés et modèles annuels conservés. Trois règles fixées avant le replay, avec reproduction exacte du témoin. La protection réduit uniquement les nouveaux achats. Les positions détenues gardent SL5 et sortie open11.

| Variante | Capital final | Rendement | DD intraday | Taux gagnant | Exposition moyenne |
| --- | ---: | ---: | ---: | ---: | ---: |
| Q051 TOP10 témoin recalculé | 12061.85 $ | +201.55 % | -40.45 % | 35.48 % | 88.76 % |
| Budget de volatilité 30 % permanent | 11203.38 $ | +180.08 % | -36.44 % | 35.49 % | 75.07 % |
| Bascule Vol20 selon volatilité SPY | 9654.50 $ | +141.36 % | -35.90 % | 33.96 % | 83.34 % |
| Bascule Vol20 selon tendance SPY | 14051.24 $ | +251.28 % | -34.77 % | 35.82 % | 83.05 % |
| Vol20 permanent, sans régime | 10719.97 $ | +168.00 % | -20.82 % | 36.43 % | 51.54 % |
| Vol20 + régime permanents | 10509.45 $ | +162.74 % | -17.58 % | 36.24 % | 46.22 % |

## Règles et limites

Vol30 permanent : covariance des 60 dernières séances, cible annualisée 30 %. Bascule volatilité : activation après deux clôtures avec volatilité SPY20 annualisée >25 %, désactivation après trois clôtures <20 %. Bascule tendance : activation après deux clôtures SPY sous98 % SMA200 et rendement20 négatif ; désactivation après trois clôtures au-dessus EMA20 et rendement5 positif. Pendant chaque bascule : cible portefeuille20 %, sans filtre SMA200 additionnel. Clôture J utilisée à J+1. Aucun choix rétrospectif entre les règles.

Seules ces tailles changent : mêmes candidats TOP10 % Oracle H10 vers TOP10 LONG per-symbol, score>0,50, AUC≥0,50 ; entrée ouverture J+1 sans confirmation ; SL5 %, sans TP ni trailing ; sortie open11 ; risque1,25 %, poids20 %,20positions,min50 USD, plafond achats1×/capacitémargin2×. Sans B4, facteurs, corrélation ou limites sectorielles. Frais8pb/côté et financement6,5 % annuel.

Le tableau donne le DD intraday ; les courbes de DD sont aux clôtures. Les épisodes ciblés et les résultats annuels sont conservés séparément. La cible de volatilité ne garantit ni un DD maximal ni un rendement. Toutes les années ont déjà été explorées : aucun holdout indépendant. Univers rétrospectif, unités de prix ajustées et conversions simplifiées, intraday partiel avec repli OHLC. Aucun changement de production, SQL, fournisseur, LLM ou ordre broker.

Archives : `artifacts/research/us_q051_adaptive_budget/20261130-v1`. Protocole complet : `protocol.json`. Calendriers ON/OFF : `*-transitions.csv`. Résultats par année : `annual-comparison.csv`. Épisodes : `difficult-periods.csv`.

<!-- Q051_ADAPTIVE_TIMING_AUDIT_20261130 -->

### Audit du calendrier de protection Q051 TOP10 — 30 novembre 2026

Audit terminé, aucune nouvelle règle ni modification de production. Pour la bascule tendance, le creux du 3 mars 2025 (-21,85 % aux clôtures depuis le 26 novembre 2024) précède la première protection effective du 13 mars. En 2022, du 19 avril au 31 mai, 98,74 % de la perte nette de 440,24 USD provient des nouveaux achats pendant la protection ; du 3 juin au 15 juillet, 67,54 % de la perte nette provient des positions conservées. Deux chevauchements des conditions ON/OFF provoquent des réactivations après deux séances. La reprise après sortie définitive du 6 mai 2025 est de +10,58 % en dix séances : une sortie trop tardive ne suffit pas à expliquer le problème. 93 bornes de capital rapprochées avec erreur inférieure à 1e-6 USD. Analyse descriptive, périodes déjà explorées.

Détails : [Analyse du calendrier de protection](../backtesting/q051_analyse_bascule_20261130.md). Archives : artifacts/research/us_q051_adaptive_budget/20261130-v1/timing-audit.

<!-- Q051_MODULATED_BUDGET_20261130 -->

# Q051 TOP10 avec protection permanente et modulée

2021 au 1er octobre 2026, 4 000 USD continus, prix corrigés et modèles annuels inchangés. Trois hypothèses fixées avant les replays : A budget permanent25 %, B budget25 % réduit à20 % pendant les alertes tendance précédentes, C même budget avec priorité à la reprise pour empêcher une activation dont les conditions de sortie sont simultanément vraies.

| Cas | Capital final | Rendement | DD intraday | Gagnants | Exposition moyenne |
| --- | ---: | ---: | ---: | ---: | ---: |
| A — Vol25 permanent | 10641.98 USD | +166.05 % | -24.71 % | 35.11 % | 64.04 % |
| B — Vol25 normal, Vol20 en alerte | 13042.77 USD | +226.07 % | -29.47 % | 35.24 % | 63.89 % |
| C — Vol25/20, bascule sans contradiction | 12028.49 USD | +200.71 % | -23.77 % | 35.81 % | 63.16 % |
| Q051 TOP10 témoin | 12061.85 USD | +201.55 % | -40.45 % | 35.48 % | 88.76 % |
| Bascule tendance précédente, sans budget de base | 14051.24 USD | +251.28 % | -34.77 % | 35.82 % | 83.05 % |
| Vol20 permanent | 10719.97 USD | +168.00 % | -20.82 % | 36.43 % | 51.54 % |
| Vol20 + régime permanents | 10509.45 USD | +162.74 % | -17.58 % | 36.24 % | 46.22 % |

Même sélection TOP10 % Oracle H10 vers TOP10 LONG per-symbol, score>0,50 et AUC≥0,50, entrée open J+1 sans confirmation, SL5 %, sans TP/trailing/renforcement, sortie open11. Risque1,25 %, poids20 %,20positions,min50USD, plafond achats1×/capacitémargin2×, frais8pb/côté et financement6,5 % annuel. Sans B4, facteurs, corrélation ou limites sectorielles.

La covariance porte sur60séances closes. Les positions détenues ne sont pas liquidées ou redimensionnées. Une cible de volatilité ne plafonne pas le DD. Le graphique indique le DD aux clôtures, le tableau le DD intraday. Toutes les années ont déjà été étudiées : résultats exploratoires, univers rétrospectif, intraday partiel/repli OHLC, conversions simplifiées. Aucun changement de production.

Archives : `artifacts/research/us_q051_modulated_budget/20261130-v1`. Règles exactes et empreintes : `protocol.json`. Résultats par année : `annual-comparison.csv`. Baisse et reprise : `period-comparison.csv`. Courbes : `comparison.png`.

<!-- B_C_BUDGET_20261130 -->

# Protection C appliquée à B seul TOP10

2021 au 1er octobre2026,4000USD continus. Même C que sur Q051 : budget25 % permanent, 20 % en alerte, covariance60séances et priorité à la reprise. Les modèles annuels B, les signaux TOP10 et leurs compléments intraday sont conservés sans entraînement.

| Cas | Capital final | Rendement | DD intraday | Gagnants | Exposition moyenne |
| --- | ---: | ---: | ---: | ---: | ---: |
| B seul TOP10 — contrôle identique | 15894.14USD | +297.35% | -40.99% | 37.63% | 87.63% |
| B seul TOP10 + protection C Vol25/20 | 4812.06USD | +20.30% | -45.41% | 35.54% | 62.28% |
| C sur Q051 TOP10 | 12028.49USD | +200.71% | -23.77% | 35.81% | 63.16% |
| Q051 témoin TOP10 | 12061.85USD | +201.55% | -40.45% | 35.48% | 88.76% |

B témoin est reproduit exactement (capital, trades et événements). Seul le budget externe change pour B+C ; mêmes SL5/open11, frais8pb/côté, financement6,5 %, risque1,25 %, poids20 %, plafond achats1× et capacitémargin2×. Aucun filtre GPT, options ou anti-SL. Les positions détenues ne sont pas liquidées à la bascule.

B possède des modèles Oracle annuels différents de ceux de Q051. La comparaison de transfert pertinente est B+C contre B. Les années ont déjà été étudiées : résultats exploratoires, univers rétrospectif, intraday partiel, repli OHLC et conversions simplifiées. Aucun changement de production.

Archives : `artifacts/research/us_b_c_budget/20261130-v1`. Règles et sources : `protocol.json`. Résultats annuels : `annual-comparison.csv`. Courbes capital/DD aux clôtures : `comparison.png`.

<!-- B_CALIBRATION_RISK_20261205 -->

**Qualification finale — calibration pool :**44signaux hérités des six transitions annuelles,31trades et2,62 % d’exposition moyenne ; aucun autre signal sélectionné par les nouveaux scores. Les+38,12 % / DD−5,76 % ne valident pas un avantage du calibrateur. L’actualisation trimestrielle locale donne+173,38 % / DD−44,62 %, contre+297,35 % / DD−40,99 % du témoin. Aucun nouveau profil promu.


# B — actualisation/calibration et budgets de risque

2021–1er octobre 2026 ; 4 000 USD continus ; Oracle et B29 gelés pour les témoins ; SL5/open11 ; frais inclus.
Toutes les périodes ont déjà été explorées. Univers rétrospectif, couverture intraday partielle, aucun changement de production.

| Cas | Rendement | DD intraday | Gagnants | Exposition moyenne |
|---|---:|---:|---:|---:|
| B témoin — identité | +297.35 % | -40.99 % | 37.63 % | 87.63 % |
| B — budget fixe à 60 % | +132.49 % | -28.15 % | 37.32 % | 52.29 % |
| B — Vol20 covariance empirique | +96.14 % | -28.03 % | 36.35 % | 49.58 % |
| B — Vol20 covariance Ledoit–Wolf | +8.90 % | -37.90 % | 35.81 % | 60.84 % |
| B témoin — modèles annuels | +297.35 % | -40.99 % | 37.63 % | 87.63 % |
| B annuel — calibration pool Oracle | +38.12 % | -5.76 % | 51.61 % | 2.62 % |
| B actualisé chaque trimestre — calibration locale | +173.38 % | -44.62 % | 34.97 % | 92.33 % |
| B actualisé chaque trimestre — calibration pool Oracle | +38.12 % | -5.76 % | 51.61 % | 2.62 % |

Les protocoles gelés, contrôles et résultats annuels sont dans les sous-dossiers risk, models et model_replays.
Le témoin à budget fixe réduit utilise risque0,75 %, poids12 % et plafond0,6×. Les deux Vol20 utilisent60séances closes, sans régime ni liquidation forcée.
Les actualisations trimestrielles réservent126séances à la calibration, après purge des labels H10. Le calibrateur pool est monotone, régularisé et pondéré par date.
Les filtres AUC de calibration locale sont conservés au sein de chaque paire, afin d’isoler le changement de calibration. Ils ne mesurent pas l’AUC du nouveau score pool.

## 10 décembre 2026 — B TOP10 : sorties H5/H15 et budget de baisses communes

Terminé, exploratoire. Du 01/01/2021 au 01/10/2026, 4 000 USD continus, mêmes six modèles annuels causaux et signaux B29 gelés : TOP10 % Oracle → TOP10 LONG, score >0,50 et AUC de calibration ≥0,50. Entrée directe à l'ouverture J+1, position complète, SL5 %, sans TP/trailing/renforcement, sans GPT, régime ni B4. Risque 1,25 %, poids20 %, plafond d'achat1×, capacité margin2×, frais8bps par côté, financement6,5 % annuel. Prix corrigés et replis OHLC historiques inchangés.

| Cas | Capital final | Rendement | DD maximal du replay | Positions gagnantes | Exposition moyenne / capital courant |
|---|---:|---:|---:|---:|---:|
| B témoin H10/open11 — identité vérifiée | 15 894,14 $ | +297,35 % | −40,99 % | 37,63 % | 87,63 % |
| Moitié H5/open6, solde H15/open16 | 7 366,57 $ | +84,16 % | −38,23 % | 36,03 % | 86,61 % |
| Budget volatilité classique20 %, H10 | 7 845,49 $ | +96,14 % | −28,03 % | 36,35 % | 49,58 % |
| Budget de baisses communes, H10 | 4 864,68 $ | +21,62 % | −34,61 % | 37,02 % | 56,92 % |

Sorties fractionnées : floor(quantité initiale/2) à open6, reste à open16 ; une action seule conserve open11. Stop initial conservé sur le solde. Les 2 395 lignes de sortie ne sont pas 2 395 positions indépendantes : 1 571 campagnes entièrement clôturées, gagnantes à36,03 %. Le taux de47,47 % mesuré par ligne de sortie est donc impropre à comparer au témoin.

Baisses communes : matrice PSD non centrée E[min(r,0)min(r,0)ᵀ] sur60 séances closes antérieures ; seules les nouvelles quantités sont réduites, sans liquidation imposée. Seuil18,1513 % fixé avant replay par20 % × médiane du rapport risque baissier/volatilité d'un panier équipondéré sur390 fenêtres antérieures à2021, du18/06/2019 au31/12/2020. Aucune optimisation sur les résultats2021–2026 ; cette normalisation ne garantit pas une exposition réalisée identique.

Conclusion : aucune des deux nouvelles variantes n'améliore le témoin. H5/H15 sacrifie beaucoup de rendement pour une faible réduction du DD. Le budget baissier fait moins bien que Vol20 classique sur rendement et DD, avec davantage d'exposition moyenne. Aucun profil promu, aucun réglage de production modifié. Contrôles comptables, prix et frais PASS pour les quatre cas ; courbe et transactions du témoin reproduites à l'identique. Réserves conservées : univers rétrospectif, intraday partiel, conversions simplifiées, périodes déjà examinées ; aucun nouveau holdout indépendant.

Archives : `artifacts/research/us_b_two_experiments/20261210-v1` ; `protocol.json`, `models-provenance.json`, `comparison.csv`, `annual-comparison.csv`, `comparison.png`, validations et transactions par cas.

## 10 décembre 2026 — B TOP10 : compteur net, plafond80 et pénalité courte après deux SL

Trois protections testées séparément, sans combinaison ni ajustement après résultats. Même B29 annuel et signaux TOP10 % Oracle → TOP10 LONG ; score>0,50/AUCcal≥0,50 ; 4 000 USD continus du01/01/2021 au01/10/2026 ; entrée dailyJ+1, SL5/open11, sans GPT, TP/trailing/renforcement/régime/B4. Risque1,25 %, poids20 %, vingt positions, minimum50USD, plafond achats1× et capacité margin2× ; frais8bps/côté, financement natif. Contrôles de concentration natifs conservés : dix entrées/90jours calendaires, trois pertes consécutives→90jours. Production inchangée.

| Cas | Capital final | Rendement | DD maximal du replay | Gagnants | Exposition moyenne / capital courant |
|---|---:|---:|---:|---:|---:|
| B témoin — identité exacte | 15 894,14 $ | +297,35 % | −40,99 % | 37,63 % | 87,63 % |
| Compteur de pertes après frais | 9 705,44 $ | +142,64 % | −42,96 % | 36,73 % | 87,16 % |
| Plafond nouvelles entrées80 % | 9 132,59 $ | +128,31 % | −42,42 % | 36,75 % | 71,62 % |
| Deux SL/30séances→demi-taille10séances | 10 158,70 $ | +153,97 % | −45,36 % | 36,29 % | 86,52 % |

Compteur net : seulement la convention des PnL FIFO du compteur de pertes passe des prix bruts aux prix après les frais réels8bps d'achat/vente. Pas d'affectation des dividendes ni du financement au compteur ; leur comptabilité dans le portefeuille reste native. Identifiants, quantités, chronologie et autres limites inchangés.54 vérifications de candidature diffèrent de la convention brute sur la trajectoire effectivement exécutée ; ce ne sont pas54trades exclus.

Plafond80 : seul `risk_config.max_gross_exposure` passe de1 à0,8 pour approuver les nouveaux achats. Risque par entrée et poids maximal inchangés ; aucune liquidation forcée. L'appréciation des titres peut dépasser ce plafond après admission : ce n'est pas une garantie permanente de20 % de cash.

Pénalité courte : deux STOP/STOP_GAP effectivement exécutés sur le même titre dans une fenêtre inclusive de30séances NYSE déclenchent floor(quantité native/2), dès disponibilité du deuxième stop et pendant les dix séances suivantes ; retour à la11e. Un nouveau stop qualifiant prolonge la pénalité. Les deux stops ne doivent pas nécessairement être consécutifs ; les autres contrôles natifs restent actifs.398 déclenchements,409 décisions approuvées en période de pénalité,253 quantités effectivement réduites. Pas de remplacement par le11e candidat, ni utilisation des stops futurs du témoin.

Fenêtre diagnostique identique26/11/2024–08/04/2025, variations aux clôtures : B−39,40 %, compteur net−39,25 %, plafond80−27,66 %, pénalité courte−33,45 %. Les capitaux aux bornes diffèrent après les années antérieures. Le pire DD du plafond80 se déplace àfévrier2021–février2022. Son rendement2021 est−27,74 % contre−13,17 % pour B ; 2023+21,95 % contre+46,95 %. En2026 partiel, la pénalité courte ne gagne que+15,46 % contre+66,61 %. Réduire la baisse ciblée ne suffit pas à améliorer le risque/rendement global.

**Décision : aucune des trois variantes retenue.** Six tests ciblés PASS ; témoin reproduit exactement sur transactions et courbe ; validations prix/frais/comptabilité PASS pour les quatre cas. Revue indépendante PASS : aucun changement de configuration supplémentaire, toutes les quantités de pénalité vérifiées, déclenchements liés aux stops propres au compte, disponibilité et échéances vérifiées. Optimisation du calcul limitée à un raccourci en mémoire avant la fenêtre native de vente à échéance ; aucune modification du moteur de production.

**Essai résultats financiers non lancé :** la table`stock_earnings_calendar` contient21 482lignes, mais les versions actuelles des événements2021–2025 sont observées seulement àpartir du20/09/2026 ; aucune de ces versions n'est antérieure àl'événement. Aucun historique de prévisions datées ne permet de savoir quelles dates étaient annoncées avant les ordres. Les dates effectivement réalisées ne remplacent pas un calendrier connu àJ. L'inventaire SQL est strictement en lecture seule ; pas de substitution utilisant le futur et pas de résultat inventé pour ce quatrième mécanisme.

Archives : `artifacts/research/us_b_targeted_protection/20261210-v1` ; protocole et clarification, `earnings-calendar-audit.json`, `comparison.csv`, `annual-comparison.csv`, `window-comparison.csv`, `comparison.png`, `independent-review.json` et journaux par cas. Limites conservées : univers rétrospectif, prix révisés, intraday partiel/repli OHLC, périodes déjà examinées ; aucun nouveau holdout indépendant ni modification de production.

## 10 décembre 2026 — audit de l'écart B / B + C

Analyse en lecture des replays existants `us_b_c_budget/20261130-v1`, sans nouvel entraînement, appel fournisseur ou replay. Les signaux et la configuration B sont inchangés ; C conserve son calendrier25/20 commun avec Q051. L'écart apparaît dès04/01/2021, pas à l'activation d'une protection en2025 : capital de clôture3910,16USD contre3922,10USD ce premier jour, puis7459,95USD contre3855,75USD àfin2023. C impose un budget25 % même en état normal, lequel concerne87,46 % des dates de décision ;81,09 % des vérifications dont la quantité est modifiée ont lieu en état normal.

Sur4145 vérifications avec une quantité native positive dans le compte B+C :497 inchangées,837 réduites mais positives,2811 ramenées àzéro. Ce sont des vérifications de candidats, pas autant de trades qu'aurait nécessairement acheté B. Parmi les1419 campagnes clôturées par B,736 entrées n'existent pas au même instant dans B+C :281 gagnantes et455 perdantes, ensemble+6495,18USD de PnL aux quantités de B. Ce diagnostic ne constitue pas un ajout réalisable au capital de B+C. Le compte protégé prend aussi645 campagnes différentes, ensemble−500,09USD.

Les683 campagnes communes ont exactement les mêmes prix d'entrée, prix et dates de sortie ;557 quantités sont plus faibles dans B+C,60 identiques et66 plus élevées. Leur différence de PnL est−3956,98USD, liée aux quantités sur ces parcours identiques. Décomposition exacte de l'écart final−11082,08USD : −6495,18USD de campagnes propres àB, −3956,98USD sur campagnes communes, −500,09USD sur campagnes propres àB+C, −129,83USD de solde lié aux positions ouvertes/frais/financement. Les règles ne se résument pas àmultiplier la même courbe par une exposition constante.

Exemples directement tracés : STX10/06/2026 est ramené d'une quantité native1à0 par le budget25 % en état normal ; le trade de B rapporte+34,99 %. ZS08/09/2026 est ramené de5à0, risque courant prévu26,10 % déjàsupérieur aubudget25 % ; trade de B+26,62 %. STX19/05/2026 est acheté4actions par B contre1parB+C, mais cette dernière quantité n'est pas réduite par C àcette date : la trajectoire de capital et les autres contraintes ont déjàchangé (capitaux clôture18/05 :15656,82contre4695,95USD). Ne pas attribuer toutes les différences d'achat àun veto direct ce jour-là.

Le DD de B+C va de4599,65USD le11/02/2021 à2511,16USD le09/04/2025 (−45,41 %) : longue absence de récupération, etnon simple choc d'avril2025. Encomparaison, le DD de B va denovembre2024 àavril2025 (−40,99 %). La volatilité historique60séances des candidats sélectionnés est trèsproche : moyenne annualisée64,31 % pourB et64,25 % pourQ051 ; l'écart n'est donc pas expliqué par une différence générale de volatilité individuelle. Les interactions de sélection/ordre d'admission/portefeuille et la capitalisation diffèrent ; aucune attribution exclusive àlacorrélation ni supériorité future n'est démontrée.

Contrôles de rapprochement PASS. Archives de l'audit : `artifacts/research/us_b_c_gap_audit/20261210-v1` ; `audit.json`, `decision-reasons.csv`, `first-day-sizing.csv`, `baseline-opportunities.csv`, `largest-baseline-winners.csv`, `annual-returns.csv`, `capital-gap.csv`. Aucun changement de production.

## 10 décembre 2026 — B : allocation commune des nouveaux achats, contre C séquentiel

Terminé, hypothèse non retenue dans ce protocole. Trois comptes continus4 000USD,01/01/2021–01/10/2026, modèles B29 et mêmes candidatsTOP10 % Oracle→TOP10 LONG, score>0,50/AUCcal≥0,50. Entrée dailyJ+1,SL5/open11,sans TP/trailing/renforcement/GPT/B4. Risque1,25 %, poids20 %, vingt positions, minimum50USD, plafond achats1×/capacitémargin2×, frais8bps/côté et financement6,5 % natifs.

| Cas | Capital final | Rendement | DD maximal du replay | Gagnants | Exposition moyenne / capital courant |
|---|---:|---:|---:|---:|---:|
| B témoin | 15 894,14 $ | +297,35 % | −40,99 % | 37,63 % | 87,63 % |
| B + C séquentiel — identité exacte | 4 812,06 $ | +20,30 % | −45,41 % | 35,54 % | 62,28 % |
| B + C allocation commune | 4 871,01 $ | +21,78 % | −36,81 % | 36,48 % | 61,73 % |

Calendrier et cibles C25 % normal/20 % alerte identiques, covariance empirique sur60séances closes. Avant les achats, une passe native sans ordre calcule chaque proposition sur le même état du compte inchangé. Les slots disponibles restent attribués selon le rang LONG initial. Un seul coefficient entre0et1 réduit ensuite le panier entier, sous contraintes de covariance, capital disponible, exposition brute et réserve des frais des propositions complètes. Arrondi inférieur en actions entières, exclusion sous le minimum de50USD, contrôle du risque après arrondi, aucune redistribution du reliquat ni promotion du11e candidat. L'admission native est rejouée avec ces quantités comme plafonds ; les positions détenues ne sont ni liquidées ni redimensionnées.

Le contrôle indépendant de mutation de la passe préparatoire s'exécute chaque jour. Les7tests ciblés passent : indépendance de l'ordre des candidats pour le solveur, absence d'utilisation de cours futurs, risque existant/capital, arrondis et absence de remplissage, données manquantes, simulation complète et désactivation identique. Un test dédié couvre l'arrondi supprimant un diversifiant àcorrélation négative : le risque du panier arrondi doit être revérifié.

Les deux contrôles reproduisent exactement les courbes quotidiennes, transactions et événements archivés. Validation prix/comptabilité/frais PASS. Sur1443séances,2964propositions natives avant allocation,1892plans positifs et1892achats effectifs ; aucune réduction native supplémentaire n'a modifié ces quantités.1072plans nuls :7pour les slots,145coefficient nul,820arrondis àzéroaction et100sous le minimum notionnel. Ce sont des propositions sur la trajectoire propre, pas autant de trades perdants évités.

La nouvelle allocation laisse absentes663entrées du témoin au même instant, contre736avec C séquentiel ;241gagnantes du témoin restent absentes, contre281. Les PnL aux quantités de B de ces ensembles absents sont+4204,12USD et+6495,18USD ; diagnostics non ajoutables au capital protégé. Le meilleur décompte d'occasions conservées ne suffit pas àrestaurer le rendement :2026partiel+11,61 %, contre+36,34 % pour C séquentiel et+66,61 % pour B. Variation aux clôtures26/11/2024–08/04/2025 : allocation commune−30,08 %, séquentiel−35,17 %, B−39,40 %.

Conclusion : l'ordre séquentiel contribue àla sélection et au risque, mais le remplacer par un coefficient commun ne résout pas la dégradation économique de B avec ces budgets25/20. DD meilleur que C séquentiel, rendement presque identique et trèsinférieur àB ; réduction du DD de B trop faible au regard des gains sacrifiés. Les actions entières et le minimum d'achat restent contraignants avec4 000USD. Aucun nouveau seuil essayé après lecture des résultats, aucun profil promu ni changement de production. Années déjàexplorées, univers rétrospectif, prix ajustés, intraday partiel/repli OHLC : pas de nouveau holdout indépendant ni garantie de parité live.

Archives : `artifacts/research/us_b_joint_allocation/20261210-v1` ; `protocol.json`, `comparison.csv`, `annual-comparison.csv`, `opportunity-comparison.csv`, `comparison.png` ; plans, décisions et validations par cas. Lanceur : `scripts/research/us_b_joint_allocation_20261210.py` ; mécanique isolée : `scripts/research/b_joint_allocation_20261210.py`.

## 10 décembre 2026 — B : couverture SPY permanente partielle, bêta OLS ou Ridge

Terminé, aucune variante retenue dans ce protocole. Ce test porte sur le portefeuille B29 TOP10 ; il est distinct de l'ancienne expérience E18 sur une stratégie momentum H120. Cinq comptes continus4 000USD,01/01/2021–01/10/2026, mêmes modèles annuels causaux et signaux B, TOP10 % Oracle→TOP10 LONG, score>0,50/AUCcal≥0,50. Entrée dailyJ+1 sans confirmation, position complète, SL5/open11, sans TP/trailing/renforcement/anti-SL/B4/régime. Risque LONG1,25 %, poids20 %, vingt positions, minimum50USD, plafond nouvelles admissions LONG1×, capacité brute totale margin2× partagée avec SPY. Aucun nouveau modèle directionnel entraîné.

**Mesure commune : DD aux clôtures pour les cinq cas.** La base ne contient aucun intraday SPY qualifié ni distribution SPY dans les deux tables inspectées. Les vrais cours journaliers SPY sont disponibles dans les données figées de B ; ouverture et clôture uniquement, aucune trajectoire5m inventée. Entre les deux, l'observation d'ouverture est conservée. Les achats LONG ont lieu seulement à l'ouverture, les positions conservant leurs sorties natives5m ou repli OHLC qualifié. Ce manque de prix SPY intraday empêche de certifier un DD intraday commun ; les diagnostics5m mixtes sont conservés comme non qualifiés. B est identique sur sa courbe quotidienne et ses transactions : le−39,40 % ci-dessous est sa mesure aux clôtures, contre−40,99 % dans l'ancienne mesure du replay mixte.

| Cas | Capital final valorisé | Rendement | DD maximal aux clôtures | Taux gagnant LONG | Exposition moyenne LONG / couverture, aux clôtures |
|---|---:|---:|---:|---:|---:|
| B témoin | 15 894,14 $ | +297,35 % | −39,40 % | 37,63 % | 84,67 % / 0 % |
| B + couverture25 %, OLS | 10 942,16 $ | +173,55 % | −47,39 % | 37,51 % | 84,85 % / 31,27 % |
| B + couverture25 %, Ridge | 9 118,94 $ | +127,97 % | −43,35 % | 36,90 % | 84,06 % / 26,77 % |
| B + couverture50 %, OLS | 7 117,77 $ | +77,94 % | −47,41 % | 36,60 % | 84,35 % / 63,85 % |
| B + couverture50 %, Ridge | 6 959,47 $ | +73,99 % | −47,22 % | 37,15 % | 84,57 % / 59,38 % |

Le pourcentage25/50 représente une fraction de l'exposition au bêta, pas une fraction fixe du capital. Chaque ouverture, après les admissions natives LONG, vente à découvert d'un nombre entier de parts SPY égal à floor(max(somme quantité×cours observé×bêta,0)×fraction/cours SPY). Rééquilibrage une fois par séance, rachats FIFO ; une couverture peut donc subsister après un SL LONG intraday jusqu'à l'ouverture suivante. Aucun choix de régime ON/OFF et aucune liquidation LONG destinée à financer la couverture. Les quantités LONG évoluent néanmoins avec le capital réellement partagé et la marge disponible ; ce n'est pas une soustraction artificielle de rendement SPY à la courbe originale.

Bêtas : rendements en cours seuls, covariance/variance sur60séances closes complètes jusqu'à J, jamais J+1. Ridge rétrécit vers un bêta1 avec alpha20 fixé avant simulation, régresseur SPY centré/standardisé et intercept non pénalisé ; formule vérifiée contre sklearn.Ridge. Pas de recherche des meilleurs coefficients sur les résultats2021–2026. Si un historique requis manque, échec explicite, sans remplacement par un bêta arbitraire.

Comptabilité : frais8bps par opération sur LONG et couverture, financement LONG6,5 %/252 appliqué au cash diminué des produits d'entrée des shorts restants, produits SPY bloqués, aucun intérêt créditeur. Coût d'emprunt SPY supposé3 %/252, sans certification des disponibilités/locates ni des taux historiques.23distributions SPY2021Q1–2026Q3 sont figées avec date ex, date de paiement et montant USD, d'après [DividendHistory](https://dividendhistory.org/payout/SPY/) et rapprochement2021Q4–2026Q3 avec [Stock Analysis](https://stockanalysis.com/etf/spy/dividend/), pages consultées le10/12/2026. Dette reconnue à l'ex-date sur la quantité détenue la veille, débit cash à la date de paiement ; un rachat après l'ex-date n'efface pas cette dette. La distribution de septembre2026 payable après la fin du test reste bien déduite du capital valorisé.

Les frais/emprunt/dividendes spécifiques à SPY atteignent respectivement274,85/367,18/149,90USD pour OLS25,178,52/254,56/106,21USD pour Ridge25,336,12/520,79/228,91USD pour OLS50 et331,61/521,78/230,62USD pour Ridge50. La couverture perd aussi sur le cours SPY, de−1395,78à−2816,19USD selon le cas. Exemple OLS25 : écart final àB−4951,98USD, rapproché exactement en−2654,60USD de résultat net de couverture et−2297,38USD de changement du livre LONG après ses propres frais/financement. Les arrondis, l'ordre d'admission et le capital disponible modifient les transactions ; ne pas attribuer toute la différence aux seuls frais SPY.

La capacité brute2× limite95rééquilibrages OLS50 et29Ridge50. Elle est contrôlée aux admissions/rééquilibrages, sans liquidation forcée pour une dérive de cours : ratios bruts maximaux aux clôtures2,0296× et2,0216×. Les règles complètes de maintenance de marge, rappels de prêt et restrictions broker ne sont pas reproduites. Les statistiques de trades gagnants du tableau concernent uniquement les campagnes LONG, sans mélanger les rachats de couverture.

Le diagnostic26/11/2024–08/04/2025 donne B−39,40 %, OLS25−42,20 %, Ridge25−27,37 %, OLS50−23,61 %, Ridge50−40,75 %. Le bénéfice éventuel dans cette fenêtre ne résout pas le DD global : OLS50 a déjà perdu47,41 % entre février et décembre2021, tandis qu'OLS25 subit47,39 % entre décembre2023 et avril2025. OLS25 améliore2022(+67,28 % contre+46,16 % pourB) mais dégrade2024(−17,65 % contre+12,13 %). Aucune supériorité stable de Ridge n'est observée.

Sept tests ciblés PASS : absence de capital créé par la vente short, financement bloqué, FIFO, dividendes/échéance, emprunt, bêta causal/Ridge, actions entières/marge et échec sur bêta manquant. Validations des cinq cas PASS ; contrôle B strictement identique. Un second calcul indépendant relit les événements, les cours qualifiés et les droits à dividendes, reconstruit les7215soldes quotidiens et chaque cible de couverture : erreur absolue maximale1,33×10⁻¹⁰USD, tous les frais/intérêts/emprunts/dividendes rapprochés. Aucun appel réseau pendant les replays, aucune écriture SQL partagée, aucun appel GPT, aucun ordre broker ni changement de production. SHORT reste un adaptateur de recherche isolé.

Conclusion : couverture permanente25/50 % non retenue pour B dans ces conditions. Chaque cas réduit le rendement et aggrave le DD maximal aux clôtures. Cela ne réfute pas toutes les autres fréquences ou formes de couverture ; aucune variante supplémentaire n'a été optimisée après observation. Limites conservées : univers rétrospectif, prix révisés/ajustés, couverture intraday LONG partielle, années déjà explorées, coûts d'emprunt supposés, absence de nouveau holdout indépendant et de parité complète avec le broker.

Archives : `artifacts/research/us_b_spy_hedge/20261210-v1` ; protocole/scellés, `comparison.csv`, `annual-comparison.csv`, `capital-comparison.csv`, `comparison.png`, `window-comparison.csv`, `drawdown-episodes.csv`, `capital-gap-attribution.csv`, `independent-review.json`, journaux/transactions/reconstitutions par cas. Lanceur : `scripts/research/us_b_spy_hedge_20261210.py` ; comptabilité isolée : `scripts/research/b_spy_hedge_20261210.py` ; contrôle indépendant : `scripts/research/review_b_spy_hedge_20261210.py`.

## 12 décembre 2026 — B, qualification LONG et maîtrise du drawdown

[Rapport complet, courbes, règles et fichiers](../backtesting/us_b_qualification_20261212.md). Replays 2021–1er octobre 2026, 4 000 $ sans remise à zéro, modèles annuels avant GPT. Douze simulations, dix résultats après consolidation. Témoins B (+297,35 %, DD −40,99 %) et Q051 Vol20 + régime TOP10 (+162,74 %, DD −17,58 %) reproduits exactement. Couverture cinq minutes partielle. Aucune promotion en production.

M1. Score brut +65,13 % et recalibrage monotone +90,40 %, avec DD respectifs de −50,39 % et −48,87 %. Qualification AUC indépendante +62,84 %, DD −17,29 %, exposition 24,53 %. Sur 10 448 propositions, 6 657 ont des scores constants dans le bloc de vérification. M2. Régression logistique commune B29 + rang Oracle, AUC quotidienne 0,532, taux gagnant des signaux 36,63 % contre 35,39 % pour B. Une fois le portefeuille rejoué, rendement −5,58 %, DD −38,35 %. Aucun gain robuste.

R1. Répartition initiale B/protégé 25/75 +55,98 %, DD −27,20 %. 50/50 +143,95 %, DD −28,08 %. La réduction de capital et de places modifie fortement les achats. R2. Budget B 25 % sur les entrées +46,50 %, DD −41,78 %. Avec réduction des détenus au-dessus de 30 %, +48,56 %, DD −42,59 %. Deux déclenchements seulement.

L1. Sur les quatre dates v12 arrivées à échéance, TOP5 GPT et TOP5 LONG obtiennent chacun 10 gagnants sur 20. Quarante signaux sur dix-huit titres distincts, fenêtres communes. Données insuffisantes pour conclure. Aucun appel GPT supplémentaire. [Archives](../../artifacts/research/us_b_qualification/20261212-v1/).

## 12 décembre 2026 — Espérance nette après Oracle et B

[Rapport et courbes](../backtesting/us_b_expected_value_20261212.md). Six millésimes annuels, trois modèles LightGBM par année pour la probabilité de réussite et les montants conditionnels gagnants et perdants. B29 et rang Oracle. Quatre replays de janvier 2021 au 1er octobre 2026, 4 000 $ et SL5/open11.

Le seul reclassement des choix de B atteint +364,60 %, DD −38,60 %, réussite 36,02 % contre +297,35 %, DD −40,99 %, réussite 37,63 % pour B. Filtre supplémentaire espérance strictement positive +180,61 %, DD −38,09 %. Classement élargi aux candidats Oracle disponibles +278,05 %, DD −46,03 %. Les quantités sur 614 transactions communes expliquent 2 769 $ des 2 818 $ de gains clôturés supplémentaires du reclassement. DD annuel plus profond cinq périodes sur six. Couverture cinq minutes partielle. Recommandation de suivi séparé du seul reclassement, sans changement du batch.

## 2026-12-12 — Sensibilité du reclassement de B au capital de départ

[Rapport et courbes](../backtesting/us_b_ev_capital_20261212.md). Dix portefeuilles vérifiés sur les mêmes 1 443 séances, dont huit nouveaux replays. Le reclassement améliore rendement et DD maximal à 4 000, 8 000 et 10 000 $. À 6 000 $ le rendement est proche et le DD réduit. À 2 000 $ le rendement passe de +205,38 % à +178,32 % et le DD de −40,12 % à −44,24 %. Taux gagnant inférieur pour les cinq montants. Couverture intrajournalière partielle. Les différents capitaux partagent les mêmes données historiques. Conserver la sélection B et évaluer le reclassement séparément, sans changement de production.


## 2026-12-12 — Variables Oracle et trajectoires pour B et le reclassement

[Étude et résultats annuels](../backtesting/us_b_incremental_features_20261212.md). Sélection sur 2021–2023, réentraînements annuels et évaluation sur 2024–2026 partiel. Gain net moyen par signal du TOP10 B à +0,628 % contre +0,338 %, +0,507 % et +0,486 % avec les trajectoires de 20, 30 et 50 séances. Pour le reclassement, la fenêtre de 30 séances améliore le premier rang mais dégrade le TOP3 sur chacune des années. Aucun changement de production. Mesures sur signaux indépendamment du capital disponible.


## 2026-12-12 — Profil C Q051 TOP10 et reclassement par espérance

[Rapport, courbes et résultats annuels](../backtesting/us_c_ev_20261212.md). Sur 1 443 séances, le profil C témoin est reproduit à +200,71 %, DD −23,77 %. Reclassement permanent +66,70 %, DD −34,53 %. Avec exclusion des espérances négatives +66,17 %, DD −28,40 %. Reclassement seulement en alerte +191,44 %, DD −28,22 %. Aucune des variantes retenue pour C. Couverture intrajournalière partielle, aucune modification du batch.


## 2026-12-12 — P1, rang Oracle à la clôture H5 et vente à l’ouverture H6

[Six replays et attribution](../backtesting/us_oracle_exit_h5_20261212.md). Témoins B et C reproduits. Sortir hors TOP10 % ou TOP20 % aggrave le DD maximal sur les deux profils. Seul B hors TOP20 % gagne 116,29 $ de plus, DD −46,01 % contre −40,99 %. Les quatre variantes aggravent la perte entre fin novembre 2024 et début avril 2025. Règle non retenue. Aucune modification du batch.

## 2026-12-12 — P2, plafond d’achat selon les baisses nocturnes

[Rapport et comparaison](../backtesting/us_gap_size_20261212.md). Quatre nouveaux portefeuilles et deux témoins P1 vérifiés. Moyenne des trois pires baisses nocturnes sur 60 séances. Réduction individuelle peu convaincante. Sur B, le plafond commun aux candidats du jour atteint +309,70 %, DD −37,81 %, contre +297,35 %, DD −40,99 %. L’avance finale dépend de 2026. Les deux variantes dégradent C. Aucun changement de production.

## 2026-12-13 — B2 et reclassement par espérance de gain

[Rapport et courbes](../backtesting/us_b2_ev_20261212.md). Sur les mêmes 10 492 signaux et avec les mêmes plafonds journaliers, B2 reclassé obtient +306,67 %, DD −42,56 %, contre +309,70 %, DD −37,81 % pour B2 et +364,60 %, DD −38,60 % pour B reclassé. Combinaison écartée, aucun changement du batch.

## 2026-12-13 — P3, espérance de gain et risque marginal du portefeuille B

[Rapport et courbes](../backtesting/us_b_marginal_20261213.md). Cinq simulations vérifiées sur 1 443 séances et 10 492 signaux. T3, risque marginal baissier sur 60 séances, atteint +372,93 %, DD −34,36 %, taux gagnant 35,95 % contre +364,60 %, DD −38,60 %, 36,02 % pour T0. Du 26 novembre 2024 au 8 avril 2025, T3 perd 27,81 % contre 24,70 % pour T0. Les quatre variantes aggravent les pertes sur cette période. Gain lié aux quantités sur les opérations communes, robustesse à vérifier. Aucun changement de production.

## 2026-12-13 — Robustesse de T3 au capital initial

[Rapport et courbes](../backtesting/us_b_marginal_capital_20261213.md). Dix portefeuilles T0/T3 vérifiés. T3 améliore le rendement et le DD maximal à 2 000 $ et 4 000 $ uniquement. Rendement inférieur à 6 000, 8 000 et 10 000 $. La plus longue période sous le précédent sommet aux clôtures diminue de 107 à 198 séances aux cinq montants. T0 reste le témoin. Aucun changement du batch.

## 2026-12-13 — T0 et T3, fractions, répartition proportionnelle et budget quotidien

[Rapport et courbes](../backtesting/us_b_allocation_20261213.md). Trente simulations supplémentaires et dix témoins reproduits. Seules les fractions à 2 000 $ améliorent simultanément le rendement et le DD des deux profils. À 4 000 $, T3 fractionné atteint +377,86 %, DD −42,52 % contre +372,93 %, DD −34,36 %. Le budget quotidien de 10 % réduit le DD dans neuf cas sur dix et dégrade systématiquement le rendement. Aucun changement du batch.

## 2026-12-13 — P4, comparaison à budget de volatilité commun

[Rapport et courbes](../backtesting/us_p4_budget_20261213.md). Q051, B, B2, T0 et T3, avec et sans budget C de 25 % ou 20 %. 50 simulations, 15 contrôles reproduits. Avec budget, C sur Q051 présente le DD le plus faible aux cinq capitaux. À 4 000 $, C obtient +200,71 %, DD −23,77 %, contre +77,84 %, DD −33,57 % pour T3 protégé. Rendement de C très sensible au capital initial. Aucun changement du batch.

## 2026-12-13 — P5, optimisation du drawdown conditionnel

[Rapport et courbes](../backtesting/us_p5_cdar_20261213.md). 40 variantes et 20 contrôles sur T0 et T3. Aucune variante n’atteint simultanément +250 % de rendement cumulé et moins de 25 % de perte maximale. P5-D réduit le DD dans les dix cas mais réduit aussi systématiquement le rendement. T3 avec P5-B varie de +149,33 % à +565,39 % selon le capital. Aucun changement du batch.

## 2026-12-13 — P2, comparaison des classements aux permutations aléatoires

[Rapport et courbes](../backtesting/us_p2_random_ranks_20261213.md). 10 000 simulations à listes B inchangées. Parmi 1 000 tirages de l’ordre des achats, 27 atteignent le rendement médian de T0 sur les cinq capitaux et 39 celui de T3. En ne mélangeant que les espérances positives, ces nombres passent à 39 et 61. À 4 000 $, T3 gagne 35,95 % de ses trades contre 36,60 % pour la médiane des mélanges complets. Sensibilité importante au capital. Aucun changement du batch.

## 2026-12-13 — P3, décision de maintien ou de sortie d’une position

[Rapport et courbes](../backtesting/us_hold_exit_20261213.md). Six modèles annuels entraînés sur le TOP Oracle historique. Dix témoins T0 et T3 reproduits et vingt simulations de vente anticipée. À 4 000 $, le suivi quotidien de T3 augmente le taux gagnant de 35,95 % à 40,03 %, avec un rendement ramené de +372,93 % à +257,67 % et un DD dégradé de −34,36 % à −40,55 %. La décision à H5 sur T3 améliore simultanément rendement et DD pour un seul des cinq capitaux. Maintien des sorties témoins. Aucun changement de production.

## 2026-12-13 — P4, modèle de risque de chute nocturne

[Rapport et courbes](../backtesting/us_p4_overnight_20261213.md). Six modèles annuels. Sur 10 465 signaux d’achat évaluables, AUC 0,639 et 45 chutes de plus de 5 % détectées sur 168. Les 1 970 alertes comprennent aussi 69 hausses de plus de 5 %. Dix témoins reproduits et quarante variantes sur T0 et T3. Six améliorent simultanément rendement et drawdown, aucune à 4 000 $. Les quatre protections aggravent la perte de fin 2024 à début avril 2025 à 4 000 $. Règles écartées. Aucun changement de production.

## 2026-12-13 — P6, Kelly sous contrainte de risque

[Rapport et courbes](../backtesting/us_p6_kelly_20261213.md). 220 simulations dont 160 variantes Kelly. Cinq améliorent le rendement et le DD de leur témoin, aucune avec 4 000 $ au départ. Sur T3 ajusté avec contrainte de portefeuille, les 44 signaux sans score changent le résultat de +68,37 % et DD −34,50 % en mode strict à +144,12 % et DD −26,02 % en conservant la taille habituelle sur ces signaux. Aucune variante Kelly ne combine rendement de 250 % et DD limité à 25 %. Maintien des témoins, aucun changement de production.

## 2026-12-13 — Calibration progressive des espérances après P6

[Rapport et courbes](../backtesting/us_ev_online_20261213.md). Trois corrections utilisant uniquement les résultats arrivés à échéance sur les candidats B. C2 réduit le biais annuel absolu moyen de 1,022 à 0,612 point, mais l’amélioration de l’erreur quadratique par signal reste incertaine. Sur 120 variantes, six améliorent le rendement et le DD du témoin, aucune avec Kelly. Le cas T3 C2 à 6 000 $ et +376,61 % retombe à environ +247 % pour un dollar de plus ou de moins. Aucun changement de production.

## 2026-12-13 — Stabilité face au capital initial, T0, T3 et C2

[Rapport et comparaison](../backtesting/us_capital_stability_20261213.md). Sur 810 simulations et 72 contrôles complémentaires, T3 avec un portefeuille pilote limité à cinq positions réduit l’écart médian de rendement entre capitaux voisins de 73,89 à 3,67 points. Le rendement médian passe de +319,32 à +287,59 %, le pire DD de −45,87 à −35,46 %. La sensibilité aux frais et les pertes en phase baissière restent importantes. Aucune modification du pipeline.

## 2026-12-13 — Référence T3 avec pilote à cinq positions et objectif DD inférieur à 30 %

[Référence figée](../../scripts/research/references/t3_mirror5_v1.json) · [Rapport et courbes](../backtesting/us_t3_pilot_dd30_20261213.md). Les 45 témoins sont reproduits. Sur 970 configurations distinctes, la taille fixe de 80 % donne le meilleur rendement médian des variantes respectant le seuil aux frais initiaux sur les 45 capitaux, soit +210,69 % et un pire DD de −29,23 %. La taille de 70 % résiste le mieux aux frais élevés et aux creux simultanés parmi les trois réductions fixes soumises à ces contrôles, avec un pire DD simulé de −28,65 %. Référence conservée à taille entière, aucune modification du batch.

## 2026-12-13 — Pilote T3, P1, dimensionnement selon le risque du titre

[Rapport et courbes](../backtesting/us_t3_p1_risk_20261213.md). Sur 2 352 simulations, la variante complémentaire fondée sur le recul intraday des 20 séances précédentes, centrée sur 85 %, atteint +228,19 % de rendement médian et un pire DD de −29,06 % aux frais historiques sur 45 capitaux. À 0,18 % par côté, seuls 9 comptes sur 49 restent sous 30 % de DD. La combinaison des trois mesures à 75 % reste sous 30 % dans tous les tests de frais et de creux, avec un rendement initial médian de +186,92 %. Aucun changement du pilote de référence ni du pipeline quotidien.

## 2026-12-13 — Pilote T3 et P1-A, P2, corrélation entre les positions

[Rapport et courbes](../backtesting/us_t3_p2_corr_20261213.md). Sur 1 176 simulations et 270 contrôles à exposition voisine, aucune des trois règles de corrélation ne conserve 95 % du rendement médian de son témoin. La corrélation des baisses fait passer T3 de +287,59 % à +245,36 % et son pire DD de −35,46 % à −35,30 %. Sur P1-A elle aggrave le pire DD de −29,06 % à −29,57 %. Les trois règles sont écartées. Références et pipeline inchangés.

## 2026-12-13 — Pilote T3 et P1-A, P3, allocation selon la confiance des modèles

[Rapport et courbes](../backtesting/us_t3_p3_confidence_20261213.md). 1 617 simulations et 441 témoins historiques reproduits dans cette grille. Aucun des 360 couples à capital identique ne présente une amélioration simultanée du rendement et du DD face à T3 à 85 % ou P1-A. La combinaison LONG, AUC et espérance sur P1-A réduit le cumul médian de +228,19 % à +218,85 % et aggrave le pire DD de −29,06 % à −29,28 %. Pondérations écartées. Références et pipeline inchangés.

## 2026-12-13 — Pilote T3, P1-A et P1-B, P4, horaires et coûts d’exécution

[Rapport et courbes](../backtesting/us_t3_p4_execution_20261213.md). 3 330 simulations dont 135 témoins reproduits. Sur 948 signaux comparables à 4 000 $, avec 0,08 % de frais et 0,10 % de glissement par côté, P1-A passe de +123,22 % / DD −29,47 % à l’ouverture à +151,18 % / DD −25,47 % à 9 h 45. Avec 5 % d’achats manqués, les deux métriques s’améliorent ensemble dans 93 tirages sur 100. L’intervalle estimé du gain par signal inclut zéro. Couverture intraday partielle. Observation prospective proposée, sans modification du pipeline.

## 2026-12-14 — P2 brut + P4 : reclassement MAX (effet « loterie »)

Terminé, **NO_GO**. Hypothèse tirée de Bali, Cakici et Whitelaw (2011) : les titres à forte hausse journalière récente rapportent moins ensuite. MAX = plus forte hausse journalière des 21 séances closes jusqu'à J. Diagnostic préalable sur les 1 032 trades du témoin, terciles par année : gagnants 41,45 % / 40,35 % / 34,78 % et gain net moyen +1,67 % / +1,18 % / +0,21 % du tercile bas au tercile haut, écart 1,50 point, IC95 par dates [0,10 ; 2,91], tercile bas meilleur six années sur six. Six variables regardées, période déjà explorée.

Replay du 01/01/2021 au 01/10/2026, mêmes signaux B29, pilote T3 à cinq positions, P2 brut + P4, SL5/open11. Quatre règles figées avant simulation, appliquées après le classement du pilote : tiers supérieur des candidats du jour, ou MAX supérieur au quantile 2/3 des candidats des 252 séances précédentes (neutre sous 200 valeurs) ; titres placés en fin de classement ou exclus, avec remplacement par les candidats suivants. 3 031 et 3 663 candidats marqués sur 10 492. 100 simulations : cinq capitaux, frais 8 et 18 pb, avec et sans protection mixte. Témoins reproduits exactement.

| Cas, 4 000 $, 8 pb, sans mixte | Rendement | DD aux clôtures | DD crise 2025 | Gagnants |
|---|---:|---:|---:|---:|
| Témoin P2 brut + P4 | +288,45 % | −21,87 % | −21,87 % | 38,86 % |
| MAX en fin de classement, tiers du jour | +168,80 % | −28,29 % | −28,29 % | 37,97 % |
| MAX exclu, tiers du jour | +164,85 % | −28,61 % | −28,61 % | 37,62 % |
| MAX en fin de classement, seuil 252 séances | +78,71 % | −30,69 % | −30,69 % | 36,77 % |
| MAX exclu, seuil 252 séances | +76,77 % | −23,61 % | −23,61 % | 37,54 % |

Aucune des 80 variantes ne dépasse le rendement de son témoin ; écart médian de −85 à −160 points selon la règle. Le taux gagnant baisse dans tous les cas : les remplaçants font moins bien que les titres écartés. L'écart descriptif sur les trades exécutés ne se transforme pas en règle de sélection. Aucun autre seuil essayé après lecture, aucun changement du batch. Univers rétrospectif, couverture cinq minutes partielle, pas de nouveau holdout.

Archives : `artifacts/research/us_p2p4_max_gz/20261214-v1` ; `max_replay.py`, `simulations_max.csv`, `courbes_max.parquet`, `diagnostic_loterie.csv`.

## 2026-12-14 — P2 brut + P4 : exposition continue selon le drawdown (Grossman-Zhou)

Terminé, **aucune variante retenue ; compromis DD/rendement mesuré**. Règle de Grossman et Zhou (1993) : exposition proportionnelle à la marge restante avant la perte maximale tolérée D. Après la clôture J, dd = 1 − capital / sommet des clôtures ; les nouveaux achats de J+1 sont multipliés par clip(m × (1 − dd / D), plancher, 1). Positions détenues, SL5 et H11 inchangés, aucune vente forcée. Sept règles figées avant simulation : D 20 % ou 30 %, m 1 ou 2 (taille entière jusqu'à dd = D/2), sommet historique ou glissant sur 252 séances, plancher 25 %. Même témoin et mêmes dix configurations que l'essai MAX, avec et sans mixte : 160 simulations, témoins reproduits exactement.

| Cas, 4 000 $, 8 pb, sans mixte | Rendement | DD aux clôtures | DD crise 2025 | Rebond avril–juin 2025 | Exposition moyenne |
|---|---:|---:|---:|---:|---:|
| Témoin P2 brut + P4 | +288,45 % | −21,87 % | −21,87 % | +32,40 % | 70,14 % |
| D30, m2 | +249,70 % | −21,28 % | −21,28 % | +26,29 % | 68,65 % |
| D30, sommet 252 séances | +166,57 % | −19,32 % | −17,44 % | +17,40 % | 53,50 % |
| D20, m2, sommet 252 séances | +159,98 % | −22,19 % | −17,58 % | +16,16 % | 56,32 % |
| D30 | +135,90 % | −19,96 % | −17,19 % | +17,53 % | 50,80 % |
| D20 | +109,56 % | −16,24 % | −14,17 % | +13,63 % | 41,55 % |
| D20, m2 | +99,37 % | −18,83 % | −17,09 % | +18,07 % | 48,18 % |

Sur les dix configurations sans mixte, D20, D30 et D30/252 réduisent le DD global et celui de 2025 dans dix cas sur dix, mais aucune des 140 variantes n'améliore le rendement, et le rapport rendement/DD n'est meilleur que dans quatre cas sur 140. D20 ramène le pire DD de −28,61 % à −17,53 % pour un rendement médian de +89,21 % contre +208,88 %. D30 passe sous le DD de crise de SPY dividendes réinvestis (−18,76 %) dans huit cas sur dix, avec un rendement supérieur à celui de SPY (+119,77 %) seulement aux frais de 8 pb. Le plancher 25 % n'est jamais atteint avec D30 (facteur minimal 0,33) : résultats identiques. D20/m2 à 18 pb finit entre −8 % et −6 % : l'exposition reste bloquée près de zéro après la baisse, défaut connu du sommet historique. La plus longue période sous le sommet passe de 374 séances à 435–709 à 4 000 $ et 8 pb. Avec la protection mixte, mêmes conclusions.

Conclusion : la réduction du drawdown s'obtient par une baisse d'exposition plus coûteuse que proportionnelle, et le rebond de 2025 est amputé de moitié. Réduction limitée aux nouveaux achats ; l'allègement continu des positions détenues n'est pas testé. Aucun seuil ajusté après lecture, aucun changement du batch. Mêmes limites que ci-dessus.

Archives : `artifacts/research/us_p2p4_max_gz/20261214-v1` ; `gz_replay.py`, `simulations_gz.csv`, `courbes_gz.parquet`.
## 2026-12-14 — P2 brut + P4 : drawdown de début 2025 et protection mixte

Terminé, **protection mixte 10/5/6/75 avec allègement de 50 % des perdantes intégrée** au backtest, au portefeuille virtuel `P2-P4-MIXED` et aux ordres PAPER (PR #2, options activées par défaut, jamais en LIVE). Entrée rédigée après les deux essais ci-dessus mais antérieure dans la journée.

Diagnostic. Du 27/11/2024 au 25/02/2025, SPY −0,77 %, action médiane des 1 175 titres archivés −7,93 %, portefeuille −13,88 %. Treize rachats dans les dix séances suivant un stop pèsent 39,6 % de la perte ; industrie et énergie 66,7 %. En février 2025, douze achats sur treize finissent sur stop. La perte précède la baisse de SPY : largeur de marché et qualité des signaux dégradées. SPY utilisé en cours seuls (+103,56 %, DD −25,36 %, crise −19,00 %) ; dividendes réinvestis +119,77 %, DD −24,50 %, crise −18,76 %.

Campagnes, 01/01/2021–01/10/2026, cinq capitaux et frais de 8 ou 18 pb, témoin reproduit. 90 simulations : largeur de marché MM50, fréquence des stops, limitation des rachats après stop et leur combinaison détruisent le rendement ou déplacent le DD vers 2022. 820 simulations : fréquence des stops seule et mixte avec la sous-performance face à SPY. 300 simulations : adaptation temporaire des positions détenues, dont 80 de sensibilité aux frais.

| Cas, 4 000 $, 8 pb | Rendement | DD aux clôtures | DD intraday | DD crise 2025 | Rebond avril–juin 2025 |
|---|---:|---:|---:|---:|---:|
| Témoin P2 brut + P4 | +288,45 % | −21,87 % | −23,87 % | −21,87 % | +32,40 % |
| Mixte 10/5/6/75, achats seuls | +277,17 % | −21,74 % | −23,25 % | −21,39 % | — |
| **Mixte 10/5/6/75 + vente de 50 % des perdantes** | **+279,02 %** | **−21,09 %** | **−22,61 %** | **−20,60 %** | **+32,32 %** |
| SPY 40/3/50 + vente de 50 % des perdantes | +252,23 % | −19,37 % | −20,31 % | −18,73 % | +32,33 % |

Règle retenue : après la clôture, rendement du compte négatif sur dix séances, retard d'au moins cinq points sur SPY et au moins six stops parmi les dix dernières sorties ; nouveaux achats à 75 %, vente unique de la moitié des lignes perdantes à l'activation, rachat tenté à la désactivation. Elle améliore les trois DD dans dix configurations sur dix, pour un coût médian de 11,90 points de rendement. La variante SPY 40/3/50 perd son avantage sur SPY dès 5 pb de frais supplémentaires. Les dix configurations partagent les mêmes données : risque de surapprentissage, validation prospective en portefeuille virtuel et PAPER.

Archives : `artifacts/research/us_p2p4_mixed_protection/20261214-v1` ; scripts, `simulations90.csv`, `simulations820.csv`, `positions220.csv`, `bilan_positions.csv`, `couts_positions.csv`, `attribution.csv`.

## 2026-12-14 — P2 brut + P4 : évitement des publications de résultats estimées

Terminé, **NO_GO pour l'évitement**. Le calendrier `stock_earnings_calendar` ne couvre que 58 des 293 titres tradés avant 2026. Contournement : historique public EDGAR des 8-K item 2.02, 10 535 publications depuis juin 2019 pour 343 des 412 titres candidats. Date estimée à la clôture J avec les seuls dépôts antérieurs ou égaux à J : quatrième publication précédente + 364 jours, sinon dernière + 91 jours ; publications à moins de 30 jours fusionnées. Candidat marqué si la date estimée tombe entre J − 30 jours et l'entrée + 17 jours.

Qualité de l'estimation sur 10 492 candidats : 15,0 % marqués, 85,1 % des publications réelles détectées, 77,1 % des marquages confirmés, erreur d'au plus sept jours dans 88,3 % des cas. Sur les 1 032 trades du témoin, les 143 marqués ont plus de stops sur gap (12,59 % contre 7,09 %) mais un gain net moyen supérieur (+2,05 % contre +0,85 %, écart 1,20 point, IC95 par dates [−0,81 ; 3,25]) : cohérent avec la prime d'annonce de Frazzini et Lamont (2007), non significatif ici.

Quatre règles figées avant simulation, plus deux bornes non causales utilisant les dates réelles. 140 simulations, mêmes dix configurations, avec et sans mixte ; témoins reproduits exactement.

| Cas, 4 000 $, 8 pb, sans mixte | Rendement | DD aux clôtures | DD crise 2025 | Gagnants |
|---|---:|---:|---:|---:|
| Témoin P2 brut + P4 | +288,45 % | −21,87 % | −21,87 % | 38,86 % |
| Demi-taille sur les marqués | +206,53 % | −20,67 % | −20,67 % | 38,77 % |
| Marqués exclus, avec remplacement | +186,69 % | −26,45 % | −21,87 % | 37,84 % |
| Marqués en fin de classement | +172,03 % | −25,03 % | −24,76 % | 37,78 % |
| Marqués non achetés, sans remplacement | +169,89 % | −19,67 % | −19,26 % | 39,36 % |
| Dates réelles, exclus avec remplacement (non causal) | +157,07 % | −30,08 % | −20,37 % | 38,20 % |
| Dates réelles, non achetés (non causal) | +138,79 % | −20,07 % | −19,02 % | 39,12 % |

Aucune des 120 variantes ne dépasse le rendement de son témoin ; écart médian de −46 à −114 points. Demi-taille et non-achat réduisent le DD dans dix cas sur dix par simple baisse d'exposition (59,85 % contre 70,14 %). Même une connaissance parfaite des dates dégrade le résultat : un calendrier PIT payant ne se justifie pas pour cet usage. Le biais inverse, favoriser les publications proches, n'est pas testé. Aucun seuil ajusté après lecture, aucune écriture SQL, aucun changement du batch. Titres sans 8-K 2.02 (déposants étrangers, 13 sans identifiant) jamais marqués ; univers rétrospectif, couverture cinq minutes partielle.

Archives : `artifacts/research/us_p2p4_earnings_dates/20261214-v1` ; `filings.csv`, `earnings_fetch.py`, `earnings_replay.py`, `simulations_resultats.csv`, `courbes_resultats.parquet`.
## 2026-12-14 — P2 brut + P4 : priorité ou taille majorée près des publications de résultats

Terminé, **aucune variante retenue**. Hypothèse inverse de l'essai précédent, formulée après lecture de son diagnostic : prime d'annonce de Frazzini et Lamont (2007). Même marquage causal par date estimée, 1 571 candidats sur 10 492 et 143 achats du témoin. Trois règles figées avant simulation : candidats marqués placés en tête du classement du pilote ; achats marqués multipliés par 1,25 ou 1,5 sur le compte, dans la limite du poids de 20 % et des liquidités. Une borne non causale avec les dates réelles. 100 simulations, mêmes dix configurations, avec et sans mixte ; témoins reproduits exactement.

| Cas, 4 000 $, 8 pb, sans mixte | Rendement | DD aux clôtures | DD crise 2025 | Gagnants | Exposition moyenne |
|---|---:|---:|---:|---:|---:|
| Témoin P2 brut + P4 | +288,45 % | −21,87 % | −21,87 % | 38,86 % | 70,14 % |
| Marqués en tête | +224,60 % | −30,45 % | −30,45 % | 36,77 % | 69,51 % |
| Marqués en tête, dates réelles (non causal) | +82,91 % | −35,15 % | −35,15 % | 35,37 % | 68,70 % |
| Taille × 1,25 sur les marqués | +315,50 % | −23,14 % | −23,14 % | 38,86 % | 71,53 % |
| Taille × 1,5 sur les marqués | +313,48 % | −23,60 % | −23,60 % | 38,86 % | 71,94 % |

Classement en tête : rendement et DD dégradés dans vingt cas sur vingt, y compris avec les dates réelles. Comme pour MAX, modifier l'ordre d'achat remplace de bons candidats par de moins bons. Taille majorée : rendement supérieur dans vingt cas sur vingt, de +11 à +45 points, mais DD de crise 2025 aggravé dans vingt cas sur vingt et DD global amélioré dans au plus deux cas sur dix. Le passage de 1,25 à 1,5 change peu : les plafonds de poids et de liquidités limitent la majoration.

Placebo à 4 000 $ et 8 pb : même majoration de 1,25 appliquée à 300 tirages aléatoires d'achats au même taux de 13,76 %. Rendement médian +297,65 %, DD médian −22,97 %, 214 tirages au-dessus du témoin ; 22 tirages sur 300 font au moins aussi bien que la majoration près des publications. L'essentiel du gain vient donc du surcroît d'exposition ; la part propre aux publications, environ 18 points au-dessus de la médiane des tirages, n'est pas significative au seuil de 5 %.

Conclusion : pas de règle retenue ; l'hypothèse reste ouverte pour un suivi prospectif mais va à l'encontre de l'objectif de réduction du DD. Aucun seuil ajusté après lecture, aucune écriture SQL, aucun changement du batch. Mêmes limites que l'essai précédent.

Archives : `artifacts/research/us_p2p4_earnings_dates/20261214-v1` ; `earnings_favor.py`, `earnings_placebo.py`, `simulations_resultats_favor.csv`, `courbes_resultats_favor.parquet`, `placebo_resultats_x125.csv`.
## 2026-12-14 — P2 brut + P4 : Sharpe déflaté après les essais multiples

Terminé, **avantage non significatif une fois corrigé du nombre d'essais**. Méthode de Bailey et López de Prado (2014), sans nouveau replay. 510 courbes `equity-daily.csv` archivées, dont 183 couvrent toute la période 2021–1er octobre 2026 ; 154 courbes de cette session à 4 000 $ et 8 pb. 281 courbes distinctes après retrait des reproductions identiques. Rendements quotidiens aux clôtures, taux sans risque nul.

Sharpe annualisé des 281 essais : médiane 0,89, 5e–95e centiles 0,18–1,07, maximum 2,64. Corrélation moyenne entre essais 0,668, soit environ 94 essais indépendants équivalents. Témoin P2 brut + P4 : Sharpe 1,07, seizième sur 281, asymétrie 0,48, kurtosis 6,13 ; SPY cours seuls 0,85. Sharpe par année : −0,02 / 1,01 / 2,24 / 1,66 / 1,24 / 0,18 de 2021 à 2026 partiel. La protection mixte donne les mêmes valeurs à 0,01 près.

| Question | Probabilité |
|---|---:|
| Sharpe réel supérieur à zéro, sans correction | 99,5 % |
| Sharpe réel supérieur à celui de SPY | 71,0 % |
| Sharpe déflaté, 94 essais indépendants (seuil 0,85) | 70,6 % |
| Sharpe déflaté, 281 essais (seuil 0,98) | 59,5 % |
| Sharpe déflaté, 1 000 essais (seuil 1,10) | 47,1 % |
| Sharpe déflaté, 10 000 essais (seuil 1,31) | 28,4 % |

Aucun cas n'atteint le seuil usuel de 95 %. Le nombre réel d'essais est sous-estimé : le registre cite plusieurs milliers de simulations dont les courbes ne sont pas archivées. Durée minimale d'un suivi prospectif pour confirmer un Sharpe positif à 95 % : environ 575 séances si le Sharpe réel égale l'observé, 2 327 s'il n'en vaut que la moitié. Conclusion : la supériorité de P2 brut + P4 sur SPY reste une hypothèse ; seules les séances nouvelles du portefeuille virtuel et du PAPER peuvent la confirmer. Aucun changement du batch.

Archives : `artifacts/research/us_p2p4_sharpe_vol/20261214-v1` ; `sharpe_deflate.py`, `sharpe_deflate.csv`, `sharpe_essais.csv`.

## 2026-12-14 — P2 brut + P4 : taille selon la volatilité réalisée du compte

Terminé, **NO_GO**. Règle de Barroso et Santa-Clara (2015), distincte des budgets Vol20 fondés sur la covariance des titres : après la clôture J, volatilité annualisée des rendements quotidiens du compte sur la fenêtre close ; nouveaux achats de J+1 multipliés par min(1, cible / volatilité), neutre tant que la fenêtre est incomplète. Positions détenues inchangées. Six règles figées avant simulation : fenêtre 126 séances et cibles 15 %, 20 %, 25 % ; fenêtres 63 et 21 séances à 20 % ; semi-volatilité des baisses sur 126 séances à 20 %. 140 simulations, mêmes dix configurations, avec et sans mixte ; témoins reproduits exactement. Volatilité réalisée du témoin 25,32 %.

| Cas, 4 000 $, 8 pb, sans mixte | Rendement | DD aux clôtures | DD crise 2025 | Volatilité | Sharpe | Exposition moyenne |
|---|---:|---:|---:|---:|---:|---:|
| Témoin P2 brut + P4 | +288,45 % | −21,87 % | −21,87 % | 25,32 % | 1,06 | 70,14 % |
| 126 séances, cible 25 % | +264,57 % | −22,21 % | −22,21 % | 24,36 % | 1,05 | 68,27 % |
| Baisses 126 séances, cible 20 % | +226,73 % | −22,16 % | −22,16 % | 23,25 % | 1,01 | 65,63 % |
| 126 séances, cible 20 % | +216,34 % | −22,12 % | −22,12 % | 22,51 % | 1,01 | 63,05 % |
| 63 séances, cible 20 % | +212,03 % | −22,44 % | −22,44 % | 22,35 % | 1,00 | 62,51 % |
| 21 séances, cible 20 % | +204,87 % | −22,26 % | −22,26 % | 22,60 % | 0,97 | 62,56 % |
| 126 séances, cible 15 % | +185,57 % | −19,48 % | −19,48 % | 19,85 % | 1,02 | 54,96 % |

Une seule des 120 variantes dépasse le rendement de son témoin. Le Sharpe médian reste entre 0,84 et 0,92 contre 0,92 : la volatilité baisse comme le rendement, sans gain d'efficacité. Seule la cible 15 % réduit le DD dans dix cas sur dix, pour 56 à 68 points de rendement médian. La volatilité récente du compte n'annonce pas ses pertes, contrairement aux stratégies momentum long-short étudiées par les auteurs. Aucun seuil ajusté après lecture, aucun changement du batch. Univers rétrospectif, couverture cinq minutes partielle.

Archives : `artifacts/research/us_p2p4_sharpe_vol/20261214-v1` ; `vol_replay.py`, `simulations_vol.csv`, `courbes_vol.parquet`.
## 2026-12-14 — B29 : diagnostic de l'Oracle et des modèles LONG par titre au niveau des signaux

Terminé, **diagnostic sans replay ni entraînement**. 10 392 candidats `signals-B` évalués sur 1 419 dates, 2021–septembre 2026, comparés aux 1 175 titres archivés aux mêmes dates. Mesure commune approchée en cours journaliers : entrée open J+1, SL5 si le plus bas de J+1 à J+10 touche −5 %, sinon sortie open J+11, frais 16 pb. Ce n'est pas le replay cinq minutes ni un résultat de portefeuille.

| Mesure | Candidats B | Ensemble des titres |
|---|---:|---:|
| Amplitude absolue moyenne sur dix séances | 8,80 % | 6,23 % |
| Sorties sur stop | 58,68 % | 45,11 % |
| Gagnants | 35,95 % | 41,71 % |
| Gain net moyen par signal | +0,62 % | +0,20 % |

Oracle : l'amplitude croît avec le score (8,03 % à 10,15 % du quartile bas au quartile haut) mais le taux gagnant décroît de 41,11 % à 29,45 % et le gain net de +0,86 % à +0,15 %. Les candidats gagnent moins souvent qu'un titre quelconque, un jour sur trois seulement mieux que l'ensemble ; l'avantage vient de l'asymétrie des gains.

Modèles LONG par titre, 605 modèles pour 410 titres, onze signaux par titre en médiane. Probabilité annoncée 0,56 / 0,64 / 0,74 / 0,84 par tranche, hausses brutes réalisées 52,54 % / 55,15 % / 56,76 % / 56,00 % ; corrélation de rang quotidienne avec le résultat 0,00. AUC de calibration 0,50–0,55 / 0,55–0,60 / 0,60–0,70 / plus de 0,70 : gagnants 37,93 % / 37,32 % / 34,76 % / 31,15 %, relation inverse compatible avec un surapprentissage. Le taux gagnant passé d'un titre, calculé sur ses seuls signaux échus, n'annonce pas le suivant (35,35 % à 40,68 % selon la tranche, sans ordre).

Baisse de début 2025, 886 signaux du 26/11/2024 au 07/04/2025 : gagnants 22,69 % contre 28,78 % pour l'ensemble, stops 72,91 % contre 58,21 %, gain net −1,90 % contre −1,61 %. Janvier 2025 : 26,77 % contre 46,83 % ; février : 11,70 % contre 20,79 %. Probabilité moyenne inchangée, 0,64 à 0,70 : aucune alerte des modèles.

Ancienneté des modèles. Avec les modèles annuels, le premier trimestre est le plus faible : écart de gain net face à l'ensemble −0,01 point, contre +0,37, +0,58 et +0,50 ensuite. Les signaux `QUARTER_LOCAL` du 5 décembre, âge médian 46 jours contre 169, donnent le même profil : −0,31, +0,91, +0,47, +0,25. L'ensemble des titres est lui-même au plus bas au premier trimestre (−0,13 %, 39,23 % de gagnants). La faiblesse relève donc du calendrier, surtout 2021 et 2025, et non de l'âge du modèle ; au total les deux jeux sont équivalents (+0,62 % et 35,93 % contre +0,57 % et 35,07 %). **Décaler la date de réentraînement annuel n'est pas justifié ; protocole non ouvert.** Six premiers trimestres seulement : pas de règle saisonnière proposée.

Pistes restantes côté modèles, non testées : pondération des exemples d'entraînement selon le chevauchement des fenêtres de dix séances ; objectif et suivi fondés sur le gain moyen par signal plutôt que sur le taux gagnant. Aucun changement du batch.

Archives : `artifacts/research/us_b_model_diagnostic/20261214-v1` ; `diagnostic_modeles.py`, `diagnostic_modeles.parquet`, `diagnostic_age_modele.py`.
## 2026-12-15 — B29 : chevauchement des labels dans l'entraînement par titre — `FAIT_NO_GO`

Protocole et résultats : [chevauchement des labels](../backtesting/protocole_b_chevauchement_labels_20261215.md). Les labels de dix séances consécutives se recouvrent : 1 249 lignes d'apprentissage en médiane équivalent à environ 125 fenêtres indépendantes, 240 lignes de calibration à environ 24, une feuille minimale de 60 lignes à environ 6. La pondération d'unicité est écartée car constante sur une série quotidienne dense. Trois variantes figées contre un témoin à identité exigée : dix sous-modèles sur labels non chevauchants, feuilles de 200 lignes, poids égal au rendement net absolu. Étape 1 sur signaux avec critère de gain net moyen corrigé pour trois essais ; replay seulement pour une variante admise ; signaux postérieurs au 1er octobre 2026 réservés à une confirmation unique. Aucun changement du batch.

Étape 1 exécutée le 15 décembre : 431 tâches, 3 089 couples titre/année, témoin identique aux archives B sur 182 863 probabilités et 10 492 signaux. Gain net moyen par signal sélectionné : témoin +0,336 %, dix sous-modèles +0,287 %, feuilles de 200 lignes +0,195 %, poids par rendement absolu +0,287 %. Bornes basses à 98,3 % toutes négatives, deux ou trois années favorables sur six, corrélation de rang sur le pool entre 0,001 et 0,003. **Aucune variante admise ; étape 2 non ouverte.** Les variantes ne partagent qu'environ la moitié de leurs signaux avec le témoin pour un résultat moyen équivalent : le classement par les modèles par titre est essentiellement du bruit, indépendamment du réglage de l'entraînement. Archives : `artifacts/research/us_b_overlap_training/20261215-v1` ; `etape1.csv`, signaux et pools par variante. Script : `scripts/research/us_b_overlap_training_20261215.py`. Aucun changement du batch.
## 2026-12-22 — E1 · Consensus B29 au dernier rang achetable — FAIT_NO_GO

[Replay et résultats](../backtesting/us_e1_b29_20261222/README.md). Sur 1 443 séances, priorité aux unanimes CONTROL, N10, LEAF200 et ABSNET au seul rang combiné T3 + P2 exactement à égalité à la limite du panier. P2 brut + P4 mixte, 220 trajectoires avec 100 permutations par tarif. Seulement 13 interventions directes pour un minimum de 50, puis 299 séances aux paniers différents. À 4 000 USD et 8 pb par côté, +207,46 % contre +279,02 % et recul maximal en séance de −25,20 % contre −22,61 %. À 18 pb, +134,56 % contre +170,08 %. Écart quotidien −1,40 et −0,92 pb, intervalles à 95 % incluant zéro. E1 termine derrière dans les dix comparaisons de capital et de frais. Information insuffisante, aucun déploiement, départage actuel conservé.

## 2026-12-22 — E2 · Prix d’une place occupée — FAIT_NO_GO

[Étude E2 et résultats](../backtesting/us_e2_capacity_20261222/README.md). Cinq positions encore détenues après les sorties d’ouverture. Remplacer la plus proche de l’échéance par le meilleur nouveau candidat P2 brut + P4 mixte coûte en moyenne 12,65 pb sur 563 fenêtres à 8 pb par côté et 12,14 pb sur 562 à 18 pb. Horizon dix séances, chaque branche repart du même état du témoin. Écart négatif dans les dix combinaisons de capital et de frais, ainsi que sur les 115 fenêtres sans chevauchement. Intervalles incluant zéro. Condition d’apprentissage non remplie. Aucun modèle de rotation entraîné ni activé.

## 2026-12-22 — E3 · Décomposition du risque de gap et des grandes hausses — FAIT_NO_GO

[Étude et résultats](../backtesting/us_e3_tails_20261222/README.md). Labels reproduits sur 245 818 lignes Oracle, 17 275 gaps de stop, dont 727 sur les 10 054 candidats B29 qualifiés. Entraînement annuel expansif, validation 2022–2026 sur 202 608 observations (9 072 B29), prévisions à quatre classes et sévérité conditionnelle. Version v2 avec disponibilité SEC corrigée à la première sélection B29. Brier gap et hausse de la variante prix + scores + SEC 0,065164 et 0,080602 sur B29, contre 0,065784 et 0,081312 pour les fréquences historiques. 40 trajectoires complètes, P2 brut + P4 mixte. À 4 000 USD et 8 pb, référence +279,02 %, prix +116,25 %, prix + scores +119,74 %, avec SEC +102,38 %. Trois variantes en retrait dans les dix configurations chacune. Aucun remplacement de l'espérance actuelle.

## 2026-12-22 — E4 · Vitesse de rebond du détecteur LONG — FAIT_INFO_INSUFFISANTE

[Étude E4](../backtesting/us_e4_rebound_20261222/README.md). Volatilité réalisée 20 séances, repli sectoriel et IV comparables. 13 642 observations de replis sur 40 dates, 557 strates mesurables. Haute moins basse volatilité, +0,24 point sur trois séances puis −0,70 point sur les sept suivantes, intervalles incluant zéro. Appariement fin, 1 131 paires sur 39 dates, +0,28 puis −1,03 point. Le témoin IV + repli top20 produit +0,81 % net à dix séances contre +0,17 % à trois. Couverture des actions en circulation de 36 observations sur 13 642, maximum quatre par date. Volet rotation suspendu. Aucune modification de l'horizon.

## 2026-12-22 — E5 · Variation de l'écart d'IV call-put — FAIT_NO_GO

[Étude E5](../backtesting/us_e5_iv_spread_20261222/README.md). Paires de même strike, échéance, taille et multiplicateur, sur trois séances consécutives, cotations proches de la clôture et métadonnées confirmées. 3 733 triplets qualifiés, 26 dates avec 50 titres ou plus (27 abstentions), 2 960 observations communes. À dix séances, IV faible + repli top20 +0,24 %, ajout variation IV call-put −0,38 %, ajout niveau −0,03 %. Contraste principal −0,62 point, intervalle descriptif [−1,04 ; −0,13]. Appariement de 109 paires titre-date à secteur, IV moyenne et repli comparables, +0,62 point pour les variations hautes, intervalle [−0,57 ; +2,59]. Le signal reste incertain et son ajout au classement n'est pas retenu.

## 2026-12-22 — E6 · Complémentarité B29 et IV + repli — FAIT_OBSERVATION

[Rapport E6](../backtesting/us_e6_complementarity_20261222/README.md). Sur 50 dates communes, 499 signaux B29 et 1 000 signaux IV + repli, aucun titre partagé. B29 ancien lot 2f6a31 reconstitué, règles fixes identiques à cinq places, stop 5 %, H10 et frais 8/18 pb. 80 trajectoires principales et 30 sensibilités d'ordre d'achat. À 4 000 USD, fusion partagée +3,21 % / +1,97 %, IV seule +2,05 % / +0,78 %, B29 −19,51 % / −20,98 %, deux comptes indépendants 50/50 −9,26 % / −9,77 %. Fusion supérieure en rendement aux deux références dans 10 comparaisons sur 10. Avantage vs IV +1,92 pb par jour à 8 pb, intervalle [−14,62 ; +19,78], drawdown −6,34 % vs −5,42 %. Piste de validation prospective, avec distinction entre sélection B29 et profil P2-P4 mixte actif.

## 2026-12-22 — E6 prospectif · Fusion P2-P4 mixte et IV + repli — EN_COURS

[Protocole de suivi](../backtesting/us_e6_forward_20261223.md). Cohorte gelée 60 séances, du 23/12/2026 au 22/03/2027. Sept profils à 8 et 18 pb, 4 000 USD chacun, cinq places maximum. Comparaison principale FUSION-P2-P4-MIXED face à B29-P2-P4-MIXED et IV-MIXED, contrôles E6 historiques à tailles fixes, cibles réellement scellées avant ouverture et valorisation SIP. Tâche Windows AlphaTrade-E6-Forward-20261223 installée, cinq passages quotidiens, code 0 au contrôle. Statut WAITING_FOR_WINDOW le 22/12, 0/60 séances.

## 2026-12-23 — E7 · Calibration partagée après Oracle — FAIT_NO_GO

[Rapport E7](../backtesting/us_e7_calibration_20261223/README.md). À nombre de candidats identique, 1 115 séances communes de 2022 à septembre 2026, 8 951 signaux par variante. Gain net moyen pondéré également par date à 8 pb par côté, B29 +0,462 %, fréquence historique +0,323 %, brut et commun +0,214 %, partagée −0,079 %. Le Brier de la variante partagée s’améliore sur les cinq années mais son rendement recule chaque année. T1 2025 −1,61 % contre −2,43 %, puis T2 +2,08 % contre +2,73 %. Aucune admission au replay, aucun changement de production.

## 2026-12-23 — E8 · Risque collectif et classement relatif après Oracle — FAIT_NO_GO

[Rapport E8](../backtesting/us_e8_collectif_20261223/README.md). 282 alertes sur 1 190 jours de signal, zéro au T1 2025, première alerte de l’année le 9 avril. Sur 206 simulations, à 4 000 USD et 8 pb, référence 15 160,96 USD contre 12 393,60 USD avec E8 et 13 207,55 USD avec réduction uniforme. T2 2025 +24,64 % contre +15,51 % avec E8. Sur 1 116 séances de sélection, gain moyen B29 +0,481 %, régression relative +0,509 %, comparaison par paires +0,272 %. Aucun classement admis au replay, protection mixte inchangée.

## 2026-12-23 — E9 · Modèle commun et corrections par action — FAIT_NO_GO

[Rapport E9](../backtesting/us_e9_hierarchy_20261223/README.md). 4 483 044 lignes reconstruites sur 1 790 actions. Sur 1 115 dates comparables de 2022 à septembre 2026 et 8 951 signaux par bras, gain net moyen par panier B29 +0,460 %, commun +0,105 %, hiérarchique +0,231 %, individuel linéaire −0,122 %. Le hiérarchique devance B29 deux années sur cinq et le commun en 2023 seulement. Au T1 2025 −2,01 % contre −2,43 % pour B29, puis +1,65 % contre +2,73 % au T2. En transfert sur titres exclus, Brier commun 0,22400 contre 0,23764 pour la fréquence générale et 0,22211 pour la fréquence Oracle ajoutée en diagnostic. Aucun replay admis ni changement du batch.

## 2026-12-23 — E10 · Dégradation de B29 à échéance J+11 — FAIT_NO_GO

[Rapport E10](../backtesting/us_e10_suivi_20261223/README.md). 431 alertes sur 1 190 séances. En 2025, 36 au T1 et aucune au T2. À 8 pb et 4 000 USD initiaux, le T1 passe de −9,72 % à −8,75 % et le T2 de +24,64 % à +24,54 %. Capital final 13 485,75 USD contre 15 160,96 USD pour B29. À 18 pb, recul maximal −22,93 % contre −25,54 %, capital final 10 738,81 USD contre 10 803,00 USD. Parmi 100 décalages, 69 et 27 atteignent le rendement d’E10. 208 simulations, indicateur de recherche conservé sans activation.

## 2026-12-23 — E11 · Détection précoce des pertes LONG — FAIT_NO_GO

[Rapport E11](../backtesting/us_e11_early_20261223/README.md). 214 simulations. Sur 1 190 séances, 500 alertes et 18 épisodes détectés sur 21, avance médiane nulle sur les 15 épisodes communs à E10. À 8 pb par côté et 4 000 USD initiaux, E11 termine à 14 100,09 USD contre 15 160,96 USD pour B29. Au T1 2025, −9,48 % contre −9,72 %, puis +21,83 % contre +24,64 % au T2. À 18 pb, 10 799,55 USD contre 10 803,00 USD. Aucune activation.

## 2026-12-23 — E12 · Régimes de marché avant la sélection LONG — FAIT_NO_GO

[Rapport E12](../backtesting/us_e12_regimes_20261223/README.md). 218 simulations, 469 alertes sur 1 190 dates dont 247 sans achat B29 le lendemain. Aucune alerte en février 2025 malgré 22 gains sur 188 signaux. À 8 pb par côté et 4 000 USD initiaux, E12 termine à 14 564,56 USD contre 15 160,96 USD pour B29. À 18 pb, 10 651,94 USD contre 10 803,00 USD. Sous alerte, le panier moyen perd 0,20 % mais les 344 positions B29 clôturées gagnent en moyenne 0,65 % à 8 pb. Aucune activation.

## 2026-12-23 — E13 · Trajectoires individuelles et risque avant achat — FAIT_NO_GO

[Rapport E13](../backtesting/us_e13_trajectoires_20261223/README.md) et [audit des historiques E1 à E12](../backtesting/us_e13_trajectoires_20261223/audit_e1_e12.md). 226 simulations sur des fenêtres de 5, 10, 20 et 60 séances. Sur 848 achats comparables, meilleure prévision des stops à J+2 et J+3 face au jour seul. Aucun gain démontré de la chronologie détaillée face aux résumés. À 8 pb, E13 termine à 14 673,48 USD contre 15 160,96 USD pour B29, recul maximal −20,84 % contre −22,61 %. Résumé à dix séances à 15 529,42 USD, exploratoire. Aucune activation.

## 2026-12-23 — E14 · Formes des trajectoires et scores LONG — FAIT_NO_GO

[Rapport E14](../backtesting/us_e14_formes_20261223/README.md) et [retour sur E1 à E12](../backtesting/us_e14_formes_20261223/retour_e1_e12.md). Sur 47 dates, la moyenne de volatilité implicite sur trois séances déjà utilisée dans la branche options d’E6 devance la dernière observation de 0,39 point par panier à dix séances. E14, 216 simulations. À 8 pb sur 4 000 USD initiaux, 15 158,69 USD contre 15 160,96 USD pour B29, recul maximal −22,03 % contre −22,61 %. Aucun achat réduit sur les 54 signaux effectivement achetés du T1 2025. Aucune activation.

## 2026-12-23 — E15 · Fiabilité LONG par version et par titre — FAIT_NO_GO

[Rapport E15](../backtesting/us_e15_fiabilite_20261223/README.md) et [chronologie](../backtesting/us_e15_fiabilite_20261223/diagnostic/periode.png). B29 perd 20,57 % du 27 novembre 2024 au 8 avril 2025. En décembre, le panier perd déjà de l’argent, puis le classement LONG s’inverse en janvier et février. Sur 214 simulations, E15 réduit cinq des quinze achats de décembre et aucun des 54 achats du premier trimestre 2025. À 8 pb par côté, E15 termine à 13 901,85 USD contre 15 160,96 USD pour B29. Aucune activation.

## 2026-12-23 — E16 · Dégradation collective à 1, 3 et 5 séances — FAIT_NO_GO

[Rapport E16](../backtesting/us_e16_collectif_20261223/README.md) et [graphique](../backtesting/us_e16_collectif_20261223/diagnostic/e16.png). Sur 222 simulations, E16 repère 20 des 21 épisodes difficiles. Première alerte de décembre le 13, premiers achats concernés le 17. Du 27 novembre 2024 au 8 avril 2025, perte de 19,90 % contre 20,57 % pour B29. À 8 pb par côté, E16 termine 772,14 USD devant B29 après un retard de 126,04 USD fin 2025. Les tests de précision et de rendement ne valident pas le gain. Aucune activation.

## 2026-12-23 — E17 · Vitesse, persistance et retournement des pertes — FAIT_NO_GO

[Rapport E17](../backtesting/us_e17_propagation_20261223/README.md) et [graphique](../backtesting/us_e17_propagation_20261223/diagnostic/e17.png). Sur 218 simulations, E17 détecte 20 épisodes sur 21 en 2,43 séances en moyenne contre 3,29 pour E16. À 8 pb par côté, E17 termine à 15 519,24 USD, soit 358,28 USD devant B29 et 413,85 USD derrière E16. Autour de 70 % de titres perdants, le sens de la trajectoire apporte une information descriptive qui ne se généralise pas aux tranches voisines. Aucune activation.

## 2026-12-23 — E18 · Maintien de l’alerte et reprise progressive — FAIT_NO_GO

[Rapport E18](../backtesting/us_e18_etats_20261223/README.md) et [graphique](../backtesting/us_e18_etats_20261223/diagnostic/e18.png). Sur 218 simulations, la mémoire réduit les interruptions d’une séance de 67 à 11. Du 27 novembre 2024 au 8 avril 2025, E18 perd 15,33 % contre 20,57 % pour B29. La réduction des achats se prolonge jusqu’au 9 juin. À 8 pb par côté, E18 termine à 13 047,26 USD contre 15 160,96 USD pour B29 et 15 228,15 USD pour les mêmes signaux sans mémoire. Aucune activation.

## 2026-12-23 — E19 · Rotation des leaders et sélection LONG — FAIT_NO_GO

[Rapport E19](../backtesting/us_e19_rotation_20261223/README.md) et [graphique](../backtesting/us_e19_rotation_20261223/diagnostic/e19.png). Sur 208 simulations, E19 termine à 13 681,67 USD contre 15 160,96 USD pour B29 à 8 pb par côté. Le recul maximal atteint 29,20 % contre 22,61 %. Sur 617 dates comparables de la sélection LONG, les nouveaux leaders rapportent en moyenne 1,36 point de moins que les anciens. Les ETF servent à estimer une proximité de comportement à partir d’avril 2023. Aucune activation.

## 2026-12-23 — E20 · Rebond des anciens leaders — FAIT_NO_GO

[Rapport E20](../backtesting/us_e20_rebond_20261223/README.md) et [graphique](../backtesting/us_e20_rebond_20261223/diagnostic/e20.png). Sur 214 simulations principales, E20 termine à 10 651,55 USD contre 15 160,96 USD pour B29 à 8 pb par côté. Le recul maximal atteint 26,88 % contre 22,61 %. Le classement modifie directement les achats sur 28 séances à portefeuille identique. Du 8 avril au 30 juin 2025, +21,65 % contre +32,32 % pour B29 sur le parcours continu. Aucune activation.

## 2026-12-23 — E21 · Grands gagnants et risque de stop — FAIT_NO_GO

[Rapport E21](../backtesting/us_e21_gagnants_20261223/README.md) et [graphique](../backtesting/us_e21_gagnants_20261223/diagnostic/e21.png). Sur 9 324 signaux évaluables, 1 538 touchent +15 % nets et 838 les conservent. Sur les achats B29, l’avantage prédictif des trajectoires reste incertain après correction de Holm. Sur 214 simulations, E21 termine à 8 714,04 USD contre 15 160,96 USD pour B29 à 8 pb par côté. Il capture 88 gains d’au moins 15 % contre 95 avec un recul maximal de 33,20 % contre 22,61 %. Aucune activation.

## 2026-12-23 — E22 · Ventes partielles et stops évolutifs — FAIT_NO_GO

[Rapport E22](../backtesting/us_e22_sorties_20261223/README.md) et [graphique](../backtesting/us_e22_sorties_20261223/diagnostic/e22.png). Les six variantes réduisent les bénéfices à entrées B29 identiques et terminent derrière B29 aux deux tarifs en simulation autonome. Vendre la moitié après +15 % nets en clôture coûte 560,05 USD sur 90 positions modifiées à achats imposés et 921,85 USD sur le compte autonome à 8 pb par côté. Le stop au prix de revient limite légèrement la baisse de fin 2024 à début 2025, mais ne change que 14 sorties à achats imposés. Aucune activation.

## 2026-12-23 — E23 · Détection précoce des perdants à J2 et J3 — FAIT_NO_GO

[Rapport E23](../backtesting/us_e23_perdants_20261223/README.md) et [graphique](../backtesting/us_e23_perdants_20261223/diagnostic/e23.png). À la troisième clôture, 262 des 457 stops B29 ont déjà eu lieu. Le modèle de risque à J3 anticipe 61 stops sur 101 ventes modifiant le résultat, mais coûte 915,43 USD à entrées fixes. La règle principale avec protection des grands gagnants ne modifie que 13 positions clôturées et termine à 14 584,03 USD contre 15 160,96 USD pour B29 à 8 pb par côté. Aucune activation.

## 2026-12-23 — E24 · Sélection LONG sur 3, 7 et 15 séances — FAIT_NO_GO

[Rapport E24](../backtesting/us_e24_horizons_20261223/README.md) et [graphique](../backtesting/us_e24_horizons_20261223/diagnostic/e24.png). Les 70 modèles mutualisés ont été vérifiés sur les mêmes candidats que le score LONG individuel. Après correction des égalités de rang, E24 termine à 11 943,70 USD contre 15 160,96 USD pour B29 à 8 pb par côté. Les stops précoces concernent 30,78 % des clôtures contre 30,68 %. L’avantage du premier trimestre 2025 passe de 9,16 à 1,11 point à portefeuille initial identique. Aucune activation.

## 2026-12-26 — E25 · Comptes publiés et rebonds après correction — FAIT_NO_GO

[Rapport E25](../backtesting/us_e25_fondamentaux_20261226/README.md) et [graphique](../backtesting/us_e25_fondamentaux_20261226/e25.png). Les comparaisons SEC couvrent 3 594 des 5 082 corrections LONG évaluables. Le veto combinant les trajectoires et les comptes termine à 11 699,43 USD contre 15 160,96 USD pour B29 à 8 pb par côté. Réduire de moitié les achats signalés par les comptes seuls conserve les 95 grands gains et termine à 15 154,50 USD. À 18 pb, cette variante dépasse B29 de 688,16 USD, sans avantage statistiquement établi. Actualités exclues faute de versions historiques sur la période. Aucune activation.

## 2026-12-26 — E26 · Taille des achats et trois trimestres de comptes — FAIT_NO_GO

[Rapport E26](../backtesting/us_e26_trimestres_20261226/README.md) et [graphique](../backtesting/us_e26_trimestres_20261226/e26.png). À 8 pb par côté, E26 termine à 15 340,36 USD contre 15 160,96 USD pour B29. La variante secondaire réentraînant les cinq indicateurs E25 sur les sociétés ayant trois trimestres documentés termine à 17 169,14 USD et conserve 95 grands gains. Elle dépasse B29 sur les cinq périodes annuelles à départ identique, dont 2026 partielle. Aucun avantage statistiquement établi après correction des comparaisons multiples. Aucune activation.

## 2026-12-26 — E27 · Robustesse de la variante à cinq indicateurs d’E26 — FAIT_SUIVI_PROPOSÉ

[Rapport E27](../backtesting/us_e27_robustesse_20261226/README.md) et [graphique](../backtesting/us_e27_robustesse_20261226/e27.png). Les 81 combinaisons de seuils et de tailles dépassent B29 en capital final et réduisent le recul maximal aux deux tarifs. À 8 pb par côté, l’avantage de 2 008,18 USD tombe à 631,38 USD sans les réductions sur les cinq titres les plus influents et à 50,18 USD sans celles en période de faible volatilité au-dessus de la moyenne SPY à 200 séances. Même historique qu’E26, sans confirmation statistique indépendante. Suivi prospectif proposé, aucune activation.

## 2026-12-26 — E28 · Comparaison virtuelle prospective B29 et E26 — SUIVI_ACTIF

[Guide E28](../backtesting/us_e28_virtuel_20261226/README.md). Deux comptes simulés de 100 000 USD ont été initialisés à partir de la sélection du 24 décembre avant l’ouverture du 28 décembre. Mise à jour à l’étape 10 du parcours B29. Les onze portefeuilles se comparent sur la seule période commune à compter de la clôture du 24 décembre 2026. La fenêtre Backtest reprend séparément les courbes historiques à 4 000 USD. Aucun ordre Alpaca généré par E28.

## 2026-12-26 — E30 · Trajectoires du marché et taille des achats E26 — FAIT_NO_GO

[Rapport E30](../backtesting/us_e30_trajectoires_20261226/README.md) et [graphique](../backtesting/us_e30_trajectoires_20261226/e30.png). Six votes sur les trajectoires conservent 47 des 97 réductions E26. Au départ de 100 000 USD et à 8 points de base par côté, E30 termine à 403 841 USD contre 380 035 USD pour B29 et 444 389 USD pour E26. Du 26 novembre 2024 au 8 avril 2025, E30 perd 20,60 % et E26 perd 19,75 %. Aucun avantage statistiquement établi. Suivi E28 inchangé, aucune activation.

## 2026-12-26 — E31 · Divergences entre comptes publiés et cours — FAIT_NO_GO

[Rapport E31](../backtesting/us_e31_divergences_20261226/README.md) et [graphique](../backtesting/us_e31_divergences_20261226/e31.png). Trois trimestres et les variations sur 5, 20 et 60 séances modifient 116 des 860 propositions. À partir de 100 000 USD et à 8 points de base par côté, E31 termine à 431 729 USD contre 444 389 USD pour E26, avec un recul maximal de 20,81 % contre 22,29 %. Plafonner uniquement les hausses malgré des comptes en dégradation donne 441 094 USD et 20,38 % de recul. Cette variante reste exploratoire. Aucun avantage statistiquement établi, aucune activation.

## 2026-12-26 — E32 · Plafond progressif des hausses fragiles — FAIT_NO_GO

[Rapport E32](../backtesting/us_e32_hausses_fragiles_20261226/README.md) et [graphique](../backtesting/us_e32_hausses_fragiles_20261226/e32.png). Le plafond progressif modifie 50 des 89 hausses fragiles face au plafond fixe E31. À partir de 100 000 USD et à 8 points de base par côté, E32 termine à 444 569 USD, seulement 179 USD devant E26 avant arrondi, avec un recul maximal de 20,38 % comme le plafond E31. Le secteur n’est exploitable que dans une variante rétrospective. Aucun avantage statistiquement établi, aucune activation.

## 2026-12-26 — E33 · Trajectoires des ventes, marges et grands gagnants — FAIT_NO_GO

[Rapport E33](../backtesting/us_e33_ventes_marges_20261226/README.md) et [graphique](../backtesting/us_e33_ventes_marges_20261226/e33.png). Sur 161 propositions en hausse documentées, 110 montants sont réduits. Au départ de 100 000 USD et à 8 points de base par côté, E33 avec modèles termine à 460 977 USD. La règle des trajectoires seules atteint 465 989 USD contre 444 389 USD pour E26, avec un recul maximal de 20,08 % contre 22,29 %. Les mêmes 95 grands gains sont conservés, mais leurs profits cumulés baissent de 20 194 USD. Avantage statistique non établi, suivi E28 inchangé et aucune activation.

## 2026-12-26 — E34 · Robustesse des trajectoires simples E33 — FAIT_NO_GO

[Rapport E34](../backtesting/us_e34_validation_20261226/README.md) et [graphique](../backtesting/us_e34_validation_20261226/e34.png). Les 25 couples de plafonds et les cinq profondeurs trimestrielles finissent devant E26 aux deux niveaux de frais. À 8 points de base par côté, rétablir les montants E26 sur ARLO, ATRO, ON, PBF et OUT transforme une avance de 21 599 USD en retard de 11 634 USD. Le critère de concentration échoue aux deux tarifs. Sept critères sur huit sont satisfaits sur le même historique qu’E33. Ajout du portefeuille virtuel différé, suivi E28 inchangé.

## 2026-12-26 — E35 · Alerte de dégradation des LONG — FAIT_NO_GO

[Rapport E35](../backtesting/us_e35_alertes_20261226/README.md) et [graphique](../backtesting/us_e35_alertes_20261226/e35.png). Le sommet de clôture d’E26 date du 27 novembre 2024. La première alerte arrive le 28 février 2025, après 61 séances et une perte de 11,90 %. Sur 82 journées d’alerte, 28 précèdent une perte moyenne des dix prochains paniers. À 8 points de base par côté, réduire les nouveaux achats de moitié termine à 395 468 USD contre 444 389 USD pour E26. Le recul maximal en séance passe de 22,29 % à 21,99 %. Aucune activation.

## 2026-12-26 — E36 · Perte de compétence collective des modèles LONG — FAIT_NO_GO

[Rapport E36](../backtesting/us_e36_competence_20261226/README.md) et [graphique](../backtesting/us_e36_competence_20261226/e36.png). La première alerte après le sommet survient le 9 décembre 2024, sept séances après le 27 novembre. Le classement mensuel s’inverse en janvier et février. À 8 points de base par côté, E36 atténue le repli du sommet au creux de 19,87 % à 17,47 %, mais réduit les montants de 39 grands gagnants et termine à 317 608 USD contre 444 389 USD pour E26. Aucune capacité prédictive démontrée face à Oracle. Aucune activation.

## 2026-12-26 — E37 · Score LONG relatif à l’historique du titre — FAIT_NO_GO

[Rapport E37](../backtesting/us_e37_scores_20261226/README.md) et [graphique](../backtesting/us_e37_scores_20261226/e37.png). Le percentile seul change à peine le rendement moyen des paniers. En priorité d’achat sur les mêmes sélections LONG, il termine à 422 365 USD contre 380 035 USD pour B29 à 8 points de base par côté. Le recul maximal passe de 23,34 % à 25,44 %. Aucune des 198 sélections de janvier 2025 ne dispose des vingt observations antérieures requises. Avantage statistique non établi, aucune activation.

## 2026-12-26 — E38 · Continuité entre les versions annuelles des modèles LONG — FAIT_NO_GO

[Rapport E38](../backtesting/us_e38_transition_20261226/README.md) et [graphique](../backtesting/us_e38_transition_20261226/e38.png). Sur 33 630 comparaisons titre-date, les versions divergent au seuil de 50 % dans 18,9 % des cas. En janvier 2025, la transition brute de 40 séances améliore le panier moyen de −1,90 % à −0,59 %. L’avantage disparaît sur les autres débuts d’année regroupés. Les percentiles couvrent 188 des 198 sélections de janvier. Toutes les transitions de priorité terminent derrière B29 aux deux tarifs. Aucune activation.

## 2026-12-26 — E39 · Consensus entre générations des modèles LONG — FAIT_NO_GO

[Rapport E39](../backtesting/us_e39_consensus_20261226/README.md) et [graphique](../backtesting/us_e39_consensus_20261226/e39.png). Après trois accords sur cinq séances, bloquer les divergences donne 471 972 USD contre 380 035 USD pour B29 à 8 points de base par côté. Seules six dates changent directement les achats. Le contrôle sur dix séances termine à 340 596 USD et la perte de fin 2024 à début 2025 reste proche de 20 %. Les quatre règles échouent aux critères de validation. Aucune activation.

## 2026-12-27 — E40 · Vitesse de dégradation du score LONG — FAIT_NO_GO

[Rapport E40](../backtesting/us_e40_degradation_20261227/README.md) et [graphique](../backtesting/us_e40_degradation_20261227/e40.png). Les quatre filtres sur 3, 5, 10 et 20 variations quotidiennes terminent derrière B29 aux deux tarifs avec un recul maximal plus important. Sur dix variations, la perte de fin 2024 à début 2025 passe de 20,43 % à 19,55 % à positions initiales identiques. Le capital final atteint 338 154 USD contre 380 035 USD pour B29 à 8 points de base par côté. Aucune activation.

## 2026-12-27 — E33 simple et E37 rareté — SUIVI_VIRTUEL_ACTIF

[Suivi et comparaison](../backtesting/us_e33_e37_virtuel_20261227/README.md). Deux comptes indépendants de 100 000 USD ont été initialisés sur la clôture commune du 24 décembre. Le calcul suit la sélection scellée de l’étape 10. Les deux profils figurent dans Portefeuilles virtuels et dans la comparaison historique à 4 000 USD. Aucun ordre Alpaca ni combinaison E33 et E37.

## 2026-12-27 — E41 · Réduction des achats signalés sans remplacement — FAIT_NO_GO

[Rapport E41](../backtesting/us_e41_tailles_20261227/README.md) et [graphique](../backtesting/us_e41_tailles_20261227/e41.png). À 8 points de base par côté, les tailles de 75 % et 50 % conservent les 95 grands gagnants de B29. Avec E40 sur dix variations à 50 %, les pertes diminuent de 26 494 USD et les bénéfices de 27 563 USD. E39 en liquidités termine à 396 105 USD contre 380 035 USD pour B29, sur quatre achats concernés et aucun pendant la baisse étudiée. Aucune des quinze règles principales ne satisfait tous les critères. Aucune activation.

## 2026-12-27 — E42 · Dimensionner les achats LONG selon le risque commun aux titres — FAIT_NO_GO

[Rapport E42](../backtesting/us_e42_risque_20261227/README.md) et [graphique](../backtesting/us_e42_risque_20261227/e42.png). Sur 657 propositions depuis janvier 2023, 105 passent à 75 % et 82 à 50 %. À 0,08 % par côté, E42 termine à 422 200 USD contre 380 035 USD pour B29. Le recul maximal passe de 23,34 % à 20,57 %. Les 65 grands gagnants conservent 97,1 % de leurs gains. Le test principal manque le seuil prévu avec p = 0,109. La variante limitée aux réductions de moitié reste exploratoire. Aucune activation.

## 2026-12-27 — E43 · Deux tailles pour les achats LONG — FAIT_NO_GO

[Rapport E43](../backtesting/us_e43_deux_tailles_20261227/README.md) et [graphique](../backtesting/us_e43_deux_tailles_20261227/e43.png). E43 garde les 82 réductions de moitié et supprime les 105 réductions à 75 %. À partir de janvier 2023, elle termine à 429 994 USD contre 422 200 USD pour E42 et 380 035 USD pour B29 à 0,08 % par côté. À 0,18 %, elle termine 6 589 USD derrière E42. Sur quinze fenêtres de quatre trimestres, E43 devance E42 huit fois puis cinq fois selon le tarif. L’extension historique ajoute 150 propositions de 2022. La supériorité sur E42 reste incertaine. Aucune activation.

## 2026-12-27 — E44 · Adapter la taille des achats au régime de marché — FAIT_NO_GO

[Rapport E44](../backtesting/us_e44_regime_20261227/README.md) et [graphique](../backtesting/us_e44_regime_20261227/e44.png). À 0,08 % par côté, E44 termine à 389 821 USD avec un recul maximal de 18,98 %. La seule alternance entre E43 et E42 termine à 423 070 USD avec un recul de 20,45 %. La réduction supplémentaire de 25 % à partir de trois alertes protège pendant la baisse de fin 2024 à début 2025 mais laisse seulement 88,47 % des gains des grands gagnants B29. E44 devance E43 sur une des quinze fenêtres annuelles. Aucune activation.

## 2026-12-27 — E45 · Retour anticipé vers E43 après une chute — FAIT_NO_GO

[Rapport E45](../backtesting/us_e45_rebond_20261227/README.md) et [graphique](../backtesting/us_e45_rebond_20261227/e45.png). Le signal augmente 13 achats sur 657 et termine à 388 034 USD contre 389 821 USD pour E44 à 0,08 % par côté. Le recul maximal passe de 18,98 % à 18,78 %. Le SPY restait en baisse sur trois séances au moment des 16 signaux ayant donné de grands gagnants en marché très dégradé. Aucun de ces achats n’a été augmenté. Aucune activation.

## 2026-12-27 — E46 · Résistance du titre face au SPY et à un fonds sectoriel — FAIT_NO_GO

[Rapport E46](../backtesting/us_e46_resistance_20261227/README.md) et [graphique](../backtesting/us_e46_resistance_20261227/e46.png). Sur 96 propositions admissibles, 74 ont un fonds sectoriel estimé et cinq achats sont renforcés, dont un des seize grands gagnants. E46 termine à 393 921 USD contre 389 821 USD pour E44 et 423 070 USD pour la bascule simple à 0,08 % par côté. Le recul maximal atteint 18,86 %. Avantage insuffisamment régulier pour une activation.

## 2026-12-27 — E47 · Ralentissement de la baisse du SPY — FAIT_NO_GO

[Rapport E47](../backtesting/us_e47_essoufflement_20261227/README.md) et [graphique](../backtesting/us_e47_essoufflement_20261227/e47.png). E47 renforce 22 achats dont un seul des seize grands gagnants. Aucun renforcement pendant les 60 séances de reprise après le 4 avril 2025. Le pilote historique achète à la fois EXPI et AGNT le 8 avril 2026, avant le changement de symbole du 8 mai. À 0,08 % par côté, conserver uniquement EXPI le 8 avril réduit l’avance d’E47 sur E44 de 11 750 à 3 509 USD. Contrôle sans remplacement, sélection amont inchangée. Aucune activation.

## 2026-12-27 — E48 · Identité des titres US — AUDIT_TERMINÉ

[Rapport E48](../backtesting/us_e48_identite_20261227/README.md) et [liste des vérifications](../backtesting/us_e48_identite_20261227/review.csv). EXPI et AGNT apparaissent ensemble dans le TOP10 LONG historique à trois dates. Le retrait du doublon avant le pilote ramène l’écart E47 moins E44 à 3 612 USD à frais usuels. SATS relie deux émetteurs sous le même identifiant interne. Aucun ordre conservé sur ces trois symboles. Les divergences d’identifiant comme NAVI nécessitent une qualification distincte. Aucune modification opérationnelle.

## 2026-12-27 — E49 · Univers US et modèle B29 — DÉPLOYÉ EN PAPER

[Rapport E49](../backtesting/us_e49_univers_20261227/README.md). EXPI et SATS retirés, AGNT conservé. Le batch US et le backtest Winner utilisent par défaut `model-factory-20261227104347-f84316` sur 1 788 titres. Le replay du 5 janvier au 17 juin 2026 couvre 114 séances avec des limites de couverture intrajournalière. À 8 points de base par côté et 100 000 USD au départ, B29 termine à 115 560 USD, E42 à 108 492 USD et E43 à 108 079 USD. Les deux variantes restent virtuelles.

## 2026-12-27 — E50 · Rareté E37 et trajectoires E33 — COMBINAISON ÉCARTÉE

[Rapport E50](../backtesting/us_e50_combinaison_20261227/README.md) et [courbes](../backtesting/us_e50_combinaison_20261227/courbes.png). Du 5 janvier au 17 juin 2026, sur 100 000 USD avec 0,08 % de frais par côté, E37 + E33 termine à 107 597 USD avec un repli maximal de 12,86 %. E33 seule termine à 111 315 USD avec un repli de 12,22 %. La combinaison dépasse B29 dans 12 des 70 exclusions individuelles. Les comptes virtuels restent séparés.

## 2026-12-27 — E51 · Ancien lot et E49 — COMPARAISON TERMINÉE

[Rapport E51](../backtesting/us_e51_modeles_20261227/README.md) et [courbes](../backtesting/us_e51_modeles_20261227/courbes.png). Sur les mêmes 114 séances, E49 termine à 115 560 USD contre 110 127 USD. Les 1 719 modèles LONG 2026 communs sont identiques. Les candidats et les décisions du pilote changent. Une variante exploratoire utilisant le nouvel Oracle avec les anciens modèles d’espérance et P2 atteint 131 780 USD et dépasse E49 dans 69 des 77 exclusions individuelles. La période est courte et la couverture intrajournalière partielle. Aucune modification du batch.

## 2026-12-27 — E52 · Validation de l’hybride E49 — AVANTAGE NON CONFIRMÉ

[Rapport E52](../backtesting/us_e52_hybride_20261227/README.md) et [courbes](../backtesting/us_e52_hybride_20261227/e52.png). Du 18 juin au 16 octobre, sur 100 000 USD au départ et avec 0,08 % de frais par côté, E49 termine à 94 282 USD et l’hybride à 83 943 USD. L’hybride perd davantage dans les 18 combinaisons de capital et de frais testées à cette date de départ. Avec les comptes ouverts en janvier, il reste devant. Le résultat dépend de la date de départ et de l’historique du pilote. Après le 16 octobre, la couverture est insuffisante pour continuer les sélections. E49 conservé, aucun changement du batch ou des portefeuilles.

## 2026-12-27 — E53 · Quatre départs décalés — STABILITÉ ACCRUE, RENDEMENT VARIABLE

[Rapport E53](../backtesting/us_e53_decalage_20261227/README.md) et [courbes](../backtesting/us_e53_decalage_20261227/e53.png). Quatre parts indépendantes de 25 000 USD lancées toutes les cinq séances réduisent la dispersion du capital à 40 séances de 41 % pour E49 et de 39 % pour l’hybride sur 45 départs d’été. Le contrôle exploratoire de 75 départs du premier semestre confirme une baisse de 31 à 32 %. Du 5 janvier au 16 octobre, les deux stratégies finissent derrière leurs comptes uniques. Intérêt pour une comparaison prospective de l’hybride avec un pilote commun. Aucune activation.

Mise à jour après E54. Suivi virtuel E53 activé à l’étape 10 avec 100 000 USD répartis en quatre parts. La nouvelle référence rétrospective hybride avec décisions figées à la clôture et contrôle des rendements termine à 96 582 USD du 5 janvier au 16 octobre. Aucun historique simulé injecté.

## 2026-12-27 — E54 · Votes de quatre pilotes — RÉSULTATS SENSIBLES AU MODÈLE ET AU DÉPART

[Rapport E54](../backtesting/us_e54_consensus_20261227/README.md) et [courbes](../backtesting/us_e54_consensus_20261227/e54.png). Du 5 janvier au 16 octobre, le vote du jour E49 termine à 110 063 USD contre 97 926 USD pour le pilote unique, avec un repli maximal de 12,10 % contre 21,80 %. Avec l’hybride il termine à 88 920 USD contre 96 267 USD. Sur 40 séances, le vote E49 dépasse le compte unique dans 34 des 75 départs du premier semestre et 30 des 45 départs de l’été. E54 reste en recherche.

## 2026-12-27 — E55 · Force du consensus — RÉSULTAT CONCENTRÉ SUR QUELQUES TITRES

[Rapport E55](../backtesting/us_e55_force_consensus_20261227/README.md) et [courbes](../backtesting/us_e55_force_consensus_20261227/e55.png). Sur E49 du 5 janvier au 16 octobre, investir à pleine taille avec quatre voix et à demi-taille avec trois donne 112 526 USD contre 110 063 USD pour E54. Sans VSEC, TER et ZS, les comptes finissent à 91 593 USD et 93 387 USD. Les titres unanimes ne devancent les autres que 19 fois sur les 46 séances comparables. Sur 16 séances où toute la liste fait l’unanimité, 20 propositions isolées donnent +8,20 % en moyenne. Cette piste exploratoire reste à valider. Aucune activation.

Mise à jour après l’étude. E55 à deux tailles est activé dans les portefeuilles virtuels. Il suit quatre pilotes E49 décalés de cinq séances, un compte de 100 000 USD et un minimum de trois voix dès la première sélection E49 scellée.

## 2026-12-27 — E56 · Accord collectif — SIGNAL RARE ET SENSIBLE AU DÉMARRAGE

[Rapport E56](../backtesting/us_e56_collectif_20261227/README.md) et [courbes](../backtesting/us_e56_collectif_20261227/e56.png). Du 5 janvier au 16 octobre, l’unanimité des listes E49 laisse 121 129 USD avec un repli maximal de 3,60 %, 17 séances d’achats et 12,11 % d’exposition moyenne. Sur 120 démarrages de 40 séances, 90 comptes restent inactifs. Sur les mêmes 84 séances de juin à octobre, le capital médian de 25 démarrages de pilotes est de 100 000 USD. E56 reste en recherche.

## 2026-12-27 — E57 · 4, 8, 12 et 20 pilotes — LE CALENDRIER RESTE DÉTERMINANT

[Rapport E57](../backtesting/us_e57_pilotes_20261227/README.md) et [courbes](../backtesting/us_e57_pilotes_20261227/e57.png). Avec E49, douze départs consécutifs donnent 113 821 USD sur le parcours continu E55, mais aucun gain sur les 25 historiques testés à compte neuf de juin à octobre. Vingt pilotes ne produisent en moyenne que 3,22 listes distinctes les jours de proposition. L’unanimité collective tombe à une séance d’achats. Pour un éventuel suivi complémentaire, priorité à E56 à quatre pilotes avec accord de 75 % en progression, comme comparaison de risque avec E55. Aucune activation.

### Mise à jour du 27 décembre 2026 · E56 Accord en progression · SUIVI VIRTUEL ACTIVÉ

E56 reprend les quatre pilotes E49 d’E55, lancés à cinq séances d’intervalle. Son compte virtuel distinct de 100 000 USD reçoit la moitié de la proposition E55 avant protection, sauf si l’accord collectif atteint 75 % et dépasse la moyenne d’au moins deux observations valides sur les cinq séances précédentes. E56 applique ensuite sa propre protection. Affichage dans Trading → Portefeuilles virtuels sur la période commune. Démarrage à la prochaine sélection E49 scellée de l’étape 10, sans reprise de l’historique de simulation. Aucun ordre Alpaca.

## 2026-12-27 — E58 · Rareté, comptes publiés et risque LONG — SUIVI ÉCARTÉ

[Rapport E58](../backtesting/us_e58_accord_20261227/README.md) et [courbes](../backtesting/us_e58_accord_20261227/e58.png). E58 module les propositions E49 selon la confirmation d’E37 et les tailles E33 et E42. À 0,08 % par côté sur 198 séances, E58 termine à 100 546 USD avec un recul de 15,63 %, contre 97 926 USD et 21,80 % pour E49. E58 bat la taille fixe de 75 % sur 15 départs sur 25 mais reste derrière aux deux tarifs dans le test de juin à octobre avec un compte neuf. Aucune activation d’E58.

## 2026-12-27 — E59 · Confiance progressive dans Per Symbol — SUIVI ÉCARTÉ

[Rapport E59](../backtesting/us_e59_confiance_20261227/README.md) et [chronologie](../backtesting/us_e59_confiance_20261227/e59.png). L’indice associe la compétence du modèle, la compétence collective, la trajectoire LONG et les distances aux données d’entraînement. Première alerte le 11 décembre 2024, aucune pendant l’inversion de janvier et février 2025. Sur le lot historique B29, à 0,08 % par côté, E59 termine à 181 945 USD contre 204 388 USD pour la taille fixe de 50 %, avec un recul maximal de 15,59 % contre 13,23 %. Le test de compétence échoue et E59 ne dépasse que deux des quarante permutations. Aucune activation.

## 2026-12-28 — E60 · Changements de régime de Per Symbol — SUIVI ÉCARTÉ

[Rapport E60](../backtesting/us_e60_regimes_20261227/README.md) et [courbes](../backtesting/us_e60_regimes_20261227/e60.png). Sur 52 débuts d’épisode évaluables, 22 précèdent une inversion moyenne du classement sur dix sélections. Avec les candidats Oracle élargis et les cours quotidiens, la pondération progressive termine à 543 546 USD contre 377 805 USD au tarif de 0,08 %. Elle dépasse 27 des 29 décalages du calendrier. Dans la liste déjà filtrée du pilote historique, elle finit à 367 354 USD contre 385 096 USD. Vérifier séparément l’élargissement de la liste et les changements de priorité sur E49. Aucune activation.

## 2026-12-28 — E61 · Sélection élargie avant le filtre LONG sur E49 — SUIVI ÉCARTÉ

[Rapport E61](../backtesting/us_e61_selection_20261228/README.md) et [courbes](../backtesting/us_e61_selection_20261228/e61.png). Sur 198 séances, E61-B combine les rangs Oracle et LONG à parts égales en maintenant la probabilité LONG au-dessus de 50 %. À 0,08 % par côté, elle termine à 132 360 USD contre 97 926 USD pour E49. Parmi les 50 achats absents de la sélection initiale, 12 gagnent au moins 15 % et se situent entre les rangs LONG 11 et 18. B ne dépasse E49 que sur 19 des 45 fenêtres de 40 séances de juin à octobre. Aucune variante ne valide tous les critères et aucun suivi supplémentaire n’est activé.

## 2026-12-28 — E62 · Élargissement du top 10 LONG sur E49 — SUIVI ÉCARTÉ

[Rapport E62](../backtesting/us_e62_top_long_20261228/README.md) et [courbes](../backtesting/us_e62_top_long_20261228/e62.png). Sur 198 séances avec 0,08 % de frais par côté, les limites de 15, 20 et 25 titres terminent respectivement à 118 201, 109 242 et 113 884 USD contre 97 926 USD pour le top 10. En combinant les rangs Oracle et LONG au sein du top 20, F atteint 130 045 USD contre 132 360 USD pour E61-B. F bat le témoin sur 68 des 75 fenêtres de la première période et 19 des 45 de la seconde. Aucune variante ne satisfait tous les critères de suivi. Aucune activation.

## 2026-12-28 — E63 · Trajectoires Oracle et Per Symbol sur E62-F — SUIVI ÉCARTÉ

[Rapport E63](../backtesting/us_e63_trajectoires_20261228/README.md) et [courbes](../backtesting/us_e63_trajectoires_20261228/e63.png). La trajectoire du rang Oracle sur cinq séances termine à 138 078 USD contre 130 045 USD pour E62-F sur 198 séances à 0,08 % par côté. Le recul maximal passe de 19,70 % à 16,04 %. Sans TSEM, GFI et TENB, cette variante termine à 107 054 USD contre 113 666 USD pour le témoin. Les 42 achats clôturés absents de la liste de référence cumulent −4 091 USD. Séparer le bonus de progression et la pénalité de recul dans une prochaine expérience. Aucune activation.

## 2026-12-28 — E64 · Bonus et pénalité du rang Oracle — SUIVI ÉCARTÉ

[Rapport E64](../backtesting/us_e64_oracle_20261228/README.md) et [comparaison des durées](../backtesting/us_e64_oracle_20261228/e64.png). Sur 25 configurations, B5 reproduit E63-C et obtient le meilleur résultat à 138 078 USD contre 130 045 USD pour E62-F. D5, la pénalité seule à cinq séances, termine à 132 390 USD avec le plus faible recul maximal de 14,84 %. Les 24 règles avec trajectoire échouent aux deux tarifs après retrait de leurs trois principaux contributeurs. Les achats de titres présents sur les deux listes mais exécutés par un seul portefeuille expliquent une grande partie des écarts. Aucun changement de configuration.

## 2026-12-28 — E65 · Capacité et occasions manquées — SUIVI ÉCARTÉ

[Rapport E65](../backtesting/us_e65_capacite_20261228/README.md) et [courbes](../backtesting/us_e65_capacite_20261228/e65.png). Avec la sélection E64-B5 et 0,08 % de frais par côté, cinq positions terminent à 138 078 USD contre 113 845 USD à sept et 95 573 USD à dix. La première occasion écartée pour capacité perd 1,10 % en moyenne sur 188 séances à montant fixe. Les allocations à 75 % réduisent le pire recul sur les quatre listes mais aussi leur capital final. Aucun changement de gestion ne valide les critères de suivi. Aucune activation.

## 2026-12-28 — E66 · Réduction progressive des achats — SUIVI ÉCARTÉ

[Rapport E66](../backtesting/us_e66_allocation_20261228/README.md) et [courbes](../backtesting/us_e66_allocation_20261228/e66.png). À cinq places sur E64-B5 et 0,08 % de frais par côté, E66-E réduit les achats selon la baisse du compte sur dix séances. Elle conserve 96,7 % du gain du témoin et réduit le pire recul de 16,04 % à 14,64 %. Au départ du 18 juin, elle termine 53 USD derrière. Sur l’ancien B29, elle limite la baisse de novembre 2024 à avril 2025 mais aggrave le recul maximal de l’historique complet. Aucune règle dynamique ne remplit tous les critères sur B5. Aucune activation.

## 2026-12-28 — E67 · Reprise des achats après une alerte — SUIVI ÉCARTÉ

[Rapport E67](../backtesting/us_e67_reprise_20261228/README.md) et [courbes](../backtesting/us_e67_reprise_20261228/e67.png). Sur E64-B5 à 0,08 % de frais par côté, revenir à 100 % au premier allègement de l’alerte du compte donne 139 567 USD et −13,00 % de recul maximal. Cette règle bat E66-E sur seulement 8 des 45 dernières fenêtres. En conservant E66-E en septembre, son avance tombe de 2 756 à 124 USD. La reprise anticipée sur la liste secondaire C5 satisfait la grille mais dépend fortement de juillet. Aucun changement dans le batch ou les portefeuilles virtuels.

## 2026-12-28 — E68 · Confirmation des rebonds — SUIVI ÉCARTÉ

[Rapport E68](../backtesting/us_e68_confirmations_20261228/README.md) et [graphique](../backtesting/us_e68_confirmations_20261228/e68.png). Sur E64-B5 à 0,08 % de frais par côté, la hausse conjointe du compte et de SPY donne 140 419 USD et −12,31 % de recul maximal. Cette règle confirme six rebonds sur six et écarte un faux rebond sur quatre à dix séances. Son avance de 852 USD sur E67-EA disparaît en réappliquant la reprise immédiate en septembre. Elle échoue au départ de juin aux deux tarifs. Trois hausses consécutives écartent trois faux rebonds sur quatre et manquent deux reprises. Aucune activation.

## 2026-12-28 — E69 · Deux confirmations pour reprendre les achats — SUIVI ÉCARTÉ

[Rapport E69](../backtesting/us_e69_reprise_20261228/README.md) et [graphique](../backtesting/us_e69_reprise_20261228/e69.png). Sur E64-B5 à 0,08 % de frais par côté, E69-A et la pente de SPY sur trois clôtures terminent à 139 634 USD contre 140 419 USD pour E68-C. Les deux achats dont le pourcentage change face à E68-C sont W et SANM. La réduction économise 331 USD sur W et coûte 1 127 USD sur SANM. Aucune des six combinaisons ne satisfait les critères de suivi. Aucune activation.

## 2026-12-28 — E70 · Reconnaître les grands gagnants avant l’achat — SUIVI ÉCARTÉ

[Rapport E70](../backtesting/us_e70_gagnants_20261228/README.md) et [graphique](../backtesting/us_e70_gagnants_20261228/e70.png). Sur E64-B5 à 0,08 % de frais par côté, le consensus de trois indicateurs sur quatre manque les 19 grands gagnants du témoin. Sa seule exception sur ALNY donne un solde final de 139 835 USD contre 140 419 USD pour E68-C. Les trois grands gagnants réduits par E68-C étaient en retard sur SPY à cinq et vingt séances. Cette observation après calcul reste à tester séparément. Aucune activation.

## 2026-12-28 — E71 · Reconnaître les rebonds après une baisse — SUIVI ÉCARTÉ

[Rapport E71](../backtesting/us_e71_rebonds_20261228/README.md) et [graphique](../backtesting/us_e71_rebonds_20261228/e71.png). Sur E64-B5 à 0,08 % par côté, E71-F repère 4 des 40 achats réduits clôturés et manque les trois grands gagnants. Solde de 139 818 USD contre 140 419 USD pour E68-C. Le double retard sur SPY et la progression Per Symbol donnent respectivement 141 422 et 141 296 USD. Leur avance disparaît au départ de janvier quand on conserve la taille protégée sur STX. Aucune activation.

## 2026-12-28 — E72 · Reprise partielle du montant sur signal Per Symbol — SUIVI ÉCARTÉ

[Rapport E72](../backtesting/us_e72_progression_20261228/README.md) et [graphique](../backtesting/us_e72_progression_20261228/e72.png). Sur E64-B5 au départ de janvier à 0,08 % par côté, restituer 75 % de la réduction donne 142 039 USD contre 140 419 USD pour E68-C. Les trois variantes repassent derrière E68-C en gardant STX au montant protégé. Sur la sélection secondaire C5, elles résistent à toutes les suspensions individuelles, tout en restant derrière le compte habituel de janvier à octobre. Aucune activation.

## 2026-12-28 — E73 · Résistance de C5 aux suspensions par paire — SUIVI ÉCARTÉ

[Rapport E73](../backtesting/us_e73_duos_20261228/README.md) et [graphique](../backtesting/us_e73_duos_20261228/e73.png). Les 5 720 suspensions par paire donnent un solde supérieur à E68-C et un recul maximal plus faible que le compte habituel de C5. En janvier à 0,08 % par côté, E71-D termine 315 USD derrière le compte habituel, écart porté à 4 776 USD en laissant VSEC et CIEN au montant protégé. Du 18 juin au 16 octobre, E71-D perd 1,83 % en poursuivant le compte de janvier et gagne 2,00 % avec un départ en liquidités. Aucun changement opérationnel.

## 2026-12-28 — E74 · Efficacité des montants à exposition comparable — SUIVI COMPARATIF PROPOSÉ

[Rapport E74](../backtesting/us_e74_exposition_20261228/README.md), [graphique](../backtesting/us_e74_exposition_20261228/e74.png) et [bilan E60 à E73](../backtesting/us_e74_exposition_20261228/bilan_e60_e73.md). Sur les 84 séances après le 17 juin avec positions conservées et 0,08 % de frais, C5 + E71-D conserve 1 768 USD de plus que le coefficient fixe choisi après coup à exposition voisine. Son recul maximal est plus profond de 0,23 point. Les critères historiques sont remplis aux deux tarifs pour C5. B5 + E68-C échoue sur les fenêtres au tarif élevé. Suivi proposé avec témoin C5 habituel. Aucune activation.

## 2026-12-28 — E74 · Suivi virtuel activé

[Quatre portefeuilles virtuels](../backtesting/us_e75_mois_20261228/suivi_e74.md) à 100 000 USD chacun. C5 témoin et C5 + E71-D partagent un pilote, B5 témoin et B5 + E68-C partagent le second. Première publication attendue à la prochaine sélection E49 admissible de l’étape 10. Les quatre soldes historiques et les propositions sont reproduits sur 198 séances. Aucun ordre envoyé.

## 2026-12-29 — E75 · Sensibilité à la suspension des ajustements pendant un mois

[Rapport E75](../backtesting/us_e75_mois_20261228/README.md) et [graphique](../backtesting/us_e75_mois_20261228/e75.png). Sur 196 parcours historiques, le test principal garde les positions du 17 juin. À 0,08 % de frais, B5 + E68-C reste devant la référence à 90 % de 527 USD après suspension en septembre. C5 + E71-D passe derrière de 471 USD après suspension en juillet. À 0,18 %, les signes restent identiques. Au redémarrage en liquidités du 18 juin, seul C5 passe tous les critères aux deux tarifs. Les règles du suivi restent inchangées.

## 2026-12-29 — E76 · Combinaison de C5 + E71-D et B5 + E68-C

[Rapport E76](../backtesting/us_e76_combinaison_20261229/README.md) et [graphique](../backtesting/us_e76_combinaison_20261229/e76.png). Avec 100 000 USD au total et des frais de 0,08 % par côté, la répartition 50/50 termine à 135 540 USD sur 198 séances. Les pondérations dynamiques B et C terminent à 129 142 et 129 931 USD. À partir du même portefeuille du 17 juin, B perd 5 896 USD et C 5 507 USD par rapport au 50/50. Un redémarrage en liquidités inverse les écarts. Aucun candidat dynamique ne satisfait les critères aux deux tarifs. Les comptes virtuels restent inchangés.

## 2026-12-29 — E77 · Renforcer la stratégie en retard

[Rapport E77](../backtesting/us_e77_retournements_20261229/README.md) et [graphique](../backtesting/us_e77_retournements_20261229/e77.png). E77-A termine à 137 138 USD sur 198 séances avec 0,08 % de frais, soit 1 598 USD devant le 50/50. Avec le portefeuille commun du 17 juin, elle préserve 4 028 USD supplémentaires, puis finit 1 007 USD derrière le témoin au redémarrage en liquidités. Les achats des 29 et 30 juillet représentent à eux seuls un écart de 4 926 USD sur les lots clôturés du départ commun. Les sept dates de compétence positive de Per Symbol ne coïncident avec aucun des 55 renforcements d’E77-C. E77-D reste à 50/50. Aucune variante retenue aux deux tarifs, suivi E74 inchangé.

## 2026-12-29 — E78 · Fiabilité du modèle Per Symbol

[Rapport E78](../backtesting/us_e78_fiabilite_20261229/README.md), [trajectoires](../backtesting/us_e78_fiabilite_20261229/e78.png) et [calibration](../backtesting/us_e78_fiabilite_20261229/calibration.png). Sur 1 807 LONG E49 évaluables, score moyen de 62,86 % et réussite de 33,26 %. La correction par tranche réduit l’erreur de Brier quotidienne de 0,3118 à 0,2397. La fréquence récente des autres LONG atteint 0,2289 en contrôle complémentaire. Sur B29, le panier perd de l’argent en décembre 2024, le classement relatif s’inverse en janvier et février 2025 et l’alerte sur cinq horizons arrive le 31 janvier. Aucun changement de modèle, de batch ou de suivi virtuel.

## 2026-12-29 — E79 · Reclasser les LONG par probabilité et espérance de gain

[Rapport E79](../backtesting/us_e79_esperance_20261229/README.md) et [graphique](../backtesting/us_e79_esperance_20261229/e79.png). Sur 198 séances E49, à 0,08 % par côté pour 100 000 $ initiaux, le témoin A termine à 97 926 $, B à 107 358 $, C à 116 331 $, D à 113 333 $, E à 109 036 $ et le témoin E62-F à 130 045 $. C combine 5, 10, 20 et 60 séances mais bat A sur seulement 4 des 15 fenêtres de 40 séances. D limite le recul à 12,66 % sur le parcours complet. En reprenant les positions de A en juin, D et E terminent 3 613 $ derrière A. Aucune nouvelle variante ne valide les critères aux deux tarifs. Aucun changement de modèle, de batch ou de suivi virtuel.

## 2026-12-29 — E80 · Mutualiser l’apprentissage LONG sur 1 788 titres

[Rapport E80](../backtesting/us_e80_mutualisation_20261229/README.md) et [graphique](../backtesting/us_e80_mutualisation_20261229/e80.png). Deux modèles LightGBM entraînés sur 2 198 962 exemples échus avant 2026. Pour 100 000 $ et 198 séances à 0,08 % par côté, A Per Symbol termine à 97 926 $, B commun à 113 331 $, C personnalisé à 103 265 $ et D dynamique à 104 738 $. C et D passent les critères relatifs à A aux deux tarifs, mais terminent à 98 169 $ et 99 584 $ à 0,18 %. B ne gagne que 6 puis 7 fenêtres sur 15. Le suivi virtuel de C et D reste à décider. Aucun changement de production.

## 2026-12-29 — Suivi virtuel E80-C et E80-D

Les deux comptes sont activés via `us_pipeline.virtual_portfolios.e80_enabled`. Le premier journal du 28 décembre 2026 contient cinq propositions par compte pour le 29 décembre, avec 100 000 $ par compte. Deux pilotes indépendants publient ensemble après la sélection E49 de l’étape 10, sans ordre Alpaca. Le modèle C est figé dans `service/q051_paper/models/e80_c.txt`. D part à 50 % pour chaque classement et n’ajuste sa pondération qu’après dix séances de résultats évaluables arrivés à échéance. Le suivi repart sans historique de prévisions. Le contrôle `scripts.research.us_e80_virtual_check` retrouve les 31 079 prédictions C et les 396 listes C et D de l’archive. La comparaison historique de la page Backtest propose E74 et E80 sur les mêmes séances, séparément des résultats prospectifs de la page Portefeuilles virtuels.

## 2026-12-29 — E81 · Apprendre par familles de titres

[Rapport E81](../backtesting/us_e81_familles_20261229/README.md) et [graphique](../backtesting/us_e81_familles_20261229/e81.png). Sur 198 séances à 0,08 % par côté pour 100 000 $ initiaux, six familles comportementales terminent à 141 235 $ avec un recul maximal de 11,82 %. Le modèle commun atteint 113 331 $ et le témoin à groupes aléatoires 147 724 $. Les familles battent le modèle commun sur onze fenêtres de quarante séances sur quinze, mais terminent 7 458 $ derrière lui au départ en espèces du 18 juin. Sans EFOR, MTRN et FICO, le solde de C tombe à 107 459 $. Aucun suivi E81 activé.

## 2026-12-29 — E82 · Consensus de cinq répartitions

[Rapport E82](../backtesting/us_e82_consensus_20261229/README.md) et [graphique](../backtesting/us_e82_consensus_20261229/e82.png). Sur 198 séances avec 100 000 $ et 0,08 % par côté, la moyenne B termine à 125 320 $, la médiane C à 93 658 $, les votes D à 109 479 $ et leur progression E à 91 615 $. Le modèle commun A atteint 113 331 $. B bat A sur 13 des 15 fenêtres aux deux tarifs, mais termine 13 830 $ derrière A au départ en espèces de juin. Sans ses trois meilleurs titres, B termine à 94 984 $. Les cinq votes améliorent la fréquence de réussite mais réduisent le gain moyen des gagnants. Les 418 simulations principales ne qualifient aucune variante pour le suivi virtuel. Aucun changement de production.

## 2026-12-29 — E83 · Cinq pilotes pour choisir les achats LONG

[Rapport E83](../backtesting/us_e83_pilotes_20261229/README.md) et [graphique](../backtesting/us_e83_pilotes_20261229/e83.png). Sur 198 séances avec 100 000 $ et 0,08 % par côté, les comptes séparés A terminent à 128 372 $, les voix égales B à 129 288 $, le rendement récent C à 140 173 $ et la trajectoire D à 157 800 $ avec un recul maximal de 14,21 %. D bat E82-B dans 7 fenêtres de quarante séances sur 15 aux deux tarifs. Au départ de juin à 0,18 %, il termine 2 131 $ derrière le modèle commun. Les 228 simulations principales ne qualifient aucune variante pour le suivi virtuel. Aucun changement de production.

## 2026-12-29 — E84 · Préparation des pilotes d’E83-D

[Rapport E84](../backtesting/us_e84_preparation_20261229/README.md) et [graphique](../backtesting/us_e84_preparation_20261229/e84.png). À 0,08 % par côté, sur 39 départs de quarante séances avec 100 000 $, les préparations de 20, 60 et 120 séances battent le départ sans historique respectivement 21, 24 et 23 fois. Sur 78 séances à partir du 29 juin, B termine à 116 840 $ contre 93 146 $ sans préparation. Au départ du 18 juin, B termine 1 384 $ derrière le témoin. Aucune durée ne remplit tous les critères du suivi virtuel. Aucun changement de production.

## 2026-12-29 — E85 · Transfert progressif des voix des pilotes

[Rapport E85](../backtesting/us_e85_transition_20261229/README.md) et [graphique](../backtesting/us_e85_transition_20261229/e85.png). Sur 178 séances à 0,08 % par côté avec 100 000 $ de départ, le maintien des voix préparées A termine à 109 520 $, les transitions de 5, 10 et 20 séances à 104 291 $, 104 291 $ et 104 295 $, le témoin sans préparation à 107 552 $. A devance ce témoin sur 77 des 139 fenêtres de quarante séances, avec un écart médian de 392 $. Son supplément de recul sur les 178 séances atteint 3,46 points. Aucune variante retenue pour le suivi virtuel. Aucun changement de production.

## 2026-12-29 — E86 · Repérer la baisse de fiabilité d’un pilote

[Rapport E86](../backtesting/us_e86_fiabilite_20261229/README.md) et [graphique](../backtesting/us_e86_fiabilite_20261229/e86.png). Sur 178 séances à 0,08 % par côté, la réduction progressive D termine à 118 809 $ contre 109 520 $ pour A et réduit le recul maximal de 17,88 % à 15,43 %. D bat A sur 63 des 139 fenêtres de quarante séances et conserve six des dix meilleures entrées de A. À 0,18 %, son recul atteint 20,35 %. Aucun suivi virtuel ajouté et aucun changement de production.

## 2026-12-29 — E87 · Montant et priorité des achats LONG

[Rapport E87](../backtesting/us_e87_priorite_20261229/README.md) et [graphique](../backtesting/us_e87_priorite_20261229/e87.png). Sur 178 séances à 0,08 % par côté, la réduction des montants B termine à 111 775 $ avec un recul de 14,57 %, contre 109 520 $ et 17,88 % pour A. B conserve les dix meilleures entrées de A et 86,8 % de leurs gains. Sur 139 départs de quarante séances, B limite le recul dans 116 cas et améliore le solde dans 57 cas. La réduction uniforme limite aussi le recul dans 116 cas. Aucun suivi virtuel ajouté et aucun changement de production.

## 2026-12-29 — E88 · Réduire les achats en cas de faiblesse collective

[Rapport E88](../backtesting/us_e88_collectif_20261229/README.md) et [graphique](../backtesting/us_e88_collectif_20261229/e88.png). Sur 178 séances à 0,08 % par côté pour 100 000 $ initiaux, la réduction progressive D termine à 107 147 $ contre 109 520 $ pour A et 111 775 $ pour E87-B. D réduit le recul maximal dans 94 des 139 fenêtres de quarante séances et améliore le solde dans 40 cas. Après huit des onze débuts d’alerte de majorité retenus sans chevauchement, le capital des pilotes progresse sur les cinq séances suivantes. Aucun suivi virtuel ajouté et aucun changement de production.

## 2026-12-29 — E89 · Rétablir les montants lors d’une reprise

[Rapport E89](../backtesting/us_e89_reprise_20261229/README.md) et [graphique](../backtesting/us_e89_reprise_20261229/e89.png). Sur 178 séances à 0,08 % par côté pour 100 000 $ initiaux, attendre trois hausses consécutives du capital des cinq pilotes donne 112 228 $ contre 111 775 $ pour E87-B. Le recul maximal passe de −14,57 % à −15,01 %. Cette règle dépasse E87-B sur 36 des 139 départs de quarante séances. En conservant le montant de référence pour le seul achat de DKNG du 6 août, son avance de 453 $ devient un retard de 558 $. Aucune variante retenue, aucun suivi virtuel ajouté et aucun changement de production.

## 2026-12-29 — E90 · Investir dès le ralentissement des pertes

[Rapport E90](../backtesting/us_e90_ralentissement_20261229/README.md) et [graphique](../backtesting/us_e90_ralentissement_20261229/e90.png). Sur 178 séances à 0,08 % par côté pour 100 000 $ initiaux, D termine à 113 119 $ contre 111 775 $ pour E87-B. Si ZD reste au montant de référence, D finit 107 $ derrière. Dans une analyse complémentaire, le premier palier de C seul gagne 157 $ face à E87-B à 0,08 % et 231 $ à 0,18 %. Seulement six épisodes au tarif ordinaire et un recul maximal accru. Aucune variante retenue, aucun ajout au suivi virtuel et aucun changement de production.

## 2026-12-29 — E91 · Confirmer la reprise des pilotes par la trajectoire du titre

[Rapport E91](../backtesting/us_e91_confirmation_20261229/README.md) et [graphique](../backtesting/us_e91_confirmation_20261229/e91.png). Sur 178 séances à 0,08 % par côté pour 100 000 $ initiaux, la double confirmation C termine à 111 906 $ contre 111 933 $ pour le premier palier d’E90-C et 111 775 $ pour E87-B. Par rapport au premier palier, C réduit la baisse maximale de 14,68 % à 14,57 %, améliore le solde sur 32 des 139 départs de quarante séances et le dégrade sur 45. Seules 11 dates d’achats renforcés face à E87-B dans ces fenêtres. Aucun suivi virtuel ajouté et aucun changement de production.

## 2026-12-29 — E92 · Amélioration du titre et force relative

[Rapport E92](../backtesting/us_e92_composantes_20261229/README.md) et [graphique](../backtesting/us_e92_composantes_20261229/e92.png). Sur 178 séances à 0,08 % par côté pour 100 000 $ initiaux, le premier palier d’E90-C termine à 111 933 $, l’amélioration du titre seule à 111 839 $, la force relative seule et la double confirmation à 111 906 $. Face à la double confirmation, la force relative seule améliore 4 soldes sur 139 départs de quarante séances, en laisse 124 identiques et en dégrade 11. Les achats concernés couvrent seulement cinq dates. Aucune variante retenue, aucun suivi virtuel ajouté et aucun changement de production.

## 2026-12-29 — E94 · Persistance de la force relative face à SPY ou aux pilotes

[Rapport E94](../backtesting/us_e94_persistance_20261229/README.md) et [graphique](../backtesting/us_e94_persistance_20261229/e94.png). Les trois règles proposées pour E93 sont intégrées comme témoins. Sur 178 séances à 0,08 % par côté pour 100 000 $ initiaux, la double confirmation E91-C conserve 111 906 $ contre 111 833 $ pour la meilleure nouvelle variante, la progression face à SPY. La baisse maximale reste à 14,57 %. Sur les 139 départs de quarante séances, changer de comparateur modifie les quantités sur trois à sept dates distinctes selon la règle. Aucune variante retenue, aucun ajout au suivi virtuel et aucun changement de production.

## 2026-12-29 — Suivi virtuel E83-A, E83-D et E87-B

Trois comptes simulés de 100 000 $ chacun après la sélection E49 de l’étape 10 du batch us_pipeline. Un journal commun e83-virtual-v1 publie les trois décisions ensemble. E83-A répartit le capital entre cinq parts de 20 000 $. E83-D combine leurs propositions et ajuste les voix à partir des performances relatives sur 5, 10, 20 et 60 séances. E87-B utilise ces voix après 20 séances de préparation et démarre alors ses propres pilotes. Il réduit progressivement le montant proposé par les pilotes en retard sur 5 et 10 séances, jusqu’à 25 %, en conservant la priorité des titres.

La page Portefeuilles virtuels indique l’attente du premier signal puis la préparation d’E87-B. Sa phase en liquidités est exclue de la comparaison. Dans la fenêtre Backtest, choisir le groupe à 100 000 $. Avec E87-B, la période commune historique s’étend de la clôture du 2 février au 16 octobre 2026. Les soldes tiennent compte des opérations déjà réalisées par les autres comptes. Aucun historique de simulation n’est injecté dans le journal quotidien.

Le [contrôle hors ligne](../../scripts/research/us_e83_virtual_check.py) reproduit 155 395 prévisions, 990 sélections de pilotes, 990 poids et 890 pénalités. Le [paquet](../../scripts/research/us_e83_bundle.py) regroupe les 30 modèles et leurs groupes de titres figés. Une sélection hors univers ou un modèle incompatible interrompt la publication du groupe sans modifier la sélection PAPER.

## 2026-12-29 — E95 · Du retard à l’avance sur les pilotes

[Rapport E95](../backtesting/us_e95_retournement_20261229/README.md) et [graphique](../backtesting/us_e95_retournement_20261229/e95.png). Après 178 séances, B et C égalent les 111 905,79 $ de la référence E91-C. D cède 28,60 $ sur GPI. Même baisse maximale en séance de 14,57 %. Les deux victoires de B sur 139 départs de quarante séances concernent le même achat de CRSP. Aucun ajout pour E95.

## 2026-12-29 — E96 · Dispersion des cinq pilotes

[Rapport E96](../backtesting/us_e96_dispersion_20261229/README.md) et [graphique](../backtesting/us_e96_dispersion_20261229/e96.png). Sur 178 séances à 0,08 % par côté, E96-C réduit les achats de 25 % quand les pilotes divergent et que leur écart de rendement sur cinq séances se creuse. Elle termine à 114 058,88 $ contre 111 905,79 $ pour E91-C. Le recul maximal passe de 14,57 % à 13,43 %. B, C et D passent les critères aux deux tarifs. C gagne 75 des 139 départs à quarante séances. Le signal de baisse reste instable selon les départs. Priorité proposée au suivi prospectif de C face à E91-C. Aucune activation.

## 2026-12-29 — Suivi virtuel E96-C · Écart croissant entre pilotes

E96-C rejoint le groupe E83 à 100 000 $ et le comparateur Backtest en période commune. Les 20 premières séances préparent les poids d’E83-D. E96-C et E87-B démarrent ensuite ensemble, chacun avec son propre capital. Les dix premières séances de leurs cinq pilotes servent à observer la dispersion avant toute réduction E96-C. Le [contrôle hors ligne](../../scripts/research/us_e96_virtual_check.py) reproduit 11 560 signaux et 37 524 montants demandés avant protection mixte. Les décisions prospectives restent séparées des backtests et des ordres Alpaca.

## 2026-12-29 — E97 · Accélération de l’écart entre pilotes

[Rapport E97](../backtesting/us_e97_acceleration_20261229/README.md) et [graphique](../backtesting/us_e97_acceleration_20261229/e97.png). Sur 178 séances à 0,08 % par côté, les montants gradués selon l’accélération sur 3, 5, 10 et 20 séances terminent à 108 028,33 $ contre 114 058,88 $ pour E96-C. Le recul maximal passe de 13,43 % à 12,39 %. La réduction des pertes ne compense pas les gains manqués. Aucune variante retenue.

## 2026-12-29 — E98 · Dimensionner les achats selon le nombre de pilotes

[Rapport E98](../backtesting/us_e98_consensus_20261229/README.md) et [graphique](../backtesting/us_e98_consensus_20261229/e98.png). Pendant les alertes E96-C, E98-B investit 50 % du montant prévu pour une ou deux voix, 75 % pour trois et 100 % pour quatre ou cinq. Sur 178 séances à 0,08 % par côté, B termine à 119 291,60 $ contre 114 058,88 $ pour E96-C. Le recul maximal passe de 13,43 % à 12,43 %. B, D et le témoin U passent les critères aux deux tarifs. Un seul achat sous alerte atteint quatre ou cinq voix sur le parcours principal. Priorité proposée au suivi prospectif de B. Aucune activation.

## 2026-12-30 — E99 · Réduction uniforme à 50 % pendant les alertes

[Rapport E99](../backtesting/us_e99_uniforme_20261230/README.md) et [graphique](../backtesting/us_e99_uniforme_20261230/e99.png). Sur 178 séances à 0,08 % par côté, E99 uniforme termine à 118 119,48 $ contre 119 291,60 $ pour E98-B et 114 058,88 $ pour E96-C. Le recul maximal passe de 12,43 % pour E98-B à 12,35 % pour E99 uniforme. Les 64 combinaisons de six décisions par tarif montrent que l’avantage d’E98-B dépend de CLB le 30 juillet. Sur 139 départs de quarante séances, 31 victoires, 77 égalités et 31 défaites pour E99 uniforme. Aucune variante retenue pour remplacer E98-B et aucune activation.

## 2026-12-30 — E100 · Trajectoire du consensus des cinq pilotes

[Rapport E100](../backtesting/us_e100_trajectoire_20261230/README.md) et [graphique](../backtesting/us_e100_trajectoire_20261230/e100.png). À 0,08 % par côté sur 178 séances, E98-B termine à 119 291,60 $. E100-B atteint 119 758,55 $ avec deux achats réduits. E100-C suit les présélections sur quatre séances et atteint 119 663,34 $ avec un recul de 12,34 % contre 12,43 % pour E98-B. Sur 139 départs de quarante séances, C obtient 51 victoires, 35 égalités et 53 défaites. Sur dix séances de présélection, E100-D termine à 115 893,30 $. Aucune règle ne passe les critères aux deux tarifs. E98-B reste la référence expérimentale, sans activation.

## 2026-12-30 — E101 · Retraits de propositions et détention des pilotes

[Rapport E101](../backtesting/us_e101_retraits_20261230/README.md) et [graphique](../backtesting/us_e101_retraits_20261230/e101.png). Sur 139 départs de quarante séances, les cinq pilotes perdent 25 952 voix lors des baisses de consensus. Parmi les 16 205 sorties de présélection, le pilote détient encore le titre dans 69,8 % des cas. À cinq séances, les titres toujours admissibles et détenus gagnent en moyenne 0,78 % contre 0,71 % pour les sorties. À date et transition identiques, les premiers gagnent 122 comparaisons sur 243. Aucun avantage régulier pour modifier les achats. Aucun déploiement.

## 2026-12-30 — E102 · La dernière proposition d’achat

[Rapport E102](../backtesting/us_e102_derniere_voix_20261230/README.md) et [graphique](../backtesting/us_e102_derniere_voix_20261230/e102.png). Sur les 139 départs glissants, aucune suite 4 → 3 → 2 → 1. Les 36 occurrences de 1 → 1 → 1 → 1 changent toutes de pilote à la dernière séance. Après une baisse à une voix, le cours gagne en moyenne 2,47 % à cinq séances contre 0,90 % pour une nouvelle proposition. À dates communes, 42 victoires sur 87. Sous alerte avec le même pilote, 15 hausses sur 17 mais seulement cinq cas achetés avec horizon complet. Aucun déploiement.

## 2026-12-30 — E103 · Renforcer le dernier pilote persistant

[Rapport E103](../backtesting/us_e103_renforcement_20261230/README.md) et [graphique](../backtesting/us_e103_renforcement_20261230/e103.png). Sur 178 séances à 0,08 % par côté, E98-B à 50 % termine à 119 291,60 $, E103-B à 75 % à 119 094,93 $ et E103-C à 100 % à 118 849,35 $. PLAB explique seul cet écart. Sur 139 départs de quarante séances, chaque variante gagne une fois, fait jeu égal 131 fois et perd sept fois. Sur cinq achats distincts en hausse à cinq séances dans E102, quatre ont déclenché une vente de protection. Conserver E98-B, sans activation.

## 2026-12-30 — E104 · Audit des stops et de la durée de détention

[Rapport E104](../backtesting/us_e104_stops_20261230/README.md) et [graphique](../backtesting/us_e104_stops_20261230/e104.png). À 0,08 % par côté sur 178 séances, E98-B à dix séances termine à 119 291,60 $ avec un recul de 12,43 %. La sortie à cinq séances termine à 113 637,13 $ avec un recul de 14,91 % et gagne 56 comparaisons sur 139 départs de quarante séances. Parmi 82 stops évaluables à l’échéance initiale, 36 cours restent sous le prix de vente et 31 dépassent le prix d’achat. Conserver dix séances comme référence. Aucune modification du batch.

## 2026-12-30 — E105 · Relever le stop après la cinquième clôture

[Rapport E105](../backtesting/us_e105_protection_20261230/README.md) et [graphique](../backtesting/us_e105_protection_20261230/e105.png). À 0,08 % par côté sur 178 séances, E105-B relève le stop à −2,5 % si le titre est en gain à la cinquième clôture. B termine à 133 053,52 $ avec un recul de 10,87 % contre 119 291,60 $ et 12,43 % pour E98-B. B devance le témoin sur 82 des 139 départs de quarante séances. Sans ses trois meilleurs achats supplémentaires, l’avance retombe à 259,66 $. Seule B satisfait les critères aux deux tarifs. Suivi simulé proposé avec E98-B, sans activation.

## 2026-12-30 — Suivi virtuel E98-B et E105-B

Paire activée sur la sélection scellée du 29 décembre, à 100 000 $ par compte. Préparation commune de vingt séances avec les pilotes E83. Journal indépendant et publication groupée à l’étape 10, sans ordre Alpaca. Les deux comptes figurent dans Portefeuilles virtuels et dans la comparaison historique à 100 000 $. Sur les archives, 37 524 propositions et 5 162 contrôles de stop concordent.

## 2026-12-30 — E106 · Quand réinvestir après une vente anticipée ?

[Rapport E106](../backtesting/us_e106_reinvestissement_20261230/README.md) et [graphique](../backtesting/us_e106_reinvestissement_20261230/e106.png). Sur 178 séances à 0,08 % par côté, E105-B termine à 133 053,52 $, E98-B à 119 291,60 $ et E106-C avec place et liquidités réservées à 116 556,54 $. Le réinvestissement devance l’attente sur 64 départs de quarante séances avec 23 égalités et 52 défaites. Médiane nulle aux deux tarifs. Aucun ajout d’E106-C au suivi virtuel.

## 2026-12-30 — E107 · Filtrer les remplacements anticipés

[Rapport E107](../backtesting/us_e107_remplacement_20261230/README.md) et [graphique](../backtesting/us_e107_remplacement_20261230/e107.png). Sur 178 séances à 0,08 % par côté, E105-B termine à 133 053,52 $, les seuils de trois et quatre voix à 116 289,84 $ et la progression sur quatre séances à 122 622,00 $. E105-B effectue quatorze remplacements, tous avec une ou deux voix. Sans les achats d’INTU et TSEM, son avance sur D tombe à 324,33 $. Aucune variante retenue. Conserver les deux suivis virtuels existants E98-B et E105-B.

## 2026-12-30 — E108 · Trajectoire des présélections et taille des remplacements

[Rapport E108](../backtesting/us_e108_reapparition_20261230/README.md) et [graphique](../backtesting/us_e108_reapparition_20261230/e108.png). À 0,08 % par côté sur 178 séances, E105-B termine à 133 053,52 $, E108-B à 133 039,77 $, C à 131 859,90 $, D à 131 555,27 $ et la réduction uniforme à 129 854,69 $. En retirant les achats d’INTU du 24 février et de TSEM du 10 mars, B gagne 138,83 $ face à A au premier tarif et perd 142,28 $ à 0,18 %. Aucune règle ne passe les critères. Maintenir E98-B et E105-B en virtuel.

## 2026-12-30 — E109 · Trajectoire du cours au retour en présélection

[Rapport E109](../backtesting/us_e109_rebond_20261230/README.md) et [graphique](../backtesting/us_e109_rebond_20261230/e109.png). Sur 178 séances, E109-A conserve la taille entière après une correction et atteint 133 347,80 $ contre 133 053,52 $ pour E105-B à 0,08 % par côté. À 0,18 %, A termine 545,11 $ derrière E105-B. Sans l’achat de PVH du 24 juin, A et E108-B finissent à égalité aux deux tarifs. Les trois critères réunis ne couvrent que deux retours clôturés distincts. Aucune variante retenue. Maintenir E98-B et E105-B en virtuel.

## 2026-12-30 — E110 · Audit de robustesse et du risque de surapprentissage

[Rapport E110](../backtesting/us_e110_robustesse_20261230/README.md) et [graphique](../backtesting/us_e110_robustesse_20261230/e110.png). Sur 22 études comparables, les 113 variantes et témoins correspondent à 70 trajectoires distinctes à 0,08 % par côté. Le meilleur Sharpe sur une moitié finit sous la médiane de l’autre dans 31,4 % des partitions à huit blocs. Le solde E105-B varie de 5 701 à 15 610 $ en déplaçant le stop de 0,5 point. Conserver E98-B comme référence de comparaison et observer E105-B sans modifier les règles. Aucune validation indépendante à ce stade.

## 2026-12-30 — Suivi prospectif E110 activé

E98-B sert de référence pour E105-B, E96-C et E87-B. Les quatre comptes sont à 100 000 $ à la clôture du 29 décembre, avec vingt séances de préparation restantes. Les [bilans E110](../backtesting/us_e110_robustesse_20261230/README.md) sont calculés à l’étape 10 après 60 et 120 séances communes observées hors préparation. Consultation et téléchargement CSV dans la page Portefeuilles virtuels. Aucune réinitialisation ni modification des paramètres de trading.

## 2026-12-30 — Extension du suivi prospectif E110 aux 30 portefeuilles

Une première comparaison descriptive des 30 comptes virtuels complétait le suivi à quatre. Le protocole ci-dessous remplace cette organisation.

## 2026-12-30 — E110, validation prospective commune des 30 portefeuilles

Le [protocole de validation E110 des 30 portefeuilles](../backtesting/us_e110_robustesse_20261230/validation_30.md) fixe le groupe et les règles avant la première observation. L’étape 10 publie un bilan intermédiaire à 60 séances communes puis compare les 29 stratégies à E98-B à 120 séances avec la correction de Romano-Wolf au seuil de 5 %. Les résultats et les CSV sont accessibles dans Portefeuilles virtuels. Aucune promotion automatique ni modification des ordres.

## 2026-12-31 — E111-A · Diagnostic de fiabilité du classement LONG

[Rapport E111-A](../backtesting/us_e111_fiabilite_20261231/README.md) et [graphique](../backtesting/us_e111_fiabilite_20261231/e111.png). Sur 2024–2026, suivre le meilleur classement des 20 séances de résultats connus à J+11 apporte +0,12 point moyen par signal face au Top 10 sur les 20 séances suivantes, contre −0,09 point avec un historique de 60 séances. Les deux intervalles incluent zéro. Trois alertes courtes sur onze précèdent une nouvelle période négative commune. Le contrôle d’échéance confirme un décalage d’une séance dans la prévision du pilote E74. Étudier une convention J+1 commune en recherche avant toute bascule. Aucun changement de production ni d’E110.

## 2026-12-31 — E111-B · Rejeu des quatre portefeuilles adaptatifs

[Rapport E111-B](../backtesting/us_e111b_adaptatif_20261231/README.md) et [comparaison interactive](../backtesting/us_e111b_adaptatif_20261231/comparaison.html). Sur 5 000 $ depuis janvier 2021 avec calendrier commun J+1 et derniers signaux le 16 octobre 2026, le Top 10 B29 termine à 13 455 $, B1 à 11 763 $, B2 à 10 040 $, B3 à 11 442 $ et B4 à 8 865 $. Aucun des vingt calendriers de B1 ne dépasse le témoin. Le contrôle exploratoire à 75 % permanent atteint 11 858 $ pour un repli maximal de 19,10 % contre 19,83 % pour B3. Aucune promotion ni modification des pilotes en service ou d’E110.

## 2026-12-31 — E112 · Détection précoce des pertes du Top 10 LONG

[Rapport E112](../backtesting/us_e112_signaux_20261231/README.md) et [graphique des huit alertes](../backtesting/us_e112_signaux_20261231/comparaison.png). Sur 1 407 paniers évaluables de janvier 2021 à septembre 2026, aucune alerte ne satisfait les critères de réduction des achats. Les résultats à 1, 3 et 5 séances se dégradent ensemble dès le 2 juin 2026 mais signalent aussi des rebonds. Une corrélation croissante entre les titres précède un meilleur résultat moyen dans cinq années sur six, avec un écart global de +1,23 point sur les 1 285 paniers comparables. Cette piste inverse reste à tester en portefeuille. Aucun changement de production ou d’E110.

## 2026-12-31 — E113 · Corrélation des candidats et taille des achats B29

[Rapport E113](../backtesting/us_e113_correlation_20261231/README.md) et [courbes interactives](../backtesting/us_e113_correlation_20261231/comparaison.html). En réduisant de moitié les nouveaux achats lorsque la corrélation ne progresse pas, 5 000 $ deviennent 17 255 $ contre 13 455 $ pour B29 et 12 033 $ pour le témoin fixe à 77 % du budget. Le repli maximal de 20,76 % dépasse les 19,55 % du témoin à exposition comparable. Les vingt plus grands gagnants de B29 sont conservés, mais 84 % de l’avance sur B29 se forme en 2026. Double critère non satisfait. Piste de suivi prospectif distinct, aucune activation.

## 2026-12-31 — E113 virtuel et validation E110 à 31

[Protocole prospectif à 31](../backtesting/us_e110_robustesse_20261230/validation_31.md). E113 dispose de son propre compte virtuel de 5 000 $ et utilise les candidats B29 de l’étape 10. Première clôture scellée le 30 décembre 2026, avant l’ouverture suivante. Les deux comptes E80 ont pu publier après restauration des fins de ligne originales du modèle vérifié. Les 31 comptes démarrent la préparation ensemble. Il reste 24 séances avant la première mesure de référence, puis bilans après 60 et 120 variations communes. La comparaison historique à 5 000 $ est disponible dans la page Backtest.

## 2026-12-31 — E114 · Transfert de la règle de corrélation

[Rapport E114](../backtesting/us_e114_correlation_20261231/README.md) et [courbes interactives](../backtesting/us_e114_correlation_20261231/comparaison.html). Sur le rejeu continu à 5 000 $, E114-A termine à 18 872 $, B à 12 935 $, C à 12 319 $ et D à 9 443 $. Seule D satisfait le double critère de capital et de repli face à son étalon fixe. A dépasse E33 en 2026 après avoir terminé 2025 derrière elle. Les quatre variantes restent en recherche.

## 2026-12-31 — E115 · Stabilité des réductions par corrélation

[Rapport E115](../backtesting/us_e115_stabilite_20261231/README.md) et [graphique](../backtesting/us_e115_stabilite_20261231/stabilite.png). Sur 1 213 fenêtres de 252 séances, E114-A devance E33 dans 53,1 % des cas et le témoin fixe à 78 % dans 86,6 %. Son avance finale sur E33 dépend de 2026. Pour les entrées de 2026, l’effet direct estimé des demi-achats atteint +2 413 $ chez E33 et −911 $ chez E74-B5. Ce dernier a gagné 1 920 $ sur 24 achats hors du Top 10 B29 les jours de réduction. Après correction pour huit comparaisons, les intervalles comprennent zéro. Suivi séparé d’E114-A proposé, aucune activation et aucun changement du groupe E110.

## 2026-12-31 — E114-A virtuel et validation E110 à 32

[Validation prospective à 32](../backtesting/us_e110_robustesse_20261230/validation_32.md). E114-A combine les décisions scellées d’E33 et d’E113 et gère son propre compte de 5 000 $. La validation à 31 restait en préparation avec zéro variation mesurée. Son journal est conservé. La nouvelle cohorte reprend la même première clôture du 30 décembre 2026, puis 24 séances de préparation et deux bilans à 60 et 120 variations communes. Comparaison historique à 5 000 $ disponible dans Backtest.

## 2026-12-31 — E116 · Corrélation propre à E74-B5

[Rapport E116](../backtesting/us_e116_correlation_b5_20261231/README.md) et [courbes interactives](../backtesting/us_e116_correlation_b5_20261231/comparaison.html). Pour 5 000 $, A atteint 12 783 $ avec un repli de 19,58 %. B reste à 11 815 $ comme E74-B5 faute de trajectoire exploitable. C atteint 13 108 $ avec un repli de 22,43 %. Seule A remplit le double critère du rejeu principal. Le budget de C est resté normal faute de mesure sur dix des 24 achats étudiés dans E115. Aucune activation d’E116.

## 2026-12-31 — E117 · Les réductions d’E116-C face au hasard

[Rapport E117](../backtesting/us_e117_hasard_20261231/README.md) et [graphique](../backtesting/us_e117_hasard_20261231/comparaison.png). Sur 3 005 simulations à 5 000 $, E116-C atteint 13 108 $ contre 11 815 $ pour E74-B5. Dans le test principal, 109 calendriers sur 999 font au moins aussi bien que C à fréquence identique. En neutralisant les réductions de 2025, l’avance de C tombe à 48 $. Le critère de 5 % fixé avant le calcul n’est pas atteint. E116-C reste en recherche et la validation à 32 reste inchangée.

## 2026-12-31 — E118 · Protection d’E116-A pendant les baisses

[Rapport E118](../backtesting/us_e118_protection_20261231/README.md) et [graphique](../backtesting/us_e118_protection_20261231/comparaison.png). Sur 3 005 simulations à 5 000 $, E116-A termine à 12 783 $ avec une baisse maximale de 19,58 %, contre 23,96 % pour E74-B5 et 19,69 % pour le budget fixe à 78 %. Dans le test principal, 363 calendriers sur 999 protègent au moins aussi bien. A limite mieux les baisses que B5 sur six des sept replis du SPY et dépasse la médiane des tirages sur deux. Le critère de protection de 5 % n’est pas atteint. A reste en recherche et la validation à 32 reste inchangée.

## 2026-12-31 — E119 · Trajectoires de marché avant les réductions d’E116-A

[Rapport E119](../backtesting/us_e119_trajectoires_20261231/README.md) et [graphique](../backtesting/us_e119_trajectoires_20261231/comparaison.png). Sur 856 journées rejouées à plein et demi-budget, les 406 réductions de A améliorent le rendement à onze séances 219 fois, le dégradent 119 fois et laissent les courbes identiques 68 fois. Aucune des quatre trajectoires de marché ne distingue ces cas de façon stable. En 2026, le coût des trois réductions les plus défavorables est concentré sur GLW, KLAC et W. Ce diagnostic rétrospectif laisse les règles et la validation à 32 inchangées.

## 2026-12-31 — E120 · Détecter les grands gagnants avant une réduction d’E116-A

[Rapport E120](../backtesting/us_e120_gagnants_20261231/README.md) et [graphique](../backtesting/us_e120_gagnants_20261231/comparaison.png). Sur 602 propositions, 472 achats à plein budget dont 61 gains nets d’au moins 10 %. Leur fréquence atteint 22,58 % en 2026 contre 13,04 % en 2025. Les quatre pistes sont insuffisantes pour justifier une exception. Seuls douze achats franchissent le sommet des vingt séances précédentes. Les règles et la validation à 32 restent inchangées.

## 2026-12-31 — E121 · Présence et retours dans la liste Oracle

[Rapport E121](../backtesting/us_e121_presence_oracle_20261231/README.md) et [graphique](../backtesting/us_e121_presence_oracle_20261231/comparaison.png). Sur les 51 achats sans comparaison récente dans E120, 46 correspondent à au moins cinq séances d’absence et cinq à une rupture de comparabilité. Après vingt séances d’absence, 4 achats sur 20 franchissent +10 % net contre 55 sur 431. Le rendement moyen de ce groupe passe de +2,15 % à +0,72 % sans les trois journées d’E119. La fréquence favorable ne se reproduit pas les jours à budget normal. Aucune activation.

## 2026-12-31 — E122 · Les retours Oracle sur la population complète

[Rapport E122](../backtesting/us_e122_retours_20261231/README.md) et [graphique](../backtesting/us_e122_retours_20261231/comparaison.png). Sur 232 834 observations, 410 des 3 426 retours après vingt séances d’absence gagnent au moins 10 % net, soit 11,97 % contre 14,25 % pour les autres signaux. Dans B5, 15 des 147 retours hors E121 atteignent ce seuil. L’avantage d’E121-A ne se généralise pas. Aucune modification du budget ou de la validation prospective.

## 2026-12-31 — E123 · Fiabilité des probabilités LONG Per Symbol

[Rapport E123](../backtesting/us_e123_probabilites_20261231/README.md) et [courbe mensuelle](../backtesting/us_e123_probabilites_20261231/mensuel.png). Sur 181 827 signaux Oracle évalués, 64 des 186 scores d’au moins 80 % finissent en gain. Chez les candidats LONG admissibles, le taux de gain tombe à 13,04 % en février 2025. Le rang relatif aux 60 scores précédents ne surpasse pas le score brut après filtrage LONG. Aucun changement de modèle ni de portefeuille.

## 2026-12-31 — E124 · Recalibrage quotidien du score LONG et alertes

[Rapport E124](../backtesting/us_e124_recalibrage_20261231/README.md) et [courbe](../backtesting/us_e124_recalibrage_20261231/suivi.png). Sur 18 384 signaux, le recalibrage ramène le Brier de 0,27941 à 0,23176, contre 0,23136 pour la simple fréquence sur 126 séances. La trajectoire ne donne pas d’avantage démontré. L’alerte du 26 février 2025 reste active pendant le rebond d’avril. Sur 1 279 paniers, la demi-exposition en alerte fait passer le rendement moyen de +0,314 % à +0,283 %. Aucune modification du batch, des portefeuilles ou d’E110.

## 2026-12-31 — E125 · Titres retenus et écartés par le filtre LONG

[Rapport E125](../backtesting/us_e125_selection_20261231/README.md) et [courbe](../backtesting/us_e125_selection_20261231/comparaison.png). En février 2025, 66 titres retenus et 64 écartés sur 506 paires terminent en gain. La faiblesse est déjà visible dans Oracle. Sur 18 635 paires évaluées à terme, l’écart moyen est de −0,195 point à poids égal par date et de +0,106 point à poids égal par paire. L’alerte relative à trois séances manque la baisse commune. Des ruptures d’échelle sur DD et MLI en juin 2026 restent à auditer. Aucun changement de production ou d’E110.

## 2026-12-31 — E126 · Retrait de DD et MLI et audit des ajustements de prix

[Rapport E126](../backtesting/us_e126_audit_20261231/README.md) et [impact sur les 32 comptes](../backtesting/us_e126_audit_20261231/impact.png). Les listes US passent à 1 786 titres. Le modèle f84316 conserve son contrat historique. Le contrôle de huit lots relève aussi des divergences sur KLAC, SBS et NVDA. À sélections figées et sans remplacement, le retrait de DD et MLI améliore 17 comptes, en pénalise sept et en laisse huit inchangés. Aucun réentraînement ni réinitialisation d’E110.

### 2026-12-31 — E126 · Correction de KLAC, SBS et NVDA

[Contrôles, sources et restauration](../backtesting/us_e126_correctif_20261231/README.md). Les deux tables quotidiennes ont été corrigées. Les lecteurs des indicateurs et des cibles concordent sur 5 274 lignes. À dix séances, 15 cibles LONG historiques changent de signe et 12 redeviennent calculables. Contrôle avant le prochain entraînement Oracle parcours. Le lot actif et les portefeuilles n’ont pas été remplacés.

## 2027-01-01 — E127 · Réentraînement US sur 1 786 titres et décision de remplacement

[Rapport](../backtesting/us_e127_20270101/README.md) et [comparateur des 32 portefeuilles](../backtesting/us_e127_20270101/comparaison.html). Le candidat caa8e0 est entraîné jusqu’au 31 décembre 2026 sur les cours corrigés. Les années 2021–2025 sont communes. Sur 199 séances de signaux en 2026, 16 comptes font mieux et 23 subissent un repli plus profond. B29 passe de −5,37 % à −9,55 %. L’avantage observé avec un nouveau départ à 5 000 USD ne se maintient pas avec le capital accumulé. Conserver f84316 actif et la validation E110 existante. Le contrôle complémentaire sans SNEX confirme la décision.

## 2027-01-01 — E128 · Audit des fractionnements sur 1 786 titres US

[Rapport et sources](../backtesting/us_e128_20270101/README.md) · [Couverture par titre](../backtesting/us_e128_20270101/univers.csv) · [Cibles à dix séances](../backtesting/us_e128_20270101/cibles.csv). L’harmonisation expérimentale de six titres inverse 31 résultats LONG et change 88 classements binaires Oracle. Les ruptures sur SNEX et ATRO affectent aussi les simulations. Avec onze exclusions rétrospectives, le candidat dépasse la référence sur 13 comptes sur 32. Conserver f84316 et contrôler les prix et les volumes avant réentraînement. Aucun changement de la base ni des portefeuilles.

## 2027-01-01 — E129 · Correction des 11 séries et audit de l’univers US

[Rapport, contrôles et sauvegarde](../backtesting/us_e129_20270101/README.md) · [1 786 titres](../backtesting/us_e129_20270101/univers.csv) · [Volumes à vérifier](../backtesting/us_e129_20270101/volumes_prioritaires.csv). Correction transactionnelle des deux tables locales sur 11 titres, avec 72 inversions de cibles LONG à dix séances. Les nouveaux entraînements Oracle parcours contrôlent les régressions et produisent un rapport de qualité. L’audit signale 67 autres titres à contrôler pour les volumes et 160 historiques arrêtés avant fin décembre. Le 19 octobre, 1 646 titres ont une barre sur les 1 661 nécessaires. Aucun modèle réentraîné ou activé, aucun changement des portefeuilles.

## 2027-01-01 — E130 · Univers US compatible avec Alpaca SIP

[Rapport et méthode](../backtesting/us_e130_20270101/README.md) · [95 OTC](../backtesting/us_e130_20270101/otc_95.csv) · [65 autres historiques](../backtesting/us_e130_20270101/autres_65.csv) · [Contrôles 2026](../backtesting/us_e130_20270101/couverture_2026.csv). Les deux listes opérationnelles passent de 1 786 à 1 626 titres. Avec le seuil commun de 93 %, les variables des deux modèles couvrent 251 séances sur 251 contre 199 auparavant. Mesure rétrospective avec biais de survivance, sans conclusion de rentabilité. Historiques conservés, aucun nouvel entraînement ou ordre.

## 2027-01-01 — E131 · Réentraînement sur les 1 626 titres E130

[Rapport](../backtesting/us_e131_20270101/README.md) · [Courbes](../backtesting/us_e131_20270101/comparaison.html) · [Contrôle à 163 places](../backtesting/us_e131_20270101/effets.csv). Le candidat 5a75ad est entraîné et transférable. Pour 5 000 USD au départ en 2026, B29 clôture à 4 259 USD contre 4 830 USD et 29 des 32 comptes reculent. Maintenir f84316 en exploitation. La signature E110 et le contrat E53 empêchent une substitution transparente.

## 2027-01-01 — E132 · Oracle, modèles individuels, pondérations et consensus

[Rapport](../backtesting/us_e132_20270101/README.md) · [Courbes interactives](../backtesting/us_e132_20270101/comparaison.html) · [Décomposition](../backtesting/us_e132_20270101/effets.csv). A améliore 23 comptes sur 32, mais un seul si le modèle individuel de NVDA reste inchangé. À sélection identique, le nouveau P2 seul retranche 746,80 USD au témoin B29 à 5 000 USD. Conserver f84316. Aucune bascule de modèle ou modification des validations prospectives.

## 2027-01-01 — E133 · Priorité des achats P2 et origine de l’écart entre les deux lots

[Rapport](../backtesting/us_e133_20270101/README.md) · [Courbes interactives](../backtesting/us_e133_20270101/comparaison.html) · [Contributions des quatre changements](../backtesting/us_e133_20270101/attribution_lots.csv). Le nouveau P2 modifie surtout les priorités d’achat. Sur B29, son effet passe de −746,80 USD dans le contexte E132 à +717,36 USD à 163 places avec la nouvelle estimation de rendement. Les 16 configurations attribuent en moyenne −368,67 USD sur −570,76 USD à l’estimation de rendement, avec de fortes interactions. Conserver f84316 et les validations E110. Aucune bascule en exploitation.

## 2027-01-01 — E134 · Rendement attendu et priorité des achats

[Rapport](../backtesting/us_e134_20270101/README.md) · [Courbes des 32 comptes](../backtesting/us_e134_20270101/comparaison.html) · [Qualité par trimestre](../backtesting/us_e134_20270101/qualite.csv). Les anciennes priorités rétablissent exactement les journaux et soldes dans les deux contextes. Sur B29, remplacer uniquement le rendement attendu produit −1 194,85 USD dans le contexte actif et +149,45 USD dans celui du candidat. Le classement LONG est peu informatif en 2026 et la probabilité de gain reproduit Win de P2. Conserver f84316. E135 proposée pour isoler l’apport de Win.

## 2027-01-01 — E135 · Oracle, Per Symbol et neutralisation de Win

[Rapport](../backtesting/us_e135_20270101/README.md) · [Comparaison par titre et courbes](../backtesting/us_e135_20270101/comparaison.html) · [Attribution sur cinq changements](../backtesting/us_e135_20270101/attribution.csv). Les probabilités Per Symbol 2026 sont identiques dans 99,74 % des comparaisons mais trop optimistes sur les listes LONG dans les deux lots. Sur B29, le rendement attendu et P2 expliquent la plus grande part de l’écart moyen. Sans Win, B29 perd 1 209,77 USD sur le lot actif. Le gain du candidat à 5 000 USD disparaît à 15 000 USD. Conserver Win et f84316. E136 proposée sur la calibration après sélection.

## 2027-01-01 — E136 · Fiabilité des probabilités après sélection LONG

[Rapport](../backtesting/us_e136_20270101/README.md) · [Suivi interactif](../backtesting/us_e136_20270101/comparaison.html) · [Étapes et trimestres](../backtesting/us_e136_20270101/etapes.csv). Le biais du candidat passe de +9,51 points après Oracle à +32,77 sur le top 10 puis +32,92 après AUC. L’écart persiste sans les cinq titres les plus fréquents. Les deux lots signalent une aggravation le 23 juin 2026, puis celle du 10 juillet précède un rebond. Aucune règle activée. E137 proposée pour comparer une calibration partagée aux références simples.
