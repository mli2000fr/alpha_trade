# P4 — Vérification prospective des prix d’achat

Le [test P4](us_t3_p4_execution_20261213.md) donne un avantage historique au portefeuille à 9 h 45 à New York. Sur 948 signaux, 476 prix ont été plus bas, 466 plus hauts, 6 identiques. Les 942 signaux avec échéance observable comptent 39 stops évités et 35 nouveaux stops en retardant l’entrée. Le résultat moyen par signal gagne 0,111 point, avec un intervalle empirique de −0,111 à +0,328 point. En retirant a posteriori les quatre meilleures différences (GLW, FTAI, AGNT, UAL), il passe à −0,010 point. Ce dernier calcul illustre la sensibilité aux valeurs extrêmes. Il ne réestime pas le portefeuille.

## Suivi figé le 13 décembre 2026

- Du 14 décembre 2026 au 11 mars 2027 inclus, 60 séances prévues au calendrier NYSE. Le collecteur relit les horaires de marché en UTC. Les week-ends et jours fériés ne constituent pas des observations.
- Observer la dernière sélection B scellée entre la clôture précédente et l’ouverture, limitée à dix candidats avant GPT. Vérifier les empreintes des fichiers. Conserver tous les candidats même si un compte a déjà une position ou si la validation humaine les écarte. L’identifiant de modèle accompagne chaque ligne.
- Le portefeuille pilote expérimental T3 et son dimensionnement P1-A ne sont pas produits quotidiennement par le batch. Cette collecte sur B couvre le vivier en amont et mesure la différence de prix. Pour mesurer la performance P1-A, il faudra reconstruire les décisions du pilote puis simuler les deux comptes en tenant compte des stops, des frais et de la capacité disponible.
- Pour chaque horaire, prendre la première [cotation SIP historique d’Alpaca](https://docs.alpaca.markets/us/reference/stockquotesingle-1) dans les cinq secondes suivant 9 h 30 ou 9 h 45, début inclus et fin exclue. Les deux prix et tailles doivent être positifs, le prix vendeur au moins égal au prix acheteur. Conserver les conditions, les tailles affichées, le délai et le spread. Une cotation absente reste manquante. Les prix affichés ne garantissent pas une exécution et peuvent différer du prix d’enchère d’ouverture.
- L’écart en points de base vaut 10 000 × (prix vendeur à 9 h 45 / prix vendeur à 9 h 30 − 1). Un chiffre négatif indique un achat potentiellement moins cher à 9 h 45. Suivre la couverture, la médiane, la moyenne et le nombre de signes de chaque côté. Le contrôle historique du 10 décembre est isolé. Aucune conclusion prospective à partir de cette seule séance.

## Exploitation

La tâche Windows `AlphaTrade-P4-Observation-SIP-20261214` appelle le [collecteur](../../scripts/research/us_p4_observe.py) à 21 h 17, heure locale du PC, en session utilisateur. Le dernier passage de rattrapage est prévu le 18 mars 2027. Le PC doit être allumé avec la session ouverte lors d’un passage ou d’un rattrapage. Si l’accès SIP échoue, les cotations déjà lues sont conservées et les autres sont redemandées au passage suivant. Une journée sans sélection publiée à temps reste enregistrée comme telle. Aucun ordre, aucun changement de stratégie, aucun message externe.

Les fichiers sont dans [le répertoire de suivi](../../artifacts/research/us_p4_observe/forward). Le [résumé](../../artifacts/research/us_p4_observe/forward/summary.json) distingue les séances sans sélection, sans candidats, incomplètes ou en attente. `pairs.csv` est créé dès les premiers candidats. Les résultats du [contrôle historique](../../artifacts/research/us_p4_observe/control/pairs.csv) restent séparés.

Pour relancer manuellement depuis la racine du projet, utiliser `.venv\Scripts\python.exe -m scripts.research.us_p4_observe`. L’option `--check` limite le traitement au 10 décembre. Pour arrêter le suivi, désactiver uniquement la tâche Windows ci-dessus.

