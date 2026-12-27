# E48 — Identité des titres US, des cours aux ordres PAPER

**Audit du 27 décembre 2026 · Priorité à la séparation des historiques.** Le risque le plus immédiat est SATS. Le modèle LONG 2026 a été entraîné sur EchoStar, alors que le courtier propose maintenant une action préférentielle de Strive sous ce symbole. La double présence d’EXPI et AGNT fausse, elle, certains résultats historiques. Aucun ordre sur ces trois symboles dans les 36 ordres conservés. Les cinq séances disponibles ne permettent pas de conclure pour les périodes antérieures.

Le contrôle est en lecture seule. Les résultats ci-dessous n’ont modifié ni le référentiel, ni les modèles, ni les ordres ou les portefeuilles virtuels. Consulter en premier la [liste de vérification des 78 symboles](review.csv), puis les [cas du pipeline](pipeline_cases.csv).

![Effet de la déduplication sur les simulations et passage de SATS dans les étapes du pipeline](e48.png)

## 1. Deux problèmes distincts

### SATS a changé d’émetteur

EchoStar a remplacé SATS par ECHO le 24 juin 2026, comme le précise cet [avis déposé à la SEC](https://www.sec.gov/Archives/edgar/data/1976322/000182912626007057/themes_497.htm). Le [communiqué de Strive](https://www.sec.gov/Archives/edgar/data/1920406/000095010326015849/dp255260_ex9901.htm) annonce ensuite une action préférentielle sous SATS vers le 20 octobre. Dans les cinq captures Alpaca, SATS désigne Strive et ECHO désigne EchoStar. L’identifiant Alpaca local de SATS correspond désormais à ECHO.

- Le même identifiant interne 26072 relie les anciennes barres SATS, qui vont jusqu’au 2 juillet, et les 47 barres du 20 octobre au 24 décembre. Les séances après le changement de juin et avant la reprise d’octobre doivent être vérifiées à la source. L’historique d’entraînement du modèle d’octobre inclut neuf barres de la nouvelle période. La dernière observation admissible reconstruite pour les variables Per Symbol date du 2 juillet.
- Le modèle LONG SATS 2026 repose sur 997 observations de 2020 à 2024 et 239 de calibration en 2025, donc sur EchoStar. Dans le modèle global, la dernière cible Oracle disponible pour ce symbole date du 3 juin 2026.
- Du 18 au 24 décembre, les rangs Oracle sont 117, 128, 124, 157 et 185. Quatre passages dans les 179 premiers, aucun score LONG, aucune sélection finale et aucun ordre SATS conservé. La série récente reste sous les 60 séances consécutives requises dans [la construction des variables](../../../modelFactory/oracle_path/directional.py). Cette condition temporaire ne contrôle pas l’identité de l’émetteur.
- **Action prioritaire proposée** — Mettre en quarantaine les nouvelles entrées SATS en cas d’identité non résolue, séparer les deux instruments et interdire l’application du modèle EchoStar à Strive. Ne jamais bloquer une sortie de position existante sur ce seul motif. Aucune quarantaine activée par cet audit.

### EXPI et AGNT désignent le même titre

Le [8-K d’eXp World Holdings](https://www.sec.gov/Archives/edgar/data/1495932/000110465926056879/expi-20260507x8k.htm) confirme le changement. Le [communiqué officiel](https://www.sec.gov/Archives/edgar/data/1495932/000110465926056879/expi-20260507xex99d1.htm) donne le 8 mai 2026 à l’ouverture comme date d’effet. Le référentiel local conserve deux instruments actifs, 1090 et 10246, avec le même identifiant Alpaca. Les deux associations historiques commencent en 1900 sans fin. EXPI a cependant un historique marqué suspendu ou périmé.

Dans l’archive E9, AGNT et EXPI ont les mêmes ouverture, haut, bas, clôture et volume sur **2 069 séances**, du 7 février 2018 au 4 mai 2026 pour les correspondances exactes. Sur les 5 019 085 lignes de 1 790 symboles, sept autres paires coïncident sur la clôture et le volume pendant une seule séance, sans égalité complète. Même constat sur la seule paire complète dans chaque archive annuelle et dans les données du modèle opérationnel, où elle coïncide sur 1 591 séances.

Le 8 avril 2026, B29 achète simultanément les deux symboles avec 35,77 % de poids cible cumulé. En décembre, EXPI est absent des actifs disponibles, AGNT apparaît quatre fois dans le TOP10 LONG avant le pilote et jamais après. Aucun ordre AGNT ou EXPI dans les 36 enregistrements courtier.

## 2. Contrôle du pipeline de décembre

Le batch archivé est `model-factory-20261213163023-2320eb`. Les empreintes des sélections, de la couverture, des captures du courtier, du protocole et du manifeste Per Symbol sont vérifiées. Les quinze rapports de risque sont rattachés aux cinq sélections et leurs empreintes sont contrôlées. Les effectifs de prédictions concordent avec MySQL.

| Clôture de décembre | Admissibles chez Alpaca | Classés par Oracle | TOP10 LONG | Après pilote | Identifiants différents | Symboles absents |
|---|---:|---:|---:|---:|---:|---:|
| 18 | 1 727 | 1 631 | 10 | 5 | 13 | 62 |
| 21 | 1 726 | 1 631 | 10 | 0 | 13 | 63 |
| 22 | 1 726 | 1 631 | 10 | 1 | 13 | 63 |
| 23 | 1 726 | 1 631 | 10 | 0 | 13 | 63 |
| 24 | 1 725 | 1 630 | 10 | 0 | 14 | 64 |

Aucun identifiant actif commun à deux symboles du modèle dans les cinq captures du courtier. Le [contrôle de couverture](../../../service/q051_paper/coverage.py) associe les actifs par symbole et vérifie leur statut et leur négociabilité. Le [pipeline](../../../service/q051_paper/pipeline.py) utilise ensuite le classement sur les symboles prédits. Ces étapes n’assurent pas à elles seules la continuité avec l’instrument ayant servi à entraîner le modèle.

**Au 24 décembre**, sur 1 790 noms, 1 712 ont le même identifiant, 14 sont présents avec un autre identifiant et 64 sont absents. Ces catégories sont distinctes de la négociabilité. La comparaison utilise le référentiel local lu au moment de l’audit et les cinq captures datées, sans supposer que le référentiel local était inchangé ces jours-là.

- Parmi les 64 absents, le courtier retrouve le même identifiant sous neuf noms différents. BK → BNY, BKH → HZN, EQR → VMRK, EXPI → AGNT, GLPG → LKFT, HLX → HOS, MSGS → MSGK, PSKY → SKYD et TCBI → TXCP. Ce sont des rapprochements à vérifier avant toute substitution. Les 55 autres absences restent à qualifier.
- Les 14 identifiants différents concernent BEP, BIP, BN, CLBK, CRTO, NAVI, NVGS, OKE, OPRA, PBT, SATS, SUPN, SYY et TEVA. Un changement d’identifiant peut résulter d’une opération juridique, d’une conversion de titres ou d’une réutilisation de symbole.
- **NAVI** est le seul de ces cas à franchir le pilote. Le 18 décembre, il est premier du classement LONG et trois rapports de risque l’approuvent. Les ordres archivés incluent trois achats avec quantité exécutée positive, dont deux au statut final annulé. [Nasdaq documente la réorganisation de Navient du 28 octobre](https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2026-772) avec changement de nom et de CUSIP mais maintien du symbole. Aucun élément de cet audit ne permet de qualifier ces achats d’erreurs.
- Dans le référentiel entier, 112 identifiants Alpaca sont partagés par 224 symboles. Six groupes touchent le modèle. Seule la paire AGNT/EXPI y figure sous les deux noms. Le [détail des groupes](universe_aliases.csv) inclut aussi BK/BNY, ECHO/SATS, GLPG/LKFT, HON/HONIV et MEG/ONT. Ces collisions sont des pistes à examiner, sans fusion automatique.

La base consultée contient 36 demandes et 36 ordres courtier entre le 20 et le 23 décembre. Ils concernent GTM, NAVI, NET, PLAB et ZS. Ce périmètre ne permet ni d’exclure des anomalies plus anciennes ni de conclure sur d’autres comptes ou services.

## 3. Entraînement et sélection historique

Les six archives annuelles de recherche B de 2021 à 2026 et le modèle de décembre ont été contrôlés. L’archive 2021 a des cours pour 1 771 des 1 790 symboles prévus. Les autres couvrent 1 790 symboles. Les fenêtres se chevauchent et ne doivent pas être additionnées.

| Étape | Observation | Conséquence |
|---|---|---|
| Oracle global | 56 fenêtres d’entraînement et leurs validations reconstituées. Les effectifs concordent avec les modèles enregistrés. | Le titre peut peser deux fois le même jour. |
| Dernière fenêtre Oracle du batch de décembre | 1 375 dates avec les deux lignes sur 2 419 592 observations. Même cible à chaque fois. 198 paires ont aussi toutes les entrées identiques. | Une ligne par date représente 0,057 % des observations. Cela ne mesure pas l’effet sur le modèle. |
| Validation associée | 115 dates communes avec entrées et cible identiques sur 205 850 observations. | La redondance touche aussi l’évaluation. |
| Per Symbol LONG de décembre pour 2026 | Les 29 variables, les cibles et les dates de disponibilité coïncident sur les 997 exemples d’apprentissage et les 239 de calibration. Les fichiers de modèles sont identiques octet par octet. | Deux modèles séparés peuvent présenter deux fois le même signal. Aucun doublement de l’échantillon à l’intérieur d’un modèle individuel. |
| Variante B de recherche 2026 | Deux fichiers LONG identiques, chacun avec 1 249 observations et 239 de calibration. | Les modèles annuels précédents ne sont pas tous identiques. |
| Classements de recherche B | Les deux symboles sont ensemble dans les 179 premiers sur 1 109 des 1 443 séances. Les deux ont un score LONG sur 856 séances. | Tous deux sont retenus les 10 et 24 mars et le 7 avril 2026. |

Pour Oracle, l’égalité exacte exige la même cible et les 129 variables de base identiques, valeurs manquantes comprises. Les 44 rangs transversaux associés sont alors égaux à date identique. Pour les autres paires, les entrées peuvent différer malgré des prix bruts identiques. La colonne de proximité numérique est un diagnostic séparé.

À scores Oracle figés, retirer le nom hors période fait entrer le 180ᵉ titre sur 1 111 séances. **Ces entrants n’ont aucun score LONG dans le fichier de classement.** Le reclassement limité aux scores disponibles fait ressortir huit changements de sélection. Le 7 avril, SPHR remonte du rang 11 au rang 10 dans ce calcul. On ne peut pas en déduire le TOP10 exact après reconstruction de l’univers. Aucun score n’a été inventé.

## 4. Effet sur les backtests

Rejeu du 3 janvier 2023 au 1ᵉʳ octobre 2026 sur 939 séances, à partir de positions B29 communes et d’un capital de 124 249 $ au tarif de 0,08 % par côté. À 0,18 %, le capital commun est de 111 147 $. Les sept références sont vérifiées jour par jour avant les tests. Les 56 trajectoires couvrent sept règles, deux tarifs et quatre scénarios.

| Stratégie | Archive à 0,08 % | Doublon retiré avant pilote | Écart | Recul maximal après retrait | Après retrait à 0,18 % |
|---|---:|---:|---:|---:|---:|
| B29 | 380 035 $ | 388 304 $ | +8 268 $ | −23,34 % | 273 949 $ |
| E42 | 422 200 $ | 419 328 $ | −2 872 $ | −20,57 % | 312 006 $ |
| E43 | 429 994 $ | 426 765 $ | −3 229 $ | −20,63 % | 310 778 $ |
| E44 | 389 821 $ | 395 612 $ | +5 791 $ | −18,98 % | 288 422 $ |
| E47 | 401 572 $ | 399 224 $ | −2 347 $ | −19,22 % | 290 358 $ |
| E43 si favorable, sinon E42 | 423 070 $ | 419 545 $ | −3 525 $ | −20,45 % | 309 770 $ |
| Retour intégral au budget E43 en baisse | 432 074 $ | 429 535 $ | −2 538 $ | −20,85 % | 309 769 $ |

Les écarts sont calculés avant arrondi. Le scénario principal conserve le nom valide uniquement lorsque les deux sont dans la liste LONG. Il recalcule les priorités, les achats, les montants et la protection du pilote sur les candidats déjà disponibles. Il ne fait pas entrer les nouveaux candidats du reclassement théorique. Le 8 avril, EXPI et GLW sont achetés au lieu d’AGNT et EXPI. Le changement de composition concerne une séance et les poids diffèrent au total sur 53 dates. L’avance d’E47 sur E44 descend à **3 612 $**. Le [contrôle d’E47](../us_e47_essoufflement_20261227/README.md) obtenait 3 509 $ en conservant la somme en liquidités.

Deux scénarios plus larges illustrent la sensibilité de la trajectoire. En retirant tous les symboles hors période, même lorsqu’un seul nom est proposé, E43 termine à 479 173 $. L’exclusion totale des deux noms donne 525 329 $. Ces deux simulations retirent rétrospectivement des occasions valides. Elles ne constituent ni une estimation du rendement corrigé ni une stratégie à retenir. Le classement amont, les variables P4, les scores de risque, les régimes et les signaux restent figés. Aucun réentraînement et aucune réévaluation exhaustive des expériences E1 à E47.

## 5. Priorités proposées

1. **Avant de transmettre de nouveaux achats** — Comparer l’identité attendue par le modèle, le symbole valable à la date et l’actif négociable du courtier. Traiter les divergences non résolues avant le classement et revérifier à la soumission. Distinguer les sorties et les ordres de protection.
2. **Avant de réentraîner** — Créer une identité durable par titre et des périodes de validité par fournisseur. Relier EXPI et AGNT, séparer les deux SATS et documenter les transformations comme NAVI. Conserver les données sources et l’historique des corrections.
3. **Avant de départager les expériences** — Recalculer l’univers par date, les rangs, les cibles, les modèles Oracle et Per Symbol et les candidats entrants. Rejouer B29, E42 et E43 puis les autres variantes avec les frais et les dates communs.

## Reproduction et preuves

Le [protocole](protocole.md) et les [empreintes](manifest.json) accompagnent les résultats. Pour reproduire le constat, utiliser les exports MySQL datés du dossier. Le module `scripts.research.us_e48_database` actualise ces exports depuis la base en lecture seule et peut donc modifier l’instantané local. Lancer les autres modules depuis la racine avec les archives d’origine.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e48_identite
.\.venv\Scripts\python.exe -m scripts.research.us_e48_training
.\.venv\Scripts\python.exe -m scripts.research.us_e48_selection
.\.venv\Scripts\python.exe -m scripts.research.us_e48_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e48_review
.\.venv\Scripts\python.exe -m pytest -o addopts= -q --no-cov tests/test_us_e48_identite.py
```

[Archives de cours](prices.csv) · [Coïncidences](collisions.csv) · [Fenêtres Oracle](oracle.csv) · [Modèles LONG](long_models.csv) · [Échantillons LONG](training.csv) · [Classements EXPI et AGNT](pair_rankings.csv) · [Rangs modifiés](rank_changes.csv) · [Pipeline](pipeline.csv) · [Référentiel](db_metadata.csv) · [Historique SATS](db_sats.csv) · [Ordres agrégés](db_order_symbols.csv) · [Propositions du pilote](pilot.csv) · [Comptes simulés](accounts.csv)

Le balayage détaillé des cours porte sur les univers de recherche et du batch concerné. Les 13 145 symboles de toute la table de cours n’ont pas tous été comparés entre eux. La recherche d’égalités exactes peut manquer des historiques ajustés différemment ou sans période commune. Les identifiants partagés sont recherchés sur l’ensemble de la table des métadonnées.
