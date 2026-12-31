# E11 — Détection précoce des pertes LONG

Protocole avant calcul sur un historique déjà exploré. Recherche locale, sans automatisation. Chaque clôture t précède l’achat à l’ouverture suivante.

## Prévision

L’événement à prévoir est une moyenne nette négative sur les cinq paniers de signaux B29 de t à t+4, à poids égal par date, au moins trois paniers complets. Le dernier arrive à échéance à l’ouverture t+15. Exclure les fenêtres encore ouvertes, même si les premiers titres sont déjà sortis. Reprendre les rendements E10 à 8 points de base par côté. Les séances se chevauchent et ne sont pas indépendantes.

Reconstruire à t les paniers archivés à t−h sans filtrer sur leur résultat final. Entrée à l’ouverture suivante, arrêt au premier plus bas touchant −5 %, sortie au moindre de l’ouverture et du seuil, sinon valeur à la clôture t. Conserver les sorties anticipées dans les moyennes, traiter les divisions connues comme dans le pilote, déduire les frais aller-retour. Toutes les lignes de la sélection sont requises, au moins 162 sur 179 pour Oracle. Une sélection vide donne des mesures absentes.

- J+1, écart d’ouverture face à la clôture de décision et rendement net.
- J+2, proportion stoppée et proportion en gain.
- J+3, rendement, variation depuis J+1 et part de toute la sélection en perte aux deux dates.
- J+5, rendement, écarts à Oracle et à SPY acheté sur le même intervalle sans stop.
- J+10, rendement et part stoppée.
- J+11, sept moyennes retardées sur 20 séances d’E10.

Modèle principal E11 avec tous ces indicateurs. Comparer à trois modèles secondaires limités à J+1–3, à J+1–10 ou aux seules mesures échues, ainsi qu’à la fréquence historique. Régression logistique L2, C=0,01, sans ajustement des classes, médianes et standardisation calculées sur l’apprentissage seul. Chaque début d’année de 2022 à 2026, réapprendre sur les dates de 2021 à l’année précédente dont les cinq échéances précèdent strictement la nouvelle année. Aucune optimisation des seuils. Réduire les nouvelles cibles à 85 %, 70 % et 50 % à partir des 65e, 90e et 98e centiles des probabilités d’apprentissage. Sans aucune mesure disponible, conserver 100 %. Mesurer l’erreur quadratique de probabilité (Brier), l’AUC, la fréquence des alertes, les pertes évitées et les gains abandonnés sur panier théorique.

## Comparaisons et décision

Comparer les premières alertes sur les mêmes épisodes rétrospectifs qu’E10, hors bords censurés. Distinguer les alertes déjà actives et les absences. Comparer les délais sur épisodes communs, le taux de paniers gagnants sous alerte et les deux premiers trimestres 2025.

Rejouer les comptes de 4 000 USD avec préparation commune en 2021, ordres de janvier 2022 au 1er octobre 2026, pilote P2 brut + P4, cinq places, quantités entières, protection mixte inchangée. Vérifier les courbes E1 et E10 aux deux coûts (8 et 18 pb par côté). Rejouer aussi les trois modèles secondaires. Pour E11 seul, ajouter un coefficient constant de même moyenne et 100 décalages circulaires selon E10. Ces contrôles utilisent le calendrier complet uniquement pour comparaison.

Retenir E11 seulement si le Brier bat la fréquence historique et le modèle à échéance, si le délai médian apparié s’améliore sans manquer davantage d’épisodes, et si aux deux coûts le rendement dépasse B29, E10 et le contrôle constant, avec un recul intrajournalier maximal au moins aussi bon que B29, moins de cinq décalages au moins aussi rémunérateurs et une supériorité statistique contre B29. Bootstrap circulaire E7 des écarts de rendements quotidiens, 10 000 réplications, blocs de 20 séances, sensibilités 10 et 40, Holm à 5 % sur les deux coûts. Les variantes secondaires restent descriptives. Aucune activation.
