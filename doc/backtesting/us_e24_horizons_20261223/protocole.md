# E24 — Sélection LONG sur plusieurs horizons

Protocole avant apprentissage. Simulation rétrospective sur les archives locales. La baisse de fin 2024 à début 2025 et les résultats antérieurs sont connus. Adapter les horizons et pondérations de la section 3.5 de [Trading-R1](https://arxiv.org/pdf/2509.11420#page=9) aux rendements exécutables de B29. Aucun LLM, aucune inférence externe et aucun apprentissage par renforcement.

## Données et cibles

Signal à la clôture T, achat à l’ouverture suivante. Mutualiser les exemples Oracle disposant d’un score LONG dans E14, sans identifiant de titre ni aucune variable LONG dans le nouveau modèle. Conserver les scores et rangs Oracle. Comparer les trajectoires E14 sur 5, 10, 20 et 60 séances au témoin des seules variables du jour. Utiliser les paramètres LightGBM E14 fixes. Réentraîner à chaque 1er janvier de 2022 à 2026 avec les exemples valides depuis 2021 dont l’ouverture T+16 est strictement passée. Traiter les résultats non échus comme inconnus, sans empêcher les prévisions disponibles le jour de la décision.

Estimer sept cibles séparément dans chaque population, avec 0,08 % de frais par côté pour les étiquettes.

- Probabilités de hausse nette de l’ouverture T+1 aux ouvertures T+4, T+8 et T+16, sans stop. Combinaison à 30 %, 50 % et 20 %.
- Rendement net sur ces trois horizons divisé pour chacun par la dispersion des vingt dernières variations de clôture de même durée, connues au signal. Borner chaque ratio entre −5 et +5 et combiner selon les mêmes poids. La régression prédit ce résultat corrigé du risque. Les variations futures servent uniquement de cibles.
- Probabilité d’un stop de 5 % pendant les trois premières séances, et de conserver au moins 15 % nets à la sortie B29 à dix séances, selon E21.
- Pour les titres en correction, définie par une clôture au moins 3 % sous la plus haute des cinq clôtures précédentes, probabilité d’un rebond net d’au moins 5 % à sept séances sans déclencher le stop jusque-là. Modèle appris uniquement sur les corrections.

## Comparaisons

Comparer sur les mêmes observations annuelles les classements selon les résultats futurs, y compris les rangs du score LONG individuel existant. Mesurer séparément tous les candidats disponibles et la sélection B29. Comparer aussi dans une même séance les extrémités du classement, à poids égal par date. Le score LONG est une référence de classement, sans supposer qu’il représente la probabilité des nouvelles cibles.

Conserver le pilote B29 et les sélections finales de titres LONG admissibles, cinq places, protection mixte, montant de départ de 4 000 USD en 2021 et sorties inchangées. Comme dans E21, utiliser 60 % du rang B29 et 40 % du nouveau rang si le classement T3 existe. Ne déplacer ni les cas sans prévision ni les égalités de rang combiné. Intervenir du 4 janvier 2022 au 1er octobre 2026. Aux deux tarifs de 8 et 18 pb, comparer B29 inchangé aux variantes utilisant le score LONG individuel, la direction à sept séances, les trois directions, la rentabilité corrigée du risque, le risque de stop précoce seul, le score complet avec variables du jour et le score complet avec trajectoires E24.

Le score complet est la moyenne des rangs relatifs du jour pour les trois directions combinées, le rendement corrigé, la sécurité face au stop, le grand gain et le rebond. Pour ce dernier, utiliser l’écart à la fréquence de rebond historique de l’apprentissage en cas de correction, zéro sinon. Calculer les rangs parmi les sélections admissibles pour le portefeuille et séparément parmi les candidats Oracle pour le diagnostic. Comparer également les achats d’un seul matin à portefeuille B29 identique.

## Critères

Exiger à chaque tarif au moins 50 dates de substitutions directes, un solde supérieur à B29, au rang LONG, à sept séances seules et au score complet du jour, sans aggraver le recul maximal en séance, avec une exposition moyenne à moins de deux points de B29, une fréquence de stops précoces inférieure et au moins 95 % du nombre de grands gains B29 sur les positions clôturées. Moins de cinq permutations sur cent du rang E24 entre titres de la même date doivent égaler ou dépasser le résultat E24 à chaque tarif. Exiger une supériorité du rendement quotidien face aux quatre témoins aux deux tarifs, tests E7 unilatéraux sur 10 000 tirages de blocs de 20 séances et correction de Holm sur les huit comparaisons. Sensibilités à 10 et 40 séances. Les diagnostics sont descriptifs. Aucun ajustement après lecture des résultats, aucune activation automatique.
