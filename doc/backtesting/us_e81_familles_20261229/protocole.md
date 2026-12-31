# E81 · Apprendre par familles de titres

Plan fixé avant les entraînements et les simulations. Périmètre de recherche local, sans changement du batch, des comptes ou des modèles actifs. L’échantillon E49 a déjà servi, notamment dans [E80](../us_e80_mutualisation_20261229/README.md).

## Former les groupes

Sur les 1 788 titres, utiliser uniquement les exemples E80 dont l’issue est connue avant 2026. Former six groupes par k-means avec 30 initialisations et une graine fixe de 81. Ce nombre est un compromis fixé a priori pour conserver des centaines de titres par groupe en moyenne. Chaque titre pèse une fois. Borner chaque caractéristique aux centiles 1 et 99 puis centrer et réduire.

Retenir la volatilité médiane à 20 séances, la dispersion des rendements à 60 séances, la sensibilité des rendements à cinq séances aux variations de SPY, l’écart moyen face au marché lorsque SPY perd au moins 2 % en cinq séances, la fréquence des hausses d’au moins 10 % sur cinq séances, le 95e centile du rendement à cinq séances, et les fréquences de gain net après une baisse ou une hausse du titre de 5 % sur cinq séances. Lisser les deux fréquences avec vingt observations au taux de réussite du titre. Ces profils servent à choisir le modèle. Aucun rendement de 2026 ne détermine l’appartenance d’un titre.

## Comparaisons

- A reprend Per Symbol E49. B reprend le modèle commun E80-B et sert de référence principale pour isoler l’effet du découpage.
- C entraîne un LightGBM par famille avec les mêmes 29 variables et réglages que B, puis classe les probabilités ensemble.
- D fait la moyenne à parts égales des rangs centiles de B et de C pour amortir les différences de niveau entre modèles.
- E applique la méthode de C après permutation aléatoire des affectations entre titres avec une graine de 81. Les tailles en titres sont inchangées. Ce témoin unique mesure la sensibilité au simple fractionnement des données.
- F reprend la combinaison simple E62-F des rangs Oracle et Per Symbol.

Conserver les listes admissibles d’E80 et le quota de A. Égalités départagées par le rang Oracle puis le symbole. Rejouer le même pilote et les mêmes scénarios sur 198 séances avec 100 000 $, cinq places et deux frais par côté de 0,08 % et 0,18 %. Reprise du compte A et départ en espèces le 18 juin, quinze fenêtres de quarante séances décalées de sept séances, retrait des trois plus grands gagnants de A. Conserver les cours disponibles et mesurer les substitutions journalières.

Pour envisager un suivi de C ou D, exiger aux deux tarifs de battre A et B sur le parcours complet, les deux départs de juin et le retrait, sans plus d’un point de recul maximal supplémentaire sur les trois parcours principaux et avec au moins huit victoires sur quinze fenêtres face à chaque référence. Vérifier également si C améliore l’AUC moyenne quotidienne face à B et E. Ces contrôles ne prouvent pas la généralisation des résultats.
