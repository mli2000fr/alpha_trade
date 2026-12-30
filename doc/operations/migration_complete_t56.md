# T5.6 — Sauvegarde complète et restauration sur un autre PC

Implémentation du 31 octobre 2026. Accès : **Infra & Backups → T5.6**.
La sauvegarde sert aussi à constituer une copie de résilience : **le PC source
continue à fonctionner**. Aucune tâche, aucun batch, aucun watcher du PC source
n'est arrêté, désactivé ou reconfiguré par cet outil.

## Contenu des packages

### Exclure les bases

Dans **Créer une sauvegarde**, cocher **Exclure les bases de données de la
sauvegarde** pour ne pas interroger ni exporter les bases MySQL US, FR et CN.
Les fichiers SQLite reconnus (extensions `.db`, `.db3`, `.sqlite`, `.sqlite3`,
journaux associés ou signature SQLite) sont aussi exclus. Les scripts SQL du
projet restent inclus ; les dumps ou autres copies de bases déjà présents sous
forme de fichiers ne sont pas automatiquement identifiés. Le manifeste indique
explicitement l'absence des bases. Cette option fonctionne avec les deux profils.

Dans **Vérifier / restaurer**, cocher **Restaurer sans toucher aux bases de
données**, y compris pour restaurer une sauvegarde qui n'en contient pas. Aucun
client ni identifiant MySQL n'est nécessaire : les bases MySQL ne sont ni
sauvegardées, ni importées, ni modifiées. Les fichiers SQLite reconnus sur la
cible sont conservés ; ceux de l'archive ne sont pas installés. Les fichiers
gérés, les variables d'environnement et, si demandé, l'environnement Python
suivent le parcours complet normal. Attention : les configurations et variables
restaurées peuvent pointer vers d'autres bases ou contenir les identifiants de
la source. Vérifier les connexions avant toute reprise.

Le restaurateur autonome propose aussi cette option et la choisit automatiquement
pour un package sans bases. Ce parcours diffère de **Restauration des fichiers
uniquement**, qui conserve les variables et l'environnement Python existants.
Les fichiers de base utilisant un format ou un nom non reconnus ne sont pas
automatiquement protégés : les transférer et les conserver séparément.

### Exporter / importer uniquement un modèle entraîné

Utiliser ce profil lorsque le PC cible dispose déjà du projet, de son environnement Python et d’une base US alimentée. Les deux PC doivent disposer de cette version de T5.6. Pour installer aussi l’application et ses données sur un PC neuf, choisir le profil quotidien US ou complet.

1. Sur le PC source, ouvrir **Infra & Backups → T5.6 → Contenu de la sauvegarde → Exporter / importer uniquement un modèle entraîné**. Choisir le lot Oracle US terminé dans **Exporter un modèle**, saisir et confirmer le mot de passe puis lancer l’export.
2. Attendre la fin de la vérification dans **Suivi et packages**. Copier tout le répertoire contenant `manifest.json`, `progress.json`, `model/` et `metadata/`. Transmettre le mot de passe séparément.
3. Sur le PC cible, ouvrir le même profil dans T5.6 puis **Importer un modèle**. Renseigner le répertoire et le mot de passe. Utiliser uniquement des fichiers provenant d’une source de confiance.
4. Laisser l’activation décochée pour conserver le profil courant. **Vérifier et prévisualiser le modèle** contrôle les empreintes, la fiche SQL et les conflits. Actualiser le résultat puis vérifier l’identifiant avant de cliquer sur **Importer ce modèle**.

Le transfert utilise le projet où tourne l’IHM et sa connexion US configurée. Il ne lance aucune restauration complète, aucune commande SQL fournie par le package et aucun batch. Il peut être répété lorsque les fichiers et les métadonnées sont identiques. Une différence pour le même identifiant bloque l’import. Les fichiers sont vérifiés en zone temporaire avant installation.

| Élément | Périmètre |
|---|---|
| Fichiers | Fichiers de prédiction et contrats de `artifacts/models/<batch_id>/oracle_path/`, sans les grandes matrices d’entraînement. |
| `alpha_trade.model_training_batch` | Une fiche complète du lot sélectionné, chiffrée avec le modèle. Ajout uniquement si elle est absente. La commande et les métadonnées d’entraînement peuvent contenir des chemins de la machine source. |
| `alpha_trade.markets`, `alpha_trade.instruments` | Vérification du marché US et, si nécessaire, recherche de l’identifiant local de l’instrument de référence par son UID. Aucune insertion dans ces tables. |
| Autres données | Aucun transfert de prédictions, cours, comptes, ordres, données E110, secrets d’environnement, code de l’application ou historique SQL des autres entraînements. |

L’option d’activation modifie uniquement le champ `model_batch_id` du profil US actif dans le `config.yaml` cible, après validation du modèle et en dehors des batchs actifs. Les backtests et les profils désactivés conservent leurs références. Ce choix affecte le prochain batch, y compris les décisions PAPER. Un changement de modèle peut suspendre E110 et les expériences figées sur E49. Si l’écriture de la configuration échoue, l’import du modèle et de sa fiche reste acquis.

### Mode « Exploitation quotidienne US »

Dans **Contenu de la sauvegarde**, choisir
**Exploitation quotidienne US — modèle choisi et données utiles**, puis le
modèle dans la liste. Le modèle actuellement configuré est proposé lorsqu'il
est disponible. La sauvegarde complète historique reste disponible.

Le nouveau mode conserve :

- Le code et les dépendances épinglées nécessaires aux imports de l'application,
  les configurations, univers, prompts et variables d'environnement chiffrées.
- Le lot Oracle terminé sélectionné dans `artifacts/models`, avec ses contrats,
  poids Oracle, modèles LONG/SHORT et anti-SL éventuels, métriques et fichiers
  référencés par les contrôles d'intégrité. Les matrices/chunks d'entraînement,
  labels et grands panneaux de recherche sont exclus.
- Pour le lot E49 `model-factory-20261227104347-f84316`, le modèle historique
  `model-factory-20261213163023-2320eb` nécessaire à E53 est également inclus.
  Le cache d’E28 inclut `artifacts/sec_cache/company_tickers.json` et les
  fichiers `companyfacts/CIK*.json`. Les archives XML Form 4 sont exclues.
- Les prédictions de `oracle_path_p2_predictions` sont limitées au lot choisi
  et aux 30 derniers jours sur `trade_date`.
- Les états métier : campagnes Winner, ordres/fills, lots, comptes, décisions,
  journaux comptables et reçus/claims des parcours Q051/options/LLM. Les fichiers
  de protection, état du régime et préférences nécessaires sont conservés.
- **Le schéma complet de `alpha_trade` uniquement**, avec une sélection de
  lignes par table : 1 120 jours calendaires de bougies journalières et de
  features/contexte macro, 7 jours de bougies intraday, quotes et options,
  90 jours pour les autres événements. Le consensus conserve 14 jours et les
  dépôts/documents SEC 30 jours par défaut, avec élargissement si la fraîcheur
  configurée du LLM l'exige (âge maximal + 3 jours de marge). Les news gardent au moins la fenêtre de recalcul
  sentiment + 45 jours de contexte + 3 jours de marge : **100 jours** avec la
  configuration actuelle (52 + 45 + 3). Les dates futures des calendriers sont
  conservées. Les états métier et référentiels restent complets.

Les parents référencés par les lignes conservées sont ajoutés automatiquement,
y compris pour les clés étrangères composées. Le manifeste chiffré/authentifié
décrit la politique SQL et les comptes exacts de lignes exportées. Une table
nouvelle non classée provoque un refus explicite, jamais une exclusion silencieuse.
Les gros payloads fournisseurs bruts, labels de recherche et historiques de
backtests gardent leur structure SQL mais pas leurs données. Les vieux
intraday, dossiers de recherche, autres modèles et bases FR/CN sont exclus.

Les lignes sont lues dans une seule transaction US **READ ONLY / consistent
snapshot** ; les états des comptes ne sont pas tronqués selon leur ancienneté.
Les `TIMESTAMP` sont exportés en UTC. Les triggers d'identité sont installés
après les données afin de ne pas dépendre de l'ordre de chargement. La source
ne reçoit ni table temporaire, ni suppression, ni réécriture de configuration.

Le modèle choisi est raccordé **dans la copie archivée de `config.yaml`**. Le
profil quotidien actif doit être compatible : par exemple, B impose H10,
`compact_volatility` et, si activé, une tête anti-SL. Les autres fichiers du
modèle ne sont pas modifiés et leurs empreintes restent valides.

La restauration/commande autonome reconnaît ce profil dans le manifeste et
ne sauvegarde/remplace/valide que `alpha_trade` : **les bases FR/CN ne sont pas
touchées**, et leurs identifiants ne sont pas restaurés dans l'environnement.
La prévisualisation affiche ce périmètre avant confirmation. Les fichiers gérés
du projet cible sont remplacés comme dans le mode complet ; ses anciens modèles
sont mis de côté avec les autres fichiers précédents, pas mélangés au modèle choisi.
Les services restent arrêtés sur le PC cible jusqu'à reprise manuelle ; rien
n'est arrêté sur le PC source. Ne pas activer simultanément deux watchers sur
le même compte depuis deux PC sans organiser leur rôle de secours.

Ce package vise la prédiction et les jobs quotidiens, **pas une reprise
d'entraînement ni des backtests historiques longs**. Les dépendances Python et
les éventuels modèles de sentiment externes au projet peuvent nécessiter un
téléchargement sur le PC cible. Les contrôles de fraîcheur, droits fournisseurs,
capital et risque continuent à s'appliquer après restauration.

L'inventaire reste sans lecture de données SQL et donne les volumes des fichiers
retenus ; il ne faut pas le prendre pour une estimation exacte du volume SQL
compressé. Validation locale : politiques des 125 tables vérifiées par `EXPLAIN`,
export des DDL/triggers testé sans données, restauration US isolée et retour
arrière testés sur bases simulées. Aucune restauration réelle n'a été lancée.

### Mode complet

| Répertoire | Contenu |
|---|---|
| `donnees/alpha_trade` | Dump complet US, dont `news_raw`, pas le backup hebdomadaire partiel |
| `donnees/alpha_trade_fr` | Dump complet FR |
| `donnees/alpha_trade_cn` | Dump complet CN |
| `modeles` | Tous les arbres `artifacts/models*`, poids et contrats |
| `configuration` | Configurations, univers, presets, prompts classés par leur chemin ; métadonnées privées d'exécution |
| `application` | Source présent sur disque, y compris les modifications non commitées, tests et documents |
| `etats-et-archives` | `artifacts`, sorties, journaux et archives de recherche hors exclusions |
| `environnement` | Variables utilisées par l'application, valeurs et origine, chiffrées |
| `outils` et `restaurer.ps1` | Restaurateur autonome, utilisable avant d'installer l'IHM |

Les catégories conservent les chemins relatifs d'origine : ce ne sont pas des
répertoires à recopier manuellement dans l'application. Le restaurateur les
reconstitue. Chaque flux compressé et chiffré est fractionné à 2 Gio ; copier
**tout le répertoire**, dont `manifest.json`, `progress.json` et tous les fragments.

Exclusions : `.venv`, `.git`, caches Python/IDE, fichiers PID/verrous temporaires,
backups antérieurs et répertoires temporaires identifiés par `inventory.py`.
Le code courant est sauvegardé ; l'historique Git n'est pas transféré. Les
références de modèles, archives et verrous **métier** restent conservées : un
`execution.claim.json` scellé n'est pas un simple verrou de processus.

Les variables sont recherchées dans les sources/configurations et les familles
de fournisseurs connues, y compris les comptes Alpaca dynamiques. Les valeurs
effectives du processus ont priorité sur celles de l'utilisateur, puis celles
de la machine. `PATH`, les chemins système Windows et l'environnement du PC
ne sont pas transférés en bloc. Les variables absentes apparaissent comme telles.
Les secrets stockés dans des fichiers du projet sont également protégés puisque
**tous les packages**, pas seulement celui d'environnement, sont chiffrés.
Les variables pointant vers un chemin absolu externe au projet portent le
signalement `external_path` ; leurs fichiers ne sont pas copiés implicitement.

## Sauvegarde à chaud et limites de cohérence

Le mode IHM est `online`. Il utilise `mysqldump --single-transaction
--skip-lock-tables --routines --triggers --skip-events`, avec GTID/tablespaces
hors dump. Le mot de passe MySQL est transmis dans l'environnement du client,
jamais dans ses arguments. Aucun verrou global applicatif n'est ajouté.

Chaque base InnoDB bénéficie de sa propre transaction de lecture. Les trois
transactions et les fichiers ne sont **pas** un instantané global au même
instant. Le manifeste indique `source_mode: online`,
`cross_database_atomic: false`, `row_counts_authoritative: false` et
`source_services_unchanged: true`. Les modifications de données sur le PC source
sont autorisées ; les changements de schéma détectés invalident la sauvegarde.
Les tables non InnoDB sont refusées.
Chaque package SQL conserve son intervalle de début/fin d'export ; il ne
prétend pas connaître l'heure exacte d'ouverture de la transaction du client.

Les fichiers sont lus dans leur version disponible au moment de leur ouverture.
Pour les journaux append-only sous `log`/`logs`, la portion présente à l'ouverture
est archivée. Une modification en place pendant la lecture d'un autre fichier
fait échouer la sauvegarde. Ce refus n'interrompt pas le travail du PC source.
La présence de fichiers nouvellement créés après l'inventaire n'est pas garantie.
Les fichiers temporaires d'écriture atomique `*.json.<identifiant hexadécimal>.tmp`
et `*.json.tmp` sont exclus : leur disparition ne doit pas invalider l'export
d'une version JSON publiée.

Depuis le 1er novembre 2026, si un fichier d'état du filtre options a été
déplacé après l'inventaire dans une archive de reprise locale, l'export en ligne
peut lire cette copie sans la restaurer sur le PC source. Cette récupération
est bornée aux fichiers de claims, résumés, bindings et reçus d'exécution du
même compte/run. Elle exige la taille et la date de l'inventaire, le journal
d'archivage du même compte/run, puis son SHA-256 vérifié à la lecture.
Une ambiguïté, une empreinte incohérente ou l'absence de copie vérifiable
fait échouer la sauvegarde ; aucun fichier durable n'est silencieusement omis.
Le manifeste et le résultat exposent `archived_file_versions_recovered` et les
fichiers concernés portent `source_recovered_from`. Le suivi signale ces
récupérations. Ce mécanisme ne transforme pas l'export en instantané global.

En cas d'échec de lecture, les rapports conservent désormais le package, le
dernier fichier, le chemin exact en échec et la classe/code système disponibles
(`failed_path`, `cause_type`, `filesystem_errno`, `filesystem_winerror`). Aucun
contenu de fichier ou message brut de fournisseur n'est enregistré.
Si un entraînement/une collecte est actif, une sauvegarde ultérieure peut donc
être utile pour conserver sa version terminée.

`COMPLETE` signifie : export terminé, manifeste authentifié, fragments et
contenus relus avec succès. Cela ne prouve ni cohérence transactionnelle entre
les trois bases, ni réconciliation avec le broker, ni reprise d'exploitation
qualifiée. Un export interrompu/échoué ne possède pas de manifeste utilisable.

Un mode technique `quiescent` existe dans l'API pour un arrêt déjà organisé par
l'opérateur ; il n'est pas sélectionné par l'IHM et ne ferme jamais de service.
Ses comptages ne détectent pas toutes les mises à jour concurrentes à nombre
de lignes identique. Aucun mode ne suspend automatiquement la source.

## Créer et vérifier

1. Ouvrir T5.6, choisir un **nouveau** dossier, par défaut
   `backups/migrations/alpha-trade-<UTC>` ; utiliser ensuite un disque/autre PC
   pour conserver la copie de résilience.
2. Saisir deux fois un mot de passe d'au moins douze caractères. Le conserver
   séparément : aucune récupération du mot de passe n'est fournie.
3. Indiquer les chemins de `mysqldump.exe` et `mysql.exe`.
4. L'inventaire affiche tailles/nombres de fichiers et noms des variables,
   sans valeur. Lancer **Créer les packages chiffrés**.
5. Dans **Suivi et packages**, actualiser jusqu'à `COMPLETE`, puis copier le
   dossier entier et le vérifier depuis la copie.

Le bouton **Inventorier les fichiers et les variables** lance un worker de
lecture seul, sans mot de passe ni accès SQL. Le bloc sous le bouton se
rafraîchit toutes les deux secondes : fichiers parcourus, taille recensée,
dossier courant, temps écoulé, puis les tableaux finaux. **Arrêter cet
inventaire** ne vise que ce worker. L'inventaire reste utilisable pendant une
sauvegarde ; un nettoyage protège également ses journaux actifs ou en démarrage.

Correctif du 31 octobre : le parcours utilise `scandir` et ses attributs mis
en cache, avec contrôle des liens/jonctions, plutôt qu'une résolution Windows
de chaque chemin. La découverte des variables analyse seulement code et
configurations : ni les JSON sous `artifacts`, ni les résultats de recherche,
logs, tests, documentation ou fichiers de couverture ne sont lus pour cela.
Ces fichiers restent dans le périmètre de sauvegarde selon l'inventaire normal.
Les noms de variables des `.env` et des fichiers `*.env` sont également recensés,
sans afficher leurs valeurs.

Vérification locale : 1 060 287 fichiers parcourus en 21,01 s, puis 1 879
fichiers source/config analysés ; 30,73 s au total. Cette mesure n'est pas un
engagement de durée, notamment pendant les écritures d'autres opérations.
Un inventaire déjà lancé avec l'ancien code doit être relancé depuis la page
rechargée pour bénéficier du worker et de son suivi.

AES-256-GCM authentifie les blocs et la fin de chaque flux ; Scrypt dérive les
clés du mot de passe. Le manifeste est authentifié par HMAC et contient les
empreintes SHA-256 des fragments et outils portables. Les fichiers ne sont pas
décompressibles directement avec un gestionnaire ZIP.

Les secrets passent de l'IHM au worker par un pipe stdin anonyme, sans fichier
de requête, argument de commande ou sortie brute persistante. Le bouton de
lancement efface ensuite les champs sensibles de la session IHM.

### Suivi en direct

Dans **Suivi et packages**, choisir l'opération. Le bloc se rafraîchit
automatiquement toutes les **deux secondes**, sans recharger les formulaires.
Il affiche :

- une barre globale **estimée par étapes**, la phase et le temps écoulé ;
- la base/package et le fichier ou la table en cours ;
- les octets transférés, avec une seconde barre de volume lorsque le total
  est connu, ainsi que les nombres de fichiers/tables ;
- un journal défilant de 280 pixels, les 150 derniers événements et un bouton
  pour télécharger ces dernières lignes ;
- les erreurs et le retour arrière éventuel, sans afficher de secret.

Le journal intégral est `events.jsonl` et l'état courant `tracking.json`, dans
le dossier du worker ; ils sont également écrits dans le répertoire de sauvegarde
ou le rapport de restauration dès que ce répertoire existe. Les horaires de
l'écran sont ceux de Paris ; les événements sur disque portent une date UTC.
En cas d’échec pendant l’extraction, `failure.json` précise le package, le
fichier relatif, l’opération et le chemin système relatif impliqué.
Les événements de phase sont conservés, les compteurs sont limités à une écriture
par seconde et les traces de volume à une toutes les quinze secondes, plus les
fins de package. Le suivi n'enregistre aucun SQL, contenu de fichier, requête
complète ou valeur d'environnement.

Le pourcentage global est un repère d'étapes, **pas une estimation du temps
restant**. Un export SQL de taille inconnue affiche ses octets compressés ;
l'import affiche les octets SQL lus. Le pourcentage peut rester stable pendant
une longue requête ou une installation Python. Le processus arrêté sans résultat
final est signalé ; une erreur/annulation ne fait pas passer la barre à 100 %.
En restauration, 100 % n'est atteint qu'après la finalisation du worker et la
tentative de préparation Python ; un échec de cette dernière reste un avertissement.
Le restaurateur portable affiche également ses étapes dans PowerShell.

## Préparer le PC cible

Installer la même famille **Python majeure.mineure** et **MySQL majeure.mineure**
que celle du manifeste, ainsi que les clients `mysql` et `mysqldump`. Les trois
bases physiques sont `alpha_trade`, `alpha_trade_fr`, `alpha_trade_cn`.
Dans l’IHM, le contrôle Python peut être ignoré avec la case dédiée, décochée
par défaut ; ce contournement ne garantit pas la compatibilité des dépendances
ni de l’application restaurée. Le contrôle MySQL, le système et l’architecture
restent obligatoires.
Le restaurateur refuse un serveur non local et **le même UUID MySQL que la
source**, pour éviter d'écraser le serveur du PC encore actif.

Les comptes SQL `DEFINER` des procédures/triggers/événements doivent exister
sur le serveur cible. L'outil ne copie pas `mysql.user` et ne crée pas ces
comptes à votre place. Les chemins de certificats externes, services de coffre
distants, comptes Windows et logiciels système ne sont pas embarqués ; ils
doivent être disponibles sur le nouveau PC si la configuration les utilise.

Attendre l'arrêt des batchs **sur le PC cible** et empêcher leur relance par
les tâches Windows. L’IHM peut rester ouverte. Si son Python s’exécute depuis
le `.venv` cible, ne pas renommer ce répertoire : choisir de ne pas recréer
l’environnement avant la prévisualisation. Par défaut, la recréation reste
activée et une destination qui possède déjà un `.venv` est refusée.

Le dossier de packages et les journaux de restauration doivent être **hors du
projet cible**. Un disque externe convient ; la préparation et les anciens
fichiers sont conservés dans des dossiers privés à côté du projet pour assurer
les déplacements sur le même volume. Leurs noms sont courts afin de réduire le
risque de dépasser la limite de chemin Windows pendant l’extraction.

## Restaurer

Sur un PC sans installation Alpha Trade : lancer `restaurer.ps1` depuis
PowerShell. Il crée uniquement son propre environnement d'outils dans la copie
de sauvegarde et installe leurs versions figées. Un accès aux paquets Python
est requis. Il demande ensuite les chemins et mots de passe de façon interactive.

T5.6 affiche un bloc **Restaurer depuis PowerShell, sans l’IHM** sous le dossier
de sauvegarde, dans l'onglet de restauration et dans le suivi d'une sauvegarde
terminée. Le bloc de code possède le bouton Copier habituel. Exemple :

```powershell
& 'E:\Sauvegardes\alpha-trade-20261031\restaurer.ps1' -Action restore
```

Le script utilise son propre répertoire comme sauvegarde ; après copie sur
l'autre PC, adapter seulement son chemin dans la commande. Aucun mot de passe
n'est intégré dans la ligne de commande. Pour préremplir aussi le projet cible :

```powershell
& 'E:\Sauvegardes\alpha-trade-20261031\restaurer.ps1' -Action restore -TargetDir 'F:\projets'
```

Les nouveaux scripts acceptent également `-BackupDir` pour un autre répertoire
de packages et `-Python` pour l'exécutable Python installé sur le PC cible.
Pour `-Action recover`, le dossier de préimage reste demandé s'il n'est pas
explicitement fourni. Les sauvegardes créées avant cette évolution conservent
leur ancien script interactif. Avec le lanceur à jour, répondre **n** à
« Recréer un nouvel environnement Python ? » avant la prévisualisation pour
conserver le `.venv` du projet cible. Le lanceur portable continue d'utiliser
son propre environnement d'outils dans le dossier de sauvegarde.

Depuis une IHM à jour : dans **Vérifier / restaurer**, décocher si nécessaire
**Recréer un nouvel environnement Python avec les versions sauvegardées** avant
de prévisualiser. Si ce choix change ensuite, refaire la prévisualisation.
Examiner les bases et racines remplacées, puis confirmer le remplacement.
Le mot de passe des packages se renseigne **en haut de T5.6** ;
il s'agit du mot de passe choisi lors de la sauvegarde, distinct du mot de
passe MySQL du PC cible. La prévisualisation demande aussi le répertoire
contenant `manifest.json`, le projet cible, l'utilisateur et le mot de passe
MySQL cible. Son bouton reste cliquable : si un champ manque, l'IHM le précise
et ne lance aucun worker. Aucun remplacement n'est effectué par cette étape.

Les mots de passe restent en mémoire de session après **Vérifier les packages**
et **Prévisualiser** pour permettre leur enchaînement. Ils sont effacés après
le lancement d'une sauvegarde, restauration ou récupération ; aucune valeur
n'est inscrite dans le journal ou la commande. Un nouveau plan remet à zéro
la confirmation du remplacement et son résultat possède un état distinct de
celui du bouton. Le worker détaché attend au maximum quinze
minutes la fermeture des services du PC cible. Il ne ferme rien lui-même.

L'opération :

1. authentifie le manifeste, relit les fragments et archives, refuse traversées
   de chemins, doublons de casse, liens/jonctions et noms Windows ambigus ;
2. lie la confirmation au plan et à l'état des bases de destination ;
3. extrait les fichiers en préparation, contrôle les contrats/poids Oracle sans
   charger de pickle, et sauvegarde **l'existant chiffré avant le premier DROP** ;
4. recrée puis importe les trois schémas, sans fusion et sans `alembic upgrade` ;
5. vérifie schémas/objets et compte les lignes après import ; en mode online,
   les comptes ne peuvent pas être comparés à un compte source atomique ;
   écrit ensuite `database-ready.json` dans le rapport, authentifié par le mot
   de passe de la sauvegarde et lié au backup, au projet cible et au manifeste ;
6. remplace les racines gérées et l'arbre d'artefacts, empêchant le mélange de
   vieux modèles avec les nouveaux ; les répertoires hors périmètre restent ;
7. restaure les variables dans **HKCU Environment**, adapte leur préfixe de
   projet et conserve les identifiants MySQL locaux choisis pour la cible ;
8. remet à zéro uniquement `execution_locks` et les statuts PID de l'IHM ;
   conserve les journaux/idempotences métier et les fichiers source des anciens
   statuts ; restaure les événements SQL en **DISABLED** ;
9. si la recréation est activée, tente de créer un nouveau `.venv` avec les
   versions `pip freeze` figées. Sinon, aucun `.venv` n'est créé, déplacé ou
   modifié et aucune dépendance Python n'est installée dans le projet cible ;
   vérifier la compatibilité des dépendances déjà présentes.

Les dépendances locales/VCS non installables par un simple `nom==version` sont
signalées par `dependency_review_count` ; leurs URL éventuellement sensibles
ne sont pas inscrites dans les rapports. Les wheels CUDA/indices privés peuvent
demander une installation manuelle. Un échec de construction Python produit
`BUILD_FAILED_RETRY_REQUIRED` ; les données restaurées restent en place.

Les fichiers de configuration sont conservés tels quels ; les chemins absolus
qu'ils contiennent doivent être revus si le répertoire du projet change. Les
archives et contrats historiques scellés ne sont pas réécrits arbitrairement.
Les variables de processus déjà ouvertes ne changent pas : rouvrir une session
Windows/terminal avec l'environnement mis à jour avant d'utiliser l'application.

Le résultat `RESTORED_PAUSED` et le marqueur
`.alpha_trade_restore_pending.json` sont **informatifs**, sans modification
globale des moteurs. Rien ne démarre automatiquement. Avant une reprise réelle,
réconcilier comptes/positions/ordres du broker et les évolutions intervenues
depuis le backup. Une copie de résilience ne doit pas lancer un second watcher
sur les mêmes comptes pendant que le PC source les gère encore.

## Échec et récupération

Avant la validation des trois bases, une erreur tente de remettre les anciennes
bases et les fichiers en place. Statuts : `FAILED_ROLLED_BACK` ou
`FAILED_ROLLBACK_INCOMPLETE`.

Après `DATABASE_READY`, une erreur d'installation ne réimporte **pas** les
anciennes bases : les trois bases validées sont conservées. Seuls les fichiers
déjà déplacés et les variables utilisateur modifiées sont remis en place.
Si ce retour des fichiers réussit, le rapport passe à `FILES_PENDING` et
**Vérifier / restaurer** propose **Reprendre uniquement les fichiers et modèles**.
Renseigner à nouveau les mots de passe, corriger la cause indiquée dans
`failure.json`, puis cliquer ce bouton. Le worker vérifie le point de reprise
authentifié et l'état des trois bases, réextrait les packages de fichiers et
réessaie leur installation, sans `DROP`, import SQL ni sauvegarde de l'existant.
La reprise applique le choix Python du point de reprise authentifié ; si un
rapport ancien n'enregistre pas ce choix, elle laisse le `.venv` intact.
Un nouvel échec des fichiers laisse le même bouton disponible. Si le retour
des fichiers est incomplet (`FILES_ROLLBACK_INCOMPLETE`) ou que les bases ne
passent plus leur contrôle (`DATABASE_CHECK_FAILED`), la reprise automatique
des fichiers est refusée et un examen manuel est nécessaire. Aucun de ces
statuts ne redémarre les services.

Une tentative lancée avec une ancienne version du moteur ne possède pas ce
point de reprise : elle exige une nouvelle restauration complète des bases.

Les rapports sont sous le dossier choisi dans `journaux`. Ils contiennent le
chemin `existant-chiffre/recovery.json`, les archives chiffrées, ainsi que
`local-directories.json`, qui indique les fichiers de préparation et les anciens
fichiers conservés à côté du projet. Ces répertoires locaux peuvent contenir
la configuration en clair : les traiter comme le projet lui-même. Aucune purge
automatique n'est effectuée avant validation de la restauration.

Après coupure du processus/du PC, utiliser **le même mot de passe** et
`restaurer.ps1 -Action recover` ; indiquer le répertoire `existant-chiffre` du
rapport concerné, puis la destination d'origine. La récupération vérifie les
archives avant de remplacer les bases ; les fichiers partiels sont conservés
à part. Elle nécessite également l'arrêt des seuls services du PC cible.
Un verrou de migration laissé par une coupure doit être vérifié (PID éteint)
puis peut être archivé automatiquement à la prochaine tentative : le PID et
son heure de création sont vérifiés, afin de distinguer un processus actif
d'un PID réutilisé. Un verrou illisible ou un propriétaire inaccessible reste
bloquant. Un garde système tenu uniquement par les opérations de migration
empêche deux reprises concurrentes et est libéré par Windows à la mort du
worker. Ce garde n'est consulté ni par SQL, ni par les batchs métier, ni par le
watcher. Le suivi utilise le PID réel du worker Python, prioritaire sur celui
du lanceur `.venv`, et un même échec n'est plus journalisé deux fois.

### Nettoyage explicite des anciennes tentatives

Dans **Suivi et packages → Nettoyer les anciennes sauvegardes T5.6 et libérer
le verrou**, inventorier les dossiers, confirmer la suppression définitive,
puis cliquer **Nettoyer les anciennes sauvegardes et déverrouiller**.
Le périmètre est limité à `backups/migrations` et `backups/migration_jobs` ;
les sauvegardes planifiées DB/ML/FR/CN sont hors de cette action. Les exports
dans d'autres répertoires ne sont pas supprimés implicitement.

Les opérations actives et les propriétaires incertains bloquent le nettoyage.
Les dossiers inconnus ou liens/jonctions sont conservés/refusés. Le plan est
lié aux empreintes de l'inventaire et revérifié avant suppression ; un contenu
modifié impose un nouvel inventaire. Le reçu d'un verrou orphelin est conservé
dans l'audit de nettoyage avant son retrait. Le bilan est écrit sous
`backups/operations_history/migration-cleanup-*.json`. Aucun processus n'est
arrêté ; aucune donnée de production ni aucun modèle actif n'est supprimé.

Incident du 31/10/2026 à 16:24 Paris : `FileExistsError` causé par le reçu du
worker terminé 15176, démarré à 15:14 Paris. Son suivi avait atteint
24 200 162 353 octets compressés avant interruption. Sur demande explicite,
les deux tentatives échouées et les trois historiques de migration restants
ont été supprimés, le propriétaire a été revérifié mort et le verrou libéré.
Le gros dossier de la première tentative était déjà absent de l'inventaire.
Audit : `backups/operations_history/migration-cleanup-20261031T153714Z-07db44a6.json`.
Aucun nouveau dump n'a été lancé par ce nettoyage.

## Qualification effectuée

### Incident du 31 octobre 2026 à 18:58 Paris : cache Finnhub CON

Le worker `9ae59d555d684ac98dfb2160a2673e05` a échoué pendant le package
`etats-et-archives`, après environ 2 h 10, sur un nom réservé Windows :
`artifacts/finnhub_cache/CON.json`. L'extension `.json` ne rend pas le nom
de périphérique `CON` portable. Le journal du worker conserve le motif
`Nom de fichier Windows non sûr` ; le dernier avancement publié à 18:58:53
ne désignait pas nécessairement le fichier fautif, le suivi étant cadencé.

Le contrôle complet de 1 060 309 chemins n'a trouvé qu'un nom incompatible.
Le contenu de ce cache (539 octets) a été conservé, avec nom corrigé
`artifacts/finnhub_cache/symbol=CON.json`. Reçu et empreinte SHA-256 :
`artifacts/operations/migration_windows_cache_20261031/repair.json`.
Le producteur Finnhub utilise désormais un préfixe distinct pour les
symboles réservés Windows, sans changer le nommage des autres titres.

L'inventaire et l'export valident désormais les noms avant les accès aux
bases et les dumps, avec le chemin exact dans le message de refus. Les
protections de restauration contre les noms réservés, traversées de chemins
et liens restent actives.

La tentative `backups/migrations/alpha-trade-20261031T154810Z` reste en
échec, sans manifeste final. Ses fragments sont conservés ; elle ne doit
pas être utilisée pour restaurer. L'export actuel ne reprend pas un
package partiel : une nouvelle tentative exige un nouveau répertoire et
recommence les exports. Aucun service, batch ou watcher du PC source n'a
été arrêté, aucun fragment n'a été supprimé et aucun nouvel export réel
n'a été démarré par ce correctif.

Tests automatisés avec bases simulées et secrets fictifs : export/vérification,
restauration des trois bases, absence de mélange de modèles, conservation des
claims, retour arrière SQL/fichiers/environnement, récupération de préimage,
mot de passe incorrect, fragments manquants/altérés, archives non finalisées,
outils altérés, traversées de chemins, cible active, changements de plan,
protection du serveur source, chiffrement des variables, lancement par stdin,
et interface Streamlit.

**Aucun dump, export de secrets réels, import MySQL de production ou arrêt de
service n'a été exécuté pendant le développement.** Un essai sur un serveur
MySQL cible distinct reste nécessaire pour qualifier le volume et les droits
de cette installation ; les tests simulés ne prouvent pas son RTO réel.

Sources : `service/migration/`, `ihm/services/migration_runner.py`,
`ihm/components/migration_panel.py`, tests `test_migration_complete.py` et
`test_migration_ui_worker.py`.

## Restauration autonome des fichiers uniquement — 5 novembre 2026

Dans **T5.6 → Vérifier / restaurer**, renseigner le dossier contenant
`manifest.json`, le projet cible et le mot de passe des packages. Cliquer
**Prévisualiser les fichiers uniquement**, vérifier les dossiers annoncés,
cocher la confirmation puis **Restaurer uniquement les fichiers et modèles**.
Les identifiants MySQL ne sont pas nécessaires pour ce parcours.

Ce mode restaure le code, les modèles, les configurations et les archives des
packages de fichiers. Il ne construit aucun adaptateur MySQL, n'ouvre aucun
package SQL et n'effectue aucune lecture, purge, import, validation ou remise à
zéro des verrous SQL. Il n'exige pas de restauration préalable des bases.
Les variables système/utilisateur, les fichiers `.env*` à la racine du projet
et le `.venv` existant sont conservés ; aucun nouvel environnement Python ni
service n'est lancé. Vérifier la compatibilité du code restauré avec les bases
conservées avant la reprise manuelle.

Le manifeste authentifié, les empreintes des fichiers et les contrats des
modèles sont contrôlés. Les fichiers sont préparés dans un dossier voisin de
la cible ; les anciennes racines remplacées sont déplacées dans
`.alpha-migration-previous-*`, dont le chemin figure au rapport. Un échec
d'installation déclenche un retour arrière des fichiers uniquement. Les
dossiers étrangers au périmètre annoncé ne sont pas remplacés. Les tâches
actives du projet cible doivent se terminer ; aucun processus source n'est
arrêté. La progression et les logs utilisent le suivi T5.6 habituel.

Les actions worker sont `plan_files_only` et `restore_files_only`, distinctes
de `restore_files` : cette dernière reste la **reprise après validation SQL**
d'une restauration complète interrompue et utilise son checkpoint existant.
Le nouveau mode ne demande aucun checkpoint SQL. Aucun lancement réel de
restauration n'est effectué par l'ajout de ces boutons.

## Symboles portant un nom réservé Windows — 6 novembre 2026

Un symbole valide tel que `CON` ne doit pas devenir directement un nom de
dossier. Le contrôle de portabilité reste strict : ne pas l'ignorer ni exclure
ces fichiers de la sauvegarde. `common.symbol_artifact_paths.symbol_directory`
conserve les noms ordinaires et préfixe les noms réservés par `symbol=`
(`CON` → `symbol=CON`, idem pour `NUL`, `PRN`, `AUX`, `COM1`…). Le symbole
contenu dans les données reste inchangé. Les séparateurs et entrées ambiguës
sont refusés, sans remplacement silencieux pouvant fusionner deux symboles.

La campagne `artifacts/research/us_predictable_symbols/20261103-v1/symbols/CON`
a été déplacée dans `symbols/symbol=CON` : **4 fichiers, 228 919 octets**, mêmes
SHA-256. Le producteur, la reprise et les lecteurs de classement ont été
raccordés. Un aller-retour chiffré des quatre vrais fichiers a été vérifié
sans base de données, ainsi que **93 tests**. Aucun fichier n'est écarté de
la sauvegarde. Les preuves et les sources antérieures à la correction sont
conservées dans `artifacts/operations/migration_portability_repair/20261106-v1`.

Les résultats et protocoles de recherche figés ne sont pas réécrits pour
changer leurs empreintes de code : la modification porte sur les chemins de
stockage. Une nouvelle exécution d'une campagne avec sources figées doit
utiliser un nouveau protocole ; les sources originales restent disponibles
dans le dossier de preuve. Aucun entraînement ni recalcul de résultats
n'a été exécuté pour réparer la sauvegarde.
