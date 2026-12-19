# B — actualisation/calibration et budgets de risque

2021–1er octobre 2026 ; 4 000 USD continus ; Oracle et B29 gelés pour les témoins ; SL5/open11 ; frais inclus.
Toutes les périodes ont déjà été explorées. Univers rétrospectif, couverture intraday partielle, aucun changement de production.

| Cas | Rendement | DD intraday | Gagnants | Exposition moyenne |
|---|---:|---:|---:|---:|
| B témoin — identité | +297.35 % | -40.99 % | 37.63 % | 87.63 % |
| B — budget fixe à 60 % | +132.49 % | -28.15 % | 37.32 % | 52.29 % |
| B — Vol20 covariance empirique | +96.14 % | -28.03 % | 36.35 % | 49.58 % |
| B — Vol20 covariance Ledoit–Wolf | +8.90 % | -37.90 % | 35.81 % | 60.84 % |
| B témoin — modèles annuels | +297.35 % | -40.99 % | 37.63 % | 87.63 % |
| B annuel — calibration pool Oracle | +38.12 % | -5.76 % | 51.61 % | 2.62 % |
| B actualisé chaque trimestre — calibration locale | +173.38 % | -44.62 % | 34.97 % | 92.33 % |
| B actualisé chaque trimestre — calibration pool Oracle | +38.12 % | -5.76 % | 51.61 % | 2.62 % |

Les protocoles gelés, contrôles et résultats annuels sont dans les sous-dossiers risk, models et model_replays.
Le témoin à budget fixe réduit utilise risque0,75 %, poids12 % et plafond0,6×. Les deux Vol20 utilisent60séances closes, sans régime ni liquidation forcée.
Les actualisations trimestrielles réservent126séances à la calibration, après purge des labels H10. Le calibrateur pool est monotone, régularisé et pondéré par date.
Les filtres AUC de calibration locale sont conservés au sein de chaque paire, afin d’isoler le changement de calibration. Ils ne mesurent pas l’AUC du nouveau score pool.

## Limite majeure des deux variantes de calibration pool

Les variantes ANNUAL_POOL et QUARTER_POOL ne retiennent chacune que44signaux, tous hérités des six transitions annuelles conservées du témoin. Aucun autre signal ne franchit le seuil de probabilité0,50. Les deux replays sont identiques :31trades clôturés, +38,12 %, DD−5,76 %, exposition moyenne2,62 %. Ce résultat ne démontre pas une amélioration de sélection par le nouveau calibrateur : il correspond aux signaux hérités et à une abstention presque complète. Les contrôles techniques PASS ne valident pas un avantage économique. Voir `model_replays/boundary_only_warning.json`.

Sur ce protocole, l’actualisation trimestrielle avec calibration locale dégrade le rendement (+173,38 % contre+297,35 %) et le DD (−44,62 % contre−40,99 %). Le budget fixe réduit diminue le DD à−28,15 %, avec un rendement ramené à+132,49 %. Aucune nouvelle variante ne domine le témoin sur les deux mesures. Résultats exploratoires, sans modification de production.
