# E13 — Les trajectoires individuelles aident-elles à décider d’un achat LONG ?

**23 décembre 2026 · Conserver B29.** Les observations sur plusieurs séances améliorent la prévision des stops précoces par rapport au jour seul. Conserver l’ordre détaillé des journées n’apporte pas de gain démontré sur le rendement face à leurs résumés. La meilleure variante observée est le résumé à dix séances, mais son avantage financier reste incertain.

[Audit E1 à E12](audit_e1_e12.md) · [Protocole avant calcul](protocole.md) · [Tableau des 226 simulations](portfolios.csv)

## 1. Ce qui a changé

Le modèle B29 utilise déjà plusieurs durées. E13 teste la valeur **supplémentaire** des trajectoires individuelles pour dimensionner un achat proposé par le pilote. Même dans le témoin « jour seul », B29 et le pilote conservent leurs informations historiques.

Pour chaque action et chaque séance, le nouveau modèle observe l’écart à l’ouverture, la variation entre ouverture et clôture, le creux depuis l’ouverture, le changement de volume, le rendement du SPY, l’amplitude absolue de la variation du titre et le produit des rendements titre-marché. À la clôture du signal, trois niveaux d’information sont comparés.

1. **Jour seul** utilise les sept observations les plus récentes. Le calcul des variations exige la clôture et le volume précédents.
2. **Résumé** ajoute la moyenne, la dispersion, le minimum et le maximum de chaque mesure sur la période. Permuter les séances précédentes laisse ces statistiques inchangées.
3. **Trajectoire ordonnée** ajoute au résumé chaque journée à sa place. Un creux récent peut ainsi avoir un poids différent d’un creux ancien.

Les quatre horizons de 5, 10, 20 et 60 séances ont été fixés avant les calculs. E13 principal fait la moyenne des quatre prévisions ordonnées. Le témoin des résumés fait de même. Le modèle est une régression linéaire régularisée commune aux titres. Il peut donner des poids différents aux journées et inclut une interaction avec le marché. Il ne représente pas toutes les formes possibles d’accélération ou de retournement.

La taille dépend du rendement net prévu. Le dixième le plus faible des scores historiques donne une cible de 50 %, les scores suivants jusqu’au premier quart donnent 70 %, les autres 100 %. Les seuils sont appris sur les anciennes sélections B29 déjà échues. Ils sont figés pour l’année. Les cinq probabilités de risque ou de gain sont évaluées séparément. Il n’y a pas de vente anticipée ajoutée.

## 2. Ce que l’on prévoit mieux

Sur les 858 achats de référence à 8 points de base, 856 ont un historique complet et 848 ont aussi une issue quotidienne comparable. Ces 848 achats sont les mêmes pour toutes les durées. Sur les 9 472 signaux B29 de 2022 à septembre 2026, 9 324 remplissent les deux conditions. Tous les achats restent présents dans le portefeuille simulé, y compris si l’évaluation du signal est impossible.

| Capacité à classer les risques sur les achats, AUC | Jour seul | Résumés combinés | Trajectoires combinées |
|---|---:|---:|---:|
| Stop dès J+1 | 0,644 | 0,664 | 0,665 |
| Stop au plus tard à J+2 | 0,584 | 0,620 | 0,621 |
| Stop au plus tard à J+3 | 0,564 | 0,603 | 0,593 |
| Sortie à l’ouverture avec perte brute ≥ 7 % | 0,557 | 0,535 | 0,595 |
| Gain net ≥ 15 % | 0,564 | 0,584 | 0,579 |

L’AUC mesure la capacité à classer les cas, avec 0,50 comme repère aléatoire. Elle ne mesure pas directement le taux de réussite. En contrôle complémentaire, l’erreur quadratique des probabilités est plus faible pour les trajectoires que pour le jour seul à J+2 et J+3. Les valeurs p corrigées de Holm sont 0,017 et 0,030 sur douze comparaisons des six cibles face aux deux témoins. Aucun avantage sur les résumés ne franchit ce seuil. Pour les fortes hausses, E13 ne prévoit en moyenne que 6,57 % de chances alors que 11,20 % des observations dépassent 15 %. Les pertes de 7 % ou plus à l’ouverture après entrée ne représentent que 23 cas. Ces deux estimations restent fragiles.

L’erreur quadratique du rendement moyen par achat est de 0,009338 pour le jour, 0,009277 pour les résumés et 0,009284 pour E13. Le test principal, pondéré à égalité par date d’achat, ne confirme pas de gain face au jour seul ni aux résumés (p corrigées de 0,611 et 0,762, blocs de 20 séances).

[Mesures par période](metrics.csv) · [Test principal des prévisions](predictive_bootstrap.csv) · [Contrôle complémentaire des six cibles](diagnostic/targets.csv)

### Pourquoi éviter les actions les plus risquées peut coûter cher

En triant les 848 achats par risque prévu de stop à trois séances, on obtient quatre groupes de 212. Ce classement rétrospectif sert à comprendre les scores et ne modifie aucun ordre.

| Groupe de risque prévu | Stop d’ici J+3 | Gain ≥ 15 % | Gain net moyen standardisé par achat |
|---|---:|---:|---:|
| Quart le moins risqué | 22,2 % | 9,9 % | +1,35 % |
| Deuxième quart | 26,4 % | 8,5 % | +1,09 % |
| Troisième quart | 35,4 % | 10,8 % | +1,18 % |
| Quart le plus risqué | 37,7 % | 15,6 % | +1,64 % |

Les titres du dernier groupe concentrent à la fois davantage de stops et davantage de fortes hausses. Les rendements de cette comparaison utilisent le stop et l’horizon quotidiens identiques pour tous les titres. Ils ne tiennent pas compte de la taille des positions. [Détail des groupes](diagnostic/quartiles.csv)

## 3. Résultats du portefeuille

Comptes démarrés à 4 000 USD en 2021. Après démarrage commun, le capital vaut 3 859,61 USD ou 3 686,93 USD selon les frais. Les nouvelles règles sont évaluées du 4 janvier 2022 au 1er octobre 2026. Le recul maximal mesure la pire baisse depuis un sommet en séance pendant cette période. La protection mixte, les cinq places, les quantités entières et le pilote P2 brut + P4 sont conservés.

| Variante | Capital à 0,08 % par côté | Recul maximal | Capital à 0,18 % par côté | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 15 160,96 $ | −22,61 % | 10 803,00 $ | −25,54 % |
| Jour seul | 15 011,70 $ | −21,17 % | 11 268,07 $ | −22,87 % |
| Résumés combinés | 14 241,91 $ | −21,65 % | 10 471,38 $ | −23,26 % |
| **E13, trajectoires combinées** | **14 673,48 $** | **−20,84 %** | **10 974,01 $** | **−22,26 %** |
| Réduction fixe à coefficient moyen identique | 13 312,65 $ | −20,67 % | 10 177,21 $ | −22,43 % |
| Résumé 10 séances, exploratoire | 15 529,42 $ | −20,14 % | 11 545,94 $ | −22,05 % |
| Trajectoire 10 séances, exploratoire | 14 921,39 $ | −20,81 % | 11 201,49 $ | −22,47 % |

![Écarts au capital de référence selon les durées](diagnostic/horizons.png)

Les trajectoires ordonnées dépassent les résumés à 5 et 20 séances. La relation s’inverse à 10 et 60 séances. À 8 pb, E13 termine 431,57 USD devant les résumés combinés et 487,48 USD derrière B29. L’exposition moyenne passe de 70,85 % à 63,73 %. Sur 860 propositions du pilote, 101 reçoivent le coefficient 0,50 et 114 le coefficient 0,70. Le compte E13 à 8 pb ouvre 857 positions, dont 214 sous réduction. Sur les achats B29 de référence, les 215 positions marquées pour réduction restent bénéficiaires en moyenne (+0,65 % par position clôturée contre +1,41 % pour les autres).

Aux deux coûts, 11 des 100 décalages circulaires du calendrier des coefficients atteignent au moins le rendement d’E13. Le seuil fixé était de moins de cinq. Les tests de supériorité des rendements quotidiens contre B29 échouent aux deux coûts, avec p corrigées égales à 1 aux trois longueurs de blocs. Le résumé à 10 séances gagne 368,46 USD et 742,94 USD face à B29, mais le contrôle supplémentaire des 22 comparaisons ne confirme aucun avantage significatif. Le capital final composé et la moyenne arithmétique des écarts quotidiens sont deux mesures distinctes. Les frais modifient aussi les quantités entières et la trajectoire de chaque compte.

[Résultats annuels](returns_Y.csv) · [Trimestres](returns_Q.csv) · [Risque et gains par groupe](risk.csv) · [Décalages](shifts.csv) · [Tests de rendement](bootstrap.csv) · [Contrôle des 22 variantes et tarifs](diagnostic/variants.csv)

## 4. Début 2025

| Frais de 0,08 % par côté | T1 | T2 | Semestre composé |
|---|---:|---:|---:|
| B29 | −9,72 % | +24,64 % | +12,52 % |
| Jour seul | −8,67 % | +25,44 % | +14,56 % |
| Résumé à 10 séances | −9,82 % | +22,83 % | +10,77 % |
| E13 | −9,31 % | +25,07 % | +13,43 % |

En février 2025, 18 achats B29 sont rattachés aux signaux du mois. Seuls deux finissent en gain. E13 aurait réduit trois des seize perdants et laissé les treize autres à pleine cible. La meilleure variante sur le capital final protège peu cette période. L’inversion du début de 2025 reste à expliquer.

## 5. Contrôles et reproduction

L’archive E9 contient 4 483 044 lignes sur 1 790 actions. Les variables complètes sont disponibles pour 4 480 987 lignes et l’issue est également exploitable pour 4 459 594. Chaque début d’année, les modèles communs utilisent seulement les informations échues avant le 1er janvier, de 2 355 524 lignes pour 2022 à 4 135 542 pour 2026. Le stop de 5 % et le rendement à l’ouverture J+11 sont contrôlés contre les résultats E9 à 10⁻¹⁰ près. Même les stops immédiats attendent J+11 pour entrer dans l’apprentissage. La série B29 a été reproduite à chaque séance et aux deux coûts.

Les observations se recouvrent, les actions subissent des chocs communs et l’univers archivé peut être affecté par un biais de survie. Les millions de lignes ne valent donc pas autant d’expériences indépendantes. Les données de 2025 ont déjà motivé plusieurs essais. Les variantes secondaires et les diagnostics ajoutés après calcul nécessiteraient une validation sur des dates inédites. Aucun ordre réel ou PAPER, aucune activation dans le batch ou les collectes.

[Couverture](coverage.csv) · [Dates, effectifs et seuils annuels](fits.csv) · [Empreintes du calcul](manifest.json)

Depuis la racine du projet, avec les archives locales des expériences précédentes disponibles.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e13_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e13_review
.\.venv\Scripts\python.exe -m pytest -q --no-cov tests/test_us_e13_trajectoires.py
```

Le dossier `artifacts/research/us_e13_trajectoires/20261223-v1` conserve le protocole horodaté, les paramètres, les scores, les cibles du pilote, les achats de référence, les ordres simulés et les courbes. Les diagnostics complémentaires sont isolés dans le sous-dossier `diagnostic` du rapport.
