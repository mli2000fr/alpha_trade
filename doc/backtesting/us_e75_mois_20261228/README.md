# E75 · Que reste-t-il de la protection si on la suspend un mois ?

**B5 + E68-C passe le test principal, avec les positions du 17 juin conservées. C5 + E71-D passe le test du démarrage en liquidités.** Le classement s’inverse selon le point de départ. Conserver les deux paires en observation permet de voir ce qui se produit sur des séances nouvelles. Ces simulations ne justifient aucune modification des ordres.

[Suivi virtuel E74](suivi_e74.md) · [Protocole avant calcul](protocole.md) · [Étude précédente](../us_e74_exposition_20261228/README.md)

## Ce que mesure le test

Les deux pilotes proposent des titres et un montant par achat. La protection peut réduire ce montant quand le portefeuille baisse. Pour vérifier si le résultat repose sur un seul mois, on remplace cette décision par 90 % du montant proposé pendant le mois choisi. On conserve les titres en portefeuille et la protection mixte commune. On recalcule chaque séance suivante avec les liquidités, les positions et les alertes qui en résultent.

Le compte de référence F90 applique 90 % à chaque proposition pendant toute la période. Un écart de +527 USD signifie que le compte termine 527 USD au-dessus de F90. Il peut quand même avoir perdu de l’argent. F90 est un contrôle de recherche distinct des deux témoins virtuels, qui utilisent le montant habituel (N).

## Poursuite du 18 juin au 16 octobre 2026

Les 84 séances commencent avec les cinq positions, les liquidités et l’état du risque de la stratégie à la clôture du 17 juin. Chaque paire partage exactement son état de départ. Les deux pilotes ont déjà suivi des parcours différents depuis janvier.

| À 0,08 % de frais par côté | Capital au départ | Solde dynamique | Rendement | Recul maximal | Solde F90 | Recul F90 |
|---|---:|---:|---:|---:|---:|---:|
| C5 + E71-D | 132 875 $ | 130 449 $ | −1,83 % | −13,96 % | 128 819 $ | −13,56 % |
| B5 + E68-C | 147 712 $ | 140 419 $ | −4,94 % | −12,31 % | 137 641 $ | −13,73 % |

**Les deux stratégies ont perdu de l’argent sur ces 84 séances.** B5 a davantage limité sa perte par rapport à son propre F90. C5 a perdu une fraction plus faible de son capital initial.

![Écart de chaque simulation face à F90](e75.png)

Le [critère annoncé](protocole.md) exige de finir strictement devant F90 avec une dégradation du recul maximal limitée à un point, aux deux tarifs, sans suspension puis avec chaque suspension. Juin et octobre sont partiels.

| Pilote | Frais par côté | Avance intacte | Mois le plus sensible | Avance après cette suspension | Suspensions réussies |
|---|---:|---:|---|---:|---:|
| C5 + E71-D | 0,08 % | +1 629 $ | Juillet | −471 $ | 4/5 |
| C5 + E71-D | 0,18 % | +1 686 $ | Juillet | −180 $ | 4/5 |
| B5 + E68-C | 0,08 % | +2 778 $ | Septembre | +527 $ | 5/5 |
| B5 + E68-C | 0,18 % | +4 380 $ | Septembre | +1 106 $ | 5/5 |

- **Juillet pour C5.** À 0,08 %, le compte intact devance le compte suspendu de 757 $ fin juillet. L’écart atteint 2 100 $ le 16 octobre. Les 1 343 $ supplémentaires se forment après juillet malgré des multiplicateurs identiques sur les propositions suivantes. Le capital disponible et les positions continuent à produire leurs effets.
- **Septembre pour B5.** L’écart entre le compte intact et le compte suspendu est de 2 533 $ fin septembre, puis 2 251 $ à la fin du test. La suspension efface environ 81 % de l’avantage sur F90. La marge de recul maximal face à F90 tombe de 1,42 à 0,01 point.
- **Septembre pour C5.** L’avance sur F90 passe de 1 629 $ à 1 413 $ à 0,08 %. L’écart observé sur la seule séance du 14 septembre dans E74 ne permettait pas de prévoir l’effet du mois entier.

Les montants des différentes suspensions ne s’additionnent pas. Chaque ligne représente un parcours complet. Avec des frais différents, les comptes évoluent aussi différemment avant le 18 juin.

## Le point de départ change la conclusion

Le tableau donne le plus petit écart final sur les suspensions à 90 % face à F90, en dollars, à chaque tarif. Le contrôle complémentaire examine toutes les suspensions à 100 % face à N, aux deux tarifs, avec la même limite de recul. La règle intacte doit aussi satisfaire les critères.

| Période et pilote | À 0,08 % | À 0,18 % | Critère F90 | Critère N |
|---|---:|---:|---|---|
| 5 janvier, 100 000 $ · C5 | +320 | +386 | Oui | Non |
| 5 janvier, 100 000 $ · B5 | +2 945 | +3 069 | Oui | Non |
| 18 juin, positions conservées · C5 | −471 | −180 | Non | Oui |
| 18 juin, positions conservées · B5 | +527 | +1 106 | Oui | Oui |
| 18 juin, 100 000 $ en liquidités · C5 | +2 171 | +1 818 | Oui | Oui |
| 18 juin, 100 000 $ en liquidités · B5 | −1 017 | −1 522 | Non | Non |

Le redémarrage de juin remet aussi le pilote à zéro. Il ne permet donc pas d’isoler à lui seul l’effet des positions héritées. Le suivi virtuel commence lui aussi en liquidités. Les archives E49 sont les mêmes que dans les expériences précédentes. Les simulations se recouvrent, avec une seule année partielle et cinq mois dans le test principal. Rien ici ne permet de prédire une saisonnalité de juillet ou de septembre.

## Vérification et reproduction

196 parcours, dont 36 contrôles rapprochés d’E74 et 160 suspensions. Les 26 952 valorisations quotidiennes et 27 826 propositions incluent les répétitions entre scénarios. Vérification des dates, du risque calculé à la clôture précédente, des propositions communes, des capitaux initiaux et des trajectoires avant intervention. Deux exécutions ont produit les 12 fichiers CSV de calcul à l’identique.

```text
python -m scripts.research.us_e75_replay
python -m scripts.research.us_e75_review
python -m pytest tests/test_us_e75_mois.py
```

[Critères par période](summary.csv) · [Effets par mois](effects.csv) · [Comptes](accounts.csv) · [Valorisations](daily.csv) · [Propositions](proposals.csv) · [Empreintes des fichiers](manifest.json)

Dans les CSV, `whole` commence en janvier, `ongoing` conserve le portefeuille du 17 juin et `fresh` redémarre le 18 juin en liquidités. `gain` mesure le solde après suspension moins celui du contrôle permanent. `impact` mesure le solde intact moins celui après suspension. `after` mesure la variation de cet écart après la dernière clôture du mois. `changed_after` compte les propositions ultérieures dont au moins un multiplicateur a changé. Un écart de recul positif indique une baisse moins profonde.
