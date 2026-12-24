# E9 — Apprendre sur plusieurs actions avec 29 indicateurs

**Décision du 23 décembre 2026 — conserver B29.** Le modèle hiérarchique atteint +0,231 % de gain moyen contre +0,460 % pour B29, à 8 points de base de frais par côté. Il devance B29 deux années sur cinq. Sa personnalisation améliore la moyenne face au modèle commun, mais seulement grâce à 2023. Aucun concurrent ne remplit les conditions du [protocole](protocole.md) pour passer au rejeu de portefeuille. Aucun changement de production.

## 1. Ce qui a été testé

E7 ajustait le score final. Ici, tous les jours d’entraînement admissibles des 1 790 titres archivés contribuent à l’apprentissage des relations entre les 29 indicateurs et la probabilité d’un achat gagnant, y compris les jours sans sélection Oracle. Le panel contient **4 483 044 lignes**, dont 4 461 617 avec résultat exploitable. Les observations se recouvrent sur dix séances et les titres partagent des chocs de marché. Ce nombre ne représente donc pas autant d’expériences indépendantes.

- **B29** est le LightGBM par action archivé, avec sa calibration locale.
- **Commun** utilise les mêmes 29 indicateurs et une seule régression régularisée pour tous les titres.
- **Hiérarchique** estime conjointement cette régression et trois ajustements propres à chaque action, sur la variation du cours à cinq séances, le rapport des volatilités à 20 et 60 séances et la force relative face au marché à 20 séances. Avec peu de données, la régularisation limite les ajustements. Un titre inédit reçoit uniquement la partie commune.
- **Individuel** entraîne une régression séparée par action. Ce contrôle aide à distinguer les effets du partage et du changement de famille de modèle. Il utilise la normalisation commune. Sans exemple, il reprend la fréquence générale.

Les trois régressions estiment une probabilité linéaire bornée entre zéro et un. Les années 2022 à 2026 partielle sont prévues l’une après l’autre. L’apprentissage sur sept années civiles au maximum ne reçoit que les résultats échus avant le 1er janvier, de 2 356 882 lignes pour 2022 à 3 021 047 pour 2026. Le résultat d’un stop précoce reste indisponible jusqu’à J+11. [Détail des entraînements](folds.csv).

## 2. À nombre de choix égal après Oracle

Chaque jour, les concurrents reprennent le nombre K de titres effectivement retenus par B29. Ils classent les candidats du TOP179 ayant un score B29 et une AUC de calibration au moins égale à 0,50. L’achat fictif se fait à l’ouverture J+1. Sortie à −5 % si le stop est touché, au prix d’ouverture si celui-ci est inférieur au stop lors du premier franchissement, sinon à l’ouverture J+11. Chaque date reçoit le même poids après calcul du gain moyen des K titres. Les résultats se chevauchent et ne sont ni cumulables ni des rendements de portefeuille.

| Méthode | Gain moyen à 0,08 % par côté | À 0,18 % | Gagnants | Stops | Gains nets ≥ 15 % |
|---|---:|---:|---:|---:|---:|
| B29 | **+0,460 %** | **+0,259 %** | 36,57 % | 5 188 | 788 |
| Commun | +0,105 % | −0,095 % | 35,75 % | 5 204 | 652 |
| Hiérarchique | +0,231 % | +0,031 % | 34,54 % | 5 315 | 671 |
| Individuel | −0,122 % | −0,322 % | 32,33 % | 5 514 | 674 |

Sur 8 951 choix par méthode, le modèle hiérarchique retient 1 141 des mêmes titres aux mêmes dates que B29. Il réalise 127 stops supplémentaires et trouve 117 grandes hausses de moins au total. Il partage 104 des 788 grandes hausses de B29 et en trouve donc 567 différentes. Cette complémentarité descriptive ne démontre aucun avantage à combiner les listes.

Sur les 1 190 dates de prévision, 12 sans achat et 63 comportant au moins un panier incomplet restent hors de la moyenne. Les **1 115 dates** communes dépendent des méthodes évaluées, ce qui explique les petits écarts avec E7 et E8. Sur les 1 082 dates où tous les candidats admissibles sont observés, B29 obtient +0,479 % et la version hiérarchique +0,259 %. En donnant le même poids à chaque signal individuel au lieu de chaque journée, B29 atteint +0,518 %, le modèle commun +0,129 % et le hiérarchique +0,122 %.

| Année de signal | B29 | Commun | Hiérarchique | Individuel |
|---|---:|---:|---:|---:|
| 2022 | −0,266 % | +0,010 % | −0,161 % | −1,645 % |
| 2023 | +0,869 % | +0,355 % | +1,467 % | +1,390 % |
| 2024 | +0,557 % | +0,168 % | −0,025 % | −0,195 % |
| 2025 | +0,616 % | +0,126 % | +0,031 % | +0,369 % |
| 2026 partielle | +0,586 % | −0,227 % | −0,242 % | −0,599 % |

La personnalisation ajoute 0,126 point de gain moyen au modèle commun sur l’ensemble des dates. **2023 est la seule année favorable face au commun.** En retirant cette année pour comprendre la sensibilité du résultat, le hiérarchique tombe à −0,087 % contre +0,041 % pour le commun. Aucune supériorité face à B29 après correction de Holm aux trois tailles de blocs. [Résultats détaillés](results.csv) · [Tests par blocs](bootstrap.csv).

## 3. Baisse et rebond de 2025

| Période | B29 | Commun | Hiérarchique | Individuel |
|---|---:|---:|---:|---:|
| Janvier | −1,90 % | +1,34 % | +0,41 % | −0,22 % |
| Février | −3,73 % | −4,01 % | −3,26 % | −3,15 % |
| Mars | −1,75 % | −2,45 % | −3,19 % | −2,30 % |
| Premier trimestre | −2,43 % | −1,68 % | −2,01 % | −1,88 % |
| Deuxième trimestre | +2,73 % | +1,73 % | +1,65 % | +3,20 % |

Le modèle hiérarchique réduit les pertes en janvier et février. Il retombe derrière B29 dès mars et manque une partie du rebond suivant. Sur les 596 choix du premier trimestre, il trouve 132 gagnants contre 122 pour B29. Au deuxième trimestre, 265 contre 297 sur 589 choix. Cet épisode était connu avant l’expérience.

## 4. Qu’apprend-on sur les titres avec peu d’historique ?

Les cinq groupes de transfert sont définis par symbole. Pour prédire chaque groupe, tout son historique est exclu des coefficients et de la normalisation. Le titre n’a donc aucun ajustement local. Le test porte sur l’étage directionnel après Oracle. Dans le tableau, la colonne « historique » mesure le nombre de résultats du titre disponibles avant exclusion. Un titre peut changer de catégorie selon l’année.

**Erreur de probabilité de Brier, plus petit est meilleur.** Première référence prévue, fréquence globale de réussite de toutes les actions d’entraînement hors groupe. Deuxième référence ajoutée après le calcul, fréquence quotidienne moyenne sur les seuls candidats Oracle antérieurs depuis 2021, hors groupe et avec résultats échus. Ce contrôle exploratoire vérifie si le transfert ajoute de l’information après la sélection Oracle.

| Historique du titre | Observations | Fréquence générale | Commun sans le titre | Hiérarchique sans le titre | Fréquence Oracle hors groupe |
|---|---:|---:|---:|---:|---:|
| 0–251 | 9 742 | 0,23689 | 0,21644 | 0,21659 | **0,21137** |
| 252–755 | 27 624 | 0,23694 | 0,22216 | 0,22225 | **0,21821** |
| 756–1 259 | 30 897 | 0,23648 | 0,21971 | 0,21989 | **0,21679** |
| 1 260 et plus | 134 345 | 0,23828 | 0,22680 | 0,22684 | **0,22585** |
| Ensemble | 202 608 | 0,23764 | 0,22400 | 0,22410 | **0,22211** |

Les 37 366 observations de moins de 756 exemples concernent 130 symboles distincts. Aucune ne possède de score B29 dans la comparaison. Les modèles communs peuvent donc fournir une estimation sur une population supplémentaire, mais la fréquence historique des candidats Oracle reste meilleure pour estimer les probabilités. Ce témoin quasi constant ne permet pas à lui seul de classer les actions.

Sur les 149 281 observations qualifiées également couvertes par B29, l’erreur vaut 0,23671 pour B29, 0,22605 pour le commun et 0,22779 pour le hiérarchique avec effets locaux. La meilleure estimation de fréquence dans le groupe ne garantit pas de meilleurs achats en tête du classement. [Brier par historique](brier.csv) · [Contrôle supplémentaire](diagnostic_transfert.csv).

## 5. Vérifications et limites

Les archives de prix sont locales et contiennent notamment d’anciennes barres EODHD et des corrections SIP. Aucun appel fournisseur. Sur 213 010 lignes du TOP179, E9 peut en évaluer 211 603, dont toutes les 156 216 lignes avec score B29. Sur les 202 608 gains journaliers qualifiés d’E3, les résultats reconstruits concordent à moins de 10⁻¹⁰. Les classements restent fixés avant exclusion des résultats manquants.

L’univers archivé, les corrections de prix et les périodes déjà explorées limitent la portée des résultats. Les scores B29 sont ceux des modèles historiques. Les nouvelles régressions utilisent une série longue de variables recalculées et un paramétrage fixe. La différence avec le LightGBM local ne peut pas être attribuée à la seule quantité de données. Le protocole ne valide ni une inversion automatique du signal ni un remplacement du modèle du batch.

Pour reproduire depuis la racine avec les archives disponibles, le premier module reconstruit les 72 lots. Les deux suivants calculent l’expérience et le diagnostic supplémentaire. Les modèles sont enregistrés uniquement dans le répertoire de recherche.

```powershell
& .\.venv\Scripts\python.exe -m scripts.research.us_e9_panel
& .\.venv\Scripts\python.exe -m scripts.research.us_e9_hierarchy
& .\.venv\Scripts\python.exe -m scripts.research.us_e9_transfer_check
```

[Données](../../../scripts/research/us_e9_panel.py) · [Estimation](../../../scripts/research/us_e9_hierarchy.py) · [Comparaisons](../../../scripts/research/us_e9_report.py) · [Transfert](../../../scripts/research/us_e9_transfer_check.py) · [Tests](../../../tests/test_us_e9_hierarchy.py) · [Manifeste du calcul principal](manifest.json)
