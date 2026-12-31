# E111-A · Peut-on anticiper la perte de fiabilité du classement LONG ?

**Garder le Top 10 comme témoin.** Le classement en tête sur les 20 dernières séances apporte un petit avantage moyen sur les 20 suivantes, mais cet avantage varie selon l’année et le choix des dates. La période de 60 séances ne confirme pas le résultat. Les alertes collectives déclenchent trop de fausses alertes pour justifier une coupure automatique. Aucun changement de modèle, d’ordre, de portefeuille ou de suivi E110.

![Évolution des résultats arrivés à échéance et avantage futur du classement en tête](e111.png)

## Ce que l’on pouvait savoir en 2026

Le 1er juin, quand E33, E28-E26 et P2 ont culminé, la moyenne sur 20 séances était encore positive pour les trois classements. **Le 12 juin**, les trois repassent sous zéro. Les résultats les plus récents utilisables à cet instant sont ceux des signaux du 28 mai. Le diagnostic sur 60 séances passe sous zéro pour les trois le 30 juillet. Les zones roses du graphique représentent les dates où les trois moyennes à 20 séances sont négatives.

| Clôture de décision | Top 10 LONG | Rangs combinés | B5 avec pente | Rangs LONG 11 à 20 |
|:--|--:|--:|--:|--:|
| 20 mars | −1,55 % | −1,54 % | −1,79 % | −1,02 % |
| 1er juin | +1,80 % | +1,71 % | +1,63 % | −1,48 % |
| 30 juin | −0,50 % | +0,52 % | +0,94 % | +2,45 % |
| 17 août | +0,35 % | +0,25 % | +1,17 % | +2,23 % |
| 30 septembre | −1,93 % | −2,15 % | −2,25 % | −2,13 % |

Ces chiffres mesurent le rendement net moyen **par signal théorique à dix séances**, avec des résultats connus à la date indiquée. Chaque séance pèse autant, puis chaque titre à l’intérieur de sa sélection. Les positions se chevauchent. Additionner ces chiffres ne donne pas une performance de portefeuille.

## Test de la persistance

Tous les 20 jours de Bourse, identifier le meilleur des trois classements sur les résultats déjà disponibles, puis mesurer son rendement moyen sur les 20 dates de signal suivantes. Le premier signal de cette nouvelle période est celui de la clôture du jour, exécutable le lendemain. Les périodes commencent en janvier 2024. Le protocole est identique sur les deux fenêtres.

| Résultat du test | Historique de 20 séances | Historique de 60 séances |
|:--|--:|--:|
| Périodes évaluables | 33 | 34 |
| Classement désigné | +0,754 % | +0,510 % |
| Top 10 maintenu | +0,634 % | +0,602 % |
| Rangs combinés maintenus | +0,611 % | +0,576 % |
| B5 maintenu | +0,697 % | +0,652 % |
| **Écart moyen face au Top 10** | **+0,120 point** | **−0,092 point** |
| Fourchette indicative à 95 % | −0,044 à +0,300 point | −0,294 à +0,087 point |
| Mieux / égalité / moins bien | 12 / 12 / 9 | 7 / 15 / 12 |
| Départs donnant un écart moyen positif | 16 sur 20 | 2 sur 20 |

La période du 25 juin 2024 manque à la fenêtre courte. Trop de données manquent autour de la division du titre NVDA. Sur les 33 périodes communes, l’écart de la fenêtre longue reste négatif à −0,084 point. Les égalités correspondent au maintien du Top 10.

- Sur 20 séances, le gain moyen atteint +0,157 point en 2024, −0,020 point en 2025 et +0,292 point sur les périodes 2026 mesurées. En retirant la meilleure période, celle du 27 mars 2026, l’écart moyen global passe de +0,120 à +0,074 point.
- En décalant la première décision de 0 à 19 séances, l’écart moyen à 20 séances va de −0,036 à +0,151 point. Ces décalages se recouvrent. Conserver les titres mesurables sur les journées incomplètes donne +0,091 point à 20 séances et −0,122 point à 60 séances.
- La direction de l’écart B5 contre le Top 10 se maintient dans seulement 17 périodes sur 33 à 20 séances et 10 sur 34 à 60 séances. Pour les rangs 11 à 20 contre 1 à 10, elle se maintient dans 16 cas sur 32 et 19 sur 31. Il manque parfois assez de candidats pour calculer le comparatif.
- Les deux fourchettes à 95 % contiennent zéro. Le rééchantillonnage par blocs de trois périodes tient partiellement compte des dépendances temporelles. Il ne corrige ni le choix rétrospectif des stratégies ni la multiplicité des expériences menées sur cet historique.

## Peut-on réduire le risque quand tout passe sous zéro ?

Une alerte se déclenche si les trois classements affichent simultanément un rendement moyen négatif au début d’une période de test. Elle est confirmée si les trois affichent également une moyenne négative sur les 20 dates de signal suivantes.

| Observation | 20 séances | 60 séances |
|:--|--:|--:|
| Alertes déclenchées | 11 | 9 |
| Alertes confirmées | 3 | 5 |
| Périodes négatives pour les trois | 13 | 14 |
| Rendement futur moyen du Top 10 après alerte | +1,14 % | +0,71 % |
| Rendement futur moyen du Top 10 sans alerte | +0,38 % | +0,56 % |

**Le risque de manquer le rebond est réel.** Le 27 mars 2026, les trois historiques courts sont négatifs. Sur les 20 dates suivantes, le Top 10 rapporte en moyenne +3,97 % par signal et B5 +5,54 %. Le 24 juin, une alerte semblable précède au contraire environ −2,50 % sur chacun de ces deux classements. La comparaison porte sur les périodes programmées, et non sur chaque jour coloré du graphique.

## Ce que les titres écartés nous apprennent

| Année de signal | Top 10 | Rangs combinés | B5 | Titres ajoutés par B5 | Titres remplacés par B5 |
|:--|--:|--:|--:|--:|--:|
| 2024 | +0,68 % | +0,64 % | +0,71 % | +0,17 % | +0,23 % |
| 2025 | +0,77 % | +0,63 % | +0,65 % | +0,53 % | +1,10 % |
| 2026 jusqu’au 30 septembre | +0,29 % | +0,42 % | +0,54 % | +0,35 % | −0,44 % |

Les colonnes d’ajouts et de retraits utilisent uniquement les séances où il y a échange de titres. Le nombre d’échanges et le poids dans la sélection varient chaque jour. En 2026, les 509 ajouts de B5 gagnent moins souvent que les 509 titres remplacés (28,3 % contre 35,3 % en moyenne par séance), mais leur gain moyen vaut 2,77 fois leur perte moyenne, contre 1,61 pour les titres remplacés. Un suivi limité au pourcentage de réussites aurait donc mal interprété l’avantage de B5.

Sur les trois premiers trimestres 2026, le score moyen du Top 10 est de 62,8 % pour 33,7 % de positions théoriques gagnantes. Le rendement reste positif grâce à l’amplitude des gains. Au troisième trimestre seul, les trois méthodes perdent en moyenne par signal, de −0,98 % pour le Top 10 à −1,14 % pour B5 et −1,32 % pour les rangs combinés. Ce décalage entre score et fréquence observée justifie de contrôler séparément la calibration, le classement et la rentabilité. Il ne démontre pas à lui seul une inversion du modèle.

## Contrôle du pilote et des portefeuilles à 5 000 $

Le [test de calendrier](calendrier.csv) appelle les fonctions de prévision du projet avec un seul emplacement, un titre détenu, un nouveau candidat, un prix constant et aucune sortie sur stop. Le calcul du score et la récupération de l’état sont simulés. Le moteur de règlement et les fonctions de prévision sont ceux de l’application.

| Ancienneté du titre à la clôture | Place libre à la prochaine ouverture | Prévision B29 | Prévision E74 |
|:--|:--|:--|:--|
| 8 séances | Non | Non | Oui |
| 9 séances | Oui | Oui | Non |

Dans [e74.py](../../../service/q051_paper/e74.py), `guide` ajoute une unité à l’indice avant d’appeler [pilot.forecast](../../../service/q051_paper/pilot.py), qui ajoute à son tour une unité pour prévoir l’ouverture suivante. Le [moteur](../../../backtesting/winner_pilot_book.py) vend quand l’ancienneté est exactement égale à dix. E74 peut donc anticiper une place une séance trop tôt, puis la manquer quand elle se libère. Ce décalage porte sur le choix des achats proposés et ne fournit aucun cours futur.

Les [rejeux de contrôle existants](../us_virtual30_2021_2026/analyse_e74_b5.md) permettent d’isoler la convention de calendrier. Les soldes suivants emploient le même calendrier de prévision J+1, 5 000 $ au départ en 2021, actions entières, 0,08 % de frais par côté et protection mixte identique.

| Classement fixe à calendrier commun | 2024 | 2025 | 2026 partiel | Solde final depuis 2021 |
|:--|--:|--:|--:|--:|
| Top 10, témoin B29 | +37,44 % | +44,04 % | −8,73 % | 13 455 $ |
| LONG et Oracle sans pente | +37,86 % | +29,47 % | −0,91 % | 13 204 $ |
| B5 avec pente | +27,91 % | +9,15 % | +19,54 % | 12 417 $ |

Avec sa convention d’origine, E74-B5 atteignait +34,63 % en 2026 et 11 815 $ sur la période complète. L’écart de 15,09 points en 2026 inclut toutes les différences d’achats et de capital accumulées depuis 2021. Le témoin B29 utilise la même sélection initiale qu’E33 mais une autre règle de taille. Les comptes ont des signaux jusqu’au 16 octobre puis liquident les positions restantes. Le diagnostic théorique s’arrête au 30 septembre pour disposer de résultats comparables. Les tests de classement adaptatif ci-dessus ne sont pas un rejeu de portefeuille adaptatif.

## Décision pour la suite

**Ne pas automatiser la bascule ni une mise en espèces.** Pour E111-B, commencer par isoler le calendrier J+1 dans un rejeu indépendant, conserver les trois témoins fixes, puis comparer une seule règle définie à l’avance sur 20 séances avec les mêmes frais, arrondis, positions existantes et limites de trésorerie. Mesurer les pertes évitées et les gains manqués. Réserver la validation finale à des séances nouvelles. Aucun seuil choisi sur la baisse de juin. Toute correction du pilote en service devra préserver la traçabilité des versions et des observations E110.

## Sources et vérifications

Sur 1 442 séances, 1 425 contiennent des candidats et 18 sont exclues à maturité pour données incomplètes. Le diagnostic conserve 16 147 observations titre–date sur 16 483. Les journées absentes ne sont pas remplacées par un rendement nul. En 2021, 2022 et 2023, les rangs 11 à 20 ne représentent respectivement que 1, 53 et 1 observations admissibles. Les tests d’anticipation se concentrent donc sur 2024–2026. Le changement de génération des modèles et les limites des [archives du backtest](../us_virtual30_2021_2026/README.md) restent applicables.

- [Protocole](protocole.md) · [Script](../../../scripts/research/us_e111_fiabilite.py) · [Tests](../../../tests/test_us_e111_fiabilite.py) · [Empreintes des données et du code](manifest.json)
- [Candidats et décisions théoriques](candidats.csv) · [Trajectoires quotidiennes à maturité](trajectoires.csv) · [Résultats annuels](annuel.csv) · [Trimestres](trimestres.csv)
- [Périodes de test](periodes.csv) · [Décalages des dates](sensibilite.csv) · [Journées partiellement renseignées](partiel.csv) · [Portefeuilles à calendrier commun](portefeuilles_J1.csv)

Les CSV utilisent des fractions décimales pour les rendements. La colonne `net` du fichier des candidats appartient à l’évaluation ultérieure du signal. Elle ne devient utilisable qu’à la date `maturity`. Dans le fichier des périodes, les colonnes `passe_` déterminent le classement choisi et les colonnes `futur_` servent uniquement à l’évaluation.
