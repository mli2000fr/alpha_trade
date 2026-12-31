# E117 · E116-C choisit-elle les bons jours pour réduire ses achats ?

**Décision.** Conserver E116-C en recherche. Elle gagne 1 293 $ de plus qu’E74-B5, mais son avantage dépend de 2025 et 109 des 999 calendriers aléatoires du test principal atteignent ou dépassent son solde. Le [critère fixé avant calcul](protocole.md) n’est pas atteint. Aucun changement dans les 32 comptes de validation prospective.

![Distribution des soldes et influence de chaque année](comparaison.png)

## A · Même fréquence, dates différentes

[E116-C](../us_e116_correlation_b5_20261231/README.md) mesure la corrélation entre les achats proposés par le pilote B5 et les titres déjà en portefeuille. Si la moyenne des cinq dernières séances est inférieure ou égale à celle des vingt précédentes, elle réduit de moitié le budget des nouveaux achats. Si la trajectoire est indisponible, elle conserve le budget normal. Les protections communes s’appliquent ensuite.

Les 3 005 simulations partent de 5 000 $. Chaque compte gère ses liquidités, ses positions et ses protections. Les 2 997 tirages conservent les 186 jours de réduction et les 274 propositions concernées sur 1 305, en respectant l’année d’entrée et le nombre de propositions du jour. Le nombre d’achats exécutés peut varier.

| Compte ou groupe | Solde final ou médian | Baisse maximale ou médiane | Part investie moyenne ou médiane | Soldes ≥ C | Solde et baisse au moins aussi favorables |
|:--|--:|--:|--:|--:|--:|
| E74-B5 | 11 815 $ | −23,96 % | 61,05 % | | |
| E116-C | 13 108 $ | −22,43 % | 55,22 % | | |
| Tous les jours de propositions | 11 739 $ | −23,09 % | 55,09 % | 124 / 999 | 74 / 999 |
| Jours avec signal uniquement | 11 841 $ | −23,79 % | 54,78 % | 109 / 999 | 48 / 999 |
| Rotation sur les jours avec signal | 11 883 $ | −23,41 % | 54,77 % | 106 / 999 | 54 / 999 |

Dans le test principal, les 406 jours sans trajectoire restent inchangés. Sur les 450 autres, on tire au sort les dates des réductions. C devance 890 comptes sur 999. Les 90 % centraux des soldes vont de 10 360 $ à 13 491 $. Le résultat de C se situe dans cette plage. Avec la correction d’un tirage, la proportion qui atteint ou dépasse C vaut (109 + 1) / 1 000, soit **11,0 %**, au-dessus du seuil de 5 % prévu au protocole. Ce chiffre ne donne pas une probabilité de réussite future.

La rotation décale les décisions dans chaque groupe de dates et conserve en partie les séries de réductions. Elle aboutit à 10,7 %. Les 48 comptes qui égalent ou dépassent C sur les deux mesures dans le test principal sont un indicateur descriptif. Le critère principal porte sur le solde seul.

## B · D’où viennent les gains ?

Chaque achat des deux comptes est classé selon le signal de C connu la veille de son ouverture. Les gains sont nets des frais et incluent les dividendes disponibles ainsi que les ajustements de positions.

| Signal de C | Propositions | Achats de C | Net de C | Net d’E74-B5 | Écart |
|:--|--:|--:|--:|--:|--:|
| Trajectoire absente | 617 | 479 | +4 307 $ | +3 840 $ | +467 $ |
| Trajectoire disponible, budget normal | 414 | 328 | +4 079 $ | +3 904 $ | +174 $ |
| Trajectoire disponible, demi-budget | 274 | 210 | −277 $ | −930 $ | +652 $ |
| Total avant arrondi | 1 305 | 1 017 | +8 108 $ | +6 815 $ | +1 293 $ |

Les opérations sans signal génèrent 53 % du gain net de C. Le compte d’origine gagne aussi sur ces dates. Les écarts reflètent notamment les différences de capital disponible et de quantités achetées. Les 652 $ de pertes en moins sur les achats réduits dépendent fortement de 2025. Sur ces achats, l’écart est de +847 $ en 2025 et de −384 $ en 2024. Le [détail par année d’entrée](signal.csv) rapporte aussi le résultat au cumul des montants achetés, qui peut réutiliser plusieurs fois le même capital.

## C · Une seule année change la conclusion

| Année | Avance de C sur B5 en omettant le rendement annuel | Solde de C en désactivant seulement les réductions de cette année | Apport des réductions au solde final |
|:--|--:|--:|--:|
| 2021 | +1 443 $ | 13 241 $ | −134 $ |
| 2022 | +1 060 $ | 12 944 $ | +163 $ |
| 2023 | +782 $ | 12 974 $ | +134 $ |
| 2024 | +1 792 $ | 13 746 $ | −638 $ |
| **2025** | **−151 $** | **11 862 $** | **+1 246 $** |
| 2026 | +814 $ | 13 138 $ | −30 $ |

La deuxième colonne recompose cinq rendements annuels déjà réalisés. En omettant 2025, C finit à 10 445 $ contre 10 596 $ pour B5. Les positions et le capital qui ont produit les rendements des autres années gardent la trace de 2025.

Les deux dernières colonnes utilisent six comptes supplémentaires. Tous les cours sont conservés. Les dates de réduction de C restent figées, sauf pendant une année où le budget redevient normal. Chaque compte recalcule ses achats et ses ventes. Sans les réductions de 2025, il reste seulement **48 $** d’avance sur E74-B5. En 2026, malgré le bon rendement annuel de C, les réductions de l’année ont coûté environ 30 $ sur la trajectoire rejouée. Les effets ne sont pas additifs.

## Portée et reproduction

Le calendrier des dates mesurables provient des positions historiques de C et les fréquences annuelles sont connues après coup. Les tirages sont des diagnostics rétrospectifs. Tous partagent les mêmes cours et les mêmes modèles. Les expériences antérieures ont déjà utilisé ces années. Une validation prospective reste nécessaire pour juger la généralisation.

Les hypothèses du [rejeu initial](../us_virtual30_2021_2026/README.md) s’appliquent, dont les frais de 0,08 % par côté, les actions entières, les archives intrajournalières et de dividendes partielles et l’univers reconstitué. Du 4 janvier 2021 au 30 décembre 2026, les 1 505 soldes de clôture de C et d’E74-B5 reproduisent E116 à 0,0000001 $ près. Dernière sélection le 16 octobre 2026. Tous les soldes sont constants à partir du 2 novembre. Quantités, frais et soldes finaux contrôlés pour chaque compte.

[Comparaison](comparaison.csv) · [3 005 comptes](comptes.csv) · [Courbes](courbes.csv) · [Décisions](decisions.csv) · [Opérations](operations.csv) · [Signal](signal.csv) · [Stabilité](stabilite.csv) · [Empreintes](manifest.json)

Les CSV expriment les rendements en fractions décimales. Dans les courbes, les centiles quotidiens décrivent les 999 comptes du test principal. Les archives locales E116 et les données de marché du rejeu initial sont nécessaires. Depuis la racine du dépôt, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e117_hasard
.\.venv\Scripts\python.exe -m scripts.research.us_e117_rapport
.\.venv\Scripts\python.exe -m pytest -o addopts= -q tests/test_us_e116_b5.py tests/test_us_e117_hasard.py
```
