# E131 — Méthode et reproduction

[Protocole](protocole.md) · [Paramètres de la commande](training_args.json) · [Liste des alertes de marché](alertes_marche.csv)

## Les trois comparaisons

Le lot actif `model-factory-20261227104347-f84316` a appris sur 1 788 titres jusqu’au 24 décembre 2026. Le nouveau lot `model-factory-20270101153028-5a75ad` a appris sur 1 626 titres jusqu’au 31 décembre. Pour les deux, l’historique d’entraînement commence en janvier 2020. Les contrôles E129 sont actifs sur les nouvelles données. Le protocole vérifie les écarts entre les contrats avant de calculer les scores.

1. Le modèle actif garde ses 179 places Oracle. Les variables de classement sont calculées sur sa population historique, puis les 162 codes écartés depuis E126 et E130 sortent avant la présélection.
2. Le témoin utilise les mêmes poids que le modèle actif et seulement 163 places. Il mesure la sensibilité à ce changement de taille.
3. Le candidat utilise les poids réentraînés et ses 163 places. Le comparer au témoin à 163 places mesure l’effet conjoint du nouveau lot, des corrections, de l’univers et de la période d’apprentissage. Cette comparaison ne sépare pas les causes au sein de ce groupe.

Le tableau [Décomposition des effets](effets.csv) mesure d’abord le changement de taille, puis le changement de lot. Les deux écarts en dollars s’additionnent. Les positions, le risque et les montants futurs dépendent des ordres passés. La décomposition pourrait donc changer si on modifiait les paramètres dans un autre ordre.

## Données et chronologie

- Les variables et les cours sont issus de la base locale après corrections. Les contrôles portent sur 251 séances 2026 pour les deux modèles, dont 240 signaux entre le 2 janvier et le 15 décembre. Le dernier achat possible est le 16 décembre. Onze séances sont réservées pour finir les opérations avant le 31 décembre, sans comptabiliser de cours futurs.
- Chaque prédiction utilise la dernière fenêtre Oracle disponible avant le signal et les modèles individuels annuels connus avant 2026. Pour le diagnostic Oracle hors entraînement, les deux classements sont aussi comparés sur les mêmes couples date-titre, avec la cible du candidat et un nombre fixe de 179 places pour cette mesure seulement. Les poids 2027 ne participent pas aux simulations.
- Oracle cherche les grands mouvements, hausses et baisses confondues. Le modèle individuel estime ensuite la probabilité LONG. Les dix premiers peuvent entrer avec une probabilité supérieure à 50 % et une AUC de calibration au moins égale à 0,50. Pour évaluer une sélection, les cibles incomplètes sont laissées vides. Les positions du simulateur sont suivies séparément.
- Chaque compte commence sans position. Les historiques d’indicateurs communs de fin 2025 sont conservés. Prix d’ouverture, minimum et clôture proviennent des mêmes séries corrigées pour les trois essais. Frais de 0,08 % par côté, actions entières, stop de 5 %, dividendes archivés lorsqu’ils sont disponibles. La valorisation finale est rapprochée du journal des opérations au centime.
- Les données intrajournalières sont partielles. Les deux simulations avec intrajournalier utilisent les archives E127 lorsqu’elles existent et que la première ouverture est à moins de 1,1 % du cours quotidien. Le reste est traité en journalier, notamment les 42 observations ATRO sur une autre échelle. Le scénario journalier mesure cette sensibilité. Les prix ajustés des splits peuvent changer le nombre d’actions entières accessible à l’époque.
- Les stratégies simulées emploient le moteur E127, avec les mêmes composants annexes historiques. Les signaux E26 et E33 issus des publications SEC sont neutralisés dès octobre selon le périmètre de l’archive. Les règles E74 ont historiquement 179 emplacements. Pour les deux essais à 163 places, les 16 emplacements vides ne peuvent générer aucune sélection. Le simulateur n’écrit rien dans les portefeuilles opérationnels.
- Pour chaque scénario, la simulation rééchantillonne 5 000 fois des blocs circulaires de 10, 20 et 40 rendements journaliers appariés de B29. Les bornes à 2,5 % et 97,5 % renseignent sur la variabilité de l’écart de rendement sous ces hypothèses. Elles ne couvrent ni le biais de survivance ni la recherche répétée sur les mêmes années.

## Reproduction avec les deux lots présents

Les archives de recherche et les données de marché restent nécessaires. Le répertoire de transfert suffit pour disposer du modèle de prédiction dans un projet compatible. Il ne contient pas les données de cette expérience.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m scripts.research.us_e131_data snapshot
if ($LASTEXITCODE) { throw "Échec de la lecture" }
& $python -m scripts.research.us_e131_data panel
if ($LASTEXITCODE) { throw "Échec du panel" }
foreach ($lot in @("reference", "temoin163", "candidat")) {
    & $python -m scripts.research.us_e131_data $lot
    if ($LASTEXITCODE) { throw "Échec du classement" }
    & $python -m scripts.research.us_e131_replay $lot all
    if ($LASTEXITCODE) { throw "Échec du rejeu" }
}
& $python -m scripts.research.us_e131_report technical
if ($LASTEXITCODE) { throw "Échec des contrôles" }
& $python -m scripts.research.us_e131_report
```

Utiliser le même instantané de données pour les reprises. Les fichiers intermédiaires dans `artifacts/research/us_e131` sont mis en cache. Les rendements et les replis des fichiers CSV sont des fractions. Les colonnes en points sont déjà multipliées par 100.
