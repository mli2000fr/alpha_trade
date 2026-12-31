# E78 · Peut-on se fier au score LONG de Per Symbol ?

**Sur les 1 807 LONG évaluables d’E49, le score moyen est de 62,86 % et la fréquence de gain de 33,26 %.** La correction qui partage les résultats entre titres de score voisin réduit l’erreur, mais une simple fréquence récente donne encore de meilleurs résultats sur cet échantillon. L’alerte de classement arrive trop tard pour repérer les premières pertes de décembre 2024. Aucune règle activée.

[Protocole avant calcul](protocole.md) · [Étude précédente E77](../us_e77_retournements_20261229/README.md) · [Historique de la baisse dans E15](../us_e15_fiabilite_20261223/README.md)

## A · Le score annoncé correspond-il aux résultats ?

Pour chaque prévision LONG, on simule une entrée à l’ouverture suivante. La cible du modèle comprend un stop de 5 %, une sortie au terme de dix séances et 0,08 % de frais par côté. Le résultat compte comme positif si le gain après frais dépasse zéro. Ce résultat entre dans les calculs onze séances après le signal, même lorsque le stop a été touché plus tôt.

| Archive et population | Prévisions évaluées | Score moyen | Résultats positifs | Écart du score |
|---|---:|---:|---:|---:|
| B29 · Candidats Oracle avec score | 154 424 | 35,63 % | 34,13 % | +1,50 pt |
| B29 · LONG retenus | 9 357 | 61,22 % | 37,06 % | +24,16 pt |
| E49 · Candidats Oracle avec score | 30 680 | 37,28 % | 29,80 % | +7,48 pt |
| **E49 · LONG retenus** | **1 807** | **62,86 %** | **33,26 %** | **+29,60 pt** |
| E49 · Union C5 et B5 d’E77 | 1 929 | 61,11 % | 32,19 % | +28,91 pt |

Les LONG retenus sont les sélections habituelles avant les décisions du pilote. L’union des listes expérimentales C5 et B5 est dédoublonnée par date et titre. Les groupes se recouvrent. On ne doit pas additionner leurs effectifs.

La calibration mesure si, par exemple, cent signaux annoncés à 60 % produisent environ soixante réussites. Dans la tranche E49 de 60 à moins de 70 %, les 879 prévisions du groupe Oracle ont un score moyen de 64,58 % pour 33,79 % de résultats positifs. À l’inverse, la tranche 10 à moins de 20 % affiche 16,79 % pour 30,68 % de résultats positifs. Le modèle donne des scores beaucoup plus dispersés que les fréquences observées.

![Scores et fréquences de gain par tranche](calibration.png)

### Pourquoi un tiers de réussites peut suffire

Sur les LONG E49, les signaux gagnants rapportent en moyenne 11,85 %, les autres perdent 5,56 %. À ces montants moyens, l’équilibre se situe vers 31,95 % de réussites. Avec 33,26 % de gains, la moyenne nette est de +0,23 % par signal. Le calcul est descriptif et dépend de la taille des gagnants.

Les dix meilleurs signaux représentent 93,72 % de la somme algébrique des rendements nets. Six concernent STX, dont trois signaux très rapprochés en janvier. Si on retire ces dix résultats après coup, la moyenne tombe à +0,014 %. Sur B29, les dix meilleurs représentent 9,95 % de la somme sur une archive plus longue. **Ces pourcentages concernent des signaux à poids égaux qui peuvent se chevaucher.** Une position déjà détenue peut empêcher un nouvel achat. On ne peut pas attribuer ces chiffres aux gains d’un portefeuille.

## B · Les premiers du classement rapportent-ils davantage ?

Pour chaque date, on compare les dix scores les plus élevés aux dix derniers, puis aux rangs 11 à 20, avant filtrage. On exige des paniers complets. Les valeurs sont des écarts moyens de rendement net par date, en points de pourcentage. Les intervalles à 95 % utilisent 2 000 rééchantillonnages de blocs de 40 séances.

| Archive | Premiers moins derniers | Intervalle à 95 % | Premiers moins rangs 11 à 20 | Intervalle à 95 % |
|---|---:|---:|---:|---:|
| B29 | −0,08 pt | −0,52 à +0,38 | +0,46 pt | +0,15 à +0,77 |
| E49 | −0,40 pt | −1,06 à +0,36 | −0,15 pt | −1,14 à +0,91 |

La corrélation moyenne entre le rang du score et celui du rendement est proche de zéro, +0,0020 pour B29 et −0,0023 pour E49. Les dix premiers E49 réussissent environ trois points de fréquence de plus que les dix derniers, mais cela ne leur assure pas un meilleur rendement. B29 présente un avantage local face aux rangs 11 à 20. Sur les 181 dates E49 avec les deux paniers extrêmes complets, l’incertitude reste élevée. Rien ici ne justifie d’inverser systématiquement le classement.

## C · Que montrent les trajectoires fin 2024 et début 2025 ?

Le [portefeuille B29 étudié dans E15](../us_e15_fiabilite_20261223/diagnostic/decline.csv) atteint un sommet local le 27 novembre 2024. Le tableau regroupe les résultats finaux par mois du signal. Le rendement du panier est la moyenne des résultats des LONG par jour, puis par mois. La dernière colonne indique ce que le système pouvait effectivement voir pendant le mois.

| Mois du signal | Taux de réussite moyen | Rendement moyen du panier | Dix premiers moins dix derniers | Jours d’alerte |
|---|---:|---:|---:|---:|
| Novembre 2024 | 39,50 % | +0,50 % | +1,10 pt | 3, avant le sommet |
| Décembre 2024 | 30,48 % | −0,86 % | +1,05 pt | 0 |
| Janvier 2025 | 26,83 % | −1,90 % | −1,11 pt | 1 |
| Février 2025 | 11,58 % | −3,73 % | −0,21 pt | 14 |
| Mars 2025 | 22,38 % | −1,76 % | +1,41 pt | 15 |
| Avril 2025 | 45,61 % | +4,26 % | +3,07 pt | 0 |

**Les pertes et l’inversion du classement se produisent à des moments différents.** En décembre, les premiers perdent déjà de l’argent, tandis que les derniers en perdent davantage. En mars, le classement relatif se redresse alors que le panier reste déficitaire.

À partir du sommet du 27 novembre, la première moyenne négative des résultats du panier déjà connus apparaît le 29 novembre sur cinq séances, le 16 décembre sur dix, le 18 décembre sur vingt, le 7 janvier sur quarante et le 6 février sur soixante. Ces premières traversées de zéro peuvent être passagères. Elles ne constituent pas une règle d’achat ou de vente. Au 31 décembre, la moyenne à vingt séances atteint −1,92 % sur les résultats disponibles, dont le dernier signal date du 13 décembre.

![Trajectoires calculées uniquement sur les résultats arrivés à échéance](e78.png)

## D · L’alerte est-elle assez précoce ?

L’alerte exige au moins trois moyennes de classement négatives sur cinq pendant trois clôtures consécutives. Après le sommet du 27 novembre, elle se déclenche le **31 janvier 2025**, 42 séances plus tard. Le dernier signal échu date alors du 15 janvier. Elle s’éteint le 7 février, revient le 14 février et s’éteint le 24 mars.

| Archive | Débuts évaluables | Inversion sur les dix sélections suivantes | Fréquence habituelle sur les dates évaluables | Écart futur, jours en alerte moins hors alerte |
|---|---:|---:|---:|---:|
| B29 | 28 | 13 sur 28, soit 46,43 % | 53,04 % | +0,30 pt, intervalle −0,49 à +1,07 |
| E49 | 3 | 2 sur 3, soit 66,67 % | 67,90 % | −1,06 pt, intervalle −2,66 à +1,86 |

Aucune archive ne remplit les critères annoncés. E49 offre seulement 81 jours évaluables pour ce test après démarrage des cinq fenêtres et contrôle des dix paniers futurs complets. Les fenêtres se chevauchent. L’alerte renseigne sur les difficultés déjà observées. Elle ne démontre pas qu’elles vont continuer.

## E · Faut-il partager l’information entre titres ?

Les corrections utilisent les 60 dernières séances de résultats échus. Pour la méthode individuelle, seules les observations du même titre avec la même version sont admissibles. Les groupes externes excluent le titre à évaluer, toutes versions confondues. Le groupe de volatilité associe une même tranche de score à un même tiers de volatilité sur vingt séances. Une correction par tranche seule s’applique si la volatilité manque.

Le score de Brier est la moyenne du carré de l’écart entre probabilité et résultat binaire. **Plus il est bas, mieux c’est.** Chaque date a ici le même poids, même si le nombre de candidats change. La population des LONG reste fixée avant correction.

| Estimation sur les LONG retenus | B29 | E49 |
|---|---:|---:|
| Score brut | 0,2919 | 0,3118 |
| Correction individuelle | 0,2695 | 0,2601 |
| Correction par tranche, autres titres | **0,2427** | **0,2397** |
| Même tranche et volatilité comparable | 0,2497 | 0,2480 |
| Individuelle combinée au groupe comparable | 0,2543 | 0,2441 |
| Contrôle ajouté après calcul, taux récent des autres LONG | 0,2369 | 0,2289 |
| Contrôle ajouté après calcul, taux récent des autres candidats Oracle | 0,2369 | 0,2250 |

La correction par tranche est la meilleure parmi celles prévues au protocole. Face à la correction individuelle, elle réduit l’erreur de 0,0268 sur B29 et de 0,0204 sur E49. Les intervalles à 95 % des gains sont respectivement de +0,0163 à +0,0380 et de +0,0090 à +0,0297. Elle améliore 111 des 150 couples titre-version évaluables sur B29 et 21 des 27 sur E49 avec au moins vingt prévisions LONG résolues. Le nombre médian d’observations individuelles disponibles est de 27 sur B29 et 35 sur E49. Environ 13 % des LONG évalués n’en ont encore aucune.

### Deux contrôles complémentaires après lecture des résultats

Les deux dernières lignes estiment une fréquence commune sur les 60 dernières séances de résultats disponibles, avec vingt observations initiales à 50 % et exclusion du titre courant. Elles ignorent la valeur du score une fois défini le groupe. Sur E49, la fréquence des autres candidats Oracle atteint la plus petite erreur observée. La différence avec la fréquence des autres LONG reste incertaine. Ces contrôles exploratoires ne démontrent ni un meilleur classement ni un meilleur rendement. Un taux commun peut bien décrire le marché tout en aidant très peu à choisir entre deux actions.

**Conserver le seuil de 50 % après recalibration modifierait fortement la sélection.** Parmi les 1 807 LONG E49 évaluables, 378 dépasseraient encore 50 % après correction par tranche. Sur 87 des 188 dates, aucun de ces candidats ne franchirait le seuil. Le taux commun des autres LONG n’en laisserait que 115. Cette vérification porte sur les titres initialement retenus, sans les remplacer. Elle ne prédit pas le nombre d’ordres.

## Décision et suite proposée

Conserver le modèle et les règles actuelles pendant l’audit. Pour E79, comparer à sélection et budget identiques le classement actuel, une estimation commune de la fréquence de gain et une estimation du gain net attendu qui distingue la fréquence de réussite, la taille des gains et celle des pertes. Rejouer les portefeuilles avec positions déjà détenues, frais, limites de places et redémarrages. Vérifier particulièrement la conservation des grands gagnants et réserver des séances nouvelles pour la confirmation.

## Périmètre et contrôles

- B29 utilise l’année 2021 pour amorcer l’historique puis les signaux de janvier 2022 à septembre 2026. Le dernier signal résolu date du 16 septembre 2026. E49 couvre les signaux de janvier au 16 octobre 2026, avec résultats résolus jusqu’au signal du 1er octobre. Les périodes se recouvrent et les modèles sont différents. E49 n’est pas utilisé pour expliquer 2025.
- Les écarts bruts B29 ont été rapprochés d’E36. Onze lignes NVDA de mai et juin 2024 traversent une division signalée par le fichier de quarantaine local, dont six LONG. Elles restent dans les rangs initiaux mais leur résultat est écarté. La moyenne par LONG B29 passe de +0,604 % à +0,643 %. Aucun effet sur les mois étudiés de novembre 2024 à avril 2025. Les 1 929 résultats distincts d’E77 sont retrouvés.
- Les prévisions sans résultat final sont exclues des mesures de réussite. Les calculs de disponibilité et d’exclusion du titre ont été revérifiés par lecture directe de 120 historiques par archive. Deux reconstructions des données ont donné des fichiers identiques. Les intervalles décrivent ces archives déjà explorées. Les mesures de fiabilité et de rendement par signal ne constituent pas une simulation de portefeuille.

```text
python -m scripts.research.us_e78_panel
python -m scripts.research.us_e78_review
python -m pytest tests/test_us_e78_fiabilite.py
```

[Calibration](calibration.csv) · [Tranches](ranges.csv) · [Classement](ranking.csv) · [Résultats mensuels](months.csv) · [Trajectoires quotidiennes](daily.csv) · [Débuts d’alerte](alerts.csv) · [Détection](detection.csv)

[Méthodes par année](methods.csv) · [Titres et versions](versions.csv) · [Contrôles supplémentaires](extra.csv) · [Gains et pertes](payoff.csv) · [Dix meilleurs signaux](best_ten.csv) · [Exclusions](excluded.csv) · [Empreintes](manifest.json)

Dans les CSV, pool désigne les candidats Oracle avec score, selected les LONG habituels, slates les listes E77 dédoublonnées. Les valeurs de rendement sont des fractions. Les champs future sont réservés au diagnostic après coup. Les données de calibration par prévision et les comparaisons par date ont des pondérations différentes.
