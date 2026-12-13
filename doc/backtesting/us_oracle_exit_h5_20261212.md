# P1 — Réexaminer le rang Oracle à H5 sur B et C

**Décision du 12 décembre 2026.** Conserver les sorties des deux témoins. Les quatre variantes creusent le drawdown maximal. Sur B, le seuil TOP20 % apporte 116,29 $ supplémentaires au prix d’un drawdown plus profond de 5,01 points. Le seuil TOP10 % augmente le taux de réussite sur les deux profils et réduit nettement le capital final.

## Protocole

Six comptes continus de 4 000 $ du 1er janvier 2021 au 1er octobre 2026. Chaque famille conserve ses propres modèles annuels Oracle H10 et LONG, ses signaux du TOP10 % Oracle puis du TOP10 LONG, son capital disponible, son dimensionnement et ses contraintes. B utilise 29 variables par titre. C conserve les signaux Q051 et son budget de volatilité de 25 % ou 20 % en alerte. Pas de reclassement par espérance. Entrée à l’ouverture J+1, sans confirmation, SL5 %, sans TP ni trailing, sortie normale à l’ouverture de la onzième séance. Frais de 0,08 % par côté et financement du solde négatif selon le moteur.

Le jour d’achat compte comme première séance. Après traitement des stops à la clôture de la cinquième, le test consulte une seule fois le nouveau rang Oracle du titre dans le classement complet du profil. Le tri est décroissant par probabilité d’amplitude, puis croissant par symbole. Les seuils restent fixés à 179 et 358 sur l’univers contractuel de 1 790 titres. La disponibilité quotidienne des scores varie. Une absence de score maintiendrait l’échéance initiale. Aucun rang n’a manqué pour les positions clôturées évaluées. Si le rang dépasse le seuil, vente à l’ouverture H6. Le capital libéré est disponible selon les règles normales du simulateur. La fin de période reste valorisée sans vente forcée.

## Résultats

| Test | Capital final | Cumul | DD maximal | Gagnants | Ventes H6 | Exposition moyenne |
|---|---:|---:|---:|---:|---:|---:|
| T0 B témoin | 15 894,14 $ | +297,35 % | −40,99 % | 534/1 419 | 0 | 87,63 % |
| T1 B hors TOP10 % | 10 944,56 $ | +173,61 % | −48,38 % | 609/1 580 | 315 | 85,41 % |
| T2 B hors TOP20 % | 16 010,42 $ | +300,26 % | −46,01 % | 526/1 418 | 17 | 87,70 % |
| T3 C témoin | 12 028,49 $ | +200,71 % | −23,77 % | 520/1 452 | 0 | 63,16 % |
| T4 C hors TOP10 % | 5 980,37 $ | +49,51 % | −29,64 % | 569/1 502 | 319 | 60,70 % |
| T5 C hors TOP20 % | 8 965,07 $ | +124,13 % | −34,90 % | 470/1 355 | 15 | 62,36 % |

![Courbes de capital et de drawdown aux clôtures](../../artifacts/research/us_oracle_exit_h5/20261212-v1/comparison.png)

| Année | T0 | T1 | T2 | T3 | T4 | T5 |
|---|---:|---:|---:|---:|---:|---:|
| 2021 | −13,17 % | −2,83 % | −2,81 % | +18,00 % | −3,64 % | +13,85 % |
| 2022 | +46,16 % | +28,38 % | +27,78 % | +7,55 % | −5,39 % | −6,04 % |
| 2023 | +46,95 % | +37,14 % | +64,16 % | +43,33 % | +39,44 % | +51,63 % |
| 2024 | +12,13 % | −2,07 % | +6,31 % | +14,01 % | +12,82 % | +18,77 % |
| 2025 | +14,04 % | +15,32 % | +26,75 % | +9,20 % | −1,71 % | −14,71 % |
| 2026 au 1er octobre | +66,61 % | +41,64 % | +45,69 % | +32,80 % | +6,05 % | +36,40 % |

Du 26 novembre 2024 au 8 avril 2025, la variation entre clôtures de B passe de −39,40 % à −42,15 % et −43,77 %. Celle de C passe de −21,73 % à −26,61 % et −33,51 %. Les quatre variantes aggravent les pertes sur cette période.

## Pourquoi le diagnostic initial ne s’est pas traduit en gains

L’[audit initial](us_pistes_rendement_risque_20261212.md) conservait les quantités de B et les achats ultérieurs. Lors du replay T1, 839 opérations clôturées ont une entrée commune avec T0. En décomposant symétriquement le gain en quantité et gain par action, le changement de gain unitaire contribue pour +1 587,73 $, les tailles pour −2 371,68 $ et les opérations propres à chaque portefeuille pour −4 215,89 $. Le solde des transactions clôturées est de −4 999,85 $. Les positions ouvertes et le financement expliquent l’écart résiduel. Cette attribution comptable ne sépare pas les causes indépendantes.

Sur T4, la différence de résultat des opérations propres à chaque portefeuille atteint −5 772,26 $. Les entrées communes contribuent pour −430,25 $ au total. Le gain moyen d’un trade gagnant passe de 80,79 $ à 47,61 $. La hausse du taux gagnant ne compense pas cet écart.

## Vérification

Les témoins reproduisent les transactions et les courbes intrajournalières archivées. Les rangs initiaux et les empreintes des modèles ont été comparés sur les 10 492 signaux B et 9 890 signaux C. Contrôles sur chaque sortie H6, l’heure d’ouverture, le rang à H5, l’absence d’écart avant la première vente anticipée et les soldes sur les 1 443 séances. Couverture cinq minutes partielle avec repli journalier, univers rétrospectif et période déjà explorée. Aucun ordre réel ni changement de configuration.

[Simulateur](../../scripts/research/us_oracle_exit_h5_20261212.py) · [Contrôles](../../scripts/research/us_oracle_exit_h5_report_20261212.py) · [Résultats](../../artifacts/research/us_oracle_exit_h5/20261212-v1/comparison.csv) · [Années](../../artifacts/research/us_oracle_exit_h5/20261212-v1/annual.csv) · [Attribution](../../artifacts/research/us_oracle_exit_h5/20261212-v1/attribution.csv)
