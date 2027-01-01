# E130 — Univers US et données Alpaca au 1er janvier 2027

L’univers opérationnel passe de **1 786 à 1 626 titres**. Tous les titres conservés ont un cours local au 31 décembre 2026 et figurent comme actifs, négociables et hors OTC dans la réponse PAPER du compte `default`. Les historiques en base, les modèles et les portefeuilles n’ont pas été modifiés.

## Pourquoi 96 historiques se terminent le 16 octobre

Sur les 96, **95 sont OTC**. Le flux SIP n’a fourni aucun cours exploitable ultérieur pour ces codes. Le contrôle direct du flux OTC avec les mêmes identifiants a renvoyé HTTP 403 et « subscription does not permit querying OTC data ». Relancer la collecte SIP ne donne pas accès à cet autre flux. Ces résultats expliquent le blocage actuel. Ils ne datent pas un éventuel changement d’abonnement. Le 96e, **ATKR**, figure dans une [opération de rachat du 19 octobre](https://www.sec.gov/Archives/edgar/data/1666138/000166613826000041/atkr-20261019.htm).

Le [détail des 95 OTC](otc_95.csv) distingue le statut du titre et l’accès aux cours. Pour **94**, Alpaca déclare `active` et `tradable=true`. **TKOMY** est actif avec `tradable=false`. Même avec un indicateur positif, l’exécution dépend des règles du courtier, du compte et de l’ordre. Aucun ordre réel ou simulé n’a été envoyé. **COVTY** cumule un statut négociable et une fusion en numéraire enregistrée au 30 novembre. Il reste exclu.

Parmi les 94 déclarés négociables, 81 ont l’indicateur de fractionnement activé et 13 le signalent désactivé. Aucun des 95 n’est indiqué comme achetable sur marge et 53 portent l’indicateur `shortable=true`. Chaque ligne du rapport conserve ces indicateurs, le nom et l’identifiant de l’actif lorsqu’ils sont disponibles.

## Les 65 autres interruptions

Le [contrôle individuel](autres_65.csv) donne pour chaque ancien code le dernier cours local, le statut PAPER, l’opération, sa date, sa référence Alpaca et, lorsqu’il existe, le code associé.

| Cas | Titres | Décision |
| --- | ---: | --- |
| Ancien actif inactif après fusion ou acquisition | 50 | Retirer le code, conserver ses cours |
| Changement de code | 14 | Retirer l’ancien code, vérifier séparément le successeur |
| BNPQY, OTC actif et négociable, dernier cours le 15 octobre | 1 | Exclure tant que les données OTC restent inaccessibles |

Les changements identifiés sont BK → BNY, BKH → HZN, CUK → CCL, CWEN.A → CWEN, EQR → VMRK, FDP → DMC, GLPG → LKFT, HLX → HOS, IAC → PPLI, KYOCY → KYOAY, MSGS → MSGK, PSKY → SKYD, TCBI → TXCP et TOELY → TELWY. CCL et CWEN faisaient déjà partie de la liste. Une reprise automatique risquerait de mélanger des sociétés ou des catégories de titres différentes. Aucun historique ni modèle individuel n’a été transféré.

Le contrôle des barres SIP quotidiennes ajustées des splits, du 19 octobre au 31 décembre inclus, sans substitution de symbole, n’a trouvé pour aucun des 160 codes de barre à volume positif plus récente que le dernier cours local. Pour les séries arrêtées plus tôt, cette interrogation porte seulement sur cette fenêtre. MKTX et TECH ont chacun une ligne ultérieure sans volume. La date de l’opération peut différer de la dernière transaction. Le compteur d’imports recense les échecs visibles dans les journaux locaux disponibles.

Sources consultées le 1er janvier 2027 en lecture seule avec le compte PAPER par défaut. Le catalogue actif observé à 08 h 49 UTC a été complété par des requêtes individuelles pour les codes absents. Voir les [fiches des actifs](https://docs.alpaca.markets/us/v1.1/reference/get-v2-assets-1), les [opérations sur titres](https://docs.alpaca.markets/us/v1.1/reference/corporateactions-1), les [droits sur les flux](https://docs.alpaca.markets/us/docs/market-data-faq) et les [règles d’exécution](https://docs.alpaca.markets/us/v1.4.2/docs/orders-at-alpaca).

## Effet sur le pipeline et le backtest

Les [160 retraits](retraits.csv) figurent dans [la liste d’exclusion SIP](../../../config/data_quality/us_sip_exclusions.txt). Les listes [entraînement](../../../config/univers/univers_filtred_tradable.txt) et [batch](../../../config/univers_batch/univers_filtred_tradable.txt) sont identiques. DD et MLI restent exclus depuis E126. L’exclusion OTC dépend de l’accès aux cours. Une réintégration exigerait de vérifier le statut, l’historique, la continuité et la collecte quotidienne.

- La collecte de `us_pipeline`, la prédiction directionnelle et le backtest Winner utilisent par défaut `oracle_path.min_prediction_coverage_ratio` dans `config.yaml`. Avec 93 %, il faut **1 513 titres distincts sur 1 626**. Les lignes exclues ne compensent aucune absence. Les contrôles de SPY, des facteurs et de provenance restent en place. Le backtest autorise encore une dérogation explicite.
- Chaque étape vérifie ses propres données, respectivement les cours, les variables calculées et les scores. En PAPER, le compte confirme en plus les actifs éligibles à la séance. Un changement de statut ultérieur peut donc créer un écart. Le backtest n’applique aucun catalogue PAPER futur aux dates passées.
- Les nouveaux entraînements Oracle parcours et les nouvelles prédictions directionnelles excluent ces codes. Les anciens modèles conservent leur base de calcul des variables et leur taille de sélection figée. Le modèle actif conserve 179 places Oracle. En replay, les classements déjà enregistrés sont contrôlés, puis les entrées exclues sont écartées sans remplacement. Les sorties de positions existantes restent possibles.
- Sur un autre PC, synchroniser le code, les deux listes et le fichier d’exclusion ensemble. E130 n’exige aucune migration SQL.

## Vérifications

| Modèle | Univers original | Séances 2026 au seuil initial de 93 % | Même seuil sur les titres conservés |
| --- | ---: | ---: | ---: |
| Référence f84316 | 1 788 | 199 sur 251 | 251 sur 251 |
| Candidat caa8e0 | 1 786 | 199 sur 251 | 251 sur 251 |

[Contrôle quotidien](couverture_2026.csv) sur les variables archivées E127. Les 1 626 titres sont présents chaque séance. [Quatre reçus PAPER](recus_paper.csv) du 28 au 31 décembre portant sur l’univers de référence confirment les mêmes titres. Les cinq reçus précédents concernent un autre univers de 1 790 titres. Le 31 décembre, les 1 626 scores SQL du modèle de référence passent le contrôle de provenance et de couverture.

**Limite importante** — On connaît ici les titres qui ont survécu jusqu’à fin décembre. Les retirer rétroactivement crée un biais de survivance. Ces chiffres mesurent uniquement la couverture. Ils ne démontrent aucun gain de performance. Pour mesurer la rentabilité sans ce biais, il faut reconstituer l’univers connu à chaque date.

## Reproduction locale

Les scripts réutilisent les captures présentes dans `artifacts/research/us_e130`. Une nouvelle capture à une autre date peut donner des statuts différents. Le dernier contrôle nécessite les variables E127, les modèles, les reçus locaux et un accès en lecture à MySQL.

```powershell
python -m scripts.research.us_e130_alpaca
python -m scripts.research.us_e130_universe
python -m scripts.research.us_e130_coverage
```

L’installation des listes a déjà été réalisée sur ce poste avec `--install` pour le deuxième script. Sans cette option, il écrit seulement les rapports.
