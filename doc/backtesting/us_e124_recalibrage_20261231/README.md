# E124 · Recalibrer la confiance de Per Symbol chaque soir

**Le recalibrage réduit l’erreur des probabilités brutes de 17,1 %. Une simple fréquence historique de gain fait aussi bien.** La trajectoire ne donne pas de gain de classement démontré. L’alerte fondée sur les résultats échus réagit trop tard lors du décrochage de 2024–2025 et reste active pendant le rebond. Conserver les règles actuelles, sans ajouter de portefeuille ni modifier E110.

![Probabilités, réalisation et alerte quotidienne](suivi.png)

## Échantillon et chronologie

Le [protocole](protocole.md) a été fixé avant le calcul des variantes. Les données proviennent d’[E123](../us_e123_probabilites_20261231/README.md). Le filtre initial conserve les titres Oracle dont le score LONG brut dépasse 50 % et dont l’AUC historique est au moins égale à 0,50. L’étude mesure la fiabilité **après** ce filtre. Réappliquer le seuil de 50 % aux scores corrigés changerait la population et demanderait une autre expérience.

Sur 19 028 signaux de janvier 2021 à septembre 2026, 621 servent uniquement à initialiser le suivi. Du 20 juillet 2021 au 30 septembre 2026, il reste 18 407 prévisions sur 1 291 dates, dont **18 384 résultats connus sur 484 titres**. Les 23 résultats manquants sont exclus des mesures par signal et des ajustements. Les 1 306 séances de suivi comprennent 15 jours sans candidat. Les 12 dates avec au moins un rendement manquant parmi les sélections ont été retirées des trois classements, après sélection.

À la clôture J, le résultat le plus récent utilisable vient de J−11. Même en cas de stop précoce, chaque signal attend onze séances. Le modèle vise un rendement net positif avec entrée à l’ouverture suivante, stop de 5 %, frais de 0,08 % par côté et sortie au plus tard à l’ouverture J+11. Les périodes d’évaluation se chevauchent. Ces mesures ne sont pas des gains cumulés de portefeuille.

## A et B · Quelle confiance accorder au score ?

6 534 signaux sur 18 384 finissent en gain, soit **35,54 %**. Le score de Brier mesure la moyenne des erreurs au carré entre probabilité et résultat, codé 1 pour un gain et 0 sinon. Une valeur plus faible indique une meilleure prévision. La proximité des seules moyennes peut être trompeuse.

| Prévision | Moyenne annoncée | Brier |
|:--|--:|--:|
| Per Symbol brut | 57,34 % | 0,27941 |
| Fréquence cumulée des résultats échus | 34,10 % | **0,23016** |
| Fréquence sur 126 séances | 36,37 % | 0,23136 |
| Fréquence sur 20 séances | 35,38 % | 0,23890 |
| B · Recalibrage du score sur 126 séances | 36,37 % | 0,23176 |
| D · Recalibrage avec trajectoire | 36,33 % | 0,23185 |

Chaque régression logistique utilise ensemble les titres admissibles des 126 dernières séances échues. B diminue le Brier du score brut de 0,04765, avec un intervalle descriptif à 95 % de −0,06218 à −0,03256 pour B moins le brut. Mais B fait légèrement moins bien que la fréquence sur 126 séances les six années étudiées. L’écart global de +0,00040 [−0,00014 à +0,00098] reste incertain. La fréquence cumulée obtient le meilleur résultat global sans avantage clair sur la fenêtre de 126 séances. La fenêtre de 20 séances amplifie les fluctuations et fait moins bien de 0,00754 [0,00104 à 0,01451].

## C · L’alerte aurait-elle protégé le portefeuille ?

L’alerte compare le taux de gain des 20 séances échues aux 106 précédentes. Elle débute avec un retard de 10 points ou plus et prend fin à 5 points ou moins. Les 25 séances où les effectifs sont insuffisants conservent l’état précédent, ici normal. Les dates suivantes sont celles de la décision à la clôture.

| Décision | Derniers signaux utilisables | 20 séances | 106 précédentes | État |
|:--|:--|--:|--:|:--|
| 30 déc. 2024 | 12 déc. 2024 | 28,18 % | 38,33 % | Alerte |
| 24 janv. 2025 | 7 janv. 2025 | 32,21 % | 36,51 % | Normal |
| 26 févr. 2025 | 10 févr. 2025 | 27,65 % | 38,59 % | Alerte |
| 6 mai 2025 | 21 avril 2025 | 24,17 % | 28,83 % | Normal |

Le recul amorcé en octobre 2024 déclenche l’alerte seulement fin décembre. En février 2025, B annonce encore 37,38 % pour 13,04 % de gains, avec seulement trois jours d’alerte. En avril, B tombe à 28,57 % pour 44,49 % de gains. Parmi les paniers bruts des jours d’alerte, une demi-exposition atténue la perte moyenne de mars de −1,75 % à −0,88 %, puis réduit le gain moyen d’avril de +4,25 % à +2,13 %. L’alerte couvre les 21 séances de chacun de ces deux mois.

Sur 19 épisodes, dont le dernier encore ouvert au 30 septembre 2026, 12 présentent une moyenne négative. Leur durée et la taille des mouvements varient. Sur les 328 paniers complets en alerte, le rendement brut moyen reste positif à +0,243 %, contre +0,339 % sur les 951 autres. Sur l’ensemble des signaux admissibles, la fréquence de gain est même proche dans les deux états, 35,59 % en alerte contre 35,52 % hors alerte. L’alerte décrit le passé récent sans séparer efficacement les gains futurs des pertes.

## D · La trajectoire améliore-t-elle les achats ?

D ajoute la moyenne des cinq dernières probabilités moins celle des vingt précédentes du même millésime. L’écart est mis à zéro faute d’historique pour 1 596 signaux évalués. Le Brier de D moins B est de +0,00009 [−0,00042 à +0,00060]. Sur les 16 788 historiques complets, cet écart reste à +0,00005. Avec les trajectoires entièrement reconstruites par E112, il est de +0,00009. Ces contrôles ne montrent pas d’avantage robuste.

Chaque panier contient au plus dix titres, équipondérés. B ne change l’ordre que si la pente ajustée est négative, ce qui arrive sur 406 dates avec candidats. Lorsque tous tiennent dans le panier, leur ordre est sans effet. B modifie la composition de 102 paniers complets par rapport au brut. D la modifie 539 fois par rapport à B.

| Année du signal | Paniers | Classement brut | B | D | Brut à 50 % en alerte |
|:--|--:|--:|--:|--:|--:|
| 2021 partielle | 116 | −1,432 % | −1,432 % | −1,432 % | −1,217 % |
| 2022 | 251 | −0,048 % | −0,077 % | −0,051 % | +0,009 % |
| 2023 | 235 | +0,754 % | +0,754 % | +0,754 % | +0,875 % |
| 2024 | 242 | +0,690 % | +0,704 % | +0,732 % | +0,481 % |
| 2025 | 250 | +0,780 % | +0,780 % | +0,711 % | +0,589 % |
| 2026 partielle | 185 | +0,220 % | +0,220 % | +0,228 % | +0,170 % |
| **Ensemble** | **1 279** | **+0,314 %** | **+0,311 %** | **+0,309 %** | **+0,283 %** |

Le rendement moyen de D moins B est de −0,002 point [−0,078 à +0,072]. La demi-exposition conserve le solde en liquidités sans rémunération. Elle améliore la moyenne de 2021 à 2023 et la dégrade de 2024 à 2026. Son effet global atteint −0,031 point [−0,195 à +0,111]. Les intervalles proviennent de 5 000 rééchantillonnages appariés par blocs de 20 séances. Ils décrivent les écarts historiques, sans valider une stratégie pour le futur.

## Reproduction et données

Depuis la racine du dépôt avec les archives E123 disponibles, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e124_recalibrage
.\.venv\Scripts\python.exe -m pytest -o addopts= -q tests/test_us_e124_recalibrage.py
```

[Suivi quotidien](suivi.csv) · [Signaux](signaux.csv) · [Fiabilité annuelle](fiabilite.csv) · [Mois de décision](mensuel.csv) · [Épisodes](alertes.csv) · [Régimes](regimes.csv) · [Paniers](paniers.csv) · [Rendements](rendements.csv) · [Intervalles](intervalles.csv) · [Empreintes](manifest.json)

Les CSV expriment les proportions en fractions décimales. Dans les fichiers, `p` désigne le score brut, `calibre` la variante B, `traj` la variante D et `recalcul` son contrôle E112. Les rendements sont nets des frais du scénario. Le fichier quotidien des signaux contient aussi les résultats futurs pour l’audit. Le calcul du jour utilise seulement les résultats échus.
