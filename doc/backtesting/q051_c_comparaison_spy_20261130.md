# Comparaison du profil C avec Q051 TOP10 et SPY

Le profil C termine presque au même capital que le témoin Q051 TOP10, avec un drawdown aux clôtures nettement inférieur. Il affiche six périodes annuelles positives dans cette simulation, dont une année 2026 partielle. Ce constat est historique : les années ont déjà été explorées et la résistance aux coûts fait l'objet de deux replays supplémentaires.

## Capital et drawdown comparables

Du 1er janvier 2021 au 1er octobre 2026, 4 000 USD au départ, sans remise à zéro annuelle. Les trois drawdowns ci-dessous sont calculés aux clôtures.

| Cas | Capital final | Rendement | DD aux clôtures |
| --- | ---: | ---: | ---: |
| C Vol25/20 avec priorité à la reprise | 12 028,49 USD | +200,71 % | −22,43 % |
| Q051 TOP10 témoin | 12 061,85 USD | +201,55 % | −40,29 % |
| SPY achat et conservation | 8 142,50 USD | +103,56 % | −25,36 % |

Les frais d'exécution sont inclus dans les deux stratégies. SPY est une référence de prix sans dividendes ni frais : il ne s'agit pas de son rendement total dividendes réinvestis. Le DD intraday de C publié dans les autres comparaisons est de −23,77 % ; il ne doit pas être confondu avec son DD aux clôtures de −22,43 %.

![C témoin et SPY](../../artifacts/research/us_q051_c_review/20261130-v1/c-temoin-spy.png)

## Régularité annuelle

Les rendements sont ceux des portions annuelles d'un même compte continu, avec les modèles annuels prévus, sans redémarrage du capital.

| Année | C | Témoin | SPY prix seul |
| --- | ---: | ---: | ---: |
| 2021 | +18,00 % | +8,45 % | +26,55 % |
| 2022 | +7,55 % | −2,13 % | −19,48 % |
| 2023 | +43,33 % | +83,23 % | +24,29 % |
| 2024 | +14,01 % | +34,14 % | +23,30 % |
| 2025 | +9,20 % | +35,38 % | +16,35 % |
| 2026 au 1er octobre | +32,80 % | −14,61 % | +12,04 % |

C gagne pendant les six périodes, contre quatre pour le témoin. Il dépasse SPY pendant trois des six périodes, et non chaque année. Ces six observations ne constituent pas six essais indépendants ni six années de validation nouvelle.

## Concentration des résultats

C compte 1 452 trades clôturés sur 346 symboles distincts. Leurs gains positifs nets de frais totalisent 42 012,14 USD ; les trades perdants totalisent −34 098,57 USD. Le bénéfice net des trades clôturés est donc de 7 913,57 USD. Les positions encore ouvertes apportent environ 114,92 USD supplémentaires, frais d'entrée compris, avant le financement cumulé négligeable.

Deux dénominateurs différents doivent être distingués :

- Les dix meilleurs trades représentent 13,19 % du total des gains des trades gagnants, mais 70,04 % du bénéfice net après les pertes. Le meilleur trade seul représente 2,04 % des gains gagnants et 10,85 % du bénéfice net clôturé.
- Les dix symboles aux meilleurs résultats nets apportent 87,44 % du bénéfice net clôturé. Les cinq premiers en apportent 52,78 %. Le premier, YPF, apporte 999,56 USD, soit 12,63 % du bénéfice net clôturé.

La stratégie ne repose donc pas sur un seul trade exceptionnel, mais conserve une dépendance matérielle aux meilleurs gagnants. Les parts calculées sur le bénéfice net sont plus élevées parce que les pertes compensent une grande partie des gains. Chez le témoin, les dix meilleurs symboles apportent 115,82 % du bénéfice net clôturé : les autres symboles, pris ensemble, perdent. C améliore ce diagnostic sans supprimer le risque de concentration.

Il ne s'agit pas d'une simulation supprimant après coup ces gagnants : aucune occasion historique n'a été retirée. Les quantités et possibilités de réinvestissement changeraient dans un véritable nouveau replay.

## Sensibilité aux coûts

Le coût forfaitaire effectif du replay de référence est de huit points de base par côté, soit 0,08 % à chaque achat ou vente. Ce forfait remplace les anciens champs de coûts du simulateur ; les frais et le slippage ne sont pas ajoutés une deuxième fois.

Une première sensibilité purement comptable, en gardant exactement les mêmes exécutions et quantités, donne pour C :

| Coût par côté | Capital après surcoût à transactions figées | Rendement correspondant |
| --- | ---: | ---: |
| 8 pb | 12 028,49 USD | +200,71 % |
| 12 pb | 11 186,83 USD | +179,67 % |
| 16 pb | 10 345,17 USD | +158,63 % |

Ces deux derniers rendements ne sont pas ceux de backtests complets. Deux replays ont été lancés en parallèle avec 12 et 16 points de base par côté afin de recalculer réellement le cash disponible, les quantités entières et le budget de volatilité. Le pilote à 12 points de base a validé que seul le coût d'exécution change dans la configuration. Les autres paramètres, les signaux et les états de C restent identiques. Les ordres exécutés peuvent ensuite différer parce que le capital disponible change.

Suivi : `F:/projets/artifacts/research/us_q051_c_review/20261130-v1/cost-replays/progress.json`. À la fin : `comparison.csv`, `results.md`, validations et inscription dans l'historique IHM, dans ce même répertoire.

## Limites de la qualification

Cette analyse confirme une meilleure régularité annuelle et un meilleur compromis rendement/DD que le témoin dans les simulations étudiées. Elle ne démontre pas une supériorité future ni un classement définitif devant tous les profils. Univers rétrospectif, sélection et règles choisies après de nombreux essais, couverture intraday partielle, repli OHLC et conversions simplifiées restent les principales réserves. Les frais stressés sont encore un forfait, sans reproduction complète de l'impact de marché, de la latence et des files d'attente.

Aucun modèle n'a été réentraîné, aucun réglage de production ou ordre broker n'a été modifié.

Archives : `F:/projets/artifacts/research/us_q051_c_review/20261130-v1`. Scripts reproductibles : `scripts/research/review_q051_c_20261130.py` et `scripts/research/stress_q051_c_costs_20261130.py`. Le premier produit les courbes et l'audit descriptif ; le second rejoue les deux coûts complets.
