# Alpha Trade US — faut-il conserver une position après cinq séances ?

Étude exploratoire du 12 décembre 2026. Aucune modification du batch ni des modèles. Les deux questions sont de savoir si le signal d’origine reste utile une fois la position ouverte et si le meilleur portefeuille sur six ans maîtrise aussi les pertes sur plusieurs mois. Les calculs utilisent des simulations archivées, avant GPT et validation humaine.

## 1. Réexaminer la position à H5

Le témoin B place ses achats à l’ouverture suivante après Oracle H10 et sélection B29. Stop de 5 %, sans TP ni trailing, sortie normale à l’ouverture de la onzième séance. L’entrée compte comme première séance. Parmi 1 419 opérations clôturées, 808 ont passé la clôture de la cinquième séance. Les positions encore ouvertes à la fin de l’étude ne sont pas incluses.

À cette clôture, on recalcule le rang du titre à partir de toutes les probabilités Oracle H10 archivées du jour. Le tri est décroissant, les égalités sont départagées par symbole. Le seuil 179 est celui de la sélection d’origine, sans recherche d’un seuil optimal. Les scores nécessaires sont présents dans les 808 cas.

La variable mesurée vaut 100 × (prix de sortie effectivement simulé / cours d’ouverture H6 − 1). C’est la variation brute restant à capter après une décision à H5. La référence alternative serait de vendre à l’ouverture H6. Le calcul conserve le stop initial et n’applique aucune nouvelle contrainte de capital.

| Statut à H5 | Nombre | Moyenne restante | Médiane | Moyenne 2021–2024 | Moyenne 2025–2026 partiel |
|---|---:|---:|---:|---:|---:|
| Toujours dans les 179 premiers | 519 | +1,237 % | −0,040 % | +0,529 % | +2,506 % |
| Hors des 179 premiers | 289 | −0,057 % | −0,750 % | +0,405 % | −0,854 % |

| Année de la décision | Toujours classé | Hors classement |
|---|---:|---:|
| 2021 | −0,526 % | −0,706 % |
| 2022 | +1,182 % | +1,192 % |
| 2023 | +2,160 % | +0,490 % |
| 2024 | −0,328 % | +0,549 % |
| 2025 | +2,480 % | −0,747 % |
| 2026 partiel | +2,536 % | −1,001 % |

L’écart moyen de +1,294 point reste compris entre +1,15 et +1,52 point en retirant successivement chaque titre. Il est positif dans les quatre groupes de gain latent à H5, sous zéro ou nul, entre 0 et 5 %, entre 5 et 10 %, au-delà de 10 %. Ces comparaisons ne contrôlent pas tous les effets de calendrier ou de volatilité.

Avec 5 000 rééchantillonnages circulaires par blocs de 22 séances, en groupant les opérations par séance de décision, l’intervalle descriptif à 95 % de l’écart est de +0,33 à +2,35 points. **Pour le groupe susceptible d’être vendu, la moyenne seule a un intervalle de −0,96 % à +0,81 %.** Un écart entre les deux groupes ne suffit donc pas à établir qu’il est profitable de vendre. Les intervalles ignorent les nombreux essais antérieurs et ne représentent pas une probabilité de réussite future.

Aux quantités historiques et avec des frais de vente de 8 points de base, le maintien des 289 positions a coûté 1 938,79 $ par rapport à une vente à H6. GFI, ZS et TTD en expliquent à eux seuls 1 980,06 $. Ce calcul à quantités fixes ne réinvestit pas le cash libéré. Il serait incorrect d’ajouter ces dollars au capital final. L’écart moyen en pourcentage résiste mieux que l’effet en dollars.

La question rejoint les travaux de [Gârleanu et Pedersen sur la durée de vie des signaux et les coûts](https://nbgarleanu.github.io/DynTrad.pdf) et de [Novy-Marx et Velikov sur les seuils d’achat et de conservation](https://academic.oup.com/rfs/article-abstract/29/1/104/1844518). La règle H5 est une hypothèse propre à Alpha Trade.

## 2. Pertes répétées et profondeur du drawdown

Sur 1 443 séances du 4 janvier 2021 au 1er octobre 2026, 4 000 $ au départ, on ajoute au DD global la profondeur moyenne des 70 pires fenêtres parmi 1 381 fenêtres glissantes de 63 rendements de clôture à clôture. Chaque fenêtre démarre sur son propre capital et mesure sa plus grande perte depuis un sommet interne. Le choix de 63 séances et de 5 % est exploratoire. Les fenêtres se chevauchent et plusieurs peuvent représenter la même crise.

| Profil | Cumul | Annualisé | DD maximal aux clôtures | DD moyen des pires fenêtres |
|---|---:|---:|---:|---:|
| B | +297,35 % | +27,13 % | −39,40 % | −28,67 % |
| B reclassé par espérance | +364,60 % | +30,64 % | −36,80 % | −25,05 % |
| Q051 TOP10 | +201,55 % | +21,18 % | −40,29 % | −31,91 % |
| C sur Q051 | +200,71 % | +21,12 % | −22,43 % | −16,88 % |
| Q051 Vol20 seul | +168,00 % | +18,71 % | −19,40 % | −14,57 % |
| Q051 Vol20 et régime | +162,74 % | +18,30 % | −16,80 % | −14,71 % |
| SPY en prix seuls | +103,56 % | +13,17 % | −25,36 % | −18,80 % |

Les calculs s’inspirent du [Conditional Expected Drawdown de Goldberg et Mahmoud](https://cdar.econ.berkeley.edu/publications/drawdown-practice-theory-and-back-again.html). Les résultats reposent sur des courbes historiques et sur une seule trajectoire de marché. SPY exclut ses dividendes. Les comparaisons futures devraient ajouter un indice dividendes réinvestis et harmoniser les distributions sur les actions. La couverture intraday est partielle et l’univers est rétrospectif.

## 3. Une protection supplémentaire peu convaincante pour B

Une version simplifiée et asymétrique du [ciblage conditionnel de volatilité](https://rpc.cfainstitute.org/research/financial-analysts-journal/2020/0015198x-2020-1790853) réduit de moitié la participation à la performance du portefeuille si sa volatilité sur 20 séances dépasse le 90e centile des 252 mesures précédentes. Une décision à la clôture de J modifie la pondération à la clôture de J+1. La première performance affectée est celle de J+1 à J+2. La fraction en cash rapporte zéro. Coût supplémentaire indicatif de 8 points de base sur chaque changement de pondération. La stratégie d’origine continue à calculer ses propres signaux et sa volatilité.

Sur B, cette règle réduit l’exposition durant 143 séances. Le cumul passe de +297,35 % à +198,26 % et le DD de −39,40 % à −38,51 %. Une réduction constante calibrée a posteriori au même poids moyen donne +268,24 % et −37,44 %. Il s’agit d’un diagnostic sur courbes, sans recalcul des ordres et arrondis. Ce résultat ne justifie pas de poursuivre cette règle sur B.

## 4. Protocole proposé avant tout passage en production

1. Rejouer B à l’identique, puis la seule règle de sortie H6 si le titre sort du TOP179 à H5. Conserver une troisième branche à signal aléatoire comparable pour mesurer le simple effet d’une détention plus courte. Ne jamais prolonger au-delà de H10 ni repousser un stop. Une prédiction manquante conserve la règle d’origine et doit être comptée séparément.
2. Comparer à une règle qui libère autant de capital par hasard, par date si possible. Rejouer les vrais ordres avec les quantités entières, le cash libéré, les frais et les entrées ultérieures. Mesurer aussi la contribution de GFI, ZS et TTD et la sensibilité aux coûts et au capital initial.
3. Étudier séparément la taille des achats sous risque de saut de prix. B compte 115 sorties STOP_GAP. L’écart cumulé brut au-delà de 5 % du prix d’entrée vaut 2 747,80 $. Ce chiffre ne mesure pas un gain récupérable. Une taille réduite coûte aussi des gains. Utiliser uniquement des informations connues à la décision et des prix homogènes. Le risque de franchir le stop est documenté par la [FINRA](https://www.finra.org/sites/default/files/notice_other_file_ref/Regulatory-Notice-16-19.pdf).
4. Comparer les variantes à budget similaire sur rendement net, DD global, moyenne des pires DD trimestriels et durée sous le sommet. Réserver les nouvelles séances au suivi parallèle sans ajustement après chaque perte. Les mêmes années ont servi à de multiples sélections, ce qui expose au [biais de sélection décrit par Bailey et López de Prado](https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf).

[Script reproductible](../../scripts/research/us_drawdown_screen_20261212.py) · [Détail des 808 positions](../../artifacts/research/us_drawdown_screen/20261212-v1/hold5.csv) · [Risques](../../artifacts/research/us_drawdown_screen/20261212-v1/daily_risk.csv) · [Protection synthétique](../../artifacts/research/us_drawdown_screen/20261212-v1/screen.csv) · [Sorties](../../artifacts/research/us_drawdown_screen/20261212-v1/exit_reasons.csv).
