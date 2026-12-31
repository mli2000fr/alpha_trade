# E118 · E116-A protège-t-elle mieux grâce au choix des dates ?

**E116-A reste en recherche.** Elle réduit la pire baisse de 4,37 points par rapport à E74-B5, mais de seulement 0,11 point par rapport à un budget fixe comparable. Parmi 999 calendriers aléatoires à fréquence identique, 363 limitent autant ou davantage la baisse. Le [critère de protection fixé avant calcul](protocole.md) n’est pas atteint. Les 32 comptes de validation prospective restent inchangés.

![Baisses de clôture et replis du SPY](comparaison.png)

## A · Même fréquence, dates différentes

[E116-A](../us_e116_correlation_b5_20261231/README.md) mesure la corrélation moyenne entre les titres de la liste B5 à partir des 60 dernières séances. Elle compare la moyenne des cinq dernières mesures quotidiennes disponibles dans la fenêtre de cinq séances à celle de la fenêtre précédente de vingt séances. Il faut au moins trois et douze mesures respectivement. Si la moyenne récente est inférieure ou égale à la précédente, elle divise par deux le budget des nouveaux achats. Sinon, ou si la trajectoire est absente, le budget reste normal. Les protections propres à chaque compte s’appliquent ensuite.

Les 2 997 tirages conservent 406 journées à demi-budget sur 856 et 602 propositions réduites sur 1 305. Le tirage s’effectue par année d’entrée et par nombre de propositions du jour. Le test principal conserve le budget normal des 58 journées sans trajectoire. Les 798 autres sont éligibles. Pour les rotations, on décale les décisions dans chaque groupe chronologique en préservant une partie des séquences.

| Compte ou groupe | Solde final | Baisse maximale | Part moyenne investie | Comptes avec une baisse aussi faible ou plus faible que A |
|:--|--:|--:|--:|--:|
| E74-B5 | 11 815 $ | −23,96 % | 61,05 % | |
| Budget fixe de 78 % | 10 694 $ | −19,69 % | 48,17 % | |
| **E116-A** | **12 783 $** | **−19,58 %** | **47,83 %** | |
| Tous les jours de propositions | 11 042 $ | −20,15 % | 47,24 % | 403 / 999 |
| Jours avec signal uniquement | 10 889 $ | −20,31 % | 47,33 % | 363 / 999 |
| Rotation sur les jours avec signal | 10 971 $ | −20,34 % | 47,32 % | 377 / 999 |

Les trois dernières lignes affichent les médianes de chaque mesure. Le budget fixe est une fraction du budget prévu pour chaque achat. Sa valeur de 78 % a été retenue dans E116 pour sa proximité d’exposition moyenne sur la période. Les écarts sont calculés avant arrondi.

Les 90 % centraux des baisses maximales du groupe principal vont de −23,75 % à −16,80 %. Avec la correction d’un tirage, la proportion qui protège au moins aussi bien que A est de **36,4 %** contre un seuil de 5 %. La baisse observée est donc courante à fréquence comparable. Sur le solde, seulement 83 comptes égalent ou dépassent A, soit 8,4 % après correction. Enfin, 56 satisfont les deux critères à la fois. Ces deux derniers décomptes sont descriptifs. Le résultat le plus intéressant concerne le capital conservé à exposition comparable.

## B · Sept baisses du marché américain

Le SPY sert de repère sur ses cours de clôture. Chaque période va de son dernier sommet à son point bas avant récupération. Les colonnes de portefeuille mesurent la plus forte baisse entre deux clôtures successives ou éloignées, du sommet local au creux suivant, **à l’intérieur de cette période**. Le calcul repart de la clôture du sommet du SPY. Les baisses par rapport à des sommets antérieurs du portefeuille ne sont donc pas incluses.

| Du sommet au creux du SPY | SPY | E74-B5 | E116-A | Budget fixe | Médiane des tirages avec signal |
|:--|--:|--:|--:|--:|--:|
| 02/09 au 04/10/2021 | −5,42 % | −3,37 % | −3,41 % | −2,62 % | −3,12 % |
| 03/01 au 12/10/2022 | −25,36 % | −14,45 % | **−8,50 %** | −11,19 % | −11,37 % |
| 27/03 au 19/04/2024 | −5,35 % | −7,16 % | −5,58 % | −5,95 % | −4,96 % |
| 16/07 au 05/08/2024 | −8,41 % | −10,14 % | −9,01 % | −8,02 % | −7,26 % |
| 19/02 au 08/04/2025 | −19,00 % | −15,86 % | **−12,60 %** | −12,68 % | −13,22 % |
| 29/10 au 20/11/2025 | −5,07 % | −8,98 % | −7,20 % | −6,51 % | −6,87 % |
| 27/01 au 30/03/2026 | −9,13 % | −9,74 % | −9,48 % | −7,91 % | −7,56 % |

A protège mieux que B5 six fois sur sept, mieux que le budget fixe trois fois et mieux que la médiane deux fois. En 2022, un seul tirage sur 999 fait au moins aussi bien sur la baisse interne. Sur ce même intervalle, A finit en hausse de 9,57 % malgré une baisse intermédiaire de 8,50 %. Les dates des sept épisodes sont déterminées après coup et plusieurs comparaisons sont effectuées. Ce résultat isolé ne suffit pas pour anticiper une future crise.

La pire baisse de A sur toute l’étude commence le 19 février 2021 à 5 794 $ et touche 4 659 $ le 21 janvier 2022. Le précédent sommet est retrouvé le 26 octobre 2022. Pour B5, la baisse maximale commence le 11 novembre 2024 et se termine au creux du 8 avril 2025. Elle précède donc le sommet du SPY du 19 février 2025. Le SPY n’a retrouvé son sommet de janvier 2022 qu’en janvier 2024, ce qui explique l’absence d’un épisode séparé en 2023.

## C · Retirer une année à la fois

| Année retirée | Baisse de A | Baisse de B5 | Baisse du budget fixe | Médiane des tirages | Avance finale de A sur B5 |
|:--|--:|--:|--:|--:|--:|
| 2021 | −17,45 % | −23,96 % | −19,69 % | −19,59 % | +765 $ |
| 2022 | −19,47 % | −23,96 % | −19,69 % | −20,42 % | +42 $ |
| 2023 | −19,58 % | −23,96 % | −19,69 % | −20,49 % | +904 $ |
| 2024 | −19,58 % | −21,47 % | −17,29 % | −18,09 % | +573 $ |
| 2025 | −19,58 % | −21,47 % | −17,29 % | −16,89 % | +88 $ |
| 2026 | −19,58 % | −23,96 % | −19,69 % | −20,31 % | +1 617 $ |

Les rendements quotidiens des cinq années restantes sont recomposés dans l’ordre à partir de 5 000 $. Les positions et les quantités d’origine conservent l’influence de l’année retirée. A conserve une baisse moins forte et un meilleur solde que B5 dans les six cas. Son avance se réduit à 42 $ sans 2022 et 88 $ sans 2025. Sans 2024 ou sans 2025, le budget fixe et la médiane des tirages protègent mieux que A.

**Six rejeux complémentaires** gardent tous les cours et désactivent les réductions pendant une seule année, avec recalcul des ordres et des protections. Sans celles de 2022, le solde passe de 12 783 $ à 11 757 $. Sans celles de 2025, il tombe à 12 014 $. Sans celles de 2026, il monte à 14 288 $, soit 1 505 $ de plus. Dans ce dernier cas, la pire baisse sur six ans reste celle de janvier 2022. Cela ne mesure pas à lui seul le risque pris en 2026. Choisir les années à désactiver avec le recul introduirait un biais.

## Limites et reproduction

Le rejeu reprend les [archives des 30 comptes](../us_virtual30_2021_2026/README.md), les actions entières, les frais de 0,08 % par côté et les protections du moteur B5. Les 3 005 comptes comprennent deux références rejouées, 2 997 tirages et six neutralisations. Le budget fixe est repris séparément des archives E116. Les 1 505 clôtures de A et de B5 reproduisent E116 à 0,0000001 $ près. Frais, quantités, soldes et absence de positions finales sont vérifiés.

L’univers est reconstitué et les données intrajournalières et de dividendes sont partielles. Les sélections s’arrêtent le 16 octobre 2026, début de la zone jaune du graphique. Les comptes sont en liquidités au plus tard le 2 novembre et les soldes restent constants jusqu’au 30 décembre. Les simulations partagent les mêmes cours, déjà examinés dans les études précédentes. Les fréquences annuelles sont connues après coup. Ces comparaisons historiques ne donnent pas une probabilité de réussite future.

[Protocole](protocole.md) · [Références](references.csv) · [Comparaison](comparaison.csv) · [3 005 comptes](comptes.csv) · [Replis du SPY](replis_spy.csv) · [Stabilité](stabilite.csv) · [Décisions](decisions.csv) · [Courbes](courbes.csv) · [Empreintes](manifest.json)

Les CSV expriment les rendements en fractions décimales. Dans les courbes, les centiles sont recalculés à chaque clôture. Depuis la racine du dépôt, avec les archives E116 et les données du rejeu initial, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e118_protection
.\.venv\Scripts\python.exe -m scripts.research.us_e118_rapport
.\.venv\Scripts\python.exe -m pytest -o addopts= -q tests/test_us_e116_b5.py tests/test_us_e117_hasard.py tests/test_us_e118_protection.py
```
