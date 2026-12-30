# E77 · Repérer une reprise de la stratégie en retard

Protocole du 29 décembre 2026 fixé avant les simulations. Les épisodes observés dans [E76](../us_e76_combinaison_20261229/README.md), dont les achats des 29 et 30 juillet, ont inspiré le test. Même archive E49, sans changement du batch, des modèles ou des portefeuilles virtuels.

## Quatre hypothèses

La référence est le 50/50 d’E76-A. Chaque variante commence avec 50 000 USD pour C5 + E71-D et 50 000 USD pour B5 + E68-C. Les deux comptes autonomes de 100 000 USD d’E76 servent à mesurer les rendements relatifs jusqu’à la dernière clôture, frais inclus. Aucun capital des comptes autonomes n’est disponible pour les transferts.

- **E77-A, retard simple.** Inverser le signal d’E76-B. À chaque séance, déplacer la cible de cinq points vers la stratégie en retard sur cinq séances, dans la limite de 25 à 75 %. Maintenir en cas d’égalité.
- **E77-B, rebond confirmé.** Viser 75 % pour la stratégie en retard sur cinq séances uniquement si elle bat l’autre sur la dernière séance et progresse elle-même ce jour-là. Sinon viser 50 %.
- **E77-C, amélioration progressive.** Repérer la stratégie en retard sur vingt séances. Calculer pour elle la différence entre son rendement géométrique par séance et celui de l’autre sur 20, 10 et 5 séances. Viser 70 % si l’écart à dix séances est supérieur à celui à vingt, et l’écart à cinq supérieur à celui à dix. Une amélioration peut précéder un rendement positif. Sinon viser 50 %.
- **E77-D, amélioration et fiabilité.** Même règle que C avec une condition supplémentaire. Sur la liste LONG du pilote à renforcer, la compétence récente du modèle Per Symbol doit être strictement positive. Si elle est inconnue ou non positive, viser 50 %.

Pour B à D, se rapprocher de la cible visée de cinq points au plus chaque jour, y compris au retour vers 50 %. En début de parcours, rester à 50 % tant que l’horizon nécessaire est incomplet. Les égalités sont appréciées à 10⁻¹² près. Seules les liquidités disponibles avant ouverture sont transférables. Le poids réel peut diverger de la cible. Reprendre le moteur d’E76 avec historiques corrigés des transferts, positions entières, cinq places par poche et valorisation simultanée à cinq minutes.

## Fiabilité de Per Symbol

Utiliser les listes E64 C5 et B5 avant le choix final du pilote. Retrouver les probabilités LONG des modèles E49 dans les rangs archivés, contrôler leur version et la disponibilité de la calibration. Reconstituer la cible du modèle avec les cours qualifiés d’E61, ouverture suivante, stop de 5 %, horizon dix séances et frais du modèle de 0,08 % par côté. Le résultat binaire vaut 1 si le rendement net est positif. Même en cas de sortie précoce, il entre dans le calcul à la clôture de la onzième séance après le signal initial et peut influencer le prochain achat.

Comparer la probabilité p à la prévision neutre de 50 % par le gain de score de Brier, égal à 0,25 − (p − résultat)². Calculer la moyenne des titres pour chaque date entièrement renseignée puis la moyenne des vingt dernières séances de disponibilité, avec au moins dix dates complètes. Ce calcul mesure la qualité récente des probabilités du panier. Il ne valide pas individuellement chaque modèle et ne mesure pas directement le gain boursier. L’archive de prévisions est indépendante du portefeuille et reste disponible lors des redémarrages. Les deux hypothèses de frais de transaction utilisent la même cible de modèle.

## Validation

Reprendre les départs et [critères d’E76](../us_e76_combinaison_20261229/protocole.md). Parcours intégral du 5 janvier au 16 octobre 2026, bilan de ses 84 dernières séances, départ commun avec les positions du 50/50 au 17 juin, nouveau départ en liquidités le 18 juin et quinze redémarrages de 40 séances espacés de sept séances. Suspendre séparément chaque variante un mois à la fois sur le départ commun. Forcer alors la cible à 50 % puis repartir de là. Les cinq mois incluent les fractions de juin et d’octobre.

À 0,08 % puis à 0,18 % par côté, exiger un gain strict par rapport au 50/50 sur le départ commun et le redémarrage de juin avec au plus un point de recul supplémentaire, au moins huit victoires sur quinze fenêtres et un gain strict après chacune des cinq suspensions. Mesurer aussi la contribution des opérations de fin juillet et le nombre de renforcements filtrés entre C et D. Une réussite donne une piste de suivi, sans activation automatique.
