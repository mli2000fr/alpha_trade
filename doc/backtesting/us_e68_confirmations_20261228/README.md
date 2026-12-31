# E68 · Une confirmation permet-elle d’éviter les faux rebonds ?

**E68-C obtient le meilleur résultat sur B5 en 2026.** Attendre une hausse simultanée du portefeuille et de SPY donne 140 419 USD avec un recul maximal de 12,31 %. L’avance sur la reprise immédiate dépend de septembre. Au redémarrage de juin, C échoue à une comparaison différente à chaque tarif. Aucune variante ne satisfait tous les [critères fixés avant simulation](protocole.md). Je ne retiens aucun ajout au suivi virtuel.

![Soldes comparés à la reprise immédiate et confirmations sur dix épisodes en 2026](e68.png)

## Ce que l’on teste

Le pilote et les propositions sont ceux d’[E67](../us_e67_reprise_20261228/README.md). Cinq positions maximum, 100 000 USD au départ, aucun titre de remplacement. Une perte sur dix séances de 2 %, 5 % ou 8 % ramène la taille des nouveaux achats à 75 %, 50 % ou 25 % de la proposition, avant protection mixte. Chaque compte suit sa propre courbe. Une réduction ne vend pas les titres détenus.

Quand le niveau d’alerte baisse, E68 garde le montant réduit jusqu’à confirmation. Elle peut utiliser les hausses déjà connues à la clôture du signal. Une confirmation rétablit 100 % jusqu’à la prochaine aggravation. Une aggravation annule l’attente et impose le nouveau niveau. À la cinquième clôture sans confirmation, le compte reprend la taille correspondant au risque du moment. Cette limite de cinq clôtures est une hypothèse de l’expérience.

Les témoins sont N, montant habituel, R, protection E66-E, I, retour immédiat E67-EA, et V, une clôture positive du compte. Les variantes A et B attendent deux et trois hausses consécutives du compte. Les variantes C à E exigent une hausse du compte le même jour qu’un signal externe favorable.

- **C** exige une hausse de SPY de clôture à clôture.
- **D** exige une amélioration de l’indicateur collectif Per Symbol « fast3 ». Il mesure l’écart de performance entre les dix premiers et dix derniers titres classés, sur trois séances achevées, avec lissage sur cinq observations.
- **E** exige une hausse de plus de la moitié des candidats LONG de la veille. Le groupe vient des 179 premiers rangs Oracle, avec probabilité LONG supérieure à 50 % et AUC au moins égale à 0,50. Cette mesure couvre les candidats éligibles, au-delà des positions détenues. Elle ne représente pas tout le marché américain. Sur B5, la médiane est de 20 cours valides par séance. La proportion est disponible pour 197 des 198 signaux E49 et 965 des 1 190 signaux B29. Une mesure absente ne valide aucune reprise.

## E49 sur B5 du 5 janvier au 16 octobre 2026

Les frais s’appliquent séparément à l’achat et à la vente. Les soldes en USD sont arrondis après calcul. Le recul maximal mesure la pire baisse depuis un sommet du compte, en cours de séance lorsque les données le permettent.

| Règle | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| N · Montant habituel | 138 078 | −16,04 % | 131 814 | −17,10 % |
| R · Protection E66-E | 136 811 | −14,64 % | 131 549 | −15,15 % |
| I · Reprise immédiate E67-EA | 139 567 | −13,00 % | 134 586 | −13,26 % |
| V · Une hausse | 137 191 | −14,48 % | 130 327 | −16,00 % |
| A · Deux hausses | 136 952 | −14,47 % | 130 223 | −15,95 % |
| B · Trois hausses | 138 352 | −13,60 % | 132 741 | −14,33 % |
| **C · Compte et SPY** | **140 419** | **−12,31 %** | **134 653** | **−13,09 %** |
| D · Compte et Per Symbol | 134 108 | −15,76 % | 127 596 | −17,48 % |
| E · Compte et majorité des LONG | 136 952 | −14,47 % | 130 144 | −16,00 % |

Au tarif de 0,08 %, les neuf comptes ont réalisé les mêmes 148 achats. Par rapport à I, C modifie le multiplicateur de 14 achats, dont 12 à la baisse et deux à la hausse. A et E appliquent les mêmes multiplicateurs aux 198 propositions malgré des signaux différents. Pour C, la taille moyenne pondérée des propositions est de 89,73 %. En l’appliquant constamment, on obtient 134 995 USD. Cette moyenne connue après la période sert uniquement au diagnostic.

## Quelles reprises les règles reconnaissent-elles ?

Pour comparer les mêmes dates, on suit le premier allègement de chaque alerte du compte R. On applique les conditions sur sa trajectoire commune. On vérifie ensuite si N a gagné sur les dix séances suivant le signal. Une variation nulle ou négative est classée comme faux rebond. Ce classement rétrospectif n’entre jamais dans les décisions. L’absence de confirmation inclut les aggravations et les expirations du délai. Les rendements moyens des deux dernières colonnes proviennent des comptes simulés indépendamment.

| Règle | Rebonds confirmés sur 6 | Faux rebonds écartés sur 4 | Rendement lors des rebonds | Rendement lors des faux rebonds |
|---|---:|---:|---:|---:|
| I · Immédiate | 6 | 0 | +3,35 % | −4,11 % |
| V · Une hausse | 6 | 0 | +3,35 % | −4,17 % |
| A · Deux hausses | 5 | 0 | +3,33 % | −4,17 % |
| B · Trois hausses | 4 | **3** | +3,33 % | −3,29 % |
| C · Compte et SPY | **6** | 1 | +3,33 % | **−3,27 %** |
| D · Compte et Per Symbol | 5 | 1 | +3,15 % | −4,17 % |
| E · Compte et majorité des LONG | 6 | 0 | +3,33 % | −4,17 % |

À cinq séances, C confirme les quatre rebonds et écarte un des six faux rebonds. B confirme trois des quatre rebonds et écarte quatre des six faux rebonds. Sur son compte propre à 0,08 %, C passe six séances en attente, enregistre neuf confirmations et aucune expiration. B passe 19 séances en attente, enregistre cinq confirmations et une expiration.

**Exemple du 3 septembre.** L’alerte du compte C passe du niveau 2 au niveau 1 alors que sa dernière clôture est en baisse. SPY monte ce jour-là. Le compte remonte les 4 et 8 septembre, pendant que SPY baisse. C garde les achats à 50 %. L’alerte remonte le 10 septembre et annule l’attente. Sur les dix séances suivant le signal du 3 septembre, C perd 1,07 % contre 2,83 % pour I. Les épisodes du 26 août et du 3 septembre se chevauchent et concentrent l’essentiel de l’amélioration moyenne lors des faux rebonds.

## Robustesse et décision

Les deux soldes de juin partent de 100 000 USD le 18 juin et couvrent 84 séances. Les trois dernières colonnes comptent les soldes strictement supérieurs à I à 0,08 %. Les 25 premiers départs ont une fin commune. Les fenêtres glissantes durent 40 séances et se chevauchent.

| Règle | Départ juin à 0,08 % | Départ juin à 0,18 % | Sur 25 départs | Sur 75 fenêtres jusqu’au 17 juin | Sur 45 fenêtres à partir du 18 juin |
|---|---:|---:|---:|---:|---:|
| N | 93 522 | 91 510 | — | — | — |
| R | 93 469 | 92 602 | — | — | — |
| I | 93 755 | 91 953 | — | — | — |
| V | 93 224 | 91 033 | — | — | — |
| A | 93 468 | 91 920 | 2 | 12 | 24 |
| B | 93 597 | 92 037 | 8 | 18 | 27 |
| C | 93 727 | 92 136 | **22** | 9 | **28** |
| D | 93 311 | 91 416 | 2 | 12 | 23 |
| E | 93 224 | 91 033 | 2 | 7 | 26 |

- Au départ de juin, C termine 27 USD derrière I à 0,08 % et 466 USD derrière R à 0,18 %. Ce sont ses seuls échecs aux critères. Les écarts sont calculés avant arrondi.
- Sur les 45 dernières fenêtres, C dépasse I 28 fois, termine à égalité 9 fois et derrière 8 fois. L’écart médian est de +507 USD. Sur les 75 premières fenêtres, il y a 56 égalités.
- En appliquant la reprise immédiate en septembre uniquement, toutes les séances étant conservées, l’avance de C sur I passe de +852 à −276 USD au tarif habituel et de +67 à −202 USD au tarif majoré. Ces écarts intègrent les effets sur les achats suivants.
- À 0,08 %, C termine aussi devant I sur les listes secondaires E64-A et C5, et derrière sur D5. Aucune des quatre listes ne valide la grille complète.

## Contrôle distinct sur B29

Les archives de l’ancien modèle utilisent les propositions historiques à l’ouverture, hors EXPI et SATS. Les confirmations supplémentaires utilisent les clôtures déjà connues. Le tableau montre le parcours du 3 janvier 2022 au 1er octobre 2026 et la variation entre les clôtures du 27 novembre 2024 et du 8 avril 2025, positions antérieures conservées.

| Règle à 0,08 % | Solde final | Recul maximal | Hiver 2024–2025 | Rebonds confirmés sur 42 | Faux rebonds écartés sur 25 |
|---|---:|---:|---:|---:|---:|
| N | 385 096 | −23,34 % | −21,22 % | — | — |
| R | 287 491 | −25,65 % | −18,77 % | — | — |
| I | 289 507 | −25,57 % | −18,70 % | 42 | 0 |
| V | 298 972 | −25,50 % | −18,63 % | 41 | 4 |
| A | 289 076 | −21,63 % | −18,38 % | 30 | 14 |
| B | 259 569 | −20,75 % | −18,78 % | 20 | 17 |
| C | 302 245 | −25,29 % | −18,55 % | 38 | 6 |
| D | 302 210 | −21,97 % | −18,87 % | 33 | 9 |
| E | 300 531 | −26,03 % | −18,87 % | 36 | 9 |

Le même compromis apparaît sur 67 épisodes. B écarte davantage de faux rebonds et manque 22 reprises sur 42. C conserve 38 reprises mais confirme aussi 19 faux rebonds. Sur ce lot, C finit derrière le montant habituel et derrière son propre contrôle à taille constante (350 571 USD). Les générations de modèles restent distinctes. Les résultats d’E49 avant 2026 ne sont pas connus.

## Reproduction et limites

Deux calculs ont produit 26 fichiers de simulation identiques. Les 5 400 parcours E49 et 36 parcours B29 incluent 1 812 témoins vérifiés face à E67. Les simulations à facteur moyen constant et les 100 remplacements mensuels sont supplémentaires. Comme pour E67, les données quotidiennes remplacent les cours intrajournaliers pour 15 des 148 achats du témoin B5. Les périodes ont déjà été étudiées et les événements ne sont pas indépendants. Aucun ordre envoyé, aucune collecte et aucun changement du batch ou des portefeuilles virtuels.

Depuis la racine du projet, avec l’environnement Python et les archives locales, lancer les modules dans cet ordre.

```text
python -m scripts.research.us_e68_replay
python -m scripts.research.us_e68_review
```

[Critères par règle](summary.csv) · [Parcours](accounts.csv) · [Courbes](equity.csv) · [Signaux](signals.csv) · [Propositions](decisions.csv) · [Achats](buys.csv) · [Ordres simulés](orders.csv)

[Épisodes individuels](events.csv) · [Rebonds à cinq et dix séances](rebounds.csv) · [Sensibilité mensuelle](sensitivity.csv) · [Vérifications](manifest.json)

Les compteurs de fenêtres et de départs sont toujours mesurés à 0,08 % et répétés pour les deux tarifs dans la synthèse.
