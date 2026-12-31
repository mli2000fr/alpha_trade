# Pourquoi les trois premiers ont reculé en 2026

![Performance cumulée des quatre portefeuilles et du SPY](courbes_2026.png)

[Pourquoi E74-B5 finit devant en 2026 et quelles conséquences pour E111](analyse_e74_b5.md)

E33, E28-E26 et P2 ont ouvert les mêmes 172 positions en 2026, aux mêmes dates. Elles ont aussi soldé les quatre positions héritées de 2025. Les dates et les motifs de sortie coïncident pour les 176 positions. Les montants investis diffèrent. E74-B5 a ouvert 158 positions, dont 43 communes avec E33 le même jour.

## Évolution du capital

Les rendements sont calculés depuis la clôture du 31 décembre 2025. SPY sert de repère de marché hors dividendes. Les portefeuilles ont conservé le capital accumulé depuis 2021.

| Date | E33 | E28-E26 | P2 | E74-B5 | SPY |
|:--|--:|--:|--:|--:|--:|
| 22/01 | +13,24 % | +14,60 % | +14,47 % | +14,47 % | +1,04 % |
| 20/03 | −3,97 % | −4,33 % | −7,98 % | +12,39 % | −4,89 % |
| 01/06 | +18,87 % | +21,46 % | +22,30 % | +47,20 % | +11,24 % |
| 30/06 | +14,10 % | +17,14 % | +17,30 % | +54,24 % | +9,51 % |
| 31/07 | +8,35 % | +10,12 % | +10,79 % | +44,88 % | +9,55 % |
| 17/08 | +14,55 % | +16,14 % | +17,90 % | +59,05 % | +13,31 % |
| 31/08 | +8,89 % | +10,74 % | +12,96 % | +54,91 % | +12,48 % |
| 30/09 | +5,97 % | +5,99 % | +10,96 % | +46,88 % | +11,84 % |
| 16/10 | −2,25 % | −2,80 % | +1,05 % | +35,61 % | +11,93 % |
| 20/10 | −3,13 % | −3,67 % | −0,49 % | +34,69 % | +12,78 % |
| 02/11 | −1,43 % | −2,21 % | +1,79 % | +34,63 % | +10,29 % |
| 30/12 | −1,43 % | −2,21 % | +1,79 % | +34,63 % | +6,99 % |

| Compte | Fin 2025 | 1er juin | 20 octobre | Repli du 1er juin au 20 octobre | Fin 2026 | Frais en 2026 |
|:--|--:|--:|--:|--:|--:|--:|
| E33 | 17 197 $ | 20 443 $ | 16 659 $ | −18,51 % | 16 952 $ | 663 $ |
| E28-E26 | 17 209 $ | 20 902 $ | 16 578 $ | −20,69 % | 16 829 $ | 715 $ |
| P2 | 16 449 $ | 20 118 $ | 16 369 $ | −18,64 % | 16 744 $ | 818 $ |
| E74-B5 | 8 776 $ | 12 918 $ | 11 820 $ | −8,49 % | 11 815 $ | 464 $ |

Pour P2, le repli de janvier à mars a même été plus prononcé que celui de juin à octobre. Le 16 octobre, la dernière sélection exploitable précède la baisse de couverture Oracle sous 93 %. Dès le 2 novembre, les trois comptes ne détiennent plus aucune action. Une fin de graphique horizontale indique donc une absence de positions. La simulation ne permet pas de savoir ce qui se serait passé avec des sélections complètes en novembre et décembre.

## Résultat net des positions selon la date d’achat

Chaque position est suivie jusqu’à sa vente, même si elle franchit le 1er juin. Les gains sont donc différents des variations de capital entre deux clôtures, qui intègrent les positions encore ouvertes. Les montants sont nets de frais.

| Achats | Positions par compte | Gagnantes E33 | Stops E33 | E33 | E28-E26 | P2 |
|:--|--:|--:|--:|--:|--:|--:|
| Du 1er janvier au 1er juin | 85 | 34 | 50 | 2 297 $ | 2 540 $ | 2 131 $ |
| Après le 1er juin | 87 | 25 | 58 | −2 766 $ | −3 328 $ | −2 305 $ |

Pour E33, les 58 stops après le sommet ont coûté 7 563 $ au total, dont cinq sorties sur saut de cours. Les 29 ventes à l’échéance ont rapporté 4 796 $ nets au total. Sur les 87 achats, 25 ont gagné de l’argent. Les 62 autres ont perdu de l’argent.

### Titres qui ont le plus pesé sur E33 après le 1er juin

| Titre | Achats | Gains nets |
|:--|--:|--:|
| RMBS | 3 | −587 $ |
| VRRM | 3 | −561 $ |
| ASX | 3 | −491 $ |
| UTI | 3 | −480 $ |
| FLEX | 3 | −460 $ |

Ces cinq titres, identifiés après coup, cumulent −2 579 $ sur 15 achats tous perdants. Les retirer rétroactivement surestimerait la performance. Sur tous les titres, les 48 rachats dans les 20 séances suivant une sortie totalisent −902 $. Les 39 autres achats totalisent −463 $. Les rachats ne suffisent donc pas à expliquer la baisse.

## Le score LONG a-t-il averti de la dégradation ?

Pour contrôler la sélection avant la gestion de portefeuille, chaque signal des trois premiers trimestres est évalué séparément. Chaque titre et chaque date comptent une fois. Le modèle donne un score de probabilité de gain. On le compare aux gains réellement observés dans la simulation journalière avec stop de 5 %, échéance de dix séances et frais de 0,08 % à chaque opération. Les autres candidats ont un score LONG disponible et satisfont le même seuil de qualité historique de 0,5 dans les 179 premiers rangs Oracle. Les signaux se chevauchent et ne sont pas indépendants. Les étiquettes d’octobre sont incomplètes.

| Trimestre | Signaux retenus | Score moyen | Part gagnante | Rendement moyen par signal | Autres candidats |
|:--|--:|--:|--:|--:|--:|
| T1 | 592 | 61,98 % | 36,49 % | +1,12 % | −0,29 % |
| T2 | 612 | 63,83 % | 34,31 % | +0,61 % | +1,76 % |
| T3 | 594 | 62,69 % | 29,29 % | −0,98 % | −0,83 % |

Au troisième trimestre, la plupart des candidats sont en difficulté et le classement LONG ne protège pas de la baisse. Le score moyen reste élevé malgré le recul du taux de réussite. Ces observations motivent un contrôle de la calibration du modèle, sans démontrer une inversion permanente. La date du sommet a été repérée après coup et ne constitue pas un signal de vente utilisable à l’avance.

[Courbes quotidiennes en fractions](courbes_2026.csv) · [Ordres complets](ordres.csv) · [Méthode et limites](README.md)
