# E49 — Univers US et modèle du 27 décembre 2026

Le modèle actif est `model-factory-20261227104347-f84316`. Le profil PAPER reste **P2 brut + P4 avec protection mixte**. Les nouveaux lancements de `us_pipeline` et le formulaire Backtest Winner lisent le modèle du profil actif dans [config.yaml](../../../config.yaml). [batch.yaml](../../../batch.yaml) fournit le calendrier et le fichier de titres. Le modèle est choisi une fois à la préparation de chaque nouveau lancement.

## Périmètre

Les deux listes `univers_filtred_tradable.txt` sous `config/univers` et `config/univers_batch` passent de 1 790 à 1 788 titres. Seuls EXPI et SATS sortent. AGNT reste présent. Les cours d’origine restent dans la base. La liste [E49](e49_1788.txt) fige l’entrée utilisée pour entraîner le nouveau modèle. Il s’agit d’un univers fixe, avec les limites historiques de composition et d’identité exposées dans [E48](../us_e48_identite_20261227/README.md).

Depuis E126, cette copie historique est conservée ici, hors des univers configurables. Son empreinte d’origine est inchangée. Les listes opérationnelles comptent désormais 1 786 titres après retrait de DD et MLI.

L’entraînement du 1er janvier 2020 au 24 décembre 2026 couvre les 1 788 titres. Oracle H10 utilise 173 variables et huit fenêtres chronologiques. La présélection Oracle conserve 179 titres avant le classement LONG sur 29 variables. Les critères de qualification laissent 1 719 modèles LONG en 2026 et 1 621 en 2027. Les modèles d’espérance et P2 sont disponibles dans le même lot pour ces deux années. Un titre sans modèle annuel qualifié ne reçoit pas de score LONG de substitution.

## Backtest disponible

La plage par défaut va du **5 janvier au 17 juin 2026** inclus. Les signaux vont du 2 janvier au 16 juin, avant l’entrée à l’ouverture suivante. Sur ces 114 séances, 203 604 scores Oracle et 1 117 scores P2 sont enregistrés sous le nouvel identifiant. Le replay a vérifié les 1 117 scores P2. Le seuil de couverture Oracle reste fixé à 93 %. Le 18 juin, les entrées du jeu d’entraînement ne couvrent que 1 649 titres pour un minimum de 1 663. La fenêtre choisie s’arrête avant cette discontinuité. La couverture PAPER du jour utilise séparément la liste des titres actifs et négociables constatée à chaque lancement.

Le formulaire conserve le capital paramétrable du compte et son réglage initial de 4 000 USD. Le pilote dispose de 100 000 USD. Le changement de modèle actualise la source préremplie, même dans une session existante. Un choix historique explicite reste disponible. Les dates E49 s’appliquent uniquement à ce modèle. En cas d’indisponibilité du modèle actif, le formulaire demande un choix explicite.

## Comparaison expérimentale

Chaque compte ci-dessous démarre avec 100 000 USD. Les trois comptes suivent le même pilote P2 + P4 à 8 points de base par côté, avec leur propre protection mixte et des achats en titres entiers. Les coefficients E42 et E43 sont recalculés sur les nouvelles sélections. L’apprentissage trimestriel du risque conserve les exemples historiques E42 arrivés à échéance avant la période, hors EXPI et SATS, puis ajoute les résultats connus des nouveaux signaux. Les deux variantes restent virtuelles.

| Compte | Capital final à 8 pb | Repli maximal intrajournalier à 8 pb | Capital final à 18 pb |
| --- | ---: | ---: | ---: |
| B29 | 115 560,43 USD | −14,22 % | 112 003,99 USD |
| E42 | 108 491,62 USD | −13,12 % | 105 135,58 USD |
| E43 | 108 079,02 USD | −14,30 % | 104 440,41 USD |

Chaque variante compte 103 achats. La courbe journalière B29 à 8 pb reproduit le calcul natif Winner à moins de 0,000001 USD près. Sur 611 observations titre-séance du témoin, 468 utilisent des données intrajournalières complètes, 82 des données partielles et 61 les cours journaliers. Ces substitutions limitent la précision des pertes intrajournalières. La période est courte et le choix de l’univers est rétrospectif. La comparaison ne mesure pas le gain attribuable au réentraînement seul.

## Vérification après activation

La préparation du lancement PAPER du 28 décembre 2026 produit le même identifiant pour les commandes de prédiction, de risque et d’exécution. Ces commandes ont été inspectées sans lancer les étapes. Le test du formulaire Streamlit commence avec une source d’archives en mémoire. La commande Winner obtenue utilise E49 et le bon univers. Son [rapport local](../../../artifacts/winner_replays/ihm-a4aa129867684f808e781349dcb20a57/report.json) indique 114 séances calculées sur 114 et le statut `INCOMPLETE_COVERAGE` lié aux prix intrajournaliers. Le compte du formulaire passe de 4 000 à 4 370,99 USD. Les 239 tests ciblés passent après activation.

## Traçabilité

L’ancien modèle `model-factory-20261213163023-2320eb` reste sur disque. Les réglages antérieurs et les deux listes sont conservés localement sous `artifacts/research/us_e49_univers/20261227-v1/previous`. Ce dossier contient des paramètres privés. Les anciennes sélections, les journaux des comptes et les archives de recherche restent intacts. Le suivi indépendant P5 v2 est figé sur l’ancien identifiant et n’accepte pas les nouvelles sélections E49.

[Entraînement](training_args.json) · [Prédictions](predictions.json) · [Protocole du replay](replay.json) · [Comptes](accounts.csv) · [Courbes](equity.csv) · [Empreintes](manifest.json)

Le module `scripts.research.us_e49_preparation` vérifie le contrat et écrit les prédictions historiques du modèle E49 dans la base locale. Le module `scripts.research.us_e49_replay` lit les prédictions existantes et régénère les comparaisons. Aucun des deux ne passe d’ordre.
