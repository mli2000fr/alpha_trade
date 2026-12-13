# Piste 3 — Priorité des achats selon le risque du portefeuille

**Conclusion.** T3 obtient le rendement le plus élevé et le drawdown maximal le moins profond des cinq portefeuilles. Aucun test ne satisfait les quatre objectifs. T3 mérite une vérification sur d’autres montants de départ. L’écart de performance avec T0 reste trop incertain pour modifier le batch.

## Résultats

| Test | Capital final | Cumul | DD max | Trades clôturés | Gagnants | Exposition moyenne |
|---|---:|---:|---:|---:|---:|---:|
| T0 — Espérance seule | 18 583,97 $ | +364,60 % | −38,60 % | 1 416 | 36,02 % | 87,81 % |
| T1 — Volatilité du titre | 10 420,56 $ | +160,51 % | −41,76 % | 1 444 | 36,22 % | 88,19 % |
| T2 — Risque marginal | 17 864,80 $ | +346,62 % | −36,27 % | 1 416 | 36,44 % | 88,21 % |
| T3 — Risque marginal baissier | 18 917,07 $ | +372,93 % | −34,36 % | 1 427 | 35,95 % | 88,49 % |
| T4 — Rangs mixtes | 16 787,23 $ | +319,68 % | −36,16 % | 1 424 | 36,45 % | 88,01 % |

![Courbes du capital et des pertes depuis le sommet aux clôtures](../../artifacts/research/us_b_marginal/20261213-v1/comparison.png)

| Année | T0 | T1 | T2 | T3 | T4 |
|---|---:|---:|---:|---:|---:|
| 2021 | −18,32 % | −21,82 % | −9,74 % | −7,04 % | −10,87 % |
| 2022 | +40,28 % | +37,28 % | +66,61 % | +52,36 % | +61,78 % |
| 2023 | +57,44 % | +50,46 % | +60,64 % | +47,21 % | +50,37 % |
| 2024 | +32,25 % | +16,21 % | +33,19 % | +13,90 % | +38,34 % |
| 2025 | +36,48 % | +19,21 % | +20,80 % | +39,50 % | +30,18 % |
| 2026 au 1er octobre | +42,70 % | +16,46 % | +14,92 % | +42,76 % | +7,48 % |

## Risque et stabilité

| Test | Du 26/11/2024 au 08/04/2025 | DD moyen des 70 pires fenêtres de 63 séances | Plus longue période sous le sommet aux clôtures |
|---|---:|---:|---:|
| T0 | −24,70 % | −25,05 % | 438 séances |
| T1 | −35,33 % | −26,77 % | 574 séances |
| T2 | −32,28 % | −26,12 % | 269 séances |
| T3 | −27,81 % | −25,35 % | 303 séances |
| T4 | −32,00 % | −27,66 % | 271 séances |

La première colonne mesure une variation de clôture à clôture. Les fenêtres de la deuxième colonne se chevauchent. Le pire creux intrajournalier de T3 remonte au 17 décembre 2021 et celui de T0 au 24 janvier 2022. T3 réduit le DD maximal annuel sur trois périodes sur six. T2 le réduit sur cinq périodes sur six, avec un rendement cumulé inférieur à T0.

T3 gagne 333,10 $ de plus que T0 à la fin de la simulation. Sur 834 entrées clôturées communes, 668 changent de quantité. Ces différences contribuent pour +1 631,98 $ au résultat des opérations clôturées. Les opérations propres à chaque portefeuille contribuent pour −1 214,62 $. Les positions ouvertes et le financement expliquent l’écart entre le solde de +417,36 $ sur les transactions clôturées et la différence de capital. Le taux de réussite baisse de 0,07 point.

Le rapport des deux capitaux T3/T0 croît de 0,31 % par an sur une base de 252 séances. Sur 5 000 rééchantillonnages des rendements logarithmiques relatifs par blocs circulaires de 22 séances, l’intervalle descriptif à 95 % va de −11,69 % à +14,04 %. Il inclut zéro. Il réutilise la même trajectoire historique et ignore la multiplicité des recherches.

## Vérifications et limites

Les transactions et la courbe intrajournalière T0 reproduisent exactement la référence. Les cinq simulations ont été contrôlées sur leurs 1 443 séances. Le portefeuille de chaque veille a été reconstruit avec les achats et ventes. Les rangs ont été recalculés séparément, puis rapprochés de l’ordre des achats. Aucun historique de rendement manquant. Les 44 signaux de changement d’année conservent le rang initial. Écart de rapprochement comptable maximal inférieur à 0,000001 $. La couverture à cinq minutes est partielle avec repli journalier. Le DD maximal du tableau utilise les valorisations intrajournalières disponibles. Univers rétrospectif, période déjà explorée et hypothèse d’exécution au prix d’ouverture.

[Comparaison](../../artifacts/research/us_b_marginal/20261213-v1/comparison.csv) · [Détail annuel](../../artifacts/research/us_b_marginal/20261213-v1/annual.csv) · [Attribution](../../artifacts/research/us_b_marginal/20261213-v1/attribution.csv) · [Stabilité](../../artifacts/research/us_b_marginal/20261213-v1/paired.csv) · [Validation](../../artifacts/research/us_b_marginal/20261213-v1/validation.json)

## Protocole du 13 décembre 2026

La question est de savoir si les candidats de [B reclassé par espérance de gain](us_b_expected_value_20261212.md) gagnent à être achetés dans un ordre qui tient compte des positions en cours. Les objectifs exploratoires fixés avant le calcul sont un rendement cumulé supérieur à 300 %, un drawdown maximal moins profond que −30 %, un taux gagnant d’au moins 36 % et une exposition moyenne d’au moins 75 %.

Les cinq portefeuilles commencent avec 4 000 $ et restent continus du 1er janvier 2021 au 1er octobre 2026, soit 1 443 séances. La sélection est celle de B seul, avec les modèles annuels Oracle H10 et LONG à 29 variables par titre. Le TOP10 % Oracle est suivi d’au plus dix titres LONG. Il n’y a ni anti-SL ni plafond B2 ni intervention du LLM. Les modèles et prédictions déjà archivés sont réutilisés.

Chaque portefeuille conserve les mêmes 10 492 signaux sur 1 429 dates. Les prix de l’ouverture J+1 déterminent les quantités entières selon les limites du moteur. Risque budgété de 1,25 % par achat, poids maximal de 20 % par titre, plafond de 1× sur les nouvelles entrées, 20 positions au maximum. Stop initial de 5 %, sans TP ni trailing, vente à l’ouverture H11. Frais de 0,08 % par côté, financement inclus et positions restantes valorisées. Les ventes et les contraintes de capital peuvent modifier les prochains achats.

## Calcul à chaque clôture

L’espérance nette E provient de trois modèles annuels qui estiment la probabilité de réussite p, le gain moyen G si gagnant et la perte absolue moyenne L si perdant. Le calcul est E = p × G − (1 − p) × L. On conserve les 4 733 espérances non positives après les 5 715 positives, dans leur ordre d’origine. Diviser une valeur négative par un risque élevé l’aurait rapprochée de zéro et aurait artificiellement favorisé les titres risqués. Il reste 44 signaux sur les six dernières séances précédant un changement d’année sans espérance disponible. Ils gardent le rang B d’origine. Sur 973 séances, au moins deux candidats ont une espérance positive.

Les vecteurs de rendements quotidiens sont calculés sur les 60 dernières séances, jusqu’à J inclus. Le portefeuille P est reconstitué en appliquant les poids réellement détenus à la clôture J à ces 60 rendements. Chaque candidat i, de rendements Rᵢ, est testé séparément contre ce même portefeuille. On ajoute une position hypothétique financée par le disponible de poids w = 20 %, pour mesurer le risque à une taille identique pour tous. Le classement ne tient pas compte des exécutions du lendemain. Le moteur applique ensuite ses propres limites au montant réel de l’achat, souvent inférieur à 20 %.

| Test | Règle de priorité |
|---|---|
| T0 | Espérance nette décroissante. Reproduction exacte du portefeuille de référence. |
| T1 | E divisée par l’écart-type des rendements du titre. |
| T2 | E divisée par la variation de volatilité par unité de poids. Le dénominateur est [σ(P + wRᵢ) − σ(P)] / w. |
| T3 | Même principe en remplaçant σ par la racine de la moyenne des carrés des seuls déficits par rapport à zéro, les journées positives comptant pour zéro dans la moyenne sur 60 séances. |
| T4 | Moyenne à parts égales des rangs T0 et T2 sur le portefeuille de T4. Le meilleur rang moyen passe en premier. |

Si l’ajout d’un candidat d’espérance positive diminue ou ne modifie pas le risque, il passe en priorité dans le classement ajusté. Les égalités sont départagées par le rang T0. En cas d’historique incomplet du portefeuille ou du groupe du jour, le classement T0 est conservé pour tout ce groupe. Les poids sont figés pour une séance et les candidats ne sont pas reclassés à chaque exécution.

## Reproduction

Exécuter depuis la racine du dépôt `python -m scripts.research.us_b_marginal_20261213 T0` puis T1 à T4 dans des processus séparés. Les dossiers de résultats déjà créés sont protégés contre l’écrasement. Pour une nouvelle série, choisir un autre numéro de version de OUT. Une fois les cinq replays terminés, exécuter `python -m scripts.research.us_b_marginal_report_20261213`. Les historiques gelés, les modèles annuels et le portefeuille B reclassé sont requis.

[Simulateur](../../scripts/research/us_b_marginal_20261213.py) · [Contrôles et graphiques](../../scripts/research/us_b_marginal_report_20261213.py)
