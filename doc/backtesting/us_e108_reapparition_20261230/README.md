# E108 · Dimensionner les remplacements selon la trajectoire des présélections

**Conserver E105-B en suivi virtuel.** La réapparition après deux à cinq séances d’absence, E108-B, arrive à 13,75 $ du témoin sur 178 séances au premier tarif. Elle termine 881,02 $ derrière au second tarif. Aucune variante ne satisfait les [critères définis avant simulation](protocole.md).

![Écarts avec E105-B et trajectoires des présélections sur dix séances](e108.png)

## Ce que l’on teste

Après une vente anticipée, le compte suit encore la position fictive au stop initial. Tant qu’elle serait restée ouverte, la place libérée peut servir à acheter un autre titre. E108 ajuste le montant de cet achat. Les achats ordinaires restent prioritaires et gardent leurs règles. Chaque compte démarre à 100 000 $ et gère cinq places, avec le même stop relevé qu’E105-B après la cinquième clôture si le titre est en gain.

Chaque soir, on compte combien des cinq pilotes ont retenu le titre dans leur présélection, avant leurs propositions d’achat. Les pourcentages s’appliquent au montant qu’aurait demandé la stratégie dans ce portefeuille avant l’arrondi en actions entières. Le reste demeure en liquidités.

| Compte | Part du montant prévu pour le remplacement |
|---|---|
| A · E105-B | 100 % |
| B · Réapparition | 100 % après deux à cinq séances consécutives d’absence, 75 % sinon |
| C · Régularité | Sur dix séances, 100 % dès cinq présences, 87,5 % pour trois ou quatre et 75 % pour une ou deux |
| D · Retour et accord | 100 % en cas de réapparition avec davantage de pilotes qu’avant l’absence, 87,5 % pour les autres réapparitions et 75 % sinon |
| U · Réduction uniforme | 75 % indépendamment de la présélection |

La clôture du signal fait partie de la fenêtre. Il faut sept observations pour B, D et U et dix pour C. Jusqu’à ce seuil, la taille reste à 100 %. Le contrôle U permet de comparer les règles de trajectoire à une réduction systématique. L’exposition moyenne peut varier selon la règle.

## Résultats du 3 février au 16 octobre 2026

Les frais s’appliquent à l’achat comme à la vente. Les soldes incluent les positions ouvertes. Le recul maximal mesure la pire baisse depuis un sommet en tenant compte des variations en séance.

| Compte | Solde à 0,08 % | Recul maximal | Exposition moyenne | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|---:|
| A · E105-B | **133 053,52 $** | −10,87 % | 65,70 % | **131 896,32 $** | −10,89 % |
| B · Réapparition | 133 039,77 $ | −10,90 % | 64,58 % | 131 015,30 $ | −10,92 % |
| C · Régularité | 131 859,90 $ | −10,84 % | 65,12 % | 130 835,29 $ | −10,86 % |
| D · Retour et accord | 131 555,27 $ | −10,88 % | 64,19 % | 130 339,43 $ | −10,93 % |
| U · Réduction uniforme | 129 854,69 $ | −10,83 % | 63,72 % | 129 483,40 $ | −10,85 % |

L’exposition indiquée est celle du premier tarif. Les cinq comptes effectuent chacun 147 achats sur ce parcours. Les titres et dates d’achat coïncident pour les cinq règles sur chacun des 278 couples départ et tarif. Les quantités peuvent diverger sur les achats suivants, car le capital évolue. B module directement huit des quatorze remplacements au premier tarif. Les quantités diffèrent finalement sur 60 des 147 achats face à A.

### Exemple des titres qui réapparaissent

À 0,08 %, six remplacements de B conservent 100 % du montant après une absence de deux à cinq séances. Ils rapportent ensemble 9 076,90 $ une fois les positions vendues. Les huit autres, réduits à 75 %, rapportent ensemble 45,79 $.

| Titre | Pilotes avant l’absence | Absence | Pilotes au retour | Actions A | Actions B | Actions C | Actions D | Actions U |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| INTU, 24 février | 5 | 2 séances | 2 | 42 | 42 | 42 | 37 | 32 |
| TSEM, 10 mars | 1 | 2 séances | 1 | 84 | 84 | 73 | 73 | 62 |

Les deux titres réapparaissent sans hausse du nombre de pilotes par rapport à leur dernière présence. B conserve les deux achats à 100 %, D les réduit à 87,5 %. À eux deux, ils rapportent 9 310,27 $ dans B. Les quatre autres réapparitions perdent ensemble 233,37 $. Cette somme décrit les positions du portefeuille initial. Pour évaluer ce qu’aurait fait le portefeuille sans ces achats, il faut le rejouer entièrement.

## Sans INTU et TSEM

Chaque écart ci-dessous compare la variante à E105-B **sous la même exclusion**, après recalcul des achats, tailles et sorties. Le scénario ciblé retire seulement INTU le 24 février et TSEM le 10 mars. Le scénario large retire ces deux symboles pendant les 178 séances, y compris les autres achats d’INTU. Les cinq pilotes restent inchangés.

| Scénario | Frais par côté | Solde E105-B | B − A | C − A | D − A | U − A |
|---|---:|---:|---:|---:|---:|---:|
| Complet | 0,08 % | 133 053,52 $ | −13,75 $ | −1 193,62 $ | −1 498,25 $ | −3 198,83 $ |
| Deux achats retirés | 0,08 % | 122 946,33 $ | +138,83 $ | −364,11 $ | −156,63 $ | −44,32 $ |
| Deux titres retirés | 0,08 % | 121 912,99 $ | +728,75 $ | −188,18 $ | +904,21 $ | +1 052,32 $ |
| Complet | 0,18 % | 131 896,32 $ | −881,02 $ | −1 061,04 $ | −1 556,89 $ | −2 412,92 $ |
| Deux achats retirés | 0,18 % | 120 163,32 $ | −142,28 $ | −343,73 $ | +70,34 $ | +52,29 $ |
| Deux titres retirés | 0,18 % | 117 318,16 $ | +929,43 $ | +196,67 $ | +2 256,72 $ | +2 521,83 $ |

Lorsque les deux titres sont entièrement exclus, U arrive en tête aux deux tarifs. Ce scénario change aussi des achats ordinaires. Il ne permet pas de conclure que la réapparition donne un avantage stable. Le [détail des simulations](sensitivity.csv) inclut aussi chaque exclusion isolée. Les écarts utilisent les soldes avant arrondi.

## Sensibilité à la date de départ

Une victoire correspond à un solde final supérieur au témoin à date de départ identique, même si les deux soldes sont sous 100 000 $. Sur les 139 fenêtres de quarante séances, tous les écarts médians sont nuls.

| Frais | Variante face à A | Victoires | Égalités | Défaites | Écart moyen | Recul réduit / aggravé |
|---|---|---:|---:|---:|---:|---:|
| 0,08 % | B | 61 | 28 | 50 | −54,59 $ | 62 / 13 |
| 0,08 % | C | 63 | 43 | 33 | +2,45 $ | 48 / 7 |
| 0,08 % | D | 62 | 23 | 54 | −65,38 $ | 67 / 14 |
| 0,08 % | U | 63 | 23 | 53 | −75,74 $ | 70 / 13 |
| 0,18 % | B | 58 | 29 | 52 | −54,25 $ | 62 / 14 |
| 0,18 % | C | 58 | 47 | 34 | +4,89 $ | 51 / 6 |
| 0,18 % | D | 59 | 25 | 55 | −58,02 $ | 65 / 15 |
| 0,18 % | U | 60 | 25 | 54 | −66,09 $ | 68 / 16 |

B devance U sur 12 fenêtres au premier tarif, fait jeu égal 110 fois et termine derrière 17 fois. L’avantage de 3 185,08 $ de B sur U sur le parcours principal se retrouve rarement. C limite plus souvent les reculs qu’elle ne les aggrave, avec un écart moyen de solde très faible. Aucune variante n’atteint les 70 victoires et la médiane positive requises. Une fois les deux achats ciblés retirés, B atteint 63 victoires au premier tarif et 59 au second. Les écarts médians restent nuls.

Les 139 fenêtres se chevauchent. Sur les quatre fenêtres disjointes au premier tarif, B gagne une fois et perd trois fois, C fait jeu égal une fois et perd trois fois. D et U perdent quatre fois. Les deux autres parcours longs, qui commencent le 18 et le 29 juin, donnent à B des avances de 22,48 $ et 336,00 $ sur A au premier tarif. Tous se terminent le 16 octobre. Les archives ont déjà servi aux études précédentes.

## Décision et piste E109

Conserver E98-B et E105-B en virtuel. Aucune activation d’E108. Pour E109, distinguer deux situations après une disparition de la présélection. Le cours a-t-il déjà rebondi pendant l’absence, ou commence-t-il à se redresser au retour ? Comparer les variations du titre à celles de SPY sur ces mêmes séances. Mesurer d’abord la fréquence des cas sur les achats distincts avant de tester de nouvelles tailles. Prévoir des dates inédites pour valider toute règle prometteuse.

## Contrôles et reproduction

Les 1 390 simulations principales représentent 139 départs × cinq comptes × deux tarifs. Contrôle de 48 600 achats et de 5 300 sorties sur stop relevé. Les 11 560 soldes quotidiens de A, ses ordres, ses plans et ses réservations reproduisent E107-A. Les historiques reconstruits sur les présélections d’E82 concordent avec E100. Les vérifications portent sur le calendrier, les cinq places, le nombre de pilotes, les coefficients, les montants exécutés et les sorties fictives sur barres de cinq minutes. Pour les deux dates ciblées, 16 départs comportaient au moins une des demandes exclues. Ils ont été rejoués pour chaque tarif et chaque variante. Les autres départs ne contenaient aucune demande concernée. Les 215 tests ciblés ont réussi. Joblib a utilisé le nombre de cœurs logiques après un avertissement.

[Comptes](accounts.csv) · [Soldes](daily.csv) · [Comparaisons](paired.csv) · [Fenêtres disjointes](disjoint.csv) · [Soldes par horizon](effects.csv) · [Critères](decision.csv) · [Grands gagnants](contributions.csv)

[Présélections et coefficients](requests.csv) · [Remplacements](replacements.csv) · [Quantités](entries.csv) · [Positions](lots.csv) · [Ordres](orders.csv) · [Sorties fictives](shadow.csv) · [Réservations](locks.csv)

[Comparaisons sans les deux achats](omitted_pairs.csv) · [Soldes après exclusion](omitted_effects.csv) · [Fenêtres disjointes après exclusion](omitted_disjoint.csv) · [Empreintes de contrôle](manifest.json)

Depuis la racine du projet, avec l’environnement existant et les archives locales, exécuter dans cet ordre.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e108_replay
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e108_review
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e108_sensitivity
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e108_chart
.\.venv\Scripts\python.exe -X utf8 -m pytest --no-cov -o addopts= -q tests/test_us_e108_reapparition.py
```
