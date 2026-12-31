# Suivi quotidien E74 dans Portefeuilles virtuels

Le suivi est activé dans `config.yaml` par `us_pipeline.virtual_portfolios.e74_enabled`. Le capital commun configuré est de **100 000 USD par compte**, sans transfert de fonds. À l’activation, la dernière sélection disponible du 24 décembre est antérieure au passage à E49. Les quatre lignes indiquent donc que la première sélection E49 est attendue.

| Portefeuille | Sélection | Montant appliqué aux propositions |
|---|---|---|
| E74 · C5 témoin | C5 | Montant habituel |
| E74 · C5 + E71-D | C5 | Réduction selon le recul du compte, avec exception possible en cas de rebond du signal LONG |
| E74 · B5 témoin | B5 | Montant habituel |
| E74 · B5 + E68-C | B5 | Réduction selon le recul du compte et reprise sur confirmation |

## Comment les lire

Comparer chaque variante à son témoin sur la période commune. Les deux utilisent les propositions d’un même pilote et la protection mixte. Les montants, les liquidités et les positions qui en résultent peuvent ensuite diverger. La page affiche les courbes, les opérations et les valorisations une fois le suivi commencé.

Chaque pilote combine le rang Oracle et le rang LONG des candidats éligibles. C5 récompense une progression du rang Oracle sur cinq séances. B5 tient aussi compte de sa dégradation. Les pentes sont disponibles au plus tôt au cinquième signal quotidien consécutif, sous réserve d’assez de valeurs valides. Une séance manquante n’est pas transformée en signal.

Les variantes ajustent les nouveaux achats selon le recul du compte sur dix séances. Les seuils de 2 %, 5 % et 8 % correspondent à des montants de 75 %, 50 % et 25 %. Après une amélioration, la reprise peut être accélérée par une hausse simultanée du compte et de SPY pendant la fenêtre de cinq séances. E71-D peut restaurer la taille habituelle si le score LONG du même modèle remonte pendant une baisse marquée du titre, avec sous-performance face à SPY à cinq et vingt séances. La protection mixte reste appliquée.

## Publication

Après la sélection LONG scellée de l’étape 10 de `us_pipeline`, la source virtuelle P2-P4, les modèles E49 et les dates sont vérifiés avant publication. Le premier signal initialise les quatre comptes en liquidités. Les achats éventuels sont simulés à partir de la séance suivante. Le suivi ne modifie ni la sélection utilisée pour les ordres ni les comptes Alpaca.

Une seule publication datée dans `artifacts/q051_paper/e74-virtual-v1` contient les deux pilotes et les quatre comptes. Une relance à sélection identique relit la même publication. En cas d’attente prolongée, vérifier le journal de l’étape 10, la publication P2-P4 et la disponibilité des cours. Les calculs se font après clôture et avant la prochaine ouverture.

## Historique dans Backtest

Choisir **E74 · C5 et B5 · 100 000 $** dans la fenêtre de comparaison. Le graphique utilise les [archives E72](../us_e72_progression_20261228/README.md) communes aux quatre profils, du 5 janvier au 16 octobre 2026, avec 0,08 % de frais par côté. La référence à 4 000 $ reste dans sa propre vue. Ces résultats ne sont pas crédités aux nouveaux comptes.

La vérification `python -m scripts.research.us_e74_virtual_check` réutilise les scores archivés et les cours historiques pour contrôler les listes, les propositions et les valorisations sur 198 séances. Les soldes finaux reproduits sont de 130 763,94 $ pour C5 témoin, 130 448,55 $ pour C5 + E71-D, 138 077,57 $ pour B5 témoin et 140 418,95 $ pour B5 + E68-C. La première publication quotidienne avec les données du prochain batch reste à observer.

[Résultats du test E75](README.md)
