# E63 · Les trajectoires améliorent-elles la sélection LONG ?

**Le rang Oracle sur cinq séances est la piste la plus intéressante.** E63-C passe de 100 000 à 138 078 USD contre 130 045 USD pour E62-F. Le pire recul depuis un sommet passe de 19,70 % à 16,04 %. Mais l’avance disparaît quand on retire ses trois principaux contributeurs des deux portefeuilles. Aucune variante ne satisfait tous les [critères prévus](protocole.md). Aucun changement dans le batch ou les portefeuilles virtuels.

![Capital des sept variantes et fréquence de surperformance sur 40 séances](e63.png)

## Ce que les variantes mesurent

Nous avons gardé les modèles E49, les conditions d’entrée et le nombre de titres de [E62-F](../us_e62_top_long_20261228/README.md). Le soir, parmi les 179 premiers titres Oracle, le classement Per Symbol donne le top 20 LONG. Il faut ensuite une probabilité LONG supérieure à 50 % et une AUC de calibration au moins égale à 0,50, connue avant la séance. Le témoin classe les admissibles par moyenne de leurs rangs Oracle et LONG au sein de ce groupe. Il en garde 7 à 10 selon le jour.

Les autres variantes ajustent cette priorité sans modifier le nombre de candidats. Une progression de la 80ᵉ à la 30ᵉ place est favorable. Une pente calculée sur les cinq dernières clôtures mesure le sens et l’ampleur du mouvement en tenant compte des observations intermédiaires. Le rang Oracle historique est disponible sur l’univers complet. Le rang LONG historique existe au sein des 179 premiers Oracle, tandis que le score individuel peut être disponible en dehors. Les règles détaillées, dont la normalisation et la limite d’influence d’un quart de la plage de rangs, figurent dans le protocole.

| Variante | Modification de la priorité | Choix changés sur 1 893 | Séances modifiées sur 198 |
|---|---|---:|---:|
| A | E62-F, séance du jour | 0 | 0 |
| B | Évolution du rang LONG sur 5 séances | 302 | 183 |
| C | Évolution du rang Oracle sur 5 séances | 335 | 181 |
| D | Bonus si les deux rangs progressent sur 5 séances | 100 | 84 |
| E | Évolution de la probabilité LONG sur 5 séances | 323 | 181 |
| F | Moyenne des trois mesures sur 3, 5, 10 et 20 séances | 166 | 133 |
| G | Pénalité si les deux rangs baissent sur 5 séances | 45 | 40 |

Les observations manquantes conservent leur emplacement dans le calendrier. Une trajectoire insuffisamment documentée ne modifie pas la priorité. Sur 3 560 candidatures admissibles, le rang LONG permet de calculer 3 215 pentes à cinq séances et 2 622 à vingt séances. Les effectifs correspondants sont de 3 499 et 3 260 pour le rang Oracle et pour la probabilité. F moyenne douze contributions dont les indisponibles valent zéro. Son résultat ne permet pas de juger séparément l’intérêt de chaque durée.

## Résultats continus

Du 5 janvier au 16 octobre 2026, 198 séances avec 100 000 USD au départ. Les deux tarifs s’appliquent séparément à l’achat et à la vente. Les autres indicateurs utilisent 0,08 %. Le recul maximal tient compte des valorisations en séance. Les grands gagnants sont des positions clôturées avec au moins 15 % de gain net.

| Variante | Capital à 0,08 % | Performance | Capital à 0,18 % | Recul maximal | Achats | Grands gagnants |
|---|---:|---:|---:|---:|---:|---:|
| A | 130 045 $ | +30,05 % | 124 363 $ | −19,70 % | 151 | 23 |
| B | 112 810 $ | +12,81 % | 106 250 $ | −17,25 % | 166 | 22 |
| **C** | **138 078 $** | **+38,08 %** | **131 814 $** | −16,04 % | 148 | 19 |
| D | 115 856 $ | +15,86 % | 110 237 $ | −22,45 % | 162 | 20 |
| E | 102 789 $ | +2,79 % | 98 213 $ | −22,84 % | 164 | 16 |
| F | 95 549 $ | −4,45 % | 90 159 $ | −29,89 % | 170 | 16 |
| G | 122 627 $ | +22,63 % | 117 047 $ | **−15,72 %** | 152 | 22 |

C est seule devant A en continu. L’exposition moyenne de C est de 70,84 % contre 67,13 % pour A. Son avantage de 8 032 $ avant arrondi ne peut donc pas être entièrement attribué à la qualité de son classement. G a le recul le plus faible avec une exposition de 65,77 %. F se classe dernière, malgré la diversité des durées utilisées.

## D’où vient l’écart entre C et A ?

**Les nouveaux candidats de C ont perdu de l’argent au total.** Parmi les 335 changements de liste, 43 se traduisent par des achats de titres absents de la sélection A le même soir. Sur les 42 positions clôturées, 12 sont positives et l’ensemble cumule −4 091 $. Les 26 achats de ce groupe classés au-delà de la dixième place sont compris dans ces 43 achats.

Quelques exemples de trajectoires du rang Oracle des cinq dernières clôtures, de la plus ancienne à la plus récente. Le gain réalisé indiqué est celui du portefeuille C.

| Titre | Date du signal | Rangs Oracle | Résultat de la position |
|---|---|---|---:|
| SANM | 2 avril | 134 → 77 → 92 → 112 → 109 | +6 367 $ |
| TER | 27 avril | 229 → 226 → 275 → 205 → 158 | −4 124 $ |
| AXON | 6 août | 212 → 192 → 229 → 269 → 104 | +4 734 $ |

La pente peut être positive même quand le mouvement est irrégulier. Un titre peut aussi être retenu parce que ses concurrents reculent davantage. L’ajustement change les autres achats, le montant disponible et les priorités futures.

| Achats regroupés par titre et date d’entrée | A, résultat réalisé | C, résultat réalisé |
|---|---:|---:|
| 49 achats communs dont 48 clôturés dans chaque compte | +40 316 $ | +43 442 $ |
| Autres achats, 102 pour A et 99 pour C | −8 980 $ | −4 447 $ |

Ainsi, les achats distincts de C perdent moins en cumulé et les achats communs rapportent davantage. Par exemple, le 11 mars, les deux comptes achètent TSEM à 116,79 $. C acquiert 152 actions contre 137 pour A. Ils vendent au même prix le 25 mars. Le gain réalisé de C sur cette opération est supérieur de 1 106 $. Ces regroupements décrivent le parcours observé. Ils n’isolent pas un effet causal et ne comprennent pas la valorisation des positions encore ouvertes.

## Stabilité selon le point de départ

Les deux premières colonnes repartent de 100 000 $ et d’un pilote neuf. Les trois dernières comptent les résultats strictement supérieurs à A aux mêmes dates, avec 0,08 % de frais. Les départs décalés incluent le 5 janvier puis les 24 séances suivantes avec une fin commune au 16 octobre. Les fenêtres de 40 séances restent dans chaque période.

| Variante | 5 janv. au 17 juin | 18 juin au 16 oct. | Départs décalés | 40 séances, première période | 40 séances, seconde période |
|---|---:|---:|---:|---:|---:|
| A | 145 921 $ | 92 602 $ | — | — | — |
| B | 121 323 $ | 95 505 $ | 5/25 | 24/75 | 29/45 |
| C | 153 185 $ | 93 522 $ | 13/25 | 39/75 | 25/45 |
| D | 140 344 $ | 100 207 $ | 11/25 | 34/75 | 30/45 |
| E | 116 658 $ | 86 894 $ | 8/25 | 22/75 | 27/45 |
| F | 125 652 $ | 96 199 $ | 3/25 | 15/75 | 15/45 |
| G | 132 440 $ | 95 167 $ | 6/25 | 27/75 | 19/45 |

C termine au-dessus du capital initial pour les 25 départs à date finale commune, mais ne bat A que 13 fois. Les écarts médians de C face à A sont de +865 $ sur les 25 départs, +598 $ et +607 $ sur les deux groupes de 40 séances. Sur les 45 fenêtres de la seconde période, C ne réalise un bénéfice que 14 fois. D finit légèrement positive en repartant le 18 juin à 0,08 %, puis redescend à 98 208 $ à 0,18 %.

### Dépendance aux principaux contributeurs

On retire des propositions des deux comptes les trois principaux contributeurs réalisés de C, sans remplacer les titres ni recalculer la sélection. Les positions et liquidités restantes sont rejouées. Le retrait individuel à 0,08 % est un diagnostic supplémentaire effectué après observation.

| Titres retirés | A | C | Écart C − A avant arrondi |
|---|---:|---:|---:|
| Aucun | 130 045 $ | 138 078 $ | +8 032 $ |
| TSEM | 117 808 $ | 121 235 $ | +3 427 $ |
| GFI | 130 344 $ | 119 581 $ | −10 763 $ |
| TENB | 126 688 $ | 123 091 $ | −3 597 $ |
| TSEM, GFI et TENB | 113 666 $ | 107 054 $ | −6 612 $ |

Le retrait des trois titres à 0,18 % donne 102 311 $ pour C et 108 932 $ pour A. C échoue donc au contrôle de concentration aux deux tarifs. Ces écarts incluent les effets des liquidités, de la protection du portefeuille et des autres exécutions. Ils ne mesurent pas directement le profit de chaque titre.

## Limites et prochaine question

Le témoin reproduit les listes, les scores, les soldes quotidiens et les 150 parcours de E62-F. Les 1 050 simulations et les 98 retraits groupés utilisent les mêmes archives historiques, avec des dates qui se chevauchent. Une période indépendante reste nécessaire. L’expérience ne couvre pas fin 2024 ou début 2025.

Les signaux utilisent les observations disponibles à la clôture pour l’ouverture suivante. Chaque pilote gère au plus cinq positions entières avec les règles P2, P4 et de protection mixte. Les simulations reprennent [l’alignement des prix de SNEX et les conventions de cours d’E62](../us_e62_top_long_20261228/README.md). Les cours quotidiens remplacent les données à cinq minutes sur 15 des 148 entrées de C et 14 des 151 de A. La couverture intrajournalière est partielle sur 12 autres entrées de C et 8 de A. Aucun franchissement de variation absolue de plus de 45 % entre clôtures sur position détenue n’a été relevé. Aucune collecte ou écriture en base.

La prochaine question est de séparer le bonus accordé aux titres dont le rang Oracle s’améliore de la pénalité appliquée à ceux qui reculent. Comparer les deux règles isolément au classement inchangé et à C permettrait de savoir quel mécanisme mérite une nouvelle validation.

## Reproduction et données

Depuis la racine du projet, avec l’environnement Python et les archives locales E49, E52, E62 et SIP, lancer dans cet ordre les modules suivants.

```text
python -m scripts.research.us_e63_selection
python -m scripts.research.us_e63_replay
python -m scripts.research.us_e63_review
```

[Trajectoires](trajectories.csv) · [Sélections](selections.csv) · [Scores](scores.csv) · [Achats](trades.csv) · [Contributions](summary.csv) · [Simulations](accounts.csv) · [Capital quotidien](equity.csv) · [Robustesse](sensitivity.csv) · [Retraits groupés](omissions.csv) · [Retraits individuels](single_exclusions.csv) · [Variations extrêmes](crossings.csv) · [Contrôles](manifest.json)
