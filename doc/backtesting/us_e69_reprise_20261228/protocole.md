# E69 · Deux confirmations pour reprendre les achats

Protocole du 28 décembre 2026 établi avant simulation. Tester la combinaison d’E68-B et E68-C et la durée de la tendance du marché. Conserver les propositions des pilotes, le classement, le plafond de cinq positions et les protections mixtes. Les montants s’appliquent aux nouveaux achats avant protection mixte. Chaque compte démarre à 100 000 USD et mesure ses propres pertes sur dix séances achevées. Aucune activation.

## Décisions

Reproduire les cinq témoins N (montant habituel), R (E66-E), I (E67-EA), B et C (E68-B et E68-C). Comme dans E68, une aggravation déclenche immédiatement une réduction. Les seuils de 2 %, 5 % et 8 % correspondent à 75 %, 50 % et 25 % de la proposition. Au premier allègement après réduction, observer cinq clôtures au maximum, signal compris. Le premier vote est toujours celui d’E68-B, trois hausses consécutives du compte. Le second exige une hausse du compte le jour du signal et une indication favorable de SPY.

- A · Combinaison principale avec la hausse du jour de SPY, exactement comme E68-C.
- S3, S5, S10, S20 · Remplacer la hausse du jour par une pente strictement positive des 3, 5, 10 ou 20 dernières clôtures de SPY. Utiliser une régression linéaire sur la fenêtre complète, signal inclus.
- M · Au moins trois des quatre pentes positives avec les quatre fenêtres disponibles.

Les votes sont simultanés et réévalués chaque séance. Aucun vote garde la taille défensive en cours, un seul autorise 75 % pour cette séance, les deux rétablissent 100 % jusqu’à la prochaine aggravation. Une confirmation partielle ne valide pas les séances suivantes. Une aggravation annule l’attente. À la cinquième clôture, appliquer la taille de R en l’absence de vote, 75 % pour un seul vote et 100 % pour deux. Après expiration sans double confirmation, revenir au niveau de R dès la séance suivante. Aucun redémarrage du délai pendant l’attente. Aucune donnée postérieure au signal ne participe aux votes.

## Comparaisons

Rejouer les 198 séances de 2026 sur E49 avec B5 comme liste principale et E64-A, C5, D5 comme contrôles. Redémarrer aussi en janvier pour 114 séances et en juin pour 84 séances. Frais de 0,08 % puis 0,18 % par côté. À 0,08 %, reprendre les 25 départs de janvier et février et les deux ensembles de 75 et 45 fenêtres de 40 séances. Rejouer séparément l’ancien B29 sur 2022–2026 et au départ du 27 novembre 2024 en liquidités. Vérifier les témoins contre E68. Pour chaque règle sur B5, réappliquer C un mois à la fois. Comparer les soldes à une taille constante calculée après coup comme la moyenne des facteurs pondérée par les propositions.

Reprendre les dates d’événements d’E68, déterminées par le premier allègement du témoin R dans chaque épisode. Définir un rebond par une variation positive de N à dix séances, avec contrôle à cinq séances. Sur la trajectoire commune R, distinguer les reprises complètes et les autorisations partielles seules avant expiration ou nouvelle aggravation. Comparer les rendements des comptes sur ces mêmes dates. Mesurer aussi les résultats réalisés des achats clôturés qui ont rapporté au moins 15 % du montant initial sur N, à dates et titres identiques. Les épisodes et fenêtres peuvent se recouvrir.

Pour retenir une combinaison en vue d’un suivi sur B5, exiger aux deux tarifs un solde continu supérieur à B, C et au contrôle constant, un recul maximal moindre que N, un solde de juin supérieur à N, B et C, et une perte inférieure à N sur B29 entre les clôtures du 27 novembre 2024 et du 8 avril 2025. À 0,08 %, exiger un solde supérieur à C sur une majorité des 25 départs et des 45 dernières fenêtres. Les égalités ne comptent pas comme gains. Les autres listes restent exploratoires. Les périodes ont déjà été étudiées.
