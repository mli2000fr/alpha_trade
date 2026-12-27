# E44 — Adapter les achats LONG au régime de marché

**27 décembre 2026 · Ne pas activer E44.** La réduction supplémentaire de 25 % en marché très dégradé amortit la baisse de fin 2024 à début 2025. Elle coûte 33 249 $ de capital final par rapport à la seule alternance entre E43 et E42 aux frais habituels. E44 devance E43 sur une seule des quinze fenêtres de quatre trimestres à ces frais.

![Capital final, recul maximal et baisse de fin 2024 à début 2025](e44.png)

## Comment fonctionne la règle

Le [protocole](protocole.md) fixe quatre votes à la clôture pour l’ouverture suivante. Chaque famille émet une alerte si au moins deux de ses trois indicateurs signalent une fragilité.

- **Tendance** — Le SPY clôture sous sa moyenne sur 5, 20 ou 60 séances.
- **Volatilité** — La volatilité annualisée du SPY sur 5, 10 ou 20 séances dépasse 20 %.
- **Participation à la hausse** — Moins de la moitié des titres dépassent leur moyenne sur 20 séances ou sur 50 séances, ou la part quotidienne de titres en hausse est inférieure à 50 % en moyenne sur cinq séances. L’univers E12 compte 1 790 titres, avec au moins 500 observations par mesure.
- **Résultats LONG** — Les rendements nets moyens des paniers B29 sur 5, 20 ou 60 séances sont négatifs. Un résultat entre dans les calculs après son échéance à J+11, même pour les sorties précoces. La moyenne sur cinq séances manque dix fois dans la période principale. L’horizon manquant ne vote pas.

| Alertes | Régime | Règle | Séances | Propositions |
|---|---|---|---:|---:|
| 0 ou 1 | Favorable | [E43](../us_e43_deux_tailles_20261227/README.md), 100 % ou 50 % | 640 | 418 |
| 2 | Dégradé | [E42](../us_e42_risque_20261227/README.md), 100 %, 75 % ou 50 % | 152 | 122 |
| 3 ou 4 | Très dégradé | 75 % du montant E42, soit 75 %, 56,25 % ou 37,5 % | 147 | 117 |

Pour un budget de 10 000 $ et un titre à risque élevé selon E42, les trois tailles possibles selon le marché sont 5 000 $, 5 000 $ et 3 750 $. Les montants sont ensuite arrondis en actions entières. E44 réduit 198 des 657 propositions. Le solde reste disponible sans titre de remplacement. Les sorties suivent les règles habituelles. Voir les [indicateurs par séance](regimes.csv) et les [décisions par titre](proposals.csv).

## Comparaison à départ identique

Les comptes autonomes partent de 100 000 $ en 2021. Après un parcours commun sous B29, ils valent 124 249 $ à 0,08 % de frais par côté ou 111 147 $ à 0,18 % le 3 janvier 2023. La période principale couvre les 939 séances suivantes jusqu’au 1ᵉʳ octobre 2026. Les trois courbes de référence correspondent à celles d’E43 à 0,000001 $ près. Les quatre règles principales réalisent les mêmes 656 achats, dont 652 clôturés et quatre ouverts au terme de la période.

| Règle | Capital à 0,08 % | Recul maximal | Capital à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| E42 | 422 200 $ | −20,57 % | 314 437 $ | −22,14 % |
| E43 | 429 994 $ | −20,63 % | 307 848 $ | −22,77 % |
| **E44** | **389 821 $** | **−18,98 %** | **284 127 $** | **−22,24 %** |
| Bascule seule entre E43 et E42 | 423 070 $ | −20,45 % | 302 135 $ | −22,56 % |
| E42 avec réduction supplémentaire en marché très dégradé | 391 962 $ | −19,11 % | 291 052 $ | −21,00 % |
| E44 sur les seules mesures ponctuelles | 378 826 $ | −20,72 % | 282 851 $ | −23,32 % |

Le recul maximal mesure la plus forte baisse depuis un sommet en tenant compte des variations en séance. Les trois dernières lignes sont des contrôles descriptifs. La bascule seule applique E43 avec zéro ou une alerte, E42 dans les autres cas. Le contrôle ponctuel utilise le rendement du SPY, son amplitude absolue, la part des titres en hausse et le panier arrivé à échéance la veille. Les trajectoires apportent 10 995 $ sur ce rejeu par rapport à ce contrôle. Elles réduisent aussi le nombre de propositions ajustées de 282 à 198. Voir les [comptes détaillés](accounts.csv).

## Où la réduction supplémentaire aide et où elle coûte

**Baisse du 27 novembre 2024 au 4 avril 2025.** Les comptes repartent des mêmes positions B29. Sur ces 86 séances, 36 sont classées très dégradées et 30 des 76 propositions subissent la réduction supplémentaire.

| Frais par côté | B29 | E42 | E43 | Bascule seule | E44 |
|---|---:|---:|---:|---:|---:|
| 0,08 % | −20,43 % | −17,67 % | −18,47 % | −18,33 % | **−17,27 %** |
| 0,18 % | −22,33 % | −19,20 % | −19,34 % | −19,18 % | **−17,99 %** |

Aux frais habituels, E44 réduit la perte de 1,06 point face à la bascule seule et de 0,39 point face à E42, avant arrondi. Sur les achats classés très dégradés puis clôturés pendant ce rejeu, la perte nette passe de 14 238 $ à 10 655 $ par rapport à la bascule seule.

**Sur toute la période principale**, les achats classés très dégradés comptent 116 exécutions dont 113 clôturées. Ils incluent 16 grands gagnants. Les montants ci-dessous portent uniquement sur ce groupe aux frais habituels.

| Positions clôturées | Bascule seule | E44 |
|---|---:|---:|
| Pertes cumulées | 132 855 $ | 92 736 $ |
| Gains cumulés | 191 425 $ | 138 593 $ |
| Résultat net | +58 570 $ | +45 856 $ |
| Dont gains des 16 grands gagnants | 116 460 $ | 83 932 $ |

La réduction supplémentaire évite 40 118 $ de pertes et sacrifie 52 832 $ de gains sur ce groupe. Les écarts sont calculés avant arrondi. Par exemple, le signal CRNX du 8 avril 2025 reste classé très dégradé. L’achat du 9 avril rapporte 7 907 $ à la sortie du 24 avril, contre 11 140 $ avec la bascule seule. Les changements de capital disponible et de protection influencent ensuite les autres achats. Le résultat de ce groupe explique donc une partie de l’écart final. Voir la [décomposition par régime](attribution.csv), les [achats E44](trades_E44.csv) et les [achats de la bascule seule](trades_switch.csv).

Tous régimes confondus, les 65 achats B29 ayant gagné au moins 15 % net sont toujours de grands gagnants. Leur bénéfice cumulé passe de 600 077 $ à 530 873 $, soit **88,47 % des gains conservés** contre un minimum prévu de 95 %. L’exposition moyenne d’E44 atteint 66,86 %, contre 69,72 % pour la bascule seule, 67,94 % pour E42 et 70,44 % pour E43.

## Stabilité et limites

- **Autre départ.** Les 150 propositions supplémentaires d’avril à décembre 2022 amènent E44 à 129 425 $ le 3 janvier 2023, contre 124 249 $ pour B29 à 0,08 %. En poursuivant sans interruption jusqu’en octobre 2026, E44 termine à 377 469 $, B29 à 380 035 $, E42 à 398 570 $ et E43 à 409 387 $. L’avantage d’E44 face à B29 disparaît.
- **Fenêtres de quatre trimestres.** À chaque départ, les quatre comptes reprennent le même état B29. Sur 15 fenêtres, E44 gagne 5 fois contre B29, 4 contre E42 et 1 contre E43 à 0,08 %. À 0,18 %, elle gagne respectivement 5, 3 et 3 fois. Les fenêtres se chevauchent. Voir les [périodes](windows.csv) et les [fréquences de victoire](stability.csv).
- **Calendrier.** Pour isoler le rôle des dates de déclenchement, 99 décalages circulaires déplacent les régimes sans déplacer les scores des actions. À 0,08 %, 82 donnent au moins autant de capital, mais aucun ne limite autant le recul maximal. À 0,18 %, 49 font au moins aussi bien sur les deux mesures. Il s’agit d’un diagnostic rétrospectif qui ne peut pas être utilisé pour décider à l’avance. Voir les [décalages](shifts.csv) et leur [synthèse](controls.csv).
- **Tests.** Aucun avantage statistique sur les trois références avec les 10 000 rééchantillonnages appariés par blocs de 20 séances et la correction de Holm. Les [tests](tests.csv) incluent des blocs de 10 et 40 séances. Seuls 5 des 17 [critères](manifest.json) sont satisfaits.
- **Données.** Les mêmes périodes ont déjà servi à d’autres recherches. Le moteur utilise des cours quotidiens pour 676 observations sur 4 833 lorsque le détail en séance manque dans le rejeu principal E44. Les simulations ne prouvent pas que la protection se reproduira sur des dates inédites.

## Suite proposée

Pour E45, tester si le marché reste fragile ou commence à se redresser après une forte baisse. Comparer une levée de la réduction supplémentaire après confirmation du redressement de la participation et du SPY à la bascule seule et à E44. Mesurer séparément la protection pendant la baisse et les gains du rebond. Conserver les seuils d’E42 et E43.

## Reproduction locale

Les archives de recherche antérieures sont nécessaires. Les ordres, courbes et empreintes des entrées sont dans `artifacts/research/us_e44_regime/20261227-v1`. À la racine du projet, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e44_regime
.\.venv\Scripts\python.exe -m scripts.research.us_e44_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e44_review
.\.venv\Scripts\python.exe -m pytest -o addopts= -q --no-cov --tb=short tests/test_us_e44_regime.py tests/test_us_e43_deux_tailles.py tests/test_us_e42_risque.py tests/test_us_e41_tailles.py tests/test_us_e40_degradation.py tests/test_us_e39_sensitivity.py tests/test_us_e19_rotation.py tests/test_us_e8_collectif.py tests/test_us_e2_capacity.py tests/test_us_e1_b29.py
```

Aucun changement du batch, des tâches planifiées, de l’IHM, des portefeuilles virtuels ou des ordres Alpaca.
