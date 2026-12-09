# Protection adaptative de Q051 TOP10

2021 au 1er octobre 2026, 4000 USD continus, prix corrigés et modèles annuels conservés. Trois règles fixées avant le replay, avec reproduction exacte du témoin. La protection réduit uniquement les nouveaux achats. Les positions détenues gardent SL5 et sortie open11.

| Variante | Capital final | Rendement | DD intraday | Taux gagnant | Exposition moyenne |
| --- | ---: | ---: | ---: | ---: | ---: |
| Q051 TOP10 témoin recalculé | 12061.85 $ | +201.55 % | -40.45 % | 35.48 % | 88.76 % |
| Budget de volatilité 30 % permanent | 11203.38 $ | +180.08 % | -36.44 % | 35.49 % | 75.07 % |
| Bascule Vol20 selon volatilité SPY | 9654.50 $ | +141.36 % | -35.90 % | 33.96 % | 83.34 % |
| Bascule Vol20 selon tendance SPY | 14051.24 $ | +251.28 % | -34.77 % | 35.82 % | 83.05 % |
| Vol20 permanent, sans régime | 10719.97 $ | +168.00 % | -20.82 % | 36.43 % | 51.54 % |
| Vol20 + régime permanents | 10509.45 $ | +162.74 % | -17.58 % | 36.24 % | 46.22 % |

## Règles et limites

Vol30 permanent : covariance des 60 dernières séances, cible annualisée 30 %. Bascule volatilité : activation après deux clôtures avec volatilité SPY20 annualisée >25 %, désactivation après trois clôtures <20 %. Bascule tendance : activation après deux clôtures SPY sous98 % SMA200 et rendement20 négatif ; désactivation après trois clôtures au-dessus EMA20 et rendement5 positif. Pendant chaque bascule : cible portefeuille20 %, sans filtre SMA200 additionnel. Clôture J utilisée à J+1. Aucun choix rétrospectif entre les règles.

Seules ces tailles changent : mêmes candidats TOP10 % Oracle H10 vers TOP10 LONG per-symbol, score>0,50, AUC≥0,50 ; entrée ouverture J+1 sans confirmation ; SL5 %, sans TP ni trailing ; sortie open11 ; risque1,25 %, poids20 %,20positions,min50 USD, plafond achats1×/capacitémargin2×. Sans B4, facteurs, corrélation ou limites sectorielles. Frais8pb/côté et financement6,5 % annuel.

Le tableau donne le DD intraday ; les courbes de DD sont aux clôtures. Les épisodes ciblés et les résultats annuels sont conservés séparément. La cible de volatilité ne garantit ni un DD maximal ni un rendement. Toutes les années ont déjà été explorées : aucun holdout indépendant. Univers rétrospectif, unités de prix ajustées et conversions simplifiées, intraday partiel avec repli OHLC. Aucun changement de production, SQL, fournisseur, LLM ou ordre broker.

Archives : `artifacts/research/us_q051_adaptive_budget/20261130-v1`. Protocole complet : `protocol.json`. Calendriers ON/OFF : `*-transitions.csv`. Résultats par année : `annual-comparison.csv`. Épisodes : `difficult-periods.csv`.
