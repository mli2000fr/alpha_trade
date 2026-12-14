# Protocole : chevauchement des labels dans l'entraînement LONG par titre (B29)

Préparé puis exécuté le **15 décembre 2026**. Étape 1 terminée : **aucune variante admise, essai arrêté** (résultats en fin de document).
Dossier : `artifacts/research/us_b_overlap_training/20261215-v1`. Script : `scripts/research/us_b_overlap_training_20261215.py`.
Aucun changement du batch, de `config.yaml` ni des modèles servis.

## Constat qui motive l'essai

Chaque modèle LONG par titre apprend sur toutes les séances du titre. Le label d'une séance J couvre J+1 à J+11 :
dix labels consécutifs partagent donc presque le même parcours de prix. Mesures sur les 3 089 modèles B du lot
`us_q051_feature_groups/20261116-lot1` :

| Élément | Lignes | Fenêtres indépendantes équivalentes |
|---|---:|---:|
| Apprentissage, médiane | 1 249 | environ 125 |
| Calibration, médiane | 240 | environ 24 |
| Feuille minimale LightGBM (`min_child_samples=60`) | 60 | environ 6 |
| Minimum par classe, apprentissage / calibration | 40 / 15 | environ 4 / 1,5 |

Conséquences observées dans le diagnostic du 14 décembre : la probabilité ne classe pas les candidats (corrélation de
rang 0,00) et l'AUC de calibration, estimée sur environ 24 observations indépendantes, est liée négativement au résultat.

**La pondération d'unicité de López de Prado n'est pas une variante.** Les exemples formant une série quotidienne
dense, chaque label chevauche neuf voisins de chaque côté : l'unicité moyenne vaut environ 0,1 pour toutes les lignes.
Un poids constant ne modifie pas l'ajustement ; il n'y a rien à tester. Les trois variantes ci-dessous traitent le même
problème par des moyens qui changent réellement le modèle.

## Référence commune

- Même harnais que `scripts/research/us_q051_feature_groups_20261116.py` et `us_b_calibration_refresh_20261205.py` :
  pools Oracle TOP179 gelés, prix corrigés du 29 novembre, 431 tâches année/chunk, aucun appel fournisseur, SQL en lecture seule.
- Millésimes 2021 à 2026, apprentissage avant le 1er janvier Y−1, calibration sur l'année Y−1, labels disponibles avant chaque frontière.
- B29 : 24 variables compactes et cinq de volatilité. Label LONG net positif, SL5 ou open11, frais 8 pb par côté ;
  rendement net fourni par `labels(..., include_net=True)`.
- Sélection : TOP10 % Oracle, puis TOP10 LONG, probabilité > 0,50, AUC locale de calibration ≥ 0,50, sans remplacement.
- Éligibilité inchangée et commune : 756 lignes, 40 par classe, calibration 126 lignes et 15 par classe, calculées sur
  l'échantillon complet. Les variantes portent ainsi sur les mêmes titres et les mêmes années.
- Calibrateur inchangé : régression logistique C=1 sur le logit du score brut, année de calibration complète.

## Variantes, figées avant tout calcul

| Cas | Changement unique |
|---|---|
| CONTROL | Aucun. Les probabilités doivent reproduire les archives B à 2e-8 près ; sélection identique exigée. |
| N10 | Dix sous-modèles, chacun sur une séance d'apprentissage sur dix (dix décalages, labels sans chevauchement), `min_child_samples=6`. Score brut : moyenne des dix probabilités. |
| LEAF200 | `min_child_samples=200`, soit environ vingt fenêtres indépendantes par feuille. |
| ABSNET | Poids d'exemple égal à la valeur absolue du rendement net du label, plafonnée au 99e centile de l'apprentissage puis divisée par sa moyenne. |

Autres hyperparamètres conservés : 120 arbres, profondeur 3, 7 feuilles, taux 0,03, `reg_alpha` 1, `reg_lambda` 10, graine 42.
Le décalage d'une séance est son rang dans le calendrier NYSE modulo dix. ABSNET est la forme non dégénérée du poids
« rendement attribué » de López de Prado : elle oriente l'apprentissage vers le gain moyen plutôt que vers le taux gagnant.

## Étape 1 : signaux, sans replay

Population : candidats Oracle TOP179 gelés, signaux du 31/12/2020 au 15/09/2026. Résultat de chaque signal : rendement net
du label du harnais.

Critère principal : gain net moyen des signaux sélectionnés, variante moins CONTROL.
Une variante passe si les quatre conditions sont réunies :

1. écart positif, borne basse de l'intervalle unilatéral à 98,3 % au-dessus de zéro (trois variantes, correction de Bonferroni),
   bootstrap par blocs de dix séances, 5 000 tirages ;
2. écart positif au moins quatre années sur six ;
3. nombre de signaux sélectionnés au moins égal à 80 % de celui de CONTROL ;
4. corrélation de rang quotidienne entre probabilité et rendement net, sur le pool entier, supérieure ou égale à celle de CONTROL.

Mesures rapportées sans valeur de décision : taux gagnant, pente de calibration, relation entre AUC de calibration et
résultat, part des signaux communs avec CONTROL, résultats du 26/11/2024 au 07/04/2025.

Si aucune variante ne passe, l'essai s'arrête et est inscrit au registre en `NO_GO`.

## Étape 2 : portefeuille, seulement pour une variante admise

1. Replay B TOP10, 4 000 USD, 01/01/2021–01/10/2026, règles du témoin (+297,35 %, DD −40,99 %), témoin reproduit à l'identique.
2. Si le rendement et le DD sont tous deux au moins égaux à ceux du témoin : replay P2 brut + P4 sur les dix configurations
   habituelles (cinq capitaux, frais 8 et 18 pb). Admission si rendement et DD sont au moins égaux au témoin dans huit cas sur dix.

Les scores d'espérance sont archivés pour tout le pool Oracle. Les scores P2 ne le sont que pour les candidats B : ceux des nouveaux
candidats seront recalculés avec les têtes annuelles existantes, sans réentraînement, point à vérifier à la préparation.

## Confirmation hors période

Les signaux postérieurs au 1er octobre 2026 n'ont servi à aucune recherche. Pour une variante admise à l'étape 2, le critère
principal de l'étape 1 est recalculé une seule fois sur les signaux échus depuis cette date, avec les modèles 2026.
Environ cinquante séances : puissance faible, résultat indicatif. La validation réelle reste le suivi prospectif.

## Garde-fous

- Arrêt immédiat si l'identité de CONTROL échoue.
- Aucun seuil, hyperparamètre ou critère modifié après lecture d'un résultat ; aucune variante ajoutée.
- Aucune écriture SQL, aucun appel fournisseur, LLM ou broker, aucun modèle publié dans `artifacts/models`.
- Limites conservées : univers rétrospectif de 1 790 titres, prix ajustés actuels, années déjà explorées.

## Coût et attente

Référence : les 432 tâches du 5 décembre ont duré environ une heure trente avec deux workers pour quatre variantes.
N10 entraîne dix sous-modèles par titre : compter trois à cinq heures au total, à confirmer par un pilote de trois tâches.

Attente a priori modeste : l'AUC directionnelle du profil est proche de 0,53 et les formulations précédentes (modèle
commun, recalibrage, actualisation trimestrielle) n'ont pas amélioré le témoin. L'essai vise surtout à établir si le
surapprentissage par chevauchement dégrade le classement, ce qu'aucune campagne antérieure n'a isolé.

## Résultat de l'étape 1

Exécution : 431 tâches, 3 089 couples titre/année, six workers, environ vingt minutes. Témoin : 182 863 probabilités
identiques aux archives B (écart maximal 0) et sélection identique aux 10 492 signaux archivés. Aucune abstention.
10 054 signaux du témoin évalués ; les autres, émis dans les dernières séances de chaque année, n'ont pas de label échu
dans le lot annuel.

| Mesure | CONTROL | N10 | LEAF200 | ABSNET |
|---|---:|---:|---:|---:|
| Signaux sélectionnés | 10 054 | 8 634 | 9 474 | 9 901 |
| Gain net moyen par signal | +0,336 % | +0,287 % | +0,195 % | +0,287 % |
| Écart au témoin |  | −0,049 | −0,141 | −0,049 |
| Borne basse à 98,3 % |  | −0,348 | −0,406 | −0,285 |
| Années favorables sur six |  | 3 | 3 | 2 |
| Gagnants | 35,46 % | 34,99 % | 34,34 % | 35,01 % |
| Corrélation de rang sur le pool | 0,0027 | 0,0031 | 0,0013 | 0,0030 |
| Signaux communs avec le témoin |  | 4 782 | 5 628 | 5 740 |
| Gain net, 26/11/2024–07/04/2025 | −2,52 % | −2,38 % | −2,60 % | −2,60 % |
| Critères 1 / 2 / 3 / 4 |  | non / non / oui / oui | non / non / oui / non | non / non / oui / oui |

Aucune variante ne satisfait les critères 1 et 2 : **`NO_GO`**, étape 2 et confirmation hors période non ouvertes.

Lecture. Corriger le chevauchement ne change pas le résultat moyen, alors qu'il change près de la moitié des titres
retenus. La corrélation de rang reste nulle dans les quatre cas : le classement des candidats par les modèles par titre
est essentiellement du bruit, quel que soit le réglage de l'entraînement. Le gain net mesuré ici (+0,34 %) diffère de
celui du diagnostic du 14 décembre (+0,62 %) car le label du harnais applique les ouvertures en gap sous le stop.

Précisions d'exécution, fixées avant lecture des résultats : cohorte commune reprise des couples B archivés, le lot
d'origine écartant aussi les couples dont la calibration T0 ou A était constante ; N10 exigeait au moins cinq phases
contenant les deux classes, condition toujours remplie ; le contrôle des empreintes de code du lot d'origine est
remplacé par l'identité exacte du témoin.
