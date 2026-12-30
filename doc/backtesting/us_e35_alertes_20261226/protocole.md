# E35 — Alerte de dégradation des LONG

Protocole avant calcul du 26 décembre 2026. Expérience hors ligne. Les épisodes de 2024 et 2025 et le comportement de B29 sont déjà connus. Aucun réglage à partir des résultats E35. Le calendrier 2021 sert à l’amorçage. Du 3 janvier 2022 au 30 septembre 2026, décision à la clôture t pour l’ouverture suivante. Comparaison sur la même période qu’E34.

## Signal figé

Comparer les cinq dernières clôtures aux vingt précédentes sans recouvrement, avec au moins 80 % des observations dans chaque fenêtre. Une voix par dégradation.

- Volatilité réalisée de SPY sur 20 séances en hausse d’au moins 10 % en relatif.
- Part des actions au-dessus de leur moyenne à 20 séances en baisse d’au moins 10 points.
- Écart type transversal des rendements journaliers en hausse d’au moins 10 % en relatif.
- Part de gagnants LONG B29 après deux séances en baisse d’au moins 10 points. Moyenne par cohorte du soir à poids égal, mesure E11 déjà décalée de deux séances, stop et frais inclus.

Au moins trois voix sur quatre, deux fois sur les trois dernières clôtures. Une voix indisponible s’abstient. Témoins exploratoires, même logique avec une séance contre vingt, dix contre quarante, taux final décalé de onze séances, marché seul (deux sur trois), deux ou quatre voix, et chaque voix seule. Mesurer aussi un retard d’une séance. Aucune variante de secours promue.

## Évaluation fixée

Critère prédictif principal, perte moyenne des paniers théoriques B29 des dix dates de signal t à t+9. Au moins huit paniers complets, fenêtre entière arrivée à échéance à t+20, même si des stops sont intervenus avant. Fausse alerte si cette moyenne est positive ou nulle. Mesurer aussi le résultat du compte E26 sur vingt séances, la couverture des pertes, le nombre de réductions réellement proposées et les débuts de séquences d’alerte. Examiner les replis distincts d’E26 de 10 % ou plus en clôture jusqu’au retour au sommet. Une alerte précoce doit être active au moins une fois dans les dix séances strictement avant le sommet. Donner aussi le premier signal du sommet au creux. Repère déjà connu du 26 novembre 2024 au 8 avril 2025, puis février 2025. Les dates des replis n’interviennent jamais dans la décision.

Capital de départ 100 000 USD en 2021, pilote B29 inchangé. Diviser par deux les montants des nouveaux achats E26 les jours d’alerte, sans liquidation anticipée. Frais de 8 et 18 points de base par côté. Refaire le calcul sur E33 simple et B29 comme contrôles. Comparer à 199 rotations circulaires aléatoires sans remise du calendrier des alertes (graine 35035). Ces décalages servent uniquement au diagnostic. Estimer les intervalles percentiles à 95 % par 5 000 rééchantillonnages circulaires de blocs de 40 séances appariées, pour l’écart de fréquence des pertes et l’écart moyen de rendement quotidien du portefeuille. Vérifier la sensibilité à 20 et 60 séances.

Pour envisager un suivi ultérieur, exiger ensemble une alerte précoce autour du repère de novembre, un intervalle principal de surfréquence des pertes strictement positif, et aux deux tarifs un meilleur capital qu’E26, un recul maximal intrajournalier réduit, une moindre perte sur la fenêtre connue et un capital supérieur au 95e centile des rotations. Même en cas de réussite, il faudrait des données inédites. Ni ordre, ni modification du pilote, ni activation.
