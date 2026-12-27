# E47 — La baisse du SPY perd-elle de la vitesse ?

Protocole du 27 décembre 2026 établi avant le calcul des signaux E47. L’avantage historique du rétablissement systématique pendant les baisses et les seize grands gains d’E44 sont connus. Étude rétrospective locale, sans mise en service.

## Décision à la clôture

Conserver l’univers, les 807 propositions et le calendrier E46. À chaque clôture T en marché très dégradé E44 avec rendement du SPY strictement négatif sur les trois dernières séances, comparer deux rendements sans chevauchement. Le premier va de T−6 à T−3 et le second de T−3 à T. Utiliser les clôtures du SPY. Le montant s’applique uniquement à un nouvel achat à l’ouverture suivante. Aucun titre de remplacement ni changement de sortie.

- **Baisse qui accélère ou ne ralentit pas** — Si le rendement récent est inférieur ou égal au précédent, garder E44. Cela inclut les nouvelles baisses après une hausse.
- **Ralentissement** — Si le rendement récent est supérieur au précédent et que la dernière séance reste négative, rétablir la moitié de la différence entre les budgets E44 et E43.
- **Début de stabilisation** — Si le rendement récent est supérieur au précédent et que la dernière séance est stable ou positive, rétablir tout le budget E43. Cette définition ne prétend pas identifier un point bas.

Garder E44 partout ailleurs. Le signal est commun à toutes les propositions de la séance, sans mémoire du niveau choisi hier. Le scénario progressif est le seul candidat principal.

## Contrôles descriptifs

Conserver B29, E42, E43, E44, E45, E46, la bascule simple E43/E42 et le rétablissement total sur toute la zone de baisse d’E46. Ajouter les variantes suivantes sur cette même zone.

- Rétablir systématiquement la moitié de l’écart.
- Dès le ralentissement, rétablir soit la moitié, soit la totalité de l’écart, indépendamment de la dernière journée.
- Rétablir la totalité uniquement lors d’un début de stabilisation.
- Utiliser uniquement le signe de la dernière journée pour revenir à E43.
- Vérifier la sensibilité de la règle progressive à des blocs de deux ou cinq séances. Seul le calcul de la vitesse change. L’admissibilité reste le recul sur trois séances.

## Évaluation

Reprendre les [fenêtres et critères d’E45](../us_e45_rebond_20261227/protocole.md) et les contrôles d’exécution d’[E46](../us_e46_resistance_20261227/protocole.md). Rejouer les comptes autonomes à 0,08 % et 0,18 % par côté. Mesurer les gains d’au moins 15 % nets sur le montant initial des lots E44, les pertes et les écarts de résultat réalisés, en distinguant absences d’achat et positions ouvertes.

Sur la période principale, supprimer le relèvement de chaque date à tour de rôle. Permuter 99 fois les trois niveaux de relèvement entre dates de proposition admissibles de même année, graine 47047. Conserver un niveau unique pour tous les titres d’une même date. Le nombre de titres concernés peut varier.

Exiger aux deux tarifs un capital final supérieur à E44 et à la bascule, un recul maximal au plus égal à celui d’E42, un rendement pendant la baisse ciblée au moins égal à celui d’E44 moins 0,5 point et une amélioration sur le rebond de 60 séances et sur le cycle complet face à E44. À 0,08 %, exiger aussi 95 % des gains des grands gagnants de B29, une majorité stricte des 15 fenêtres de quatre trimestres face à chacun des deux témoins et des écarts journaliers positifs significatifs face aux deux. Utiliser 10 000 tirages appariés par blocs de 20 séances, correction de Holm à 5 %, sensibilités 10 et 40. Aucun changement de règle après lecture des résultats.
