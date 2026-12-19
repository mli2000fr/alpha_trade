J'ai réalisé un audit en lecture seule de la base `alpha_trade` et des fichiers du projet. **Aucune modification ni suppression n'a été effectuée.**

Je propose un bouton **« 🗑️ Réinitialiser les comptes Alpaca PAPER »** dans la page Batch, dans le bloc `us_pipeline`.

L'objectif est de pouvoir remplacer les trois comptes Alpaca et recommencer une nouvelle campagne de trading papier avec un historique vierge, tout en conservant les modèles et les données de marché.

## 1. État actuel des trois comptes

Voici les données actuellement enregistrées dans notre base.

| Données | default | test1 | test2 | Total |
|---|---:|---:|---:|---:|
| Ordres broker | 1 984 | 163 | 155 | 2 302 |
| Demandes d'ordres | 3 869 | 172 | 161 | 4 202 |
| Exécutions enregistrées | 101 | 155 | 150 | 406 |
| Lots de positions | 46 | 73 | 70 | 189 |
| Positions ouvertes | 2 | 2 | 3 | 7 |
| Campagnes Winner | 47 | 44 | 44 | 135 |
| Décisions de risque | 133 | 98 | 86 | 317 |
| Objectifs de portefeuille | 64 | 47 | 47 | 158 |
| Snapshots des positions | 193 823 | 153 763 | 149 882 | 497 468 |

Ces compteurs évoluent encore car les watchers fonctionnent.

**Attention :** les sept positions ouvertes sont actuellement associées à sept ordres de vente STOP enregistrés. Le nettoyage devra tenir compte de cette situation.

## 2. Tables à nettoyer

### A. Ordres, transactions et positions

Toutes les données PAPER des trois comptes dans les tables suivantes seraient supprimées.

| Table | Contenu |
|---|---|
| `execution_broker_orders` | Ordres transmis au broker |
| `execution_broker_fills` | Exécutions d'achat et de vente |
| `execution_order_requests` | Demandes d'ordres |
| `execution_positions` | Positions détenues |
| `execution_position_lots` | Historique des lots achetés et vendus |
| `execution_events` | Événements liés aux exécutions |
| `execution_runs` | Historique des exécutions |
| `execution_targets_snapshot` | Objectifs enregistrés au moment de l'exécution |
| `execution_reconciliation_results` | Rapprochements avec Alpaca |
| `execution_kill_switch_runs` | Historique des arrêts d'urgence |

J'ai notamment identifié **155 exécutions récupérées par le watcher** qui ne sont pas directement associées à un lancement classique. Elles seront également prises en compte.

### B. Capital, portefeuille et gestion du risque

| Table | Contenu |
|---|---|
| `broker_account_snapshots` | Historique du capital et du pouvoir d'achat |
| `broker_positions_snapshots` | Historique des positions |
| `broker_statements` | Relevés des opérations |
| `account_risk_snapshots` | Capital de référence, pertes et drawdown |
| `portfolio_cash_ledger` | Mouvements de trésorerie |
| `portfolio_targets` | Portefeuilles cibles |
| `risk_decisions` | Acceptations et refus du risque |

Cette partie est indispensable pour éviter que le capital, les pertes ou le drawdown des anciens comptes influencent les nouveaux.

### C. Winner et watchers

| Table | Contenu |
|---|---|
| `execution_winner_campaigns` | Entrées, SL, TP, trailing, dates de sortie H10 |
| `execution_winner_account_guards` | État des protections par compte |
| `watcher_heartbeats` | État des services de surveillance |
| `execution_locks` | Verrous d'exécution et des watchers |

Les anciens SL, compteurs de détention, sorties programmées et protections seront ainsi réinitialisés.

### D. Opérations sur titres

| Table | Traitement |
|---|---|
| `corporate_actions_applications` | Supprimer les applications aux anciens portefeuilles |
| `corporate_actions_audit_runs` | Nettoyer les traitements d'application propres aux comptes |

Les événements de marché eux-mêmes seront conservés, notamment les dividendes et les splits historiques.

### E. Historique des traitements

Ces tables sont partagées avec d'autres fonctionnalités. Le nettoyage sera ciblé.

| Table | Traitement |
|---|---|
| `run_summaries` | Retirer les anciens traitements de risque, exécution et surveillance concernés |
| `run_business_summaries` | Même principe |
| `pit_collection_runs` | Archiver les anciens lancements de `us_pipeline` et `us_watcher_services` concernés |
| `audit_chain_events` | Conserver la chaîne d'audit signée |

J'ai également détecté quatre anciens `us_pipeline` toujours marqués `RUNNING`, datant des 13 et 19 novembre ainsi que des 8 et 11 décembre. Le nettoyage devra traiter ces états obsolètes après vérification de l'absence de processus actif.

## 3. Fichiers et répertoires à nettoyer

| Répertoire sous `F:\projets` | Traitement |
|---|---|
| `artifacts/q051_paper/` | Archiver les anciennes sélections, validations GPT, décisions et exécutions |
| `artifacts/q051_paper/pilot-v1/` | Réinitialiser le portefeuille pilote T3/P1-A/P1-B, s'il existe |
| `artifacts/protection_states/` | Retirer les anciennes protections des comptes |
| `artifacts/daily_reconciliation/` | Retirer les anciens rapprochements |
| `artifacts/risk_decision_audit/` | Archiver les décisions liées aux comptes concernés |
| `artifacts/operations/us_pipeline/` | Archiver les anciens plans et ordres de sortie programmés |
| `artifacts/operations/us_watcher_services/` | Archiver les anciens états de surveillance |
| `artifacts/options_directional/` | Nettoyer les validations et exécutions liées aux anciens comptes |
| `artifacts/ihm_pipeline_runs/` | Nettoyage ciblé des traitements concernés et mise à jour de l'index |

Je prévois également de vider les caches de la page Comptes Alpaca, notamment les courbes de performance.

**Le portefeuille pilote mérite une attention particulière.** Si tu passes ensuite à P1-A ou P1-B, il devra recommencer avec son capital virtuel initial de 100 000 $, sans positions ni historique de risque hérité.

## 4. Données à conserver absolument

| Données | Conservation |
|---|:---:|
| Bougies journalières et intraday | ✅ |
| News et sentiments | ✅ |
| Consensus et données financières | ✅ |
| CALL/PUT et Open Interest | ✅ |
| Données macroéconomiques | ✅ |
| Modèles Oracle, per-symbol, anti-SL et espérance | ✅ |
| Prédictions historiques ML | ✅ |
| Backtests et expériences | ✅ |
| Univers de titres | ✅ |
| Configuration des stratégies | ✅ |
| Historique des analyses GPT | ✅ |
| Bases FR et CN | ✅ |
| Comptes LIVE éventuels | ✅ |
| Sauvegardes existantes | ✅ |

Pour GPT, je recommande particulièrement de conserver les tables suivantes pour tes futurs backtests de fiabilité.

- `llm_directional_runs`
- `llm_directional_assessments`
- `llm_directional_evaluations`

Les anciennes validations ne pourront toutefois plus déclencher d'ordres sur les nouveaux comptes.

## 5. Proposition d'interface

Dans le bloc `us_pipeline` de la page Batch :

```text
[Lancer maintenant]  [Autres actions]  [🗑 Réinitialiser les comptes PAPER]
```

En cliquant sur le bouton, une fenêtre de confirmation apparaîtra.

```text
⚠️ Réinitialisation des comptes Alpaca PAPER

Comptes concernés
☑ default
☑ test1
☑ test2

Ordres enregistrés                 2 302
Exécutions                           406
Positions ouvertes                     7
Campagnes Winner                     135
Snapshots des positions          497 468

☑ Créer une sauvegarde avant nettoyage
☑ Réinitialiser le portefeuille pilote

Code de confirmation
[ ••••                         ]

☐ Je confirme la réinitialisation des données locales
  des trois comptes PAPER.

[Annuler]          [Réinitialiser définitivement]
```

Les compteurs seront calculés dynamiquement à l'ouverture de la fenêtre.

### Configuration proposée

Dans [config.yaml](F:/projets/config.yaml), sous `us_pipeline` :

```yaml
us_pipeline:
  paper_account_reset:
    enabled: true
    confirmation_code: "1234"
    account_ids:
      - default
      - test1
      - test2
    backup_before_reset: true
    reset_virtual_pilot: true
```

Le code `1234` sera modifiable. Il sert à prévenir une suppression accidentelle et reste un code faible, à personnaliser de préférence.

## 6. Déroulement sécurisé du nettoyage

Je propose le fonctionnement suivant.

1. Vérifier que les trois comptes configurés sont exclusivement en PAPER.
2. Bloquer temporairement les nouveaux lancements du pipeline et le redémarrage automatique des watchers.
3. Vérifier qu'aucune exécution d'ordre n'est en cours.
4. Arrêter proprement les watchers concernés.
5. Contrôler les positions et ordres encore actifs chez Alpaca et bloquer par défaut leur présence. La case « Ignorer les positions et ordres ouverts chez Alpaca » permet de passer ce contrôle si les anciens comptes seront supprimés manuellement. Aucun ordre ni position n'est annulé ou liquidé automatiquement.
6. Créer une sauvegarde ciblée des données à supprimer.
7. Nettoyer les tables dans une transaction SQL et mettre les fichiers en quarantaine.
8. Vérifier que les compteurs opérationnels sont revenus à zéro.
9. Afficher un rapport détaillé du nettoyage.

En cas d'échec, la restauration des données supprimées sera prévue.

## 7. Remplacement des comptes Alpaca

Je recommande de conserver les trois identifiants locaux existants.

| Identifiant local | Nouveau compte Alpaca |
|---|---|
| `default` | Nouveau compte principal |
| `test1` | Nouveau compte test 1 |
| `test2` | Nouveau compte test 2 |

Il suffira de remplacer les clés API correspondantes dans les variables d'environnement, puis de recharger les services.

Je propose également une vérification des identifiants uniques retournés par Alpaca afin d'éviter que les anciennes données soient automatiquement réimportées après le nettoyage.

**Le bouton ne supprimera aucun compte directement chez Alpaca et ne transmettra aucun ordre d'achat ou de vente.** Il réinitialisera les données locales d'Alpha Trade.

---

**Ma recommandation** est de procéder à ce nettoyage avec sauvegarde préalable, réinitialisation du portefeuille pilote et conservation intégrale des données de recherche et des analyses GPT.

J'attends ton **GO** avant toute implémentation.
