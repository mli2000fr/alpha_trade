# E134 — Pourquoi le rendement attendu modifie les achats

1er janvier 2027 · [Courbes des 32 comptes et prévisions par trimestre](comparaison.html) · [Protocole avant calculs](protocole.md) · [Résultats E133](../us_e133_20270101/README.md)

**Le rendement attendu modifie d’abord les priorités d’achat.** Si l’on conserve les nouvelles prévisions mais rétablit les anciennes priorités, on retrouve exactement les ordres, les quantités et les 251 soldes journaliers des 32 comptes dans les deux contextes. Les montants finissent par changer parce que les positions, le risque et le capital disponible évoluent différemment après les premiers achats.

**Les deux estimateurs ont du mal à départager les titres LONG en 2026.** Au second semestre, ils deviennent trop optimistes. La probabilité de gain utilisée dans le rendement attendu est identique au score Win de P2. Compter leur accord comme deux confirmations indépendantes surestimerait la diversité de l’information.

**Décision.** Garder le lot actif `model-factory-20261227104347-f84316`. La comparaison ne justifie ni la promotion du candidat `model-factory-20270101153028-5a75ad` ni un mélange choisi après examen de 2026. Aucune modification du pipeline, des comptes, d’E110 ou des modèles publiés.

## 1. Comparer les mêmes propositions

Dans chaque ligne du tableau, seule l’estimation de rendement change. Les autres paramètres viennent soit du lot actif A, soit du candidat N. Le portefeuille B29 P2-P4 mixte démarre à 5 000 $.

| Contexte | Ancienne estimation | Nouvelle estimation | Écart B29 | Comptes mieux / moins bien / stables |
|---|---:|---:|---:|---:|
| A · Oracle, LONG et P2 actifs, 179 places | 4 830,00 $ | 3 635,15 $ | −1 194,85 $ | 2 / 28 / 2 |
| N · Oracle, LONG et P2 candidats, 163 places | 4 109,79 $ | 4 259,24 $ | +149,45 $ | 15 / 15 / 2 |

La comparaison des **lots complets** va de 4 830,00 $ à 4 259,24 $, soit −570,76 $. Les deux écarts horizontaux ci-dessus répondent à une autre question. Les +149,45 $ réduisent la perte dans le contexte N. Le solde reste inférieur au capital initial.

Les deux effets gardent leur signe avec les seuls cours journaliers (−1 221,23 $ et +145,43 $) et avec 15 000 $ (−3 499,51 $ et +1 092,74 $). Les [huit paires de configurations E133](contextes.csv) donnent quatre écarts positifs et quatre négatifs dans le scénario principal. Leur moyenne pondérée, sur les 24 ordres de substitution des quatre changements, retrouve **−368,67 $** pour le composant V d’E133. Cette contribution dépend de l’ampleur des écarts et des interactions.

## 2. Un petit changement de score peut modifier un grand nombre d’achats

Le modèle estime la probabilité de gagner P, le rendement moyen en cas de gain G et l’amplitude positive de la perte en cas d’échec L. Le rendement net attendu vaut `P × G − (1 − P) × L`. Le pilote tient aussi compte du risque de baisse marginal sur 60 séances pour les scores positifs, puis de P2 lorsque la stratégie l’utilise. La taille dépend notamment de l’historique de risque. Le rendement prévu ne multiplie pas directement le montant de l’ordre.

- Dans A, la variation absolue moyenne du rendement prévu vaut 0,17 point. Le rang brut change pour 1 248 propositions sur 2 301 et le premier titre change lors de 54 séances sur 240.
- Dans N, la variation moyenne est également de 0,17 point. Le rang change pour 1 293 propositions sur 2 288 et le premier titre lors de 62 séances. Les deux listes de départ partagent 2 051 couples titre et date.
- Le 20 janvier dans A, l’ancienne estimation conduit notamment à l’achat de STX, qui rapporte 255,79 $. La nouvelle fait entrer CCJ et RVMD, qui rapportent ensemble −91,15 $. Cet exemple illustre la divergence du portefeuille, sans supposer que chaque achat en remplace exactement un autre.

| Ouvertures B29 appariées par titre et date | A, nombre | A, écart | N, nombre | N, écart |
|---|---:|---:|---:|---:|
| Ancienne estimation seulement | 85 | −139,70 $ | 101 | +213,25 $ |
| Nouvelle estimation seulement | 93 | −1 005,33 $ | 100 | +46,10 $ |
| Communes, quantité différente | 70 | −58,40 $ | 54 | −93,24 $ |
| Communes, quantité identique | 35 | +8,57 $ | 45 | −16,66 $ |

Chaque ligne comptabilise le résultat avec la nouvelle estimation moins celui avec l’ancienne. La protection mixte peut modifier ultérieurement deux positions ouvertes avec la même quantité. Les quantités différentes sont aussi une conséquence de la trajectoire du compte. [Détail des entrées et résultats](achats_b29.csv)

## 3. À quel moment les prévisions se dégradent-elles ?

Sur la sélection LONG du candidat, voici les moyennes par proposition à dix séances, frais et stop compris. Ces rendements peuvent se chevaucher et ne se composent pas comme ceux du portefeuille.

| 2026 | Évaluables | Prévision active | Prévision candidate | Réalisé | Probabilité de gain candidate | Fréquence réelle |
|---|---:|---:|---:|---:|---:|---:|
| T1 | 592 / 592 | +0,02 % | +0,08 % | +1,00 % | 33,33 % | 35,47 % |
| T2 | 604 / 606 | −0,19 % | −0,22 % | +1,06 % | 31,00 % | 34,77 % |
| T3 | 589 / 589 | +0,40 % | +0,39 % | −0,96 % | 32,95 % | 27,33 % |
| T4 jusqu’au 15 décembre | 404 / 501 | +1,13 % | +1,18 % | −1,86 % | 35,19 % | 17,82 % |

Le dernier trimestre est incomplet. Les 97 fenêtres d’octobre traversant le changement de fournisseur et deux autres fenêtres de juin restent dans chaque simulation mais sont exclues des mesures de prévision. Sur la liste A, l’ancien estimateur prévoit lui aussi 35,43 % de gagnants au T4 pour 18,29 % observés. La dégradation touche les deux lots.

### Le meilleur score désigne-t-il le meilleur titre ?

La corrélation de rang de Spearman compare l’ordre des prévisions et celui des rendements réalisés dans la même séance. Une mesure proche de zéro indique peu de relation de classement. Les séances évaluables ont le même poids.

| Échantillon commun aux deux estimateurs | Observations mesurables | Ancien | Nouveau |
|---|---:|---:|---:|
| Contrôle Oracle 2025, 17 juin à fin d’année | 20 206 | +0,023 | +0,017 |
| Oracle A 2026 | 39 860 | −0,027 | −0,027 |
| Oracle N 2026 | 36 306 | −0,025 | −0,025 |
| LONG A 2026 | 2 202 | −0,012 | −0,022 |
| LONG N 2026 | 2 189 | −0,023 | −0,027 |

En 2025, on utilise les observations communes aux deux contrôles avec les variables et rangs du candidat. Le contrôle 2025 ne reconstitue pas de portefeuille LONG. En 2026, sur les 229 séances appariées de N, le titre classé premier par rendement attendu brut donne en moyenne −1,36 % avec l’ancien score et −1,41 % avec le nouveau. Aucun remplacement n’est effectué lorsqu’un premier choix n’est pas mesurable. Ce calcul intervient avant les règles de risque et P2.

Les intervalles centraux à 95 % obtenus en rééchantillonnant 5 000 fois des blocs circulaires de 20 séances couvrent zéro pour toutes les corrélations du tableau. Pour le nouveau score sur LONG N, l’intervalle va de −0,102 à +0,048. On n’a pas démontré une inversion durable qui justifierait de retourner le classement.

[Prévisions et contrôles par période](qualite.csv) · [Détail par titre et séance](scores_long.csv)

## 4. Quelles composantes pèsent sur le portefeuille ?

Rejeu des huit combinaisons par contexte. Les contributions ci-dessous sont les effets moyens des six ordres de substitution possibles. Elles incluent une part des interactions et peuvent différer d’un changement isolé.

| Composante de l’estimation | A | N |
|---|---:|---:|
| P · Probabilité de gain | −350,89 $ | −19,81 $ |
| G · Montant du gain | −441,98 $ | +533,71 $ |
| L · Amplitude de la perte | −401,98 $ | −364,45 $ |
| **Total** | **−1 194,85 $** | **+149,45 $** |

L a une contribution moyenne négative pour 22 comptes dans A et 26 dans N. Dans N, remplacer L seul améliore pourtant B29 de 189,92 $. Remplacer L après P et G fait passer le solde de 5 212,35 $ à 4 259,24 $. Ce contraste illustre les interactions. Aucun seuil ni mélange n’a été sélectionné.

Le contrôle numérique retrouve la même valeur pour P et Win de P2 sur les 2 301 propositions natives de A et les 2 288 de N, sans écart observé. Les deux classifieurs partagent la cible, les entrées, les exemples et les paramètres. P intervient dans un calcul de rendement, Win dans un classement relatif. L’expérience mesure le remplacement de P **à P2 fixé**. Elle ne quantifie pas le coût éventuel de cette double utilisation.

[Contributions par compte](composantes.csv) · [Soldes, replis et achats des 576 trajectoires](portefeuilles.csv)

## 5. Quelques semaines ou quelques titres ?

| Effet sur B29 par trimestre de valorisation | T1 | T2 | T3 | T4 |
|---|---:|---:|---:|---:|
| A | −383,52 $ | −14,59 $ | −538,11 $ | −258,63 $ |
| N | −194,60 $ | +191,28 $ | −484,68 $ | +637,45 $ |
| V moyen d’E133 | −181,81 $ | +4,73 $ | −352,41 $ | +160,83 $ |

La baisse relative la plus forte dans les deux contextes se produit au T3. Le T4 compense la baisse de N malgré les mauvaises prévisions absolues. La performance relative mesure ici la différence entre deux portefeuilles qui ont déjà fait des achats différents.

- **Semaines.** Les cinq semaines dont la contribution moyenne V est la plus grande en valeur absolue totalisent −506,21 $. Les autres cumulent +137,54 $. Quatre des cinq commencent en août ou en septembre.
- **Titres.** Les cinq plus grandes contributions absolues à V sont ZS (+257,84 $), STX (−201,36 $), SA (−93,54 $), FUTU (−80,99 $) et SANM (+77,39 $). Leur somme est −40,65 $. Les autres titres représentent −328,02 $. Dans N seul, les opérations sur ZS apportent +633,07 $ d’écart, davantage que le bénéfice relatif total de +149,45 $.

Les semaines utilisent les variations de capital valorisé, les titres les profits et pertes réalisés. Ce sont deux ventilations du même écart. Soustraire une contribution comptable ne simule pas ce qu’aurait produit l’interdiction d’un titre ou d’une semaine. [Contributions détaillées](contributions_b29.csv) · [Concentration](concentration_b29.csv)

## 6. Contrôles et suite

Les [six modèles reproduits en mémoire](verification.csv) retrouvent les prévisions de contrôle archivées. Les poids destinés à 2026 ont appris sur les résultats disponibles au 16 juin 2025 au plus tard. Les poids 2027 sont exclus. Les quatre extrémités et les deux contrôles de priorité reproduisent les journaux et courbes E133. L’écart maximal entre solde et journal est inférieur à 0,001 $.

La [méthode E131](../us_e131_20270101/methode.md) s’applique. Les comptes partent sans position le 2 janvier 2026 avec 240 séances de signal jusqu’au 15 décembre et 251 valorisations jusqu’au 31 décembre. Le stop est de 5 %, les frais de 0,08 % par côté. L’intrajournalier est partiel, l’univers a été déterminé a posteriori et les 32 comptes partagent des signaux. Les simulations répétées sur 2026 ne valident pas la performance future.

**E135 proposée — Mesurer l’apport propre de Win.** Conserver l’estimation de rendement complète puis neutraliser uniquement le vote Win de P2, avec Early et Tail à poids inchangés. Comparer les priorités, tailles et trajectoires aux deux contextes de référence. Fixer la règle avant le test et garder la validation prospective indépendante. L’objectif est de vérifier l’effet de la redondance avant de travailler sur une éventuelle adaptation temporelle.

## Reproduction locale

Les archives E131 à E133 et les deux lots complets sont nécessaires. Les fractions des CSV sont à multiplier par cent pour les exprimer en pourcentage. Dans les fichiers des huit paires E133, `P` désigne P2 et `V` le rendement attendu. Dans les variantes E134, `P` désigne la probabilité de gain. Les codes `old` et `MSP` du fichier de contributions correspondent aux contextes A et N.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m scripts.research.us_e134_scores
if ($LASTEXITCODE) { throw "Échec des contrôles" }
& $python -m scripts.research.us_e134_replay AN
if ($LASTEXITCODE) { throw "Échec du rejeu" }
& $python -m scripts.research.us_e134_report
if ($LASTEXITCODE) { throw "Échec des rapprochements" }
& $python -m scripts.research.us_e134_chart
```
