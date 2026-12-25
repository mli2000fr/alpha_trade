# E22 — Faut-il vendre une partie des gagnants ou relever leur stop ?

**Décision du 23 décembre 2026 — garder les sorties B29.** Les six règles réduisent les bénéfices à achats identiques et terminent derrière B29 aux deux tarifs dans les comptes autonomes. La vente de la moitié après +15 % permet de conserver plus souvent un gain de 15 %, mais réduit les profits sur les plus fortes hausses. Aucune activation.

![Capital, période difficile et effet direct des six règles sur les bénéfices](diagnostic/e22.png)

## Ce que deviennent les hausses repérées par E21

Les 1 538 franchissements de +15 % relevés dans E21 concernaient tout l’univers des signaux évaluables. B29 ne peut prendre que cinq positions simultanées. Sur ses 858 entrées à frais habituels, 848 ont une cible E21 exploitable. Parmi elles, 157 atteignent +15 % selon les cours journaliers et 62 ne le conservent pas à l’échéance ou avant le stop.

La règle E22 attend une **clôture** à +15 % nets au cours des neuf premières séances puis vend à l’ouverture suivante. Elle intervient sur 90 des 157 cas, dont 29 des 62 qui redonnent leur avance et 61 des 95 qui conservent au moins 15 %. Un plus haut en séance peut donc être trop bref pour déclencher cette protection. Les frais, le nombre d’actions et l’échéance limitent également les ventes. Une clôture à +15 % ne garantit pas ce prix le lendemain.

[Correspondance entre signaux E21 et ventes E22](diagnostic/touch15.csv)

## Les ventes à +15 % en détail

À entrées B29 identiques et 0,08 % de frais par côté, les 90 ventes partielles améliorent 41 positions de 1 479,63 $ au total et dégradent 49 positions de 2 039,67 $. L’effet direct est de **−560,05 $** avant réinvestissement des écarts. Sept opérations supplémentaires dépassent le seuil de 15 % nets. Le montant gagné sur les autres compte davantage.

| Résultat final qu’aurait obtenu B29 | Positions modifiées | Effet total de la vente partielle |
|---|---:|---:|
| Perte | 2 | +352,59 $ |
| De 0 à moins de 15 % | 27 | +930,19 $ |
| De 15 à moins de 25 % | 44 | −527,89 $ |
| 25 % ou plus | 17 | −1 314,93 $ |

Ces groupes ne sont connus qu’après la sortie. Ils servent à expliquer le résultat. Les calculs utilisent les valeurs non arrondies.

- **PI** — achat de dix actions à 203,36 $ le 20 octobre 2025. En vendre cinq à 244,33 $ le 24 octobre transforme une perte de 104,87 $ en gain de 150,62 $ malgré le stop du 30 octobre.
- **AVAV** — achat de dix actions à 244,58 $ le 31 décembre 2025. En vendre cinq à 297,79 $ le 6 janvier réduit le gain final de 1 323,22 $ à 925,49 $. Cette seule position pèse 397,73 $ dans l’écart. Même en la retirant du calcul à entrées fixes, la différence reste négative de 162,32 $.

[Effets par tranche](diagnostic/outcomes.csv) · [Détail des positions modifiées](diagnostic/changes.csv) · [Pertes évitées et bénéfices sacrifiés](diagnostic/attribution.csv)

## Comparaison des six règles

Même départ à 4 000 $ en 2021. Après la période commune, les comptes valent 3 859,61 $ à 0,08 % et 3 686,93 $ à 0,18 % par côté. Comparaison du 4 janvier 2022 au 1er octobre 2026. La première colonne de résultats impose les 858 entrées B29 et additionne les écarts sur les 854 opérations clôturées. Les soldes et reculs correspondent aux comptes autonomes, qui recalculent leurs tailles et leur protection mixte avec le même pilote.

| Règle | Écart direct à 0,08 % | Solde à 0,08 % | Recul maximal en séance à 0,08 % | Solde à 0,18 % |
|---|---:|---:|---:|---:|
| **B29** | — | **15 161 $** | −22,61 % | **10 803 $** |
| Moitié après +10 % | −1 859 $ | 12 237 $ | −22,31 % | 9 140 $ |
| Moitié après +15 % | −560 $ | 14 239 $ | −22,86 % | 10 114 $ |
| Stop au prix de revient | −254 $ | 14 971 $ | −22,57 % | 10 246 $ |
| Stop suiveur | −2 148 $ | 11 691 $ | −25,85 % | 8 264 $ |
| Moitié après essoufflement | −364 $ | 14 240 $ | −23,10 % | 10 628 $ |
| Suiveur et essoufflement | −2 021 $ | 11 809 $ | −25,70 % | 8 379 $ |

À frais habituels, le stop au prix de revient se rapproche le plus du résultat B29. Il change seulement 14 sorties sur 854, loin du minimum de 50 prévu. La variante à +15 % termine avec 103 gains d’au moins 15 % contre 95 pour B29, mais 921,85 $ de moins. Les dates et titres d’entrée coïncident ici, les quantités varient avec le capital. L’exposition moyenne descend de 70,85 % à 68,42 %. Le stop suiveur produit 528 sorties sur stop dont 77 bénéficiaires, contre 457 dont aucune bénéficiaire pour B29.

[Soldes, frais, expositions et sorties](portfolios.csv)

## La baisse de fin 2024 et le rebond de 2025

| Période, frais de 0,08 % par côté | B29 | Moitié à +15 % | Prix de revient | Suiveur | Essoufflement |
|---|---:|---:|---:|---:|---:|
| Décembre 2024 | −6,52 % | −6,52 % | −6,54 % | −7,11 % | −6,90 % |
| Premier trimestre 2025 | −9,72 % | −9,99 % | −9,12 % | −11,22 % | −9,82 % |
| Deuxième trimestre 2025 | +24,64 % | +23,41 % | +24,92 % | +17,94 % | +26,17 % |
| Du 27 novembre 2024 au 8 avril 2025 | −20,57 % | −20,86 % | −20,05 % | −23,23 % | −21,08 % |
| Du 8 avril au 30 juin 2025 | +32,32 % | +31,19 % | +32,59 % | +26,62 % | +34,11 % |
| Ensemble du 27 novembre au 30 juin | +5,10 % | +3,82 % | +6,01 % | −2,80 % | +5,84 % |

Les fenêtres se chevauchent. Le stop au prix de revient améliore légèrement cette période déjà connue. Il ne compense pas son retard sur tout l’historique. La vente après +15 % termine derrière B29 chacune des cinq années, dont 2026 partielle.

[Résultats annuels et périodes de tension](diagnostic/windows.csv)

## Méthode et contrôles

- Le [protocole](protocole.md) fixe les variantes et la décision avant calcul. Le stop initial de 5 % et la sortie à l’ouverture après dix séances restent en place. Après +10 % nets en clôture, le prix de revient couvre les deux frais théoriques. Un écart à la baisse à l’ouverture peut produire une perte. Le stop suiveur suit la meilleure clôture à deux écarts-types des vingt rendements précédents, distance limitée entre 4 et 10 %, sans jamais redescendre.
- L’essoufflement exige une clôture ayant atteint +10 %, puis deux baisses consécutives et au moins 3 % de recul depuis la meilleure clôture. La moitié des actions restantes est vendue une fois, arrondie vers le bas, pour au moins 50 $. Les ventes E22 restent définitives. Les réductions propres à la protection mixte restent restaurables.
- Aux deux tarifs, les courbes et achats B29 concordent avec E21 et la version à achats imposés reproduit la courbe témoin. Le contrôle indépendant des flux, frais et dividendes couvre 23 897 clôtures en comptant les répétitions des scénarios. La version à achats imposés sert uniquement à mesurer l’effet direct, sans contrainte de trésorerie modifiée.
- Les simulations utilisent les données d’exécution locales B29. Sur 6 127 observations titre-séance du témoin à frais habituels, 852 reposent sur des données journalières et 1 005 sur des séries intrajournalières partielles. Les prix de stop et les frais restent des hypothèses de simulation. Une prise de bénéfices par ordre limite en séance reste à étudier.
- Aucune variante ne satisfait les critères aux deux tarifs. Aucun avantage journalier significatif après correction de Holm sur douze tests unilatéraux, avec 10 000 rééchantillonnages par blocs de 20 séances et contrôles à 10 et 40. Ces tests portent sur E22 seule. L’historique a déjà servi aux études précédentes.

[Tests statistiques](bootstrap.csv) · [Manifeste](manifest.json) · [Contrôles](diagnostic/checks.json)

## Reproduction locale

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e22_sorties
.\.venv\Scripts\python.exe -m scripts.research.us_e22_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e22_sorties.py
~~~

Archives dans `artifacts/research/us_e22_sorties/20261223-v1`. Aucun changement du pipeline ni des comptes, aucune collecte extérieure et aucun ordre transmis.
