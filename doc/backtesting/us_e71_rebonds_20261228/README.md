# E71 · Après une forte baisse, peut-on reconnaître un futur gagnant ?

**La règle principale E71-F manque les trois grands gagnants que la protection avait réduits.** Sur B5, elle termine à 139 818 USD contre 140 419 USD pour E68-C. Les deux pistes exploratoires les plus intéressantes, A et D, perdent leur avance sur ce parcours quand on laisse la protection habituelle sur un seul titre, STX. Aucun ajout au suivi virtuel.

![Écart de capital par rapport à E68-C pour deux départs en liquidités](e71.png)

## Le rôle de la trajectoire

[E70](../us_e70_gagnants_20261228/README.md) avait repéré un point commun aux trois grands gagnants concernés. Ils avaient progressé moins vite ou baissé davantage que SPY, le repère du marché américain, sur cinq **et** vingt séances. E71 teste si la trajectoire juste avant l’achat permet de distinguer les rebonds des pertes.

La protection [E68-C](../us_e68_confirmations_20261228/README.md) réduit les nouveaux achats à 75 %, 50 % ou 25 % quand le compte perd 2 %, 5 % ou 8 % en dix séances. Lors d’une amélioration, elle attend notamment une hausse simultanée du compte et de SPY, avec une limite de cinq clôtures. E71 peut rétablir le montant prévu pour un titre. Par exemple, pour une proposition de 10 000 USD ramenée à 5 000 USD, une exception rétablit 10 000 USD avant protection mixte et contraintes de liquidités. Le pilote conserve les mêmes propositions. Aucune vente supplémentaire ni substitution de titre.

J’ai fixé les règles et les critères dans le [protocole](protocole.md) avant le calcul des variantes. A exige les deux retards sur SPY. B à F exigent aussi une baisse du titre d’au moins 5 % en cinq séances ou 10 % en vingt. Ces seuils sont exploratoires. B compare deux blocs successifs de trois séances. C et D mesurent la pente sur cinq séances du classement Oracle et de la probabilité LONG Per Symbol. E recherche une stabilisation des cours avec moins de pertes pondérées par les volumes. F exige simultanément (B ou E) et (C ou D).

## Ce que les règles détectent avant l’achat

Sur les 148 achats du compte habituel N, 146 sont clôturés au 16 octobre. Parmi eux, 40 ont été réduits par E68-C. On classe ces 40 opérations selon le résultat net du compte N à la sortie, avec un seuil de +15 % du montant initial pour les grands gagnants. Les positions encore ouvertes sont exclues. Une sortie sur stop et une perte finale sont comptées séparément. Les groupes peuvent se recouper.

| Règle sur B5 | Repérés | Grands gagnants | Pertes | Stops | Moyenne nette | Médiane |
|---|---:|---:|---:|---:|---:|---:|
| Tous les achats réduits clôturés | 40 | 3 | 24 | 22 | +0,87 % | −4,14 % |
| A · Retard sur 5 et 20 séances | 30 | 3 | 16 | 14 | +2,21 % | −0,48 % |
| B · Baisse qui ralentit | 6 | 0 | 2 | 2 | +2,04 % | +3,15 % |
| C · Meilleur rang Oracle | 23 | 2 | 14 | 12 | +1,58 % | −3,51 % |
| D · Probabilité LONG en hausse | 19 | 2 | 10 | 8 | +2,81 % | −0,05 % |
| E · Stabilisation et pression moindre | 0 | 0 | 0 | 0 | — | — |
| **F · Prix et modèle confirment** | **4** | **0** | **2** | **2** | **−0,99 %** | **−1,31 %** |

Sur B5, les 30 titres en retard satisfont aussi le seuil de forte baisse. F en repère quatre, contre dix exigés. AXON et ZS gagnent 3,80 % et 2,49 %. GTM et SANM perdent 5,11 % et 5,15 %. Les 26 autres opérations rapportent en moyenne +2,71 % avec 53,8 % de pertes. La moyenne par opération ignore les différences de montant et de durée.

### Pourquoi F rate les trois grands gagnants

| Achat | Trois séances précédentes | Trois dernières | Per Symbol | Résultat net à la sortie |
|---|---:|---:|---|---:|
| TENB · 24 février | −0,59 % | −20,19 % | Historique insuffisant | +18,92 % |
| STX · 17 juillet | +0,07 % | −13,38 % | En hausse | +24,89 % |
| STX · 16 septembre | +1,54 % | −10,50 % | En hausse | +17,17 % |

Dans les trois cas, la baisse s’accélère encore à la clôture du signal. Aucun ne valide B ou E. D retrouve les deux opérations STX, sur lesquelles le modèle devient plus favorable pendant la chute. Sur les 30 fortes baisses, la probabilité monte 19 fois, stagne ou baisse 8 fois (moyenne nette −1,16 %) et manque d’historique 3 fois (+7,45 %, dont TENB). Les données manquantes ne donnent aucune confirmation. Les pentes utilisent au moins trois observations, signal inclus, parmi les 179 premiers rangs et avec la même version Per Symbol. Les mesures de prix et volume s’arrêtent à la clôture du signal.

## Rejeu des portefeuilles

Le modèle E49 alimente la sélection principale E64-B5. Le capital initial est de 100 000 USD et le compte peut détenir cinq positions. Le parcours du 5 janvier au 16 octobre 2026 compte 198 séances. Celui du 18 juin au 16 octobre recommence en liquidités. Les soldes incluent les positions ouvertes. Le recul maximal mesure la pire baisse depuis un précédent sommet du compte. Les montants sont en USD, avec frais de 0,08 % à chaque achat et vente, puis de 0,18 % pour le test de coût.

| Variante | Janvier | Recul maximal | Juin | Janvier à 0,18 % | Juin à 0,18 % | Départs gagnés / 25 | Fenêtres récentes gagnées / 45 |
|---|---:|---:|---:|---:|---:|---:|---:|
| N · Taille habituelle | 138 078 | −16,04 % | 93 522 | 131 814 | 91 510 | — | — |
| E68-C · Référence | 140 419 | −12,31 % | 93 727 | 134 653 | 92 136 | — | — |
| A | 141 422 | −13,47 % | 95 936 | 135 074 | 92 786 | 12 | 25 |
| B | 140 665 | −12,31 % | 92 912 | 135 163 | 91 215 | 12 | 8 |
| C | 139 319 | −13,39 % | 95 683 | 133 398 | 93 253 | 5 | 27 |
| D | 141 296 | −12,62 % | 95 780 | 135 111 | 93 954 | 15 | 26 |
| E | 140 419 | −12,31 % | 93 596 | 134 653 | 91 914 | 5 | 9 |
| **F** | **139 818** | **−12,28 %** | **92 912** | **134 226** | **91 215** | **6** | **7** |

Les victoires sont strictes face à E68-C à 0,08 %. Les 25 départs vont du 5 janvier au 9 février. Les fenêtres de 40 séances se chevauchent. Sur les 75 premières, A gagne 39 fois, D 36 fois et F 21 fois. Au redémarrage de juin, D limite la perte à 4,22 % contre 6,27 % pour E68-C. Aucune variante ne retrouve le capital de départ sur cette période.

Chaque compte recalcule ses alertes selon sa propre trajectoire. D accorde 26 exceptions sur les propositions du parcours de janvier, dont 22 donnent lieu à un achat. Le tableau de détection utilise les 40 réductions clôturées du témoin fixe. Les deux décomptes répondent à des questions différentes.

### À quelle durée le retard est-il utile ?

Chaque ligne teste uniquement le retard sur SPY à l’horizon indiqué, sans seuil de forte baisse ni autre condition. Frais de 0,08 % par côté.

| Séances | Janvier | Recul maximal | Juin | Départs gagnés / 25 | Fenêtres récentes gagnées / 45 |
|---|---:|---:|---:|---:|---:|
| 3 | 137 577 | −16,10 % | 94 494 | 3 | 22 |
| 5 | 140 724 | −14,18 % | 94 743 | 7 | 24 |
| 10 | 139 674 | −14,58 % | 93 508 | 4 | 21 |
| 20 | 141 021 | −13,91 % | 95 375 | 13 | 23 |
| 40 | 140 185 | −14,53 % | 93 859 | 19 | 14 |
| 60 | 139 740 | −14,49 % | 93 286 | 17 | 15 |

Le retard sur vingt séances donne le meilleur solde parmi les horizons isolés sur les deux départs. Le recul maximal de janvier s’aggrave de 1,60 point par rapport à E68-C. Sur trois séances, le signal concerne déjà 39 des 40 achats réduits et distingue donc très peu de cas.

## L’avantage dépend-il d’un titre ?

Sur le parcours principal, D gagne 877 USD de plus qu’E68-C. Dans les opérations clôturées appariées, les grands gagnants apportent 2 508 USD de plus, les pertes coûtent 3 314 USD de plus et les autres sorties apportent 2 159 USD de plus. Le solde des éléments hors rapprochement, dont les positions ouvertes, représente −476 USD. Un montant constant calculé après coup selon la taille moyenne de D aboutit à 135 297 USD. Ce dernier contrôle utilise une information disponible uniquement à la fin.

La suspension des exceptions D sur le seul mois de juillet transforme l’avance de 877 USD en retard de 389 USD. En suspendant uniquement septembre, le retard atteint 249 USD. F reste derrière E68-C lors de chacune des dix suspensions mensuelles à ce tarif.

**Contrôle complémentaire décidé après lecture des résultats.** J’ai refait 164 simulations pour A, D et F, en retirant à tour de rôle l’exception d’un seul symbole tout en conservant ses achats possibles au montant protégé. Chaque simulation recalcule les alertes et les quantités. À 0,08 %, STX est le seul titre dont cette suspension fait passer A et D sous E68-C sur le parcours de janvier.

| Écart face à E68-C | Avec toutes les exceptions | Avec protection habituelle sur STX |
|---|---:|---:|
| A · Janvier | +1 003 USD | −427 USD |
| D · Janvier | +877 USD | −1 121 USD |
| A · Juin | +2 209 USD | +596 USD |
| D · Juin | +2 053 USD | +103 USD |

Avec des frais de 0,18 % et la protection habituelle sur STX, D termine 1 554 USD derrière E68-C au départ de janvier et 27 USD derrière au départ de juin. Les effets de ces suspensions ne s’additionnent pas.

## Autres sélections et hiver 2024–2025

À 0,08 %, D dépasse E68-C au départ de janvier sur B5, C5 et D5, et perd sur la sélection A. En juin, seules B5 et C5 gardent cet avantage. F perd face à E68-C sur les quatre sélections aux deux dates à ce tarif.

L’ancienne génération B29 a ses propres propositions utilisant l’ouverture selon E59. Sa période de janvier 2022 à octobre 2026 recouvre celle d’E49. Le tableau distingue la perte entre deux clôtures sur le parcours continu et le solde d’un compte redémarré en liquidités juste après le 27 novembre 2024.

| B29 · 0,08 % | Solde au 1er octobre 2026 | Recul maximal | Du 27 novembre 2024 au 8 avril 2025 | Départ en liquidités, solde au 8 avril |
|---|---:|---:|---:|---:|
| N | 385 096 | −23,34 % | −21,22 % | 76 830 |
| E68-C | 302 245 | −25,29 % | −18,55 % | 80 061 |
| E71-A | 360 862 | −22,97 % | −20,09 % | 78 258 |
| E71-D | 340 742 | −22,95 % | −18,54 % | 79 836 |
| E71-F | 330 557 | −24,10 % | −18,78 % | 79 594 |

Sur les 136 fortes baisses parmi les 244 achats réduits clôturés de B29, F en repère 26, dont 5 grands gagnants et 13 pertes. La moyenne de +4,13 % dépasse les +2,54 % des 110 autres. D donne +2,42 % contre +3,25 % pour les autres. Le résultat varie donc selon la génération du modèle. La différence de protection entre D et E68-C sur l’hiver est minime.

## Décision et limites

Seule F était candidate au suivi selon le protocole. Elle échoue sur le nombre de cas, la moyenne sur B5, les soldes et les majorités de fenêtres et de départs. Les résultats de A et D restent exploratoires. Les archives ont déjà servi à formuler l’hypothèse. Sur B5, comme dans E70, 15 des 148 achats du témoin utilisent des cours journaliers en remplacement des données intrajournalières. La pression vendeuse est estimée à partir des prix et volumes. Aucun carnet d’ordres n’est observé.

**Piste E72.** Tester si une remontée partielle du montant, entre la taille protégée et la taille normale, limite la dépendance à un seul titre. Fixer avant calcul un critère de résistance au retrait de chaque exception par symbole et réserver de nouvelles séances à la validation. Aucun changement de modèle, de batch, de portefeuille virtuel ou de compte Alpaca.

## Reproduction et données

Les 8 456 parcours comprennent 8 400 simulations E49 et 56 B29, dont 1 208 témoins contrôlés face aux résultats antérieurs. Les 240 suspensions mensuelles, les 164 simulations par symbole et les contrôles à taille constante sont supplémentaires. Deux calculs des parcours ont produit 21 fichiers CSV identiques. Depuis la racine du projet avec les archives locales, exécuter dans cet ordre.

```text
python -m scripts.research.us_e71_rebonds
python -m scripts.research.us_e71_detection
python -m scripts.research.us_e71_replay
python -m scripts.research.us_e71_concentration
python -m scripts.research.us_e71_review
```

[Détection](detection.csv) · [Détail des signaux](labels.csv) · [Couverture Per Symbol](coverage.csv) · [Périodes d’entrée](periods.csv) · [Critères](summary.csv)

[Parcours](accounts.csv) · [Capital quotidien](equity.csv) · [Propositions](decisions.csv) · [Achats](buys.csv) · [Ordres simulés](orders.csv) · [Achats modifiés](changed_buys.csv)

[Attribution](attribution.csv) · [Opérations appariées](paired_trades.csv) · [Suspensions mensuelles](sensitivity.csv) · [Suspensions par symbole](concentration.csv) · [Vérifications](manifest.json)

Dans les CSV, C désigne E68-C et E71C la règle Oracle. Les décomptes des fenêtres et les critères de détection de la synthèse sont calculés à 0,08 % et répétés pour les deux tarifs.
