# Portefeuilles virtuels US · 2021–2026

**5 000 $ par portefeuille** au départ le 4 janvier 2021. Capital réinvesti en continu, sans versement ni remise à zéro annuelle. Les 30 comptes utilisent le même calendrier de {dates} séances jusqu’au 30 décembre 2026. **Dernier signal le 16 octobre 2026**, dernières entrées possibles le 19 octobre, dernières sorties le 2 novembre. Le solde reste ensuite en espèces. Les rendements 2026 couvrent donc une année de signaux incomplète.

[Comparaison interactive](comparaison.html) · [Classement pour Excel](classement.csv) · [Quatre scénarios](scenarios.csv) · [Valeurs quotidiennes](valeurs_quotidiennes.csv) · [Journal des ordres](ordres.csv)

## Ce que montre la simulation

- **{top} finit à {final} $** ({return}). Sa plus forte baisse entre un sommet et une clôture ultérieure atteint {dd}. Seulement {gap} $ le séparent de {second}. L’ordre du trio de tête varie selon le scénario.
- Sur les signaux 2026, {top} fait {yr}. Seuls {positive} comptes sur 30 progressent. E74-B5 gagne 34,63 % cette année-là, mais termine derrière les trois premiers sur six ans.
- **{safe}** subit la baisse maximale la plus faible ({safe_dd}) et termine à {safe_final} $. Le repli maximal mesure une perte depuis un sommet en cours de route. Il peut dépasser largement la perte de la pire année civile.
- Les expériences ont été conçues après examen de ces historiques. Les dates d’apprentissage sont contrôlées, mais la sélection des règles et de l’univers reste rétrospective. Ces résultats ne remplacent pas le suivi prospectif E110 et ne permettent pas de départager avec certitude des stratégies aussi proches.

## Classement principal

Les colonnes annuelles utilisent le solde de la fin de l’année précédente. Les frais sont déjà déduits. La colonne Achats compte les ouvertures de positions et exclut les réajustements. Les replis sont calculés sur les clôtures, en incluant le capital initial.

{table}

## Sensibilité du résultat

Les montants sont en dollars. Chaque colonne est une nouvelle simulation avec 5 000 $ au départ. Les quantités entières, les places libres et les liquidités évoluent avec chaque ordre.

- **Journalier** utilise exclusivement l’ouverture, le plus bas et la clôture. {winner_daily} termine à {end_daily} $.
- **Départ 2023** redémarre le 3 janvier 2023 avec des comptes et des pilotes neufs, quand toutes les familles d’indicateurs sont disponibles. {winner_recent} termine à {end_recent} $.
- **Frais de 0,18 %** applique ce taux sur chaque achat et vente des comptes, contre 0,08 % dans le scénario principal. Les pilotes de référence conservent leurs paramètres. {winner_stress} termine à {end_stress} $.

{sensitivity}

## Données, chronologie et limites

1. **Univers**. De 2021 à 2025, reprise des 179 premiers rangs Oracle archivés par séance et des probabilités LONG annuelles. EXPI et SATS sont retirés et les rangs restants sont resserrés. Le titre hors archive qui aurait pu entrer au rang 179 reste absent. En 2026, la sélection E49 de 1 788 titres est reprise avec ses 1 902 candidats LONG et les modèles EV et P2 du lot finissant par f84316. Les 1 902 scores EV et ceux de la variante hybride ont été rapprochés de l’archive E52. E53 utilise avant 2026 les modèles annuels disponibles, puis les scores de l’ancienne génération sur la nouvelle sélection.
2. **Fin de période**. Le 19 octobre, 1 648 titres sur 1 788 sont couverts (92,17 %), sous le seuil de 93 % du projet. Les archives restent sous le seuil jusqu’au 24 décembre. Les 28 et 29 décembre, seules 1 628 prédictions par jour sont disponibles dans la base. Aucun achat théorique n’a été inventé pour combler les séances manquantes. La colonne au_16_octobre permet d’enlever la période de liquidation de la comparaison.
3. **Sélection et tailles**. Décision à la clôture, exécution à l’ouverture suivante. Première observation le 4 janvier 2021, premier achat le 5 janvier. Les comptes passent des ordres en actions entières d’au moins 50 $, avec un plafond de 20 % à l’entrée. Le témoin B utilise son propre budget de risque et jusqu’à 20 positions. Les autres livres ont cinq places chacun. Les pilotes théoriques à 100 000 $ calculent uniquement les poids. E53 répartit les 5 000 $ en quatre poches de 1 250 $ démarrées à cinq séances d’intervalle. E83-A a cinq poches de 1 000 $. E87-B, E96-C, E98-B et E105-B ont une préparation de 20 séances. Chacun a sa propre trésorerie. E28-B29 et P2-P4-MIXED suivent les mêmes règles et leurs courbes coïncident, ce qui donne au plus 29 trajectoires distinctes.
4. **Prix et sorties**. Stop initial à −5 %, sortie à l’ouverture après dix séances, avec les protections propres à chaque stratégie. Un saut de prix peut conduire à une perte supérieure à 5 %. Les archives E1 à cinq minutes couvrent {intraday} couples titre–séance consultés, contre {daily} traités en journalier, pilotes compris. Ces nombres ne sont pas des nombres de transactions. Sur données journalières, un franchissement dans la séance est exécuté au stop, un saut à l’ouverture au cours d’ouverture. Les exécutions réelles peuvent différer. Les variations supérieures à 45 % sur 60 séances ou les historiques incomplets excluent {excluded} couples titre–signal des pilotes. Le saut de ZD du 3 mars 2026 est conservé dans E83-A. Les dividendes en USD identifiés et datés dans l’archive sont pris en compte, avec une couverture limitée. Le dernier événement de cette archive date d’avril 2026. Hors fiscalité, rémunération des espèces et glissement supplémentaire.
5. **Indicateurs**. Les données comptables sont utilisées seulement après publication. E33 exploite les trajectoires de ventes et de marge dès 2021. E26 devient disponible en janvier 2022 et E42/E43 en avril 2022. Avant disponibilité ou en cas de donnée manquante, le coefficient de taille correspondant reste à 1. Les filtres comptables E26/E33 restent neutres en octobre 2026 au changement de source. E37 emploie la rareté du score à l’intérieur de sa version annuelle. Les trajectoires LONG ont été recalculées en 2021 et en 2026. Les décisions E42 ont été recalculées chaque trimestre de 2026 avec les résultats disponibles avant le trimestre, avec 1 117 concordances sur 1 117 dates et titres communs à l’archive E49.
6. **Contrôles**. Les {transactions} ouvertures du scénario principal sont toutes soldées. Dans les quatre scénarios, les quantités finales sont nulles pour chaque titre et poche, chaque capital est positif et les profits nets des positions rapprochent les soldes à moins d’un centime par compte. Aucune écriture dans les comptes, le registre des modèles, le batch ou E110.

## Modèles annuels

Les archives fournissent déjà les modèles ou les prédictions annuelles Oracle, LONG par titre, espérance de gain, P2 et P3-B. Pour chaque année 2021 à 2025, un modèle E80-C et cinq groupes de six modèles E83 ont été entraînés sur six ans de données antérieures. Les 155 modèles sont isolés dans le dossier de recherche. Les partitions équilibrées des titres sont reproductibles et reconstruites pour le passé. Les familles qui en dépendent constituent donc une simulation historique approchée. Les 20 et 60 séances de suivi d’E80-D utilisent uniquement les résultats arrivés à échéance après onze séances.

| Année simulée | Début des observations | Dernier résultat connu | Lignes | Modèles |
|:--|:--|:--|--:|--:|
{models}

Pour 2026, les poids E83 préexistants et l’original archivé de E80-C ont été vérifiés. L’empreinte du fichier local de service `service/q051_paper/models/e80_c.txt` diffère de celle attendue à cause des fins de ligne. Les fichiers sont identiques après retrait des retours chariot. Le fichier `artifacts/research/us_e80_mutualisation/20261229-v1/C.txt` correspond à l’empreinte attendue. Aucun fichier du service n’a été remplacé.

## Reproduction locale

Depuis la racine du projet, avec les archives locales et le complément SPY de la base locale, exécuter successivement les modules Python `scripts.research.us_virtual30_` portant les suffixes `train`, `data`, `slates`, `overlays`, puis `replay` pour chacun des arguments `principal`, `daily`, `recent 2023-01-03` et `stress`, puis `report`. Le dossier `artifacts/research/us_virtual30_2021_2026` conserve les données intermédiaires, les modèles, les courbes et les journaux détaillés. Les CSV du rapport utilisent le point-virgule et la virgule décimale. Les rendements y sont exprimés en fractions. Par exemple 0,12 correspond à 12 %.

