# Les trajectoires auraient-elles aidé les expériences E1 à E12 ?

**Quatre écarts positifs sur douze.** Seule la comparaison sur la branche volatilité implicite d’E6 franchit le seuil statistique corrigé. Son historique est court et cette règle faisait déjà partie d’E6. Enlever l’information des deux premières séances dégrade le résultat sur cet échantillon.

Les expériences d’origine utilisaient déjà des historiques de durées différentes. Le [premier audit](../us_e13_trajectoires_20261223/audit_e1_e12.md) décrit leurs variables. Ce nouveau contrôle mesure l’effet d’un ajout précis ou du retrait d’une information temporelle. La colonne « récent » conserve les informations historiques de la stratégie de départ. Seul l’indicateur comparé change. Les méthodes et populations diffèrent selon les expériences. Il serait trompeur d’additionner les écarts.

## Changements mesurés

Unité des trois colonnes de résultat, points de base moyens par date de décision pour les résultats à échéance. 100 points de base valent un point de pourcentage. Les gains portent sur plusieurs séances et ne sont pas des gains quotidiens composables. Les signes indiquent le sens de l’écart entre l’information temporelle et le témoin récent.

| Étude et population | Dates | Récent | Historique | Écart |
|---|---:|---:|---:|---:|
| E1 · achats du consensus | 575 | 87,10 | 76,64 | −10,46 |
| E2 · effet de l’échange face à la conservation | 515 | −15,93 | −10,64 | +5,30 |
| E3 · achats de la variante avec événements | 575 | 41,35 | 33,92 | −7,43 |
| E4 · volatilité implicite et repli relatif | 39 | 73,75 | 88,58 | +14,83 |
| E5 · écart entre options d’achat et de vente | 24 | −21,65 | −52,72 | −31,07 |
| **E6 · branche volatilité implicite et repli** | **47** | **65,85** | **104,99** | **+39,14** |
| E7 · calibration partagée | 1 128 | −3,74 | −6,88 | −3,14 |
| E8 · régression relative | 1 128 | 50,48 | 48,79 | −1,69 |
| E9 · modèle hiérarchique | 1 128 | 18,29 | 22,51 | +4,22 |
| E10 · achats de la règle adaptative | 573 | 115,82 | 105,89 | −9,93 |
| E11 · achats du détecteur précoce | 573 | 116,48 | 106,75 | −9,73 |
| E12 · achats du détecteur de régimes | 571 | 115,45 | 106,32 | −9,13 |

[Table chiffrée, variantes sans ajout, résumés et tests](retour.csv) · [Protocole](protocole.md)

## Ce que les comparaisons signifient

- Pour **E1, E3 et E10 à E12**, conserver les positions clôturées du compte simulé à 4 000 USD et 8 pb, puis appliquer le coefficient de taille E13 fondé sur la journée récente ou sur les trajectoires ordonnées de 5, 10, 20 et 60 séances. Une cible réduite laisse une partie de la mise inutilisée. Le bénéfice net provient du journal des positions, rapporté à la mise initiale. Les dates vont de janvier 2022 à septembre 2026 selon les observations disponibles.
- Pour **E2**, accepter un échange exécutable quand le coefficient reste entier, sinon conserver la position en place avec un écart nul. Le gain est l’écart de valeur du compte entre échanger et conserver dix séances plus tard. Le résultat reste négatif dans les deux cas.
- Pour **E7 à E9**, appliquer les mêmes coefficients aux signaux retenus avec résultat disponible. Les séries sont reconstituées sur les mêmes candidats à partir des coefficients et des seuils annuels E13. Sur les 9 472 sélections B29 déjà connues, les trois jeux de coefficients sont reproduits exactement. E9 donne +22,51 pb contre +22,33 pb sans réduction et +28,85 pb avec les résumés. Cela n’établit aucun avantage propre à l’ordre des journées.
- Pour **E4 et la branche options d’E6**, conserver le repli à cinq séances et remplacer la moyenne sur trois séances de volatilité implicite par sa dernière valeur. Pour **E5**, comparer le dernier écart de volatilité implicite entre calls et puts à son évolution sur trois séances en gardant exactement les mêmes contrats et le classement de base. Les paniers contiennent vingt actions. Garder les dates où les deux paniers ont vingt rendements nets à dix séances disponibles. Les données proviennent de septembre à décembre 2026. La sélection sur couverture complète peut introduire un biais.
- Les contrôles gardent les décisions passées fixes ou recalculent deux classements pour les options. Il n’y a pas de nouvelle simulation des liquidités, substitutions, réinvestissements ou frais de transaction des douze stratégies. La taille moyenne peut différer. Le [rejeu E14](README.md) mesure séparément l’effet sur le portefeuille B29 complet.

## Jusqu’où croire le résultat E6 ?

Sur les 53 dates d’origine entre le 21 septembre et le 3 décembre 2026, 50 permettent la comparaison des signaux et 47 disposent des deux paniers complets. La moyenne à trois séances donne **+1,050 % contre +0,658 %** pour la dernière observation. Les paniers ont en moyenne 14,7 actions communes sur 20. Le panier sur trois séances devance le témoin 30 fois sur 47. L’avantage médian est de 0,262 point.

Le bootstrap circulaire sur 10 000 réplications et blocs de 10 séances donne p = 0,0004 avant correction et 0,0048 après correction de Holm des douze tests unilatéraux. Les autres comparaisons ne passent pas à 5 %. Les contrôles complémentaires donnent des écarts moyens positifs dans huit des dix séries décalées où les dates sont espacées de dix séances. Chaque série contient **seulement quatre ou cinq paniers**, et les séries partagent une grande partie de la même période. Ces 47 résultats ne constituent pas 47 observations indépendantes. Même en soustrayant la plus forte contribution individuelle, il reste 0,351 point d’écart moyen. Cela ne remplace pas une nouvelle période de validation.

La conclusion concerne la **moyenne** sur trois séances. Elle ne démontre ni l’intérêt d’une séquence ordonnée de cours, ni un gain du portefeuille fusionné E6. Le suivi existant peut servir à vérifier la stabilité du signal. Aucun paramètre de ce suivi n’a été modifié.

[Espacement de dix séances](diagnostic/e6_offsets.csv) · [Sensibilité aux longueurs de blocs](diagnostic/e6_blocks.csv) · [Contributions par titre](diagnostic/e6_contributions.csv)
