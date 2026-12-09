# Comparaison Q051 après correction des prix

Replays du 29 novembre 2026 : 2021 au 1er octobre 2026, 4 000 USD continus. Même modèles et signaux ; prix quotidiens cohérents communs. Le plafond est recalculé causalement avec les prix corrigés.

| Cas | Rendement initial | Rendement corrigé | DD corrigé | Capital final | Gagnants |
| --- | ---: | ---: | ---: | ---: | ---: |
| Q051 témoin TOP5 | +206.51 % | +206.50 % | -36.89 % | 12260.16 $ | 35.01 % |
| Vol20 + régime TOP5 | +125.98 % | +126.71 % | -24.29 % | 9068.41 $ | 35.79 % |
| Q051 témoin TOP10 | +280.94 % | +201.55 % | -40.45 % | 12061.85 $ | 35.48 % |
| Vol20 + régime TOP10 | +150.90 % | +162.74 % | -17.58 % | 10509.45 $ | 36.24 % |
| Témoin apparié B, 24 variables | +129.06 % | +129.06 % | -39.12 % | 9162.34 $ | 34.23 % |
| B seul, 29 variables TOP10 | +297.35 % | +297.35 % | -40.99 % | 15894.14 $ | 37.63 % |
| B + anti-SL TOP10 | +303.52 % | +303.52 % | -34.98 % | 16140.82 $ | 38.13 % |
| Q051 TOP10 plafond, attente 2 séances | +364.84 % | +242.70 % | -46.26 % | 13708.10 $ | 34.39 % |
| LONG fenêtre J-60..J | +259.14 % | +126.74 % | -37.32 % | 9069.62 $ | 35.25 % |
| LONG et anti-SL fenêtre J-60..J | +35.65 % | -10.01 % | -35.23 % | 3599.49 $ | 34.58 % |

Les huit courbes de stratégies de la popin sont désormais ces replays corrigés. SPY conserve sa courbe en cours seuls, sans dividendes ni frais.

Les choix par défaut ne dépendent plus du rendement : SPY, Vol20 + régime TOP5, Vol20 + régime TOP10, Q051 témoin TOP5, B seul. SPY sert de benchmark simple ; Vol20 est candidat prudent ; B reste offensif. Le témoin B sert au contrôle expérimental ; anti-SL et plafond/attente comportent des réserves spécifiques.

La correction supprime les mélanges de base DD/MLI identifiés dans les exécutions ; elle ne certifie pas toutes les anciennes données ML. Les scores sont conservés pour isoler l’effet des prix du replay. Contrôles de chaque entrée/sortie réalisée contre les OHLC corrigés, de comptabilité, frais et cumul annuel : PASS. L’univers est rétrospectif, la période a déjà été utilisée pour de nombreux choix, les remplissages sont simplifiés et les protections sont partiellement journalières. Les prix ajustés ne reproduisent pas complètement les quantités brutes, fractions et délais de conversion du broker. Le plafond garde une restriction de couverture 5m connue ex post. Aucun replay n’est certifié identique au live.

Aucune configuration de trading, aucun modèle, aucune donnée SQL et aucun ordre réel modifiés. Les anciens résultats sont conservés. Les nouvelles archives et validations sont dans artifacts\research\us_q051_price_repair\20261129-v1.
