# E37 — Comparer chaque score LONG à son propre historique

**Décision du 26 décembre 2026 — garder la priorité B29 actuelle.** La combinaison du score brut et de sa rareté échoue aux deux tests. La rareté seule produit un résultat intéressant quand elle départage les titres déjà sélectionnés. Elle termine à 422 365 $ contre 380 035 $ pour B29, mais le recul maximal en séance passe de 23,34 % à 25,44 %. Le gain ne se confirme pas statistiquement et la protection recherchée début 2025 se dégrade.

![Capital et écart relatif dans le test de priorité](e37.png)

## Exemple réel du 2 décembre 2024

| Titre | Score LONG | Percentile sur les 126 séances précédentes | Sélection B29 | Sélection par rareté |
|---|---:|---:|---|---|
| USLM | 69,47 % | 52,38 | Oui | Non |
| NGVC | 57,86 % | 91,27 | Non | Oui |

Le score de NGVC est inhabituellement élevé pour son modèle. Celui d’USLM est proche du milieu de sa propre distribution malgré un niveau plus élevé. Un percentile de 91,27 mesure la place du score dans le passé du titre. Il ne donne pas une probabilité de gain de 91,27 %. Cet exemple illustre le remplacement de titres dans le premier test. Le graphique concerne le second test, qui conserve les sélections.

## 1. Changer les titres sélectionnés après Oracle

Le [protocole](protocole.md) fixe le nombre quotidien de titres retenus par B29. Pour reproduire la référence, on prend les dix meilleurs scores parmi les candidats Oracle notés, puis on exige une probabilité supérieure à 50 % et une AUC de calibration au moins égale à 0,50. Pour chaque expérience, les remplaçants respectent ces seuils, y compris les jours où le nombre de places est inférieur à dix. Les titres sans historique suffisant gardent leur place. Les décisions sont figées avant la lecture des résultats futurs.

Sur 1 190 dates de décision, 12 n’ont aucun LONG. Les cinq paniers principaux sont intégralement évaluables sur 1 157 dates et 9 262 sélections par règle. Exiger aussi un résultat pour chaque remplaçant possible conserve ces mêmes dates. La moyenne donne le même poids à chaque panier de la journée, sur dix séances de détention avec stop, échéance à l’ouverture de J+11 et frais de 0,08 % par côté. Ce rendement n’est pas un gain quotidien à capitaliser.

| Classement | Rendement moyen du panier | Titres gagnants | Gains ≥ 15 % | Remplacements |
|---|---:|---:|---:|---:|
| B29 actuel | +0,5174 % | 37,10 % | 823 | 0 |
| Rareté seule | +0,5184 % | 36,29 % | 834 | 2 835 |
| Trajectoire | +0,4010 % | 35,79 % | 790 | 2 915 |
| Accélération | +0,3529 % | 35,80 % | 774 | 3 207 |
| Score et rareté à parts égales | +0,4677 % | 36,54 % | 803 | 1 473 |

La rareté gagne environ **0,0011 point** avant arrondi malgré 2 835 substitutions. Elle conserve 586 des 823 grands gains initiaux. La combinaison principale est derrière B29 quatre années sur cinq. Sa moyenne reste inférieure en utilisant 63 séances (0,4448 %), 252 séances (0,4821 %) ou seulement les passages Oracle pour calculer le percentile (0,4582 %). En 2023, 821 candidats passent les deux seuils pour 820 places sur toute l’année. Le classement dispose donc de très peu de choix cette année-là. [Choix par titre](choices.csv) · [Paniers et sensibilités](baskets.csv) · [Détail par séance](daily.csv)

## 2. Changer seulement l’ordre des achats

Les archives P2/P4 contiennent les informations de gestion pour les titres B29 sélectionnés. Pour ce test, **chaque portefeuille conserve la liste LONG de B29**. La nouvelle règle modifie la priorité quand le pilote doit choisir entre plusieurs titres. Selon la méthode d’E19, le rang du pilote pèse trois parts et le nouveau rang deux parts, sur les places documentées uniquement. Les comptes ont leurs propres positions, exclusions, sorties, intérêts, dividendes et réinvestissements. Le témoin « score brut ajouté » applique cette même pondération au rang LONG initial.

Départ de 100 000 $ en 2021. Après l’amorçage commun, 93 717 $ à frais usuels et 89 112 $ à frais élevés le 3 janvier 2022. Les simulations couvrent les 1 190 séances du 4 janvier 2022 au 1er octobre 2026. La référence reproduit chaque clôture de B29 d’E36 à 0,000001 $ près aux deux tarifs. Les prix quotidiens suppléent certaines données intrajournalières incomplètes.

| Priorité parmi les LONG | Capital à 0,08 % | Recul maximal | Capital à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 actuel | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| Score brut ajouté | 187 648 $ | −39,25 % | 139 242 $ | −41,19 % |
| **Rareté seule** | **422 365 $** | −25,44 % | **312 239 $** | −26,90 % |
| Trajectoire | 267 162 $ | −24,31 % | 192 102 $ | −28,26 % |
| Accélération | 297 093 $ | −33,72 % | 217 502 $ | −36,86 % |
| Score et rareté | 256 750 $ | −30,96 % | 179 973 $ | −34,00 % |

La rareté modifie directement le choix du pilote sur 177 séances. Les positions et liquidités divergent ensuite. À frais usuels, 472 des 870 achats de ce compte correspondent à un achat de B29 à la même date sur le même titre. La rareté réalise 97 grands gains contre 95 pour B29. Seuls 45 grands gains sont communs. [Portefeuilles](portfolios.csv) · [Priorités du pilote](priority.csv) · [Achats communs](overlap.csv)

| Année | B29 | Priorité par rareté |
|---|---:|---:|
| 2022 | +32,50 % | +55,62 % |
| 2023 | +57,99 % | +39,38 % |
| 2024 | +49,62 % | +42,25 % |
| 2025 | +31,20 % | +57,64 % |
| 2026 au 1er octobre | −1,32 % | −7,34 % |

L’avantage annuel se limite à 2022 et 2025. En [contrôle exploratoire](diagnostic.md), seulement 2 des 99 permutations de priorité atteignent le capital de la rareté au tarif habituel, et une seule au tarif élevé. Leur médiane est de 289 718 $ à frais usuels. Ce résultat montre que la rareté fait mieux que la plupart des changements d’ordre aléatoires testés. Pour la comparaison directe à B29, le test sur les rendements journaliers appariés donne une probabilité unilatérale de 0,347 avant correction et de 1 après correction de Holm. Aucune des quatre variantes ne passe le seuil corrigé de 5 % sur 10 000 tirages de blocs de 20 séances. Même conclusion pour 10 et 40 séances. [Rendements annuels](annual.csv) · [Permutations](permutations.csv) · [Tests](tests.csv)

## 3. L’hiver 2024–2025 reste le point faible

| Sélections mensuelles | B29 | Rareté seule | Score et rareté |
|---|---:|---:|---:|
| Décembre 2024 | −0,86 % | −1,26 % | −1,59 % |
| Janvier 2025 | −1,90 % | −1,90 % | −1,90 % |
| Février 2025 | −3,73 % | −3,52 % | −3,46 % |
| Mars 2025 | −1,75 % | −2,71 % | −2,43 % |
| Avril 2025 | +4,26 % | +3,42 % | +3,87 % |

E37 exige vingt observations antérieures dans la même année et avec la même version du modèle. En janvier 2025, **aucune des 198 sélections n’en dispose**. La règle conserve donc intégralement les choix initiaux pendant l’un des mois d’inversion. Les scores de février aident un peu et ceux de mars détériorent les résultats.

Dans le test de priorité, du 27 novembre 2024 au 4 avril 2025, la perte du portefeuille passe de 20,43 % chez B29 à 23,35 % avec la rareté. Du 4 au 30 avril, la reprise atteint 12,95 % avec la rareté contre 14,24 % pour B29. Les positions des mois précédents continuent d’influencer les comptes même quand le classement du jour reste inchangé.

## 4. Historique reconstruit et limites

L’archive B29 fournit un score LONG uniquement lors des passages parmi les 179 candidats Oracle. Les modèles locaux vérifiés et les variables journalières d’E9 ont permis de recalculer 506 432 scores pour 2 593 groupes titre, année et version. L’historique est limité aux dates de l’année postérieures à la disponibilité de la version examinée. Les observations intermédiaires sont reconstruites hors ligne. Leur exactitude ne peut pas être contrôlée directement hors Oracle.

Parmi les 156 216 scores comparables à l’archive, deux divergent de plus de 10⁻⁸, CLDX le 31 mars 2023 et HZO le 27 août 2024. Les deux valeurs sont exclues de l’historique. Aucun des deux scores archivés ne dépasse 50 %. La cause exacte des écarts reste indéterminée. [Contrôle de reconstruction](reconstruction.csv)

Le percentile utilise les 126 séances précédentes au maximum et donne un demi-poids aux égalités. Pour comparer les variantes sur les mêmes titres, on exige également quinze clôtures consécutives, regroupées en trois moyennes de cinq séances. La trajectoire correspond à la dernière moyenne moins la première. L’accélération mesure la variation entre les deux progressions successives. La combinaison fait la moyenne des rangs normalisés du score brut et de la rareté parmi les admissibles documentés. Les règles disposent d’un historique suffisant pour 8 701 des 9 472 sélections B29, soit 91,9 %.

**Suite proposée.** Évaluer une transition entre versions annuelles en comparant des rangs calculés séparément sous chaque version. Examiner les vingt premières séances de chaque année et la conservation des grands gagnants. Les données de cet historique ont déjà servi à d’autres expériences. Aucune activation dans le batch, les portefeuilles virtuels ou l’IHM.

[Décision et empreintes des fichiers](manifest.json). Courbes, opérations et scores dans `artifacts/research/us_e37_scores/20261226-v1`. Reproduction depuis la racine du projet avec les archives locales.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e37_scores
.\.venv\Scripts\python.exe -m scripts.research.us_e37_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e37_permutations
.\.venv\Scripts\python.exe -m scripts.research.us_e37_review
.\.venv\Scripts\python.exe -m pytest -o addopts= --no-cov -q tests/test_us_e37_scores.py
~~~
