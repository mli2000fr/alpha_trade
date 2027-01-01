# E135 — Oracle, Per Symbol et rôle de Win dans les achats

1er janvier 2027 · [Comparer un symbole et les courbes des 32 comptes](comparaison.html) · [Protocole](protocole.md) · [E134](../us_e134_20270101/README.md)

**Deux questions conduisent à deux constats différents.** Sur B29 en 2026, l’écart de 570,76 $ entre les versions vient surtout du classement des achats après la sélection LONG. En revanche, les deux Per Symbol sont trop optimistes sur les titres finalement proposés. La similitude de leurs prévisions n’implique pas que leurs probabilités soient fiables.

**Décision.** Garder Win et le lot actif `model-factory-20261227104347-f84316`. Aucune activation du candidat `model-factory-20270101153028-5a75ad`, aucune modification d’E110, de la configuration, des comptes ou de la base.

## 1. Les deux modèles donnent-ils les mêmes prévisions sur les mêmes titres ?

Sur 240 séances, les 1 626 titres représentent 390 240 couples date et titre. Chaque titre est comparé à lui-même le même jour. Les scores Oracle sont ceux du rejeu E131. Pour LONG, les deux lots ont été réappliqués aux mêmes variables corrigées, même hors présélection. Les probabilités des archives dans le périmètre de la sélection ont été vérifiées à 10⁻¹² près.

| Mesure en 2026 | Oracle | Per Symbol LONG |
|---|---:|---:|
| Probabilités comparables | 390 240 | 369 173 |
| Corrélation des probabilités | 0,99895 | 0,99920 |
| Écart absolu moyen en points de pourcentage | 0,682 | 0,011 |
| Valeurs strictement identiques | 0 | 368 213 (99,74 %) |
| Écart maximal en points | 7,20 | 33,42 |

Oracle estime la probabilité d’un grand mouvement dans les deux sens. Per Symbol estime la probabilité d’un résultat net positif à dix séances. Les deux colonnes portent sur des objectifs différents. Pour Oracle, le classement détermine la présélection. Pour Per Symbol, la probabilité doit aussi dépasser 50 % et l’AUC de calibration doit atteindre 0,50.

- **Oracle.** À 179 places de chaque côté, 41 871 des 42 960 places sont communes (97,47 %). À 163 places, 38 105 des 39 120 le sont (97,41 %). Les listes diffèrent un peu chaque jour. Avec les tailles natives, 38 992 des 39 120 choix du candidat figurent dans les 179 places du lot actif.
- **Per Symbol.** Sur 375 048 lignes de variables disponibles, 5 875 sont sans modèle utilisable dans les deux lots. Les autres couvrent 1 601 titres. Il manque 15 192 lignes de variables par rapport au produit complet dates × univers. Les absences ne sont jamais assimilées à un accord ou à une prévision nulle.
- **Quatre exceptions.** NVDA, ATRO, SBS et CLBK expliquent les 960 différences. L’écart absolu moyen atteint 16,89 points pour NVDA, contre moins de 0,3 point pour chacun des trois autres. NVDA franchit différemment le seuil de 50 % à 23 reprises et ATRO à cinq reprises. Une différence de probabilité ne suffit pas à provoquer un achat. Le contrôle E132 a notamment relevé 16 nouvelles propositions NVDA et trois ouvertures de B29 dans le test Per Symbol seul.
- Parmi les **2 051 propositions retenues des deux côtés**, 1 981 ont exactement la même probabilité LONG. L’écart maximal est de 0,45 point. Le filtre AUC laisse passer les mêmes couples quand on garde le premier Oracle à 179 places.

[Mesures d’accord](accord.csv) · [Tous les titres](par_titre.csv) · [960 différences](differences_long.csv) · [Détail des propositions](propositions.csv) · [Accord par séance](accord_jour.csv)

### Contrôle séparé des poids 2027

Les poids utilisés en 2026 et ceux destinés à 2027 sont distincts. Pour les deux versions de Per Symbol 2027, nous avons figé une seule entrée par titre au 31 décembre 2026 et appliqué les poids disponibles au 1er janvier 2027. Cet exercice mesure la proximité de deux fonctions sur les mêmes entrées. Il ne simule ni signal du 31 décembre ni ordre de janvier.

Sur 1 503 titres ayant une entrée, 1 497 ont deux probabilités, cinq aucune et KLAC uniquement celle du candidat. La corrélation vaut **0,99067**, l’écart absolu moyen **0,96 point** et 36 titres se trouvent de part et d’autre du seuil de 50 %. SFBS, SBS et HALO présentent les trois plus grands écarts. Aucun rendement 2027 n’est mesuré. [Instantané par titre](comparaison_2027.csv)

## 2. À quel stade les achats divergent-ils ?

| Remplacement à partir du lot actif | Propositions communes sur 2 301 | Séances avec changement sur 240 | Achats B29 communs sur 190 |
|---|---:|---:|---:|
| Per Symbol seul | 2 284 | 17 | 186 |
| Oracle seul, toujours 179 places | 2 185 | 108 | 94 |
| Réduction à 163 places seule | 2 068 | 164 | 106 |
| Lot candidat complet | 2 051 | 174 | 80 |

Une proposition commune signifie même symbole et même clôture. Un achat commun signifie même symbole et même date d’ouverture, quelles que soient les quantités. Le candidat fait 2 288 propositions et ouvre 199 positions. Les 80 achats communs représentent 42,11 % des 190 ouvertures du lot actif, contre 89,14 % de propositions communes. La disponibilité du capital, les positions en cours et les règles de protection amplifient la divergence.

Sur les 250 propositions actives absentes du candidat, 162 ont un rang Oracle candidat entre 164 et 179, 84 dépassent même 179 et quatre arrivent au 11ᵉ rang LONG. Cette répartition décrit leur position finale. Seuls les rejouages à un changement isolent la sensibilité à chaque règle.

**Exemple du 2 janvier.** Les deux Per Symbol donnent 53,42 % à LSPD et 52,44 % à CERT. LSPD est 165ᵉ chez l’ancien Oracle et 175ᵉ chez le nouveau. Le premier le conserve dans ses 179 places. Le second s’arrête à 163. CERT passe du 11ᵉ au 9ᵉ rang LONG. Le 5 janvier, B29 ouvre LSPD dans l’ancien lot et CERT dans le nouveau.

[Comparaison des listes](listes.csv) · [Achats appariés par titre et date](achats_lots.csv)

## 3. Origine de l’écart du portefeuille

B29 P2-P4 mixte part de 5 000 $ et termine à 4 830,00 $ avec le lot actif contre 4 259,24 $ avec le candidat. Les 32 configurations croisent cinq changements sur les 32 comptes. La colonne « isolé » remplace un seul élément du lot actif. La colonne « moyen » répartit les effets combinés sur les 120 ordres possibles de substitution, selon la méthode de Shapley. Seule la deuxième colonne d’effets s’additionne.

| Composant | Effet isolé B29 | Effet moyen B29 | Médiane des 32 effets moyens | Comptes à contribution négative |
|---|---:|---:|---:|---:|
| O · Oracle | +21,21 $ | −20,00 $ | −124,54 $ | 27 |
| I · Per Symbol | +133,13 $ | +61,57 $ | +18,42 $ | 10 |
| S · Présélection de 179 à 163 | −38,70 $ | −56,38 $ | −136,27 $ | 23 |
| V · Rendement attendu | −1 194,85 $ | −400,13 $ | −315,66 $ | 27 |
| P · P2 | −1 137,27 $ | −155,81 $ | −88,48 $ | 20 |
| **Écart complet** | | **−570,76 $** | **−654,91 $** | **29** |

Les chiffres diffèrent légèrement d’E133 car Oracle et Per Symbol étaient alors remplacés ensemble. Le montant total est inchangé. Le rang Oracle alimente aussi l’estimation de rendement et P2. Le remplacer modifie les entrées de ces calculateurs, même quand leurs poids sont fixes. L’effet moyen d’Oracle sur B29 masque une forte sensibilité aux autres choix. Son effet va de −1 118,01 à +1 623,93 $ selon le contexte. Pour E74-B5, la réduction à 163 places et P2 pèsent chacun plus de 1 000 $. L’explication de B29 ne s’applique donc pas uniformément aux autres comptes.

[32 soldes par compte](lots.csv) · [Contributions moyennes](attribution.csv) · [80 écarts selon le contexte](effets.csv)

## 4. Une faiblesse partagée par les deux Per Symbol

Les chiffres ci-dessous comparent, sur les mêmes observations mesurables, la moyenne des probabilités LONG et la fréquence de résultats nets positifs. Le résultat suppose une entrée à l’ouverture suivante, un stop de 5 %, un horizon de dix séances et des frais de 0,08 % par côté. Chaque proposition compte une fois, même si le portefeuille ne l’a pas achetée.

| Population | Probabilité active | Réalité active | Probabilité candidate | Réalité candidate |
|---|---:|---:|---:|---:|
| Univers comparable | 45,06 % | 40,47 % | 45,05 % | 40,47 % |
| Présélection Oracle respective | 37,49 % | 28,32 % | 37,39 % | 27,89 % |
| Liste LONG respective | **63,34 %** | **30,61 %** | **62,75 %** | **29,83 %** |
| LONG communs | 63,48 % | 30,48 % | 63,48 % | 30,48 % |

La surestimation est particulièrement importante parmi les titres affichant les meilleurs scores. Pour le candidat, la fréquence de gains passe de 35,47 % au T1 à 17,82 % au T4 alors que le score moyen passe de 61,35 % à 64,76 %. Ce sont les **probabilités Per Symbol**. Les 35,19 % prévus au T4 dans E134 étaient ceux du modèle de rendement attendu et de Win, en aval. Le gagnant est défini de la même façon, les prédicteurs sont différents.

Dans les deux listes LONG, 99 résultats indisponibles restent hors de ce calcul, dont 97 autour de la transition de fournisseur en octobre. Il reste 2 202 observations actives et 2 189 candidates. Le faible taux de gains ne mesure pas à lui seul la rentabilité. Le résultat net moyen par proposition mesurable est proche de zéro dans le lot actif et de −0,04 % dans le candidat. La surconfiance est commune et ne suffit pas à expliquer la différence entre les deux portefeuilles. [Contrôles par trimestre](calibration.csv)

## 5. E135 — Que se passe-t-il si on retire Win ?

La probabilité de gain du modèle de rendement attendu coïncide avec Win dans chaque lot natif. On conserve tout le rendement attendu. On fixe seulement le rang Win au milieu de chaque liste P2. Early et Tail gardent leurs coefficients et leur diviseur d’origine. Ce test modifie aussi l’amplitude du score total. E53 conserve son calcul historique.

| B29 à 5 000 $ | Avec Win | Sans Win | Écart | Repli maximal avec → sans | Comptes mieux / moins bien / stables |
|---|---:|---:|---:|---:|---:|
| Actif | 4 830,00 $ | 3 620,23 $ | −1 209,77 $ | −16,65 % → −30,53 % | 3 / 22 / 7 |
| Candidat | 4 259,24 $ | 4 423,01 $ | +163,77 $ | −33,31 % → −31,40 % | 17 / 8 / 7 |

- Sur le lot actif, modifier seulement les priorités coûte 1 338,40 $ et seulement les montants coûte 2,83 $. Leur interaction apporte 131,47 $. Le retrait de Win pénalise B29 dans trois trimestres sur quatre, notamment au T4 (−661,40 $).
- Sur le candidat, les effets sont respectivement +126,10 $, −35,83 $ et +73,51 $. Deux trimestres progressent et deux reculent. L’écart de la semaine du 20 avril atteint −236,74 $, celui de la semaine du 21 septembre +183,77 $.
- Avec les seuls cours journaliers, retirer Win produit −1 180,24 $ sur l’actif et +171,83 $ sur le candidat. À 15 000 $, le retrait coûte respectivement 3 662,98 $ et 430,49 $. Le gain du candidat à 5 000 $ est fragile.
- Le rééchantillonnage de 5 000 séries par blocs appariés de vingt séances donne un intervalle central de 95 % pour l’écart de rendement de −50,62 à −0,34 points sur l’actif et de −17,49 à +24,27 points sur le candidat dans le scénario principal. Ces intervalles décrivent la sensibilité aux périodes retenues.

[Synthèse](synthese.csv) · [Comptes](portefeuilles.csv) · [Courbes](courbes.csv) · [Semaines et trimestres](periodes.csv) · [Ouvertures B29](achats_win.csv)

## Contrôles et suite

Les témoins reproduisent les journaux et courbes d’E131. Les ordres et soldes sont rapprochés à moins d’un centime. La [méthode E131](../us_e131_20270101/methode.md) s’applique sur 251 séances du 2 janvier au 31 décembre, avec fin des signaux au 15 décembre. L’intrajournalier est partiel. L’univers a été déterminé a posteriori et les portefeuilles partagent des signaux. Les résultats décrivent la simulation historique. Ils ne constituent pas une validation prospective.

**E136 proposée — Comprendre la surconfiance après sélection.** Mesurer sur des périodes successives comment évolue l’écart entre probabilités et résultats lorsque l’on passe de l’univers au filtre Oracle, puis aux premiers rangs LONG. Distinguer une mauvaise calibration générale d’une concentration sur certains titres. Utiliser uniquement les résultats déjà arrivés à échéance à chaque date. Fixer la méthode avant tout test de correction et préserver une période indépendante pour la validation.

## Reproduction locale

Les archives E131 à E134 et les deux lots complets sont nécessaires. Les fractions des CSV sont à multiplier par cent pour les exprimer en pourcentage. Les colonnes A et N désignent le lot actif et le candidat. Chaque lettre de la décomposition désigne un composant remplacé. Les combinaisons manquantes sont générées par le script de croisement.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m scripts.research.us_e135_predict
if ($LASTEXITCODE) { throw "Échec des prévisions historiques" }
& $python -m scripts.research.us_e135_predict snapshot
if ($LASTEXITCODE) { throw "Échec du contrôle ponctuel" }
& $python -m scripts.research.us_e135_cross OS O IS I
if ($LASTEXITCODE) { throw "Échec du croisement des lots" }
& $python -m scripts.research.us_e135_replay AN
if ($LASTEXITCODE) { throw "Échec du test Win" }
& $python -m scripts.research.us_e135_compare
if ($LASTEXITCODE) { throw "Échec des comparaisons" }
& $python -m scripts.research.us_e135_report
if ($LASTEXITCODE) { throw "Échec des rapprochements" }
& $python -m scripts.research.us_e135_chart
```
