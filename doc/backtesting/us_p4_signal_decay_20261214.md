# P4 — Dégradation des signaux sur P1-A et P2 brut

Étude du 14 décembre 2026. **Conserver les témoins en exploitation.** La réduction par titre sur P1-A mérite un suivi prospectif isolé. L’alerte collective principale échoue sur les deux profils. Le même filtre par titre coûte trop cher sur P2 brut.

![Capital et drawdown par profil](../../artifacts/research/us_p4_signal_decay/20261214-v1/comparaison.png)

## Comparaison à 4 000 $

Du 4 janvier 2021 au 1ᵉʳ octobre 2026, 1 443 séances en continu, frais de 0,08 % à chaque achat ou vente. Le rendement inclut les positions ouvertes valorisées. Le DD maximal utilise les observations intraday disponibles. Le taux gagnant porte sur les ventes clôturées après frais. Les montants indiqués sont en dollars américains.

| Profil et réduction | Capital final | Rendement | DD max | Taux gagnant | Ventes | Exposition moyenne |
|---|---:|---:|---:|---:|---:|---:|
| P1-A témoin | 13 259,82 | +231,50 % | −27,33 % | 36,98 % | 1 060 | 73,23 % |
| P1-A alerte collective | 11 401,29 | +185,03 % | −27,70 % | 37,04 % | 1 053 | 66,90 % |
| P1-A stops précoces | 11 338,91 | +183,47 % | −27,70 % | 37,04 % | 1 053 | 64,67 % |
| P1-A rendement récent négatif | 10 396,47 | +159,91 % | −21,84 % | 37,07 % | 1 052 | 54,12 % |
| P1-A classement inversé | 10 237,06 | +155,93 % | −26,40 % | 37,12 % | 1 048 | 55,75 % |
| **P1-A baisse sur le titre** | **13 297,56** | **+232,44 %** | **−24,26 %** | **36,96 %** | **1 058** | **68,70 %** |
| P1-A taille constante à 90 % du témoin | 11 463,85 | +186,60 % | −24,71 % | 36,98 % | 1 060 | 65,70 % |
| P2 brut témoin | 17 392,69 | +334,82 % | −25,33 % | 38,78 % | 1 034 | 75,96 % |
| P2 brut alerte collective | 15 048,79 | +276,22 % | −25,94 % | 38,80 % | 1 031 | 69,30 % |
| P2 brut stops précoces | 15 616,91 | +290,42 % | −25,94 % | 38,80 % | 1 031 | 66,82 % |
| P2 brut rendement récent négatif | 11 489,79 | +187,24 % | −20,19 % | 38,81 % | 1 028 | 55,75 % |
| P2 brut classement inversé | 12 318,70 | +207,97 % | −25,50 % | 38,87 % | 1 029 | 62,30 % |
| P2 brut baisse sur le titre | 15 541,82 | +288,55 % | −23,88 % | 38,86 % | 1 032 | 70,61 % |
| P2 brut taille constante à 90 % du témoin | 15 289,41 | +282,24 % | −22,76 % | 38,78 % | 1 034 | 68,05 % |

## Protocole retenu

Aucun seuil P4 antérieur n’a été retrouvé. Le [plan](../../artifacts/research/us_p4_signal_decay/20261214-v1/plan.json) fixe les choix de cette expérience. Les [règles de P1-A](P1-A_P1-B.md) et [celles de P2 brut](us_p2_joint_20261214.md) restent identiques. Oracle parcours H10 retient le TOP10 % des 1 790 titres. B trie les LONG par titre sur 29 variables, TOP10, score strictement supérieur à 0,50 et AUC de calibration au moins égale à 0,50. L’espérance et T3, puis les ajustements propres à chaque profil, déterminent les cibles du pilote de 100 000 $ et les poids que suit le compte en actions entières. Cinq positions maximum, entrée à l’ouverture suivante, SL 5 %, sans TP ni trailing, sortie à l’ouverture de la 11ᵉ séance.

P4 conserve les propositions du pilote et multiplie seulement le poids d’un nouvel achat du compte par 0,5 quand la condition est vraie. L’application recalcule chaque jour la règle avant l’ouverture. Aucun remplacement, aucune liquidation forcée ni augmentation d’une position déjà ouverte. Les frais, le seuil minimal de 50 $ et l’arrondi en actions entières peuvent faire disparaître un achat. Aucun nouvel entraînement.

Sur les 10 492 candidatures B, on simule individuellement le même achat y compris pour les titres sans place en portefeuille. Chaque date reçoit le même poids dans les fenêtres de surveillance. Les fenêtres sont en séances de marché, avec au moins la moitié des jours renseignés, après écoulement de la fenêtre complète. Les frais du signal restent à 0,08 % par côté pour comparer exactement les mêmes décisions quand les frais du compte augmentent.

- **Stops précoces**. Pour un achat à la séance t, seuls les groupes entrés au plus tard à t−2 ont achevé deux séances. Alerte si le taux moyen de SL dans ces deux séances, mesuré sur les 20 derniers groupes journaliers, excède d’au moins 5 points la moyenne des 126 séances précédentes, sans recouvrement.
- **Rendement récent négatif**. Moyenne nette négative des 20 dernières séances d’entrée dont l’ouverture H11 est connue à la clôture précédente, donc entrées au plus tard à t−11. Même délai pour les positions stoppées tôt.
- **Alerte collective principale**. Les deux conditions précédentes sont vraies simultanément. Critère recherché à 4 000 $ puis sur au moins quatre capitaux sur cinq avec les deux niveaux de frais initiaux, DD moins profond et au moins 90 % du gain du témoin.
- **Classement inversé**. Sur les 60 dernières séances d’entrée arrivées à maturité, le rendement moyen des titres au-dessus du score médian est inférieur à celui des titres en dessous. On ignore les ex æquo à la médiane. Score B pour P1-A et score brut combiné pour P2.
- **Baisse sur le titre**, variante secondaire. On compare le signal courant avec la dernière apparition du même titre dans la sélection B au cours des cinq séances précédentes. Si le score LONG a baissé et si le rang Oracle s’est dégradé, par exemple de 30 à 70, on réduit uniquement cet achat. Une valeur manquante ne déclenche rien. Les 44 lignes sans scores comparables aux frontières annuelles sont conservées avec un effet neutre. Le contrôle complémentaire des empreintes Oracle et LONG donne les mêmes 142 et 135 propositions concernées.
- **Réduction fixe**. Contrôle simple à 90 % de chaque poids de départ sans alerte.

## Pourquoi les résultats divergent

L’alerte collective a été active 257 séances, dont 44 des 90 séances du 26 novembre 2024 au 8 avril 2025 inclus. Durant cet intervalle, la variation entre clôtures de P1-A passe de −24,39 % à −18,16 % et celle de P2 de −21,21 % à −13,89 %. Le DD maximal du témoin sur l’historique complet est survenu entre février et décembre 2021. L’alerte n’a disposé de son historique complet qu’au 4 août 2021.

Sur les 10 392 signaux arrivés à H11, les 2 052 sous alerte collective ont plus souvent subi un SL précoce (27,63 % contre 23,05 %). Ils ont aussi plus souvent dépassé 20 % de gain net (5,60 % contre 4,22 %). Leur rendement moyen théorique est de +0,89 % contre +0,27 % hors alerte. Ces signaux se chevauchent et ne représentent pas des achats indépendants.

Parmi les propositions répétées et comparables du pilote P1-A, les 142 propositions affaiblies ont rapporté en moyenne +0,04 % par signal contre +0,69 % pour les 568 autres à maturité. Sur P2, les 135 affaiblies ont rapporté +1,14 % contre +0,61 % pour les 551 autres. Les gains potentiels sacrifiés par le filtre diffèrent donc entre profils.

| Année | P1-A | P1-A par titre | P2 brut | P2 par titre |
|---|---:|---:|---:|---:|
| 2021 | −10,52 % | −6,39 % | −7,60 % | −4,45 % |
| 2022 | +43,85 % | +38,66 % | +40,78 % | +32,12 % |
| 2023 | +40,43 % | +39,47 % | +61,89 % | +60,67 % |
| 2024 | +15,58 % | +11,41 % | +59,56 % | +44,01 % |
| 2025 | +25,86 % | +28,15 % | +29,21 % | +31,60 % |
| 2026 au 1ᵉʳ octobre | +26,07 % | +28,61 % | +0,15 % | +1,08 % |

## Vérifications complémentaires

Ces contrôles portent sur la variante par titre repérée après examen des résultats. Les 49 capitaux vont de 1 800 à 11 000 $, avec de petits écarts autour de 2 000, 4 000, 6 000, 8 000 et 10 000 $. Chaque capital est rejoué à 8, 9 et 18 points de base par côté. Le DD s’améliore en conservant au moins 90 % du gain dans 147 cas sur 147 pour P1-A et 4 sur 147 pour P2. Le rendement et le DD s’améliorent tous deux dans 122 cas pour P1-A et aucun pour P2. Les simulations partagent le même historique.

À 4 000 $, 300 tirages par profil réduisent le même nombre de propositions chaque année parmi les titres réapparus dans les cinq séances, sans regarder les scores en baisse. Pour P1-A, 78 tirages égalent ou dépassent son rendement et 18 son résultat de DD. Neuf font au moins aussi bien sur les deux critères. Pour P2, les comptes sont 223, 49 et 46. Ces comparaisons rétrospectives utilisent les effectifs annuels observés et ne constituent pas une validation hors échantillon.

Les cours intraday sont partiels, avec recours aux prix journaliers. En valorisant simultanément les positions aux plus bas journaliers à titre de stress, à 4 000 $ et 8 points de base, le DD de P1-A passe de −27,77 % à −25,02 %. Le test ne garantit donc pas un plafond à 25 %. Les données rétrospectives, les arrondis, l’absence de glissement supplémentaire et les essais multiples limitent les conclusions.

## Suivi virtuel et backtest dans Alpha Trade

Le réglage `us_pipeline.virtual_portfolios.p4_enabled` de [config.yaml](../../config.yaml) est activé. À l’étape 10, avant GPT, P4 partage le classement et les propositions du pilote T3 utilisé par P1-A. Le compte virtuel dispose de ses propres liquidités, positions, transactions et limites par titre. Il peut fonctionner sans activer le compte miroir P1-A. Le capital initial commun aux simulations est fixé à 100 000 $ dans la configuration du 14 décembre 2026. Aucun ordre P4 n’est transmis à Alpaca.

Dans **Comptes Alpaca → Portefeuilles virtuels**, consulter **P1-A + dégradation individuelle (P4)**. La première clôture initialise le compte et mémorise le TOP10 B. Les clôtures suivantes simulent les opérations et alimentent les courbes. Le détail des propositions indique le signal précédent, les scores LONG et rangs Oracle des deux séances, la réduction éventuelle et le poids visé. Les journaux sont conservés dans `artifacts/q051_paper/p4-virtual-v1`, avec un suffixe en centimes si le capital initial diffère de 100 000 $. Désactiver la simulation conserve son historique.

Dans **Backtest → Profil de paramètres du backtest**, sélectionner **P1-A + dégradation individuelle (P4)**. Sur le profil **P1-A — Recul intraday**, la même option se coche sous la gestion de la taille des positions. Elle nécessite le reclassement par espérance, T3 et le pilote. Le bouton **Réappliquer le profil choisi** rétablit la valeur du profil. Dans **Voir les courbes et leur comparaison**, cliquer sur **Comparer P1-A, P4 et SPY** pour isoler les trois capitaux, leurs drawdowns aux clôtures et le tableau de l’étude à 4 000 $. Les cases affichent le drawdown maximal intraday quand il est disponible.

## Utilisation dans us_pipeline en PAPER

Dans [config.yaml](../../config.yaml), `us_pipeline.p4.enabled` vaut `false` par défaut. Pour basculer depuis P1-A, passer `us_pipeline.p1_a.enabled` à `false` et `us_pipeline.p4.enabled` à `true` avant la première étape 10 d’une nouvelle séance. Un seul profil PAPER peut être actif. Le modèle initial de P4 est celui de P1-A, `model-factory-20261213163023-2320eb`, avec Oracle H10, B et reclassement par espérance. La simulation `virtual_portfolios.p4_enabled` reste indépendante.

L’étape 10 conserve le pilote T3 commun et ses positions. Le journal PAPER `artifacts/q051_paper/pilot-v1` mémorise les apparitions du TOP10 B sous P4 avant les exclusions du pilote et le filtre GPT facultatif. À la première séance P4, sans historique PAPER comparable, les poids P1-A sont conservés. Une dégradation sur les deux critères divise par deux le poids P1-A proposé au compte. Le poids du pilote T3 reste entier. Une relance le même jour exige la même décision figée.

Les étapes 11 et 12 utilisent le poids validé pour chaque compte avec son propre capital, les actions entières, les limites de risque et les protections Winner. Conserver le même profil jusqu’à la fin du cycle. Les ordres et positions déjà ouverts gardent leurs paramètres. Les courbes historiques ne reproduisent pas les choix GPT, les validations humaines ou les prix d’exécution du courtier.

Le suivi démarre au premier signal de la simulation. La comparaison tient compte des séances de marché écoulées, même sans signal. Un changement de batch, de période du modèle Oracle ou de modèle LONG rend la comparaison neutre. La réduction concerne le montant avant arrondi en actions entières. Dans le backtest, `pilot-decisions.csv` indique la date précédente, le score LONG précédent, le rang Oracle précédent et `p4_factor`. Une valeur de 0,5 s’applique uniquement si le pilote propose effectivement un achat.

## Reproduction et fichiers

Depuis la racine du projet, avec les archives de recherche installées, exécuter dans cet ordre les modules suivants.

```powershell
.venv/Scripts/python.exe -B -m scripts.research.us_p4_signal_decay_20261214
.venv/Scripts/python.exe -B -m scripts.research.us_p4_signal_decay_20261214_audit
.venv/Scripts/python.exe -B -m scripts.research.us_p4_signal_decay_20261214_stress
.venv/Scripts/python.exe -B -m scripts.research.us_p4_signal_decay_20261214_chart
```

[Résultats détaillés](../../artifacts/research/us_p4_signal_decay/20261214-v1/results.csv) · [Rendements annuels](../../artifacts/research/us_p4_signal_decay/20261214-v1/annual.csv) · [Alertes par séance](../../artifacts/research/us_p4_signal_decay/20261214-v1/alerts.csv) · [Sensibilité au capital et aux frais](../../artifacts/research/us_p4_signal_decay/20261214-v1/robustness.csv) · [Tirages aléatoires](../../artifacts/research/us_p4_signal_decay/20261214-v1/placebos.csv)

