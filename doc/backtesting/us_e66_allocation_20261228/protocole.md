# E66 · Quand réduire les nouveaux achats ?

Protocole du 28 décembre 2026 établi avant les calculs. Conserver les cinq places, les mêmes propositions du pilote, leur ordre, P2, P4 et la protection mixte. Ajuster seulement le montant des nouveaux achats. Les liquidités libérées restent disponibles, sans ajout de titres. Sélection principale E64-B5 du lot E49, compléments E64-A, C5 et D5. Comparer à part l’ancien lot B29 sur ses propres propositions. Aucune activation.

## Sept règles

Les niveaux 0, 1, 2 et 3 conservent 100 %, 75 %, 50 % et 25 % de la proposition avant application de la protection mixte. Les seuils de cette expérience sont des hypothèses fixées à l’avance. Les indicateurs sont arrêtés à la clôture du signal. L’ouverture suivante sert au contrôle des prix et à l’exécution.

- A · Montant habituel.
- B · 75 % en permanence, comme E65-F.
- C · Rang Oracle individuel sur cinq séances. Calculer par régression linéaire les places perdues par séance. Niveau 0 en cas de stabilité ou progrès, 1 pour une baisse de moins de 5 places par séance, 2 à partir de 5, 3 à partir de 10. Les deux lots utilisent les 179 premiers rangs observés. Exiger le point courant, au moins trois rangs et une fenêtre de cinq séances, sans remplir les absences. Information insuffisante au niveau 0.
- D · Régime de fiabilité Per Symbol E60 recalculé pour E49 par E61, et régime E60 d’origine pour B29. Normal au niveau 0, dégradé au niveau 1, inversé au niveau 2 puis 3 à la cinquième séance inversée consécutive. Utiliser uniquement le régime déjà disponible au signal.
- E · Performance du compte simulé sur dix séances achevées. Niveaux 1, 2 et 3 à partir de pertes de 2 %, 5 % et 8 %. Niveau 0 avant dix séances ou pour une perte inférieure à 2 %. Chaque compte utilise sa propre courbe.
- F · Marché américain mesuré par SPY. Ajouter un niveau pour chacun des constats suivants, rendement sur cinq séances négatif, dernière clôture sous sa moyenne sur vingt séances, recul d’au moins 5 % depuis le plus haut des soixante dernières clôtures. Sans soixante clôtures, niveau 0.
- G · Moyenne des quatre niveaux C à F, arrondie au plus proche avec les demis vers le haut. La composante portefeuille suit le compte G.

## Comparaisons

Reproduire A et B d’après E65-A et E65-F pour les quatre listes sur les 150 parcours chacune. Comparer 198 séances du 5 janvier au 16 octobre 2026, puis deux redémarrages de 114 et 84 séances à 100 000 USD. Frais de 0,08 % puis 0,18 % par côté. À 0,08 %, reprendre 25 départs différents à date finale commune et 75 puis 45 fenêtres de 40 séances. Au redémarrage, réinitialiser le pilote et le portefeuille. Les données de marché et de fiabilité déjà connues restent disponibles.

Reproduire les courbes historiques B29 et 75 % d’E59 aux deux tarifs avec les exclusions SATS et EXPI. Comparer le parcours complet, la variation entre clôtures du 27 novembre 2024 au 8 avril 2025, son point intermédiaire au 28 février et un redémarrage en liquidités à la clôture du 27 novembre avec les propositions historiques. Les deux générations de modèles restent séparées.

Sur les parcours principaux, pour chaque règle dynamique comparer aussi à un facteur constant égal à la moyenne des facteurs pondérée par les poids proposés, avant protection mixte. Cette moyenne connue après observation sert uniquement au diagnostic du calendrier des réductions. Elle ne garantit pas une exposition exécutée identique.

Pour retenir une règle dynamique en vue d’un suivi, exiger sur la sélection principale aux deux tarifs un moindre recul maximal que A, au moins 75 % du gain de A sur le parcours continu et un meilleur solde que B ainsi que le contrôle constant correspondant. Exiger aussi une amélioration face à A au départ de juin et sur la baisse historique B29, aux deux tarifs. À 0,08 %, exiger une majorité de reculs maximaux réduits sur les 25 départs et de soldes supérieurs à A sur les 45 fenêtres de la seconde période. Les périodes ont déjà été étudiées et les fenêtres se chevauchent. Ces critères ne valident pas une intégration dans le batch.
