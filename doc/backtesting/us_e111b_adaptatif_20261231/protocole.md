# E111-B · Règles fixées avant le rejeu

L’expérience est rétrospective. E111-A et les résultats des classements fixes sur cette période sont déjà connus. Aucun paramètre ne sera optimisé sur les résultats de B.

## Calendrier et témoins

Du 4 janvier 2021 au 30 décembre 2026, 5 000 $ par compte autonome, sans remise à zéro annuelle. Arrêt des signaux le 16 octobre 2026 faute de couverture Oracle suffisante, puis sorties normales. Les trois pilotes fixes Top 10 LONG, rangs LONG et Oracle combinés, B5 avec pente à cinq séances, prévoient tous à J+1. Vérifier leurs courbes sur les contrôles déjà publiés. Les pilotes théoriques continuent à observer les trois sélections en permanence. Toutes les variantes ont leur propre trésorerie, leurs propres positions, protections mixtes et ordres. Aucun achat rétroactif des lignes d’un pilote.

Chaque jour, mesurer la moyenne équipondérée par titre, puis par séance, des rendements théoriques nets de chaque sélection, sur les 20 dernières séances d’échéances. Appliquer le délai de onze séances d’E111-A même si le stop survient avant. Ne compter que les journées complètes, avec au moins dix observations journalières. Réutiliser les résultats théoriques d’E111-A jusqu’au 30 septembre inclus. Appliquer le délai sur le calendrier boursier complet, y compris en octobre. Les pilotes et les scores de classement sont les mêmes pour tous les niveaux de frais.

## Règles d’achat

- **B1** choisit tous les 20 jours de Bourse le pilote dont le rendement moyen est le plus élevé. Grille ancrée à la première séance de 2024, prolongée vers le passé. En cas d’égalité, priorité au Top 10 puis aux rangs combinés, puis à B5. Commencer au Top 10, conserver le choix si l’historique est insuffisant.
- **B2** combine quotidiennement les propositions Top 10 et B5. Le poids de B5 est la proportion des séances renseignées où sa sélection a battu le Top 10 parmi les vingt dernières échéances. Une égalité vaut une demi-victoire. Le poids du Top 10 est le complément. Repli à 50/50 si l’historique est insuffisant. Ce choix mesure la fréquence de l’avantage et limite l’effet d’un gain isolé.
- **B3** reprend les propositions du Top 10 et réduit de moitié les nouveaux budgets si les trois moyennes sont strictement négatives à la clôture du signal. Aucune réduction si l’information est insuffisante.
- **B4** applique la même réduction quotidienne aux propositions combinées de B2.
- **Mix fixe** utilise 50/50 chaque jour pour distinguer l’effet du mélange de celui de l’adaptation des poids.

Pour les mélanges, additionner les budgets pondérés du même titre, puis privilégier les poids les plus élevés. À égalité, garder l’ordre du Top 10 puis de B5. Si les deux propositions sont identiques, garder leur ordre. Le poids d’un pilote sans proposition reste en espèces. Les positions déjà détenues suivent le moteur existant, même lors d’un changement de pilote. Ni rotation forcée ni réinvestissement des sommes libérées par la réduction.

## Comparaisons

Utiliser le moteur du backtest des 30 comptes avec cinq places, actions entières, plafond de 20 % à l’entrée, minimum de 50 $, stop initial de 5 %, échéance de dix séances et protection mixte commune. Exécution sur les bandes à cinq minutes disponibles et à défaut en journalier. Frais principaux de 0,08 % par côté. Refaire le test à 0,18 %, en journalier seul, et avec de nouveaux comptes et pilotes au début de 2024 puis de 2026. Pour les départs tardifs, conserver les indicateurs historiques déjà connus. Décaler aussi la grille de B1 de 1 à 19 séances, sans retenir le meilleur départ.

Comparer les soldes nets, les replis maximaux aux clôtures, l’exposition, les frais et les rendements annuels. Contrastes principaux B1 et B3 contre Top 10, B2 contre Mix fixe, B4 contre B2. Décomposer les économies de pertes et gains manqués sur les positions communes de B3 et B4 en les distinguant des effets de parcours. Aucun déploiement, sélection automatique ou changement des journaux prospectifs.

## Complément exploratoire décidé après le premier calcul

Comme les deux variantes de réduction gardent plus de liquidités, ajouter deux témoins qui engagent systématiquement 75 % du montant proposé par le Top 10 ou B2. Ce facteur simple approche le budget moyen de la règle de réduction observée sur la période. Ces témoins ne garantissent pas la même exposition et ne font pas partie des quatre variantes initiales. Aucun réglage supplémentaire.
