# E115 · Pourquoi les demi-achats aident E33 en 2026 et pénalisent E74-B5

**E114-A mérite un compte virtuel d’observation séparé, avec E33 comme témoin.** La réduction semble bien placée par rapport à une baisse uniforme du budget. Sa supériorité sur E33 à plein budget reste incertaine et dépend de 2026. La [validation à 31](../us_e110_robustesse_20261230/validation_31.md) est déjà scellée. Conserver cette cohorte intacte et mesurer tout nouveau compte à partir de sa propre première clôture commune avec les témoins. Aucune activation dans cette étude.

![Avantage sur une année glissante et effet mécanique annuel des demi-achats](stabilite.png)

## Ce que signifient les deux graphiques

En haut, chaque point compare le rendement des deux comptes sur les 252 séances précédentes. Au-dessus de zéro, le compte qui réduit certains achats a gagné davantage ou perdu moins que sa stratégie d’origine. La courbe peut commencer seulement après un an d’historique.

En bas, on conserve toutes les transactions de la stratégie d’origine et on divise par deux leur résultat net si le signal demandait un demi-achat. Une perte de 100 $ devient une perte de 50 $, soit 50 $ économisés. Un gain de 100 $ devient un gain de 50 $, soit 50 $ abandonnés. Cette estimation proportionnelle isole l’effet direct. Le [rejeu E114](../us_e114_correlation_20261231/README.md) tient aussi compte du capital disponible, des actions entières, des protections et des ordres qui changent au fil du temps.

## 1. Le résultat d’E114-A dépend de l’année 2026

| Étape du rejeu à 5 000 $ | E33 | E114-A | Avance d’E114-A |
|:--|--:|--:|--:|
| Fin 2024 | 11 443 $ | 10 549 $ | −894 $ |
| Fin 2025 | 17 197 $ | 16 386 $ | −812 $ |
| Fin du rejeu 2026 | 16 952 $ | 18 872 $ | +1 920 $ |

Les écarts sont calculés avant arrondi. Le rendement du compte continu en 2026 atteint +15,17 % avec la règle contre −1,43 % pour E33. Les entrées s’arrêtent le 19 octobre après la sélection du 16. Les dernières positions sont liquidées au plus tard le 2 novembre. Les semaines suivantes, en espèces, sont exclues des fenêtres et du calcul d’incertitude.

| Variante | Fenêtres de 252 séances gagnées contre l’original | Contre l’original jusqu’à fin 2025 | Contre l’étalon fixe sur toute la période |
|:--|--:|--:|--:|
| A · E33 | 53,1 % | 43,3 % | 86,6 % |
| B · E37 | 57,1 % | 48,2 % | 79,9 % |
| C · E74-B5 | 58,0 % | 65,0 % | 75,7 % |
| D · E105-B | 64,3 % | 63,2 % | 89,2 % |

Ces 1 213 fenêtres se recouvrent fortement. Ce sont des fréquences historiques, sans interprétation comme probabilité de réussite future. L’étalon fixe a été choisi dans E114 uniquement selon l’exposition moyenne. Dans le cas A, le budget fixe représente 78 % du montant prévu et mobilise en moyenne 44,66 % du capital contre 44,48 % pour la règle variable. Face à cet étalon, A gagne déjà 83,7 % des fenêtres terminées avant 2026.

En retirant les rendements de 2026, le capital d’E114-A est inférieur de 4,7 % à celui d’E33. Le retrait de chacune des cinq autres années, une à la fois, laisse A devant. Cette suppression arithmétique de rendements ne rejoue pas les ordres. Le véritable rejeu arrêté fin 2025 donne les soldes présentés ci-dessus.

## 2. Un même signal a touché des achats très différents

Les chiffres ci-dessous concernent uniquement les entrées de 2026 auxquelles la règle aurait appliqué un demi-budget. Les montants sont les profits ou pertes nets des stratégies d’origine sur ces entrées.

| Entrées de 2026 | E33 | E74-B5 |
|:--|--:|--:|
| Achats concernés | 88 | 80 |
| Part gagnante | 22,7 % | 32,5 % |
| Même titre, même ouverture pour les deux stratégies | 21 achats, −1 900 $ | 21 achats, −1 420 $ |
| Autres entrées | 67 achats, −2 926 $ | 59 achats, +3 241 $ |
| Résultat des entrées concernées | **−4 825 $** | **+1 821 $** |
| Effet estimé d’une réduction de moitié | **+2 413 $** | **−911 $** |

Les deux stratégies ont perdu sur les achats communs. L’écart apparaît dans leurs achats distincts. Même en limitant la comparaison aux jours où toutes deux ont acheté, les titres différents ont perdu 1 814 $ chez E33 et gagné 2 576 $ chez E74-B5.

**Vérification complémentaire après lecture des résultats.** L’indicateur de corrélation observe les candidats du Top 10 B29. Tous les achats concernés d’E33 en font partie. Chez E74-B5, les 56 achats dans cette liste ont perdu 98 $ au total. Les 24 achats en dehors ont gagné 1 920 $, dont 958 $ pour TSEM le 11 mars. Les demi-achats ont donc réduit la participation à quelques grands gagnants que l’indicateur n’observait pas directement. Ces mêmes catégories ont eu des résultats différents avant 2026. Les 60 achats hors liste de 2021 à 2025 ont perdu 519 $. Une exemption systématique des titres hors liste serait prématurée.

Les cinq symboles dont la réduction a le plus aidé E33 en 2026 n’expliquent pas tout. Une fois leurs contributions retirées, l’effet mécanique reste positif de 1 056 $. À l’inverse, en retirant chez E74-B5 les cinq symboles pour lesquels la réduction a coûté le plus, cet effet passe de −911 $ à +467 $. Ces retraits servent à mesurer la concentration et ne constituent pas une règle de sélection.

## 3. Ce que la réduction explique réellement

| Variation en dollars sur l’ensemble de la période | E114-A face à E33 | E114-C face à E74-B5 |
|:--|--:|--:|
| Effet direct des demi-achats de 2021 à 2025 | −606 $ | +578 $ |
| Effet direct des demi-achats de 2026 | +2 413 $ | −911 $ |
| Effet direct total | +1 807 $ | −333 $ |
| Solde des différences de trajectoire | +113 $ | +838 $ |
| Écart réel entre comptes | **+1 920 $** | **+505 $** |

Le solde inclut les réinvestissements, les différences d’exécution, les protections propres aux comptes et les opérations non communes. Les transactions sont regroupées par date d’entrée alors que les performances annuelles mesurent les soldes en clôture. Les opérations à cheval sur le Nouvel An peuvent produire des écarts entre ces deux lectures.

Sur 5 000 calendriers décalés aléatoirement à l’intérieur de chaque année, seulement 3 font au moins aussi bien que le calendrier réel d’E114-A pour l’effet mécanique normalisé. Avant 2026, 54 sur 5 000 font au moins aussi bien. Cela explique comment une réduction peut coûter 606 $ avant 2026 tout en restant plus favorable qu’une réduction placée au hasard. Pour E114-C en 2026, 71,7 % des calendriers décalés font au moins aussi bien. Chaque simulation conserve les transactions d’origine et décale les décisions sur les dates disposant d’une mesure. Elle additionne les contributions rapportées au capital de la veille. Ce contrôle descriptif n’intègre aucun réinvestissement et ne valide pas une stratégie alternative.

## 4. La corrélation mesure aussi le renouvellement des candidats

Sur 1 454 clôtures, 1 317 ont une mesure utilisable, dont 639 réductions. Entre deux clôtures consécutives avec mesure, la décision change 128 fois sur 1 305, soit 9,8 %. Le signal peut rester stable plusieurs jours sans offrir le même avantage chaque année.

Pour isoler l’effet des changements de titres, on reprend à chaque date la liste du soir et on recalcule ce qu’aurait été la corrélation de **ces mêmes titres** sur les 25 séances précédentes, clôture du jour incluse. On utilise les mêmes dates valides et les 60 rendements disponibles à chaque clôture. Les deux calculs donnent la même direction dans 63,1 % des 1 294 cas comparables et seulement 51,8 % en 2026. En 2026, la différence liée au changement de composition dépasse en amplitude la variation à liste constante dans 83,4 % des cas. C’est une décomposition descriptive. La liste du soir a été choisie ce soir-là et ne pouvait pas servir à passer des ordres les jours précédents.

## 5. Confiance à accorder aux résultats

Le rééchantillonnage apparié par blocs de 60 séances donne à E114-A un écart de croissance logarithmique annualisée de +1,85 point face à E33. L’intervalle à 95 % va de −3,54 à +7,26 points. Face à l’étalon fixe, l’écart est de +6,08 points et l’intervalle à 95 % va de +1,44 à +10,70 points. Après correction pour les huit comparaisons, tous les intervalles comprennent zéro. Les études antérieures sur cette période ne sont pas corrigées par ce calcul.

**Décision proposée.** Observer E114-A à titre exploratoire, face à E33 et à un budget fixe de 78 %, sur les mêmes dates et avec le même capital de départ. Le classement à 31 reste inchangé. Pour E116, la piste la plus directement liée aux résultats serait de comparer la corrélation du Top 10 B29 à celle des candidats propres à E74-B5, en gardant tous les paramètres et le calendrier identiques.

## Reproduire et vérifier

Les données proviennent des archives locales E113 et E114. Leurs limites de couverture, d’univers reconstitué et de dividendes partiels demeurent. Les CSV expriment les rendements en fractions décimales. Dans la table d’attribution, « absent » indique les jours sans mesure et « normal » les jours à budget normal avec mesure.

[Protocole](protocole.md) · [Stabilité](stabilite.csv) · [Fenêtres glissantes](fenetres.csv) · [Retrait d’une année](annees_retirees.csv) · [Effets sur les achats](attribution.csv) · [Transactions appariées](positions.csv) · [Concentration](concentration.csv) · [Décalages](decalages.csv) · [Signal](signal.csv) · [Composition](composition.csv) · [Top 10](top10.csv) · [Détail des entrées](perimetre.csv) · [Séances communes](memes_seances.csv) · [Empreintes](manifest.json)

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e115_stabilite
.\.venv\Scripts\python.exe -m scripts.research.us_e115_rapport
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_us_e115_stabilite.py
```
