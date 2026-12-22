# Reprise des collectes US et du suivi prospectif P5 le 22 décembre 2026

## État après intervention

| Traitement | Intervention et vérification |
|---|---|
| P5 prospectif | Cohorte v2 de 60 séances du 23 décembre au 22 mars. Trois comptes virtuels de 4 000 USD, P1-A, P2-P4 et P2-P4-MIXED. Première tâche Windows terminée avec code 0, en attente de la sélection du 23 décembre. Tâche prolongée jusqu'au 30 mars à minuit. |
| EODHD Consensus et IPO | Réponses HTTP 401 vérifiées. Abonnement arrêté selon l'utilisateur. Configuration désactivée et tâches Windows désactivées. Les observations historiques sont conservées. |
| Capitalisations | Correction de la date de disponibilité après passage de minuit UTC. Recalcul local réel sur 13 105 titres, couverture 6 839 (52,19 %), dont 1 785/1 790 titres tradables (99,72 %). 5 420 observations dérivées supplémentaires. Le seuil existant de 50 % est atteint. |
| Calendrier Finnhub | Espacement commun des requêtes entre collecteurs, y compris les retries. Après ouverture du circuit, attente bornée et nouvelle tentative sur le même titre. En cas de nouvel échec, conservation du signet et des succès déjà enregistrés. Test réel sur cinq titres réussi, une ligne de calendrier enregistrée. |
| Options Alpaca retardées | Passage principal déplacé à 20 h 45 New York (02 h 45 Paris en hiver) avec une pause de 0,35 seconde entre pages. Le passage indicatif de 16 h 50 New York reste prévu. Les journaux montraient de nombreux HTTP 429 sur le même hôte pendant le chevauchement précédent. |
| MarketCap et SecurityMaster | Déclencheur horaire manquant à :00 ajouté en conservant respectivement :30 et :50. Correction du défaut de minute implicite dans l'installateur générique. SecurityMaster principal 01 h 00 et reprise 05 h 50 Paris. MarketCap principal 21 h 00 et reprise 23 h 30 Paris lundi/jeudi. |

## Vérification et limites

- [Rapport du recalcul de capitalisations](../../artifacts/research/market_cap_repair/20261222-v1/report.json). Calcul local réalisé à partir des données SEC et Finnhub déjà collectées. Le prochain passage planifié exécutera la collecte complète avec le correctif. Les lignes historiques des collectes en échec sont conservées. Les heures de réception des futures observations sont prises après chaque réponse du fournisseur. Les nouveaux snapshots de capitalisation Finnhub interrogent le fournisseur au moment de la collecte.
- [Contrôle réel du calendrier Finnhub](../../artifacts/research/collection_repair/20261222-v1/earnings_smoke.json). Cinq requêtes qualifiées, signet de test séparé. La prochaine exécution complète de l'étape 5 utilisera le même code. Le rythme global de 1,1 seconde entre requêtes Finnhub dans le cache partagé limite le chevauchement avec les capitalisations.
- [Protocole et bilan P5 v2](../backtesting/us_p5_forward.md). Les sources scellées des sélections du 18 et du 21 décembre ont pu être lues en contrôle. Le 23 décembre est la première séance de la cohorte v2.
- Les snapshots indicatifs absents du 18 décembre ne sont pas reconstruits. Le prochain lot doit terminer avant le seuil de disponibilité du détecteur LONG. La planification décalée des options retardées doit être confirmée sur le prochain passage nocturne.
- Le pipeline PAPER conserve sa planification et ses paramètres de décision. Les travaux P5 portent sur les portefeuilles de simulation.
