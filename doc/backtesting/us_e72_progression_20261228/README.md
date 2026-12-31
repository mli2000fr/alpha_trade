# E72 · Combien réinvestir quand Per Symbol remonte pendant une baisse ?

**Sur B5, la restitution de 75 % donne le meilleur solde de janvier à octobre. Les trois variantes perdent leur avantage sur ce parcours dès que STX garde sa taille protégée.** Aucune ne remplit tous les [critères fixés avant simulation](protocole.md). Aucun ajout au suivi virtuel.

![Effet de la suspension de l’exception STX sur les deux comptes B5](e72.png)

## Le montant qui change

Le pilote propose les mêmes titres à chaque variante d’une même sélection. Quand le compte a perdu 2 %, 5 % ou 8 % en dix séances, [E68-C](../us_e68_confirmations_20261228/README.md) peut ramener les nouveaux achats à 75 %, 50 % ou 25 % de leur montant. Sa règle de reprise tient notamment compte d’une hausse simultanée du compte et de SPY.

Le signal [E71-D](../us_e71_rebonds_20261228/README.md) est calculé à la clôture avant l’achat. Le titre fait moins bien que SPY sur cinq et vingt séances et perd au moins 5 % sur cinq séances ou 10 % sur vingt. En même temps, la probabilité LONG de Per Symbol monte sur cinq séances. Il faut au moins trois observations, dont le signal, dans les 179 premiers rangs et avec la même version du modèle. En l’absence de confirmation, la protection reste entière.

Pour un achat prévu à 10 000 USD puis réduit à 5 000 USD, E72 répartit les 5 000 USD retenus de la façon suivante.

| Variante | Part restituée | Montant rétabli | Achat visé |
|---|---:|---:|---:|
| E68-C | 0 % | 0 | 5 000 |
| E72-A | 25 % | 1 250 | 6 250 |
| E72-B | 50 % | 2 500 | 7 500 |
| E72-C | 75 % | 3 750 | 8 750 |
| E71-D | 100 % | 5 000 | 10 000 |

Ces montants précèdent la protection mixte, les contraintes de trésorerie et l’arrondi en actions entières. Chaque compte recalcule ses alertes et ses quantités. Les règles de vente et la limite de cinq positions sont inchangées.

## Résultat principal sur E64-B5

Capital initial de 100 000 USD, modèle E49. Deux comptes repartent en liquidités le 5 janvier et le 18 juin 2026. Tous deux s’arrêtent le 16 octobre. Les soldes incluent les positions ouvertes. Le recul maximal mesure la pire baisse depuis un précédent sommet du compte. Tous les montants sont en USD. Les frais s’appliquent séparément à l’achat et à la vente.

| Variante | Départ janvier à 0,08 % | Recul maximal | Départ juin à 0,08 % | Recul maximal | Départ janvier à 0,18 % | Départ juin à 0,18 % |
|---|---:|---:|---:|---:|---:|---:|
| N · Habituel | 138 078 | −16,04 % | 93 522 | −18,42 % | 131 814 | 91 510 |
| E68-C · Référence | 140 419 | −12,31 % | 93 727 | −16,09 % | 134 653 | 92 136 |
| E72-A | 140 813 | −12,00 % | 94 063 | −15,79 % | 134 936 | 92 428 |
| E72-B | 141 519 | −12,17 % | 94 635 | −15,77 % | **135 859** | 92 991 |
| E72-C | **142 039** | −12,37 % | 95 462 | −15,51 % | 135 125 | 93 171 |
| E71-D | 141 296 | −12,62 % | **95 780** | −15,76 % | 135 111 | **93 954** |

Les trois variantes dépassent E68-C aux deux tarifs et aux deux dates. Leur recul maximal reste dans la limite prévue d’un point de dégradation. Au départ de juin, E72-C limite la perte à 4,54 % contre 6,27 % pour E68-C. Les six comptes terminent sous leur capital initial sur ce parcours.

À 0,08 % au départ de janvier, chaque variante effectue 148 achats. Chaque règle E72 modifie 26 propositions dont 22 donnent lieu à un achat. Pour E72-C, les opérations clôturées appariées gagnent 1 982 USD de plus qu’E68-C. Les grands gagnants du témoin N contribuent pour +2 522 USD, les perdants pour −2 245 USD et les autres sorties pour +1 705 USD. Le reste de l’écart, dont les positions ouvertes, représente −362 USD. Le solde final augmente de 1 620 USD. À titre de comparaison, une taille constante égale à la moyenne connue après coup pour E72-C aboutit à 134 864 USD.

### Pourquoi 75 % peut parfois acheter davantage que 100 %

Le 16 septembre sur STX, E72-C vise 87,5 % du montant initial et sa protection mixte laisse passer toute cette somme. E71-D vise 100 % et sa protection mixte ramène l’achat à 75 %. Avec leurs capitaux respectifs, E72-C achète 25 actions et E71-D en achète 22. Cet exemple explique pourquoi le résultat ne s’obtient pas en interpolant les soldes de deux comptes.

## Test décisif sur chaque titre

On conserve tous les titres dans la sélection. À tour de rôle, un seul perd le droit à la restitution pour tout le parcours. Le simulateur recalcule ensuite les achats et les protections du compte. Chaque nombre ci-dessous est un écart de capital final par rapport à E68-C. Les arrondis interviennent après le calcul de l’écart.

| Variante | Janvier à 0,08 % avec la règle | Janvier à 0,08 % avec STX protégé | Janvier à 0,18 % avec STX protégé | Juin à 0,08 % avec STX protégé | Juin à 0,18 % avec STX protégé |
|---|---:|---:|---:|---:|---:|
| E72-A | +394 | −441 | −192 | −104 | −269 |
| E72-B | +1 101 | −201 | −59 | −97 | −204 |
| E72-C | +1 620 | −254 | −1 028 | +245 | −306 |
| E71-D | +877 | −1 121 | −1 554 | +103 | −27 |

STX est le cas le plus défavorable sur les quatre parcours et pour chaque variante. À 0,08 % au départ de janvier, c’est le seul des 18 symboles testés qui fait basculer le résultat de chaque variante E72. Au tarif supérieur, E72-C passe aussi derrière si on suspend uniquement GLW ou uniquement VRNS. Sur les quatre parcours, A et B échouent chacune dans 4 des 64 suspensions et C dans 5 sur 64. Ces tests dépendent les uns des autres.

### Dates et mois sensibles

| Variante | Victoires sur 25 départs | Sur 75 premières fenêtres | Sur 45 dernières fenêtres | Écart médian sur les 45 dernières |
|---|---:|---:|---:|---:|
| E72-A | 16 | 35 | 26 | +160 |
| E72-B | 14 | 36 | 27 | +290 |
| E72-C | 14 | 36 | 26 | +505 |
| E71-D | 15 | 36 | 26 | +462 |

Chaque victoire est un solde strictement supérieur à E68-C à 0,08 %. Les 25 départs vont du 5 janvier au 9 février. Les fenêtres de 40 séances se chevauchent. Sur les 75 premières, 21 égalités par variante sont exclues des victoires. La majorité requise pour le suivi concernait les 25 départs et les 45 dernières fenêtres.

Au départ de janvier à 0,08 %, suspendre uniquement les restitutions de septembre fait passer A, B et C à −441, −544 et −417 USD par rapport à E68-C. La dépendance au calendrier rejoint celle constatée sur STX. Les effets des suspensions ne s’additionnent pas.

## La piste secondaire C5

Les [sélections E64](../us_e64_oracle_20261228/README.md) se distinguent par l’utilisation du rang Oracle sur cinq séances. B5 récompense les améliorations et pénalise les dégradations. C5 récompense uniquement les améliorations. D5 applique uniquement la pénalité. A ignore cette trajectoire.

Écarts par rapport au compte E68-C de chaque sélection, au départ de janvier et à 0,08 %.

| Sélection | E72-A | E72-B | E72-C |
|---|---:|---:|---:|
| A | −1 378 | −3 566 | −5 230 |
| B5 | +394 | +1 101 | +1 620 |
| C5 | +1 555 | +3 046 | +4 123 |
| D5 | +1 519 | +1 433 | +3 270 |

**Sur C5, les trois variantes restent devant leur propre E68-C après chaque suspension individuelle aux deux tarifs et aux deux dates.** E72-C gagne sur 25 départs sur 25 et 29 fenêtres récentes sur 45. Son plus faible avantage parmi les 59 suspensions est de 1 107 USD. Ces résultats concernent une comparaison secondaire, identifiée après examen des contrôles.

| C5 à 0,08 % | Janvier | Recul maximal de janvier | Juin |
|---|---:|---:|---:|
| N | 130 764 | −15,00 % | 97 495 |
| E68-C | 124 692 | −14,08 % | 98 548 |
| E72-C | 128 815 | −14,02 % | 101 398 |
| E71-D | 130 449 | −13,96 % | 102 001 |

E68-C donne ici une référence plus faible au départ de janvier. E72-C reste derrière le compte N de C5 sur cette période. La restitution complète E71-D dépasse les trois restitutions partielles sur les deux départs. Le résultat mérite une vérification dédiée avec plusieurs témoins.

## Ancien modèle B29 et hiver 2024–2025

Le modèle B29 emploie ses propres propositions historiques selon les conventions d’E59. La période couvre janvier 2022 à octobre 2026. La quatrième colonne mesure la variation du compte existant entre deux clôtures. La dernière indique le solde d’un autre compte démarrant en liquidités juste après la clôture du 27 novembre 2024. Frais de 0,08 % par côté.

| Variante | Solde au 1er octobre 2026 | Recul maximal | Du 27 novembre 2024 au 8 avril 2025 | Départ en liquidités, solde au 8 avril |
|---|---:|---:|---:|---:|
| N | 385 096 | −23,34 % | −21,22 % | 76 830 |
| E68-C | 302 245 | −25,29 % | −18,55 % | 80 061 |
| E72-A | 307 878 | −25,36 % | −18,94 % | 79 619 |
| E72-B | 322 416 | −23,81 % | −18,80 % | 79 685 |
| E72-C | 327 887 | −23,38 % | −18,67 % | 79 759 |
| E71-D | 340 742 | −22,95 % | −18,54 % | 79 836 |

Les trois restitutions améliorent le solde de long terme par rapport à E68-C. Elles restent derrière N. Pendant la baisse de fin 2024 et début 2025, elles perdent un peu plus qu’E68-C sur les deux mesures.

## Décision, limites et reproduction

Aucune variante ne satisfait le critère de résistance aux suspensions individuelles sur B5. Les périodes ont déjà servi à formuler l’hypothèse. Comme dans E71, 15 des 148 achats du témoin B5 reposent sur des cours journaliers pour remplacer des données intrajournalières manquantes. Les résultats restent exploratoires. Aucun changement de modèle, d’ordre, de collecte, de batch ou de portefeuille virtuel.

Pour E73, vérifier si l’avantage de C5 tient quand on laisse simultanément les deux titres les plus influents au montant protégé. Comparer à N, E68-C et E71-D et distinguer l’amélioration du risque de celle du rendement. Réserver les séances nouvelles à une vérification ultérieure.

Les 3 624 parcours comprennent 1 812 témoins vérifiés face à E71. S’y ajoutent 1 525 suspensions par symbole, 80 suspensions mensuelles et les comptes de comparaison à taille moyenne constante. Deux exécutions ont produit les 26 mêmes fichiers CSV de simulation. Depuis la racine du projet avec les archives locales, lancer les modules dans l’ordre suivant.

```text
python -m scripts.research.us_e72_replay
python -m scripts.research.us_e72_review
```

[Critères](summary.csv) · [Résistance par parcours](resistance.csv) · [Suspensions individuelles](concentration.csv) · [Suspensions mensuelles](sensitivity.csv)

[Parcours](accounts.csv) · [Capital quotidien](equity.csv) · [Propositions](decisions.csv) · [Achats](buys.csv) · [Ordres simulés](orders.csv) · [Achats modifiés](changed_buys.csv)

[Décomposition des gains et pertes](attribution.csv) · [Opérations appariées](paired_trades.csv) · [Vérifications](manifest.json)

Dans les CSV, la colonne arm utilise C pour E68-C et E72C pour la restitution de 75 %. Dans summary.csv, seule B5 peut être retenue conformément au protocole.
