# E127 · Méthode et reproduction locale

## Données

Le [protocole](protocole.md) et la [commande archivée](training_args.json) définissent le lot candidat. Le lancement Model Factory enregistre un nouveau lot dans MySQL et dans `artifacts/models`. Les scripts de recherche ci-dessous ne publient ni prédiction SQL, ni sélection PAPER, ni ordre. Ils utilisent les identifiants déjà entraînés. La vérification compare les deux protocoles après retrait des seules différences de lot, de répertoire, de date de fin, d’univers et de révision du contrôle E126.

- Les deux chaînes reçoivent les mêmes variables d’inférence issues de la base corrigée. L’Oracle de référence calcule les rangs de ses variables sur 1 788 titres, le candidat sur 1 786. DD et MLI sont ensuite exclus avant le classement des 179 candidats des deux côtés. Le même seuil de 93 % est appliqué séparément aux deux univers complets. Il s’agit du contrôle historique. En exploitation PAPER, la liste des titres actifs et négociables peut être différente.
- Les prédictions Oracle retenues chaque jour viennent de la dernière fenêtre dont l’entraînement et la validation étaient déjà disponibles. Les huit fenêtres de test archivées fournissent en outre un contrôle spécifique à Oracle. Sur les clés communes titre-date, les deux scores archivés sont évalués face à une même cible recalculée par le lot corrigé. Les variables de ces prédictions archivées restent celles de leurs entraînements respectifs. Cette comparaison inclut des années sans modèles LONG communs.
- Les modèles par titre de 2026 emploient 29 variables. Les LONG sont classés par probabilité dans la sélection Oracle. Seuls les dix premiers peuvent entrer avec une probabilité supérieure à 50 % et une AUC de calibration au moins égale à 0,50. Les candidats rejetés au seuil ne sont pas remplacés. Tous les modèles concernés doivent être connus avant la séance. Les poids de 2027 ne participent jamais à la comparaison historique.
- Les rendements des sélections LONG suivent une entrée à l’ouverture suivante, un stop à −5 %, une sortie au plus tard à l’ouverture de la onzième séance et 0,08 % de frais par côté. Le changement de fournisseur invalide les cibles dont la fenêtre passe d’une source à l’autre. Les taux de réussite sont calculés sur les cibles disponibles. Ils ne représentent pas les rendements des portefeuilles.
- Les règles des [30 comptes d’origine](../us_virtual30_2021_2026/README.md) sont complétées par E113 et E114-A selon le [rejeu E126](../us_e126_audit_20261231/README.md). Les composants de recherche annexes, dont E80 et E83, sont identiques dans les deux bras. E53 garde les anciennes pondérations d’espérance et P2 du protocole hybride. Les scores E26, E33, E37, E42 et E43 sont recalculés pour la nouvelle sélection de chaque lot. E42 et E43 ne reçoivent que les résultats déjà arrivés à échéance.
- La période commune de 2021 à 2025 conserve les sélections historiques disponibles à l’époque, vérifiées sur les 32 courbes E126. Les historiques d’indicateurs sont conservés dans le scénario de nouveau départ. Les comptes y sont créés au 2 janvier 2026, sans avoirs hérités. Les autres scénarios commencent le 4 janvier 2021. Aucun apport ultérieur. Les opérations utilisent des actions entières. Les pilotes théoriques à 100 000 USD ne financent aucun achat.
- Le calendrier est celui de SPY. Les prix d’exécution et les dividendes reprennent les archives du rejeu initial, avec des historiques de dividendes limités. Les cours après la dernière sélection sont complétés par les nouvelles données. Les séries de NVDA en unités historiques et les facteurs de fractionnement explicites du moteur de rejeu sont conservés pour les exécutions. Par ailleurs, les entrées de l’apprentissage corrigé sont contrôlées directement dans les fichiers du nouveau lot.
- À défaut de données intrajournalières archivées, le simulateur traite les franchissements des stops sur les prix journaliers. Le scénario journalier applique ce traitement à tous les titres. Les frais simulés n’incluent ni fiscalité ni glissement supplémentaire. Les replis utilisent les clôtures et le capital initial de la période. Les quantités finales doivent être nulles et chaque solde doit se rapprocher des profits nets à moins d’un centime.
- Pour B29, une analyse de sensibilité rééchantillonne les rendements journaliers appariés par blocs circulaires de 10, 20 et 40 séances, avec 5 000 tirages et graine 127, du 2 janvier au 2 novembre 2026. Elle conserve localement une partie de la dépendance temporelle. Les intervalles entre centiles 2,5 et 97,5 décrivent la dispersion conditionnelle à cette période. Ils ne corrigent ni la sélection des stratégies après examen des années passées ni le biais d’univers.

## Anomalie SNEX observée pendant le contrôle

[StoneX a annoncé un fractionnement de trois actions pour deux](https://www.sec.gov/Archives/edgar/data/913760/000091376026000034/pressrelease-may2026_stock.htm) avec cotation ajustée le 20 juillet 2026. Trois ruptures apparaissent dans le jeu local les 9 et 22 juin et le 13 juillet. Le 22 juin, la clôture locale passe de 92,67 à 138,79, contre [92,53 après ajustement](https://chartexchange.com/symbol/nasdaq-snex/historical/). Le scénario complémentaire `sans_snex` retire ce titre des listes à partir de la clôture du 9 juin, sans promotion du suivant. Ce contrôle a été ajouté après observation de la référence et avant connaissance des résultats du candidat. Il ne supprime pas l’influence éventuelle de SNEX sur les modèles et classements. Les données SQL et fichiers d’univers restent inchangés.

## Reproduire sur la machine source

Les archives de recherche et les deux ensembles complets de modèles sont nécessaires. Pour une reproduction fidèle, conserver le fichier de variables d’inférence de ce calcul, puisque la base peut évoluer. Les caches sont isolés sous `artifacts/research/us_e127_20270101`. Le premier module consulte MySQL local. Le module de rapport vérifie aussi les journaux E110 du 31 décembre. Lancer les commandes depuis la racine du projet, en interrompant en cas d’erreur.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m scripts.research.us_e127_data snapshot
if ($LASTEXITCODE) { throw "Échec de la lecture" }
& $python -m scripts.research.us_e127_data panel
if ($LASTEXITCODE) { throw "Échec du panel" }
foreach ($lot in @("reference", "candidat")) {
    & $python -m scripts.research.us_e127_data $lot
    if ($LASTEXITCODE) { throw "Échec du classement" }
    foreach ($cas in @("inputs", "principal", "depart2026", "daily", "sans_snex")) {
        & $python -m scripts.research.us_e127_replay $lot $cas
        if ($LASTEXITCODE) { throw "Échec du rejeu" }
    }
}
& $python -m scripts.research.us_e127_report
```

Les tableaux de résultats au format CSV utilisent le point-virgule et la virgule décimale. Les variations et replis sont donnés en fractions. Les écarts marqués « points » sont déjà multipliés par cent. Le fichier technique de couverture utilise le format CSV standard.
