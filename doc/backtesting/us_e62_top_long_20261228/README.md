# E62 · Jusqu’où élargir le classement LONG ?

**E62-F finit en tête des six variantes avec 130 045 $ contre 97 926 $ pour le top 10.** Elle conserve autant de candidats que le témoin en combinant Oracle et Per Symbol parmi les 20 premiers. Elle bat le témoin sur 68 des 75 fenêtres de 40 séances de la première période, puis sur seulement 19 des 45 de la seconde. Aucune variante ne satisfait tous les [critères définis avant les simulations](protocole.md). Nous conservons le batch et les portefeuilles virtuels actuels.

![Évolution du capital et fréquence des gains relatifs par période](e62.png)

## Ce que le pilote reçoit

Chaque soir, Per Symbol classe les 179 candidats Oracle. On applique la limite de rang avant les filtres de probabilité LONG strictement supérieure à 50 % et d’AUC de calibration au moins égale à 0,50. L’AUC décrit la capacité du modèle à classer les exemples pendant sa calibration. Un candidat éliminé laisse une place vide. Le top 10 fournit donc entre 7 et 10 titres selon le jour.

| Variante | Construction de la liste | Candidatures cumulées | Après contrôle des 60 rendements |
|---|---|---:|---:|
| A | Top 10 E49 | 1 893 | 1 812 |
| B | Top 15 | 2 775 | 2 663 |
| C | Top 20 | 3 560 | 3 408 |
| D | Top 25 | 3 892 | 3 714 |
| E | Remplacer les deux derniers de A par les deux meilleurs rangs Oracle admissibles des places 11 à 20 | 1 893 | 1 815 |
| F | Classer les admissibles du top 20 par moyenne de leurs rangs Oracle et LONG dans ce groupe. En retenir autant que A | 1 893 | 1 814 |

Le même titre peut revenir plusieurs soirs. Le pilote détermine ensuite les achats et reste limité à cinq positions. L’espérance, la priorité P2, la mémoire P4 et la protection mixte suivent les conventions E61. Les quantités sont entières. La décision utilise la clôture pour une entrée au plus tôt à l’ouverture suivante.

## Résultats continus

Chaque portefeuille part de 100 000 USD. Signaux du 2 janvier au 15 octobre 2026 et exécutions du 5 janvier au 16 octobre, soit 198 séances. Les frais s’appliquent à l’achat et à la vente. Les mesures de la performance, du pire recul depuis un sommet en séance, des achats et des gains nets réalisés d’au moins 15 % utilisent les frais de 0,08 %.

| Variante | Capital à 0,08 % | Performance | Capital à 0,18 % | Pire recul | Achats | Gains ≥ 15 % |
|---|---:|---:|---:|---:|---:|---:|
| A | 97 926 $ | −2,07 % | 93 475 $ | −21,80 % | 156 | 17 |
| B | 118 201 $ | +18,20 % | 113 301 $ | −15,11 % | 150 | 16 |
| C | 109 242 $ | +9,24 % | 104 487 $ | **−12,32 %** | 154 | 13 |
| D | 113 884 $ | +13,88 % | 109 604 $ | −16,42 % | 148 | 12 |
| E | 125 048 $ | +25,05 % | 119 055 $ | −15,52 % | 152 | 19 |
| **F** | **130 045 $** | **+30,05 %** | **124 363 $** | −19,70 % | 151 | **23** |

Parmi les élargissements simples, le top 15 obtient le meilleur capital final et le top 20 subit le plus petit recul. Le passage au top 25 ne produit que dix achats au-delà du rang 20. Leurs gains réalisés cumulés atteignent 1 291 $. L’écart entre deux comptes dépend aussi des titres qu’ils ont laissés de côté et des montants disponibles à chaque ouverture.

### Quels titres ont contribué au résultat de F ?

| Rang LONG initial | Achats | Clôturés | Positifs | Gains ≥ 15 % | Résultat réalisé |
|---|---:|---:|---:|---:|---:|
| 1 à 10 | 108 | 106 | 38 | 14 | +6 519 $ |
| 11 à 15 | 31 | 30 | 8 | 5 | +7 600 $ |
| 16 à 20 | 12 | 12 | 5 | 4 | +17 217 $ |

Sur les 43 achats hors du top 10, 42 ont été clôturés, dont seulement 13 en gain. Neuf ont gagné au moins 15 %, dont TSEM au rang 17 (+63,12 %), RMBS au rang 11 (+46,95 %) et SA au rang 18 (+29,99 %). Ces gains compensent les pertes du groupe qui totalise **+24 817 $ réalisés**. Les trois positions encore ouvertes de F sont valorisées dans le capital final. Les sous-totaux réalisés ne donnent donc ni le capital final ni la contribution causale de chaque changement.

Une autre illustration vient de E. Ses 33 achats hors top 10 cumulent −4 356 $ réalisés et ses achats issus du top 10 rapportent 29 170 $. Modifier deux places peut changer les autres achats du mois.

## Robustesse et changements de date de départ

Les deux premières colonnes repartent séparément avec 100 000 $ et un pilote neuf. Les trois suivantes comptent les simulations qui finissent strictement devant A aux mêmes dates, à 0,08 %. Les 25 premiers départs se terminent tous le 16 octobre. Les fenêtres de 40 séances se chevauchent. La dernière colonne compare chaque variante à A après retrait, des deux comptes, des trois premiers contributeurs réalisés de la variante, sans remplacement, à propositions figées. Il s’agit d’un diagnostic rétrospectif.

| Variante | 5 janv. au 17 juin | 18 juin au 16 oct. | Départs décalés | 40 séances, première période | 40 séances, seconde période | Écart après retrait |
|---|---:|---:|---:|---:|---:|---:|
| A | 110 231 $ | 82 462 $ | — | — | — | — |
| B | 129 590 $ | 82 946 $ | 11/25 | 55/75 | 28/45 | +7 157 $ |
| C | 116 300 $ | 91 441 $ | 12/25 | 52/75 | 25/45 | −10 739 $ |
| D | 124 285 $ | 89 511 $ | 15/25 | 50/75 | 23/45 | −2 001 $ |
| E | 130 200 $ | 85 570 $ | 12/25 | 45/75 | 15/45 | −13 612 $ |
| F | 145 921 $ | 92 602 $ | 21/25 | 68/75 | 19/45 | +4 982 $ |

**Toutes les variantes perdent de l’argent au redémarrage du 18 juin.** Les 92 602 $ de F représentent une perte de 7,40 %, contre 17,54 % pour A. Sur les 45 fenêtres estivales et automnales, F est bénéficiaire 12 fois et bat A 19 fois. Son écart médian à A est de −1 094 $. Les résultats sur un long parcours et sur plusieurs périodes courtes répondent à deux questions différentes.

- B échoue sur les départs décalés et sous-performe A au redémarrage de juin avec 0,18 % de frais.
- C échoue sur les départs décalés et après retrait des trois principaux contributeurs. D échoue après ce retrait aux deux tarifs.
- E échoue au retrait, aux départs décalés et aux fenêtres de la seconde période.
- F échoue uniquement aux fenêtres de la seconde période. Sans W, TSEM et GLW, F termine à 102 338 $ contre 97 356 $ pour A. Son avantage passe de 32 120 $ à 4 982 $ avant arrondi.

### Comparaison directe à E61-B

[E61-B](../us_e61_selection_20261228/README.md) combine aussi les rangs à parts égales et autorise tous les candidats admissibles au-dessus de 50 %. La limite de 20 de F modifie 60 candidatures sur 47 séances. F finit 2 315 $ derrière E61-B en continu, mais 4 828 $ devant elle au départ du 18 juin. F gagne 15 des 25 comparaisons à fin commune, 51 des 75 premières fenêtres et 23 des 45 suivantes face à E61-B. Les deux variantes battent A sur 19 des 45 dernières fenêtres. Les données ne suffisent pas à privilégier durablement la borne 20.

## Contrôles et limites

- Le lot E49 est `model-factory-20261227104347-f84316`. La sélection A et ses 150 simulations reproduisent E61. Les 900 simulations et 72 retraits réutilisent des dates déjà étudiées. Les résultats ne constituent pas une validation sur une période indépendante.
- Le module applicatif P2 limite les groupes à dix candidats. En recherche, les trois prédictions brutes par titre sont calculées par groupes d’au plus dix, puis leurs rangs sont recalculés sur toute la liste admissible du jour. Le score de chaque sous-groupe est écarté. L’application reste inchangée. Les modèles ont été entraînés sur des profils qui peuvent différer de ceux des listes élargies.
- Un premier essai s’est interrompu pendant le contrôle des rendements de SNEX. Les [archives SIP locales](../../ml/us_sip_daily_universe_2026_audit.md) confirment deux échelles de cours. Le 18 juin, la clôture locale de 92,6733 correspond au cours brut de 139,01 après multiplication par 1,5. Le 22 juin, le cours local et le brut valent tous deux 138,79. Les simulations finales alignent en mémoire les cours SNEX antérieurs au 22 juin sur l’échelle brute, pour l’exécution et le risque des positions détenues. Les signaux et exclusions d’origine restent figés. Aucun compte continu à 0,08 % ne détient SNEX en juin. Aucune modification des données sources.
- Certaines séances utilisent des prix quotidiens de substitution faute de données à cinq minutes suffisantes. Cela concerne 14 des 151 entrées de F et 13 des 156 de A. Huit autres entrées de F et 22 de A disposent d’une couverture intrajournalière partielle. Aucun achat des six comptes continus à 0,08 % ne présente un volume quotidien nul ou manquant à l’entrée.

- Après cet alignement, les contrôles ne trouvent aucune position détenue lors d’une variation absolue de plus de 45 % entre deux clôtures sur les parcours et les retraits testés. Des anomalies plus faibles restent possibles.

## Reproduction et données

Depuis la racine du projet, dans l’environnement Python avec les archives locales E49, E61 et SIP, exécuter dans cet ordre les trois modules. La première commande lit la base locale en transaction de lecture seule. L’option `--scores-only` permet de réutiliser les cours et listes déjà extraits dans `artifacts/research/us_e62_top_long/20261228-v1`.

```text
python -m scripts.research.us_e62_selection
python -m scripts.research.us_e62_replay
python -m scripts.research.us_e62_review
```

[Sélections](selections.csv) · [Scores](scores.csv) · [Achats](trades.csv) · [Contributions par rang](summary.csv) · [Simulations](accounts.csv) · [Capital quotidien](equity.csv) · [Robustesse](sensitivity.csv) · [Retraits](omissions.csv) · [Comparaison E61-B](control.csv) · [Contrôles des variations extrêmes](crossings.csv) · [Vérifications](manifest.json)
