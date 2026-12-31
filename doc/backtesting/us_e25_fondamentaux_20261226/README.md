# E25 — Les comptes publiés aident-ils à reconnaître un rebond ?

**Décision du 26 décembre 2026 — conserver B29.** Le filtre qui combine les trajectoires de marché et les comptes publiés termine à 11 699,43 $ contre 15 160,96 $ pour B29 à 0,08 % de frais par côté. Il évite des pertes, mais les gains sacrifiés sont plus importants. Aucune modification du pipeline, des collectes ou du passage d’ordres.

![Capital simulé et détail de la baisse de fin 2024 à début 2025](e25.png)

## Ce que le modèle voit avant un achat

Une action entre en correction quand elle clôture au moins 3 % sous sa meilleure clôture des cinq séances précédentes. L’achat se fait à l’ouverture suivante. Un rebond exige au moins 5 % de hausse nette à sept séances sans déclencher le stop de 5 % jusque-là. Un stop précoce intervient dans les trois premières séances. Un grand gain atteint au moins 15 % nets à la sortie B29.

Le test compare 181 variables de prix et de marché d’E24, dont les trajectoires sur 5, 10, 20 et 60 séances, à cinq informations sur les comptes et à leur combinaison. Ces cinq informations sont la croissance annuelle des ventes, la marge opérationnelle, sa variation annuelle, le type et l’âge du dépôt. Un trimestre est comparé au même trimestre de l’année précédente, une année à la précédente. Les deux valeurs viennent du même document. Ce choix évite de reprendre un chiffre révisé dans une publication ultérieure. La comparaison couvre deux périodes financières et ne décrit pas toute la séquence des trimestres intermédiaires.

Le modèle estime séparément les chances de rebond, de grand gain et de stop précoce. Il additionne les deux premières probabilités puis retranche la troisième pour classer les corrections documentées du jour. Avant la sélection LONG, il signale le quart le moins bien classé selon le [protocole](protocole.md). Le pilote B29 continue de choisir les titres à l’identique. Le compte suiveur ignore ou réduit les achats signalés, sans redistribution imposée. En l’absence de données comparables, il conserve la décision d’origine.

## Les sociétés fragiles rebondissent aussi

Parmi 9 472 candidatures LONG, 5 194 sont en correction et 5 082 ont un historique et des résultats futurs évaluables. Ces observations peuvent concerner plusieurs fois le même titre. Les 3 594 observations documentées représentent 70,7 % des corrections évaluables. Sur les 858 achats B29, 618 sont en correction et 414 permettent au filtre d’intervenir à la date du signal.

| Ventes et marge sur un an | Corrections LONG évaluables | Rebond | Stop précoce | Grand gain |
|---|---:|---:|---:|---:|
| Les deux reculent | 501 | 24,55 % | 28,34 % | 6,19 % |
| Les deux progressent ou restent stables | 1 915 | 23,66 % | 34,88 % | 8,98 % |
| Évolution mixte | 1 178 | 26,99 % | 31,41 % | 10,70 % |
| Comparaison indisponible | 1 488 | 26,14 % | 33,27 % | 10,69 % |

Deux indicateurs en baisse ne suffisent donc pas à exclure un rebond. Les grands gains sont moins fréquents dans ce groupe, qui subit aussi moins de stops précoces. Ces fréquences descriptives dépendent de la sélection LONG, des secteurs et des périodes. Elles ne prouvent aucun lien causal.

Sur les 3 594 corrections documentées, le classement des rebonds passe d’une aire sous la courbe ROC de 0,503 avec les trajectoires seules à 0,508 avec les comptes ajoutés. Une valeur de 0,5 correspond au hasard. Pour les stops précoces, le chiffre passe de 0,536 à 0,544. Les comptes seuls atteignent 0,554. [Groupes par année](cohorts.csv) · [Qualité des prévisions](predictions.csv)

## Résultat des portefeuilles du 4 janvier 2022 au 1er octobre 2026

Les comptes partent de 4 000 $ avant la période d’initialisation commune de 2021. Au 3 janvier 2022, il reste 3 859,61 $ au tarif habituel. Le recul maximal est calculé en cours de séance. Les deux colonnes de capital correspondent à des frais par côté, appliqués à chaque achat et à chaque vente.

| Variante | Capital à 0,08 % | Recul maximal à 0,08 % | Grands gains à 0,08 % | Capital à 0,18 % |
|---|---:|---:|---:|---:|
| B29 | 15 160,96 $ | −22,61 % | 95 | 10 803,00 $ |
| Veto si ventes et marge baissent | 14 591,45 $ | −22,25 % | 90 | 10 907,18 $ |
| Même règle, taille divisée par deux | 14 764,57 $ | −23,00 % | 95 | 10 873,72 $ |
| Trajectoires seules, veto | 12 240,84 $ | −22,09 % | 89 | 8 904,80 $ |
| Trajectoires seules, taille divisée par deux | 13 410,42 $ | −22,04 % | 94 | 9 606,36 $ |
| Comptes seuls, veto | 14 697,14 $ | −21,39 % | 85 | 11 472,72 $ |
| Comptes seuls, taille divisée par deux | 15 154,50 $ | −21,44 % | 95 | 11 491,16 $ |
| **E25 combiné, veto principal** | **11 699,43 $** | **−24,02 %** | **86** | **8 480,77 $** |
| Combiné, taille divisée par deux | 13 435,27 $ | −22,57 % | 94 | 9 971,72 $ |

**Pourquoi le veto coûte 3 461,53 $ au tarif habituel.** Sur les 83 achats B29 signalés par le filtre combiné, 27 touchent rapidement le stop. Mais 35 sont gagnants, dont 8 grands gains. À quantités B29 inchangées, le filtre évite 3 832,55 $ de pertes et sacrifie 5 430,89 $ de bénéfices, soit un manque à gagner de 1 598,34 $. Le compte autonome réinvestit un capital différent. Ses quantités, son financement et ses achats suivants changent aussi. Il réalise 767 achats contre 858. Le taux de stops précoces parmi les positions closes passe seulement de 30,68 % à 30,54 % et l’exposition moyenne de 70,85 % à 63,39 %. [Transactions B29 signalées](fixed.csv) · [Portefeuilles](portfolios.csv)

## La baisse de fin 2024 à début 2025

Du 27 novembre 2024 au 8 avril 2025, B29 perd 20,57 %, le veto combiné 18,56 % et la variante comptes seuls à mi-taille 18,70 %. Du 8 avril au 30 juin, B29 reprend 32,32 % contre 31,95 % et 29,94 %. Sur ce cycle complet, les trois progressions sont de 5,10 %, 7,47 % et 5,64 %. La fenêtre est connue à l’avance et chaque compte conserve ses propres positions. Sur l’ensemble de 2024, le veto combiné ne gagne que 26,33 % contre 44,09 % pour B29. [Périodes et années](periods.csv)

## Piste exploratoire pour la suite

**Diviser par deux les achats signalés par les comptes seuls** conserve les 95 grands gains au tarif habituel. Le capital final est inférieur de 6,46 $ à B29, avec 1,17 point de recul maximal en moins. À 0,18 % par côté, la variante dépasse B29 de 688,16 $. Elle réduit aussi l’exposition d’environ 4,7 points au tarif habituel et reste en retrait sur 2026 jusqu’au 1er octobre.

Après examen des résultats, 100 permutations par variante ont redistribué les alertes entre propositions éligibles du pilote, en conservant leur nombre par trimestre. À chaque tarif, 3 sur 100 égalent ou dépassent le capital final de la variante comptes seuls à mi-taille. Pour le veto combiné, 76 sur 100 y parviennent au tarif habituel et 85 sur 100 au tarif élevé. Ces témoins comparent des choix de titres à fréquence d’intervention comparable. Ils ne démontrent pas un avantage face à B29. La réduction concerne 117 propositions du pilote, dont 116 achats de référence. [Témoins aléatoires](controls.csv)

Aucun des quatre tests principaux contre B29 et les trajectoires seules ne montre de supériorité après correction de Holm. Les rendements quotidiens sont appariés et rééchantillonnés 10 000 fois par blocs de 20 séances, avec vérification sur 10 et 40 séances. Pour la variante comptes seuls à mi-taille, les probabilités unilatérales brutes face à B29 valent 0,612 et 0,322. L’avantage reste incertain. [Test principal](bootstrap.csv) · [Tests exploratoires](exploratory.csv)

La prochaine vérification utile serait de comparer cette variante figée à une réduction uniforme de l’exposition de B29 et à une réduction ciblée selon les seuls coûts de transaction. Réserver une période inédite pour la confirmation.

## Limites et contrôles

- Le cache SEC contient 784 fichiers sur les 832 symboles recherchés, entraînement inclus. 45 symboles ne donnent pas d’identifiant unique et 3 fichiers manquent. Sur 17 526 dépôts repérés pour 654 symboles, 10 950 comparaisons trimestrielles et 3 636 annuelles sont utilisables. Seuls les dépôts strictement antérieurs au signal et vieux de 130 jours au maximum sont retenus. L’extraction repère les formulaires 10-Q et 10-K contenant au moins une des rubriques recherchées. Un dépôt sans ces rubriques peut lui échapper.
- Les dates de dépôt public sont reconstituées depuis le cache actuel et la correspondance actuelle des symboles, avec exclusion des ruptures d’identité connues. La réception locale à l’époque reste invérifiable pour la majeure partie de l’historique. La première disponibilité locale de `sec_filing_raw` date du 13 septembre 2026. La première version de `news_archive_observations` date du 15 octobre 2026, après le dernier signal du 30 septembre. Aucune actualité n’entre dans les modèles. Le décompte facultatif par source de `news_raw` a été arrêté après dix minutes. Ces textes sans versions ne permettent pas de vérifier leur contenu à la date de décision.
- Les 45 modèles sont réentraînés chaque janvier en utilisant uniquement les résultats déjà échus à T+16. L’échantillon d’entraînement va de 8 661 exemples en 2022 à 56 897 en 2026. Sur 156 216 observations de test, 63 231 corrections documentées sont classées. Aucune donnée future n’est requise pour déclencher une alerte. [Entraînements](fits.csv)
- Les candidats et les cibles correspondent à E24. Les capitaux B29 coïncident à moins de 0,000001 $ chaque jour aux deux tarifs. Les flux de 14 611 clôtures ont été rapprochés sur les 18 portefeuilles. Les résultats restent des simulations historiques. Les archives antérieures, les choix déjà explorés et les limites des données de marché restent communs à ces expériences.

## Reproduction hors ligne

[Protocole](protocole.md) · [Empreintes et critères](manifest.json) · [E24](../us_e24_horizons_20261223/README.md)

Depuis la racine du projet avec les archives locales d’E24 et le cache SEC inchangé. Les fichiers de calcul, les ordres et les modèles sont dans `artifacts/research/us_e25_fondamentaux/20261226-v1`.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e25_sec
.\.venv\Scripts\python.exe -m scripts.research.us_e25_fondamentaux
.\.venv\Scripts\python.exe -m scripts.research.us_e25_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e25_controls
.\.venv\Scripts\python.exe -m scripts.research.us_e25_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e25_fondamentaux.py
~~~
