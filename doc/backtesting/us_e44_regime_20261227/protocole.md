# E44 — Adapter les achats au régime de marché

Protocole du 27 décembre 2026 fixé avant le calcul des régimes. Étude sur des dates déjà vues dans E42 et E43. Aucune activation. L’hypothèse est qu’E43 préservera les gains en marché favorable et qu’E42 protégera mieux le capital quand le marché se dégrade.

## Décisions à la clôture pour la prochaine ouverture

Quatre familles disposent chacune d’une voix. Au moins deux des trois conditions d’une famille doivent être vraies pour signaler une fragilité.

1. Tendance du SPY. La clôture est sous sa moyenne des 5, 20 ou 60 dernières séances, séance courante incluse.
2. Volatilité du SPY. L’écart type des rendements quotidiens sur 5, 10 ou 20 séances, annualisé avec 252 séances, dépasse 20 %.
3. Participation. Moins de la moitié des actions dépassent leur moyenne à 20 séances, moins de la moitié dépassent celle à 50 séances, ou la proportion quotidienne de titres en hausse est en moyenne sous 50 % sur cinq séances. Univers E12 de 1 790 titres avec au moins 500 observations par mesure.
4. Résultats LONG. La moyenne des rendements nets des paniers B29 à échéance est négative sur 5, 20 ou 60 séances. Chaque panier vaut une voix dans la moyenne. Même calcul qu’E42, au moins la moitié des séances renseignées par horizon, entrée des résultats le lendemain de J+11. Une moyenne manquante n’émet pas d’alerte.

Les trois premières familles doivent être complètes. De zéro à une alerte, marché favorable, appliquer E43. Deux alertes, marché dégradé, appliquer E42. Trois ou quatre, marché très dégradé, appliquer 75 % de chaque montant E42. Cette réduction supplémentaire de 25 % est une hypothèse fixe. Les liquidités restent au compte. Aucun autre achat, aucune modification des règles de sortie ou des positions existantes.

## Rejeux et décision

Reprendre les propositions figées d’E43 et les comptes autonomes B29, E42 et E43, 100 000 USD au départ en 2021. Contrôler chaque clôture des trois références. Comparaison principale du 3 janvier 2023 au 1ᵉʳ octobre 2026, puis extension sur les signaux d’avril à décembre 2022 et simulation continue depuis avril 2022. Frais de 0,08 % et 0,18 % par côté. Refaire la baisse du 27 novembre 2024 au 4 avril 2025 et les fenêtres de un, deux et quatre trimestres en repartant à chaque fois du portefeuille B29 courant.

Trois contrôles descriptifs. Basculer entre E43 et E42 sans réduction supplémentaire. Conserver E42 hors crise et le réduire de 25 % en crise. Enfin conserver la règle E44 avec quatre mesures ponctuelles, rendement SPY négatif, rendement SPY absolu supérieur à 20 % divisé par la racine de 252, moins de 50 % des titres en hausse et dernier panier échu la veille négatif. Les mesures manquantes ne votent pas. Sur la période principale, décaler circulairement tout le calendrier des régimes de 99 nombres de séances distincts non nuls, graine 44044, en gardant les prévisions des titres en place. Ce dernier contrôle est uniquement un test de calendrier après coup.

Exiger pour retenir E44 un capital supérieur aux trois références aux deux tarifs sur la période principale, un recul maximal en séance au plus égal à celui d’E42, et une meilleure résistance qu’E42 pendant la baisse ciblée, aux deux tarifs. À 0,08 %, exiger aussi 95 % des gains des grands gagnants B29 conservés aux mêmes dates d’entrée, une majorité stricte des 15 fenêtres de quatre trimestres devant chacune des trois références et des écarts quotidiens positifs significatifs à 5 % pour ces trois comparaisons. Rééchantillonnage apparié par blocs de 20 séances avec correction de Holm, 10 000 tirages, sensibilités 10 et 40. Aucun choix de règle d’après les contrôles. Aucune prétention de validation sur des dates inédites.
