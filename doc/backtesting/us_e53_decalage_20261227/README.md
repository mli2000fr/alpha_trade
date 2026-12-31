# E53 — Quatre départs décalés pour un même capital

**Mise à jour après E54.** Le portefeuille virtuel « E53 · Hybride à quatre pilotes » est activé pour 100 000 USD au total. Il attend la première sélection E49 scellée après la clôture à l’étape 10. Les quatre parts de 25 000 USD démarrent aux séances 0, 5, 10 et 15. Si un lancement manque, aucune décision d’achat n’est créée rétroactivement. Le total inclut les parts en attente. L’IHM compare les clôtures communes dès la première publication. Aucun ordre Alpaca.

**Correction de la référence historique.** Du 5 janvier au 16 octobre, le replay rapproché du fonctionnement quotidien donne **96 582 USD** pour les quatre parts hybrides. Le premier calcul à 113 213 USD ci-dessous supposait connus les achats des pilotes à l’ouverture pour y faire suivre les comptes. Le suivi quotidien contrôle les 60 rendements et fige les propositions la veille. Voir le [détail des écarts dans E54](../us_e54_consensus_20261227/README.md) et le [rapprochement chiffré](../us_e54_consensus_20261227/bridge.csv). Les tableaux et graphiques ci-dessous documentent l’expérience initiale. Ils ne constituent pas une prévision du suivi activé.

![Évolution du capital et résultats des 45 départs](e53.png)

## Ce que représente une part

Le compte unique démarre avec 100 000 USD. Dans la variante principale, quatre comptes indépendants de 25 000 USD démarrent à cinq séances d’intervalle. Par exemple, pour le départ du 18 juin, ils commencent les 18 et 26 juin puis les 6 et 13 juillet. Les sommes en attente font partie du capital dès le premier jour et ne rapportent rien. Chaque pilote choisit ses achats selon ses positions et son historique. Les pilotes théoriques à 100 000 USD d’E52 servent uniquement à prendre les décisions. Aucune somme de ces pilotes ne s’ajoute à celle des quatre comptes.

Deux témoins isolent les effets. Quatre comptes simultanés mesurent l’effet de la taille de chaque part et des titres entiers. Quatre départs décalés suivant un **pilote commun** conservent le calendrier et les liquidités initialement en attente, tout en suivant une seule suite de propositions. Chaque compte conserve sa protection mixte. Les frais sont de 0,08 % à chaque achat ou vente sauf indication contraire.

## Les deux dates de référence d’E52

| Départ et stratégie | Compte unique | Quatre pilotes | Pilote commun décalé | Pire repli unique → quatre pilotes |
|---|---:|---:|---:|---:|
| 5 janvier, E49 | 98 679 $ | 92 826 $ | 99 096 $ | −18,75 % → −19,75 % |
| 5 janvier, hybride | 116 186 $ | 113 213 $ | 108 533 $ | −15,33 % → −16,70 % |
| 18 juin, E49 | 94 282 $ | 90 751 $ | 95 600 $ | −13,95 % → −13,79 % |
| 18 juin, hybride | 83 943 $ | 86 963 $ | 83 895 $ | −19,21 % → −15,02 % |

Les quatre comparaisons se terminent le 16 octobre 2026. **Pour le départ du 18 juin, l’hybride économise 3 021 $ de pertes et E49 perd 3 531 $ de plus** avec les quatre pilotes. Les replis sont calculés sur la somme des valorisations synchrones de cinq minutes, depuis le plus haut du portefeuille total. Un repli moins marqué ne garantit pas un meilleur capital final.

## 45 départs de l’été, chacun sur 40 séances

Les dates vont du 18 juin au 21 août. On mesure à quel point le capital final dépend du départ. Plus l’écart-type est faible, plus les résultats sont regroupés. Le dixième centile donne le niveau en dessous duquel tombent environ 10 % des résultats. Les séances communes aux fenêtres rendent les observations dépendantes.

| Stratégie | Capital médian | Dixième centile | Écart-type | Départs bénéficiaires |
|---|---:|---:|---:|---:|
| E49 unique | 96 169 $ | 90 749 $ | 5 517 $ | 12/45 |
| E49 avec pilote commun décalé | 97 284 $ | 93 326 $ | 3 944 $ | 12/45 |
| E49 avec quatre pilotes | 96 696 $ | 93 513 $ | 3 280 $ | 10/45 |
| Hybride unique | 97 606 $ | 90 885 $ | 5 859 $ | 16/45 |
| Hybride avec pilote commun décalé | 98 087 $ | 94 476 $ | 3 847 $ | 13/45 |
| Hybride avec quatre pilotes | 99 275 $ | 94 201 $ | 3 559 $ | 14/45 |

L’écart-type baisse de 41 % pour E49 et de 39 % pour l’hybride. Les quatre pilotes devancent le compte unique dans 27 cas sur 45 pour E49 et 28 pour l’hybride. Ils devancent le pilote commun décalé dans seulement 20 et 21 cas. La médiane des écarts calculés date par date peut différer de la différence des médianes de chaque stratégie.

En fixant cette fois la fin au 16 octobre pour tous les départs, la dispersion baisse d’environ moitié pour les deux stratégies. **Aucun des 45 départs avec quatre pilotes ne termine en bénéfice**, contre deux avec le compte unique pour chaque stratégie. La fin de période est commune à toutes ces simulations.

## Une partie de la stabilité vient des liquidités

Sur les 40 séances, la part moyenne investie, prise à la médiane des 45 départs, passe de 66,8 % à 53,7 % pour E49 et de 67,6 % à 54,6 % pour l’hybride. Pour neutraliser le rendement des 15 premières séances, on ramène les courbes à 100 000 USD à la clôture précédant la quatrième activation. Les positions et la mémoire des pilotes restent en place.

- **E49**, sur les 25 séances restantes, investit 64,6 % avec quatre pilotes contre 65,9 % en compte unique. La dispersion baisse de 17 %. Face au pilote commun décalé, l’écart médian apparié est de +176 $, +68 $ puis −90 $ à 0,08 %, 0,18 % et 0,30 % par côté.
- **L’hybride** investit 66,3 % contre 66,4 %. La dispersion baisse de 10 %. Face au pilote commun décalé, il conserve +872 $, +870 $ puis +819 $ d’écart médian aux mêmes tarifs, avec respectivement 29, 29 et 27 victoires sur 45.

Les comparaisons après la quatrième activation réduisent l’influence des liquidités initiales. Elles ne rendent pas les positions identiques. Les résultats restent sensibles à la phase de marché et à la durée du test.

## Contrôle exploratoire du 5 janvier au 17 juin

Ce contrôle a été ajouté après lecture des résultats d’été. Il couvre 75 départs de 40 séances. Les quatre pilotes réduisent à nouveau la dispersion, de 31 % pour E49 et de 32 % pour l’hybride. Le dixième centile passe de 90 393 à 93 989 $ pour E49 et de 94 268 à 97 539 $ pour l’hybride.

| Mesure | E49 unique | E49 à quatre | Hybride unique | Hybride à quatre |
|---|---:|---:|---:|---:|
| Capital médian | 103 465 $ | 104 008 $ | 106 633 $ | 105 759 $ |
| Départs bénéficiaires | 47/75 | 49/75 | 55/75 | 57/75 |
| Capital du 5 janvier au 17 juin sans redémarrage | 115 560 $ | 110 508 $ | 131 780 $ | 131 290 $ |

À date de départ identique, les quatre pilotes ne dépassent le compte unique que dans 37 cas pour E49 et 36 pour l’hybride. Après les 15 premières séances, l’hybride à quatre pilotes dépasse le pilote commun décalé dans 46 cas sur 75 avec un écart médian de +1 553 $. Cette observation justifie de surveiller l’effet des historiques indépendants, sous réserve de tenir compte du coût des premières séances.

## Autres répartitions et décision

Les deux variantes supplémentaires ne donnent pas de règle universelle. Du 18 juin au 16 octobre, la répartition sur cinq séances consécutives donne 91 224 $ avec l’hybride, contre 86 960 $ pour les deux moitiés décalées de dix séances. À partir du 5 janvier, ces valeurs atteignent 110 974 $ et 107 967 $, en dessous des 116 186 $ du compte unique. Pour E49 sur la période de janvier à octobre, les deux parts finissent à 99 074 $ et les cinq à 94 277 $.

**L’effet le plus reproductible est la réduction de la dispersion liée au démarrage.** La comparaison avec le pilote commun et les résultats de janvier empêchent de conclure à un supplément de rendement systématique. Pour une observation future, figer le calendrier à l’avance et conserver en parallèle le compte unique, les quatre parts à pilote commun et les quatre pilotes indépendants. Comparer les trois sur leurs dates communes en incluant les espèces depuis le premier jour.

## Reproduction et limites

L’étude réutilise les données [E52](../us_e52_hybride_20261227/README.md) et leurs limites. Univers constitué rétrospectivement, prix quotidiens de substitution sur certaines séances, couverture insuffisante pour continuer les sélections après le 16 octobre. Les règles laissent jusqu’à cinq positions par part. Les comptes peuvent acheter le même titre et la répartition peut aussi augmenter le nombre de titres distincts. Aucune compensation d’ordres entre parts. Les positions ouvertes sont valorisées à la fin. Les fenêtres déjà étudiées ne constituent pas une validation prospective.

Depuis la racine, avec l’environnement du projet et les fichiers locaux d’E52, exécuter `python -m scripts.research.us_e53_replay` puis `python -m scripts.research.us_e53_review`. Le premier module vérifie les empreintes E52, les courbes des comptes uniques et les résultats des 45 démarrages à 0,08 % et 0,18 %. Les contrôles sont dans `tests/test_us_e53_decalage.py`.

[Protocole](protocole.md) · [Contrôle ajouté](complement.md) · [Résultats détaillés](runs.csv) · [Synthèse](comparisons.csv) · [Courbes quotidiennes](equity.csv) · [Ordres simulés des quatre parts à 0,08 %](orders.csv) · [Empreintes](manifest.json)

Dans les fichiers, `single` désigne le compte unique, `same` les quatre départs simultanés, `shared` les départs décalés à pilote commun et `four` les quatre pilotes indépendants. Les séries `fixed` et `winter_spring` durent 40 séances. La série `common` finit le 16 octobre. La mesure `after` exprime un capital rebasé à la clôture de la quinzième séance. Le repli maximal porte toujours sur toute la fenêtre.
