# Analyse du calendrier de protection Q051 TOP10

L'analyse des simulations terminées confirme deux problèmes distincts : l'alerte SPY arrive après la baisse principale de début 2025, et le budget Vol20 appliqué aux nouveaux achats laisse encore des pertes importantes pendant certaines phases de 2022. Les sorties de protection ne sont pas systématiquement trop tardives. Deux sorties sont cependant suivies d'une réactivation deux séances plus tard, car les conditions d'entrée et de sortie peuvent être vraies ensemble.

Il s'agit d'une attribution descriptive des simulations déjà réalisées. Aucun nouveau seuil, modèle, ordre ou réglage de production n'a été testé ou modifié.

## Conditions et méthode

Référence : Q051 TOP10, du 1er janvier 2021 au 1er octobre 2026, 4 000 USD continus, mêmes modèles annuels et mêmes signaux, prix corrigés. TOP10 % Oracle H10 vers TOP10 LONG per-symbol, score >0,50 et AUC ≥0,50, entrée open J+1 sans confirmation, SL5 %, sans TP ni trailing, sortie open11. Risque par entrée 1,25 %, poids 20 %, plafond achats 1× malgré une capacité margin 2×. Frais et financement conservés, sans B4.

La protection dynamique réduit les nouveaux achats avec une cible annualisée de volatilité portefeuille de 20 %, calculée sur 60 séances closes. Elle ne liquide pas les positions détenues. La décision à la clôture J devient effective à l'ouverture J+1.

La décomposition utilise chaque lot effectivement acheté, ses frais, ses ventes et ses valorisations aux bornes des périodes. Les valorisations reprennent la dernière bougie cinq minutes du replay, ou le cours journalier lorsque le replay avait explicitement enregistré ce repli. Les quantités ouvertes et le financement sont rapprochés du compte. Aucun dividende n'avait été acquis dans ces cinq comptes.

**Les 93 bornes de valorisation contrôlées concordent avec les capitaux publiés, avec un écart maximal inférieur à un millionième de dollar.** Les sources numériques des backtests sont inchangées. Les creux utilisés pour expliquer les épisodes sont connus après coup et ne constituent pas des signaux exploitables à leur date.

## Début 2025 une alerte postérieure au creux

Pour la bascule tendance :

| Observation | Date ou valeur |
| --- | --- |
| Sommet du compte avant cet épisode | 26 novembre 2024, 8 220,59 USD |
| Première clôture à plus de 10 % sous ce sommet | 13 décembre 2024 |
| Creux de l'épisode | 3 mars 2025, 6 424,44 USD |
| Baisse sommet vers creux aux clôtures | −21,85 % |
| Première clôture qualifiant le danger SPY | 11 mars 2025 |
| Deuxième confirmation, signal ON | 12 mars 2025 |
| Première séance protégée | 13 mars 2025 |

Il y a donc **zéro séance protégée entre le sommet et ce creux**. L'ensemble de cette baisse de 1 796,15 USD précède la protection. Au 12 mars, après un début de rebond, le capital était déjà revenu à 6 556,56 USD.

La cause n'est pas principalement l'attente d'une deuxième confirmation. Au creux du 3 mars, SPY clôturait à 583,77, au-dessus de sa SMA200 de 570,85 ; le rendement vingt séances était négatif, mais le seuil SPY <98 % SMA200 était faux. Cette condition ne détecte pas nécessairement une faiblesse des titres sélectionnés tant que l'indice reste au-dessus de sa tendance longue.

La variante déclenchée par la volatilité arrive encore après : signal ON le 4 avril, effet le 7 avril. Son creux de l'épisode était lui aussi le 3 mars. Cela ne démontre pas qu'un indicateur interne de pertes aurait été prédictif : sa fiabilité demanderait un test distinct sur les fausses alertes et les reprises.

## En 2022 des pertes persistent pendant la protection

La fenêtre du 29 mars au 15 juillet 2022 est commune aux comptes. Elle correspond au sommet et au creux du témoin durant cette baisse. Les pourcentages suivants sont des rendements de fenêtre, non des DD maximaux recalculés pour chaque compte.

| Compte | Rendement sur la même fenêtre |
| --- | ---: |
| Témoin sans protection | −40,29 % |
| Bascule tendance | −23,78 % |
| Bascule volatilité | −27,97 % |
| Vol20 permanent | −9,58 % |
| Vol20 avec régime permanent | −3,21 % |

Décomposition de la perte de 1 025,11 USD du compte à bascule tendance :

| Phase effective | État | PnL total | PnL des positions présentes au début de la phase | PnL des achats suivants |
| --- | --- | ---: | ---: | ---: |
| 30 mars au 18 avril | Normal | −331,15 USD | −107,77 USD | −223,38 USD |
| 19 avril au 31 mai | Protégé | −440,24 USD | −5,56 USD | −434,68 USD |
| 1er au 2 juin | Normal | +37,09 USD | +8,19 USD | +28,90 USD |
| 3 juin au 15 juillet | Protégé | −290,81 USD | −196,42 USD | −94,39 USD |

La première perte avant la réactivation d'avril représente 331,15 USD. Mais du 19 avril au 31 mai, **98,74 % de la perte nette provient des achats réalisés après le début de cette phase protégée**. Le portefeuille ne portait que 14,62 % d'exposition à son ouverture. La conservation des anciennes positions n'est donc pas l'explication principale de cette phase.

La protection a pourtant bien été appliquée : sur 60 décisions dont la quantité native était positive pendant cette phase, 52 tailles ont été réduites, dont 38 ramenées à zéro. Un budget de volatilité limite l'amplitude de risque estimée ; il n'empêche pas une succession d'achats perdants.

À l'inverse, du 3 juin au 15 juillet, 196,42 USD de la perte de 290,81 USD viennent des positions présentes au début de cette deuxième phase : **67,54 % de la perte nette**. L'exposition conservée à son ouverture était de 73,74 %. La protection ne réduit pas cette exposition déjà engagée.

Enfin, le DD global aux clôtures de la bascule tendance, −34,25 %, relie le sommet du **11 février 2021** au creux du **15 juillet 2022**. Il inclut des pertes plus anciennes. Il diffère du rendement −23,78 % de la fenêtre mars-juillet 2022 et du DD global intraday publié, −34,77 %.

## La sortie de protection ne bloque pas systématiquement la reprise

Exemples observés pour la bascule tendance :

| Désactivation effective | Rendement des dix séances suivantes | Témoin sur les mêmes dates |
| --- | ---: | ---: |
| 22 juillet 2022 | +11,30 % | +10,96 % |
| 26 octobre 2022 | +0,61 % | +3,87 % |
| 6 mai 2025 | +10,58 % | +3,80 % |

Sur les dix désactivations, les dix séances suivantes sont positives dans sept cas. Ces fenêtres peuvent se chevaucher et les portefeuilles ont des historiques de positions et de capital différents : ce tableau ne mesure pas le rendement causal d'une autre date de sortie. Il montre que le mécanisme actuel n'empêche pas systématiquement la reprise, notamment en mai 2025.

Il existe un défaut de cohérence entre les deux conditions de la bascule tendance : SPY peut rester sous sa SMA200, avec un rendement vingt séances négatif, tout en étant remonté au-dessus de son EMA20 avec un rendement cinq séances positif. Le danger long et la reprise courte sont alors vrais ensemble.

- Désactivation effective le 1er juin 2022, réactivation le 3 juin.
- Désactivation effective le 29 avril 2025, réactivation le 1er mai ; nouvelle sortie le 6 mai.

Ces aller-retours sont observés dans les états archivés. Ils ne prouvent pas qu'ils expliquent l'essentiel du DD. La réactivation de mai 2025 n'a duré que trois séances et n'a autorisé aucun nouvel achat ; les positions conservées y ont gagné 418,89 USD.

## Ce que l'analyse permet de conclure

1. Le calendrier d'activation est inadéquat pour la baisse propre au portefeuille de fin 2024-début 2025 : elle précède le danger qualifié sur SPY.
2. Déplacer l'activation ne suffirait pas à garantir un faible DD : des achats protégés ont encore perdu en 2022, et les anciennes positions restent parfois fortement exposées.
3. Une sortie plus rapide n'est pas la priorité démontrée sur 2025 : la reprise après la désactivation définitive est déjà forte. Les conditions contradictoires méritent en revanche une correction expérimentale.
4. Le meilleur résultat final de la bascule tendance ne démontre pas qu'elle détecte tous les marchés difficiles. Sa meilleure performance inclut aussi les effets cumulés de sélections effectives et de capital disponible différents.

La suite la plus défendable serait de comparer un **budget de risque de base permanent, assoupli dans les périodes favorables**, à une protection qui disparaît entièrement hors alerte. Les variantes permanentes existantes montrent l'intérêt historique de cette continuité. Une liquidation lors d'une alerte est un autre mécanisme à isoler : la présente attribution ne calcule pas son rendement hypothétique.

Les années ont déjà été explorées ; ce diagnostic n'est pas une validation indépendante ni une garantie de protection future.

## Fichiers reproductibles

Script : `F:/projets/scripts/research/audit_q051_adaptive_timing_20261130.py`.

Commande : `.venv\Scripts\python.exe -X utf8 -u -m scripts.research.audit_q051_adaptive_timing_20261130`.

Archives : `F:/projets/artifacts/research/us_q051_adaptive_budget/20261130-v1/timing-audit`.

- `drawdown-attribution.csv` : sommets, creux et attribution par compte.
- `matched-windows.csv` : contributions sur les mêmes dates.
- `decline-phases.csv` : décomposition des phases protégées et normales.
- `protection-cycles.csv` : exposition conservée, anciens lots et nouveaux achats.
- `actual-sizing-effects.csv` : décisions de réduction réellement appliquées.
- `post-protection.csv` : dix séances suivant les sorties et réactivations.
- `protocol.json` et `validation.json` : sources et rapprochements comptables.
- `timing-comparison.png` : capital, DD locaux et exposition ; fond rouge pendant la protection tendance.

![Calendrier et exposition des protections](../../artifacts/research/us_q051_adaptive_budget/20261130-v1/timing-audit/timing-comparison.png)
