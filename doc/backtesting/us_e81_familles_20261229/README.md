# E81 · Apprendre par familles de titres

**Le modèle par famille C termine à 141 235 $ pour 100 000 $ investis. Il échoue au critère de redémarrage en juin face au modèle commun B.** Le témoin E à groupes aléatoires atteint 147 724 $ sur ce même parcours. Le résultat ne permet donc pas d’attribuer l’avance de C au regroupement des titres par comportement. Aucune variante E81 activée en suivi virtuel ou en production.

## Résultats des portefeuilles

Le [protocole](protocole.md) compare six règles de présélection avec le moteur d’[E80](../us_e80_mutualisation_20261229/README.md). La période couvre 198 séances du 5 janvier au 16 octobre 2026 avec 100 000 $ au départ, cinq places par compte et des actions entières. Les frais s’appliquent séparément à l’achat et à la vente. Le rendement, le recul maximal depuis un sommet en tenant compte des variations en séance et les achats correspondent à 0,08 % par côté.

| Présélection | Solde à 0,08 % | Rendement | Recul maximal | Achats | Solde à 0,18 % |
|---|---:|---:|---:|---:|---:|
| A · Per Symbol E49 | 97 926 $ | −2,07 % | −21,80 % | 156 | 93 475 $ |
| B · Modèle commun E80-B | 113 331 $ | +13,33 % | −16,19 % | 152 | 108 169 $ |
| **C · Six familles** | **141 235 $** | **+41,23 %** | **−11,82 %** | 158 | **135 197 $** |
| D · Rangs de B et C à parts égales | 102 547 $ | +2,55 % | −22,44 % | 152 | 95 567 $ |
| E · Six groupes aléatoires | 147 724 $ | +47,72 % | −9,82 % | 144 | 139 380 $ |
| F · Rangs Oracle et Per Symbol E62-F | 130 045 $ | +30,05 % | −19,70 % | 151 | 124 363 $ |

![Capital des six portefeuilles et pouvoir de classement quotidien](e81.png)

## Ce que les modèles apprennent

Les 2 198 962 exemples d’entraînement des 1 788 titres sont identiques à ceux d’E80. Les résultats étaient connus au plus tard le 31 décembre 2025. Les familles et les arbres restent fixes pendant le test. La méthode k-means regroupe les titres selon leur volatilité, leur trajectoire, leur sensibilité au marché, leurs fortes hausses et leurs résultats après une hausse ou une baisse de 5 % sur cinq séances. C utilise un LightGBM par famille, E utilise les mêmes paramètres et permute les titres entre groupes de mêmes effectifs.

Le tableau donne les moyennes des profils individuels. La sensibilité indique de combien le rendement à cinq séances a varié en moyenne pour un point de variation du marché dans la régression historique. La dernière colonne mesure l’écart au marché quand SPY a perdu au moins 2 % en cinq séances.

| Famille | Titres | Exemples | Sensibilité à SPY | Écart pendant les baisses de SPY |
|---|---:|---:|---:|---:|
| 1 | 393 | 485 926 | 0,56 | +1,60 point |
| 2 | 411 | 510 166 | 1,03 | −0,16 point |
| 3 | 345 | 423 877 | 0,77 | +0,79 point |
| 4 | 358 | 438 126 | 1,30 | −1,18 point |
| 5 | 147 | 179 206 | 1,02 | +0,16 point |
| 6 | 134 | 161 661 | 1,81 | −3,16 points |

Les modèles changent les titres retenus après Oracle, à quota identique. Pour chaque règle, le pilote historique recalcule P2 sur la liste, utilise les entrées Per Symbol d’origine dans les étapes suivantes et conserve P4 et la protection mixte. Chaque portefeuille suit sa propre trajectoire.

## Le point faible de C

À 0,08 %, C gagne 27 904 $ de plus que B sur le parcours entier. Sur les quinze fenêtres de quarante séances, C bat A dix fois et B onze fois aux deux tarifs. À 0,08 %, l’écart médian face à B est de +2 190 $. Ces fenêtres se chevauchent.

| Variante | Reprise de A le 18 juin | Départ en espèces le 18 juin | Retrait des trois meilleurs titres de A | Victoires sur B à 0,08 % puis 0,18 % |
|---|---:|---:|---:|---:|
| A | 97 926 $ | 82 462 $ | 84 009 $ | 9 et 8 |
| B | 113 921 $ | **115 134 $** | 113 331 $ | — |
| C | **128 444 $** | 107 676 $ | 130 115 $ | 11 et 11 |
| D | 115 895 $ | 93 842 $ | 103 608 $ | 8 et 9 |
| E | 108 024 $ | 102 590 $ | 147 724 $ | 11 et 11 |
| F | 85 436 $ | 92 602 $ | 128 648 $ | 9 et 9 |

Les soldes indiqués correspondent à 0,08 %. La reprise hérite du compte A et de son pilote à la clôture du 17 juin, soit 110 231 $. Le redémarrage repart de 100 000 $ en espèces avec un pilote neuf. Dans ce dernier scénario, C termine **7 458 $ derrière B** et son recul maximal est plus profond de 2,83 points. À 0,18 %, il termine 7 545 $ derrière B, avec un recul plus profond de 2,48 points. C remplit les critères face à A, mais la règle exige de les satisfaire aussi face à B. D échoue déjà contre A, avec sept fenêtres gagnantes sur quinze et un solde inférieur au capital initial à 0,18 %.

## Les grands gagnants expliquent-ils le gain ?

Le retrait prévu au protocole bloque, pour tous les comptes, les achats de SANM, TER et VSEC, les trois plus grands contributeurs réalisés de A à 0,08 %. Il ne change pas les pilotes et ne remplace pas les achats bloqués. En complément, un [test rétrospectif](own_winners.csv) retire les meilleurs contributeurs de chaque stratégie à tour de rôle.

| Compte à 0,08 % | Sans son premier contributeur | Sans ses trois premiers contributeurs |
|---|---:|---:|
| B | 104 219 $ | 88 198 $ |
| C | 124 370 $ | 107 459 $ |
| E | 127 397 $ | 105 785 $ |

Pour C, EFOR est acheté le 24 juillet à 19,69 $ et vendu le 7 août à 31,90 $. Les 1 059 actions génèrent 12 887 $ après frais. Les archives comportent neuf séances complètes et deux partielles pendant cette position. Les cours journaliers confirment les prix d’ouverture et affichent des volumes positifs sur les onze séances. Exclure EFOR coûte au total 16 864 $ en tenant compte des effets sur les achats suivants. Retirer aussi MTRN et FICO ramène le gain à 7,46 % et le recul maximal à 20,07 %. Il s’agit d’un diagnostic après coup, sans modification de la règle de sélection.

## Pourquoi un témoin aléatoire passe-t-il devant ?

Le hasard porte sur l’affectation des titres aux six modèles. Les modèles apprennent ensuite sur des données historiques réelles. E est le tirage prévu avant le replay. Quatre autres permutations ont été évaluées après coup uniquement sur les prédictions. Le rendement net moyen des signaux du premier tirage atteint +0,876 %, contre −0,045 % à +0,258 % sur les quatre autres. Les signaux se chevauchent et ces moyennes ne sont pas des gains de portefeuille. C atteint +0,377 % et B +0,404 %. Les [cinq tirages](permutations.csv) invitent à rester prudent sur les 147 724 $ de E.

Sur les 29 421 résultats évaluables de 188 séances, l’AUC moyenne quotidienne vaut 0,5065 pour A, 0,5410 pour B, 0,5331 pour C, 0,5429 pour D et 0,5347 pour E. L’AUC mesure la fréquence à laquelle un gagnant est classé devant un perdant, avec un demi-point en cas d’égalité. D classe le mieux en moyenne et ne transforme pas cette petite avance en meilleure performance.

Une explication à tester est que les probabilités des six modèles ne se comparent pas directement. C attribue en moyenne 54,15 % de réussite à la famille 1, contre 30,13 % observés sur seulement 156 issues. La famille 6 reçoit 30,40 % pour 28,53 % observés sur 12 222 issues. C réserve 1 469 de ses 1 893 candidatures aux familles 1 à 3, contre 418 pour B. Les contrôles de cours éliminent ensuite 209 candidatures de C, dont 44 sur SNEX et 40 sur EFOR, contre 14 pour B. Ces exclusions concernent des dates précises.

## Contrôles et limites

Les 228 simulations principales utilisent les mêmes comptes, cours et frais que les témoins d’E80. Les valeurs quotidiennes, les frais et les achats de A, B et F concordent avec E80. Les deux tarifs et les scénarios sont détaillés dans [les comptes](accounts.csv). Le test supplémentaire de retrait reproduit les soldes de départ avant toute exclusion.

Les données à cinq minutes de C sont complètes pour 707 observations titre-séance, partielles pour 166 et remplacées par les cours journaliers pour 130. Les contrôles ne permettent aucun achat sans cours d’ouverture. Les données manquantes, l’univers fixe, les fenêtres qui se chevauchent et la réutilisation de la période limitent la portée des conclusions.

## Reproduire et examiner les résultats

Depuis la racine du projet, avec l’environnement Python et les archives E80 disponibles, exécuter les modules suivants. Sauter la collecte des prix si les fichiers E81 sont présents pour conserver les mêmes données. La collecte utilise la base locale en lecture seule. La dernière vérification ajoute le contrôle de sensibilité au manifeste.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e81_train
.\.venv\Scripts\python.exe -m scripts.research.us_e81_prices
.\.venv\Scripts\python.exe -m scripts.research.us_e81_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e81_shuffle
.\.venv\Scripts\python.exe -m scripts.research.us_e81_review
.\.venv\Scripts\python.exe -m scripts.research.us_e81_sensitivity
.\.venv\Scripts\python.exe -m scripts.research.us_e81_review
```

- [Familles](families.csv), [répartition des candidatures](mix.csv), [prédictions](predictions.csv), [qualité des classements](skill.csv), [résultats par séance](skill_daily.csv).
- [Listes](selections.csv), [signaux](signals.csv), [scores du pilote](scores.csv), [propositions](plans.csv), [ordres simulés](orders.csv), [couverture des cours](coverage.csv).
- [Critères](summary.csv), [comparaisons](comparisons.csv), [soldes quotidiens](daily.csv), [empreintes](manifest.json).
