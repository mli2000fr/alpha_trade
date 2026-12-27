# E43 — Deux tailles pour les achats LONG

Plan arrêté le 27 décembre 2026 avant les nouveaux calculs. La variante à 50 % seule a été repérée après lecture d’E42. Ses capitaux finaux de 429 994 $ à 8 points de base et 307 848 $ à 18 points de base sont déjà connus pour 2023–2026. Les contrôles historiques sont exploratoires.

## Comparaison

Conserver le pilote P2/P4 et les sorties B29. Chaque variante reçoit les mêmes propositions à la clôture pour l’ouverture suivante. B29 garde les montants prévus. E42 conserve 100 %, 75 % ou 50 %. E43 conserve 100 % sauf à partir du centile 90 du score de prudence appris sur le passé, où elle investit 50 %. Aucun remplacement, rééquilibrage ou changement de seuil. Les comptes simulés démarrent à 100 000 USD en 2021 et conservent leurs positions au début de chaque comparaison. Frais de 0,08 % et 0,18 % par côté.

1. Reproduire les 657 propositions de janvier 2023 à septembre 2026, les courbes B29 et E42 et les soldes connus de la variante à deux tailles. Mesurer frais, exposition, gains, pertes et grands gagnants de B29, rapprochés par symbole et date d’achat. Tester les deux écarts journaliers E43 contre B29 et E42 par blocs appariés de 20 séances, sensibilités 10 et 40, 10 000 tirages et correction de Holm pour les deux comparaisons par tarif. Ces tests ne corrigent pas le choix de la variante après E42.
2. Ajouter la période de signaux d’avril à décembre 2022, auparavant réservée à l’apprentissage. Refaire trois apprentissages trimestriels strictement chronologiques sur les exemples arrivés à échéance avant chaque trimestre, à partir de janvier 2022. Conserver les 43 variables, les deux régressions et les seuils d’E42. Utiliser toutes les propositions de cette période. La dernière ouverture est le 3 janvier 2023. C’est une extension historique avec peu d’exemples au départ. Les années analysées par les expériences précédentes ne constituent pas une validation indépendante.
3. Rejouer aussi toute la période continue à partir d’avril 2022. À chaque première séance d’un trimestre, repartir séparément du compte B29 courant pour comparer un, deux et quatre trimestres complets de signaux. Les fenêtres longues se chevauchent. Rejouer la baisse du 27 novembre 2024 au 4 avril 2025 à état initial identique. Pour les deux tarifs, compter victoires, égalités et défaites en capital, à un centime près.
4. Sur la période E42, restaurer à tour de rôle toutes les décisions du témoin pour un symbole ou un trimestre, puis simultanément pour les cinq symboles les plus favorables à E43 d’après les retraits individuels. Faire ce contrôle séparément contre B29 et E42. Les retraits sont des mesures de concentration après coup.

## Décision

Pour considérer la simplification robuste historiquement, exiger aux deux tarifs un capital supérieur aux deux témoins sur la période E42 et son extension 2022 prise séparément, un recul maximal au plus égal à B29 sur la période E42, une meilleure résistance que B29 pendant la baisse ciblée et un avantage en capital après le retrait des cinq titres face à chaque témoin. Exiger aussi à 0,08 % au moins 95 % des gains des grands gagnants de B29, une majorité stricte de victoires sur les fenêtres de quatre trimestres contre chaque témoin et les deux tests principaux positifs à 5 %. Un échec est déjà connu face à E42 à frais élevés. Aucune activation automatique.

## Validation ultérieure

Réserver les quatre premiers trimestres complets de signaux à partir de janvier 2027 pour un test indépendant avec les trois règles figées. Partir du même état B29, conserver la chronologie des 43 variables et de l’apprentissage, mesurer le capital, le recul et les grands gagnants aux deux tarifs. Les projections du rejeu rétrospectif de décembre 2026 utilisent des poids appris avec des données de la période. Elles sont exclues. Aucune collecte ni tâche planifiée n’est activée.
