# E61 · Quels titres le filtre LONG écarte-t-il trop tôt ?

**Bilan du 28 décembre 2026. E61-B est la piste prioritaire pour la suite.** Sur 198 séances, le mélange à parts égales des rangs Oracle et Per Symbol, avec maintien du seuil strict de 50 %, termine à 132 360 $ contre 97 926 $ pour E49. Les 12 grands gagnants que cette variante a achetés en dehors de la liste de référence se situaient entre les rangs LONG 11 et 18. Le gain varie selon la période. Aucune variante ne satisfait tous les [critères de suivi annoncés](protocole.md). Aucun portefeuille ajouté et aucune modification du batch.

![Capital des portefeuilles et proportion des fenêtres de 40 séances qui battent E49](e61.png)

## Ce que les variantes changent

Chaque soir, E49 classe les 179 candidats Oracle. A conserve sa sélection exacte. Les autres variantes gardent le même nombre de titres que A, entre 7 et 10, et exigent un modèle LONG disponible avec une AUC de calibration au moins égale à 0,50. L’AUC mesure la qualité du classement pendant la calibration. Elle est distincte de la probabilité LONG du jour.

| Variante | Construction de la liste avant le pilote |
|---|---|
| A · E49 | Sélection historique du modèle actuellement étudié. |
| B · Rangs à parts égales | Parmi les probabilités LONG supérieures à 50 %, classer par moyenne des rangs Oracle et LONG. |
| C · Sans seuil | Même combinaison sur tous les scores admissibles. Les rangs sont recalculés dans cette population élargie. |
| D · Deux places | Remplacer les deux derniers de A par les deux meilleurs rangs Oracle admissibles écartés ce soir-là. |
| E · Places variables | Remplacer zéro, un ou deux titres selon le régime normal, dégradé ou inversé. |
| R · Contrôle E60 | Garder A en régime normal, appliquer C en régime dégradé, puis donner 75 % du poids au rang Oracle en régime inversé. |

Les places concernent la liste de candidats. Le pilote dispose d’au plus cinq positions et peut ne rien acheter. La règle E60 est recalculée avec les seuls scores E49, à partir de janvier, sans importer les alertes historiques de l’ancien lot. On compte 47 séances normales, 115 dégradées et 36 inversées. Le régime normal sert également au démarrage lorsque les données manquent.

## Résultats des portefeuilles

Départ de 100 000 USD en liquidités par compte. Signaux du 2 janvier au 15 octobre 2026, achats du 5 janvier au 16 octobre. Les frais sont appliqués par côté. Le recul maximal tient compte des valorisations en séance. Les trois dernières colonnes correspondent aux frais de 0,08 %. Un grand gagnant désigne une position clôturée avec un gain net d’au moins 15 % du montant d’achat.

| Variante | Capital à 0,08 % | Capital à 0,18 % | Recul maximal | Achats | Grands gagnants |
|---|---:|---:|---:|---:|---:|
| A | 97 926 $ | 93 475 $ | −21,80 % | 156 | 17 |
| **B** | **132 360 $** | **126 262 $** | **−20,16 %** | **159** | **25** |
| C | 119 766 $ | 113 991 $ | −28,31 % | 175 | 24 |
| D | 92 924 $ | 88 094 $ | −19,52 % | 173 | 18 |
| E | 104 791 $ | 100 380 $ | −14,35 % | 153 | 16 |
| R | 116 291 $ | 107 822 $ | −27,81 % | 179 | 18 |

### L’apport des titres classés au-delà de la dixième place

B modifie 502 des 1 893 candidatures de A. Parmi ses 159 achats, 50 portent sur un titre absent de A à la même date. Les 50 étaient classés de la 11e à la 23e place par Per Symbol et dépassaient déjà 50 % de probabilité LONG. Ces 50 positions sont clôturées. Les 16 gains représentent 66 935 $ et les 34 autres résultats −34 658 $, soit **+32 278 $ réalisés** avant arrondi des composantes. Les treize autres grands gagnants de B proviennent de titres présents sur la liste A. Les gains réalisés par sous-groupe ne mesurent pas exactement l’effet du remplacement, car une entrée modifie les places disponibles et les opérations suivantes.

| Achat simulé par B | Rang LONG initial | Score LONG | Gain net sur la position |
|---|---:|---:|---:|
| TSEM, 11 mars | 17 | 52,26 % | +63,12 % |
| RMBS, 31 mars | 11 | 56,77 % | +46,95 % |
| SA, 26 mars | 18 | 53,87 % | +29,99 % |
| W, 9 juin | 12 | 58,73 % | +25,10 % |

B gagne moins souvent que A, avec 47 positions positives sur 157 clôturées contre 55 sur 154. Ses gains importants font la différence. En retirant GLW, W et TSEM, ses trois premiers contributeurs réalisés, des propositions de tous les comptes sans les remplacer, B finit à 104 811 $ et A à 96 459 $. L’avantage passe de 34 435 $ à 8 353 $ avant arrondi. Le retrait est effectué après observation, avec des propositions de pilotes figées.

### Que se passe-t-il sous 50 % ?

Dans C, 96 achats portent sur des scores inférieurs ou égaux à 50 %. Les 94 positions de ce groupe déjà clôturées comptent 11 grands gagnants mais cumulent **−12 272 $**. Les 31 achats de C écartés par A tout en dépassant 50 % rapportent ensemble **+28 276 $ réalisés**. Supprimer le seuil change également les priorités P2 et les positions futures. On ne peut pas attribuer toute la différence B–C aux seuls achats sous le seuil.

## La date de départ change la conclusion

Les deux premières colonnes repartent chacune de 100 000 $ et de pilotes neufs. Les trois suivantes comptent les résultats strictement supérieurs à A sur les mêmes dates, avec 0,08 % de frais. Les 25 départs décalent la première séance de zéro à 24 séances et conservent la fin du 16 octobre. Les fenêtres de 40 séances restent entièrement dans leur période.

| Variante | 5 janvier au 17 juin | 18 juin au 16 octobre | Départs décalés | 40 séances, première période | 40 séances, seconde période |
|---|---:|---:|---:|---:|---:|
| A | 110 231 $ | 82 462 $ | — | — | — |
| B | 149 874 $ | 87 774 $ | 20/25 | 66/75 | 19/45 |
| C | 148 816 $ | 99 631 $ | 22/25 | 69/75 | 24/45 |
| D | 109 607 $ | 89 757 $ | 5/25 | 48/75 | 16/45 |
| E | 106 259 $ | 98 324 $ | 12/25 | 37/75 | 28/45 |
| R | 143 174 $ | 94 605 $ | 24/25 | 66/75 | 15/45 |

Toutes les variantes perdent de l’argent au redémarrage de juin. B échoue uniquement au critère de majorité sur les fenêtres de la seconde période. Son écart médian face à A y est de −1 304 $. C dépasse la référence sur les trois séries de départs, mais augmente le recul maximal aux deux tarifs. E présente le plus petit recul continu, avec une avance insuffisamment stable. D réduit le solde sur le parcours continu. R est sensible à la période et accentue les pertes depuis le sommet.

## Contrôles et limites

- Le lot E49 est `model-factory-20261227104347-f84316`. La couverture commune s’arrête le 16 octobre selon E52. A reproduit la référence E54 à un pilote, y compris les résultats des fenêtres de 40 séances. Les deux tarifs ont été vérifiés sur les trois parcours principaux. L’espérance et les scores P2 de la liste A ont été rapprochés des archives, dont 81 candidatures écartées par le contrôle des 60 rendements.
- L’espérance est calculée titre par titre. Les rangs, P2, P4 et les pilotes sont recalculés séparément. Chaque compte gère ses positions entières, ses stops, sa protection mixte et ses liquidités. Les décisions sont préparées avec les données disponibles à la clôture, pour l’ouverture suivante. Les comptes redémarrés conservent l’information de marché alors disponible et réinitialisent les positions et la mémoire P4.
- Les données intrajournalières à cinq minutes sont complétées lorsque nécessaire par la convention quotidienne E52. Sur les séances d’entrée, 14 achats de B sur 159 et 13 de A sur 156 ont recours aux prix quotidiens de substitution. Une séance partiellement couverte est comptée séparément dans les fichiers de travail. Aucune nouvelle collecte externe.
- Les variantes C, D, E et R appliquent les modèles d’espérance et P2 à des profils parfois absents de la sélection historique d’entraînement. Les fenêtres de test se chevauchent et ces données ont déjà servi aux études précédentes. Les 900 simulations et 72 retraits de contributeurs ne représentent pas 972 périodes indépendantes.
- La plage des rangs 11 à 18 a été découverte en examinant les gains. Pour une prochaine étude, tester des limites de classement fixées à l’avance et comparer l’effet du nombre de places au poids accordé à Oracle. Une période nouvelle sera nécessaire pour confirmer le résultat.

## Reproduction

Depuis la racine du projet, avec l’environnement Python du projet, les poids E49 et les archives locales, exécuter dans cet ordre les modules suivants via `python -m`. Les étapes 1 et 3 nécessitent la lecture de la base MySQL locale. Les autres utilisent les fichiers archivés dans `artifacts/research/us_e61_selection/20261228-v1`.

1. `scripts.research.us_e61_inputs inputs`
2. `scripts.research.us_e61_selection`
3. `scripts.research.us_e61_inputs tapes`
4. `scripts.research.us_e61_scores`
5. `scripts.research.us_e61_replay`
6. `scripts.research.us_e61_review`

[Régimes](regimes.csv) · [Sélections](selections.csv) · [Scores](scores.csv) · [Achats et rangs LONG](trades.csv) · [Contributions](summary.csv) · [Comptes](accounts.csv) · [Soldes](equity.csv) · [Robustesse](sensitivity.csv) · [Retraits](omissions.csv) · [Contrôles](manifest.json)
