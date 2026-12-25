# E12 — Régimes de marché et fiabilité des signaux LONG

**Décision du 23 décembre 2026 · Conserver B29 sans activer E12.** Le détecteur manque février 2025 et termine derrière B29 aux deux tarifs. Il distingue des paniers plus fragiles, mais une grande partie de ces alertes survient quand le portefeuille n’achète rien. Les [critères fixés avant le calcul](protocole.md) ne sont pas remplis.

## Février 2025, le cas le plus difficile

Sur les 188 signaux de février, 22 gagnent après frais, soit **11,7 %**. Le panier moyen perd 3,73 % à son échéance et finit 0,59 point sous les candidats Oracle. Le détecteur principal reste silencieux pendant les 19 séances. Les dix meilleurs scores LONG font moins bien que les dix derniers en moyenne sur 15 des 19 fenêtres de cinq dates. Le modèle dédié à cette inversion alerte trois fois, dont deux sur ces quinze fenêtres.

![Signaux gagnants et alertes mois par mois](diagnostic/semestre.png)

En mars, seuls 22,4 % des signaux gagnent. Le panier perd encore 1,75 %, mais il devance Oracle de 0,94 point. En juin, 53 % des signaux gagnent et le panier rapporte 1,63 % malgré une inversion du classement sur toutes les fenêtres mesurées. **Perdre de l’argent, avoir peu de gagnants et mal classer les titres sont trois problèmes distincts.** Les fréquences mensuelles regroupent les décisions par date de signal, avec le résultat final de chaque panier. Les fenêtres peuvent dépasser le mois.

| Portefeuille à 0,08 % par côté | T1 2025 | T2 2025 | Semestre composé |
|---|---:|---:|---:|
| B29 | −9,72 % | +24,64 % | +12,52 % |
| E10 | −8,75 % | +24,54 % | +13,65 % |
| E11 | −9,48 % | +21,83 % | +10,28 % |
| E12 | −8,59 % | +23,06 % | +12,49 % |

Sur l’épisode du 22 janvier au 7 mars, E12 alerte le 4 mars, après 28 séances, puis totalise deux jours d’alerte sur 32. E10 alerte le 6 février et E11 le 5. Les 27 alertes du premier trimestre se concentrent en janvier et en mars. Le gain de 1,13 point par rapport à B29 au premier trimestre s’efface pendant le rebond. [Données mensuelles](diagnostic/months.csv) · [Épisodes](episodes.csv)

## Ce que les alertes permettent réellement de changer

À 8 points de base par côté, les paniers théoriques sous alerte perdent en moyenne 0,20 %, contre un gain de 0,98 % sans alerte. On pourrait en déduire qu’il faut réduire les achats. Le [rapprochement complémentaire avec les ordres B29](diagnostic/entries.csv) explique la limite de cette conclusion.

| Le lendemain du signal | Sous alerte | Hors alerte |
|---|---:|---:|
| Dates de signal | 469 | 721 |
| Dates suivies d’au moins un achat B29 | 222 | 354 |
| Dates sans achat B29 | 247 | 367 |
| Panier théorique moyen si B29 achète | +0,57 % | +1,20 % |
| Panier théorique moyen si B29 n’achète rien | −0,91 % | +0,78 % |
| Positions B29 clôturées | 344 | 510 |
| Gain moyen par position B29 clôturée | +0,65 % | +1,60 % |
| Positions en gain d’au moins 15 % | 33 | 62 |

Les paniers sont pondérés à égalité par date, avec 454 paniers mesurables sous alerte, dont 218 suivis d’un achat. Les positions sont pondérées à égalité par transaction et utilisent le bénéfice net rapporté au montant initial. Chaque achat simulé est relié au symbole et au signal de la séance précédente. On conserve ici les achats du portefeuille B29 de référence pour éviter de sélectionner les transactions en fonction des effets d’E12. Les rendements du portefeuille intègrent aussi les tailles, les intérêts, la protection mixte et les positions encore ouvertes.

Le détecteur réduit uniquement les nouvelles cibles. Les pertes des paniers sans achat ne peuvent donc pas être évitées une seconde fois. Parmi les achats qu’il aurait pu réduire, il reste des gains substantiels. Ce diagnostic est réalisé après le test, sans réajustement du modèle.

## Prévisions avant sélection

Les indicateurs utilisent les cours jusqu’à la clôture, la participation des actions à la hausse, leurs corrélations, la dispersion, la volatilité et le rendement de SPY, les dix premiers scores d’amplitude Oracle, la performance des leaders de la veille et la rotation sectorielle. Aux 12 niveaux s’ajoutent leurs variations à 5, 10 et 20 séances. Aucun score LONG du jour n’entre dans les variables du détecteur.

Les archives E9 couvrent 1 790 actions, avec 1 748 à 1 790 rendements utilisables par séance. Les 11 fonds sectoriels locaux commencent en janvier 2023. Les modèles des années 2022 et 2023 ignorent ces colonnes, intégrées à partir de 2024. Les modèles sont réentraînés une fois par an sur les résultats entièrement connus avant le 1er janvier. Les coefficients d’achat valent 100 %, 85 %, 70 % et 50 % sur respectivement 721, 240, 118 et 111 dates.

L’événement principal est une perte nette moyenne combinée à une sous-performance face aux 179 candidats Oracle sur les cinq dates de décision commençant aujourd’hui. Il faut trois paniers complets communs au minimum, et la dernière observation arrive à l’ouverture J+15. La cible secondaire d’inversion compare les dix meilleurs scores LONG aux dix derniers avant filtrage sur ces cinq dates. Les classements portent sur les titres disposant d’un score. Les 1 190 dates de décision vont du 3 janvier 2022 au 30 septembre 2026.

| Variante | Erreur de Brier ↓ | AUC ↑ | Risque sous alerte | Risque hors alerte |
|---|---:|---:|---:|---:|
| Fréquence passée de dégradation | 0,2491 | 0,521 | — | — |
| Marché seul, trajectoires comprises | 0,2700 | 0,542 | 38,6 % | 31,9 % |
| Niveaux seuls | 0,2745 | 0,545 | 37,9 % | 33,0 % |
| Sans fonds sectoriels | 0,2688 | 0,545 | 40,7 % | 31,6 % |
| **E12 complet** | **0,2715** | **0,564** | **41,7 %** | **30,9 %** |
| Fréquence passée d’inversion | 0,2548 | 0,454 | — | — |
| Modèle dédié à l’inversion | 0,2954 | 0,432 | 49,6 % | 54,3 % |

E12 concentre 190 des 408 dégradations mesurables sur 456 fenêtres sous alerte, contre 218 sur 705 hors alerte. Sa capacité de classement (AUC, hasard à 0,50) progresse en ajoutant les trajectoires. Son erreur quadratique de probabilité (Brier) dépasse celle de la fréquence passée. Le test de supériorité prédictive donne p = 0,987, blocs de 20 séances. Pour l’inversion, le modèle dédié signale même des fenêtres moins risquées que les autres sur les 1 162 fenêtres mesurables. Sur les 21 épisodes rétrospectifs E10 hors bords, E12 en rencontre 17, dont 9 où il était déjà actif. [Mesures par période](monitor.csv) · [Tests prédictifs](predictive_bootstrap.csv) · [Paramètres annuels](fits.json)

### Contextes de marché observés

- Quand la volatilité de SPY est dans le tiers supérieur des années antérieures, la fréquence d’inversion atteint 58,2 %, contre 49,9 % dans le tiers inférieur. Les gains moyens des paniers restent positifs dans les deux cas, +0,34 % et +0,52 %.
- Quand la corrélation entre actions est élevée, les inversions sont fréquentes (59,8 %), mais les paniers gagnent en moyenne 0,98 %. Une règle qui évite systématiquement ces séances aurait écarté des gains.
- Le niveau élevé des dix meilleurs scores Oracle coïncide avec 70,7 % d’inversions. Les 140 dates de ce groupe appartiennent toutes à 2022. On ne peut pas généraliser cette association à 2025.
- Les alertes E12 coïncident avec 60,4 % d’inversions contre 48,9 % hors alerte sur l’ensemble de la période. Au T1 2025, la relation change de sens, 37,0 % contre 69,7 %.

Ces comparaisons sont descriptives. Les seuils des groupes dépendent des années antérieures, les groupes peuvent être très inégaux et les valeurs discrètes de rotation peuvent laisser un groupe vide. [Détail des régimes par période](regimes.csv)

## Simulation de portefeuille

Capital initial de 4 000 USD en 2021. Après démarrage commun, 3 859,61 USD à 8 pb et 3 686,93 USD à 18 pb. Interventions du 4 janvier 2022 au 1er octobre 2026, pilote P2 brut + P4, cinq places, protection mixte et quantités entières. Le recul maximal mesure la pire baisse depuis un sommet en séance pendant l’évaluation. Les capitaux finaux incluent le démarrage commun.

| Règle | Capital à 0,08 % | Recul maximal | Capital à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 15 160,96 $ | −22,61 % | 10 803,00 $ | −25,54 % |
| E10 | 13 485,75 $ | −22,10 % | 10 738,81 $ | −22,93 % |
| E11 | 14 100,09 $ | −22,51 % | 10 799,55 $ | −24,03 % |
| **E12 complet** | **14 564,56 $** | **−22,19 %** | **10 651,94 $** | **−22,71 %** |
| Réduction fixe à coefficient moyen identique | 13 361,20 $ | −20,38 % | 10 081,13 $ | −22,11 % |
| Marché seul | 14 585,20 $ | −20,14 % | 11 160,71 $ | −21,68 % |
| Niveaux seuls | 10 125,29 $ | −22,38 % | 7 401,43 $ | −24,10 % |
| Sans secteur | 14 227,57 $ | −22,02 % | 10 866,04 $ | −23,42 % |
| Inversion seule | 13 788,89 $ | −21,42 % | 9 981,75 $ | −25,05 % |

À 8 pb, l’exposition moyenne passe de 70,85 % à 64,11 %. Le modèle complet finit 596,40 USD derrière B29. Le contrôle uniforme et 100 décalages circulaires servent à distinguer le choix des dates de l’effet d’une exposition moindre. Parmi les décalages, 14 à 8 pb et 25 à 18 pb atteignent ou dépassent le rendement d’E12. Le seuil fixé était inférieur à cinq. Les tests appariés de supériorité face à B29 échouent aux deux coûts, p corrigées de Holm égales à 1 pour les blocs de 10, 20 et 40 séances. Les trajectoires améliorent le résultat face aux niveaux seuls, mais l’exposition diffère aussi. La variante marché seul est exploratoire et ne dépasse B29 qu’au tarif élevé.

Les courbes B29, E10 et E11 ont été reproduites à chaque séance. Les 25 modèles annuels ont été vérifiés à partir de leurs coefficients. L’univers historique peut comporter un biais de survie, les périodes se chevauchent, les données archivées peuvent inclure des corrections et 2025 a déjà inspiré plusieurs expériences. Aucun résultat n’est une validation prospective.

[218 simulations](portfolios.csv) · [Rendements trimestriels](returns_Q.csv) · [Rendements annuels](returns_Y.csv) · [Bootstrap](bootstrap.csv) · [Décalages](shifts.csv) · [Empreintes du calcul principal](manifest.json)

## Reproduction locale

Depuis la racine du dépôt avec les archives E1, E9, E10, E11 et les cours sectoriels locaux disponibles.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e12_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e12_review
.\.venv\Scripts\python.exe -m pytest -q --no-cov tests/test_us_e12_regimes.py
```

Le dossier `artifacts/research/us_e12_regimes/20261223-v1` conserve le protocole horodaté, les indicateurs, la couverture, les décisions, les capitaux et les ordres simulés. Le dossier `diagnostic` contient les vérifications complémentaires réalisées après le calcul principal. Aucun changement de production ou de collecte.
