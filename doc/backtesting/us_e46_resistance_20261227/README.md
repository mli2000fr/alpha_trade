# E46 — Quand le SPY baisse, faut-il investir davantage dans les titres qui résistent ?

**Décision du 27 décembre 2026 · Ne pas activer E46.** Le portefeuille gagne 4 100 $ de plus qu’E44 et son recul maximal s’améliore de 0,12 point. Ce résultat repose sur cinq achats renforcés en près de quatre ans. E46 reste 29 149 $ derrière la simple bascule E43/E42. L’expérience reste hors du batch et des portefeuilles virtuels.

## Principe

E44 réduit le budget des nouveaux achats quand le marché est très dégradé. E46 reprend ce budget réduit. Si le SPY a baissé en trois séances, E46 compare le titre au SPY et à un fonds sectoriel sur **3, 5, 10 et 20 séances**. Il faut dépasser les deux sur au moins trois horizons pour retrouver la taille E43 à l’ouverture suivante. Par exemple, pour CEVA, le budget passe de 75 % à 100 % du montant prévu pour ce titre. Les règles de sortie restent identiques.

Le classement sectoriel daté disponible commence le 14 septembre 2026. Pour éviter de le projeter dans le passé, l’étude reprend la méthode d’E19 sur toutes les dates. Le fonds retenu parmi onze ETF est celui qui a le plus évolué comme le titre, après déduction du marché, au cours des 60 séances précédant les 20 mesurées. Il faut au moins 50 observations communes et une corrélation de 0,20. **C’est une approximation** qui peut rattacher un titre à un autre secteur que le sien. La méthode et les critères ont été fixés dans le [protocole](protocole.md) avant de calculer les signaux. Les résultats d’E45 sur ces mêmes dates étaient déjà connus.

## Résultats des comptes simulés

Le pilote B29 part de 100 000 $ en 2021. Au 3 janvier 2023 les stratégies reprennent ses positions et son capital commun de 124 249 $ au tarif habituel, ou 111 147 $ au tarif élevé. Elles évoluent séparément jusqu’au 1ᵉʳ octobre 2026 pendant 939 séances. Les frais s’appliquent à l’achat comme à la vente. Chaque stratégie réalise les mêmes 656 achats sur 657 propositions. Quatre positions restent ouvertes à la fin.

| Stratégie | Capital à 0,08 % | Recul maximal en séance | Capital à 0,18 % | Recul maximal en séance |
|---|---:|---:|---:|---:|
| B29 | 380 035 $ | −23,34 % | 270 525 $ | −25,71 % |
| E42 | 422 200 $ | −20,57 % | 314 437 $ | −22,14 % |
| E43 | 429 994 $ | −20,63 % | 307 848 $ | −22,77 % |
| E43 si favorable, sinon E42 | 423 070 $ | −20,45 % | 302 135 $ | −22,56 % |
| E44 | 389 821 $ | −18,98 % | 284 127 $ | −22,24 % |
| E45 | 388 034 $ | −18,78 % | 283 366 $ | −22,03 % |
| **E46** | **393 921 $** | **−18,86 %** | **287 943 $** | **−22,09 %** |

Le recul maximal mesure la pire baisse depuis un sommet du compte. Les comparaisons de capital se font à frais identiques. Les six trajectoires de référence ont été reproduites et contrôlées.

## Les cinq renforcements

Sur les 117 propositions en marché très dégradé, 96 arrivent après une baisse du SPY sur trois séances. L’historique du titre est complet dans les 96 cas. On peut attribuer un fonds à 74 d’entre eux. Parmi les 22 restants, une proposition manque d’historique commun et 21 n’atteignent pas la corrélation minimale. E46 y conserve E44.

Sur ces 96 propositions, une reste sans achat et trois positions restent ouvertes. Parmi les **92 achats clôturés**, 50 perdent de l’argent, 26 gagnent moins de 15 % et 16 gagnent au moins 15 % après frais. E44 détenait déjà les seize. E46 augmente uniquement CEVA parmi eux. Quatre des quinze autres n’avaient aucun fonds attribuable et onze avaient moins de trois horizons favorables.

![Répartition des achats clôturés et écarts de gain entre E46 et E44](e46.png)

Les cinq achats renforcés sont tous bénéficiaires dans les deux comptes. Sur OUT, la réduction puis le rétablissement de la position en cours de détention aboutissent à un bénéfice de 656 $ contre 809 $ pour E44. Le gain supplémentaire des cinq opérations réunies atteint **3 101 $**. Une simple multiplication des quantités initiales aurait donné +3 488 $.

Sur l’ensemble du compte, les gains cumulés des opérations clôturées augmentent de 6 905 $ et les pertes cumulées de 2 795 $. Les montants des autres achats changent avec le capital disponible. Après prise en compte des positions ouvertes, l’écart final atteint **+4 100 $**. E46 conserve 89,06 % des gains en dollars des 65 grands gagnants de B29 contre 88,47 % pour E44, sous le seuil requis de 95 %.

## Baisse de fin 2024 et reprise

Chaque fenêtre démarre sur le même état B29. Le cycle complet conserve les positions au passage du creux du 4 avril 2025. Les dates servent à mesurer les résultats, jamais à prendre des décisions.

| Fenêtre à 0,08 % | E44 | E46 | E42 | E43 |
|---|---:|---:|---:|---:|
| 27 novembre 2024 au 4 avril 2025 | −17,27 % | −17,14 % | −17,67 % | −18,47 % |
| 20 séances suivantes | +13,19 % | +13,96 % | +16,58 % | +16,88 % |
| 60 séances suivantes | +31,71 % | +32,47 % | +35,27 % | +35,58 % |
| Cycle complet au 2 juillet 2025 | +8,86 % | +9,67 % | +11,36 % | +10,53 % |

## Robustesse et contrôles

- **Stabilité** — À frais usuels, E46 bat E44 sur 7 des 15 fenêtres glissantes de quatre trimestres, avec 4 égalités et 4 défaites. Elle bat la bascule simple sur 2 fenêtres. Elles se chevauchent. L’extension d’avril à décembre 2022 ne dispose d’aucun historique d’ETF. E46 y reproduit E44 sur les 71 propositions admissibles. Sur le parcours continu depuis avril 2022, E46 gagne 260,48 % contre 257,08 % pour E44.
- **Concentration** — En retirant un renforcement à la fois, le compte termine entre 391 539 $ et 394 151 $ à frais usuels, toujours devant E44. Retirer CEVA réduit le plus l’avantage. À frais élevés, les cinq retraits laissent aussi E46 devant E44.
- **Hasard** — Parmi 99 permutations des cinq renforcements entre propositions couvertes de même année et même taille E44, 16 font au moins aussi bien à frais habituels et 9 à frais élevés. Le test apparié sur les rendements journaliers, avec 10 000 tirages de blocs de 20 séances, donne face à E44 une probabilité unilatérale de 0,082 à frais usuels et 0,041 à frais élevés. Les deux dépassent le seuil de 0,025 après correction de Holm. Le test échoue aussi face à la bascule simple.

| Contrôle descriptif | Propositions relevées | Capital à 0,08 % | Recul maximal | Capital à 0,18 % |
|---|---:|---:|---:|---:|
| Titre devant le SPY seul | 7 | 392 274 $ | −18,89 % | 286 729 $ |
| Titre devant le fonds seul | 8 | 395 616 $ | −19,10 % | 288 268 $ |
| Titre devant les deux sur un jour | 12 | 396 572 $ | −19,37 % | 283 930 $ |
| Titre et fonds devant le SPY | 0 | 389 821 $ | −18,98 % | 284 127 $ |
| Signal E46 avec budget E42 | 5 | 393 407 $ | −18,86 % | 287 497 $ |
| Budget E43 pour les 96 propositions | 96 | 432 074 $ | −20,85 % | 311 809 $ |

Le signal d’un jour rapporte davantage au tarif habituel, puis passe sous E44 à frais élevés. La trajectoire reste devant E44 aux deux tarifs, mais cinq cas ne permettent pas de conclure à sa supériorité.

**Piste E47** — Tester si la réduction supplémentaire d’E44 arrive trop tard quand le marché a déjà chuté. Le dernier contrôle améliore le capital mais aggrave la baisse ciblée à −18,68 % contre −17,27 % pour E44. Comparer un rétablissement partiel du budget à un rétablissement total en distinguant une chute qui accélère d’une baisse qui ralentit. Conserver les mêmes limites de risque et vérifier les résultats sur des dates inédites avant toute activation.

## Reproduction hors ligne

Depuis la racine du projet, avec les archives locales d’E19 et d’E31 et les fichiers E41 à E45 disponibles, exécuter dans cet ordre les modules suivants.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e46_resistance
.\.venv\Scripts\python.exe -m scripts.research.us_e46_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e46_review
.\.venv\Scripts\python.exe -m pytest -o addopts= -q --no-cov tests/test_us_e46_resistance.py
```

La vérification des sources antérieures accepte une conversion CRLF vers LF uniquement pour les fichiers Python et Markdown dont l’empreinte normalisée correspond. Les données sont vérifiées octet par octet. Les archives locales de trajectoires et d’ordres se trouvent dans `artifacts/research/us_e46_resistance/20261227-v1`.

[Propositions et signaux](proposals.csv) · [Comptes](accounts.csv) · [Marchés très dégradés](severe.csv) · [Achats renforcés](trades.csv) · [Fenêtres](windows.csv) · [Stabilité](stability.csv) · [Tests](tests.csv) · [Contrôles](controls.csv) · [Sensibilité](sensitivity.csv) · [Critères et empreintes](manifest.json)
