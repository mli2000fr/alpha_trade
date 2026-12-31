# E97 · Accélération de l’écart entre les pilotes

Protocole avant replay. Peut-on améliorer E96-C en tenant compte de la vitesse à laquelle les cinq pilotes s’éloignent sur 3, 5, 10 et 20 séances ? Les essais réutilisent des dates déjà étudiées et restent exploratoires.

## Mesure avant l’ouverture

Conserver les cinq pilotes d’E87 et leurs soldes jusqu’à la clôture du signal. Pour chaque horizon h, calculer les rendements des cinq pilotes sur h séances et l’écart entre le meilleur et le moins bon. La vitesse est la variation de cet écart sur les deux dernières séances divisée par deux. L’accélération est la différence entre cette vitesse et celle des deux séances précédentes, divisée par deux. Les fenêtres de rendement se chevauchent. Un horizon n’est disponible qu’après h + 4 séances. Les dix premiers achats quotidiens potentiels de chaque départ restent soumis à la règle initiale.

Un horizon compte si au moins un pilote gagne, un autre perd et l’écart atteint cinq points. Conserver ce même seuil par horizon pour tester une règle simple. Compter séparément les horizons en expansion (vitesse positive) et ceux en accélération (vitesse et accélération positives). Tolérance numérique de 10⁻¹². Les horizons indisponibles ne comptent pas. Le nombre de confirmations est donc limité sur les premiers jours.

## Montants

Chaque règle applique un seul multiplicateur à la demande E91-C, avant la protection mixte habituelle. Conserver les titres, le classement, les sorties et les cinq places. Les montants non engagés restent en liquidités.

- A reprend E96-C, la référence principale. Elle investit 75 % si l’écart sur cinq séances atteint cinq points avec des gagnants et des perdants et dépasse celui des cinq séances précédentes. Sinon elle investit 100 %.
- B utilise le nombre d’horizons en expansion. Zéro donne 100 %, un donne 90 %, deux donnent 75 %, trois ou quatre donnent 50 %.
- C applique les mêmes paliers au nombre d’horizons en accélération. Comparer directement C et B pour isoler l’apport de l’accélération.
- D garde le déclenchement de A et modifie uniquement le montant les jours d’alerte. Investir 90 % sans accélération, 75 % avec un horizon en accélération et 50 % à partir de deux.
- U investit 75 % dès qu’un horizon accélère, sinon 100 %. R conserve E91-C.

## Évaluation

Rejouer les 139 départs d’E96 à 100 000 $ et les deux tarifs de 0,08 % et 0,18 % par côté. Reproduire les trajectoires A et R. Vérifier les premières décisions, les quantités, les coûts et les meilleures entrées. Mesurer le risque à cinq séances sur R selon le nombre d’horizons en accélération. Examiner séparément les jours où les quatre horizons sont disponibles. Comparer les résultats à 5, 10, 20 et 40 séances, quatre fenêtres disjointes et les parcours de 178, 84 et 78 séances jusqu’au 16 octobre 2026.

Garder les critères E96 face à A aux deux tarifs. Exiger un solde au moins équivalent et une baisse maximale en séance moindre sur 178 séances, un recul moindre sur deux des trois parcours longs, huit des dix meilleures entrées conservées, 70 victoires sur 139 départs à quarante séances avec gain médian positif et sans dégradation médiane du recul. Contrôler la contribution des différences de taille par date sur le parcours principal. Aucun déploiement d’E97.
