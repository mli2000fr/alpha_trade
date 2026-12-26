# P5 — Validation prospective des portefeuilles T3, P1-A et P1-B

## Cohorte active v2 (23 décembre 2026 – 22 mars 2027)

Depuis le 22 décembre, `batch.yaml` contient `p5_forward_enabled: true` et `p5_forward_version: 2`. La tâche Windows existante lance [le moteur v2](../../scripts/research/us_p5_forward_v2.py) à 6 h 45, 11 h 15, 15 h 10 et 22 h 40 Paris, avec un délai de rattrapage jusqu'au 29 mars. La première exécution a retourné le code 0 et attend la décision pour le 23 décembre.

La nouvelle validation compare P1-A, P2 brut + P4 et P2 brut + P4 avec protection mixte sur 60 séances. Chaque livre commence à 4 000 USD en espèces. Les cibles proviennent des deux journaux virtuels P1-A et P2-P4 de 100 000 USD, liés à la sélection scellée du lot `model-factory-20261213163023-2320eb`. Le compte mixte applique sa propre protection aux cibles P2-P4. La capacité du pilote source peut empêcher des achats même si un compte de 4 000 USD dispose de liquidités. Les décisions sont capturées avant l'ouverture suivante, puis valorisées avec les données SIP cinq minutes. Un jour manqué est comptabilisé sans reconstruire un signal passé. Les cohortes v1 et v2 ont des fichiers distincts. La commande de contrôle `--check` reste réservée à v1.

[Bilan P5 v2](../../artifacts/research/us_p5_forward/20261223-v2/forward/summary.json) · [Protocole v2](../../artifacts/research/us_p5_forward/20261223-v2/forward/protocol.json) · [Journal](../../artifacts/research/us_p5_forward/20261223-v2/forward/run.log)

## Cohorte v1 archivée

La validation est programmée pour les 60 séances du 14 décembre 2026 au 11 mars 2027 inclus. Le [protocole figé](../../artifacts/research/us_p5_forward/20261213-v1/forward/protocol.json) conserve les empreintes des programmes et des modèles utilisés. Les trois comptes virtuels démarrent à 4 000 $ chacun sans position. Le passage au 1er janvier conserve positions, capital et historique.

**Comparaison principale** — Sur les mêmes décisions du pilote T3, mesurer le rendement et le drawdown maximal intraday de P1-A face à T3. P1-B sert de variante défensive. Le seuil de 30 % de drawdown est un critère d’observation. Aucune liquidation automatique n'est ajoutée à ce niveau. Observer aussi le nombre de clôtures, le taux gagnant net, les frais et l’exposition moyenne. SPY est suivi en variation du prix entre la première ouverture et la dernière clôture, hors dividendes et frais.

## Activer ou suspendre P5

Dans [batch.yaml](../../batch.yaml), modifier uniquement `p5_forward_enabled` sous `us_pipeline`.

```yaml
us_pipeline:
  p5_forward_enabled: true
```

Le [lanceur](../../scripts/research/us_p5_launcher.py) relit ce booléen à chaque passage. Avec `false`, il consigne la suspension dans [launcher.log](../../artifacts/research/us_p5_forward/20261213-v1/launcher.log) et quitte avant tout calcul P5. Il conserve le dernier bilan et les signaux déjà figés. Une valeur absente ou invalide bloque le lancement. Un traitement déjà en cours peut se terminer. La tâche Windows reste installée et les réglages du pipeline et de P4 sont indépendants.

Repasser à `true` permet la reprise au prochain passage. La durée de l’étude ne se décale pas. Les valorisations manquantes sont rattrapées. Une sélection déjà figée avant la pause reste utilisable pour la séance prévue. Les séances sans sélection figée avant l’ouverture ne génèrent aucun nouvel achat.

## Avant l’ouverture

La tâche locale Windows `AlphaTrade-P5-Forward-20261214` tourne en session utilisateur à 6 h 45, 11 h 15, 15 h 10 et 22 h 40, heure du PC. Elle reste indépendante du batch et des trois comptes Alpaca. Les passages jusqu’au 18 mars inclus permettent de rattraper les valorisations. Le compte Windows doit être connecté et le PC allumé lors d’au moins un passage entre la publication et l’ouverture.

Le 22 décembre 2026, son exécutable a été corrigé vers `E:\projets\.venv\Scripts\pythonw.exe` et son répertoire de travail vers `E:\projets`. Les quatre horaires ont été conservés. Les sources scellées utilisent des fins de ligne LF imposées par `.gitattributes` pour conserver les empreintes après un checkout Windows. Le lancement de contrôle a réussi (code 0) et valorisé six séances jusqu'au 21 décembre, toutes marquées `NO_PREOPEN_SNAPSHOT`. Le suivi attend toujours une sélection compatible avec son protocole v1.

1. Lire la dernière sélection B disponible au premier passage admissible. Contrôler date de séance précédente, heure de publication, empreintes et modèle `model-factory-20261118172104-2f6a31`. Conserver les candidats avant GPT. Un nouveau batch modèle ne doit pas être mélangé silencieusement au suivi.
2. Oracle H10 sur 1 790 titres, TOP 10 %, puis B LONG per-symbol, score > 0,50 et AUC ≥ 0,50. Au maximum 10 candidats. Pas de veto anti-SL ni de filtre humain. Le suivi mesure la stratégie et peut donc diverger des positions des comptes PAPER.
3. Reconstituer en lecture seule les 29 variables B jusqu’à la clôture du signal et ajouter le rang Oracle. Conserver les trois modèles d’espérance 2026 durant toute la validation, y compris début 2027. Calculer le gain moyen pondéré par la probabilité de réussite, moins la perte moyenne pondérée par la probabilité d’échec.
4. Appliquer le [classement T3 et les coefficients P1](P1-A_P1-B.md). Le risque marginal à la baisse est calculé avec les 60 derniers rendements terminés et les positions du pilote à la clôture. L’historique de taille utilise les décisions historiques disponibles sur les 252 dernières séances, jusqu’au 1er octobre 2026, puis les achats prospectifs précédents. La période intermédiaire n’est pas reconstituée. Les quantités restent calculées au prix d’ouverture simulé.
5. Conserver le premier classement figé, son heure, ses entrées et ses coefficients. Sans fichier enregistré avant l’ouverture, aucune nouvelle entrée. Les positions existantes continuent d’être évaluées. La dernière sélection d’un autre jour est inutilisable.

## Après la clôture

À partir de 30 minutes après la clôture, lecture des [barres SIP](https://docs.alpaca.markets/us/reference/stockbarssingle-1) de cinq minutes et des [opérations sur titres](https://docs.alpaca.markets/us/reference/corporateactions-1) disponibles. Le prix d’ouverture de la première bougie régulière sert de prix simulé. Il n’y a ni délai ni confirmation. Le [suivi des cotations P4](us_p4_observe.md) reste isolé.

- Le pilote à 100 000 $ calcule les achats en fractions avec cinq places, maximum 20 % par titre, minimum 5 % et exposition plafonnée à 1×. Les trois comptes suivent ces achats en titres entiers avec un minimum de 50 $. T3 suit le poids entier, P1-A le module selon le recul intraday, P1-B selon trois risques.
- Stop à 5 % arrondi au centime, vente au prix d’ouverture si un gap traverse le stop. Sans TP ni trailing. Vente à l’ouverture de la 11ᵉ séance, entrée incluse dans les dix séances détenues. Frais de 0,08 % par côté. Pas de glissement ajouté. Les dividendes en espèces identifiés sont intégrés aux portefeuilles. Les événements complexes sur position ou discontinuités importantes nécessitent une vérification.
- Une ouverture absente empêche l’entrée du titre. Si ce titre était déjà détenu ou s’il s’agit de SPY, la valorisation est suspendue jusqu’à récupération. Les trous intraday sont comptabilisés. Le dernier prix connu est conservé sans présumer du franchissement d’un stop. Le drawdown et le nombre de stops peuvent donc être sous-estimés. Les cotations et annonces tardives peuvent différer des données déjà figées.
- Les positions ouvertes restent valorisées au dernier cours observé. Les 60 séances ne constituent ni 60 transactions indépendantes ni une validation sur un cycle complet.

## Suivi et contrôles

[Résumé actuel](../../artifacts/research/us_p5_forward/20261213-v1/forward/summary.json) · [Dossier des résultats](../../artifacts/research/us_p5_forward/20261213-v1/forward) · [Journal](../../artifacts/research/us_p5_forward/20261213-v1/forward/run.log)

Les fichiers `daily.csv` et `sessions.csv` apparaissent après la première valorisation. `orders.csv` apparaît au premier ordre simulé. Les jours sans signal figé sont marqués `NO_PREOPEN_SNAPSHOT`, les sélections vides `EMPTY_SELECTION`. En cas de `BLOCKED`, consulter le journal. Une reprise relit les fichiers figés et reconstruit les livres depuis zéro pour éviter tout double comptage.

Le [contrôle des 9 et 10 décembre](../../artifacts/research/us_p5_forward/20261213-v1/control/summary.json) est exclu des résultats. Le [contrôle historique](../../scripts/research/us_p5_validate.py) vérifie les 1 066 décisions, les 1 443 valorisations quotidiennes de chacun des trois comptes et leurs drawdowns contre les références P4. Les nouvelles séances restent soumises aux écarts de prix entre première bougie SIP et ouverture journalière, à la disponibilité des sources et à la composition du modèle quotidien.

Lancement manuel depuis la racine du projet avec `.venv\Scripts\python.exe -m scripts.research.us_p5_launcher`. Le paramètre `--check` limite le traitement aux deux séances historiques. L’ancien module interne `us_p5_forward` est conservé à l’identique pour les empreintes du protocole. L’appeler directement contournerait le réglage. Aucun compte de trading n’est relié aux livres de simulation.

