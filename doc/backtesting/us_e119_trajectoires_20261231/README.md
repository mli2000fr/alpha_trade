# E119 · Quand faut-il réduire les achats d’E116-A ?

**Aucune des quatre trajectoires de marché ne distingue de façon stable les réductions utiles des réductions coûteuses.** Les années 2022 et 2025 ont surtout en commun un grand nombre de réductions utiles. En 2026, les occasions manquées ont pesé bien plus que les pertes évitées. Conserver E116-A en recherche, sans filtre supplémentaire. Les 32 comptes de validation prospective restent inchangés.

![Effet moyen du demi-budget et comparaison des contextes](comparaison.png)

## Ce qui a changé en 2026

Pour chaque journée, deux comptes identiques à la clôture J appliquent à l’ouverture suivante soit le budget prévu, soit la moitié. On mesure onze séances plus tard l’écart de rendement du portefeuille entier, en points de pourcentage. Une valeur positive favorise le demi-budget.

| Année d’entrée | Réductions | Utiles | Coûteuses | Sans effet | Effet moyen à onze séances | Gain de protection moyen | Effet sur le solde final dans E118 |
|:--|--:|--:|--:|--:|--:|--:|--:|
| 2021 | 58 | 32 | 19 | 7 | +0,027 pt | +0,324 pt | +371 $ |
| 2022 | 79 | 51 | 19 | 9 | +0,057 pt | +0,478 pt | +1 025 $ |
| 2023 | 47 | 23 | 16 | 8 | −0,082 pt | +0,321 pt | −677 $ |
| 2024 | 89 | 43 | 28 | 18 | −0,046 pt | +0,223 pt | +73 $ |
| 2025 | 79 | 48 | 19 | 12 | +0,044 pt | +0,286 pt | +769 $ |
| 2026 | 54 | 22 | 18 | 14 | −0,141 pt | +0,297 pt | −1 505 $ |

Sur les 406 décisions de réduction, 219 améliorent le rendement de **0,490 point en moyenne**. Les 119 qui le dégradent coûtent **0,952 point en moyenne**. Pour les 68 restantes, les deux courbes sont identiques pendant toute la fenêtre. La moyenne générale est de −0,015 point. La baisse maximale depuis un sommet de clôture sur les onze séances est moins marquée de 0,320 point en moyenne.

En 2026, les 22 décisions utiles apportent en moyenne 0,612 point chacune. Les 18 décisions coûteuses font perdre en moyenne 1,171 point chacune. En 2022, on comptait 51 décisions utiles pour 19 coûteuses, en 2025 48 pour 19. La fréquence des bons choix a alors suffi à compenser leur plus faible amplitude.

La dernière colonne reprend les six simulations continues d’[E118](../us_e118_protection_20261231/README.md) qui désactivent toutes les réductions d’une année et mesurent le solde au 30 décembre 2026. Les autres colonnes d’E119 isolent une seule journée à la fois sur un horizon court. Les fenêtres se recouvrent, les positions interagissent et le capital disponible varie. Il serait incorrect d’additionner les effets ou de les multiplier par le solde pour retrouver la dernière colonne. En 2024, les deux méthodes donnent même des signes différents.

### Exemple de juin 2026

| Ouverture | Propositions du jour | Clôture de mesure | Rendement à plein budget | Rendement à demi-budget | Écart |
|:--|:--|:--|--:|--:|--:|
| 2 juin | AORT, KLAC | 16 juin | +4,71 % | +1,83 % | −2,89 pts |
| 4 juin | FUTU, GTM, VSEC, ZS | 18 juin | +2,34 % | +3,90 % | +1,56 pt |
| 9 juin | FUTU, W | 24 juin | +6,78 % | +3,96 % | −2,82 pts |

Exemples choisis après calcul pour illustrer les deux sens de l’effet. Les symboles sont des propositions. Les rendements incluent l’ensemble du compte et les ajustements ultérieurs. Ces écarts calculés avant arrondi ne permettent pas d’attribuer un résultat à un titre individuel.

### Contrôle complémentaire décidé après observation des résultats

Sur les 54 journées de réduction de 2026, l’écart moyen de rendement à onze séances de −0,141 point se décompose en −0,169 point sur les achats du jour et +0,028 point sur le reste du compte. Les gains réduits sur les achats initiaux expliquent donc l’essentiel du coût moyen. Le calcul utilise les gains nets des positions ouvertes ce jour-là, divisés par le capital à la clôture précédente. Le reste est calculé par différence.

Les trois journées les plus coûteuses représentent 39,8 % de la somme des effets négatifs isolés de 2026. Les principaux gains manqués concernent GLW le 28 avril (371 $), KLAC le 2 juin (402 $) et W le 9 juin (293 $). Le 2 juin, seule KLAC a été achetée parmi les deux propositions. Ces montants comparent des positions achetées depuis le même état initial et ne doivent pas être additionnés pour estimer un gain de portefeuille.

Trois simulations continues supplémentaires rétablissent le budget normal à des dates choisies après coup. Les achats, les liquidités et les protections sont recalculés jusqu’au 30 décembre 2026.

| Réductions neutralisées | Effet moyen isolé des journées restantes | Solde final | Écart avec A |
|:--|--:|--:|--:|
| Aucune | −0,141 pt | 12 783 $ | 0 $ |
| Trois plus coûteuses | +0,015 pt | 13 815 $ | +1 033 $ |
| Trois plus utiles | −0,228 pt | 12 166 $ | −617 $ |
| Les six | −0,068 pt | 13 244 $ | +461 $ |

Les écarts sont calculés avant arrondi. Le signe de la moyenne change si on écarte uniquement les trois plus grosses occasions manquées, mais reste négatif si on retire aussi les trois meilleures décisions. Les journées extrêmes pèsent donc beaucoup. Rien ici ne permet de les reconnaître à l’avance. Les 55 courbes communes au contrôle et au rejeu initial concordent à 0,0000001 $ près.

[Détail des 54 journées](attribution_2026.csv) · [Gains nets par titre](titres_2026.csv) · [Simulations complémentaires](sensibilite_2026.csv)

## E119-A, B et C · Quatre trajectoires examinées séparément

À chaque clôture, comparer les cinq séances récentes aux vingt précédentes. La tendance correspond au rendement quotidien moyen du SPY. La participation est la proportion moyenne de titres du marché finissant en hausse chaque jour. La volatilité mesure les fluctuations des rendements du SPY dans le temps. La dispersion mesure à quel point les rendements des différents titres s’écartent les uns des autres au cours d’une même séance.

Le tableau donne la différence entre l’effet moyen du demi-budget lorsque le contexte indiqué est présent et son effet les autres jours, parmi les 406 réductions. Un écart positif indique qu’il a été plus utile de réduire dans ce contexte. Les dernières colonnes comparent la réduction de la baisse maximale. Toutes les valeurs sont en points de pourcentage.

| Contexte | Jours | Écart de rendement | Intervalle à 95 % | Écart de protection | Intervalle à 95 % |
|:--|--:|--:|:--|--:|:--|
| A · Tendance du SPY en baisse | 225 | −0,035 | [−0,172 à +0,114] | +0,078 | [−0,007 à +0,158] |
| B · Moins de titres en hausse | 234 | −0,024 | [−0,175 à +0,129] | +0,031 | [−0,065 à +0,120] |
| C1 · Volatilité en hausse | 126 | +0,011 | [−0,157 à +0,172] | +0,016 | [−0,064 à +0,093] |
| C2 · Dispersion en hausse | 185 | +0,003 | [−0,163 à +0,160] | −0,002 | [−0,081 à +0,077] |

Tous les intervalles comprennent zéro. Chaque écart de rendement change de signe au moins une fois lorsqu’on retire successivement une année. En particulier, une dispersion en hausse est associée à un avantage relatif de +0,367 point en 2025 et à un désavantage de −0,326 point en 2026. La tendance du SPY se dégrade lors de 67 % des réductions de 2022, 49 % de celles de 2025 et 52 % de celles de 2026. Ces données ne permettent pas d’isoler une explication commune fiable.

### Le signal de corrélation apporte-t-il quelque chose ?

Sur les 392 jours où E116-A gardait le budget normal avec un signal disponible, une division par deux aurait coûté en moyenne 0,095 point et atténué la baisse de 0,330 point. Sur les 58 jours sans signal, elle aurait coûté 0,064 point et atténué la baisse de 0,329 point. Les réductions prévues par E116-A coûtent donc moins en moyenne, avec un niveau de protection voisin. Les jours concernés diffèrent aussi par leurs propositions et l’état du portefeuille.

La comparaison des écarts entre les 406 jours réduits et les 392 jours normaux est publiée sous le nom `interaction`. Ses intervalles comprennent tous zéro pour le rendement comme pour la protection. Les quatre trajectoires ne fournissent pas de critère solide pour modifier la règle d’E116-A.

## Méthode et contrôles

- [Protocole avant calcul](protocole.md). Un compte E116-A de référence et 856 variantes où l’on inverse uniquement le budget d’une journée. Même pilote B5, mêmes décisions suivantes de corrélation, quantités entières, frais de 0,08 % par côté, protections et cash recalculés. Le compte de référence reproduit les 1 505 clôtures d’E116 à 0,0000001 $ près. Chaque variante reproduit toutes les clôtures précédant son intervention.
- Calcul à la clôture J avant l’achat de J+1. Mesure à la clôture de J+11, séance de la sortie prévue après dix séances de détention. Les achats ultérieurs restent valorisés au cours de clôture, y compris ceux encore ouverts.
- Les 1 454 clôtures du 4 janvier 2021 au 16 octobre 2026 disposent des quatre séries. Entre 1 744 et 1 788 titres par jour, hors SPY, EXPI et SATS. Les rendements de prix sont ajustés des divisions reconnues par le moteur. Les données manquantes et variations absolues de 80 % ou plus sont exclues. Dernière ouverture analysée le 19 octobre 2026, dernière mesure le 2 novembre.
- Intervalles descriptifs calculés par 5 000 rééchantillonnages de blocs circulaires de 20 séances du calendrier complet, jours sans proposition compris. Les observations voisines peuvent se recouvrir. Ces intervalles n’effacent ni les effets des recherches antérieures ni les limites de l’[univers reconstitué et des archives partielles](../us_virtual30_2021_2026/README.md). Ils ne constituent pas une validation prospective.

[Marché](marche.csv) · [856 décisions](decisions.csv) · [Groupes](groupes.csv) · [Années](annees.csv) · [Comparaison](comparaison.csv) · [Détail annuel et retraits](stabilite.csv) · [Empreintes](manifest.json)

Les CSV expriment les rendements et les différences en fractions décimales. Dans le fichier marché, les colonnes sans suffixe sont orientées pour qu’une valeur positive corresponde au contexte du tableau. Les colonnes `_5` et `_20` contiennent les mesures brutes. Depuis la racine du projet, avec les archives E116, E118 et les données du rejeu initial, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e119_trajectoires
.\.venv\Scripts\python.exe -m scripts.research.us_e119_attribution
.\.venv\Scripts\python.exe -m scripts.research.us_e119_rapport
.\.venv\Scripts\python.exe -m pytest -o addopts= -q tests/test_us_e116_b5.py tests/test_us_e117_hasard.py tests/test_us_e118_protection.py tests/test_us_e119_trajectoires.py
```
