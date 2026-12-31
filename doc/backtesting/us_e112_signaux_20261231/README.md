# E112 · Peut-on repérer les mauvaises sélections LONG plus tôt ?

**Aucune des huit alertes ne justifie de freiner les achats selon les critères définis avant le calcul.** Les résultats à une, trois et cinq séances réagissent vite, mais ils signalent aussi des rebonds. Une piste ressort en sens inverse de l’hypothèse initiale. Lorsque les titres sélectionnés évoluent davantage ensemble, les nouveaux paniers ont en moyenne de meilleurs résultats dans cinq années sur six.

![Écart de résultat selon l’alerte et détail annuel pour la corrélation](comparaison.png)

## Ce que l’on compare

Le soir de chaque sélection, on compare les cinq dernières séances aux vingt précédentes. Par exemple, pour mesurer la corrélation, on calcule chaque soir à quel point les cours des candidats ont évolué ensemble sur les 60 dernières séances. Une alerte D se déclenche si cette corrélation moyenne monte. La composition de la sélection peut changer chaque soir. Le signal reflète donc aussi le choix des titres.

On évalue ensuite le **nouveau** panier Top 10 présélectionné ce soir-là. Chaque titre éligible a le même poids. L’achat théorique se fait le lendemain à l’ouverture, avec stop de 5 %, frais de 0,08 % par côté et sortie au plus tard à l’ouverture de J+11. Les paniers successifs peuvent contenir les mêmes titres. Leurs rendements se chevauchent et ne s’additionnent pas. Il n’y a ici ni solde de départ ni limite à cinq positions comme dans le [rejeu E111-B](../us_e111b_adaptatif_20261231/README.md).

Sur 1 442 séances du 4 janvier 2021 au 30 septembre 2026, 17 n’ont aucun candidat éligible et 18 ont un résultat incomplet parmi les vingt premiers rangs éligibles. Il reste 1 407 paniers évaluables selon les conventions d’[E111-A](../us_e111_fiabilite_20261231/README.md). Les fenêtres minimales et les indicateurs indisponibles réduisent encore les effectifs propres à chaque ligne. Les jours non évaluables restent dans le calendrier des indicateurs.

## Comparaison des huit alertes

Un écart négatif indiquerait que les nouveaux paniers ont moins bien réussi après l’alerte. La dernière colonne mesure la réduction relative de l’erreur quadratique de prévision, en ajoutant l’alerte à un modèle simple qui connaît déjà la tendance récente du SPY et les résultats arrivés à échéance. Une valeur négative signifie que la prévision se dégrade.

| Déclencheur | Jours avec / sans | Net avec | Net sans | Écart en points | Écart 2026 | Réduction d’erreur |
|:--|--:|--:|--:|--:|--:|--:|
| A · Moins de scores LONG au-dessus de 50 % | 619 / 646 | +0,34 % | −0,12 % | +0,46 | −0,56 | −0,17 % |
| B · Rangs 1–10 et 11–20 plus proches | 640 / 625 | +0,06 % | +0,16 % | −0,10 | +0,21 | −1,12 % |
| C · Moindre accord Oracle et Per Symbol | 586 / 679 | +0,16 % | +0,06 % | +0,10 | −0,04 | −0,39 % |
| D · Concentration sectorielle en hausse | 578 / 619 | +0,69 % | −0,08 % | +0,76 | +1,26 | −1,42 % |
| **D · Corrélation en hausse** | **673 / 612** | **+0,76 %** | **−0,48 %** | **+1,23** | **+1,63** | **+1,12 %** |
| E · Dégradation à 1 séance | 703 / 668 | +0,35 % | −0,06 % | +0,40 | +1,24 | −0,93 % |
| E · Dégradation à 3 séances | 735 / 636 | +0,57 % | −0,31 % | +0,88 | −0,06 | −0,59 % |
| E · Dégradation à 5 séances | 733 / 637 | +0,49 % | −0,24 % | +0,73 | +0,20 | −0,87 % |

Les écarts sont calculés avant arrondi. Le témoin à J+11, fondé sur la moyenne négative des vingt dernières séances de résultats échus, donne +0,07 % contre +0,19 %, un écart de −0,12 point. Son intervalle à 95 % va de −0,97 à +0,82 point.

## Juin 2026 · Pourquoi une alerte rapide peut coûter cher

Le 1er juin, aucune des trois alertes E n’est active. Le **2 juin**, elles se déclenchent ensemble, alors que le bilan des résultats échus est encore à +1,50 %. Cette moyenne devient négative le **12 juin**, huit séances plus tard. Il était donc possible de repérer une inflexion plus tôt dans cet épisode.

| Sélection | Alerte 1 / 3 / 5 séances | Moyenne échue ce soir-là | Résultat ultérieur du nouveau panier |
|:--|:--|--:|--:|
| 1er juin | Non / Non / Non | +1,80 % | −4,50 % |
| 2 juin | Oui / Oui / Oui | +1,50 % | −5,19 % |
| 4 juin | Non / Oui / Oui | +2,29 % | −6,74 % |
| 9 juin | Oui / Oui / Oui | +1,56 % | **+12,71 %** |
| 12 juin | Non / Oui / Oui | −0,71 % | Incomplet |

Le 9 juin, réduire systématiquement les achats aurait aussi réduit la participation à un fort rebond. Sur les six années, les paniers suivant l’alerte à cinq séances ont un résultat moyen supérieur dans chacune des années. L’incertitude reste importante et la prévision annuelle ne s’améliore à aucun des trois horizons E. Les trois horizons comparent des cohortes différentes, sélectionnées respectivement un, trois et cinq jours de marché auparavant.

## D · Ce qui explique l’écart observé

Quand la corrélation augmente, **51,9 %** des nouveaux paniers perdent de l’argent, contre **61,8 %** les autres jours évaluables. Les paniers gagnants gagnent davantage en moyenne (+5,33 % contre +3,89 %). Les perdants perdent aussi un peu plus (−3,49 % contre −3,18 %). Une corrélation croissante n’empêche donc pas les pertes. En 2021, les deux groupes sont déficitaires.

L’écart de +1,23 point a un intervalle à 95 % de +0,45 à +2,00 points. Avec correction pour les huit tests, l’intervalle estimé va de **+0,14 à +2,28 points**. L’ajout de ce signal réduit de 1,12 % l’erreur quadratique sur 1 065 prévisions annuelles successives de 2022 à 2026. L’erreur augmente en 2022 et diminue les quatre années suivantes. Ce pourcentage mesure la précision du modèle et ne représente aucun gain de portefeuille.

Les contrôles exploratoires suivants ont été réalisés après lecture des résultats, sans modifier la règle initiale.

- L’écart atteint +1,17 point sur 2021–2025 et +1,63 point en 2026 jusqu’à septembre.
- Il reste à +1,13 point en bornant les rendements de chaque panier à ±10 %, et à +1,45 point quand les dix places du panier théorique sont remplies.
- Sur les mêmes dates, le SPY affiche lui-même un écart de +0,17 point entre les deux groupes. Après soustraction du rendement du SPY, il reste +1,06 point. La comparaison SPY utilise les mêmes ouvertures sans stop ni frais. Elle ne neutralise pas les différences de sensibilité au marché.

**Décision de recherche.** Conserver la corrélation comme piste exploratoire. Son signe a surpris et la période a déjà servi à de multiples études. Les intervalles par blocs corrigent les huit tests d’E112 seulement. Pour E113, figer une seule règle et rejouer le Top 10 B29 avec 5 000 $, cinq places et frais, en réduisant de moitié les nouveaux achats lorsque la corrélation ne progresse pas. Garder la taille normale si le signal manque. Comparer au témoin intégral et à une réduction constante à exposition comparable, puis mesurer les pertes maximales et les grands gagnants manqués. Une période prospective indépendante resterait nécessaire. Aucun changement de production, de portefeuille virtuel ou d’E110.

## Sources et limites

- A couvre 2 265 104 scores reconstitués, soit 1 438 à 1 719 titres par séance avant Oracle. Les modèles annuels gelés utilisent les caractéristiques historiques du rejeu. Sur 181 040 scores comparables, 179 104 diffèrent de moins de 0,00001. Les 30 668 valeurs de 2026 sont identiques. Les 1 936 écarts plus importants des années précédentes peuvent être substantiels individuellement. Remplacer tous les scores communs par les archives ne modifie aucune alerte A comparable. La reconstitution des autres titres reste une approximation.
- B et C utilisent directement les scores archivés dans la présélection Oracle avant les seuils LONG et qualité. C rapproche les rangs de priorité Oracle et les scores LONG. Oracle classe le potentiel de mouvement, sans donner à lui seul la direction. Les premières fenêtres de chaque millésime A, B et C sont écartées. Les résultats sans cette coupure figurent dans le contrôle de sensibilité.
- D utilise onze ETF sectoriels, avec historique 2020–2022 lu dans la base locale et 2023–2026 repris des archives. Aucun appel fournisseur. L’affectation estimée ne constitue pas un historique officiel de secteurs. La corrélation directe entre titres ne dépend pas de cette affectation.
- E utilise les cours d’ouverture, plus bas et clôture de la simulation historique, avec prise en compte des fractionnements et des gaps au stop. L’indicateur de chaque panier est calculé sans vérifier son résultat futur. Les résultats finaux suivent les conventions archivées d’E111. Les limites de l’[univers historique reconstitué](../us_virtual30_2021_2026/README.md), des ajustements de cours et des dividendes subsistent.

## Reproduction et données

Depuis la racine du dépôt, avec les archives du rejeu et les modèles annuels présents, exécuter les modules suivants dans l’environnement du projet. Les deux premiers reconstruisent les caches locaux. Le second nécessite un accès en lecture au MySQL local.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e112_univers
.\.venv\Scripts\python.exe -m scripts.research.us_e112_etf
.\.venv\Scripts\python.exe -m scripts.research.us_e112_signaux
.\.venv\Scripts\python.exe -m scripts.research.us_e112_rapport
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_us_e112_signaux.py
```

[Protocole](protocole.md) · [Bilan](bilan.csv) · [Par année](annees.csv) · [Données quotidiennes](quotidien.csv) · [Prévisions](previsions.csv) · [Univers](univers.csv) · [Sensibilité](sensibilite.csv) · [Contrôles exploratoires](exploration.csv) · [Empreintes](manifest.json)

Les CSV expriment les rendements en fractions décimales. Dans le fichier quotidien, les colonnes `flag_` valent 1 si l’alerte est active, 0 si elle est inactive et restent vides si elle est indisponible. `net` est le résultat futur connu à `maturity`. Dans le tableau de prévision, `base` et `ajout` sont les sommes des erreurs au carré sur les mêmes dates pour chaque comparaison.

