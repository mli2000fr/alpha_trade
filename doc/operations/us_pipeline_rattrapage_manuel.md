# Rattrapage manuel US sur la dernière séance clôturée

Évolution du 19 novembre 2026, page **Batchs planifiés**, fiche `us_pipeline`.

## Bouton et séance traitée

Le bouton **Rattraper le JJ/MM/AAAA** apparaît à côté de **Lancer maintenant**
le samedi, le dimanche ou avant l'ouverture d'un jour de séance US, si le batch
de la dernière séance clôturée n'est pas finalisé. Le calendrier NYSE détermine
la séance réelle, y compris lorsque le vendredi était férié. Les jours fériés
en semaine, la disponibilité du bouton ne change pas.

Le 19 novembre au matin, ce bouton vise explicitement le **18 novembre**.
Il ne désactive pas `SESSION_NOT_CLOSED` pour le 19 novembre. Le lancement
standard et la planification habituelle conservent leur contrat de date.
Les étapes, fenêtres de collecte, Oracle, filtres et risque partagent tous
la date de la séance rattrapée ; l'horloge réelle n'est jamais falsifiée.

## Qualification et reprise

La qualification lit `alpha_trade.pit_collection_runs` pour cette période,
sans téléchargement fournisseur ni appel au courtier. Un succès doit être
terminal avec une date de fin, des compteurs entièrement persistés, un nombre
d'étapes demandé positif et aucun échec. Une tentative `SKIPPED` visant
aujourd'hui ne cache pas le rattrapage de la veille ; un succès plus ancien
de la séance reste prioritaire sur une tentative ultérieure ignorée/échouée.
Un ancien état SQL `RUNNING` d'une autre période n'est pas assimilé au verrou
Windows actuel et n'est pas réécrit par ce contrôle.

La reprise compare le plan archivé au reçu SQL, puis vérifie la séquence et
les reçus terminaux des workflows et de leurs étapes. Elle reprend à la
première étape non validée pour chaque compte, dans l'ordre d'origine.
Par exemple, un échec à **10 — ML Predict** ne rejoue pas les étapes 1 à 9 :
le compte principal reprend 10, puis les étapes restantes du plan ; les
comptes PAPER secondaires continuent ensuite sans refaire la prédiction.

La séance, le modèle, le profil, le choix LLM et les comptes restent ceux du
plan archivé. Si la prédiction reste à faire, un nouveau run de sélection est
alloué sans écraser la tentative précédente ; une prédiction validée garde son
identifiant et ses artefacts scellés. Chaque rattrapage référence la tentative
précédente et les étapes déjà validées.

Un plan absent, des reçus manquants ou incohérents, une sélection expirée ou
inutilisable, ou un échec après lancement du risque, de l'exécution ou d'une
opération sur compte ne déclenche pas de reprise automatique. Aucun contrôle
de date, de validation humaine, de compte PAPER, de soumission ou de verrou
n'est déverrouillé par le rattrapage.

Un ancien refus explicite du calendrier NYSE avant la construction du plan
ne bloque pas la reprise d'une tentative suivante si aucun compteur d'étape,
reçu d'activité ou dossier d'archive ne signale un début d'exécution. Un autre
échec sans séance vérifiable reste bloquant.

## Concurrence et traçabilité

La date et l'éligibilité sont revérifiées au clic puis par le runner sous le
mutex du lanceur. Une séance déjà finalisée, une autre date ou un clic après
l'ouverture en semaine sont refusés avant tout workflow. Les
verrous Windows, le registre Pipeline et les verrous des comptes restent actifs.
Deux clics ne peuvent pas lancer deux parcours concurrents.

Le run figure dans l'historique IHM avec la mention `rattrapage AAAA-MM-JJ`.
Le plan, les compteurs SQL et les notifications du batch gardent la date
traitée, le contexte de reprise et les comptes préservés. Les watchers sont
vérifiés avant l'étape 12 comme dans le parcours standard. Si la phase finale
des sorties échéance était prévue, elle conserve ses règles normales, même en
cas d'échec amont. Une sortie déjà envoyée est rapprochée avec son intention
existante ; une annulation ou sortie encore incertaine n'est pas rejouée par
le rattrapage. Ce blocage concerne la campagne en question, pas les calculs
ni les autres campagnes. Si la fin du workflow n'est pas confirmée ou si le
verrou partagé est occupé, cette phase finale ne lance aucune sortie.

La commande du lanceur ajoute `-RecoverySessionDate AAAA-MM-JJ`, transmise au
runner via `--us-pipeline-recovery-date`. Cet argument est réservé à
`us_pipeline` ; la section persistante de `batch.yaml` n'est pas modifiée.

## Validation du 19 novembre

**262 tests ciblés réussis** : fenêtres et changement de date Paris/New York,
lundi et jours fermés, ouverture et décalage saisonnier, compteurs partiels,
tentatives ignorées, garde de concurrence, reçus, exclusion des comptes déjà
terminés, conservation du filtre exact, commande PowerShell et bouton IHM.
Les processus et transports des tests sont factices.

Le plan réel a été construit à blanc : séance **2026-11-18**, **15 étapes**
au total (11 pour `default`, puis 11/12 pour `test1` et `test2`), profil
`q051_b_anti_sl_witness_v1`, modèle `model-factory-20261118172104-2f6a31`,
mode PAPER. Aucun workflow, téléchargement ou ordre n'a été lancé lors de
cette vérification. Reçu :
`artifacts/operations/us_pipeline_launcher_repair/20261119-v1/recovery-button-preflight.json`.
Le rapport des tests est `recovery-button-tests.xml` dans ce même dossier.
