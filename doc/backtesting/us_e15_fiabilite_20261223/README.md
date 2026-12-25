# E15 — À quel moment les signaux LONG ont-ils perdu en fiabilité ?

**23 décembre 2026 · Résultat négatif pour E15.** Le portefeuille B29 simulé commence à décrocher fin novembre 2024. Les signaux de décembre perdent déjà de l’argent. Le classement LONG s’inverse surtout en janvier et février. La mémoire par titre aide ponctuellement en décembre, puis laisse passer tous les achats du premier trimestre 2025 à taille normale. E15 reste désactivé.

[Protocole avant entraînement](protocole.md) · [Détail mensuel](diagnostic/months.csv) · [Chronologie jour par jour](diagnostic/daily.csv) · [214 simulations](portfolios.csv)

![Parcours comparés de B29, E15 et du SPY et taux mensuel de signaux gagnants](diagnostic/periode.png)

## Quand la baisse a-t-elle commencé ?

Le compte de simulation B29 avait atteint 12 258,35 USD le 23 août 2024. Après un premier repli et un rebond de 7,79 % en novembre, il clôture le 27 novembre à 12 252,83 USD, à 5,52 USD du record. C’est le départ de la baisse qui nous intéresse. Le point bas du 8 avril 2025 à 9 732,68 USD représente une perte de **20,57 % depuis novembre**, ou 20,60 % depuis août. Les deux sommets sont retrouvés le 13 mai.

Le SPY, utilisé comme repère du marché américain, monte encore jusqu’au 19 février 2025. À cette date, B29 a déjà perdu 8,17 % depuis le 27 novembre. Du 27 novembre au 8 avril, le cours du SPY perd 17,09 % hors dividendes. Depuis son propre sommet de février, il perd 19,00 %. Le décalage entre les deux parcours invite à examiner la sélection des titres. Il ne démontre aucune cause à lui seul. [Sommets, creux et dates de récupération](diagnostic/decline.csv).

| Mois | B29 sur le mois | SPY sur le mois | Signaux gagnants | Rendement moyen du panier | Écart face à Oracle | 10 mieux notés moins 10 derniers |
|---|---:|---:|---:|---:|---:|---:|
| Nov. 2024 | +7,79 % | +5,96 % | 79/200 · 39,5 % | +0,50 % | −0,57 pt | +1,10 pt |
| Déc. 2024 | −6,52 % | −2,73 % | 64/210 · 30,5 % | −0,86 % | +0,62 pt | +1,05 pt |
| Janv. 2025 | +0,24 % | +2,69 % | 53/198 · 26,8 % | −1,90 % | −1,73 pt | −1,11 pt |
| Févr. 2025 | −5,99 % | −1,27 % | 22/188 · 11,7 % | −3,73 % | −0,59 pt | −0,21 pt |
| Mars 2025 | −4,20 % | −5,86 % | 47/210 · 22,4 % | −1,75 % | +0,94 pt | +1,41 pt |
| Avril 2025 | +8,58 % | −0,87 % | 46,1 % | +4,26 % | +1,07 pt | +3,06 pt |

Les deux premières colonnes mesurent l’évolution de clôture à clôture. Les autres regroupent les signaux par date de décision. Un même titre peut être retenu plusieurs jours. Chaque décision est évaluée à partir de l’ouverture suivante avec stop à 5 %, sortie au plus tard à l’ouverture de J + 11 et 0,08 % de frais par côté. Le panier est la moyenne des rendements des sélections du jour, puis des jours du mois. Oracle représente le groupe initial de 179 candidats avec les résultats disponibles selon les contrôles d’E10. Le dernier écart compare les deux extrêmes du classement LONG avant filtrage. Les ordres du portefeuille dépendent aussi des positions existantes et des cinq places disponibles. Cela explique que le portefeuille puisse rester presque stable en janvier malgré de mauvais signaux.

**Décembre marque une baisse générale dans les titres proposés.** Le panier perd 0,86 % en moyenne, mais les candidats Oracle perdent 1,48 %. Le classement LONG garde un avantage mensuel. **En janvier et février, les dix scores les plus élevés font moins bien que les dix plus faibles.** Cet écart redevient positif en mars malgré un panier encore perdant. Il avait aussi été négatif en septembre 2024, un mois où 55 % des signaux étaient gagnants. Un mauvais classement et une perte du portefeuille sont donc deux problèmes distincts.

## Que pouvait-on savoir au moment de décider ?

- Du 2 au 17 décembre, les douze paniers journaliers consécutifs terminent tous en perte, avec une moyenne de −3,81 % et seulement 15 signaux gagnants sur 120. Le dernier de ces douze résultats n’est entièrement disponible que le 3 janvier.
- Avec le recul, le rendement moyen des 20 derniers paniers devient négatif le 3 décembre. La méthode E10 attend onze séances pour compter chaque résultat définitif, même lorsqu’un stop intervient plus tôt. Le passage sous zéro est donc observable le **18 décembre**. B29 a déjà reculé de 7,87 %. Cette moyenne redevient légèrement positive le 30 janvier et repasse sous zéro le 6 février.
- L’écart glissant connu entre les dix meilleurs et les dix derniers devient brièvement négatif le 20 décembre, repasse positif le 7 janvier, puis reste négatif du 5 février au 21 mars inclus. Les moyennes mensuelles masquent ces transitions.
- La calibration LONG des sélections passe d’une dernière date connue du 29 décembre 2023 à celle du 31 décembre 2024 le 2 janvier 2025. Certaines empreintes de fichier changent dès le 31 décembre sans changement de fin de calibration. Une empreinte différente ne suffit pas à démontrer une modification du comportement du modèle. La baisse avait déjà commencé avant cette transition.
- [Cinq titres sont communs](diagnostic/turnover.csv) aux 25 titres de décembre et aux 31 de janvier. Le 2 janvier, aucun des dix modèles sélectionnés ne dispose d’un résultat échu dans sa version courante sur 60 séances. Huit titres disposent d’un historique antérieur. Les premiers résultats des nouvelles sélections du 2 janvier deviennent disponibles le 21 janvier.

## Un score LONG proche de 75 % est-il fiable ?

Sur 437 sélections évaluables dont le score se situe entre 72,5 et 77,5 %, **166 sont gagnantes, soit 38,0 %**. Ces observations couvrent 63 titres et 344 séances. Sur les seuls 31 achats simulés dans cette tranche, 14 sont gagnants. Aucun de ces 31 achats ne provient du premier trimestre 2025. La fréquence observée sur cette tranche ne donne donc pas la probabilité d’un achat particulier en pleine crise. Le gain moyen des 437 signaux reste positif à +0,45 %, car la taille des gains et pertes compte aussi. [Table de calibration](diagnostic/calibration.csv).

E15 conserve les 195 variables de trajectoire E14. Il ajoute les effectifs et résultats de calibration, la proximité des 29 caractéristiques avec les bornes d’entraînement du titre, puis le suivi des erreurs et des gains à 20 et 60 séances, par version et par titre. Les sélections évaluables reposent en moyenne sur 1 212 lignes d’ajustement par modèle et 240 de calibration, avec des horizons qui se chevauchent. Ce sont des lignes journalières, souvent dépendantes entre elles. E15 estime la proximité avec des caractéristiques reconstruites dans E9 et les centiles enregistrés dans les modèles. Cette distance ne couvre pas toutes les combinaisons possibles d’indicateurs.

Sur 858 achats B29, 848 ont un historique valide et une cible échue. La fréquence réelle de gain à l’horizon de test atteint 40,68 %. Le score B29 moyen vaut 59,74 %, le témoin appris sur les variables E14 33,84 % et E15 32,57 %. L’erreur quadratique moyenne de probabilité, appelée score de Brier, vaut respectivement 0,2843, 0,2542 et 0,2570. Une valeur plus basse est préférable. Le test par date donne une amélioration insuffisamment établie face à B29 après correction de Holm (p = 0,084) et aucun avantage face au témoin E14 (p = 0,893). [Mesures](metrics.csv) · [Tests par date](predictive_bootstrap.csv).

## Pourquoi E15 échoue pendant la baisse

La taille de l’achat dépend du rendement net prévu. Le modèle estime séparément la fréquence des gains et le risque de stop. Une baisse de la probabilité de réussite n’entraîne donc pas automatiquement une réduction.

- En décembre, E15 réduit 34 des 210 signaux, dont 5 sur les 15 achats de référence. Quatre de ces cinq achats perdent de l’argent. La perte mensuelle passe de 6,52 % à 6,18 %.
- De janvier à mars, les 596 sélections affichent un score B29 moyen de 64,25 %. E15 estime 34,68 % de chances de gain. Seules 20,47 % gagnent. E15 prévoit encore un rendement moyen de +0,47 % par signal pour un résultat de −2,42 %.
- La première réduction en 2025 exige une prévision de rendement de −0,996 % ou moins, seuil fixé sur les données antérieures. La pire prévision parmi les 54 achats est de −0,590 %. **Aucun achat du trimestre n’est réduit.** Les quatre indicateurs de marché pris séparément restent dans les bornes historiques mesurées pour ces sélections. Les erreurs des titres se dégradent, mais le modèle ne les traduit pas en une prévision assez négative.
- Du 27 novembre au 8 avril, E15 perd 20,67 % contre 20,57 % pour B29 et retrouve son niveau de novembre le 13 juin, un mois après B29.

## Résultat du portefeuille

Simulation de 4 000 USD au départ en 2021, pilote B29 P2 brut + P4 avec protection mixte, quantités entières et cinq places. Les variantes commencent à intervenir le 4 janvier 2022 et se terminent le 1er octobre 2026. Le recul maximal intrajournalier sur cette fenêtre diffère du recul entre deux clôtures de l’épisode étudié.

| Variante | Solde final à 0,08 % par côté | Recul maximal | Solde final à 0,18 % par côté | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 15 160,96 USD | −22,61 % | 10 803,00 USD | −25,54 % |
| E14 | 15 158,69 USD | −22,03 % | 10 781,55 USD | −24,88 % |
| E14 + métadonnées | 14 299,22 USD | −22,18 % | 10 663,00 USD | −24,18 % |
| + proximité | 13 652,60 USD | −22,61 % | 10 144,48 USD | −24,50 % |
| + mémoire de la version | 13 895,55 USD | −22,60 % | 10 399,98 USD | −24,63 % |
| **+ mémoire du titre, E15** | **13 901,85 USD** | **−22,64 %** | **9 981,58 USD** | **−25,08 %** |
| Réduction constante | 14 335,31 USD | −22,02 % | 10 521,31 USD | −24,37 % |

À 0,08 %, E15 finit 1 259,11 USD derrière B29. Ajouter la mémoire du titre à celle de la version apporte seulement 6,30 USD au tarif bas et coûte 418,40 USD au tarif haut. Sur 100 décalages du calendrier des réductions, 69 puis 78 font au moins aussi bien selon le tarif. L’amélioration du rendement journalier ne passe aucun test prévu. [Décalages](shifts.csv) · [Tests du portefeuille](bootstrap.csv) · [Années](returns_Y.csv) · [Seuils](fits.csv).

## Vérification et limites

L’épisode était connu avant l’étude. Il sert à comprendre les échecs et ne constitue pas un test prospectif indépendant. Les années 2022 à 2026 sont rejouées avec apprentissage annuel limité aux résultats échus avant chaque 1er janvier. Les historiques d’erreurs incluent uniquement les observations échues à la clôture du jour. Les 2 984 versions archivées utilisées sont contrôlées par empreinte. Les 65 modèles entraînés sont rechargés et leurs prévisions vérifiées. Les courbes de référence B29 et E14 sont reproduites aux deux tarifs. [Manifeste](manifest.json) · [Contrôles du diagnostic](diagnostic/checks.json).

Depuis la racine du projet, avec les archives locales E1 à E14 disponibles, les commandes suivantes reproduisent les simulations puis le diagnostic.

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e15_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e15_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e15_fiabilite.py
~~~

Les sorties détaillées sont conservées dans `artifacts/research/us_e15_fiabilite/20261223-v1`. Aucune activation dans le pipeline américain, aucune collecte externe et aucun ordre envoyé.
