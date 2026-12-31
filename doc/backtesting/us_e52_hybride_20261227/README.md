# E52 — L’avantage de l’ancienne espérance et de l’ancien P2 dépend du démarrage

**Décision expérimentale** — Conserver E49 dans le batch. La combinaison hybride reste une piste pour un suivi virtuel en parallèle si l’objectif est d’étudier la dépendance au démarrage. Sa supériorité ne se confirme pas sur les 84 séances supplémentaires avec des comptes neufs. Aucun compte n’a été créé ou modifié et aucune prédiction n’a été écrite en base.

![Évolution du capital à partir de deux dates de démarrage](e52.png)

L’hybride garde l’Oracle et les scores LONG d’E49. Il reprend les poids du lot précédent pour l’espérance de gain et pour P2, qui participe au classement et ajuste les montants. Le pilote simule les places disponibles et propose les achats. Chaque compte les suit en titres entiers avec sa propre protection mixte. Les deux stratégies reçoivent les mêmes candidats au départ de chaque séance. Elles ne détiennent pas toujours les mêmes titres.

## Le résultat change après le 17 juin

Chaque ligne part de 100 000 USD avec 0,08 % de frais par achat ou vente. Le repli maximal mesure la pire baisse depuis un précédent sommet intrajournalier. Le test continu garde toutes les positions et l’historique de janvier.

| Période | Séances | Capital E49 | Capital hybride | Repli E49 | Repli hybride |
|---|---:|---:|---:|---:|---:|
| 5 janvier au 17 juin, reproduction E51 | 114 | 115 560 USD | 131 780 USD | −14,22 % | −12,88 % |
| **18 juin au 16 octobre, nouveau départ** | **84** | **94 282 USD** | **83 943 USD** | **−13,95 %** | **−19,21 %** |
| 5 janvier au 16 octobre, en continu | 198 | 98 679 USD | 116 186 USD | −18,75 % | −15,33 % |

Le point de départ du 18 juin est le premier jour d’entrée après E51. Cette période était absente de la comparaison E51. Le test reste rétrospectif, avec une composition de l’univers connue après coup. Il ne valide pas les modèles annuels LONG 2027.

**Sur les 84 séances supplémentaires**, l’hybride subit 52 sorties sur stop et compte 15 gains sur 73 positions clôturées, contre 42 stops et 23 gains sur 68 pour E49. Il obtient six gains nets d’au moins 15 % contre cinq, ce qui ne suffit pas à compenser les pertes. Les comptes ont 21 achats en commun à date et titre identiques. Quatre positions restent ouvertes pour l’hybride et deux pour E49, valorisées dans le capital final. En septembre, E49 gagne 3,66 % et l’hybride perd 3,79 %. En octobre jusqu’au 16, les deux reculent de 9,79 % et 6,82 % respectivement.

## Ce que change l’historique du pilote

Les rendements suivants portent **uniquement sur les mêmes séances du 18 juin au 16 octobre**. Les lignes modifient ce qui est conservé au départ. Le pilote tient compte des places déjà prises, du risque et des achats antérieurs.

| État de départ le 18 juin | E49 | Hybride |
|---|---:|---:|
| Nouveau pilote et nouveau compte | −5,72 % | −16,06 % |
| Pilote démarré en janvier, nouveau compte de 100 000 USD | −15,77 % | −10,03 % |
| Pilote et compte démarrés en janvier, variation depuis la clôture du 17 juin | −14,61 % | −11,83 % |

L’ordre des deux stratégies s’inverse dès que les comptes neufs suivent les pilotes de janvier. La trajectoire antérieure des décisions explique donc une partie importante du résultat. Un suivi virtuel pertinent devrait conserver chacun des deux pilotes, figer sa date de départ et comparer les comptes sur leur période commune. Les deux variantes perdent de l’argent dans chacune de ces trois comparaisons.

## Frais, capital et changements de date

Avec un départ le 18 juin, l’hybride termine derrière E49 avec un repli plus profond **dans les 18 couples capital-frais**. À l’inverse, il termine devant dans les 18 cas en continu depuis janvier. Le pilote reste à 100 000 USD avec 8 points de base par côté dans chaque simulation.

| Coût par côté | E49, compte de 100 000 USD | Hybride, compte de 100 000 USD | E49, compte de 4 000 USD | Hybride, compte de 4 000 USD |
|---|---:|---:|---:|---:|
| 0,08 % | 94 282 USD | 83 943 USD | 3 829 USD | 3 410 USD |
| 0,18 % | 92 606 USD | 81 985 USD | 3 760 USD | 3 357 USD |
| 0,30 % | 90 515 USD | 78 582 USD | 3 649 USD | 3 267 USD |

- **45 dates de départ.** Les simulations se terminent toutes le 16 octobre et disposent d’au moins 40 séances. À frais usuels, l’hybride devance E49 dans 25 cas, mais chaque stratégie ne termine au-dessus de son capital initial que dans 2 cas. L’écart médian en faveur de l’hybride est de 1 066 USD. Le 18 juin est le départ le moins favorable à l’hybride en écart relatif. En partant le 22 juin, il finit à 94 800 USD contre 85 313 USD pour E49. Le 23 juin, il atteint 101 415 USD contre 92 983 USD.
- **61 exclusions individuelles.** Avec le départ du 18 juin, les deux pilotes sont relancés en retirant le même titre avant T3, sans changer les modèles ni les candidats d’origine hors exclusion. L’hybride passe devant dans 9 cas. L’écart va de −19 715 USD sans PODD à +15 921 USD sans ZS. Chaque exclusion modifie les places disponibles par la suite.
- **Autres associations.** À 0,08 % de frais par côté, sur les 84 séances, l’ancienne espérance avec le nouveau P2 donne 97 117 USD et la nouvelle espérance avec l’ancien P2 donne 77 061 USD. La meilleure de ces deux variantes sur cette fenêtre avait terminé dernière sur les 114 séances initiales. Le classement change fortement entre périodes.

Ces comparaisons se recouvrent. Les 18 couples, 45 dates et 61 exclusions ne sont pas des validations indépendantes.

## Quand le marché ou le portefeuille se dégrade

Les groupes sont définis avant l’ouverture à partir des clôtures précédentes. Les chiffres composent uniquement les rendements des séances du groupe, sans changer les positions ou déclencher un nouvel achat. Les groupes peuvent se recouper.

| Condition sur la période neuve | Séances | E49 | Hybride |
|---|---:|---:|---:|
| SPY en baisse sur 20 séances | 30 | +7,04 % | −2,29 % |
| SPY stable ou en hausse sur 20 séances | 54 | −11,92 % | −14,09 % |
| E49 déjà en recul d’au moins 5 % depuis sa meilleure clôture | 27 | +1,49 % | −3,13 % |

Dans cette fenêtre, SPY ne clôture jamais à 5 % ou plus sous le sommet de ses 60 dernières clôtures avant une séance simulée. La résistance à une forte baisse du marché reste à vérifier. Sur les 13 observations de ce type dans la période E51, déjà examinée, les rendements cumulés sont de +13,07 % pour E49 et +11,96 % pour l’hybride.

## Données et limites

- Le calcul d’inférence reconstitue 1 774 titres le 18 juin, contre 1 649 dans l’archive de préparation des données d’entraînement. Les deux calculs n’appliquent pas la même sélection initiale. Le calcul du replay suit la voie d’inférence et reproduit les 203 604 scores Oracle précédemment enregistrés, les quatre classements et les huit courbes E51 aux deux premiers tarifs. L’univers reste fixé à 1 788 titres.
- La couverture requise de 93 % correspond à 1 663 titres. Les 199 jours de signal du 2 janvier au 16 octobre satisfont le seuil. Du 19 octobre au 24 décembre, les 48 séances disponibles comptent entre 1 629 et 1 648 titres. Aucun seuil n’a été abaissé. Ce constat concerne le replay historique sur univers fixe. Le batch PAPER utilise son propre contrôle des titres actifs et négociables.
- Le contrôle prolongé autorise le signal du 16 octobre à entrer le 19. Il bloque ensuite les nouvelles sélections et suit les sorties du portefeuille existant. Les dernières ventes E49 et hybride interviennent les 26 et 27 octobre. À la clôture du 24 décembre, les soldes sont de 96 140 USD et 117 799 USD. Il n’y a plus d’exposition en novembre et décembre. Le test prolongé ne valide donc pas deux mois supplémentaires de sélection.
- Sur les 84 séances, à 100 000 USD et 8 points de base, E49 utilise 373 observations titre-séance complètes, 38 partielles et 43 journalières. L’hybride en utilise 344, 59 et 47. Les observations intrajournalières remises à l’échelle sont incluses, respectivement 13 et 12. Les replis réels pourraient être sous-estimés.

## Reproduction et résultats

[Protocole](protocole.md) · [Données éligibles](coverage.csv) · [Comparaisons par capital et frais](pairs.csv) · [Mois](months.csv) · [Conditions de marché](regimes.csv) · [Départs](start_pairs.csv) · [Pilotes conservés](warm_guide.csv) · [Exclusions](omissions.csv) · [Achats comparés](purchases.csv) · [Empreintes](manifest.json)

[Référence E51](reference_accounts.csv) · [Nouvelle période](fresh_accounts.csv) · [Capital quotidien](fresh_equity.csv) · [Ordres simulés](fresh_orders.csv) · [Propositions des pilotes](fresh_plans.csv) · [Période continue](continuous_accounts.csv) · [Fin des positions](runoff_accounts.csv)

Depuis la racine du projet, exécuter avec le Python du projet les modules `scripts.research.us_e52_oracle`, `scripts.research.us_e52_inputs`, `scripts.research.us_e52_replay` et `scripts.research.us_e52_review` dans cet ordre. Les deux premiers lisent les historiques locaux et les modèles conservés. Les contrôles sont dans `tests/test_us_e52_hybride.py`. Les fichiers de simulation sont isolés dans `artifacts/research/us_e52_hybride/20261227-v1`.
