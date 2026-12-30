# E85 · Durée de la transition entre pilotes

Protocole avant simulation. Chaque portefeuille commence avec 100 000 $ et aucune position. Deux groupes de cinq pilotes utilisent les mêmes modèles R81 à R85 et les mêmes règles E83-D. Le premier groupe a démarré vingt séances avant le lancement. Le second commence au lancement. Seul le second fournit les propositions de titres des quatre variantes et du témoin sans préparation. Les deux groupes recalculent leurs voix à chaque clôture à partir de leurs performances simulées respectives. Aucune reprise de positions ou de capital.

- A conserve en continu les voix du groupe préparé, comme le contrôle « votes_B » d’E84.
- B, C et D passent linéairement de ces voix à celles du second groupe sur 5, 10 et 20 séances. Après t séances terminées, la part du second groupe vaut min(t / durée, 1). La première décision reprend intégralement les voix préparées. Pour B, la sixième décision utilise entièrement les nouvelles voix. Jusqu’à cinq observations, le groupe récent applique la règle d’E83-D avec des voix égales tant que cinq séances ne sont pas terminées.
- Le témoin T reprend E84-A, avec uniquement le groupe récent. Les deux témoins externes E82-A et E82-B conservent leurs propres sélections.
- À chaque décision, mélanger les voix avant de classer et dimensionner les propositions. La fin de la transition conserve les positions déjà prises. Garder les règles d’E84, dont les frais de 0,08 % et 0,18 % par côté. Seuls les rendements connus au signal entrent dans le calcul.

## Calendrier et critères

Mesurer les 5, 10, 20 et 40 premières séances des **139 départs possibles** du 3 février au 21 août 2026. Distinguer les 49 dates déjà utilisées par E84 des 90 autres dates. Elles partagent des cours et ne fournissent pas un échantillon indépendant. Conserver les séries E84 de 39 et 15 départs et isoler quatre fenêtres disjointes de quarante séances en commençant le 3 février. Évaluer aussi les parcours jusqu’au 16 octobre depuis le 3 février (178 séances), le 18 juin (84) et le 29 juin (78).

Envisager le suivi d’une transition seulement si, aux deux tarifs, elle bat A et T sur au moins 70 des 139 fenêtres de quarante séances avec un écart médian strictement positif, et sur au moins 46 des 90 dates supplémentaires. Exiger aussi un écart médian positif face à T après dix séances, un solde supérieur à A et T sur les 178 séances sans plus d’un point de recul additionnel face à chacun, et au moins deux victoires sur les trois parcours longs face à chacun. Comparer A à T avec ces mêmes critères. Les témoins externes servent à situer les résultats. Aucune activation automatique.

Vérifier la reproduction des comptes E84 connus, les frais, le calendrier des voix, les premiers achats identiques de A à D et la convergence des voix. Quantifier les égalités, les changements d’achats et les trajectoires qui divergent encore après la transition.
