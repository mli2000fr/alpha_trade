# E36 — Les modèles LONG perdent-ils leur capacité à classer les titres ?

**Décision du 26 décembre 2026 — écarter la réduction automatique E36.** L’alerte arrive sept séances après le sommet du 27 novembre 2024, contre 61 pour E35. Elle atténue la baisse de cet hiver, mais réduit aussi 39 achats qui deviendront de grands gagnants. Sur le parcours complet, E26 termine avec 126 781 $ de plus qu’E26 avec E36, pour 100 000 $ de départ à 0,08 % de frais par côté.

![Alerte et reprise dans la simulation E36](e36.png)

## Quand le classement s’est-il inversé ?

La baisse du compte E26 commence après le **27 novembre 2024**. Le classement LONG reste favorable en moyenne en décembre. L’inversion mensuelle apparaît surtout en janvier et février 2025. En mars, les titres les mieux notés reprennent l’avantage alors que le panier LONG perd encore de l’argent.

| Sélection | Panier LONG | LONG moins Oracle | Dix premiers moins dix derniers | Modèles haussiers en erreur | Jours d’alerte E36 | Propositions réduites |
|---|---:|---:|---:|---:|---:|---:|
| Nov. 2024 | +0,50 % | −0,57 pt | +1,10 pt | 61,4 % | 2 | 0 |
| Déc. 2024 | −0,86 % | +0,62 pt | +1,05 pt | 71,4 % | 13 | 9 |
| Janv. 2025 | −1,90 % | −1,73 pt | −1,11 pt | 67,1 % | 3 | 0 |
| Févr. 2025 | −3,73 % | −0,59 pt | −0,21 pt | 86,9 % | 16 | 16 |
| Mars 2025 | −1,75 % | +0,94 pt | +1,41 pt | 80,9 % | 7 | 6 |
| Avril 2025 | +4,26 % | +1,07 pt | +3,06 pt | 53,7 % | 0 | 0 |

Les quatre premières mesures sont des moyennes des résultats finaux par date de sélection, à poids égal entre les séances exploitables. Les deux dernières sont les décisions effectivement possibles ce mois-là. Les résultats d’un signal du soir ne deviennent définitifs que onze séances plus tard. Le panier théorique regroupe les LONG choisis par B29. Le compte E26 tient aussi compte du capital disponible, des quantités, des protections et des positions antérieures. [Séries par date de sélection](cohorts.csv) · [Détail mensuel et annuel](periods.csv)

## Ce que l’on savait le 9 décembre

Dans les dix séances avant le sommet, aucune alerte effective. Le 9 décembre, le compte E26 a déjà perdu 4,28 % en clôture. Les derniers résultats définitifs utilisables sont ceux des sélections du 21 novembre. Les quatre indicateurs sont défavorables sur les dix dernières séances arrivées à échéance.

- Les dix meilleurs scores LONG font 1,14 point de moins que les dix plus faibles.
- La sélection LONG fait 1,63 point de moins que la moyenne des 179 candidats Oracle.
- L’erreur quadratique des probabilités dépasse de 0,0085 celle de la fréquence de réussite de calibration de chaque modèle. C’est une dégradation du score de Brier.
- En moyenne, 54,6 % des versions annonçant une probabilité de gain supérieure à 50 % se trompent.

Le premier ajustement après le sommet concerne UAL et GT à l’ouverture du 10 décembre. La dernière alerte avant le creux est celle du 12 mars. E36 touche 31 propositions entre le sommet et le creux et aucune en avril. E35 n’en touchait qu’une pendant la baisse et cinq en avril. [Signaux connus chaque soir](signals.csv) · [Achats proposés](decisions.csv) · [Replis du compte](drawdowns.csv)

## Règles et contrôles chronologiques

Le [protocole fixé avant simulation](protocole.md) compare les dix dernières séances arrivées à échéance aux quarante précédentes. Un indicateur vote si son résultat moyen sur dix séances est défavorable et se détériore, ou s’il est défavorable sur dix et vingt séances. Il faut au moins trois votes deux fois en trois séances. Une reprise suspend la réduction lorsque deux des trois mesures rapides d’E11 sont positives en moyenne sur trois séances. Il s’agit du rendement provisoire à une et trois séances et de l’avance sur Oracle à cinq séances.

Les quatre indicateurs d’efficacité attendent tous l’ouverture à J+11, même après un stop anticipé. Les mesures provisoires sont déjà datées de leur observation. La simulation vérifie la date de calibration, les échéances et la reproduction des séries E10 à partir des 182 759 observations de modèles d’E15. Pour le taux d’erreur collectif, chaque version distincte compte une fois par séance, y compris si plusieurs symboles partagent ses poids. Une prédiction supérieure à 50 % échoue en cas de rendement net nul ou négatif. Les données trop incomplètes entraînent une abstention.

Le moteur conserve le pilote B29 et les sorties. Chaque alerte effective divise par deux les montants visés des nouveaux achats E26, à partir de l’ouverture suivante. Les comptes ont des liquidités indépendantes. Les quantités réelles dépendent du capital accumulé. Les données quotidiennes suppléent les périodes intrajournalières incomplètes. Les clôtures de référence et celles d’E35 sont reproduites à 0,000001 $ près aux deux tarifs.

## L’alerte prédit-elle vraiment une perte de compétence ?

Sur 1 190 décisions, l’alerte de fond est active 615 fois. La reprise suspend 288 réductions et laisse 327 soirées d’alerte effective, dont 169 avec au moins une proposition. La mesure de calibration vote 89,4 % du temps et la proportion d’erreurs 72,3 % du temps. Ces deux indicateurs signalent fréquemment un problème, même lorsque le classement reste utile.

| État à la clôture | Fenêtres évaluables | Sélection derrière Oracle | Panier en perte | Classement inversé¹ |
|---|---:|---:|---:|---:|
| Alerte effective | 312 | 44,9 % | 42,3 % | 51,3 % |
| Réduction suspendue | 278 | 50,0 % | 46,0 % | 59,2 % |
| Hors alerte de fond | 549 | 46,6 % | 53,7 % | 52,4 % |

¹ Chaque comparaison utilise ses propres fenêtres complètes. La colonne des effectifs porte sur le critère principal, l’écart face à Oracle. Chaque fenêtre couvre les dix sélections de t à t+9 avec au moins huit résultats journaliers disponibles et une échéance commune à t+20.

Sous alerte effective, 140 fenêtres sur 312 finissent derrière Oracle. Toutes les autres situations réunies en comptent 395 sur 827 (47,8 %). L’écart de **−2,89 points** a un intervalle à 95 % de −13,46 à +7,42 points. Les fenêtres se chevauchent. Les 5 000 tirages de blocs de 40 séances et les contrôles à 20 et 60 séances ne confirment aucune capacité à anticiper ces retards. Sur les 86 débuts de suspension évaluables, 40 sont suivis d’une perte moyenne. La suspension laisse davantage de capital investi, sans démontrer qu’elle reconnaît les reprises. [Mesures](detection.csv) · [Résultats futurs séparés](outcomes.csv) · [Intervalles](intervals.csv)

## Portefeuilles simulés

Capital initial de 100 000 $ en 2021. Après l’amorçage commun, 93 717 $ au tarif habituel et 89 112 $ au tarif élevé à la clôture du 3 janvier 2022. Exécutions du 4 janvier 2022 au 1er octobre 2026.

| Règle | Capital à 0,08 % | Recul maximal en séance | Capital à 0,18 % | Recul maximal en séance |
|---|---:|---:|---:|---:|
| **E26** | **444 389 $** | −22,29 % | **322 550 $** | −24,29 % |
| E26 avec E35 | 395 468 $ | −21,99 % | 289 545 $ | −23,99 % |
| E26 avec E36 | 317 608 $ | −20,30 % | 242 624 $ | −23,26 % |
| E26 avec E36 sans suspension | 264 689 $ | −20,03 % | 206 655 $ | −22,64 % |
| B29 | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| B29 avec E36 | 285 996 $ | −22,37 % | 215 455 $ | −25,16 % |
| E33 simple | 465 989 $ | −20,08 % | 346 232 $ | −21,75 % |
| E33 simple avec E36 | 328 581 $ | −19,70 % | 255 706 $ | −22,51 % |

À 0,08 %, du 27 novembre au 4 avril, E26 perd 19,87 %, E35 perd 19,56 % et E36 perd 17,47 %. Sur la fenêtre fixe du 26 novembre au 8 avril, la perte d’E26 passe de 19,75 % à 17,67 % avec E36. Du 4 au 30 avril, le rebond atteint 16,27 % pour E26, 12,42 % avec E35 et 14,80 % avec E36. Les montants des positions prises avant avril continuent de peser sur le rebond.

La variante à une observation aboutit à 307 257 $, celle à cinq et vingt séances à 336 814 $, et celle à vingt et quatre-vingts séances à 329 440 $. Retirer un indicateur à la fois ou demander quatre votes ne rétablit pas l’avantage. Sur 199 rotations du calendrier E36, seules 12 font moins bien à frais habituels. La médiane atteint 355 401 $. Ces rotations conservent les jours d’alerte en nombre, mais affectent une médiane de 235 propositions contre 273 pour E36. [Comparaison complète](portfolios.csv) · [Rotations](rotations.csv) · [Synthèse](controls.csv)

## Pourquoi la réduction coûte autant

Le [contrôle supplémentaire](diagnostic.md) associe les achats par date d’entrée et symbole. À frais usuels, E36 réduit 273 propositions sur 860 et 272 achats sont exécutés pendant ces alertes. L’exposition moyenne passe de 69,79 % à 59,06 %. Les deux comptes conservent les 95 opérations gagnant au moins 15 %. Parmi elles, **39 démarrent sous alerte**. Leurs gains cumulés passent de 280 246 $ à 114 593 $. Les pertes sont aussi réduites, mais l’économie ne compense pas la baisse des gains. Les écarts incluent le réinvestissement et ne constituent pas une décomposition additive du capital final. [Opérations appariées](trades.csv)

Sur tout l’historique, l’écart moyen de rendement quotidien face à E26 vaut −3,16 points de base, avec un intervalle par blocs à 95 % de −5,07 à −1,36. Cet historique a déjà servi aux expériences précédentes. La réussite sur un épisode connu ne constitue pas une confirmation indépendante. Aucun changement de modèle, de batch, de portefeuille virtuel ou d’IHM.

[Décision et empreintes](manifest.json). Courbes et protocole horodaté dans `artifacts/research/us_e36_competence/20261226-v1`. Reproduction depuis la racine du projet avec les archives locales.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e36_competence
.\.venv\Scripts\python.exe -m scripts.research.us_e36_review
.\.venv\Scripts\python.exe -m pytest -o addopts= --no-cov -q tests/test_us_e36_competence.py
~~~
