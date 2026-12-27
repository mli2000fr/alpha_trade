# E42 et E43 — Portefeuilles virtuels

**Activés le 27 décembre 2026 à 100 000 $ par compte.** Les deux premières écritures utilisent la sélection scellée du 24 décembre avant l’ouverture du 28 décembre. Les dix candidats LONG ont été évalués. Le pilote P2 brut + P4 n’a proposé aucun nouvel achat. Les deux comptes démarrent en liquidités, sans reprendre les positions des autres profils.

## Où les retrouver

- **Comptes Alpaca → Portefeuilles virtuels**. E42 et E43 figurent après E37. Tableau, courbes, positions et exports suivent la période commune. Les points à zéro se superposent au début. Le détail de chaque profil indique le score de risque, le nombre de variables disponibles, le pourcentage du montant conservé et les achats réellement proposés par le pilote.
- **Backtest → Voir les courbes et leur comparaison → Comparer B29, E42 et E43**. Le [rejeu historique](backtest.csv) conserve les 4 000 $ initiaux de cette fenêtre, en actions entières. La trajectoire reste commune jusqu’au 3 janvier 2023. À 0,08 % de frais par côté, les soldes au 1ᵉʳ octobre 2026 atteignent 15 160,96 $ pour B29, 16 515,72 $ pour E42 et 16 718,61 $ pour E43. Ils sont indépendants des journaux virtuels à 100 000 $.

## Décisions et capital

Après le scellement de la sélection LONG de l’étape 10 du batch US, les deux profils utilisent les mêmes propositions B29 et un score de prudence commun. Les modèles estiment le risque de perte et le potentiel de gain d’au moins 15 %. Le score soustrait deux fois la seconde estimation à la première. Les seuils sont calculés sur l’apprentissage du trimestre. Les montants ci-dessous précèdent la protection mixte propre au compte et l’arrondi en actions entières.

| Score de prudence | [E42 · Trois tailles](../us_e42_risque_20261227/README.md) | [E43 · Deux tailles](../us_e43_deux_tailles_20261227/README.md) |
|---|---:|---:|
| Sous le 75ᵉ centile | 100 % | 100 % |
| Du 75ᵉ au 90ᵉ centile exclu | 75 % | 100 % |
| Au moins le 90ᵉ centile | 50 % | 50 % |

Chaque compte possède ses propres liquidités, positions, dividendes, stops et protection mixte. Les simulations à l’ouverture suivante sont comptabilisées à la prochaine valorisation. Les liquidités libérées restent disponibles, sans titre de remplacement. Le suivi ne modifie ni les décisions PAPER ni les ordres chez Alpaca.

## Données et limites au démarrage

Le [calcul commun](../../../service/q051_paper/e42.py) reprend les 43 variables et les régressions d’E42. Le fichier d’apprentissage scellé regroupe 9 363 exemples historiques arrivés à échéance, dont 9 353 antérieurs au 1ᵉʳ octobre pour le quatrième trimestre 2026. Le calcul du trimestre utilise uniquement les résultats déjà enregistrés avant son début. Chaque sélection prospective est observée à J+11, même si le stop est touché auparavant. Les résultats intègrent les indicateurs collectifs lors d’une publication ultérieure et deviennent admissibles à l’apprentissage au trimestre suivant.

Le 24 décembre, les dix titres disposent de 16 à 22 variables sur 43. Le journal des rangs Oracle à cinq et vingt séances et celui des paniers LONG récents démarrent avec cette publication. La source de cours a changé en octobre, ce qui empêche encore de constituer les 61 séances homogènes requises pour certaines trajectoires. La génération LONG précédente n’est utilisée que si une version antérieure admissible existe dans le lot actif. Les valeurs absentes sont signalées au modèle et remplacées par les médianes de l’apprentissage. Cette couverture partielle limite la comparaison immédiate au rejeu.

## Exploitation

Les options `us_pipeline.virtual_portfolios.e42_enabled` et `e43_enabled` sont indépendantes. Les deux nécessitent la source P2 brut + P4. Pour 100 000 $, les journaux se trouvent sous `artifacts/q051_paper` dans `e42-virtual-v1`, `e43-virtual-v1` et `e42-risk-v1-10000000c` pour le calcul partagé. La publication vérifie la sélection, la chronologie et les empreintes des fichiers. Relancer sur la même sélection relit les décisions déjà scellées. Les trois dossiers sont inclus dans la réinitialisation uniquement lorsque l’option des comptes virtuels est cochée.

Le [script de reconstruction](../../../scripts/research/us_e42_e43_virtual_curves.py) vérifie les courbes témoins à 4 000 $ et les deux profils à 100 000 $. Les [tests du modèle](../../../tests/test_us_e42_e43_virtual.py) contrôlent les tailles sur les 7 551 sélections historiques évaluables, les échéances, le changement de trimestre et le partage du signal. Les [tests des comptes](../../../tests/test_us_e33_e37_virtual.py) couvrent les achats, les stops, l’isolation des ordres et les deux écrans Streamlit.
