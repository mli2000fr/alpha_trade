# P3 — Vendre à la prochaine ouverture ou conserver jusqu’à H10

**Décision du 13 décembre 2026.** Garder les sorties des témoins. Le suivi quotidien améliore le taux de réussite à 4 000 $ et réduit le gain moyen des trades gagnants. La décision limitée à H5 sur T3 apporte 241,04 $ supplémentaires mais creuse la perte maximale de 4,54 points. Aucune variante n’améliore régulièrement les deux critères. Aucun changement de production.

![Capital et perte depuis le sommet aux clôtures](../../artifacts/research/us_hold_exit/20261213-v1/comparison.png)

## Portefeuilles continus du 4 janvier 2021 au 1er octobre 2026

Capital initial de 4 000 $, sans remise à zéro annuelle. Le capital final inclut les positions ouvertes. Le taux de réussite porte sur les trades clôturés avec résultat net strictement positif. Le DD est calculé sur les valorisations intraday de cinq minutes, avec recours aux données journalières lorsque la séance est incomplète. Les courbes utilisent les clôtures.

| Priorité et sortie | Capital final | Rendement | DD max | Trades | Gagnants | Gain moyen si gain | Perte moyenne si perte | Exposition moyenne |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| T0 témoin | 18 583,97 $ | +364,60 % | −38,60 % | 1 416 | 36,02 % | +11,06 % | −5,12 % | 87,81 % |
| T0 quotidien | 13 157,11 $ | +228,93 % | −33,54 % | 1 749 | 39,57 % | +8,42 % | −4,78 % | 86,89 % |
| T0 à H5 | 11 148,05 $ | +178,70 % | −39,39 % | 1 487 | 36,25 % | +10,42 % | −5,12 % | 87,52 % |
| T3 témoin | 18 917,07 $ | +372,93 % | −34,36 % | 1 427 | 35,95 % | +10,60 % | −5,17 % | 88,49 % |
| T3 quotidien | 14 306,91 $ | +257,67 % | −40,55 % | 1 731 | 40,03 % | +8,61 % | −4,76 % | 87,23 % |
| T3 à H5 | 19 158,11 $ | +378,95 % | −38,91 % | 1 445 | 38,06 % | +10,30 % | −5,12 % | 88,47 % |

Sur T3, le suivi quotidien passe de 2 643 à 4 160 $ de frais cumulés et provoque 406 sorties anticipées exécutées. Le capital libéré modifie les entrées suivantes, les montants et le classement T3. Les résultats changent donc même pour des titres sans alerte.

| Rendement en % | T0 | T0 quotidien | T0 à H5 | T3 | T3 quotidien | T3 à H5 |
|---|---:|---:|---:|---:|---:|---:|
| 2021 | −18,3 | −12,3 | −18,3 | −7,0 | −17,2 | −7,0 |
| 2022 | +40,3 | +28,1 | +41,8 | +52,4 | +54,9 | +52,4 |
| 2023 | +57,4 | +48,9 | +49,3 | +47,2 | +57,8 | +51,9 |
| 2024 | +32,2 | +37,2 | +21,1 | +13,9 | +80,3 | +20,2 |
| 2025 | +36,5 | +40,6 | +0,2 | +39,5 | +4,3 | +43,6 |
| 2026 au 1er octobre | +42,7 | +1,9 | +32,8 | +42,8 | −6,0 | +29,0 |

Entre les clôtures du 26 novembre 2024 et du 8 avril 2025, T3 quotidien réduit la perte de −27,81 % à −21,77 %. T3 à H5 perd 36,82 %. Le creux du drawdown maximal de T3 quotidien intervient le 24 janvier 2022, celui de T3 à H5 le 9 avril 2025. Protéger une période n’assure donc pas la réduction du risque sur tout l’historique.

## Que valent les alertes sur les mêmes titres ?

On reprend les positions clôturées des témoins. Chaque soir éligible, la cible observée compare le maintien réel à la vente au prochain prix d’ouverture du simulateur, frais de cession et dividendes acquis compris. L’AUC évalue le classement des décisions où le maintien rapporte davantage, hors égalités. Le score est une espérance de rendement supplémentaire, pas une probabilité. Pour mesurer la valeur d’une vente, seule la première alerte de chaque position est comptée, sans réinvestissement. Une valeur positive favorise la sortie. Les alertes sur les témoins et les sorties effectuées dans les nouveaux portefeuilles ont des effectifs différents.

| Test | Décisions évaluables, égalités incluses | AUC | Alertes | Utiles / nuisibles / neutres | Avantage moyen de vendre en % du cours de décision | Intervalle indicatif à 95 % |
|---|---:|---:|---:|---:|---:|---:|
| T0 quotidien | 7 679 | 0,479 | 280 | 144 / 127 / 9 | −0,93 % | [−1,96 %, +0,10 %] |
| T0 à H5 | 798 | 0,478 | 77 | 38 / 39 / 0 | −0,30 % | [−2,64 %, +1,80 %] |
| T3 quotidien | 7 706 | 0,466 | 279 | 139 / 130 / 10 | −0,46 % | [−1,69 %, +0,69 %] |
| T3 à H5 | 804 | 0,448 | 72 | 26 / 45 / 1 | −1,08 % | [−3,58 %, +1,45 %] |

Sur T3 quotidien, une alerte utile améliore la sortie de 5,88 % en moyenne. Une alerte nuisible coûte 7,27 % en moyenne. Les intervalles proviennent de 10 000 rééchantillonnages de blocs de 20 séances incluant les séances sans alerte. Ils ne mesurent pas l’incertitude sur le rendement composé. Les observations se chevauchent et les modèles partagent des années d’entraînement. Les gains sur les achats de remplacement peuvent changer le signe du bilan du portefeuille.

## Robustesse au capital

Cinq capitaux initiaux de 2 000 à 10 000 $, par pas de 2 000 $. Chaque cas est comparé au même témoin avec le même capital. Il s’agit d’un test de sensibilité sur un historique commun.

| Variante | Rendement supérieur | DD moins profond | Deux améliorations à la fois | Rendement médian | DD médian |
|---|---:|---:|---:|---:|---:|
| T0 quotidien | 1/5 | 2/5 | 0/5 | +213,01 % | −42,18 % |
| T0 à H5 | 2/5 | 2/5 | 2/5 | +199,45 % | −39,76 % |
| T3 quotidien | 2/5 | 3/5 | 2/5 | +257,67 % | −38,92 % |
| T3 à H5 | 4/5 | 1/5 | 1/5 | +346,01 % | −40,40 % |

Les médianes de T0 sont +364,60 % et −40,82 %. Celles de T3 sont +340,35 % et −38,43 %. Pour T3 à H5, à 10 000 $, le gain atteint +529,80 % avec le même DD de −40,40 % que le témoin. À 8 000 $, le rendement passe de +340,35 % à +315,24 % et le DD de −38,43 % à −40,43 %. Aucun portefeuille ne combine +250 % de rendement et un DD inférieur à 25 % en valeur absolue.

## Protocole reproductible

Les [témoins T0 et T3](us_b_marginal_20261213.md) utilisent l’Oracle parcours H10, le TOP10 % et au plus dix candidats LONG du modèle par titre B. T0 examine ces candidats par espérance nette décroissante. T3 ajuste cette priorité au risque de baisse supplémentaire pour les positions effectivement détenues. Les 44 signaux dépourvus d’espérance au changement d’année conservent leur ordre initial. La règle d’entrée est inchangée, avec des actions entières à l’ouverture suivante, plafond de 20 % du capital par position, 1× sur les achats, 20 titres au maximum, minimum de 50 $, dix entrées par titre sur 90 jours et exclusion de 90 jours après trois pertes consécutives. Frais de 0,08 % par côté, financement de 6,5 % annualisé sur solde débiteur. Les fonds libérés sont disponibles au même cours d’ouverture simulé pour d’autres titres. Cette convention et l’absence de glissement supplémentaire limitent la transposition en réel.

Pour chaque année d’entrée, on entraîne un seul régresseur LightGBM commun aux titres. L’apprentissage porte sur les candidats historiques du TOP Oracle 179 prédits hors entraînement. Le portefeuille testé retient un sous-ensemble plus sélectif après B et les contraintes de capital. Ce décalage entre apprentissage et usage peut limiter le résultat. Les fenêtres sont complètes, avec continuité du titre, du fournisseur et de l’ajustement, et contrôles sur les prix et les volumes. Chaque position hypothétique qui survit au stop jusqu’à la clôture Hh contribue une observation. Les fenêtres de cours se chevauchent.

| Modèle | Premiers et derniers signaux d’entraînement | Dernière échéance | Entrées potentielles | Observations H1–H9 |
|---|---|---|---:|---:|
| 2021 | 02/08/2016–18/06/2020 | 06/07/2020 | 174 318 | 962 377 |
| 2022 | 02/08/2017–18/06/2021 | 06/07/2021 | 174 315 | 907 454 |
| 2023 | 02/08/2018–17/06/2022 | 06/07/2022 | 174 494 | 828 534 |
| 2024 | 05/08/2019–21/06/2023 | 07/07/2023 | 174 710 | 811 659 |
| 2025 | 03/08/2020–20/06/2024 | 08/07/2024 | 174 788 | 874 102 |
| 2026 | 02/08/2021–23/06/2025 | 09/07/2025 | 174 801 | 898 193 |

Les 19 variables comprennent l’âge de la position, les rangs Oracle initial et courant plafonnés à 180, le rendement latent, les excursions maximale et minimale, le recul depuis le pic, l’écart d’ouverture, le rendement et l’amplitude du jour, les rendements sur 1, 3, 5, 10 et 20 séances, deux volatilités, la distance à la moyenne et le volume relatif. Chaque modèle utilise 80 arbres de profondeur maximale 3, un taux d’apprentissage de 0,04 et au minimum 1 500 lignes par feuille. Les cours après la décision n’entrent que dans la cible d’entraînement.

La cible est la différence entre le prix de vente avec maintien et l’ouverture suivante, multipliée par 0,9992 puis divisée par la clôture du jour. Le maintien suppose le premier stop de 5 % touché jusqu’à H10, avec exécution à l’ouverture si le titre ouvre plus bas, sinon la vente à l’ouverture de H11. L’apprentissage utilise des bougies journalières ajustées. Le simulateur utilise les prix intraday disponibles et arrondit le stop au centime. La cible mesure la poursuite du plan initial, sans valoriser les futures décisions du modèle ni un achat de remplacement.

Le modèle de l’année d’entrée reste fixé jusqu’à la vente. Une prévision strictement négative à la clôture entraîne une sortie à la prochaine ouverture, sous réserve de la priorité du stop en cas de gap. Le contrôle quotidien s’applique de H1 à H9. Le contrôle à H5 ne peut vendre qu’à l’ouverture de H6, sauf stop ou échéance ordinaires. Aucun seuil n’a été ajusté sur les résultats. Sur 93 978 évaluations potentielles, 68 sont sans score exploitable. Le plan de sortie initial reste alors en vigueur. Aucune décision manquante pour les six portefeuilles de 4 000 $. Certaines séances de valorisation utilisent les bougies journalières, ce qui réduit la précision du DD intraday. Les dix témoins reproduisent les ordres, les trades et les valorisations archivés à la tolérance de 10⁻⁷.

Depuis la racine du dépôt avec les archives locales intactes, utiliser successivement les commandes suivantes.

```powershell
.venv/Scripts/python.exe -m scripts.research.us_hold_exit_20261213
.venv/Scripts/python.exe -m scripts.research.us_hold_exit_replay_20261213
.venv/Scripts/python.exe -m scripts.research.us_hold_exit_report_20261213
```

[Résultats détaillés](../../artifacts/research/us_hold_exit/20261213-v1/summary.csv) · [Détail annuel](../../artifacts/research/us_hold_exit/20261213-v1/annual.csv) · [Diagnostic des décisions](../../artifacts/research/us_hold_exit/20261213-v1/diagnostic.csv) · [Modèles](../../artifacts/research/us_hold_exit/20261213-v1/models.csv) · [Contrôles](../../artifacts/research/us_hold_exit/20261213-v1/validation.json)

