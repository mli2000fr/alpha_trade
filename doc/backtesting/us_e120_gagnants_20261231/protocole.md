# E120 · Protocole avant calcul

Question issue d’[E119](../us_e119_trajectoires_20261231/README.md) : certaines caractéristiques disponibles avant l’ouverture permettent-elles de reconnaître les grands gagnants parmi les achats réduits par E116-A ? Diagnostic uniquement. Aucun apprentissage ni ajustement des seuils.

## Population et mesure

Reprendre les 602 propositions des 406 jours de demi-budget entre 2021 et 2026. Pour chaque jour, rejouer à plein budget toutes les propositions de cette seule ouverture depuis le même état du compte à 5 000 $ que dans E119. Conserver les protections et la suite des signaux. Rapprocher les soldes de clôture avec les simulations d’E119. Distinguer les propositions, les achats exécutés à plein budget et les achats exécutés à demi-budget.

Mesure principale sur les achats exécutés à plein budget. Un grand gagnant rapporte au moins 10 % net du montant initial acheté, deux fois la distance du stop de 5 %. Mesurer aussi la proportion de pertes et le rendement net moyen par achat. Affecter à chaque proposition la différence de gain net entre plein et demi-budget, zéro pour un ordre absent. Diviser cette différence par le capital de la veille. Ce résultat porte sur les positions du jour et n’inclut pas les autres mouvements du compte. Il ne se cumule pas en rendement d’une nouvelle stratégie.

## Mesures arrêtées à la clôture J

- A · Force relative. Le rendement quotidien moyen du titre moins celui du SPY sur les cinq dernières séances est positif et supérieur à celui des vingt précédentes.
- B · Prix et volumes. Le rendement quotidien moyen récent est positif et supérieur à celui des vingt séances précédentes. Le volume moyen sur les cinq dernières séances dépasse celui des vingt précédentes. Corriger les divisions d’actions dans chaque fenêtre.
- C · Scores. Comparer J à la dernière observation commune du même titre parmi les cinq séances précédentes, dans le même millésime et avec les mêmes modèles Oracle et Per Symbol. Exiger une amélioration du rang Oracle et une hausse de la probabilité LONG. Ne pas imputer les scores absents du classement archivé.
- D · Plus hauts. D1 compare la clôture à 95 % du plus haut des 252 séances précédentes. D2 signale une clôture strictement supérieure au plus haut des vingt séances précédentes. Exclure J des résistances. La référence annuelle est limitée à l’historique disponible sur une année de bourse.

Pour chaque indicateur, comparer les achats signalés aux autres achats mesurables. Publier couverture, effectifs, grands gagnants, pertes et rendements. Mesurer l’écart de fréquence des grands gagnants et son intervalle descriptif à 95 % sur 5 000 tirages de blocs circulaires de vingt séances du calendrier complet, graine 120. Comparer les années d’entrée, retirer chaque année à tour de rôle puis les trois journées déjà repérées dans E119 (28 avril, 2 et 9 juin 2026). Les cinq comparaisons sont exploratoires. Aucune combinaison ni promotion automatique en portefeuille.
