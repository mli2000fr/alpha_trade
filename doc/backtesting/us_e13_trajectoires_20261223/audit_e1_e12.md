# Quelles expériences utilisaient déjà plusieurs séances ?

**Oui, l’historique était déjà utilisé.** La distinction importante est ce qu’on garde du chemin. Un rendement sur dix jours indique où le titre est arrivé. Une moyenne mobile ou une volatilité exploite les observations intermédiaires. Leurs variations donnent le sens d’évolution. Une série ordonnée conserve aussi la date relative de chaque baisse, reprise et variation de volume.

Par exemple, deux titres peuvent passer de 100 à 104. Le premier a suivi 100 → 96 → 98 → 101 → 104 et le second 100 → 108 → 110 → 107 → 104. Le gain total est identique. Le premier remonte et le second vient de céder du terrain. Une autre question consiste à vérifier si cette différence aide à prévoir le prochain résultat, ce qui exige un test historique.

## Lecture du code

Les fenêtres ci-dessous concernent le signal et les règles qui utilisent des données passées. La durée de détention, le nombre de candidats et la durée d’apprentissage sont des notions distinctes.

| Expérience | Information sur plusieurs séances | Limite de l’expérience |
|---|---|---|
| [E1](../../../scripts/research/us_e1_b29.py) | Les variantes de B29 et le pilote héritent des indicateurs de durée variable. [Les entrées communes](../../../scripts/research/us_e1_inputs.py) transmettent notamment 60 rendements passés et [le risque du pilote](../../../backtesting/winner_pilot_data.py) utilise plusieurs fenêtres dont 20 séances. | Le test départage des candidats à égalité par consensus. Il ne fait pas varier la longueur de leur historique. |
| [E2](../../../scripts/research/us_e2_capacity.py) | Même moteur et historique des positions déjà détenues, ancienneté, exclusions et historique de risque. | La question porte sur la place à libérer pour le nouvel entrant. |
| [E3](../../../scripts/research/us_e3_tails.py) | Rendements à 5 et 20 séances, volatilité, baisses à l’ouverture, creux, recul depuis le sommet et volume relatif à sa médiane sur 20 séances. | Les résumés décrivent la trajectoire, mais ne conservent pas chaque journée. |
| [E4](../../../scripts/research/us_e4_rebound.py) | Volatilité implicite sur trois séances, repli sur cinq séances face au secteur et volatilité réalisée sur vingt. | Le classement combine des résumés de durées différentes. |
| [E5](../../../scripts/research/us_e5_iv_spread.py) | Évolution de l’écart de volatilité implicite entre options d’achat et de vente sur les mêmes contrats pendant trois séances, associée au repli à cinq séances. | Véritable variation temporelle sur un horizon court. |
| [E6](../../../scripts/research/us_e6_replay.py) | Réutilise les trajectoires courtes de volatilité implicite et de repli, ainsi que les signaux B29. | Compare la complémentarité et l’allocation entre détecteurs. |
| [E7](../../../scripts/research/us_e7_calibration.py) | Score B29 déjà historique et calibration sur les résultats passés arrivés à échéance. | Le recalibrage agit sur le score. La volatilité à 20 jours sert notamment aux comparaisons témoins. |
| [E8](../../../scripts/research/us_e8_collectif.py) | Rendements à 5 et 20 séances, risque et volumes sur 20, participation au-dessus de la moyenne à 50 et variations des indicateurs collectifs sur cinq séances. | Information temporelle individuelle résumée et évolution collective. |
| [E9](../../../scripts/research/us_e9_hierarchy.py) | Les [29 variables](../../../modelFactory/oracle_path/directional_features.py) couvrent entre autres 5, 10, 20, 50, 60 et 120 séances, des pentes et des variations à cinq séances. | Compare apprentissage commun, individuel et hiérarchique. Les corrections locales utilisent trois indicateurs. |
| [E10](../../../scripts/research/us_e10_suivi.py) | Moyenne sur les 20 dernières séances d’échéance, avec au moins 12 mesures et un retard de 11 séances. | La trajectoire suivie est celle des résultats du modèle. |
| [E11](../../../scripts/research/us_e11_early.py) | Observe les paniers à J+1, J+2, J+3, J+5 et J+10, puis les moyennes d’E10. | Plusieurs générations de paniers sont observées simultanément, après leur signal. |
| [E12](../../../scripts/research/us_e12_regimes.py) | Niveaux du marché et variations à 5, 10 et 20 séances, moyennes à 20 et 50, corrélation et volatilité à 20. | Compare explicitement les niveaux et leurs variations au niveau du marché. La réduction est commune à toutes les actions de la séance. |

## Ce qu’ajoute E13

E13 applique la comparaison au titre individuel qui peut être acheté. Pour chaque horizon, le jour courant et les statistiques de la fenêtre sont identiques dans les deux versions. La seconde reçoit aussi l’ordre des journées précédentes. Les horizons de 5, 10, 20 et 60 séances ont été retenus comme points de comparaison. Le résultat principal leur donne le même poids.

La variante « jour seul » concerne le nouveau modèle de risque. Le portefeuille conserve dans tous les cas les informations historiques déjà utilisées par Oracle, B29 et le pilote. L’expérience mesure donc la valeur ajoutée d’un complément au système existant.
