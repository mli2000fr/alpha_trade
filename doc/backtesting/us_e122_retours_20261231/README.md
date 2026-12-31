# E122 · Que vaut un retour après vingt séances hors de la liste Oracle ?

**L’avantage apparent d’E121-A disparaît sur la population élargie.** Parmi 3 426 retours dans la liste Oracle, 410 atteignent +10 % net en dix séances, soit 11,97 %, contre 14,25 % pour les autres signaux. Les retours affichent aussi un taux inférieur dans les sélections finales B29 et B5, avec davantage d’incertitude. Conserver les règles actuelles, sans augmentation automatique du budget ni exclusion des retours.

![Fréquence de grands gagnants et écarts par population](comparaison.png)

## Ce que mesure le test

Un retour désigne un titre présent à la clôture J après vingt séances consécutives hors de la liste Oracle. Il peut s’agir de sa première apparition observable. Le classement archivé comporte 179 titres avant retrait d’EXPI et de SATS. Le rang suivant n’est pas reconstitué. La présence est calculée avant filtrage LONG. Les 21 clôtures doivent être disponibles et positives, dans la même année de décision et la même fenêtre Oracle.

Chaque signal est évalué séparément, de l’ouverture J+1 à l’ouverture J+11 au plus tard, avec un stop de 5 % et 0,08 % de frais par côté. En cas d’ouverture sous le stop, le prix d’ouverture est retenu. Un grand gagnant rapporte au moins 10 % net. Une ligne correspond à un titre à une date donnée. Les signaux se chevauchent, un titre peut apparaître plusieurs jours et les groupes se recoupent. Ces observations ne sont donc pas des opérations indépendantes ni la performance d’un portefeuille.

| Population | Observations mesurables | Grands gagnants parmi les retours | Taux des retours | Autres signaux | Rendement moyen des retours | Rendement moyen des autres |
|:--|--:|--:|--:|--:|--:|--:|
| A · Liste Oracle | 232 834 | 410 / 3 426 | 11,97 % | 14,25 % | −0,09 % | +0,10 % |
| B · LONG admissibles | 17 590 | 60 / 446 | 13,45 % | 14,53 % | +0,06 % | +0,28 % |
| C · Top 20 LONG admissibles | 15 145 | 49 / 391 | 12,53 % | 14,63 % | +0,08 % | +0,32 % |
| D · B29 | 9 534 | 35 / 261 | 13,41 % | 14,88 % | −0,03 % | +0,35 % |
| D · B5 | 9 530 | 24 / 192 | 12,50 % | 14,95 % | +0,06 % | +0,36 % |

B conserve les probabilités LONG supérieures à 50 % avec une AUC d’au moins 0,50 disponible avant J. C impose en plus un rang LONG de 1 à 20, établi avant le filtre AUC. D reprend les listes finales archivées, avant contraintes de places et de liquidités. B29 correspond aux dix premiers rangs LONG admissibles sans remplacement des rangs manquants. B5 utilise le classement combiné du pilote E74.

## Pourquoi E121-A semblait favorable

Le [rapprochement des 45 achats](rapprochement.csv) déjà étudiés dans [E121](../us_e121_presence_oracle_20261231/README.md) retrouve le même classement gagnant ou non au seuil de 10 %. Les rendements peuvent légèrement varier entre le portefeuille avec ses protections et le signal théorique.

| Sous-ensemble des 192 retours de B5 | Grands gagnants | Taux |
|:--|--:|--:|
| E121 · Journées de réduction | 4 / 20 | 20,00 % |
| E121 · Budget normal avec mesure | 3 / 19 | 15,79 % |
| E121 · Sans mesure | 2 / 6 | 33,33 % |
| Autres retours B5 | 15 / 147 | 10,20 % |

Sur les 147 autres retours, la fréquence de 10,20 % est inférieure aux 14,87 % des autres signaux B5 également absents d’E121. Les filtres d’achat du pilote, les positions déjà détenues et le contexte de réduction peuvent modifier la composition du groupe. Les vingt achats initiaux ne permettent donc pas de généraliser leur avantage à tous les retours.

**Les retours perdent un peu moins souvent, mais leurs gains sont plus petits.** Dans la liste Oracle, 64,97 % des retours sont perdants contre 67,62 % des autres signaux. Quand ils gagnent, ils rapportent en moyenne 9,12 % contre 11,13 %. Pour B5, la fréquence de perte passe de 65,45 % à 63,02 % et le gain moyen des positions positives de 10,87 % à 9,04 %. Le [détail des montants](montants.csv) donne aussi la perte moyenne par groupe.

## Stabilité et incertitude

Les écarts ci-dessous soustraient le taux des autres titres à celui des retours, en points de pourcentage. Le contrôle à dates identiques compare chaque retour aux autres titres du même groupe à la même clôture. Les jours sans autre titre comparable sont exclus de ce contrôle.

| Groupe | Écart brut | Intervalle descriptif à 95 % | Écart à dates identiques | Sans les achats d’E121 | Sans l’extension d’octobre |
|:--|--:|:--|--:|--:|--:|
| Oracle | −2,28 | −3,62 à −0,94 | −2,93 | −2,38 | −2,27 |
| LONG admissibles | −1,08 | −4,31 à +2,00 | −2,49 | −1,74 | −1,06 |
| Top 20 LONG | −2,10 | −5,32 à +1,22 | −3,93 | −3,00 | −2,09 |
| B29 | −1,47 | −5,41 à +2,58 | −3,60 | −2,39 | −1,51 |
| B5 | −2,45 | −6,78 à +1,90 | −4,55 | −4,66 | −2,49 |

Seul l’écart brut de fréquence sur l’ensemble Oracle présente un intervalle entièrement négatif. Les intervalles des écarts de rendement moyen englobent zéro dans les cinq groupes. Un filtre qui éliminerait systématiquement les retours retirerait aussi 24 grands gagnants de B5. L’effet sur un portefeuille dépendrait des remplacements et de la liquidité disponible.

- En retirant successivement chaque année, l’écart de fréquence reste négatif dans les cinq groupes. Il reste négatif sans les ouvertures des 28 avril, 2 et 9 juin 2026 repérées dans E119, ainsi que sur les fenêtres également couvertes par les scores recalculés d’E112.
- L’année 2026 prise seule est différente. Dans B5, 3 des 13 retours dépassent 10 % net, soit 23,08 %. Les grands gagnants sont GLW sur le signal du 6 février, KLAC le 1er juin et PODD le 5 août. L’opération GLW d’avril repérée dans E119 concerne une autre date.
- Les intervalles utilisent 5 000 tirages de blocs circulaires de vingt séances, graine 122, en gardant les titres d’une même date ensemble. Les 3 426 retours Oracle portent sur 849 symboles et 1 186 dates. Les groupes partagent les mêmes marchés. Les intervalles ne corrigent pas les recherches antérieures ni les comparaisons multiples.

## Couverture et écart au protocole

Les 1 454 classements du 4 janvier 2021 au 16 octobre 2026 donnent 258 733 observations. Parmi elles, 22 956 ne permettent pas de qualifier vingt séances d’absence et 2 943 autres n’ont pas de rendement exploitable. Il reste 232 834 observations. Parmi les 3 477 retours identifiés avant contrôle du rendement, 51 sont exclus.

Le [protocole](protocole.md) prévoyait d’étendre les rendements jusqu’au 16 octobre avec les barres locales du modèle f84316. Les 3 728 résultats archivés disponibles du 1er septembre au 1er octobre concordent avec ce recalcul à 0,0000001 près. Mais les barres du modèle passent d’EODHD à Alpaca le 19 octobre. Le moteur refuse chaque fenêtre traversant ce changement.

Une lecture des cours historiques Alpaca SIP dans MySQL local a permis de recalculer 868 observations du 12 au 16 octobre, avec une seule source sur chaque fenêtre et une dernière sortie le 2 novembre. Pour les titres concernés, la série Alpaca commence seulement le 12 octobre. Les six clôtures du 2 au 9 octobre restent sans rendement qualifié. La comparaison sans cette extension conserve la même conclusion. Aucun téléchargement ni abonnement EODHD réactivé.

## Données et reproduction

[Protocole](protocole.md) · [Comparaison](comparaison.csv) · [Couverture](couverture.csv) · [Vérification d’octobre](verification.csv) · [Stabilité annuelle](stabilite.csv) · [Retours individuels](retours.csv) · [Comparaisons quotidiennes](quotidien.csv) · [Empreintes](manifest.json)

Les CSV expriment les proportions en fractions décimales. Dans les retours individuels, un rendement vide correspond à une observation sans données qualifiées. Les fichiers sources et le cache des cours SIP restent locaux. Depuis la racine du dépôt avec les archives du projet, exécuter les commandes suivantes. La première commande n’interroge la base locale que si le cache SIP manque.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e122_sip
.\.venv\Scripts\python.exe -m scripts.research.us_e122_retours
.\.venv\Scripts\python.exe -m scripts.research.us_e122_rapport
.\.venv\Scripts\python.exe -m pytest -o addopts= -q tests/test_us_e122_retours.py
```
