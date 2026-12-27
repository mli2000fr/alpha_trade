# E55 — Combien de pilotes doivent proposer le même achat ?

**Suivi prospectif activé après cette étude.** La page Portefeuilles virtuels affiche « E55 · Consensus E49 à deux tailles ». Un seul compte de 100 000 USD reçoit les décisions des quatre pilotes E49 à l’étape 10 du batch, indépendamment de l’hybride E53. Le compte démarre sans position à la première sélection E49 scellée. Les pilotes démarrent aux séances 0, 5, 10 et 15. Un premier achat est possible après dix séances, à trois votes. L’historique des votes et les poids cibles sont consultables aux clôtures communes. Aucun solde de backtest n’est repris. Ce suivi ne déclenche aucun ordre Alpaca.

**Résultat.** Sur les 198 séances avec E49, la règle qui investit le montant prévu à quatre voix, la moitié à trois et rien en dessous finit à 112 526 $ contre 110 063 $ pour E54. L’avantage disparaît en retirant les trois meilleurs contributeurs. Le vote seul ne démontre pas une meilleure sélection des titres le même jour. E55 reste en recherche.

![E55 sur E49 et effet des exclusions](e55.png)

## D’où viennent les votes ?

Le programme simule quatre fois les mêmes règles. Les pilotes démarrent aux séances 0, 5, 10 et 15 et ont chacun cinq places. Ils voient la même sélection LONG du jour. Leurs achats précédents, les sorties et les places restantes diffèrent. Un pilote vote pour un titre quand il propose de l’acheter à la prochaine ouverture. L’absence de vote peut simplement indiquer qu’il détient déjà le titre. Ces quatre pilotes partagent le même modèle et ne fournissent pas quatre avis indépendants.

Exemple du [journal des votes](votes.csv) pour E49 en continu. Le 27 janvier 2026 après clôture, les quatre pilotes proposent CERT pour le lendemain. Seul le deuxième propose également VRNS, SANM, BVN et FUTU. Ainsi CERT obtient quatre votes et les quatre autres titres un vote chacun. Dans les simulations isolées, CERT perd 5,21 % net. Une unanimité peut donc aussi déboucher sur un stop.

E55 regroupe ces propositions dans **un seul compte de 100 000 $**. Pour une proposition moyenne de 12 000 $, la règle à deux tailles autorise 12 000 $ à quatre votes, 6 000 $ à trois, sinon zéro. La protection mixte, les disponibilités et l’arrondi en titres entiers s’appliquent ensuite. E53 virtuel conserve ses quatre comptes séparés. E55 n’a aucun effet sur leur suivi ou sur les ordres du batch.

## Comparaison des comptes du 5 janvier au 16 octobre 2026

Frais de 0,08 % à chaque achat et vente. Les replis mesurent la pire baisse depuis un précédent sommet sur les valorisations de cinq minutes. L’exposition est la proportion moyenne du compte investie en titres.

| Règle | Capital E49 | Repli E49 | Exposition E49 | Achats E49 | Capital hybride |
|---|---:|---:|---:|---:|---:|
| Un pilote | 97 926 $ | −21,80 % | 67,2 % | 156 | 96 267 $ |
| Un pilote à demi-taille | 98 980 $ | −12,15 % | 34,4 % | 156 | 98 209 $ |
| E54 proportionnel aux votes | 110 063 $ | −12,10 % | 52,6 % | 149 | 88 920 $ |
| Unanimité exigée | 111 653 $ | −13,23 % | 36,9 % | 80 | 99 185 $ |
| Au moins trois voix à pleine taille | 109 099 $ | −12,59 % | 53,5 % | 113 | 95 582 $ |
| **Quatre à pleine taille, trois à moitié** | **112 526 $** | **−11,32 %** | 45,0 % | 113 | **101 090 $** |
| Trois voix ou ralliement sur trois séances | 103 543 $ | −13,31 % | 58,3 % | 127 | 97 012 $ |
| Trois voix ou ralliement sur cinq séances | 105 979 $ | −12,94 % | 60,5 % | 130 | 94 089 $ |

Les deux variantes de trajectoire acceptent les propositions du jour à trois voix ou plus. Elles acceptent également à pleine taille un titre à une ou deux voix si un nouveau pilote rejoint aujourd’hui ceux des séances précédentes, portant à trois au moins le nombre de pilotes distincts dans la fenêtre. Un titre absent aujourd’hui reste exclu. Sur E49, cela ajoute 25 propositions sur trois séances et 31 sur cinq par rapport au seuil strict de trois. Ces deux variantes réduisent le capital final et aggravent le repli sur la période continue.

## L’unanimité permet-elle de mieux choisir le titre ?

Chaque proposition du compte continu est rejouée isolément avec une cible de 10 000 $, une entrée à l’ouverture suivante, un stop à 5 %, la sortie à la onzième ouverture, les dividendes et frais. Les quatre pilotes doivent avoir démarré. Les dix dernières séances d’entrée sont exclues pour disposer du même horizon, même en cas de sortie anticipée. Plusieurs propositions peuvent concerner le même titre.

| Votes E49 | Propositions | Gagnantes | Taux de réussite | Rendement moyen net |
|---|---:|---:|---:|---:|
| 1 | 111 | 28 | 25,2 % | −1,32 % |
| 2 | 56 | 15 | 26,8 % | −2,07 % |
| 3 | 55 | 23 | 41,8 % | +0,89 % |
| 4 | 79 | 33 | 41,8 % | +2,12 % |

**Le calendrier change la lecture du tableau.** Sur les 46 séances avec des titres unanimes et d’autres moins soutenus, le premier groupe gagne la comparaison 19 fois. En donnant le même poids à chaque séance, les moyennes sont de −0,16 % pour les titres unanimes et +1,11 % pour les autres. Le seuil de trois voix ne l’emporte que 27 fois sur 59 face à une ou deux voix. Comparer les propositions du même jour réduit l’effet des dates, sans neutraliser les différences entre titres.

Un diagnostic supplémentaire après lecture des résultats isole les jours où toutes les propositions sont unanimes. Avec E49, les 20 propositions de ces 16 séances donnent +8,20 % en moyenne, avec 13 gains. Les 59 autres propositions unanimes donnent +0,05 % en moyenne, avec 20 gains. Ces deux dernières moyennes pondèrent chaque proposition également. Avec l’hybride, la même distinction donne +5,93 % sur 15 propositions et −1,37 % sur 39. Les deux modèles partagent les mêmes données et l’échantillon est réduit. Il s’agit d’une hypothèse pour une validation future.

## Frais et changements de date

| E49 | Capital au 17 juin depuis janvier | Capital au 16 octobre depuis le 18 juin | Janvier à octobre à 0,18 % | Janvier à octobre à 0,30 % |
|---|---:|---:|---:|---:|
| E54 | 112 302 $ | 90 369 $ | 105 975 $ | 100 516 $ |
| Unanimité | 114 553 $ | 98 584 $ | 108 759 $ | 105 732 $ |
| Trois voix ou plus | 111 795 $ | 92 087 $ | 105 315 $ | 101 047 $ |
| Quatre à pleine taille, trois à moitié | 113 714 $ | 95 414 $ | 109 352 $ | 105 560 $ |

Les deux premières colonnes utilisent les frais usuels. Chaque période repart avec des pilotes neufs. Du 18 juin au 16 octobre, l’unanimité ne produit que 16 achats et une exposition moyenne de 12,6 %, contre 35,5 % pour E54. Cette forte part de liquidités limite les pertes. Pour l’hybride à deux tailles, 101 090 $ deviennent 98 482 $ à 0,18 % puis 94 688 $ à 0,30 % sur la période continue.

Sur des simulations de 40 séances, la règle E49 à deux tailles devance E54 dans 34 des 75 départs du premier semestre, avec un écart médian de −425 $. Elle le devance dans 32 des 45 départs de l’été, avec +1 317 $ d’écart médian, mais seuls 17 de ces 45 comptes terminent en bénéfice. Les fenêtres se chevauchent. La phase de démarrage occupe 15 des 40 séances. En rebasant le compte continu à 100 000 $ juste avant la quatrième activation, la règle à deux tailles termine à 112 449 $ contre 109 871 $ pour E54.

## Dépendance aux grands gagnants

Les titres sont classés après coup par contribution nette sur les positions clôturées de la règle à deux tailles. On interdit leurs achats et on rejoue intégralement les comptes avec les mêmes pilotes et les mêmes exclusions. Les places libérées peuvent être réutilisées.

| Titres retirés | E55 à deux tailles | E54 | Un pilote |
|---|---:|---:|---:|
| Aucun | 112 526 $ | 110 063 $ | 97 926 $ |
| VSEC | 107 189 $ | 105 846 $ | 101 788 $ |
| VSEC, TER et ZS | 91 593 $ | 93 387 $ | 91 709 $ |
| Les trois précédents, BVN et STX | 86 720 $ | 88 711 $ | 81 822 $ |

Les trois premiers titres ont produit à eux seuls environ 15 368 $ de gains clôturés dans le scénario initial. Le retrait est un test de sensibilité, avec un classement impossible à connaître à l’avance. Les 2 463 $ d’avance d’E55 sur E54 dans le scénario complet ne suffisent pas à établir un avantage durable.

## Fichiers et contrôles

[Protocole](protocole.md) · [2 064 simulations](runs.csv) · [Capital quotidien](equity.csv) · [Ordres simulés](orders.csv) · [Propositions isolées](probes.csv) · [Résultats par vote](by_vote.csv) · [Comparaisons le même jour](paired.csv) · [Unanimité de toute la liste](unanimity.csv) · [Départs de 40 séances](starts.csv) · [Exclusions](omissions.csv) · [Empreintes](manifest.json)

Depuis la racine du projet, exécuter `python -m scripts.research.us_e55_consensus` puis `python -m scripts.research.us_e55_review` avec les fichiers locaux d’E52 et d’E54. Les 774 simulations témoins reproduisent capital final, repli, exposition, capital rebasé et nombre d’achats d’E54. Les trajectoires et les ordres détaillés couvrent les trois périodes longues aux frais usuels. Le fichier des votes indique en colonne `pilots` les pilotes qui proposent le titre. La règle à deux tailles est nommée `split`, l’unanimité `all4`, le seuil de trois `min3`, les ralliements `rise3` et `rise5`.

La composition historique de l’univers a été définie rétrospectivement. Les prix de certaines séances sont reconstruits à partir des données journalières. La couverture des données empêche de poursuivre les sélections au-delà du 16 octobre. Les périodes ont déjà servi aux études précédentes. Aucun historique virtuel n’est alimenté par ces résultats.
