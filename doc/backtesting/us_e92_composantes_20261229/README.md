# E92 · Amélioration du titre ou force relative ?

**La force relative est la plus utile des deux conditions prises séparément sur le parcours de 178 séances.** Elle donne exactement le même solde que la double confirmation, avec les deux niveaux de frais. Au tarif ordinaire, elle laisse passer une demande supplémentaire sur CCB qui n’aboutit à aucun achat sur ce parcours. L’égalité ne prouve donc pas que l’autre condition est inutile.

**Aucune simplification ne justifie de remplacer la double confirmation.** Sur 139 départs, retirer la condition d’amélioration du titre améliore le solde 4 fois, le laisse identique 124 fois et le dégrade 11 fois. Sept de ces onze écarts défavorables concernent le même achat de CCB dans des simulations qui se chevauchent. Aucun ajout au suivi virtuel, aucun changement des modèles, du batch ou des ordres chez le courtier.

![Comparaison des deux conditions isolées avec les deux témoins](e92.png)

## Ce que l’on change

Les cinq pilotes sont les portefeuilles simulés qui proposent les titres. Leur capital cumulé doit baisser sur cinq et dix séances. Les deux derniers rendements quotidiens doivent être négatifs, le dernier moins négatif que le précédent. À l’ouverture suivante, la règle peut restituer un quart de la réduction appliquée par E87-B. Par exemple, une demande ramenée de 10 000 $ à 8 000 $ peut remonter à 8 500 $. Les titres, priorités et règles de sortie restent identiques. Un filtre qui refuse le supplément laisse la demande à 8 000 $.

| Règle E92 | Condition pour rendre ce quart |
|---|---|
| A · Premier palier d’[E90-C](../us_e90_ralentissement_20261229/README.md) | Le ralentissement des pertes des pilotes suffit. Cette règle correspond à E91-B. |
| B · Amélioration du titre | Le titre fait mieux sur les deux dernières séances que sur les deux précédentes. |
| C · Force relative | Le titre fait mieux que les pilotes sur les deux dernières séances. |
| D · Double confirmation | Le titre remplit les deux conditions. Cette règle correspond à [E91-C](../us_e91_confirmation_20261229/README.md). |

Le [protocole](protocole.md) conserve les durées et les seuils d’E91. Les deux comparaisons sont strictes. Les prix proviennent des cinq clôtures disponibles avant l’ouverture, corrigées des divisions d’actions. Les dividendes restent intégrés au portefeuille. R désigne le repère externe E87-B sans rétablissement.

## Résultats au 16 octobre 2026

Chaque compte part de 100 000 $ sans position. Les montants en dollars incluent les positions encore ouvertes. La baisse maximale tient compte des mouvements en séance. Les quatre premières colonnes de chiffres utilisent 0,08 % de frais par côté. Les deux dernières reprennent le parcours du 3 février avec 0,18 % à l’achat et à la vente. Les écarts sont calculés avant arrondi.

| Règle | 3 fév. · 178 séances | Baisse maximale | 18 juin · 84 séances | 29 juin · 78 séances | 178 à frais élevés | Baisse à frais élevés |
|---|---:|---:|---:|---:|---:|---:|
| A · Pilotes seuls | 111 933 | −14,68 % | 125 363 | 102 651 | 106 248 | −15,45 % |
| B · Amélioration | 111 839 | −14,62 % | 125 253 | 102 602 | 106 102 | −15,40 % |
| C · Force relative | 111 906 | −14,57 % | 125 357 | 102 589 | 106 241 | −15,34 % |
| D · Double confirmation | 111 906 | −14,57 % | 125 253 | 102 602 | 106 241 | −15,34 % |
| R · E87-B | 111 775 | −14,57 % | 125 225 | 102 536 | 106 017 | −15,34 % |

Sur 178 séances, D abandonne 26,81 $ face à A et réduit la baisse maximale d’environ 0,11 point. Les trois filtres réduisent le recul par rapport à A sur les trois parcours aux deux tarifs. C dépasse D de 104,34 $ sur le départ du 18 juin et termine 12,37 $ derrière sur celui du 29 juin au tarif ordinaire. Les trois parcours partagent leur date de fin.

### Les grands gagnants

Les quatre règles réalisent chacune 142 achats sur le parcours complet. Toutes conservent les dix meilleures entrées de A. Ces dix opérations rapportent ensemble 32 667 $ à A, 32 615 $ à B et 32 624 $ à C et D au tarif ordinaire. Aux frais élevés, les montants sont respectivement de 30 085 $, 29 937 $, 30 031 $ et 30 031 $. Enlever une condition ne permet donc pas de récupérer davantage de bénéfices sur ce groupe. Ces dix entrées sont identifiées après la simulation uniquement pour le bilan.

## Pourquoi les résultats diffèrent peu

À 0,08 %, 27 demandes de A peuvent être renforcées sur le parcours de 178 séances. Le tableau indique combien se traduisent par davantage d’actions dans A que dans E87-B. Une demande peut être écartée, par exemple si les cinq places sont prises, ou ne rien changer après arrondi.

| Amélioration | Force relative | Demandes | Achats avec plus d’actions | Règles qui accordent le supplément |
|---|---|---:|---:|---|
| Oui | Oui | 7 | 5 | A, B, C, D |
| Oui | Non | 6 | 2 | A, B |
| Non | Oui | 1 | 0 | A, C |
| Non | Non | 13 | 4 | A |

**B face à D.** Seuls deux achats reçoivent davantage d’actions grâce à l’abandon du critère de force relative.

- Le 9 juin, FOUR passe de −9,24 % sur le premier bloc de deux séances à −4,15 % sur le second. Le titre s’améliore mais reste derrière les pilotes, à −1,60 %. B achète 402 actions contre 371 pour D. Les 31 actions supplémentaires coûtent 60,42 $ à la sortie.
- Le 2 septembre, RMBS passe de −4,74 % à −1,59 % pendant que les pilotes perdent 0,90 %. Les 15 actions supplémentaires rapportent 3,98 $.

Ces opérations coûtent ensemble 56,44 $ à la sortie. L’écart final de B atteint −66,51 $ après les effets sur le capital disponible et les quantités ultérieures. En rejouant uniquement FOUR au montant demandé par D, B passe 3,83 $ devant D. À 0,18 %, B reste 89,20 $ derrière après ce contrôle.

**C face à D.** À 0,08 %, la demande supplémentaire de C concerne CCB le 16 septembre. Le titre passe de +0,06 % à −1,29 %, tout en résistant mieux que les pilotes, à −4,47 %. Cette demande ne débouche sur aucun achat. À 0,18 %, les deux demandes supplémentaires de C restent aussi sans exécution. Le solde identique sur 178 séances masque donc une différence de règles.

## Changer la date de départ

Le tableau compare chaque paire sur 139 départs de quarante séances. Le signe de l’écart moyen correspond au solde de la première règle moins celui de la seconde. La dernière colonne indique combien de fois la première règle réduit ou aggrave la baisse maximale.

| Comparaison | Frais par côté | Supérieur | Identique | Inférieur | Écart moyen | Baisse moindre / plus forte |
|---|---:|---:|---:|---:|---:|---:|
| B face à A | 0,08 % | 26 | 70 | 43 | −22,24 $ | 37 / 10 |
| C face à A | 0,08 % | 32 | 66 | 41 | −20,33 $ | 42 / 10 |
| D face à A | 0,08 % | 32 | 62 | 45 | −19,96 $ | 44 / 10 |
| B face à D | 0,08 % | 4 | 118 | 17 | −2,28 $ | 1 / 16 |
| C face à D | 0,08 % | 4 | 124 | 11 | −0,37 $ | 1 / 10 |
| B face à A | 0,18 % | 25 | 67 | 47 | −18,65 $ | 34 / 17 |
| C face à A | 0,18 % | 31 | 63 | 45 | −17,20 $ | 40 / 15 |
| D face à A | 0,18 % | 30 | 60 | 49 | −15,01 $ | 41 / 16 |
| B face à D | 0,18 % | 5 | 118 | 16 | −3,64 $ | 1 / 16 |
| C face à D | 0,18 % | 4 | 125 | 10 | −2,19 $ | 1 / 9 |

Les dix premières décisions sont identiques. À 20 séances et 0,08 %, B dépasse A 12 fois, C 16 fois et D 15 fois. À 40 séances, l’écart médian est nul face à A pour chaque règle. Aucune n’atteint le seuil fixé de 70 victoires. Sur les quatre fenêtres disjointes, chaque filtre enregistre une victoire, deux égalités et une défaite face à A, aux deux tarifs.

**Les répétitions comptent.** Au tarif ordinaire, les 24 achats augmentés par B face à D couvrent neuf dates. Les 15 de C en couvrent cinq. Le 16 septembre, sept simulations ont pu acheter davantage de CCB avec C. Si on retire ces sept départs du bilan, l’écart moyen de C face à D passe de −0,37 $ à +0,72 $, avec quatre victoires, quatre défaites et 124 égalités. Ce contrôle mesure la sensibilité à une date. Il ne justifie pas d’exclure CCB des futures décisions.

## Décision et suite

A conserve le meilleur solde sur les 178 séances. D reste le comparateur le plus pertinent pour étudier une réduction du risque. Les très rares désaccords exécutés entre B, C et D et le réemploi des mêmes séances limitent la portée des conclusions.

**Piste E93.** Mesurer la persistance de la force relative avant l’achat. Comparer D à une règle qui exige que le titre dépasse les pilotes sur deux blocs successifs, puis à une règle qui accorde un demi-supplément en cas d’accord sur un seul bloc. Conserver les horizons et les montants de référence. Compter en priorité les dates réellement distinctes et réserver de nouvelles périodes à la validation.

## Reproduction et contrôles

Le replay couvre 1 112 comptes. Les 23 120 observations quotidiennes de A et D concordent avec E91. Les contrôles recalculent les rendements des titres, la chronologie des pilotes, les frais, les montants et les quantités. Depuis la racine du projet avec les archives locales des expériences précédentes disponibles, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e92_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e92_review
.\.venv\Scripts\python.exe -m pytest --no-cov -o addopts= -q tests/test_us_e92_composantes.py
```

- [Comptes](accounts.csv), [horizons](horizons.csv), [comparaisons par calendrier](comparisons.csv), [paires](paired.csv) et [critères de décision](decision.csv).
- [Signaux](signals.csv), [demandes](requests.csv), [plans](plans.csv), [ordres simulés](orders.csv) et [capital quotidien](daily.csv).
- [Combinaisons](combinations.csv), [activité](activity.csv), [achats concernés](events.csv), [effet réalisé](impact.csv), [contributions](contributions.csv), [meilleures entrées](winners.csv), [sensibilité par achat](sensitivity.csv), [retrait des dates répétées](drop_date.csv) et [empreintes de contrôle](manifest.json).
