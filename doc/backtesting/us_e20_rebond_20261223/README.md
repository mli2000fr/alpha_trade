# E20 — Le rebond des anciens leaders améliore-t-il la sélection LONG ?

**23 décembre 2026 · E20 reste désactivé.** À 0,08 % de frais par côté, E20 termine à 10 651,55 USD contre 15 160,96 USD pour B29. Le recul maximal atteint 26,88 % contre 22,61 %. Attendre une reprise améliore le résultat par rapport à la stratégie qui privilégie la correction seule. Aucune variante ne dépasse B29 sur la simulation complète.

[Protocole avant calcul](protocole.md) · [214 simulations principales](portfolios.csv) · [Achats modifiés](diagnostic/changes.csv) · [Résultats par période](diagnostic/windows.csv)

![E20, solde des portefeuilles, baisse et rebond puis comparaison annuelle](diagnostic/e20.png)

## Ce que mesure le détecteur

Pour chaque signal à la clôture T, on suit le même titre sur trois périodes successives.

1. **Force passée.** Entre T−80 et T−20, le titre dépasse le SPY et se classe dans le premier quart des rendements relatifs des 179 candidats Oracle du jour.
2. **Correction.** De T−20 à T−5, le titre perd au moins 5 % et fait moins bien que le SPY. On compare les cinq dernières séances aux dix premières. La baisse ralentit si la variation quotidienne moyenne s’améliore. Les cours et volumes se stabilisent si les dispersions des rendements et des logarithmes des volumes ne progressent pas.
3. **Reprise.** Sur les deux et les cinq dernières séances, le titre doit à la fois progresser et battre le SPY. Un seul horizon favorable marque un début de reprise. Deux horizons favorables donnent une confirmation. Ce sont deux fenêtres qui se recouvrent.

Sur la liste déjà retenue par Oracle et LONG, E20 accorde un bonus de deux rangs aux anciens leaders en correction qui commencent à rebondir. Il ajoute un rang pour le ralentissement, un pour la stabilisation et un pour la confirmation. À égalité de priorité, B29 reste premier. Les données manquantes ne donnent aucun bonus et les titres concernés gardent leur place. Les seuils ont été choisis avant le calcul E20. La règle change l’ordre des achats possibles, sans changer les ventes ni la taille cible de base.

Dans E19, la force passée se mesurait sur 20 séances et le titre devait avoir quitté le groupe de tête. E20 teste un historique plus long suivi d’une correction absolue. Sur les 930 sélections qui remplissent les deux premières étapes E20, 479 sont aussi d’anciens leaders au sens d’E19. Le témoin « Ancien E19 » teste directement la définition précédente.

## Les signes de reprise apportent-ils une information utile ?

Sur 213 010 candidatures Oracle et 9 472 sélections LONG, 930 sélections correspondent à un ancien leader en correction. Elles concernent 138 titres et 558 dates. Parmi ces 930 cas, 555 montrent un début de reprise et 63 satisfont toutes les conditions. La même action peut revenir plusieurs jours de suite.

| Profil des signaux LONG | Signaux | Résultats disponibles | Part gagnante | Rendement moyen par signal |
|---|---:|---:|---:|---:|
| Reprise confirmée à 2 et 5 séances | 282 | 282 | 39,0 % | +1,01 % |
| Reprise sur un seul horizon | 273 | 269 | 32,3 % | −0,07 % |
| Toujours en baisse à 2 et 5 séances | 339 | 329 | 40,4 % | +2,86 % |
| Autres cas | 36 | 36 | 47,2 % | +0,92 % |
| Sous-ensemble avec toutes les conditions | 63 | 63 | 38,1 % | +0,35 % |

Ces rendements utilisent l’ouverture suivante, un stop à 5 %, une sortie au plus tard à l’ouverture de J + 11 et 0,08 % de frais par côté. Les dates ne sont pas réparties de la même façon selon les profils. Les 329 résultats encore en baisse comprennent 60 gains d’au moins 15 %, ce qui tire leur moyenne vers le haut. Leur rendement médian est de −5,15 %, comme celui des reprises confirmées.

**Comparaison le même jour.** Sur les 44 dates où la sélection LONG propose les deux profils évaluables, les reprises confirmées rapportent en moyenne −1,88 %, contre −0,06 % pour les titres encore en baisse. Les reprises confirmées gagnent la comparaison sur 12 dates. L’écart moyen de −1,82 point a un intervalle descriptif à 95 % de −5,47 à +0,88 points, obtenu sur 10 000 rééchantillonnages de blocs de vingt séances. Cet intervalle inclut zéro. Les résultats ne justifient pas de privilégier systématiquement les titres qui baissent encore.

Sur les 179 candidats Oracle, la comparaison porte sur 928 dates et l’écart est de −0,50 point. Dans la seule intersection des anciens leaders E19 et des sélections LONG qui remplissent les critères E20, il reste 15 dates communes. Pendant le rebond du printemps 2025, il n’y a qu’une date commune pour les deux profils LONG. Le rejeu complet apporte donc une information différente de ces comparaisons de groupes.

[Profils et effectifs](diagnostic/profiles.csv) · [Comparaisons à dates identiques](diagnostic/matched.csv) · [Sensibilité des écarts](diagnostic/sensitivity.csv)

## Portefeuilles sur tout l’historique

Capital initial de 4 000 USD en 2021. Après une période commune, première décision le 3 janvier 2022, première intervention possible le 4 janvier. Fin le 1er octobre 2026. Pilote B29 P2 brut + P4, cinq places, protection mixte, quantités entières et frais par côté. Le recul maximal est mesuré pendant les séances sur la période d’intervention.

| Priorité expérimentale | Solde à 0,08 % | Recul maximal | Solde à 0,18 % | Recul maximal |
|---|---:|---:|---:|---:|
| B29 | 15 160,96 USD | −22,61 % | 10 803,00 USD | −25,54 % |
| Ancien E19 | 11 373,33 USD | −27,31 % | 8 379,44 USD | −30,92 % |
| Correction seule | 9 087,23 USD | −33,36 % | 6 720,12 USD | −36,26 % |
| Début de reprise, bonus fixe | 12 414,97 USD | −24,79 % | 9 097,02 USD | −26,81 % |
| E20 sans le point de stabilité | 10 934,80 USD | −23,87 % | 8 034,56 USD | −27,10 % |
| Toutes les conditions obligatoires | 14 806,57 USD | −21,77 % | 10 779,62 USD | −23,24 % |
| **E20 complet** | **10 651,55 USD** | **−26,88 %** | **7 856,01 USD** | **−29,12 %** |

Le bonus fixe dès le début de reprise améliore le solde de 3 327,75 USD face à la correction seule au tarif habituel. Le bonus variable E20 perd ensuite 1 763,42 USD face à ce bonus fixe. Le témoin strict s’approche du résultat B29, mais il n’a modifié directement les achats que six jours. L’exposition moyenne d’E20 atteint 70,26 % contre 70,85 % pour B29.

### Pourquoi 28 journées peuvent-elles changer autant le résultat ?

Sur une copie des comptes B29 du matin, on applique uniquement le nouveau classement puis on revient à B29 pour le lendemain. Dans ce test, E20 modifie les titres achetés sur **28 séances**, sous le seuil de 50 prévu par le protocole. Les titres ajoutés rapportent −1,32 % en moyenne contre −0,83 % pour les titres retirés, sur l’horizon standardisé de dix séances.

Dans la simulation continue, une position différente modifie les sorties, les places disponibles, les risques et les possibilités d’achat suivantes. Les listes d’achats divergent ainsi sur **344 séances**. À 0,08 %, E20 réalise 877 achats, dont 54 avec un bonus. Le stop se déclenche 487 fois contre 457 pour B29. L’écart final ne peut pas être imputé uniquement aux 28 premières substitutions.

[Substitutions à portefeuille identique](diagnostic/direct.csv) · [Écarts directs et parcours complets](diagnostic/changes.csv)

## Hiver et rebond de 2025

| Période, frais de 0,08 % par côté | B29 | Début de reprise, bonus fixe | E20 |
|---|---:|---:|---:|
| Décembre 2024 | −6,52 % | −6,85 % | −6,84 % |
| Premier trimestre 2025 | −9,72 % | −8,66 % | −8,28 % |
| Du 27 novembre 2024 au 8 avril 2025 | −20,57 % | −22,43 % | −20,52 % |
| Rebond du 8 avril au 30 juin | +32,32 % | +18,60 % | +21,65 % |
| Ensemble du 27 novembre au 30 juin | +5,10 % | −8,00 % | −3,32 % |

**Contrôle complémentaire après calcul.** Pour isoler le poids des positions héritées, un second rejeu fait partir les variantes du même compte B29 à la clôture du 8 avril. Le rendement du rebond atteint alors +28,03 % pour E20, +36,49 % pour le bonus fixe et +32,32 % pour B29. Ces résultats montrent que le point de départ compte. L’avantage ponctuel du bonus fixe ne s’est pas maintenu sur le parcours continu. Ce contrôle est distinct des 214 simulations principales.

[Rejeux avec départ commun](diagnostic/common_starts.csv) · [Rendements annuels](returns_Y.csv) · [Trimestres](returns_Q.csv)

## Décision et contrôles

E20 finit derrière B29 chacune des cinq années étudiées au tarif habituel, dont 2026 partielle. Parmi les 100 permutations du bonus entre titres de la même date, 68 atteignent au moins le solde E20 à 0,08 % et 63 à 0,18 %. Les tests de rendement journalier ne valident pas E20 face à B29 ou à la correction seule. Les observations sont rétrospectives et le rebond de 2025 était déjà connu.

La simulation utilise uniquement les informations disponibles à la clôture pour établir le classement. Les résultats futurs E9 sont joints après le rejeu pour le diagnostic. Les courbes B29 sont reproduites aux deux tarifs et les rendements relatifs sur cinq séances sont contrôlés contre E19. Les réinitialisations aux dates de comparaison n’utilisent que des copies en mémoire des portefeuilles simulés.

[Permutations](permutations.csv) · [Tests par blocs](bootstrap.csv) · [Couverture](diagnostic/coverage.csv) · [Manifeste](manifest.json) · [Contrôles du diagnostic](diagnostic/checks.json)

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e20_portfolio
.\.venv\Scripts\python.exe -m scripts.research.us_e20_review
.\.venv\Scripts\python.exe -m pytest --no-cov tests/test_us_e20_rebond.py
~~~

Archives locales dans `artifacts/research/us_e20_rebond/20261223-v1`. Aucun changement du trading en production, aucune collecte extérieure et aucun ordre transmis.
