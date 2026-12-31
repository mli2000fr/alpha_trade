# E39 — Quand l’ancien modèle LONG change d’avis

**Décision du 26 décembre 2026 · Ne pas activer.** Sur cinq séances, la divergence améliore le capital final simulé de 91 936 $ face à B29. L’avance dépend de très peu de décisions et disparaît quand on passe à dix séances. La règle laisse presque intacte la perte de fin 2024 et début 2025. Les quatre règles échouent aux [critères fixés avant le rejeu](protocole.md).

![Évolution du capital et écart relatif avec B29](e39.png)

## Ce que l’on compare

Pour chaque action déjà sélectionnée par B29, on demande à la version actuelle du modèle et à ses anciennes versions de noter les mêmes données. Un score strictement supérieur à 50 % compte comme un vote LONG. On retient la dernière version utilisée dans chacune des deux dernières années disponibles pour ce même titre et la même identité. Une année peut manquer.

La règle de **divergence** écarte le titre si les deux versions votaient LONG lors d’au moins trois des cinq séances précédentes, puis que seule la plus récente vote encore LONG ce soir. Le jour du signal ne compte pas dans les cinq séances. Exemple du 19 août 2025, CEVA avait quatre accords antérieurs, puis des scores de 64,93 % et 42,38 %. Le pilote achète UI le lendemain. Quand les données manquent, on conserve le choix B29. Les scores servent à comparer les votes et ne garantissent aucune probabilité de réussite future.

Sur **9 472 sélections en 1 190 séances**, 7 182 disposent d’une ancienne version, 4 167 de deux anciennes versions et 7 021 d’un historique complet sur cinq séances pour le duo. Sur les 4 060 sélections couvertes par toutes les règles, la divergence ne bloque que 48 titres-dates et aboutit au même capital final. Les [989 combinaisons de titre et de modèle](models.csv) ont permis de vérifier 46 130 scores archivés sans écart supérieur à 10⁻⁸. Les évaluations de l’ancien modèle et les jours intermédiaires sont reconstruits à partir des données historiques. Il n’y a pas de validation prospective.

## Portefeuilles simulés

Les comptes partent de 100 000 $ en 2021. Après la phase commune, ils valent 93 717 $ à frais usuels et 89 112 $ à frais élevés le 3 janvier 2022. Les signaux vont jusqu’au 30 septembre 2026 et les exécutions du 4 janvier 2022 au 1er octobre 2026. Chaque simulation refait les achats du pilote P2/P4 après classement. En cas de refus, seul un autre titre de la liste B29 peut prendre la place. Les ventes, les stops, les dividendes, les intérêts et les règles de quantité restent identiques. Les valorisations utilisent les données journalières lorsque l’intrajournalier manque.

| Règle | Refus | Capital à 0,08 % | Capital à 0,18 % | Recul maximal à 0,08 % |
|---|---:|---:|---:|---:|
| B29 | 0 | 380 035 $ | 270 525 $ | −23,34 % |
| Deux votes LONG ce soir | 6 020 | 102 675 $ | 79 345 $ | −32,43 % |
| Majorité de deux sur trois | 3 305 | 210 321 $ | 157 071 $ | −28,74 % |
| Deux votes LONG ce soir et au moins 3 accords sur 5 | 6 126 | 85 877 $ | 66 946 $ | −37,91 % |
| Divergence après au moins 3 accords sur 5 | 86 | **471 972 $** | **325 115 $** | −23,25 % |
| Contrôle après au moins 6 accords sur 10 | 74 | 340 596 $ | 239 126 $ | −24,68 % |

Les frais s’appliquent à l’achat et à la vente. Le recul maximal mesure la pire baisse depuis un sommet en incluant les variations en séance. Les écarts sont calculés avant arrondi. Voir les [comptes](portfolios.csv), les [achats communs](overlap.csv) et les [rendements annuels](annual.csv).

## D’où vient l’avance sur cinq séances ?

- **Sélections théoriques.** Sur 1 163 journées avec tous les résultats à J+11, les 85 refus mesurables perdent en moyenne 1,63 % et écartent 3 des 833 hausses d’au moins 15 %. En laissant les places refusées en liquidités, le rendement moyen des paniers passe de 0,522 % à 0,535 %. Les paniers successifs se chevauchent. Ces chiffres ne se cumulent pas comme le rendement d’un compte. Voir les [paniers](baskets.csv).
- **Achats réels du simulateur.** Les 86 refus concernent 34 titres et 85 dates. Seules [six dates](direct.csv) changent directement les achats à état identique du pilote. EXTR est écarté deux fois en septembre 2023, CEVA est remplacé par UI, BELFB par CNR, BL par COTY et ATRO par WDC. Avec les effets sur les liquidités et les places disponibles ensuite, 780 achats sur 867 restent identiques à B29, qui comptait 859 achats. La règle conserve 89 des 95 grands gagnants de B29 au même jour d’entrée et en compte 95 au total.
- **Concentration.** En annulant ensemble les refus de CEVA et BL, le capital tombe à 400 687 $, soit 20 651 $ d’avance. Cet écart intègre les achats ultérieurs. Les [15 retraits de deux dates](pairs.csv) restent devant B29 à frais usuels, 14 à frais élevés. Pour BL, l’ancienne version date de 2024. Exiger l’année immédiatement précédente réduit l’avance à 22 279 $ à frais usuels et 2 754 $ à frais élevés. Voir les [retraits individuels](influence.csv).
- **Baisse du 27 novembre 2024 au 4 avril 2025.** La perte atteint 20,41 % contre 20,43 % pour B29. Il n’y a aucun refus en janvier 2025. Aucun des six refus de la période ne change directement le panier acheté. L’avantage annuel de 2025 arrive plus tard.

## Solidité du résultat

L’écart quotidien moyen atteint +1,85 point de base à frais usuels. Sur 10 000 rééchantillonnages par blocs de 20 séances, la valeur p unilatérale passe de 0,049 à **0,195** après correction de Holm des quatre règles, au-dessus du seuil de 0,05. Les blocs de 10 et 40 séances donnent 0,208 et 0,228 après correction. Sur 99 [tirages aléatoires des refus](permutations.csv) aux mêmes dates, 6 égalent ou dépassent le capital obtenu à frais usuels et 11 à frais élevés. L’avance annuelle apparaît en 2025 et sur la partie disponible de 2026, soit deux années sur les trois requises. À frais élevés, le recul maximal se dégrade très légèrement, de 25,709 % à 25,721 %. Voir les [tests](tests.csv) et le [verdict initial](manifest.json).

### Contrôles exploratoires après lecture des résultats

Les [30 combinaisons aux deux tarifs](sensitivity.csv) mesurent la fragilité de la règle. Les votes antérieurs restent définis à 50 %. Avec trois accords sur cinq, exiger un score de l’ancien modèle inférieur ou égal à 49,5 % ou 49 % laisse une avance de 84 741 $ à frais usuels. À 47,5 %, elle tombe à 16 458 $. Au seuil initial de 50 %, deux accords sur cinq donnent −1 575 $, quatre sur cinq +71 945 $ et six sur dix −39 440 $. Ces contrôles ne permettent pas de choisir un nouveau réglage sur la même période. Voir les [diagnostics](diagnostic.md) et le [plan de sensibilité](sensibilite.md).

## Reproduction locale

Les [décisions figées](choices.csv), les tableaux et le graphique viennent de la révision Git `4192b8bb` de `develop_recherche_dev`. Le manifeste d’origine est conservé tel quel et référence les scripts de cette révision. La branche de travail disponible s’arrête à E24 avant cette reprise. Le contrôle indépendant utilise son moteur de portefeuille et les archives locales de B29 et d’E39, sans importer la chaîne d’entraînement E25 à E38. Il vérifie les sélections et les 26 courbes de capital à chaque clôture à 0,000001 $ près, puis produit le tableau de sensibilité. Il ne recalcule pas les scores des modèles.

Depuis la racine du projet sous PowerShell, avec les archives locales présentes dans `artifacts/research`, exécuter les deux commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e39_sensitivity
.\.venv\Scripts\python.exe -m pytest -o addopts= -q --no-cov tests/test_us_e39_sensitivity.py tests/test_us_e19_rotation.py tests/test_us_e8_collectif.py tests/test_us_e2_capacity.py tests/test_us_e1_b29.py
```

Aucun changement du batch, des comptes Alpaca ou des portefeuilles virtuels.
