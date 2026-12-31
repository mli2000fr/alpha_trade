# E73 · La protection de C5 tient-elle si deux titres perdent leur exception ?

**Les quatre variantes réduisent le recul maximal du compte habituel dans les 5 720 simulations par paire.** Elles terminent toutes devant la protection E68-C. Face au compte habituel, les résultats dépendent du départ. Pour E71-D à 0,08 %, l’écart de capital final est de −315 USD en partant en janvier et de +4 506 USD en repartant en liquidités en juin, avant toute suspension. Aucune variante ne satisfait tous les [critères prévus](protocole.md).

![Écarts de capital et de recul maximal pour les paires dont les deux titres bénéficiaient de la règle dans le compte initial](e73.png)

Sur le graphique, chaque point correspond à une suspension simultanée sur deux titres ayant bénéficié d’une exception sur une proposition initiale. À droite du zéro, le compte termine devant le compte habituel. Plus le point est haut, plus la baisse depuis un précédent sommet est réduite. Les étoiles indiquent E71-D avec toutes ses exceptions.

## Ce qui a été rejoué

La [sélection C5](../us_e64_oracle_20261228/README.md) accorde un bonus aux titres dont le rang Oracle s’améliore sur cinq séances. Elle ne pénalise pas ceux dont le rang se dégrade. Les six comptes ont le même pilote C5, cinq places, 100 000 USD au départ et la protection mixte habituelle. Le compte N conserve le montant habituel. E68-C réduit les nouveaux achats quand le compte baisse et attend une confirmation pour les rétablir.

Sur un titre en retard sur SPY depuis cinq et vingt séances, [E71-D](../us_e71_rebonds_20261228/README.md) restitue la totalité de la réduction si le titre perd au moins 5 % en cinq séances ou 10 % en vingt et si sa probabilité LONG Per Symbol progresse sur cinq séances. Les variantes [E72](../us_e72_progression_20261228/README.md) restituent 25 %, 50 % ou 75 % de la réduction. Pour 10 000 USD prévus et 5 000 USD protégés, cela donne respectivement 6 250, 7 500 ou 8 750 USD avant protection mixte et contraintes de liquidités.

**Suspendre deux exceptions** signifie que les deux titres restent proposés et peuvent être achetés au montant protégé. Les autres continuent de bénéficier de la règle. Chaque compte recalcule ses montants, ses frais et ses alertes. Tous les signaux utilisés pour ces exceptions précèdent l’ouverture. Aucun ordre réel.

## Résultats avant suspension

Du 5 janvier ou du 18 juin au 16 octobre 2026. Les colonnes de recul indiquent la pire baisse depuis un sommet pour les comptes à 0,08 % de frais par côté. Les deux dernières colonnes utilisent 0,18 % par côté. Soldes en USD, positions ouvertes comprises.

| Compte C5 | Janvier à 0,08 % | Recul | Juin à 0,08 % | Recul | Janvier à 0,18 % | Juin à 0,18 % |
|---|---:|---:|---:|---:|---:|---:|
| N · Habituel | **130 764** | −15,00 % | 97 495 | −16,61 % | **125 124** | 95 710 |
| E68-C | 124 692 | −14,08 % | 98 548 | **−12,32 %** | 119 489 | 97 286 |
| E72-A · 25 % | 126 247 | −13,97 % | 99 315 | −12,37 % | 120 814 | 97 969 |
| E72-B · 50 % | 127 738 | **−13,89 %** | 100 370 | −12,51 % | 122 457 | 98 499 |
| E72-C · 75 % | 128 815 | −14,02 % | 101 398 | −12,35 % | 123 620 | 99 196 |
| E71-D · 100 % | 130 449 | −13,96 % | **102 001** | −12,54 % | 124 629 | **100 332** |

E71-D termine devant les trois restitutions partielles sur les quatre parcours. Au départ de janvier à 0,08 %, le compte habituel conserve une avance de 315 USD, avec un recul plus profond de 1,04 point. La période de juin illustre la différence entre améliorer le rendement et réduire au maximum les pertes. E68-C y subit le plus faible recul, et E71-D obtient le meilleur solde.

### Juin avec et sans redémarrage

Les six comptes lancés en janvier détiennent cinq positions à la clôture du 17 juin. La même période du 18 juin au 16 octobre donne des résultats différents selon qu’ils poursuivent leur parcours ou repartent en liquidités. Frais de 0,08 % par côté.

| Compte | Capital au 17 juin | Rendement en conservant le compte | Rendement en repartant de 100 000 USD |
|---|---:|---:|---:|
| N | 134 640 | −2,88 % | −2,51 % |
| E68-C | 133 372 | −6,51 % | −1,45 % |
| E72-A | 133 277 | −5,27 % | −0,68 % |
| E72-B | 133 023 | −3,97 % | +0,37 % |
| E72-C | 132 902 | −3,07 % | +1,40 % |
| E71-D | 132 875 | −1,83 % | +2,00 % |

E71-D réduit la perte du compte existant d’environ 1,05 point face à N. Le départ en liquidités change aussi les positions et l’historique des alertes. L’écart mesuré ne permet pas d’isoler l’effet de ces deux facteurs.

## Suspension simultanée des exceptions

VSEC et CIEN sont les deux titres les plus influents d’après les retraits individuels d’E72 sur les comptes de janvier. Pour les quatre variantes et les deux tarifs, cette paire entraîne aussi la plus forte baisse du solde final parmi toutes celles de janvier.

| Départ de janvier, 0,08 % | Solde avec VSEC et CIEN protégés | Écart face à E68-C | Écart face à N |
|---|---:|---:|---:|
| E72-A | 125 158 | +466 | −5 605 |
| E72-B | 125 519 | +827 | −5 245 |
| E72-C | 125 477 | +784 | −5 287 |
| E71-D | 125 988 | +1 296 | −4 776 |

Pour E71-D, la suspension simultanée réduit le solde de 4 460 USD. Les deux retraits individuels additionnés suggéraient 4 369 USD. Les 91 USD supplémentaires proviennent du changement de trajectoire. Les écarts sont calculés avant arrondi.

### Et si les deux titres décisifs changent ?

Les propositions avec signal D concernent 35 symboles au départ de janvier, soit 595 paires, et 16 au départ de juin, soit 120 paires. Chaque paire est simulée sur quatre variantes à deux tarifs. Certaines n’ont aucun effet car les titres auraient déjà été achetés à taille normale. Nous distinguons donc les **1 650 cas où les deux titres avaient une exception sur une proposition initiale**. Tous restent devant E68-C avec un recul moins profond que N. Parmi eux, 590 terminent aussi devant N. Ces scénarios se recouvrent et leur proportion ne mesure pas une probabilité de réussite future.

Le tableau donne le plus petit avantage en USD sur E68-C parmi toutes les paires. La dernière colonne indique la plus petite réduction du recul maximal face à N sur les quatre parcours et leurs suspensions. Le scénario le plus défavorable au capital peut différer de celui du recul maximal.

| Variante | Janvier 0,08 % | Janvier 0,18 % | Juin 0,08 % | Juin 0,18 % | Recul évité face à N, au minimum |
|---|---:|---:|---:|---:|---:|
| E72-A | +466 | +287 | +276 | +143 | 0,79 point |
| E72-B | +827 | +851 | +566 | +305 | 0,68 point |
| E72-C | +784 | +1 043 | +820 | +506 | 0,47 point |
| E71-D | +1 296 | +1 022 | +1 037 | +845 | 0,34 point |

En juin, seule VSEC bénéficie initialement d’une exception parmi VSEC et CIEN à 0,08 %. Pour E71-D, le pire duo pour le capital devient **STX et VSEC**. Le compte termine alors à 99 585 USD, soit 2 090 USD devant N, tout en perdant 415 USD sur son capital de départ. Le plus fort recul est obtenu avec FLEX et SANM, à −12,91 %. Au départ de janvier, FLEX et MKSI produisent le plus fort recul d’E71-D, à −14,58 %.

À 0,08 % en juin, les deux premiers contributeurs individuels d’E72-C sont STX et PLAB. Les suspendre ensemble donne 99 722 USD. STX et VSEC donnent un solde inférieur de 354 USD. Ce résultat explique l’intérêt de vérifier toutes les paires. Sur l’ensemble des 5 720 scénarios, le recul est inférieur à celui d’E68-C dans 4 273 cas. La protection est donc plus systématique face à N que face à E68-C.

## Robustesse aux dates de départ

Victoires strictes à 0,08 %. Chaque cellule indique le nombre obtenu avec toutes les exceptions puis avec VSEC et CIEN maintenus au montant protégé. Les 25 départs vont du 5 janvier au 9 février. Les fenêtres récentes couvrent 40 séances chacune et se chevauchent.

| Variante | Face à E68-C sur 25 départs | Face à E68-C sur 45 fenêtres récentes | Face à N sur 25 départs | Face à N sur 45 fenêtres récentes |
|---|---:|---:|---:|---:|
| E72-A | 22 → 17 | 30 → 32 | 1 → 1 | 17 → 17 |
| E72-B | 24 → 18 | 28 → 30 | 1 → 1 | 15 → 15 |
| E72-C | 25 → 18 | 29 → 32 | 2 → 1 | 18 → 18 |
| E71-D | 25 → 19 | 29 → 32 | 10 → 1 | 22 → 19 |

Sur les 75 premières fenêtres, E71-D dépasse N 12 fois avec toutes les exceptions et 11 fois avec le duo protégé. Sur les 45 dernières, il manque une victoire à E71-D pour obtenir la majorité face à N avant suspension. Les égalités ne sont pas des gains.

## Décision et limites

Les quatre variantes remplissent les critères de résistance face à E68-C et de réduction du recul face à N. Aucune ne démontre l’avantage de rendement exigé face à N. **Pas d’ajout au suivi virtuel.** La comparaison concerne le pilote C5 uniquement. Le modèle E49 et les archives ont déjà servi à repérer cette piste. Le choix du duo fixe est rétrospectif. La répétition des calculs contrôle leur reproductibilité et ne fournit pas de nouvelles observations de marché.

Pour E74, la question la plus directe est de savoir si l’avantage de protection d’E71-D subsiste à exposition comparable. Comparer les règles à une réduction uniforme des achats, calibrée uniquement sur les séances précédentes, puis mesurer le rendement et le recul sur la période suivante avec les positions conservées. Garder la remise en liquidités comme comparaison séparée.

## Vérification et reproduction

Deux exécutions ont produit les 20 mêmes fichiers de simulation. Les 600 parcours de référence des quatre variantes reproduisent E72. Les 600 parcours avec le duo fixe incluent 16 cas déjà comptés dans les 5 720 simulations par paire. Les propositions, les dates de signal, les montants, les niveaux de risque et les achats du duo fixe ont été contrôlés. Aucun changement dans le batch, les modèles ou les portefeuilles virtuels.

Depuis la racine du projet, avec les archives locales, lancer les modules dans cet ordre.

```text
python -m scripts.research.us_e73_replay
python -m scripts.research.us_e73_review
```

[Critères](summary.csv) · [Scénarios](scenarios.csv) · [Décomptes](counts.csv) · [Toutes les paires](pairs.csv) · [Dates de départ](windows.csv) · [Comparaison de juin](midyear.csv)

[Comptes C5 de référence](baseline.csv) · [Parcours comparés](accounts.csv) · [Duo fixe](fixed.csv) · [Capital quotidien](equity.csv) · [Propositions](decisions.csv) · [Ordres simulés](orders.csv) · [Vérifications](manifest.json)

Dans les CSV, C désigne E68-C et N le compte habituel. Les champs dd_vs_N et dd_vs_C sont en points de pourcentage. Une valeur positive indique un recul moins profond. Les colonnes vs_N et vs_C sont en USD.
