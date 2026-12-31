# E119 · Diagnostic avant calcul

Question issue d’[E118](../us_e118_protection_20261231/README.md) : les réductions d’E116-A ont-elles un effet différent selon la trajectoire du marché à la clôture de la décision ? Conserver intégralement les règles et les ordres de référence. Aucun entraînement, aucune optimisation des fenêtres et aucune activation.

## Comparer deux montants pour une seule journée

Rejouer les 856 journées de propositions depuis le même historique à 5 000 $ et 0,08 % de frais par côté. Pour chaque journée, opposer le compte original au même compte où le seul changement est l’inversion de la taille des nouveaux achats de cette journée, entre plein et demi-budget. Conserver toutes les décisions de corrélation suivantes, les protections et exécutions étant recalculées sur chaque trajectoire.

À partir de la clôture J, mesurer à J+11, soit la clôture de la séance de sortie prévue après dix séances de détention, la différence de rendement du compte réduit moins le compte normal. Comparer aussi les baisses maximales de clôture sur le même intervalle, sommet initial compris. Un écart positif favorise le demi-budget. Inclure les journées sans effet et les achats non exécutés. Les périodes se chevauchent et ne s’additionnent pas.

L’analyse principale porte sur les 406 décisions de réduction. Comparer séparément les 392 jours à budget normal avec trajectoire et les 58 jours sans signal. Afficher les résultats annuels par année d’entrée et rapprocher les conclusions des neutralisations annuelles continues d’E118.

## Quatre trajectoires disponibles le soir de J

Comparer les cinq dernières séances aux vingt précédentes, sans recouvrement, en reprenant les fenêtres d’E116. Un contexte défavorable est défini avant calcul pour chaque série.

- A · Tendance. Rendement quotidien moyen du SPY en diminution.
- B · Participation. Moyenne quotidienne de la part de titres en hausse en diminution.
- C1 · Volatilité. Écart type des rendements quotidiens du SPY en augmentation.
- C2 · Dispersion. Moyenne de l’écart type quotidien entre les rendements des titres en augmentation.

Les écarts types utilisent le diviseur n. Les égalités sont classées dans les autres jours. Rendements de clôture ajustés des divisions selon le moteur E116. Univers historique reconstitué de 1 788 titres hors SPY, EXPI et SATS. Exclure les rendements manquants et les variations absolues de 80 % ou plus comme dans E116. Contrôler les effectifs par jour.

Pour chaque contexte, comparer l’effet moyen du demi-budget les jours défavorables aux autres jours. Publier les écarts par année et en retirant successivement chaque année. Estimer des intervalles descriptifs à 95 % par 5 000 tirages de blocs de 20 séances consécutives du calendrier complet des décisions, graine 119. Examiner la différence avec les jours de signal normal pour distinguer une fragilité générale du marché d’une particularité des réductions. Les quatre séries sont examinées séparément. Pas de combinaison, de recherche de seuil ou de règle sélectionnée sur ces années.
