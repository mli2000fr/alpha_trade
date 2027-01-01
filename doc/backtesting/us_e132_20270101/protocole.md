# E132 — Protocole fixé avant le rejeu

Objectif du 1er janvier 2027, isoler les effets du classement Oracle, du modèle LONG par titre, des pondérations et de la taille de liste. Aucune optimisation, aucun réentraînement et aucune activation. La référence est f84316, le nouveau lot est 5a75ad.

| Essai | Oracle | LONG par titre | Espérance et P2 | Places Oracle |
|---|---|---|---|---:|
| Référence active | Actif | Actif | Actif | 179 |
| A | Actif | Nouveau | Actif | 179 |
| B | Nouveau | Actif | Actif | 179 |
| Témoin technique T | Nouveau | Nouveau | Actif | 179 |
| C | Nouveau | Nouveau | Nouveau | 179 |
| E131 natif | Nouveau | Nouveau | Nouveau | 163 |

T permet de comparer B à T en changeant seulement le modèle individuel, puis T à C en changeant les pondérations. Le rapprochement C et E131 isole la taille de la liste. Cette décomposition dépend de l’ordre des changements et du chemin des portefeuilles. Dans E53, les dépendances historiques restent celles d’E131.

**D, consensus strict.** À chaque clôture et pour chaque liste de signaux, conserver uniquement les titres retenus par la référence active et E131 natif pour la même date et la même liste. Conserver l’ordre et les indicateurs de la référence. Aucun remplacement en cas de désaccord. Recalculer les tailles sur les titres communs avec les règles habituelles. Les deux avis portent sur les sélections avant allocation. Les sorties suivent les règles de chaque portefeuille.

Reprendre les [règles E131](../us_e131_20270101/methode.md) avec les mêmes 1 626 titres, les 251 séances de 2026 et 240 dates de signaux jusqu’au 15 décembre. Chaque simulation commence sans position. Les pondérations et les indicateurs de trajectoire sont recalculés pour les assemblages de modèles. Pour D, la sélection commune intervient après les indicateurs propres à chaque lot.

Critères principaux, rendement et repli maximal de B29 P2-P4 mixte et médiane des écarts appariés des 32 comptes à 5 000 USD. Contrôles en cours journaliers seuls et à 15 000 USD. Mesurer aussi la stabilité de B29 par blocs appariés de vingt séances. Une stratégie prometteuse demanderait une validation prospective sur d’autres séances. Les simulations sur 2026 ont déjà servi à la recherche et l’univers est connu a posteriori.
