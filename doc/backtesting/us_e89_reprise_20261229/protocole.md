# E89 · Rétablir les montants quand les pilotes remontent

Protocole avant replay. Les cinq pilotes qui proposent les titres commencent le même jour que le portefeuille. Le signal est calculé sur leur capital cumulé net des frais, après la clôture précédant chaque achat. Conserver les propositions d’E87 dans l’ordre d’origine. Pour chaque titre, la demande va de la taille réduite par E87-B à la taille initiale d’E87-A. Seule la différence entre ces deux montants est rétablie. Aucun changement de classement ou de sortie. Les protections propres à chaque compte et l’arrondi en actions entières restent actifs.

- A reprend la réduction individuelle d’E87-B. Les dix premières décisions sont sans pénalité.
- B rétablit entièrement la taille initiale après deux hausses consécutives du capital collectif à la clôture. C en exige trois. Une séance stable ou négative interrompt la série. Ces règles s’appliquent à chaque nouvelle demande, sans modifier les positions détenues.
- D rétablit une fraction qui varie avec la vitesse de remontée. Prendre le rendement cumulé des deux dernières séances, le diviser par deux fois la moyenne des variations journalières absolues sur dix séances et borner le résultat entre 0 et 1. Une baisse récente ou dix séances plates donnent zéro. Une hausse rapide équivalant à deux mouvements quotidiens habituels rend toute la réduction. Le calcul est refait chaque jour.
- U rend systématiquement la moitié de la réduction. Ce témoin mesure l’effet d’une simple atténuation. N rend toujours la totalité et reproduit E87-A.

Ne pas exiger une alerte E88 pour les règles principales. Pour savoir si une remontée intervient bien dans une période faible, isoler aussi les décisions où le capital collectif est encore en baisse sur cinq et dix séances. Distinguer une hausse du capital des pilotes d’une hausse des nouveaux titres achetés.

## Mesures et décision

Rejouer les 139 départs d’E88 avec 100 000 $ et aucune position, à 0,08 % et 0,18 % de frais par côté. Mesurer les résultats à 5, 10, 20 et 40 séances, les quatre fenêtres disjointes et les trois parcours du 3 février, 18 juin et 29 juin au 16 octobre 2026. Vérifier la reproduction de A et N, la chronologie des signaux, les tailles demandées, les frais et les dix premières séances identiques.

Sur les 178 séances, mesurer les bénéfices conservés sur les dix meilleures entrées de A et les pertes des opérations clôturées. Décrire le résultat des entrées concernées, ainsi que les cinq séances suivant chaque rétablissement effectif sur la liste de demandes, avec et sans reprise de la baisse du capital collectif. Ne jamais utiliser ces résultats futurs dans une décision. Les fenêtres se chevauchent et réutilisent des dates déjà étudiées.

Conserver les critères d’E88 face à la nouvelle référence A aux deux tarifs. Exiger un solde au moins égal sur 178 séances, un recul moindre sur ce parcours et sur au moins deux des trois parcours longs, au moins huit des dix meilleures entrées conservées, 70 victoires ou plus sur 139 fenêtres avec un écart médian de solde strictement positif et sans dégradation médiane du recul apparié. Aucun déploiement automatique.
