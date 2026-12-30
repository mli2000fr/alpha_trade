# E82 · Consensus de cinq répartitions de modèles LONG

**La moyenne simple B termine à 125 320 $ pour 100 000 $ de départ.** Elle bat le modèle commun A sur 13 des 15 fenêtres de quarante séances aux deux tarifs. En revanche, elle termine 13 830 $ derrière A en repartant en espèces le 18 juin à 0,08 %. Aucune nouvelle variante ne satisfait tous les critères du [protocole](protocole.md). Aucun changement de modèle actif, de batch ou de suivi virtuel.

## Parcours du 5 janvier au 16 octobre 2026

Les 418 simulations principales couvrent onze règles, deux tarifs et dix-neuf scénarios. Chaque portefeuille dispose de cinq places, en actions entières. Les frais s’appliquent séparément à l’achat et à la vente. Le rendement, le recul maximal depuis un sommet en tenant compte des variations en cours de séance et le nombre d’achats correspondent à 0,08 % par côté.

| Présélection | Solde à 0,08 % | Rendement | Recul maximal | Achats | Solde à 0,18 % |
|---|---:|---:|---:|---:|---:|
| A · Modèle commun E80-B | 113 331 $ | +13,33 % | −16,19 % | 152 | 108 169 $ |
| **B · Moyenne des cinq probabilités** | **125 320 $** | **+25,32 %** | −16,51 % | 149 | **118 918 $** |
| C · Médiane des cinq probabilités | 93 658 $ | −6,34 % | −21,14 % | 152 | 88 901 $ |
| D · Votes et rang de la moyenne | 109 479 $ | +9,48 % | −16,09 % | 152 | 105 167 $ |
| E · D avec progression des votes | 91 615 $ | −8,38 % | −29,25 % | 155 | 88 058 $ |
| F · Per Symbol E49 | 97 926 $ | −2,07 % | −21,80 % | 156 | 93 475 $ |

![Capital et qualité du classement des six règles principales](e82.png)

Les cinq répartitions aléatoires d’[E81](../us_e81_familles_20261229/README.md) utilisent chacune six modèles LightGBM entraînés sur des résultats connus avant 2026. Pour un titre donné, un seul modèle de chaque répartition intervient, d’où cinq scores. Les modèles ont des données en commun. La corrélation moyenne de leurs rangs quotidiens est de 0,554. Deux répartitions retiennent en moyenne 575 candidatures communes sur 1 893.

Chaque soir, B prend la moyenne arithmétique et C la valeur centrale des cinq probabilités. D donne un vote par modèle plaçant le titre dans les 20 % de tête, puis combine à parts égales la proportion de votes et le rang centile de B. E ajoute à D un quart de la progression moyenne des votes face aux 5, 10 et 20 séances précédentes. Les jours d’absence d’un titre sont ignorés. Une fenêtre incomplète ou renseignée moins de la moitié du temps apporte une variation nulle.

Les règles partagent le quota du soir et les contrôles d’E81. Seule la présélection change. Le pilote conserve ses variables E49, dont la probabilité Per Symbol, recalcule P2 dans la liste et applique P4 et la protection mixte. Les propositions à la clôture précèdent l’exécution à l’ouverture suivante.

## Davantage de votes, davantage de gagnants ?

Sur les 31 079 candidatures Oracle communes, 29 421 ont une issue exploitable. Les résultats ci-dessous concernent les signaux théoriques à dix séances, frais de 0,08 % par côté et stop de 5 %. Les signaux se chevauchent et le portefeuille ne peut pas les acheter tous.

| Votes | Signaux évalués | Réussite | Gain moyen si gagnant | Perte moyenne si perdant ou nul | Rendement net moyen |
|---:|---:|---:|---:|---:|---:|
| 0 | 15 622 | 27,76 % | +14,73 % | −5,38 % | +0,200 % |
| 1 | 5 830 | 30,87 % | +12,87 % | −5,38 % | +0,253 % |
| 2 | 3 304 | 31,30 % | +12,26 % | −5,34 % | +0,168 % |
| 3 | 2 268 | 32,10 % | +12,10 % | −5,25 % | +0,316 % |
| 4 | 1 435 | 32,47 % | +11,14 % | −5,24 % | +0,080 % |
| 5 | 962 | 35,45 % | +10,08 % | −5,21 % | +0,212 % |

L’unanimité va de pair avec davantage de réussites, mais les gains des réussites sont plus petits. Parmi les signaux à cinq votes, 42 sur 962 gagnent au moins 20 %, soit 4,37 %. Parmi les signaux sans voix, 1 047 sur 15 622 le font, soit 6,70 %. Ces différences décrivent cet échantillon et ne démontrent pas un effet causal.

L’AUC mesure la fréquence à laquelle un gagnant est classé devant un perdant, avec un demi-point par égalité. Sur 188 séances évaluables, A atteint 0,5410, B 0,5361, C 0,5352, D 0,5372, E 0,5358 et F 0,5065. Un classement aléatoire vaut 0,50. L’erreur quadratique moyenne des probabilités, ou score de Brier, est légèrement inférieure pour B par rapport à A, 0,20745 contre 0,20794. D et E sont des scores de classement.

## Qu’apportent les votes et leurs trajectoires ?

- **Votes contre moyenne, D contre B.** Les votes ajoutent 284 candidatures absentes de B. Seules 24 deviennent des achats sur le parcours principal. D termine 15 842 $ derrière B, avec un recul maximal moins profond de 0,42 point. D bat B sur quatre fenêtres sur quinze aux deux tarifs.
- **Trajectoires contre votes, E contre D.** La progression ajoute 295 candidatures, dont 23 sont achetées. Elle coûte 17 864 $ sur le parcours entier, mais apporte 11 158 $ lors du redémarrage en espèces du 18 juin et 4 301 $ en reprenant le compte commun. E bat D sur sept fenêtres sur quinze aux deux tarifs. Les résultats dépendent du point de départ.
- **Médiane contre moyenne, C contre B.** La médiane gagne huit fenêtres sur quinze, avec un écart médian de +423 $ à 0,08 %, et termine 31 662 $ derrière B depuis janvier.

L’écart de solde inclut les changements de classement du pilote et les places libérées ou occupées par les décisions antérieures. Le tableau [progression à nombre de votes égal](progression.csv) permet de séparer niveau et variation sur les seules fenêtres suffisamment renseignées. Les comparaisons sont fragiles aux extrêmes, car un titre à cinq voix ne peut pas progresser au-delà de cinq.

## Robustesse et calendrier

| Variante | Reprise de A le 18 juin | Départ en espèces le 18 juin | Retrait des trois meilleurs titres de A | Victoires sur A à 0,08 % puis 0,18 % |
|---|---:|---:|---:|---:|
| A | 113 331 $ | 115 134 $ | 88 198 $ | — |
| B | 120 581 $ | 101 303 $ | 121 800 $ | 13 et 13 |
| C | 118 656 $ | 108 999 $ | 85 909 $ | 10 et 10 |
| D | 108 815 $ | 97 146 $ | 98 116 $ | 11 et 11 |
| E | 113 116 $ | 108 304 $ | 81 821 $ | 10 et 10 |
| F | 96 376 $ | 82 462 $ | 97 926 $ | 9 et 8 |

Les trois colonnes en dollars correspondent aux frais de 0,08 %. La reprise hérite du compte commun A à 117 542 $ le 17 juin au soir, avec ses positions et son pilote. Le départ en espèces réinitialise le pilote et le portefeuille à 100 000 $. Le retrait bloque les entrées de PRAA, SHAK et CECO sur le parcours complet, sans remplacement. Les quinze fenêtres se chevauchent.

B gagne 11 989 $ face à A et 27 395 $ face à F sur le parcours entier. En repartant en espèces en juin, B subit un recul maximal de 11,89 % contre 5,15 % pour A et termine à 99 332 $ au tarif élevé. Lors de la reprise du compte A, son recul maximal dépasse celui de A de 1,28 point à 0,08 % et de 1,04 point à 0,18 %. La limite prévue était d’un point.

Dans un [contrôle supplémentaire](own_winners.csv), retirer WDAY du compte B fait passer son solde de 125 320 $ à 103 242 $. En retirant ses trois meilleurs contributeurs réalisés, WDAY, ATRO et INTU, B termine à 94 984 $. Ces retraits sont rétrospectifs. Ils illustrent la sensibilité du portefeuille à quelques achats.

## Répartitions rejouées séparément

| Tirage | Solde à 0,08 % | Recul maximal | Solde à 0,18 % |
|---|---:|---:|---:|
| R81 | 147 724 $ | −9,82 % | 139 380 $ |
| R82 | 106 818 $ | −15,80 % | 102 236 $ |
| R83 | 118 261 $ | −22,25 % | 113 446 $ |
| R84 | 145 266 $ | −11,89 % | 137 329 $ |
| R85 | 124 843 $ | −16,31 % | 119 112 $ |

B dépasse trois tirages sur cinq à 0,08 % et deux sur cinq à 0,18 %. Il reste proche de la médiane des cinq soldes finaux. Choisir les meilleurs tirages après observation introduirait un biais.

**Cas particulier de ZD dans R85.** Le contrôle des mouvements supérieurs à 45 % a arrêté le replay sur une position déjà détenue. Les archives montrent 28,01 $ à la clôture du 2 mars et 41,48 $ à celle du 3 mars 2026, soit +48,09 %. Ce mouvement correspond à [l’annonce de Ziff Davis](https://investor.ziffdavis.com/news/news-details/2026/Ziff-Davis-Announces-Definitive-Agreement-to-Sell-Connectivity-Division-to-Accenture/default.aspx) et à [la hausse documentée par Trefis](https://www.trefis.com/stock/zd/articles/592215/ziff-davis-stock-48-1-2b-asset-sale-to-accenture-unlocks-major-value/2026-03-04). La validation locale de cette seule observation contrôle les cours, les dates et l’absence de division. Elle conserve le rendement exact pour le classement et les prix réels du replay. Dans R85 à 0,08 %, le lot acheté le 26 février et sorti le 12 mars a rapporté 6 988 $. Cette qualification ne concerne aucune des règles A à F.

## Contrôles et limites

Les prédictions des cinq tirages retrouvent les statistiques archivées d’E81. Un calcul indépendant vérifie les votes, les historiques et les rangs avant chaque achat. Les trajectoires, frais et achats de A, F et R81 coïncident avec E81 à calendrier et départ identiques. Les données à cinq minutes de B sont complètes pour 858 observations titre-séance, partielles pour 93 et remplacées par les données journalières pour 54. Les ouvertures absentes de THR et TOELY ne donnent lieu à aucun achat. L’univers fixe, les substitutions de cours, les signaux qui se chevauchent et la réutilisation de la période limitent la généralisation des résultats.

Depuis la racine du projet, avec l’environnement et les archives E81, lancer les modules suivants. La collecte est en lecture seule sur la base historique locale. Pour conserver les cours figés, sauter la deuxième commande si l’archive de prix E82 existe déjà. La dernière vérification intègre les retraits supplémentaires au manifeste.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e82_selection
.\.venv\Scripts\python.exe -m scripts.research.us_e82_prices
.\.venv\Scripts\python.exe -m scripts.research.us_e82_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e82_review
.\.venv\Scripts\python.exe -m scripts.research.us_e82_sensitivity
.\.venv\Scripts\python.exe -m scripts.research.us_e82_review
.\.venv\Scripts\python.exe -m pytest -q tests/test_us_e82_consensus.py
```

- [Probabilités](predictions.csv), [votes](votes.csv), [corrélations](dependence.csv), [candidatures communes](shared.csv), [qualité moyenne](skill.csv), [qualité quotidienne](skill_daily.csv).
- [Listes](selections.csv), [signaux](signals.csv), [scores](scores.csv), [changements de liste](turnover.csv), [propositions](plans.csv), [ordres simulés](orders.csv), [couverture des cours](coverage.csv).
- [Résultats synthétiques](summary.csv), [comparaisons](comparisons.csv), [effet de chaque règle](effects.csv), [comptes](accounts.csv), [soldes quotidiens](daily.csv), [empreintes](manifest.json).
