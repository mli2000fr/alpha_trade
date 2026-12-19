# P4 — Risque de chute nocturne supérieur à 5 %

**Décision du 13 décembre 2026.** Écarter les quatre règles de protection testées. À 4 000 $, elles réduisent toutes le rendement et aggravent toutes la baisse de fin 2024 à début avril 2025. Les alertes identifient un risque accru de baisse, mais les titres concernés connaissent aussi de fortes hausses. Les dix témoins restent inchangés. Aucun raccordement à la production.

![Comparaison des portefeuilles et du recul aux clôtures](../../artifacts/research/us_p4_overnight/20261213-v2/comparison.png)

## Simulation continue sur 1 443 séances

Du 4 janvier 2021 au 1er octobre 2026, 4 000 $ au départ sans remise à zéro annuelle. Le capital final comprend les positions ouvertes. Le DD maximal utilise les valorisations intraday, le graphique les clôtures. La dernière colonne compare les clôtures du 26 novembre 2024 et du 8 avril 2025.

| Profil | Capital final | Rendement | DD max | Trades clôturés | Gagnants | Exposition moyenne | Période difficile |
|---|---:|---:|---:|---:|---:|---:|---:|
| T0 témoin | 18 583,97 $ | +364,60 % | −38,60 % | 1 416 | 36,02 % | 87,81 % | −24,70 % |
| T0 A | 12 901,19 $ | +222,53 % | −35,78 % | 1 580 | 36,77 % | 87,04 % | −33,31 % |
| T0 B | 12 785,58 $ | +219,64 % | −50,09 % | 1 344 | 35,34 % | 85,66 % | −35,14 % |
| T0 C | 14 453,02 $ | +261,33 % | −45,27 % | 1 609 | 36,67 % | 86,75 % | −41,18 % |
| T0 D | 12 785,53 $ | +219,64 % | −38,60 % | 1 703 | 37,11 % | 86,44 % | −35,32 % |
| T3 témoin | 18 917,07 $ | +372,93 % | −34,36 % | 1 427 | 35,95 % | 88,49 % | −27,81 % |
| T3 A | 11 533,33 $ | +188,33 % | −36,71 % | 1 600 | 36,62 % | 86,63 % | −35,01 % |
| T3 B | 13 476,43 $ | +236,91 % | −40,18 % | 1 338 | 36,85 % | 86,20 % | −33,42 % |
| T3 C | 13 737,98 $ | +243,45 % | −38,75 % | 1 629 | 36,96 % | 86,93 % | −34,81 % |
| T3 D | 9 541,99 $ | +138,55 % | −41,90 % | 1 655 | 37,82 % | 86,48 % | −40,57 % |

### Règles fixées avant comparaison

Les [témoins T0 et T3](us_b_marginal_20261213.md) partagent les mêmes 10 492 signaux B, avec au plus dix actions LONG par séance après le TOP10 % Oracle H10 et le filtre par titre. T0 donne priorité à l’espérance de gain nette. T3 ajuste cette priorité au risque de baisse supplémentaire du portefeuille effectivement détenu, recalculé dans chaque simulation.

Le score est disponible à la clôture de J. Il vise une ouverture de J+2 strictement sous 95 % de la clôture de J+1. C’est la première nuit de détention pour un achat à l’ouverture de J+1. Un gap avant cet achat n’affecte pas directement la position. Pour une position déjà détenue, le même calcul est renouvelé chaque séance. Ces règles n’utilisent aucune nouvelle information pendant J+1 pour calculer la prévision.

- **A, achat réduit.** En cas d’alerte, diviser le montant disponible pour le titre par deux avant l’arrondi en actions entières.
- **B, achat exclu.** Sauter le candidat en alerte et poursuivre la liste du jour.
- **C, vente ciblée.** Dès l’ouverture après les achats, prévoir la vente de la moitié de chaque position en alerte à la clôture du jour, y compris si elle vient d’être ouverte.
- **D, réduction générale.** Si deux positions ou plus sont en alerte après les achats, prévoir la vente de la moitié de toutes les positions à la clôture.

C et D vendent une seule fois par position, arrondissent la quantité vendue à l’entier inférieur et conservent les positions d’une seule action. Le stop garde la priorité pendant la séance. Si le stop a déjà vendu la position, la réduction est annulée. La réduction utilise le dernier prix de la séance simulée. La quantité restante conserve le stop initial et l’échéance. Le taux gagnant comptabilise une position une seule fois, à la sortie du solde, en regroupant les deux ventes, dividendes et frais. Les montants libérés changent les achats ultérieurs. Ainsi le nombre de sorties et le taux gagnant peuvent augmenter tandis que le rendement diminue.

Stop fixe à 5 %, sans TP ni trailing, sortie à l’ouverture de H11. Actions entières, achats plafonnés à 1×, 20 % maximum par position, ticket minimum de 50 $, 20 positions au maximum. Frais de 0,08 % par côté, intérêts débiteurs de 6,5 % annualisés. Les règles de concentration des témoins restent en place. Les données journalières remplacent les séances de cinq minutes incomplètes. Le prix de clôture simulé n’est pas garanti en exécution réelle. Aucun glissement supplémentaire.

## Valeur prédictive

Sur 10 492 couples titre-séance candidats à l’achat, 10 465 sont évaluables. Il manque 17 scores et 10 observations de la nuit suivante. Un score absent ne déclenche aucune protection. Les résultats du portefeuille conservent ces dates. Les diagnostics ci-dessous utilisent les ouvertures et clôtures journalières. Les observations comprennent des titres répétés et des dates communes. Elles ne constituent pas autant d’événements indépendants.

| Ensemble | Nuits évaluées | Chutes | AUC | Alertes | Chutes signalées | Fréquence en alerte | Hors alerte | Part détectée |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Candidats à l’achat | 10 465 | 168 | 0,639 | 1 970 | 45 | 2,28 % | 1,45 % | 26,79 % |
| Positions du témoin T0 | 8 261 | 89 | 0,639 | 1 082 | 22 | 2,03 % | 0,93 % | 24,72 % |
| Positions du témoin T3 | 8 301 | 97 | 0,656 | 1 070 | 23 | 2,15 % | 1,02 % | 23,71 % |

Parmi les 1 970 candidats en alerte, 69 ont ouvert en hausse de plus de 5 % et 45 en baisse de plus de 5 %. L’écart nocturne moyen brut des candidats signalés atteint +0,239 %, contre +0,056 % pour les autres. Sur les positions de T3, les 1 070 alertes comptent 35 hausses de plus de 5 % et 23 chutes de plus de 5 %. Une chute nocturne et le franchissement du stop initial sont deux événements différents. Le niveau du stop dépend du prix d’achat.

| Année | AUC candidats | Seuil de risque | Alertes | Chutes détectées / total |
|---|---:|---:|---:|---:|
| 2021 | 0,730 | 11,36 % | 24 | 0/21 |
| 2022 | 0,441 | 1,25 % | 629 | 3/20 |
| 2023 | 0,652 | 2,10 % | 7 | 0/3 |
| 2024 | 0,627 | 1,08 % | 253 | 4/28 |
| 2025 | 0,628 | 1,08 % | 730 | 16/34 |
| 2026 au 1er octobre | 0,670 | 3,61 % | 327 | 22/62 |

La calibration varie fortement. En 2021, l’AUC est élevée et le seuil annuel manque pourtant chaque chute. En 2022, les titres signalés chutent moins souvent que les autres. La probabilité moyenne de chute prévue pour les candidats est de 1,76 %, contre 1,61 % observé. L’agrégat masque des écarts annuels importants.

## Entraînement et contrôles

Six classifieurs LightGBM, un par année d’application, au maximum 100 arbres de profondeur 3, taux d’apprentissage de 0,045 et minimum de 500 observations par feuille. Les exemples regroupent les titres apparus au moins une fois dans les 179 premiers rangs Oracle sur dix séances jusqu’à J, selon les prédictions historiques hors entraînement. Chaque titre n’apparaît qu’une fois par séance. Les 126 dernières séances de signaux historiques sont réservées à la calibration logistique, avec purge des cibles chevauchant cette période. Le seuil annuel est le 90e percentile des probabilités calibrées dans cet échantillon passé. Le modèle et le seuil sont figés avant l’année évaluée. La dernière date de résultat d’apprentissage ou de calibration se situe en juillet de l’année précédente.

Les 29 variables mesurent les rangs Oracle, les mouvements nocturnes, les rendements, les amplitudes, les volatilités, les volumes, SPY, la performance relative et le calendrier sur un historique de 60 séances. Les scores LONG interviennent dans la sélection des candidats. L’apprentissage du risque ne reçoit ni score LONG, ni calendrier de publications, ni indicateur sectoriel. Il s’agit d’un test de cette spécification avec les archives disponibles. Aucun résultat historique ne démontre à lui seul la rentabilité d’un déclenchement futur.

La version 2 utilise les divisions NVDA documentées dans le [contrôle de prix](../ml/oracle_split_quarantine_20260930.csv) pour remettre les OHLC des fenêtres de calcul à la même échelle lorsque la rupture est confirmée. Aucune position des simulations initiales n’était détenue pendant la division de juin 2024. Quatre titres à la continuité incertaine le 13 juillet 2026 (AVB, SFBS, MNST, TOELY) sont exclus du calcul du score tant que leur fenêtre traverse la rupture constatée. La version 1 est remplacée. Les modèles et classements d’entrée existants ainsi que les prix d’exécution des témoins ne sont pas modifiés. Les dix témoins reproduisent les achats, trades, courbes et valeurs quotidiennes archivés. Le contrôle réconcilie les frais, les résultats réalisés et latents, y compris les ventes partielles.

## Sensibilité au capital

Cinq capitaux de départ de 2 000 à 10 000 $ par pas de 2 000 $, pour chaque règle et chaque témoin. Les comparaisons portent sur le même capital et la même politique d’entrée. Les cinq montants partagent les mêmes marchés.

| Variante | Meilleur rendement | DD moins profond | Deux critères améliorés | Rendement médian | DD médian |
|---|---:|---:|---:|---:|---:|
| T0 A | 1/5 | 2/5 | 1/5 | +229,87 % | −41,84 % |
| T0 B | 1/5 | 2/5 | 1/5 | +185,20 % | −45,27 % |
| T0 C | 2/5 | 3/5 | 2/5 | +232,09 % | −38,95 % |
| T0 D | 1/5 | 2/5 | 1/5 | +214,65 % | −40,37 % |
| T3 A | 2/5 | 1/5 | 1/5 | +211,51 % | −40,30 % |
| T3 B | 1/5 | 0/5 | 0/5 | +236,91 % | −41,31 % |
| T3 C | 2/5 | 0/5 | 0/5 | +216,87 % | −43,76 % |
| T3 D | 0/5 | 1/5 | 0/5 | +192,69 % | −40,40 % |

Six des quarante variantes améliorent conjointement le rendement et le DD. Le DD le plus contenu reste de −33,90 %. Aucun portefeuille ne satisfait l’objectif de perte maximale limitée à 25 %.

## Reproduction

Depuis la racine du dépôt avec les archives historiques présentes, exécuter dans cet ordre les trois modules.

```powershell
.venv/Scripts/python.exe -m scripts.research.us_p4_overnight_20261213
.venv/Scripts/python.exe -m scripts.research.us_p4_overnight_replay_20261213
.venv/Scripts/python.exe -m scripts.research.us_p4_overnight_report_20261213
```

[50 simulations](../../artifacts/research/us_p4_overnight/20261213-v2/results.csv) · [Détail annuel](../../artifacts/research/us_p4_overnight/20261213-v2/annual.csv) · [Diagnostic](../../artifacts/research/us_p4_overnight/20261213-v2/diagnostic.csv) · [Modèles](../../artifacts/research/us_p4_overnight/20261213-v2/models.csv) · [Vérifications](../../artifacts/research/us_p4_overnight/20261213-v2/validation.json)

