# Batch US — Pipeline quotidien configurable 1 à 14

## Portefeuille virtuel P2 brut + P4 mixte

Dans `config.yaml`, `us_pipeline.virtual_portfolios.p2_p4_mixed_enabled: true`
active un journal indépendant à l’étape 10. Le témoin `p2_p4_enabled` reste
distinct. Sans clé mixte, le suivi reprend par défaut le choix du témoin.
Ce commutateur virtuel n’agit ni sur la sélection ni sur les ordres.
Dans Backtest → P2 brut + P4, décocher « Protection mixte » pour rejouer le témoin.

À la clôture, le rendement du compte sur 10 séances doit être négatif, en retard
d’au moins 5 points sur SPY (cours seuls), avec au moins 6 stops, gaps inclus,
sur les 10 dernières sorties définitives. Sans historique suffisant, pas de réduction.
Pendant la protection, les nouveaux achats conservent 75 % du montant après P4.
À l’activation seulement, vendre à l’ouverture suivante la moitié entière des
titres de chaque ligne sous son prix d’entrée. À la désactivation, tenter une fois
de racheter les titres vendus sur les lignes encore ouvertes, dans la limite du
cash et du poids maximal. Minimum 50 $ par ajustement, frais par côté, priorité
aux sorties H11 et stops à l’ouverture. Les ajustements ne changent ni le stop
initial ni l’échéance, et ne comptent pas comme des sorties définitives.

## Protection des ordres P2 brut + P4 PAPER

`us_pipeline.p2_p4.mixed_protection_enabled: true` dans `config.yaml` active
la même règle par défaut pour les **nouvelles sélections P2-P4 PAPER uniquement**.
Le paramètre est figé à l’étape 10. L’étape 11 utilise les clôtures Alpaca du
compte et ses campagnes P2-P4 clôturées, jamais le portefeuille virtuel.
`risk.json` et `execution.json` distinguent les ajustements prévus des achats.
L’étape 12 arme les campagnes existantes même sans nouvelle cible.

Redémarrer le watcher Winner après mise à jour. Il conserve les stops la nuit
et tente les ajustements dans les cinq premières minutes de la séance suivante,
pas au fixing garanti. Il vérifie les quantités et les protections chez le broker.
Le rachat est un ordre limite IOC sur cotation fraîche, plafonné par les ventes
confirmées, le cash et le risque disponible. Un refus, une ouverture manquée ou
un stop peuvent donc empêcher l’ajustement. Consulter les opérations Winner
`MIXED_RELEASE`, `MIXED_TRIM` et `MIXED_RESTORE` pour les exécutions effectives.
Avec `false`, pas de nouvel ajustement ni de rachat forcé ; les ordres déjà
transmis restent suivis, avec leurs stops et échéances. Aucun effet sur le LIVE.

## 11 décembre 2026 — certificat Finnhub et reprise à l'étape5

Le run`20261211_071547_6ac200b2` a réussi1–4, puis échoué en5 avec
`SSLCertVerificationError: unable to get local issuer certificate`. La session
Requests propre au collecteur Finnhub ne chargeait pas les racines Windows.
Le client Finnhub par défaut et la session explicite de
`sync_earnings_calendar` utilisent maintenant `common.verified_http.verified_session` :
racines Certifi + racines déjà approuvées par Windows, vérification du serveur
et du nom maintenue. Aucun certificat issu du serveur ajouté, aucun `verify=False`.

42tests ciblés passent, dont session vérifiée du collecteur, fermeture des
sessions possédées/conservation des sessions fournies, reprise bookmark et
refus des sources/étapes ambiguës. Une lecture Finnhub réelle est confirmée
avant lancement. La reprise opérationnelle ponctuelle est
`scripts.operations.resume_us_pipeline_20261211`, via le launcher habituel et
son option`-RecoverySessionDate 2026-12-10`. Elle vérifie les reçus1–4 réussis,
la couverture exacte des cours J, l'échec5 et l'absence de risque/exécution
déjà tentés ; elle conserve les options et l'identité de sélection non encore
utilisée. Le nouveau workflow`20261211_085906_7e8730a7` exécute5,6,7,9,10,11,12,
puis11/12sur les comptes PAPER secondaires. Validation humaine GPT et watchers
natifs conservés, sans modification YAML. Journal de lancement :
`artifacts/operations/resume_us_pipeline_20261211/launch.json`.

## 11 décembre 2026 — reprise réseau de l'import SIP

Deux tentatives de la séance du 10 décembre ont échoué en étape1 après une
coupure de connexion/DNS vers Alpaca. L'import parcourait les titres suivants
pendant l'ouverture du coupe-circuit :294 puis307 titres étaient refusés sans
nouvel appel. La couverture de la tentative restait sous90 %.

`dataIntegrityEngine/import_alpaca_session.py` attend maintenant le cooldown
complet du coupe-circuit, puis reprend **le même titre**, avec trois cycles de
lecture maximum, en conservant les retries HTTP internes habituels. Le circuit
n'est pas réinitialisé ni contourné. En cas d'épuisement, le batch s'arrête avec
`network_recovery_exhausted` ; les titres suivants restent `pending`, sans être
déclarés en échec. Les attentes sont journalisées dans `network_recoveries`.

La reprise ne rejoue que des GET historiques et ne valide/écrit les deux tables
qu'une fois le téléchargement complet et les cours qualifiés. Date J, provenance
SIP, absence de remplissage, égalité entre les deux tables, benchmark et proxies
restent contrôlés. Les refus d'accès ou de quota restent bloquants, sans nouveau
fournisseur de secours. Aucun seuil de couverture ou de risque modifié.

Validation :125 tests ciblés passent (`test_alpaca_session_import`,
`test_us_pipeline_recovery`, `test_us_pipeline_batch`), notamment reprise du même
titre, compteurs de commits sans doublon, panne persistante et titres en attente,
refus401/403/429 et rejet des cours J invalides même après reprise réseau.

<!-- doc-status:start -->
> Statut documentaire au 2026-10-10 — Guide courant : lire aussi les contrats transverses actualisés. Les inventaires générés localisent le code ; ils ne prouvent ni état en base ni réussite opérationnelle. [Référence actuelle](../ETAT_ACTUEL_IMPLEMENTATION.md).
<!-- doc-status:end -->

## Périmètre

**20 novembre 2026 — GPT/DeepSeek : probabilité et validation manuelle.**
Pour les nouveaux cycles B/Q051 avec filtre GPT activé, chaque titre retenu
après per-symbol est analysé avec les données locales qualifiées et une
recherche Web obligatoire, notamment pour les informations manquantes
(consensus, annonces, guidance et risques). Le LLM estime la probabilité de
sortir au-dessus du prix d'entrée réel à open(H+1), sans toucher le SL Winner
pendant H séances. Ce pourcentage est une estimation non calibrée.

Dans la page Pipeline, étape **10 → TOP Oracle — avis GPT / DeepSeek**, les
candidats sont triés par probabilité décroissante, avec cases initialement
décochées et bouton **Valider la sélection**. Le batch et le lancement Pipeline
utilisant sa configuration commune attendent cette validation avant l'étape11,
puis continuent jusqu'à la fin. Seule la liste validée est transmise au risque
et partagée entre comptes PAPER ; le bouton ne passe aucun ordre lui-même.
L'heure d'expiration est affichée. À expiration, le run s'arrête sans nouvel
achat ; il faut lancer un **nouveau batch/pipeline et une nouvelle étape10**,
pas reprendre 11/12 avec l'ancienne analyse. Aucun rafraîchissement payant ni
approbation automatique. Le tableau reste accessible après minuit grâce au
choix de la sélection datée exacte.

Protocole v10 distinct des analyses historiques, validation immuable liée au
bilan de risque, mêmes protections Winner. **835 tests passent** au contrôle
final ciblé, dont attente/reprise, expiration, choix après minuit et partage
entre comptes. Tests sans appel fournisseur payant, notification réelle
ou ordre broker. Reçu : `artifacts/operations/llm_probability_20261120/tests-final.xml`.
[Événement, données, prompts, validation et stockage](../ml/llm_probabilite_hausse_sans_sl_20261120.md).

**19 novembre 2026 — la page Pipeline utilise le batch par défaut.** La case
« Utiliser la configuration du batch us_pipeline », cochée par défaut, propose
le lanceur batch existant, avec les mêmes étapes, collectes, notifications,
contrôles de calendrier, préparation du watcher et comptes PAPER secondaires.
La construction des options fraîches est partagée via
`service.forward_pit.us_pipeline.fresh_pipeline_options`. La reprise conserve
les options déjà scellées ; elle ne reconstruit pas un ancien plan.
Les paramètres manuels restent disponibles en décochant la case.
[Utilisation de la page et distinction des deux modes](../guide_utilisateur/03_pipeline.md).

**Bascule GPT du batch :** `config.yaml → us_pipeline.gpt_filter_enabled` est
le premier paramètre de la section. Il est initialisé à `false` pour préserver
le comportement courant. `true` active le filtre après le classement LONG pour
les nouveaux cycles B/Q051, avant le risque, avec le même horizon que le modèle.
La page Pipeline construit ses défauts avec ce même paramètre ; ses anciens états
de case sont resynchronisés lorsque le paramètre change. Les valeurs non booléennes
sont rejetées. L'activation exige le parcours B/Q051 sur default PAPER et les
étapes 10/11/12 ; les autres comptes utilisent ensuite la sélection partagée.

Sans option CLI, le lanceur et le runner héritent du paramètre. Les choix manuels
peuvent exceptionnellement surcharger sa valeur pour un nouveau lancement :
`-Q051LlmFilter` / `--us-pipeline-llm-filter` pour `true`, ou
`-NoQ051LlmFilter` / `--no-us-pipeline-llm-filter` pour `false`.
Ces choix sont interdits hors us_pipeline, sans lancement manuel explicite ou
lors d'un rattrapage. Le runner ajoute `_manual_q051_llm_filter` à la seule
configuration du run, sans écrire les YAML. L'absence d'option (`None`) est
distincte d'un `false` explicite. Les tâches planifiées n'ont besoin d'aucune
réinstallation : elles relisent la configuration à leur prochain lancement.
Le rattrapage continue à utiliser ses options et sa sélection scellées initiales.
Validation de la bascule du batch : **733 tests passent** ; reçu
`artifacts/operations/us_pipeline_gpt_config_20261119/tests-final.xml`.
Les tests vérifient les deux valeurs, la synchronisation d'une session IHM
existante, les surcharges manuelles true/false, la conservation des reprises,
le partage entre comptes et l'absence d'appel LLM à l'ouverture de la page.
Seule la commande de prédiction porte `--llm-filter` ; 11/12 relisent la
sélection scellée et revalident les réponses archivées avant risque/exécution.
Le LLM a sa propre trace liée au run Q051 et à la liste préfiltrée. Il reste
LONG uniquement et n'a pas autorité sur le profil de risque ou les protections.

Validation du raccordement manuel : **717 tests passent**, dont les contrôles
de lancement, de sélection, de sources datées, de réponses LLM, de profils et
de partage entre comptes. Le parseur PowerShell valide le lanceur modifié.
Reçu : `artifacts/operations/q051_manual_llm_20261119/tests-final.xml`.
Les appels des tests utilisent des doubles de test ; aucun appel fournisseur
payant ni ordre broker n'a été lancé pour cette validation. La vérification
TLS hors réseau a été exécutée sans le journal de clés TLS du processus de
test, dont le tube Windows n'était pas accessible ; la vérification des
certificats HTTPS reste activée.

Le déploiement courant utilise `us_pipeline.b_anti_sl_reference.enabled: true`
avec `apply_anti_sl: false` (B témoin), modèle
`model-factory-20261118172104-2f6a31`. TOP10 % Oracle → TOP10 LONG par titre,
SL5/open11, sans vol20/régime/B4 ni filtre options. GPT suit désormais la bascule
`us_pipeline.gpt_filter_enabled` et le contrat v10 décrit ci-dessus. Les entrées et sorties
temporelles utilisent DAY. Les paramètres Q051 vol20/régime décrits ci-dessous
sont conservés pour l'historique ; ce profil est actuellement désactivé.
[Correctif des ordres et protections](q051_watcher_day_reparation_20261119.md).

**14 novembre 2026 : parcours Q051 vol20 + régime activé en PAPER.**
`config.yaml → us_pipeline.q051_vol20_regime.enabled: true` sélectionne le
parcours dédié des étapes 10/11/12, prioritaire sur options/GPT et indépendant
des presets de capital. TOP10 % Oracle H10 → TOP5 LONG per-symbol,
SL5/open11 sans confirmation, volatilité 20 % et régime SPY, sans B4/DD15.
Le seuil de couverture reste 93 %, sur les membres du modèle déclarés
négociables par Alpaca ; le classement conserve l'univers complet.
[Paramètres, comptes, watcher, traçabilité et validation](q051_vol20_regime_paper.md).

**28 octobre 2026 : enchaînement sur les comptes PAPER secondaires.**
`config.yaml → us_pipeline.run_other_paper_accounts: true` est activé par défaut.
Le workflow configuré s'exécute d'abord sur `us_pipeline.account_id`, puis, après
succès complet, les seules étapes **11 → 12** s'exécutent séquentiellement pour
chaque autre compte PAPER déclaré. La sélection Oracle/options exacte est
réutilisée ; les données et l'étape 10 ne sont pas recalculées. Chaque compte
garde son capital broker, son risque, ses cibles, ses claims et son watcher.
Le watcher est vérifié avant chaque 12, avec réutilisation d'un service sain.
Les comptes LIVE sont exclus. Le premier échec ou suivi perdu arrête la chaîne
sans relancer un compte déjà traité. Le bilan additionne les étapes du compte
principal et des secondaires, et précise le compte fautif.

`false` limite le batch au compte configuré. La répétition ne s'applique que si
11 **et** 12 sont sélectionnées et `execution_mode: paper` ; aucune étape omise
n'est insérée. La liste des comptes et le plan sont figés au départ, y compris
le vendredi. Pour les anciens parcours LLM hors B/Q051, limités à `default`,
mettre cette option à `false` : le batch refuse un enchaînement non qualifié.
Le parcours B/Q051 partage au contraire le choix humain exact entre les comptes
PAPER secondaires, sans nouvel appel LLM. Les lancements déjà en cours ne sont
pas modifiés rétroactivement.
[Contrat et stockage multi-comptes](options_filter_multi_account.md).

**28 octobre 2026 : [capital broker obligatoire à l'étape 11](risque_capital_broker_20261028.md).**
En PAPER/LIVE, le risque relit le compte sélectionné, ses positions et ses
ordres ouverts. Aucun repli sur les 100 000 $ par défaut. Le mode du calcul
risque est transmis explicitement par le Pipeline ; le capital saisi est réservé
à la recherche shadow/dry-run. Aucun assouplissement des contrôles SIP.

Le **26 octobre 2026**, ajout du filtre options expérimental après Oracle,
activé par défaut dans la page et le batch :
`options_directional_filter.enabled: true`, défaut de code TOP20.
Le fichier utilisateur a été ajusté pendant le raccordement à TOP50 / seuil 0.70 ;
ces valeurs configurées sont conservées.
Volume/OI en rangs 50/50, au maximum moitié supérieure des titres couverts en
LONG uniquement, sans SHORT automatique ; sources absentes/périmées exclues,
pas de remplacement N+1. GPT reste désactivé. Identifiant exact partagé 10/11/12,
archives locales séparées et vérification des cibles avant PAPER.
[Règles, raccordement, limites et archives](options_directional_filter.md).

Le **26 octobre 2026**, le filtrage GPT/DeepSeek est désactivé sur demande :
`config.yaml → llm_directional_filter.enabled: false`. La case Pipeline est
décochée et indisponible tant que cette bascule est désactivée, y compris dans
une ancienne session où elle était cochée. Le batch `us_pipeline` efface les
options LLM résiduelles avant de construire les commandes 10/11/12 : prédiction
Oracle, risque et exécution suivent le parcours sans LLM. Les archives d'analyses,
paramètres de modèle, étapes planifiées et protections des positions existantes
ne sont pas supprimés ni modifiés. Cette bascule ne stoppe pas rétroactivement
un processus déjà lancé.

Le **24 octobre 2026**, l'agrégation des features de l'étape 8 quotidienne est
bornée à `sentiment_news_ingestion.pipeline_feature_recalc_days` (52) dates calendaires
inclusives. La date de séance du workflow est conservée après minuit, sauf
fin sentiment explicitement choisie. Lecture du buffer de 45 jours inchangée,
écriture des seules lignes récentes manquantes ou modifiées (reprise par
symbole et secteur, trous inclus) ; pas de bootstrap décennal implicite.
L'import J−21/J est réduit par les checkpoints réussis, avec recouvrement
technique de frontière et dédoublonnage des articles. Il utilise séparément
`pipeline_lookback_days: 21`. Les 52 jours sont recalculés même si l'import
n'a rattrapé que 7 jours ; un contexte plus ancien reste lu pour les moyennes.
Les backfills historiques explicitement demandés restent disponibles.
[Bornes, checkpoints et limites](sentiment_pipeline_reprise_20261017.md).

Le **21 octobre 2026**, correction de la finalisation `SKIPPED` compatible avec
la base (motif dans `details_json`), isolation des anciennes barres SIP invalides
sans relâcher J, et conservation du ratio de couverture dans le résumé parent.
Le faux RUNNING de 09h29 est réconcilié ; le run nocturne reste en échec de
couverture **1 648/1 790 (92,1 %), seuil 95 % inchangé**. Audit des 142 absents,
sans retrait automatique d'univers ni nouvelle exécution d'ordres :
[correctifs, reçus et décision restante](us_pipeline_correctifs_20261021.md).

Le 19 octobre 2026, le collecteur autonome `eodhd_news_ingestion_sync` est
désactivé sur demande utilisateur : l'étape 8 suffit au besoin retenu. Les listes
`steps` / `steps_friday` et l'univers de `us_pipeline` déterminent la cadence de
l'étape 8 ; vérifier ces listes dans `config.yaml` (actuellement 1–12 hors étape 8
du lundi au jeudi, et 1–12 le vendredi).
Pas de remplacement implicite de l'ancienne collecte élargie/week-end.
[Désactivation et historique](eodhd_news_ingestion_sync.md).

Depuis le 19 octobre 2026, `llm_directional_filter.analysis_mode` choisit
`web_search` ou `local_data_only` (valeur actuellement configurée).
Le consensus local reçu avant l’analyse est joint dans les deux modes ; en local,
aucune recherche Web ni appel OpenAI lorsque le fournisseur est DeepSeek. Deux
prompts distincts évaluent une tendance LONG/SHORT/ABSTAIN, pas un TP avant SL.
Les preuves non qualifiées ne sont pas promues automatiquement et peuvent
conduire à une abstention. En DeepSeek Web, la recherche utilise maintenant ses API
Search/Fetch puis l'analyse DeepSeek, sans OpenAI ; seule `DEEPSEEK_API_KEY` est
nécessaire. Les nouveaux runs utilisent désormais le protocole **v7**, avec
calendrier, SEC et résumé prix/volume/fondamentaux filtrés selon leur fraîcheur ;
un paquet expiré ou un cours J non qualifié bloque les appels concernés. Les anciennes archives
restent revalidables. Le fournisseur et le mode courants ne sont pas modifiés.
[Configuration, limites et archives](../ml/llm_modes_consensus.md).
[Règles de fraîcheur et aperçu réel](../ml/llm_preuves_fraiches_20261019.md).

Depuis le 18 octobre, **10. ML Predict** contient aussi un tableau des dix premiers
titres par score Oracle avec l'avis et la confiance GPT/DeepSeek archivés. Il
respecte la séance, le modèle, l'univers, le preset et le compte sélectionnés ;
aucun appel LLM supplémentaire. Une confiance LLM n'est pas une probabilité
calibrée et une sélection n'est pas un ordre exécuté. Voir le
[contrat du tableau](../ml/oracle_llm_directional_filter.md).

L'étape **11. Risk Management** contient également un tableau lié à l'analyse
LLM et au run risque **exacts** (ou au run métier du dernier lancement sans LLM) :
décisions, cibles, quantités, prix de sizing, protections et motifs. Avec LLM,
seuls les titres publiés comme retenus à l’étape 10 sont affichés, dans l’ordre
Oracle, même s’ils sont ensuite refusés par le risque. Les colonnes **Retenu par
le filtre** et **Motif de non-sélection LLM** sont retirées du tableau 11 uniquement.
Le tableau 10 reste inchangé ; sans LLM, la vue ordinaire du risque demeure.
La vue distingue exclusion avant sizing, rejet du risque et cible publiée.
Aucun recalcul de risque, appel broker ou ordre depuis cet affichage.
Les tableaux 10/11 proposent la colonne **Graphique**, avec un bouton **📈 Voir**
par symbole. La popin permet **1 an / 6 mois / 1 mois**, depuis les seules barres
locales et jusqu'à la date de l'analyse, sans téléchargement ni écriture SQL.
La popin propose aussi le bloc **Consensus analystes EODHD — valeurs et
explications** : snapshots/périodes, valeurs documentées, qualifications et
historique local, borné à la fin de J New York. Ce n’est pas une nouvelle
analyse LLM ni un signal transmis au risque.

Depuis le 18 octobre 2026, le bloc **B2** secteurs/fondamentaux utilise Finnhub
par défaut et ne propose plus Yahoo. B2 est auxiliaire, pas l'étape quotidienne
2 (Data Sanitizer) : les listes numériques de `us_pipeline` ne le lancent pas.
L'étape 13 conserve Alpaca/EODHD mais passe explicitement `--cross-check none` ;
le CLI refuse désormais Yahoo. [Retrait et couverture SEC/Finnhub](retrait_yahoo_capitalisations_pipeline_20261018.md).

Depuis le 17 octobre 2026, les étapes 10 (si filtre LLM activé), 11 et 12 PAPER
envoient également leurs détails sur Telegram : sélection LLM et abstentions,
cibles risque, puis ordres/exécutions observées. Voir le
[contrat des notifications](pipeline_telegram_10_11_12.md), notamment la distinction
entre ordre en attente et exécution réellement remplie.

Le correctif du 17 octobre qualifie les **quotes historiques SIP**, selon
`market_data.quotes_historical_feed: sip`, sans repli IEX. Depuis le **20 octobre**,
le bouton standard de l'étape 4 utilise aussi ce mode par défaut : dernière
séance clôturée +20 min, fenêtre de sept jours et fichier configuré dans
`market_data.pipeline_quotes`. Le mode temps réel reste explicitement optionnel.
Voir [le correctif des défauts IHM, configuration et test réel](pipeline_quotes_historiques_defaut_20261020.md).
Les anciennes lignes sont requalifiées par flux et provenance à la reprise ;
l’étape 6 republie depuis le snapshot Screener d’origine. Voir le
[correctif quotes SIP et ses contrôles](correctif_quotes_sip_20261017.md).

La [politique SIP du projet](migration_iex_vers_sip.md) s’applique aussi aux
collecteurs de barres Alpaca, aux références actions utilisées par les options
et aux nouvelles entrées. Le compte principal refuse actuellement le SIP temps
réel (HTTP 403) : **l’étape 12 ne peut donc pas ouvrir de nouvelles positions**,
même après approbation risque. Les sorties et protections déjà présentes restent
sur leur chemin distinct ; aucun fallback IEX n’est autorisé. Le SIP historique
retardé reste accessible, mais ne remplace pas une quote temps réel d’exécution.

`us_pipeline`, déclaré dans `batch.yaml`, enchaîne les étapes sélectionnées dans
`config.yaml`, dans le même moteur de workflow que la page Pipeline :
`us_pipeline.steps` pour les séances US du lundi au jeudi, et
`us_pipeline.steps_friday` pour celles du vendredi. T1 (entraînement) reste
exclu. Les étapes 13 et 14 sont autorisées uniquement si elles sont sélectionnées.
Exemple pour activer les étapes jusqu'à l'exécution PAPER (les listes réellement
utilisées restent celles du fichier `config.yaml`, cet exemple ne les modifie pas) :

```yaml
us_pipeline:
  steps: [1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14]
  steps_friday: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
  execution_mode: paper
  account_id: default
```

Les deux listes sont indépendantes : le vendredi ne complète pas la liste des
autres jours, il utilise exclusivement `steps_friday`. La liste choisie doit
être non vide et contenir des entiers uniques entre 1 et 14 ;
l'exécution suit toujours l'ordre numérique, même si la liste est désordonnée.
Une étape omise n'est pas ajoutée automatiquement : ses prérequis doivent
être disponibles. Une liste choisie absente/invalide bloque avant le workflow,
sans fallback silencieux vers une autre liste.

Le choix se fait **une seule fois d'après la date de séance US**, pas le jour
Paris d'une étape ultérieure. Un run du vendredi qui continue le samedi garde
donc `steps_friday`. Les jours fériés US restent ignorés, même un vendredi.
La configuration est relue au lancement suivant, mais une édition pendant un
workflow ne change pas son plan. Le plan/résumé et le log indiquent la clé utilisée
dans `steps_configuration_source` (`config.yaml:us_pipeline.steps` ou
`config.yaml:us_pipeline.steps_friday`). L'horaire Windows reste inchangé.

**Sécurité :** le mode LIVE est refusé pour ce batch. `execution_mode` accepte
uniquement `simulate` ou `paper` ; la configuration actuelle choisit `paper`.
Si ce champ est absent, le fallback de compatibilité est `simulate`.
`account_id` désigne le compte Alpaca transmis au risque et à l'exécution
(fallback `default`). Pour les étapes 11 ou 12 en PAPER, ainsi que 13/14 quel
que soit le mode (même `simulate`), le registre local est
relu et le compte doit être configuré en `paper` ; compte inconnu, credentials
manquantes ou compte réel bloquent avant le workflow. Aucun appel au courtier
n'est nécessaire pour cette vérification. Aucun ordre n'est lancé si 12 est omis.
La sélection des étapes ne constitue pas un changement de mode d'exécution.

### Étapes 13/14 — opérations sur titres, 10 octobre 2026

- **13 — Corporate Actions Sync** : collecte pour les titres détenus/pending du
  compte configuré, via le connecteur existant ; alimente `corporate_actions_events`.
- **14 — Corporate Actions Apply** : applique les événements qualifiés aux
  positions/cash du compte, avec `--as-of` égal à la séance US figée ; alimente
  `corporate_actions_applications` et `portfolio_cash_ledger`.

Le workflow conserve les sélections explicites : `12,13,14` est exécuté dans
cet ordre, chaque étape une seule fois. Si 12 échoue, ni 13 ni 14 ne démarre ;
si 13 échoue, 14 ne démarre pas. Les compteurs et journaux incluent 13/14.
Si 14 est sélectionnée seule, 13/12 ne sont pas ajoutées implicitement : les
preuves et snapshots requis doivent déjà exister, et les précontrôles métier
de l'application restent actifs. Les workflows IHM non personnalisés conservent
leur défaut 1–12 et leurs options séparées pour les opérations sur titres.

Les étapes 13/14 n'envoient pas de nouveaux ordres d'achat/vente, mais 14 peut
**écrire dans le ledger**. Le mode `simulate` de l'étape 12 ne transforme pas
14 en dry-run : le CLI corporate actions n'a pas ce drapeau. Un compte PAPER
est donc obligatoire même sans étape 12. Pour examiner le plan sans collecte,
sans écriture métier ni ordre, utiliser le `--dry-run` du **batch**.

Validation du 10/10/2026 : **305 tests réussis**, couvrant notamment sélections
lundi–jeudi/vendredi, ordre et unicité de 13/14, arrêt sur échec de la sync,
compteurs 14 étapes, compte LIVE refusé (même en simulation), date/compte des
commandes, affichage du workflow et maintien du planning. Les tests de workflow
n'exécutent que des commandes locales factices ; aucun batch fournisseur ni
ordre broker n'a été lancé pour qualifier ce changement.

### Raccordement Oracle → LLM → PAPER — 16 octobre 2026

Le batch lit désormais `config.yaml → llm_directional_filter` lorsque sa liste
contient 10, 11 ou 12. L'état d'une session IHM n'est jamais repris :

- `enabled: true` active le filtre dans le batch, pas seulement sa case IHM ;
- `default_oracle_batch_id` fixe explicitement le modèle pour la prédiction et
  le filtre, sans auto-détection d'un autre batch ;
- `provider` choisit GPT (`openai`) ou DeepSeek ; `oracle_top_n` fixe le nombre
  de scores Oracle analysés et `max_selected` leur plafond de sélection ;
- l'univers reste le fichier commun `batch.yaml → us_pipeline.symbols_file`,
  utilisé aussi par la prédiction. `default_symbol_source` est le défaut du
  sélecteur IHM et ne remplace pas l'univers du batch planifié ;
- un identifiant LLM neuf est créé avant le plan et partagé entre 10/11/12,
  avec la même séance US. Aucun ancien run n'est repris implicitement ;
- 10 prédit puis analyse, 11 contrôle le risque et dimensionne les cibles,
  **12 seulement** envoie les ordres PAPER autorisés. Zéro à trois candidats
  dans la configuration du 16 octobre, pas trois achats garantis : classement
  des avis éligibles par confiance décroissante, puis rang Oracle ;
- le profil `protections` activé/désactivé est transmis aux trois étapes ;
  le watcher automatique avant 12 et les contrôles métier restent obligatoires.

Avec le filtre actif, inclure 11/12 sans 10 bloque avant le workflow : une nouvelle
sélection doit être produite dans ce même passage. Le compte doit être `default`
et le mode `paper` (y compris pour un passage LLM limité à 10). Les refus LIVE,
Kelly, recherche historique/shadow, hors séance et rééquilibrage automatique
restent actifs. La fenêtre Web est comprise entre la clôture J et l'ouverture
de la prochaine séance ; dépasser cette fenêtre interdit la publication.

Un passage sans 10/11/12 n'active pas le service LLM. Avec `enabled: false`,
le parcours non-LLM historique est conservé. Activer ce raccordement ne change
ni les listes `steps` / `steps_friday`, ni les horaires, ni la tâche Windows.
Au dernier contrôle du 16 octobre, la configuration utilisateur inclut désormais
10/11/12 dans les deux listes, avec `paper` et `default` : ces étapes utiliseront
donc le filtre activé au prochain passage. Le correctif de code n'a pas édité
ces listes ; les vérifier avant un lancement réel.
Les appels Web/LLM seront facturés uniquement lors d'un véritable passage 10,
pas lors de la génération locale d'un plan à blanc.

Validation locale : 326 tests ciblés réussis (orchestration, nouveau raccordement,
watcher, filtre, SHORT, protections et date de séance). Les workflows et services sont simulés ; aucun appel payant, ordre,
écriture SQL métier, entraînement ou collecte n'a été lancé.

La case **Protections spécifiques GPT** (SL 7 %, sortie à l'ouverture
de la 21e séance, trailing **15 % dans la configuration actuelle** ; défaut
Python 20 %) ne modifie pas les exécutions ordinaires de ce
batch lorsque le filtre GPT n'est pas activé. Son défaut vient de
`config.yaml → llm_directional_filter.protections` ; elle est figée avec chaque
analyse GPT et exige un watcher actif pour la sortie programmée. Voir
[le contrat détaillé](../ml/oracle_llm_directional_filter.md#61-protections-spécifiques-gpt--9-octobre-2026).

### Watcher automatique avant l'étape 12 — 9 octobre 2026

Si la liste de la séance (`steps` ou `steps_friday`) contient **12** et que le
mode est **paper**, le batch prépare le watcher **juste avant** cette étape,
après le succès des étapes précédentes. Cela s'applique avec ou sans filtre GPT.
Sans étape 12, en simulation, en dry-run ou après un échec précédent, aucun
watcher n'est démarré automatiquement. Les lancements IHM manuels sont inchangés.

Un service existant est réutilisé si son heartbeat SQL est `RUNNING` et récent
(moins de 900 secondes), et si son processus local confirme le mode continu,
PAPER, le compte configuré et une surveillance non limitée à un ancien run.
Un scan `once`, un service LIVE ou un périmètre incompatible bloque l'étape 12.
Sinon, un service continu est démarré, sans fenêtre Windows, avec les paramètres
de protections ordinaires du workflow (les profils GPT figés restent prioritaires
pour leurs positions). Le batch attend jusqu'à 120 secondes son heartbeat.
Crash, identité non vérifiable ou absence de heartbeat : **échec du batch,
aucune étape 12 lancée**, avec les compteurs des étapes précédentes conservés.
Un watcher déjà démarré mais encore sans heartbeat est également détecté :
le batch attend sa disponibilité sans lancer un doublon. S'il reste non sain,
il bloque plutôt que de forcer un redémarrage.

Le service automatique est indépendant du processus court du batch : il reste
actif après sa fin, même après un échec ultérieur. Il n'est pas arrêté
automatiquement, car il peut protéger des positions déjà détenues. Il ne lance
pas un nouveau service à chaque nuit si le précédent est sain. Le PC doit rester
allumé ; ce démarrage local ne remplace pas une installation NSSM/Windows et ne
garantit pas une reprise après redémarrage de la machine.

Le journal du workflow indique la préparation avant 12 et son résultat. Les
services automatiquement démarrés ont leurs `startup.json`, `stdout.log` et
`stderr.log` dans `artifacts/operations/us_pipeline/<run_id>/watcher-<id>/`.
Le heartbeat reste visible dans la supervision SQL des watchers. Ce service
indépendant n'est pas un service « local IHM » possédé par Streamlit : son arrêt
ne se fait pas par le bouton d'arrêt IHM ; pour un arrêt manuel, vérifier dans
Windows le PID/compte/commande du `startup.json` (le lanceur Python peut avoir
un processus enfant), puis arrêter ce seul service, jamais tous les Python.

Aucune modification de tâche planifiée ni migration SQL n'est nécessaire.

Lors de la synchronisation initiale du watcher, l'adoption des anciens achats
et ventes Alpaca indique désormais explicitement `market_code="US_EQ"` à la
création de son run canonique. Cela supprime l'avertissement de fallback legacy,
sans masquer les warnings ni changer les ordres, les protections ou les clés
d'idempotence. Le service déjà en cours doit être redémarré pour charger ce
correctif ; aucun redémarrage n'est déclenché automatiquement.

| Étape | Traitement |
|---|---|
| 1 | Import des barres et rattrapage, selon le fournisseur configuré dans l'application |
| 2 | Nettoyage quotidien des données |
| 3 | Stock Screener |
| 4 | Synchronisation des quotes |
| 5 | Calendrier des résultats |
| 6 | Publication de l'univers tradable |
| 7 | Alpha Scanner |
| 8 | Pipeline news/sentiment : import, pertinence, scoring standard/contextuel et agrégation des features |
| 9 | Agrégation des signaux |
| 10 | Prédiction ML, optionnelle |
| 11 | Risk Management, optionnel |
| 12 | Exécution, optionnelle ; mode `simulate` ou `paper` de config.yaml |
| 13 | Synchronisation des opérations sur titres du compte PAPER, optionnelle |
| 14 | Application des opérations qualifiées aux positions/cash PAPER à la date de séance, optionnelle |

Un échec interrompt l'enchaînement : les étapes suivantes ne sont pas lancées et les écritures des étapes réussies ne sont pas annulées. Le rattrapage manuel reprend à la première étape non validée quand le plan archivé et les reçus permettent une reprise sans rejouer une mutation incertaine.

## Horaire et séance

- Heure principale configurée : **23:05 Europe/Paris**, du lundi au vendredi (horaire inchangé par le correctif SIP du 19 octobre).
- Le service vérifie le calendrier US strict, sans supposer qu'un lundi–vendredi est forcément négociable. Un jour férié US est ignoré.
- La séance doit être clôturée. L'horaire configuré est postérieur à la clôture régulière US, y compris pendant les semaines de décalage entre les changements d'heure européens et américains.
- La date de séance New York est figée au début du traitement, même si le workflow passe minuit à Paris.
- L'étape 1 reçoit cette date avec `--target-date`, quel que soit le fournisseur
  choisi dans `market_data.bars_provider`. Alpaca SIP attend clôture +20 minutes ;
  EODHD attend clôture + `config.yaml → eodhd.bulk_publish_offset_hours`.
  Avec EODHD et 2 h : un démarrage à 23:05 Paris attend généralement minuit avant l'import,
  ou 23 h pendant le décalage d'heure automnal Europe/US. L'attente est journalisée
  chaque minute ; le PC doit rester allumé. L'heure Windows n'est pas modifiée.
- Le rabattement automatique vers un ancien snapshot est désactivé pour ce batch quotidien. C'est la seule adaptation volontaire par rapport à cette option de la page interactive.
- Aucun second passage n'est ajouté. Les modalités Windows existantes (session utilisateur, démarrage différé, limite de durée) restent celles de l'installeur commun.

Un lancement manuel avant la clôture ou un jour non négociable est également ignoré par ce service. `-Force` contourne l'horaire du launcher, pas la validation de séance.

## Valeurs par défaut partagées avec l'IHM

La fonction `pipeline_page_default_options(trade_date=...)` de `ihm/services/pipeline_runner.py` construit les options à partir des valeurs par défaut communes, du preset **capital_2001_5000** et des défauts sentiment partagés avec la page Pipeline. Le générateur de commandes est le même que celui de l'IHM.

Cela désigne une page fraîche, et non les modifications temporaires conservées dans une session Streamlit : cocher un autre univers dans sa session ne reconfigure pas implicitement le batch Windows. Les paramètres de screener/sélection du preset sont repris. Les exceptions d'exploitation et d'univers autorisées sont décrites ci-dessous ; les réglages interactifs restent inchangés.

### Univers commun et collectes intégrées — évolution du 7 octobre 2026

`us_pipeline.symbols_file` désigne **config/univers_batch/univers_filtred_tradable.txt**. Le batch le transmet aux étapes capables de recevoir ce choix :

| Étape | Application du fichier |
|---|---|
| 1 — Barres Alpaca SIP / EODHD | `--symbol-source` sur le fichier commun ; SPY ajouté pour les features benchmark ; `--target-date J`, attente propre au fournisseur et contrôle bloquant des cours J |
| 3 — Screener | `--custom-universe-file`, prioritaire sur l'univers du screener dans config.yaml |
| 4 — Quotes | `--symbol-source universe-file:config/univers_batch/univers_filtred_tradable.txt` ; fenêtre J−7/J, lot 200 |
| 5 — Earnings | Même source ; Finnhub, J−7/J+30, lot 50, reprise activée |
| 8 — News/sentiment | Import brut, pertinence, scoring standard/contextuel et features ticker sur ce fichier |
| 10 — Prédiction | Même fichier commun via `--symbol-source` si cette étape est sélectionnée |

Le nettoyage (2) conserve son périmètre natif. La publication (6), la sélection (7)
et l'agrégation (9) conservent leurs périmètres dérivés/natifs. Les features secteur
du traitement sentiment conservent leur agrégation historique par fournisseur :
ce changement ne purge ni ne restreint rétroactivement l'historique déjà importé.

### Correctif cours J — 9 octobre 2026

Le run du 8 octobre à 22:45 avait J=2026-10-08 dans le plan, mais la commande
d'import sans date utilisait J−1 et a importé 12 319 lignes pour le 7 octobre
sur 13 245 symboles. Il n'avait pas été relancé au passage à minuit.

La date et le fichier sont maintenant explicitement transmis à l'import. SPY est
ajouté, sans basculement vers tout `stock_metadata`. Univers explicite vide →
échec. L'import standalone sans date choisit la dernière séance clôturée dont le
délai de publication est écoulé, et non un J−1 calendaire aveugle.

Après les commits, un contrôle lit `stock_bars_daily` pour la date J exacte :
barres non synthétiques (`is_filled=0`), OHLC positifs/cohérents et volume positif.
Le minimum est paramétrable dans `batch.yaml → us_pipeline.bars_collection.min_coverage_ratio`
(0.95), avec `benchmark_symbol: SPY` obligatoire. J−1, cours futurs, barres remplies
et prix invalides ne comptent pas. Ce seuil n'affirme pas une couverture de 100 %.
Le résumé conserve le nombre couvert, le ratio et les symboles absents.

Un contrôle échoué retourne un code non nul : aucune étape suivante du workflow
n'est lancée. Les lots déjà importés restent en base pour la reprise. Les cours de
J reçus par bulk sont rafraîchis par upsert, sans doublons, même s'ils existaient
(cela permet de remplacer une barre auparavant remplie). La contrainte de clé
existante est conservée ; aucune migration n'est nécessaire.

Le délai de 2 h est une précaution configurable, pas une garantie de disponibilité
EODHD. La couverture reste contrôlée après cette attente. Le calendrier US est
strict, sans fallback lundi-vendredi. **Depuis le 19 octobre, Alpaca SIP est
raccordé à ce contrat quotidien**, via `dataIntegrityEngine.import_alpaca_session`.
Le fournisseur EODHD conserve son chemin existant. Les imports manuels sans
contrôle J conservent leurs autres options.

### Raccordement Alpaca SIP — 19 octobre 2026

Le run du 19 octobre à 23:05 échouait avant la première étape : le générateur
de commandes refusait encore Alpaca quand le contrôle J était demandé, malgré
`market_data.bars_provider: alpaca`. Ce refus local est supprimé au profit d'un
import de séance qualifié, pas d'une désactivation du contrôle.

- Même J et même fichier que les autres étapes ; SPY ajouté hors dénominateur
  de l'univers s'il n'y figure pas déjà.
- SIP historique exclusivement, `adjustment=split`, sans remappage des tickers,
  sans IEX et sans repli EODHD. La requête est bornée à J et à maintenant moins
  vingt minutes ; attente de clôture +20 min si nécessaire, calendrier strict
  incluant jours fériés et séances courtes.
- Rafraîchissement des sept derniers jours calendaires ; si l'historique est
  plus ancien, reprise depuis sa dernière date jusqu'à J. Sans historique,
  profondeur initiale héritée de l'import Alpaca : onze ans.
- Upsert dans `stock_bars` (clé canonique J à 09:30 NY, `1D`) et
  `stock_bars_daily`, avec un commit par symbole pour les deux tables.
  Une reprise rafraîchit les mêmes clés sans ajouter de doublons.
- Contrôle après commits : J exact, OHLC cohérents, volume positif, non rempli,
  provenance `alpaca_sip` / `split` et valeurs identiques dans les deux tables.
  Les anciennes lignes IEX/EODHD ne peuvent pas valider le contrôle SIP.
- Un symbole dont le téléchargement, la validation ou le commit échoue, ou sans
  barre J reçue, ne compte pas dans la couverture, même si une ancienne ligne
  existe. Les absents sont listés ; 95 % restent suffisants si SPY est qualifié.
  Refus d'accès/quota SIP : arrêt et échec, même avec des lignes préexistantes.
  Erreur de lecture du contrôle : échec avec compteurs d'import conservés.

Le changement ne touche pas les autorisations SIP temps réel, les protections
des positions, le choix LLM ni les étapes de risque/exécution. Aucun pipeline
complet ni ordre n'est lancé pendant les tests.

Validation : **315 tests ciblés passent** (import de séance, chemin historique,
seuil exact de 95 %, SPY obligatoire, refus de droits, rollback, cohérence des
deux tables, choix fournisseur, EODHD, batch et protections SIP). Le contrôle
SQL a également été exécuté sur MySQL en lecture seule pour AAPL/SPY au
16 octobre : requête valide, couverture SIP qualifiée absente pour cet
échantillon. Ce n'est ni un import réel ni une preuve de couverture J de tout
l'univers ; celle-ci sera mesurée à l'exécution. Pas de migration de tables.

Rattrapage limité à l'import, avec la configuration Alpaca active :

```powershell
python -u -m dataIntegrityEngine.import_alpaca_session --write --target-date YYYY-MM-DD --symbol-source universe-file:config/univers_batch/univers_filtred_tradable.txt --wait-for-publication --require-target-coverage --min-target-coverage 0.95 --benchmark-symbol SPY --account default
```

Pour un rattrapage manuel **avec `bars_provider: eodhd`**, remplacer J ci-dessous
par la séance voulue (avec Alpaca, utiliser la commande SIP ci-dessus) :

```powershell
python -u -m dataIntegrityEngine.import_eodhd_bar --write --target-date YYYY-MM-DD --symbol-source universe-file:config/univers_batch/univers_filtred_tradable.txt --wait-for-publication --require-target-coverage --min-target-coverage 0.95 --benchmark-symbol SPY --commit-every-symbols 100 --no-stooq-cross-check
```

Le rattrapage historique existant récupère les dates manquantes depuis la dernière
barre du symbole jusqu'à J. Une reprise ne lance pas GPT sur une ancienne séance
dont la séance suivante a déjà ouvert. Aucun import réel ni changement de tâche
Windows n'a été effectué pendant la validation de ce correctif.

Validation du correctif : **220 tests ciblés passent** (commandes, import,
calendrier strict, publication, coverage gate, upserts et résumés IHM).
Avant le raccordement de `steps_friday`, une sélection plus large a donné
248 succès et trois échecs hors du contrat
cours J : le test de configuration attend seulement `steps/execution_mode/account_id`
alors que le fichier contient maintenant aussi `steps_friday` ; deux tests IHM
attendent une ancienne liste de champs sentiment et un compte `cash` au lieu
du `margin` renvoyé. Ces autres réglages/tests n'ont pas été modifiés par ce
correctif cours J. Le raccordement hebdomadaire du 9 octobre décrit en tête de
ce document implémente désormais `steps_friday` et met à jour son test de
configuration. Les tests sentiment/type de compte n'ont pas été modifiés.

Les fenêtres quotes/earnings sont calculées depuis la séance J figée, pas depuis une horloge qui pourrait passer minuit au milieu du workflow. Les blocs `quotes_collection` et `earnings_collection` dans batch.yaml portent leurs réglages ; le fichier commun est prioritaire. Des ancres YAML partagent les valeurs avec les anciennes sections autonomes.

Les sections `latest_quotes_sync` et `earnings_calendar_sync` restent visibles mais
sont **désactivées**, avec le statut `INTEGRATED_IN_US_PIPELINE`. Si les étapes 4
ou 5 sont retirées de la liste, ces collectes ne seront plus exécutées par le
pipeline ; leurs anciennes planifications ne sont pas réactivées automatiquement.
Ne pas réactiver les anciennes planifications en parallèle.

Les collecteurs CLI restent utilisables manuellement en cas de besoin :

```powershell
python -u -m dataIntegrityEngine.sync_latest_quotes --symbol-source universe-file:config/univers_batch/univers_filtred_tradable.txt --batch-size 200 --from-date YYYY-MM-DD --to-date YYYY-MM-DD
python -u -m dataIntegrityEngine.sync_earnings_calendar --symbol-source universe-file:config/univers_batch/univers_filtred_tradable.txt --batch-size 50 --sleep-seconds 1.1 --log-every 25 --from-date YYYY-MM-DD --to-date YYYY-MM-DD --resume
```

Depuis le 30/10/2026, les anciennes dates estimées sont archivées puis retirées
lorsqu'une annonce Finnhub réalisée et non ambiguë confirme leur remplacement.
`selector_earnings_blackout_days: 0` conserve le blocage le jour même de l'annonce.
La valeur `-1` désactive ce contrôle ; elle est désormais configurée dans les
sept presets de capital. Le champ IHM accepte cette valeur. Les anciens
snapshots restent figés ; republier l'univers avant de renouveler la sélection
et le risque.
Voir [le rapprochement des dates et ses limites](earnings_calendar_date_reconciliation.md).

Remplacer les dates avant lancement. Le launcher quotes respecte `enabled: false`, même avec `-Force` ; utiliser directement son collecteur pour une intervention manuelle. Le launcher historique earnings ignore la planification désactivée, mais conserve son lancement manuel explicite `-Force`, hors blocage juridique. Le batch Pipeline ne contourne aucun statut fournisseur bloqué.

Le sentiment utilise notamment le scoring standard + contextuel, les checkpoints de reprise et les valeurs partagées de taille de lots. Les poids de l'agrégateur restent ceux des défauts Pipeline ; activer la collecte/scoring ne signifie pas augmenter automatiquement le poids du sentiment dans la sélection.

Le plan exact (date, options, numéros sélectionnés et commandes) est archivé avant exécution :

`artifacts/operations/us_pipeline/<run_id>/plan.json`

Seules les commandes des étapes sélectionnées sont exécutées. La configuration
est relue à chaque lancement puis le plan est figé pour la durée du run.

## Installation et utilisation

Dans **Workflow & Orchestration → Batch → US**, chercher `us_pipeline`, puis **Installer / réinstaller**. La section est activée dans `batch.yaml`, mais sa présence dans le fichier ne crée pas automatiquement la tâche Windows.

Après le renommage, **réinstaller** pour remplacer l'ancienne tâche
`AlphaTrade-UsPipeline19` par `AlphaTrade-UsPipeline`. L'installeur ne retire
l'ancienne tâche que si elle appartient à ce workspace et n'est pas en cours.
Les anciens logs, artefacts et lignes SQL d'historique ne sont pas renommés :
ils conservent leur provenance. Aucun changement de tâche Windows n'est effectué
simplement en éditant les fichiers du projet.

Installation en ligne de commande, depuis la racine du projet :

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\windows\install_forward_pit_task.ps1 -BatchName us_pipeline
```

Vérification sans exécuter les étapes, sans écrire en base ni créer de workflow :

```powershell
python -u -m service.forward_pit.batch --batch us_pipeline --dry-run
```

Exécution immédiate réelle, après clôture d'une séance US :

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\windows\forward_pit_launcher.ps1 -BatchName us_pipeline -Force
```

Le batch nécessite les mêmes accès fournisseurs, tables et dépendances que les
traitements sélectionnés. Il exige `US_EQ` et la base `alpha_trade` ; une
connexion CN/FR est refusée. Aucune nouvelle table ni migration n'est nécessaire.

## Suivi, concurrence et notifications

Un [bouton de rattrapage manuel](us_pipeline_rattrapage_manuel.md) permet, le
week-end ou avant l'ouverture d'un jour de séance, de reprendre le plan
archivé de la dernière séance non finalisée. Le lancement normal reste inchangé.

Le workflow utilise le registre et le verrou partagés avec l'IHM : il ne contourne pas un pipeline déjà actif. Son identifiant est enregistré dans le détail du run du batch. Les journaux et l'avancement des étapes restent consultables via le registre Pipeline, et le résumé apparaît dans la page Batch.

Journal du launcher : `log/batch/us_pipeline.txt`. Le détail du run conserve également le chemin du journal du workflow et, en cas d'échec d'une étape, son identifiant et son code retour.

Les notifications email et Telegram passent par le launcher commun, avec statut et message d'erreur. **L'unité des compteurs de ce batch est l'étape**, pas le nombre de lignes SQL :

- demandés : nombre d'étapes de la liste choisie pour la séance (12 au maximum) ;
- reçus / persistés : nombre d'étapes terminées avec succès ;
- échecs : 1 si le workflow ne peut pas commencer ou s'interrompt ;
- alertes : avertissements du résumé du batch, pas une addition implicite des avertissements de chaque sous-traitement.

Les notifications propres aux sous-traitements et au workflow existant peuvent s'ajouter à celle du batch. Pour suspendre la planification, désactiver la section et/ou désinstaller sa tâche depuis la page Batch ; les historiques sont conservés.

## Vérification de l'évolution du 9 octobre 2026

156 tests ciblés réussis : pipeline US, handlers Forward PIT, configuration et
catalogue IHM. Couverture des sélections invalides, ordre numérique, plans 12
étapes sans lancement réel, compteurs partiels/12 étapes, relecture à chaque
lancement, interdiction LIVE et protections de migration Windows. Syntaxe
PowerShell de l'installeur vérifiée. Aucun pipeline ni ordre réel lancé pour ces
tests ; la migration de la tâche existante sera appliquée à sa réinstallation.

## Vérification de livraison

### Remédiation de ML Predict — 10 octobre 2026

Le second incident manuel (samedi pris comme jour de signal) est corrigé
également : le parcours Oracle/GPT transmet et fige la même séance US aux
étapes 10/11/12, contrôle la fenêtre prospective avant calcul et bloque
sur zéro score Oracle. Voir [le contrat de date détaillé](../ml/oracle_llm_directional_filter.md#date-unique-oracle--gpt--risque--exécution--correctif-du-10-octobre-2026).
La configuration et l'activation GPT du batch planifié restent inchangées.

Le workflow `20261009_224502_a240d7a1` s'est arrêté à l'étape 10 :
la commande n'avait pas de `--batch-id`, l'auto-détection a choisi
`model-factory-20260811223551-ef2cd0`, puis l'inférence a cherché
`artifacts/models/_global_ranking_features.json`, absent. L'univers PIT contenait
484 titres au 9 octobre : ce n'était donc pas un univers vide. Le zéro classement
a été suivi d'une insertion de run synthétique sans `market_code`, refusée par
le contrat multi-marchés (migration 0085).

Corrections :

- auto-détection quotidienne via `batch_diagnostics.live_batch_id`, historique
  via `backtest_batch_id` ; un dossier `model-factory-*` explicite est prioritaire ;
- recherche Global Ranking dans le sous-dossier du batch (dossier direct accepté,
  ancien format plat avec métadonnées conservé) ; chemin résolu dans les logs ;
- priorité au sélecteur LIVE plutôt qu'à un ancien choix BACKTEST pour le bouton
  quotidien ; pas de double suffixe batch dans le chemin ;
- parents synthétiques Global Ranking **et** Oracle avec marché `US_EQ` explicite,
  vérifié contre le batch parent ; rejet des parents CN/FR ou absents ;
- aucune création de run synthétique `completed` sans données source ;
- après zéro classement ou échec quotidien, arrêt avant synthèse : aucune
  réutilisation de résultats historiques pour faire passer l'étape 10 ;
- synthèse quotidienne limitée à la séance calculée et vérification des lignes
  effectivement synthétisées avant de poursuivre le workflow.

Le DDL de création `model_training_run.sql` est aligné sur la migration existante
(marché obligatoire sans défaut). **Aucune nouvelle migration à appliquer pour
cette réparation, aucune écriture SQL de maintenance exécutée.**

La configuration de modèle et l'activation GPT ne sont pas modifiées implicitement.
Au contrôle local du 10 octobre, les artefacts de `ef2cd0` sont absents ; le batch
Oracle configuré pour GPT `model-factory-20261003082853-e98332` dispose de ses
champions, mais remplacer un Global Ranking par cet Oracle ou activer GPT est
un choix fonctionnel distinct. Restaurer le batch configuré ou sélectionner
explicitement le batch voulu avant relance. Ne pas relancer automatiquement
11/12/13/14 pour tester cette correction.

Validation : **213 tests ciblés réussis** (synthèses, marché parent, résolution
de batch/dossier, garde quotidienne, CLI, commandes IHM, scope GPT historique
et batch US). Les connexions des tests sont factices ; aucun entraînement,
collecte, appel GPT ou ordre broker n'a été lancé pour cette réparation.

Le 7 octobre 2026, le mode `--dry-run` a construit les neuf commandes avec la date de séance US du jour et a terminé en `DRY_RUN`. Après harmonisation, une génération à blanc a confirmé le fichier commun sur 3/4/5/8. Aucun traitement réel ni écriture SQL n'a été déclenché pendant ces vérifications. Les tests couvrent l'ordre des étapes, l'exclusion ML/ordres, les défauts partagés, les jours fériés, le décalage Paris/New York, le refus d'une autre base, les compteurs d'échec, le verrou partagé, les fenêtres et l'univers commun, ainsi que la conservation des scopes interactifs par défaut.
