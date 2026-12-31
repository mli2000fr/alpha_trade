# E50 — Combiner E37 et E33 sur le modèle E49

**Les suivis E33 et E37 restent séparés.** E33 seule termine avec 3 717 USD de plus que la combinaison et limite davantage la perte maximale. Sur ces 114 séances, B29 reste en tête pour le capital final. Aucun changement de stratégie, de compte ou d’ordre dans l’application.

![Courbes des cinq simulations](courbes.png)

## Cinq comptes de 100 000 USD

Du 5 janvier au 17 juin 2026, achats en titres entiers à l’ouverture après la décision, cinq positions au maximum. Chaque compte suit son propre historique de protection mixte. Les frais sont appliqués à chaque achat et à chaque vente. Le repli maximal mesure la plus forte baisse entre un sommet et un creux ultérieur en cours de séance.

| Stratégie | Capital à 0,08 % | Rendement | Repli maximal | Achats | Grands gagnants clôturés | Capital à 0,18 % |
|---|---:|---:|---:|---:|---:|---:|
| B29 | 115 560 USD | +15,56 % | −14,22 % | 103 | 13 | 112 004 USD |
| E26 | 113 435 USD | +13,43 % | −14,27 % | 103 | 13 | 110 862 USD |
| E33 simple | 111 315 USD | +11,31 % | −12,22 % | 103 | 13 | 108 695 USD |
| E37 rareté | 107 823 USD | +7,82 % | −13,96 % | 101 | 10 | 104 190 USD |
| E37 + E33 | 107 597 USD | +7,60 % | −12,86 % | 101 | 10 | 104 785 USD |

Les achats, le rendement, les replis et les gagnants du tableau utilisent 0,08 % de frais. Les cinq comptes ont chacun cinq positions encore ouvertes à la fin, valorisées dans le capital. Un grand gagnant est une position clôturée affichant au moins 15 % de gain net par rapport au montant initial.

## Pourquoi la combinaison perd du terrain

**Le choix des titres explique l’essentiel de l’écart.** En ajoutant E37 à B29, le capital baisse de 7 737 USD. Appliquer ensuite E33 sur les achats d’E37 coûte encore 226 USD et réduit le repli maximal de 1,10 point. À frais majorés, le plafond E33 améliore E37 de 594 USD, mais E33 seule garde l’avantage. En juin, jusqu’au 17, la combinaison perd 4,87 % tandis que B29 gagne 0,14 %.

**Les dates d’achat changent.** Sur 103 achats B29, 67 sont communs avec la combinaison au même jour pour le même titre. Elle laisse de côté 36 entrées et en ajoute 34. Elle conserve sept grands gagnants de B29, en perd six et en trouve trois autres. Par exemple, B29 achète WDC le 19 mai et réalise 4 892 USD de gain le 3 juin. La combinaison achète WDC dès le 13 mai et perd 467 USD ce jour-là. Le 2 avril, les deux stratégies achètent WDC. Avec 23 actions au lieu de 48, le gain de la combinaison tombe à 2 113 USD contre 4 410 USD.

**Les quelques titres décisifs varient selon le portefeuille.** Les 70 exclusions individuelles relancent chaque pilote sans le titre testé, avant le classement T3, sans changer l’ensemble initial des signaux du modèle. La combinaison devance B29 dans 12 cas sur 70 et E33 dans 19. Sans AU, son écart face à B29 atteint +14 706 USD. Sans AGI, il tombe à −13 748 USD. Ces replays se recouvrent et changent la disponibilité des places. Les écarts ne sont ni additifs ni assimilables à des probabilités.

## Contrôles et limites

- Le témoin reproduit les 114 clôtures [E49](../us_e49_univers_20261227/README.md) aux deux tarifs à moins de 0,000001 USD près. E37 possède un pilote indépendant, puis E33 agit sur les achats effectivement proposés par ce pilote. Sur ces 101 propositions, E26 réduit 16 montants et la règle E33 en réduit 14 autres.
- E37 dispose d’une rareté calculable pour 931 des 1 117 sélections. Les premières observations utilisables apparaissent le 2 février. Les scores antérieurs proviennent de la même version annuelle, y compris les jours hors présélection. E26 classe les dossiers en correction parmi les candidats Oracle dotés d’un score LONG. E33 utilise trois trimestres comparables déposés avant le signal.
- Sur 614 observations titre-séance de la combinaison, 491 disposent des données intrajournalières complètes, 66 de données partielles et 57 des cours journaliers. Le risque intrajournalier peut être sous-estimé. Les mois de janvier et de juin sont partiels. Le test rétrospectif est trop court pour conclure à une supériorité durable.
- Les effets sont mesurés sur l’univers fixe E49. Les anciens résultats pluriannuels ne couvrent pas les mêmes séances et ne sont pas directement comparables.

[Protocole](protocole.md) · [Comptes](accounts.csv) · [Capital quotidien](equity.csv) · [Mois](monthly.csv) · [Décisions](choices.csv) · [Pilotes](guides.csv) · [Achats comparés](purchases.csv) · [Exclusions](omissions.csv) · [Couverture](coverage.csv) · [Empreintes](manifest.json)

Depuis la racine du projet, exécuter avec le Python du projet les modules `scripts.research.us_e50_inputs`, `scripts.research.us_e50_replay` puis `scripts.research.us_e50_review`. Les fichiers de prédictions E49, le cache SEC et la base locale sont nécessaires. La lecture des données et la simulation restent séparées du batch PAPER.
