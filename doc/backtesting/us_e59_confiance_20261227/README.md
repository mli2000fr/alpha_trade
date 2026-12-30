# E59 · Peut-on détecter la perte de fiabilité de Per Symbol ?

**Décision du 27 décembre 2026. Garder E59 en recherche.** La première alerte arrive le 11 décembre 2024, neuf séances après le sommet du 27 novembre. Elle disparaît pendant les deux mois d’inversion du classement. À exposition comparable, une règle fixe à 50 % produit 22 444 $ de plus et un recul maximal plus faible. Aucun changement dans le batch, les modèles ou les comptes virtuels.

![Confiance en décembre 2024 et perte du portefeuille](e59.png)

## Ce que l’on savait en temps réel simulé

Chaque soir, E59 combine quatre notes de même poids. Deux portent sur les résultats déjà connus du modèle individuel et de l’ensemble des modèles. Les deux autres portent sur la trajectoire du score LONG à 3, 5, 10 et 20 séances et sur la ressemblance du contexte avec les données d’entraînement. Les fenêtres individuelles durent 20 et 60 séances. Une version antérieure du même titre pèse un quart d’une observation courante. Une mesure inconnue reçoit 50 sur 100. Un indice de 70 ne signifie pas 70 % de chances de gagner.

L’alerte collective exige trois moyennes quotidiennes consécutives sous 40. Elle sert à dater le problème. Le montant de chaque achat dépend de sa propre note, que le groupe soit en alerte ou non. Les cinq tranches de 20 points donnent successivement 0 %, 25 %, 50 %, 75 % et 100 % du montant proposé avant protection du compte. [Protocole fixé avant la mesure](protocole.md)

| Mois de sélection | Confiance moyenne | Jours d’alerte | Rendement des dix mieux notés par Per Symbol moins les dix derniers |
|---|---:|---:|---:|
| Novembre 2024 | 55,6 | 0 | +1,10 pt |
| Décembre 2024 | 42,8 | 6 | +1,05 pt |
| Janvier 2025 | 52,1 | 0 | −1,11 pt |
| Février 2025 | 44,0 | 0 | −0,21 pt |
| Mars 2025 | 53,7 | 0 | +1,41 pt |

Le rendement de la dernière colonne n’est définitif que onze séances après chaque sélection. Le 11 décembre, les derniers résultats utilisables sont ceux du 25 novembre. Le mois de décembre reste positif en classement relatif malgré la perte du panier. En février, la note collective tombe à 19,8 mais celle de trajectoire atteint 64,1 et celle d’environnement 53,2. Leur moyenne avec la note individuelle de 39,0 remonte à 44,0. Une hausse du score d’un modèle peut donc masquer sa difficulté à bien classer les titres.

Le 2 janvier 2025, aucune des dix nouvelles versions sélectionnées n’a de résultat échu et huit titres ont un historique antérieur. E59 retient neuf demi-tailles et un quart de taille pour ces dix candidats, avant les choix du pilote. Sur les cinq années, 1 206 sélections n’ont aucun résultat de la version courante sur 60 séances. La reprise de l’historique change la tranche de 60 de ces sélections. Sans reprise, le solde de la simulation est de 185 354 $ au tarif de 0,08 %. Le changement annuel ne suffit pas à expliquer les difficultés.

## Le test de compétence échoue

Sur 9 472 sélections LONG, 9 363 ont un résultat échu à la fin du test. Pour chaque prévision, le gain de compétence compare son erreur quadratique à celle de la fréquence de hausse observée pendant la calibration du modèle. Un gain positif indique une prévision plus précise. Chaque date reçoit le même poids au sein d’un groupe.

| Indicateur | Confiance sous 40 | Confiance de 60 ou plus | Écart haut moins bas et intervalle à 95 % |
|---|---:|---:|---:|
| Séances évaluables | 770 | 687 | |
| Gain de compétence | −0,04354 | −0,06463 | −0,02109 [−0,04142 à +0,00049] |
| Proportion gagnante | 36,18 % | 33,03 % | −3,15 pts [−8,92 à +2,62] |
| Rendement relatif à Oracle | +0,29 % | −0,40 % | −0,69 pt [−1,65 à +0,19] |

Les intervalles obtenus avec 2 000 rééchantillonnages par blocs de 40 séances recouvrent zéro. L’indice ne démontre ni l’avantage attendu ni une relation inverse exploitable. En comparant chaque soir les quarts supérieur et inférieur de même taille sur 1 009 dates complètes, le quart supérieur perd en moyenne 0,39 point de rendement relatif.

La dimension individuelle seule présente un écart de compétence favorable de 0,01252, mais un écart de rendement relatif défavorable de 0,91 point. La dimension trajectoire seule donne un écart de compétence de −0,03166. Ces comparaisons portent sur des groupes différents. Retirer une dimension modifie aussi les montants investis.

## Simulation de portefeuille

Compte neuf de 100 000 USD le 3 janvier 2022, achats du 4 janvier 2022 au 1er octobre 2026, 1 190 séances. Les décisions reprennent le pilote B29 historique, figé pour comparer les tailles. Les positions, protections, frais, liquidités et quantités entières évoluent séparément. Les deux colonnes de capital appliquent les frais indiqués à chaque achat et vente. Les autres mesures correspondent à 0,08 % par côté. Le recul maximal est calculé en séance. La baisse d’hiver compare les clôtures du 27 novembre 2024 et du 8 avril 2025.

| Méthode | Capital à 0,08 % | Capital à 0,18 % | Exposition moyenne | Recul maximal | Baisse d’hiver |
|---|---:|---:|---:|---:|---:|
| B29 | 385 096 $ | 292 170 $ | 72,10 % | −23,34 % | −21,22 % |
| Taille fixe 75 % | 287 640 $ | 237 467 $ | 54,85 % | −18,80 % | −17,19 % |
| Taille fixe 50 % | 204 388 $ | 178 550 $ | 36,84 % | −13,23 % | −12,08 % |
| **E59** | **181 945 $** | **158 263 $** | **37,08 %** | **−15,59 %** | **−11,63 %** |
| Barème inversé | 221 908 $ | 195 064 $ | 36,15 % | −13,44 % | −12,46 % |

Sur 856 propositions admissibles, E59 en bloque 10, en réduit 146 à 25 %, 496 à 50 % et 202 à 75 %. Deux seulement restent à pleine taille. Il y a 835 achats effectifs. Les 40 permutations conservent les mêmes tranches chaque trimestre mais les redistribuent entre les propositions. E59 n’en bat que deux, contre 38 exigées. Leur capital médian est de 210 250 $. Le barème inversé était prévu comme contrôle. Son résultat justifierait une vérification indépendante avant toute conclusion.

**Portée.** Le lot historique permet de tester l’hiver 2024–2025. Les comptes principaux écartent trois propositions SATS et une EXPI sans remplacement, afin de limiter les problèmes d’identité repérés en E47 et E48. Les sélections, l’historique des modèles et le pilote restent ceux du lot ancien. Cette expérience ne mesure pas directement le lot actuel E49. En gardant les quatre propositions, E59 termine à 179 972 $ contre 200 911 $ pour la demi-taille. Des prix quotidiens remplacent les données intrajournalières sur 839 des 5 912 observations titre-séance d’E59. La période a déjà servi à d’autres recherches.

## Piste de surveillance collective

Après lecture du test principal, on a examiné l’écart de classement moyen des dix sélections quotidiennes à partir de chaque date, jour du signal compris. Il est négatif sur 63 des 88 journées d’alerte évaluables (71,6 %), contre 545 sur 1 051 sans alerte (51,9 %). En gardant uniquement le premier jour de chaque épisode, il reste 14 cas sur 22. Ces fenêtres se chevauchent et en 2026 l’écart moyen sous alerte est positif. De plus, la sélection LONG ne sous-performe pas davantage Oracle en moyenne sous alerte. Ces résultats exploratoires invitent à séparer la surveillance du classement et la décision d’investir.

## Reproduire et vérifier

Depuis la racine du projet, avec les archives locales E1, E10, E15, E36 et E39 à E41, lancer dans cet ordre les modules Python `scripts.research.us_e59_confiance`, `scripts.research.us_e59_replay` et `scripts.research.us_e59_review` via `-m`. Les contrôles reproduisent les deux courbes B29 d’origine avec leurs soldes hérités, puis les comptes de comparaison repartent de 100 000 $. Une reconstruction distincte vérifie les effectifs et erreurs à J+11 par identité et version sur chaque sélection. Les signaux complets et transactions restent dans `artifacts/research/us_e59_confiance/20261227-v1`.

[Indicateurs quotidiens](daily.csv) · [Mois](monthly.csv) · [Diagnostic](diagnostic.csv) · [Tranches](bands.csv) · [Versions](versions.csv) · [Propositions](proposals.csv) · [Comptes](accounts.csv) · [Soldes](equity.csv) · [Exploration](exploratory.csv) · [Contrôles](manifest.json)
