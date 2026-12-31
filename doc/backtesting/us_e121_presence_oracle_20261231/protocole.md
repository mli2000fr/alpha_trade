# E121 · Protocole avant calcul

La fréquence de grands gagnants observée dans [E120](../us_e120_gagnants_20261231/README.md) chez les achats sans comparaison récente des scores correspond-elle à un retour dans le classement Oracle ? Reprendre exactement les 602 propositions et les 472 achats à plein budget simulés lors des 406 jours de réduction. Un grand gagnant rapporte au moins 10 % net du montant initial acheté. Aucun nouveau modèle ni recherche de seuil.

## Présence et qualité des données

Utiliser la présence du symbole dans la liste Oracle archivée avant le filtrage LONG, même si sa probabilité est manquante. Contrôler chaque séance à partir des 179 rangs originaux, puis retirer EXPI et SATS comme dans le rejeu. Le rang suivant n’est pas reconstitué. Une absence signifie uniquement que le titre ne figure pas dans cette liste. Distinguer une liste absente, un historique trop court, un changement de fenêtre Oracle ou de millésime et un score LONG manquant.

Pour chaque fenêtre, exiger des séances consécutives du calendrier de marché, des clôtures disponibles et positives pour le titre, le même millésime et la même fenêtre Oracle. Vérifier l’unicité du modèle LONG par symbole et année sur les observations disponibles. La réapparition ne suppose pas de score LONG les jours où le titre était absent. Contrôle complémentaire sur les fenêtres couvertes par les scores recalculés indépendamment d’Oracle dans E112, disponibles jusqu’au 30 septembre 2026.

## Cinq variantes fixées avant comparaison

- A · Présence à la clôture J après vingt séances complètes hors de la liste.
- B · Retour après cinq à dix-neuf séances hors de la liste. Une présence entre J−20 et J−6 est requise.
- C · Présence persistante à chacune des cinq dernières clôtures, J compris.
- D · Fréquence de présence sur les cinq dernières séances strictement supérieure à celle des vingt séances précédentes.
- E · Apparition ou retour après au moins cinq séances d’absence et rang LONG du jour parmi les dix premiers. Le pilote B5 filtre déjà sur une probabilité LONG supérieure à 50 % et un rang parmi les vingt premiers. Comparer aussi les rangs 1 à 10 aux rangs 11 à 20 parmi ces seules apparitions.

Les fenêtres de 5 et 20 séances et la limite du Top 10 reprennent les repères existants. Décrire séparément le groupe de départ de 51 achats sans comparaison de scores dans E120. Pour chaque variante, comparer les achats signalés aux autres achats mesurables. Conserver les fenêtres indéterminées à part.

## Contrôles

Rapporter les effectifs, la proportion de grands gagnants, le taux de perte et le rendement net moyen par position. Estimer les écarts de fréquence par 5 000 tirages de blocs circulaires de vingt séances du calendrier complet, graine 121. Garder ensemble les achats d’une séance. Examiner chaque année, retirer chaque année à tour de rôle, puis les trois journées repérées dans E119. Utiliser comme comparaison secondaire les achats réellement simulés par E116-A les 392 jours à plein budget avec un signal de corrélation disponible. Les 58 jours sans signal restent séparés. Ces groupes partagent les mêmes marchés et les mêmes modèles. Les analyses sont exploratoires. Aucune modification du batch, des ordres et de la validation prospective.
