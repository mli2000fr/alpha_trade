# E107 · Filtrer les remplacements anticipés

**Conserver E105-B comme témoin en suivi virtuel. Aucune variante E107 ne franchit les [critères fixés avant simulation](protocole.md).** Sur le parcours principal, onze des quatorze remplacements d’E105-B ont une seule voix et trois en ont deux. Aucun ne satisfait les trois filtres testés, même pris séparément. La progression exigée sur quatre séances est trop rare pour établir son utilité.

![Soldes des quatre comptes et résultats des remplacements d’E105-B](e107.png)

## Ce que l’on compare

Les quatre comptes de 100 000 $ reprennent les mêmes demandes classées et le même stop. Si la cinquième clôture dépasse le prix d’achat, le stop remonte de −5 % à −2,5 % à partir de la séance suivante. Au bout de dix séances complètes, la position restante est vendue à l’ouverture. Une vente anticipée crée une place conditionnelle tant que le titre aurait survécu avec le stop initial. Le moteur vérifie ce seuil au fil des séances et utilise les places ordinaires en premier. Les filtres disparaissent dès la sortie fictive, ou dès qu’un achat a consommé cette place.

- **A · E105-B** peut remplacer un titre dès qu’une demande classée est exécutable.
- **B** exige au moins trois pilotes favorables sur cinq pour utiliser la place en avance.
- **C** en exige au moins quatre.
- **D** reprend la trajectoire d’E100-B. Les voix sur quatre séances consécutives doivent être stables ou croissantes, avec une hausse finale et au moins une voix la veille. Ainsi 0 → 1 → 1 → 2 est admissible, tandis que 0 → 0 → 0 → 2 ne l’est pas. Les votes sont connus à la clôture précédente.

## Parcours de 178 séances du 3 février au 16 octobre 2026

Les frais sont appliqués à chaque achat et à chaque vente. Les soldes incluent les positions ouvertes. Le recul maximal mesure la pire baisse depuis un sommet en tenant compte des variations en séance.

| Compte | Solde à 0,08 % | Recul maximal | Remplacements | Solde à 0,18 % | Recul maximal | Remplacements |
|---|---:|---:|---:|---:|---:|---:|
| A · E105-B | **133 053,52 $** | **−10,87 %** | 14 | **131 896,32 $** | **−10,89 %** | 13 |
| B · ≥ 3 voix | 116 289,84 $ | −11,00 % | 1 | 104 927,01 $ | −11,71 % | 1 |
| C · ≥ 4 voix | 116 289,84 $ | −11,00 % | 1 | 104 927,01 $ | −11,71 % | 1 |
| D · Progression | 122 622,00 $ | −11,00 % | 0 | 112 600,27 $ | −11,71 % | 0 |

À 0,08 %, A réalise 147 achats au total, B et C 142 chacun, D 138. La dernière colonne de chaque tarif ne compte que les achats réalisés sur une place encore conditionnelle. Les variantes conservent chacune sept des dix meilleures entrées de A. Les dates d’achat de TSEM, SHAK et ATRO manquent dans les trois comptes. Seule l’entrée de TSEM parmi ces trois était directement un remplacement dans A. Les autres écarts viennent de la succession des achats et des sorties.

B et C suivent exactement le même parcours aux deux tarifs pour ce départ. Au premier tarif, sur 79 demandes examinées par chacun sur une place conditionnelle, 70 avaient une voix, huit en avaient deux et une en avait quatre. Ce dernier achat, TRIP le 15 septembre, perd 546,95 $. Sur les 84 demandes de D, aucune ne satisfait la règle de progression. Chaque portefeuille évolue indépendamment après la première divergence. Les demandes examinées peuvent donc changer.

## Stabilité sur 139 départs de quarante séances

Une victoire correspond à un solde final supérieur à celui de A pour la même date de départ. Ces fenêtres se chevauchent et ne sont pas indépendantes.

| Tarif | Variante | Victoires | Égalités | Défaites | Écart médian | Écart moyen |
|---|---|---:|---:|---:|---:|---:|
| 0,08 % | B | 53 | 26 | 60 | 0 $ | −366,27 $ |
| 0,08 % | C | 52 | 23 | 64 | 0 $ | −479,14 $ |
| 0,08 % | D | 53 | 24 | 62 | 0 $ | −464,18 $ |
| 0,18 % | B | 47 | 27 | 65 | 0 $ | −519,08 $ |
| 0,18 % | C | 44 | 25 | 70 | −3,37 $ | −650,32 $ |
| 0,18 % | D | 45 | 25 | 69 | 0 $ | −595,32 $ |

A devance les trois variantes sur les quatre fenêtres disjointes aux deux tarifs. Ces quatre observations restent peu nombreuses. À 0,08 %, B, C et D finissent chacune 2 713,02 $ derrière A en partant le 18 juin et 1 105,94 $ devant en partant le 29 juin. Aucune variante ne réduit le recul maximal face à A sur les trois parcours longs, quel que soit le tarif.

**La règle D se déclenche parfois.** Sur l’ensemble des 139 simulations au premier tarif, en incluant les prolongations des trois parcours longs, D réalise 19 remplacements dans 16 comptes, correspondant à 13 couples date et titre distincts. A en réalise 303, B 38 et C 10. Les trois seuils réduisent considérablement l’échantillon. Ce test laisse ouverte la question de l’utilité d’autres trajectoires.

## Pourquoi deux gagnants changent la conclusion

Sur les 14 remplacements de A à 0,08 %, sept sont bénéficiaires et sept déficitaires. Le résultat net réalisé est de **+9 131,35 $**. TSEM le 10 mars avec une voix rapporte 4 826,55 $ et INTU le 24 février avec deux voix rapporte 4 483,72 $. Les douze autres cumulent −178,93 $. Ces montants isolés n’incluent pas les effets des achats suivants.

Dans un [test supplémentaire](sensitivity.csv) choisi après observation, on interdit uniquement les achats désignés, puis on recalcule tout le portefeuille, y compris les achats ultérieurs. Les variantes de comparaison restent inchangées.

| Simulation de A à 0,08 % | Solde | Avance sur D |
|---|---:|---:|
| Complète | 133 053,52 $ | +10 431,53 $ |
| Sans TSEM du 10 mars | 125 282,91 $ | +2 660,91 $ |
| Sans INTU du 24 février | 122 946,33 $ | +324,33 $ |
| Sans les deux | 122 946,33 $ | +324,33 $ |

Les écarts sont calculés avant arrondi. Au tarif de 0,18 %, les deux meilleurs remplacements sont TSEM et ALGT. En les retirant ensemble, A finit à 116 713,39 $, soit 4 113,13 $ devant D. Ce diagnostic mesure une dépendance à quelques opérations et ne fournit pas de règle pour les choisir à l’avance.

### Pourquoi D diffère de l’attente E106-C

À 0,08 %, D finit 6 065,45 $ devant E106-C malgré zéro remplacement anticipé. Le 31 mars, la sortie à échéance de TWO libère une place ordinaire. D y rachète ALGT, vendu la veille. E106-C interdit de racheter ce titre pendant son suivi fictif, même sur une autre place. La ligne ALGT rapporte 1 798,15 $ et les décisions ultérieures divergent. Le gain de 6 065,45 $ ne peut donc pas être attribué à la progression du consensus.

Deux simulations de contrôle reproduisent chaque solde quotidien du parcours principal aux deux tarifs. Interdire tous les remplacements anticipés mais autoriser ces rachats reproduit D. Interdire également les rachats pendant le suivi fictif reproduit E106-C.

## Piste E108

Les 14 remplacements de A à 0,08 % n’avaient **aucune voix la veille** dans les propositions d’achat. En revanche, 11 des 14 titres figuraient dans une présélection d’au moins un pilote au cours des trois séances précédentes. INTU et TSEM y apparaissaient tous les deux. Cette comparaison exploratoire utilise les [présélections archivées](shortlists.csv).

Tester une modulation du montant selon la trajectoire de présence dans les présélections sur plusieurs séances. Garder les achats possibles, comparer un montant réduit et le montant normal, puis vérifier la sensibilité aux plus gros gagnants. Les archives ont déjà servi à de nombreuses expériences. Une validation sur de nouvelles dates reste nécessaire. Le batch et les portefeuilles virtuels restent inchangés.

## Contrôles et reproduction

1 112 comptes, 38 303 achats et 4 205 sorties sur stop relevé vérifiées sur les barres de cinq minutes. Les 11 560 observations quotidiennes de A, ses ordres, ses plans et ses contrôles à cinq séances reproduisent E105-B. Les votes complets d’E98 retrouvent les trajectoires d’E100. Le contrôle vérifie les dates des sorties fictives, les remplacements exécutés, la limite de cinq places et les liquidités couvrant les réservations. Les 192 tests ciblés ont réussi. Joblib a utilisé le nombre de cœurs logiques après un avertissement.

[Comptes](accounts.csv) · [Soldes](daily.csv) · [Comparaisons](paired.csv) · [Fenêtres disjointes](disjoint.csv) · [Soldes par horizon](effects.csv) · [Décision](decision.csv) · [Grands gagnants](contributions.csv)

[Demandes et votes](requests.csv) · [Remplacements examinés](replacements.csv) · [Réservations](locks.csv) · [Capacité disponible](ledger.csv) · [Sorties fictives](shadow.csv) · [Positions](lots.csv) · [Ordres](orders.csv) · [Empreintes de contrôle](manifest.json)

Depuis la racine du projet, avec l’environnement existant et les archives locales, exécuter dans cet ordre.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e107_replay
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e107_review
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e107_sensitivity
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e107_chart
.\.venv\Scripts\python.exe -X utf8 -m pytest --no-cov -o addopts= -q tests/test_us_e107_remplacement.py
```
