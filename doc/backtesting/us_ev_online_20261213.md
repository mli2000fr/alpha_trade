# Calibration progressive des espérances après P6

**Décision du 13 décembre 2026.** Garder T0 et T3 comme références. La correction progressive C2 réduit le biais annuel moyen en valeur absolue de 1,022 à 0,612 point par rapport à la calibration annuelle P6. La précision par opération progresse peu et la rentabilité avec Kelly se dégrade. Aucune modification du batch, des modèles de production ou des comptes.

![Prévisions moyennes annuelles et portefeuilles en mode strict](../../artifacts/research/us_ev_online/20261213-v1/comparison.png)

## Origine de l’erreur de 2023

La calibration annuelle P6 pour 2023 utilise 22 505 exemples Oracle de validation, dont les résultats sont connus entre janvier et juillet 2022. Le modèle avait prévu 32,39 % de gagnants et en avait observé 20,79 %. La correction abaisse les probabilités et réduit les gains prévus de 14 %. Sur les 817 candidats B évaluables en 2023, elle ramène la probabilité moyenne de 34,63 % à 22,37 % pour 41,74 % de succès observés. L’espérance ajustée devient négative partout. La population des candidats B et la période de marché ont toutes deux changé. Leurs effets ne sont pas séparés ici.

## Protocole

Sur les 10 492 signaux B de 2021 au 1er octobre 2026, 10 448 ont des estimations archivées et 10 342 ont un résultat théorique exploitable, hors échéances incomplètes, ruptures de prix et cours non qualifiés. On reprend les [sorties et observations P6](us_p6_kelly_20261213.md) issues du stop à 5 % ou de la vente à l’ouverture H11, frais et dividendes inclus. Les observations comprennent les candidats que le compte n’aurait pas pu acheter. Les simulations de portefeuille appliquent ensuite les limites réelles du modèle historique.

Les trois méthodes actualisent les estimations de gain net E = pG − (1 − p)L à chaque séance. Au signal J ne sont utilisables que les observations dont l’ouverture H11 a déjà eu lieu, même si le stop a été touché plus tôt. Une vérification à quatre dates modifie massivement les résultats encore inconnus et tronque les dossiers ultérieurs. Les scores disponibles restent identiques. Les trois méthodes gardent l’ordre des achats T0 ou T3 d’origine. Elles changent seulement l’admission ou le dimensionnement.

- **C1, biais récent.** Sur les 126 dernières séances arrivées à échéance du même modèle annuel, ajouter à E l’erreur moyenne observée multipliée par n/(n+126), où n est le nombre de séances avec signaux exploitables.
- **C2, mise à jour des trois composantes.** Mélanger séparément la probabilité de réussite, la moyenne des gains et la moyenne des pertes prédites avec leurs valeurs empiriques sur les 504 dernières séances arrivées à échéance, tous modèles annuels confondus. Le poids historique est n/(n+126). Sans observation d’une catégorie, on conserve sa prévision initiale. C2 a été désignée méthode principale avant le calcul des résultats.
- **C3, moyenne et écart relatif.** L’espérance commune est la moyenne des résultats sur cette même fenêtre de 504 séances, réduite vers zéro avec le même poids. On ajoute l’écart du score brut à la moyenne du jour, multiplié par une pente estimée sur les écarts passés, ramenée vers 0,5 et bornée entre 0 et 1.

C1 et C3 traduisent l’espérance corrigée en probabilité implicite à gains et pertes constants, bornée entre 0,001 et 0,999, pour utiliser le même calcul Kelly. Les trois règles sont testées avec simple filtre E > 0 et avec Kelly sous contrainte de portefeuille. La première convention exclut les 44 signaux sans prévision, la seconde leur garde la taille de référence si l’achat est possible. Les 120 simulations nouvelles couvrent deux classements et cinq capitaux. Six contrôles à 4 000 $ reproduisent les témoins et les deux règles P6 annuelles strictes pour T0 et T3.

## Qualité des estimations

L’erreur annuelle moyenne est la moyenne sur les six années des écarts absolus entre rendement prévu et observé par signal. Chaque année a le même poids, y compris 2026 partielle. L’erreur quadratique moyenne par signal est exprimée en points de pourcentage au carré. Plus elle est faible, mieux c’est.

| Prévision | Moyenne prévue | Erreur annuelle moyenne | Erreur quadratique par signal | E > 0 en 2023 |
|---|---:|---:|---:|---:|
| Brute | +0,247 % | 1,159 | 85,684 | 382/817 |
| P6 annuelle | −0,051 % | 1,022 | 85,397 | 0/817 |
| Zéro constant | 0 % | 0,776 | 84,914 | 0/817 |
| Moyenne mobile simple sur 504 séances | +0,164 % | 0,611 | 85,022 | 314/817 |
| Moyenne mobile réduite vers zéro | +0,161 % | 0,593 | 84,863 | 314/817 |
| C1 | +0,239 % | 0,763 | 85,272 | 538/817 |
| C2 | +0,253 % | 0,612 | 84,818 | 277/817 |
| C3 | +0,161 % | 0,593 | 84,948 | 223/817 |

Le rendement observé moyen par signal vaut +0,399 %. En 2023, C2 prévoit −0,108 % contre −2,112 % pour P6 et +1,074 % observé. En 2022, C2 ne conserve que 31 des 1 804 signaux et C3 aucun. La correction reporte donc une partie du problème sur une autre année.

Par rapport à P6 annuelle, C2 réduit l’erreur quadratique par signal de 0,68 %. L’écart d’erreur C2 moins P6 est de −0,579 point carré, avec un intervalle descriptif à 95 % de [−1,959, +0,746] sur 5 000 rééchantillonnages appariés par blocs de 22 séances. Les blocs de 63 séances donnent [−1,988, +0,651]. Les intervalles contiennent zéro. Le calcul conserve ensemble les titres d’une même séance et conserve les journées sans signal. Il ne corrige pas la sélection entre expériences successives.

L’erreur quadratique sur les écarts entre titres du même jour est de 61,046 pour C2 et de 60,970 si tous reçoivent la même espérance. Sur 1 413 dates évaluables, C2 attribue à la fois des espérances positives et non positives seulement 198 fois. Une meilleure estimation de la moyenne annuelle ne suffit pas à sélectionner les titres à acheter.

## Résultats à 4 000 $ en mode strict

| Règle | T0 rendement | T0 DD max | T3 rendement | T3 DD max |
|---|---:|---:|---:|---:|
| Témoin | +364,60 % | −38,60 % | +372,93 % | −34,36 % |
| P6 annuel, filtre seul | +204,27 % | −41,17 % | +261,25 % | −41,02 % |
| C1, filtre seul | +237,71 % | −33,48 % | +133,11 % | −43,60 % |
| C2, filtre seul | +66,92 % | −39,29 % | +167,56 % | −36,15 % |
| C3, filtre seul | +28,16 % | −36,89 % | +47,74 % | −33,87 % |
| P6 annuel et Kelly | +56,50 % | −43,04 % | +68,37 % | −34,50 % |
| C1 et Kelly | +1,82 % | −39,00 % | +7,37 % | −30,19 % |
| C2 et Kelly | −23,51 % | −44,69 % | +4,75 % | −35,35 % |
| C3 et Kelly | −2,72 % | −36,08 % | +0,17 % | −37,05 % |

Les portefeuilles sont continus du 4 janvier 2021 au 1er octobre 2026. Les drawdowns utilisent les points de valorisation intraday avec recours aux données journalières pour les séances incomplètes. Le graphique utilise les clôtures. Le témoin conserve les règles d’origine y compris au changement d’année. Le mode strict concerne les filtres et Kelly.

## Robustesse et contrôle du cas 6 000 $

Les deux conventions réunies, 6 simulations sur 120 améliorent simultanément le rendement et le DD de leur témoin, toutes avec filtre seul. Aucune n’atteint +250 % et un DD limité à 25 %. Parmi les 60 utilisations de Kelly, 7 améliorent les deux critères face à Kelly avec calibration annuelle P6, aucune face au témoin.

À 6 000 $, T3 avec C2 en filtre seul et les 44 signaux admissibles atteint +376,61 % avec DD −25,12 %. Ce cas a motivé un contrôle supplémentaire après observation, sans réajuster les paramètres.

| Capital initial | T3 témoin | T3 C2 filtre seul | DD de T3 C2 |
|---|---:|---:|---:|
| 5 999 $ | +426,51 % | +247,25 % | −30,65 % |
| 6 000 $ | +184,45 % | +376,61 % | −25,12 % |
| 6 001 $ | +346,83 % | +247,13 % | −30,65 % |

À 5 999 $, la première quantité différente porte sur VRNS le 26 février 2021, deux actions contre trois. À 6 001 $, elle porte sur SATS le 18 octobre 2023, 118 contre 117. Les actions entières, le capital réinvesti et les entrées ultérieures amplifient ces écarts. Le témoin lui-même est sensible au capital. Le résultat isolé à 6 000 $ ne justifie pas un déploiement.

## Reproduction

Les archives de P6 et les cours figés sont nécessaires. Depuis la racine du dépôt, exécuter les deux modules dans cet ordre.

```powershell
.venv/Scripts/python.exe -m scripts.research.us_ev_online_20261213
.venv/Scripts/python.exe -m scripts.research.us_ev_online_report_20261213
```

[Qualité par année](../../artifacts/research/us_ev_online/20261213-v1/accuracy.csv) · [Erreur entre titres](../../artifacts/research/us_ev_online/20261213-v1/within_day.csv) · [Intervalles](../../artifacts/research/us_ev_online/20261213-v1/uncertainty.csv) · [120 variantes](../../artifacts/research/us_ev_online/20261213-v1/paired.csv) · [Comparaison avec les témoins](../../artifacts/research/us_ev_online/20261213-v1/comparison.csv) · [Détail annuel](../../artifacts/research/us_ev_online/20261213-v1/annual.csv) · [Sensibilité autour de 6 000 $](../../artifacts/research/us_ev_online/20261213-v1/local_sensitivity.csv)

