# E22 — Sécuriser les gains après l’entrée B29

Étude rétrospective, définie avant le calcul des variantes. Les résultats d’E21 et les dates de la baisse sont connus. Données locales uniquement. Aucun changement de la stratégie active.

## Règles

Référence B29 d’E21. Début commun en 2021 avec 4 000 USD. Les règles E22 concernent les nouvelles entrées du 4 janvier 2022 au 1er octobre 2026. Le classement, le pilote P2 brut + P4, l’horizon de dix séances et le stop initial de 5 % restent inchangés. Tester 8 et 18 points de base de frais par côté.

À la clôture de chacune des neuf premières séances, comparer la meilleure clôture depuis l’entrée au prix d’achat majoré des frais, après frais de vente hypothétiques. Les seuils de déclenchement ignorent dividendes et ajustements de quantité. Le résultat final les inclut. Les plus hauts intrajournaliers ne déclenchent aucune action. Une décision à la clôture agit à partir de l’ouverture suivante. Une ouverture sous le stop est exécutée au prix d’ouverture. Les stops ne redescendent jamais.

- **half10 / half15** — après +10 % ou +15 % nets en clôture, vendre une fois la moitié des actions détenues à l’ouverture suivante.
- **floor** — après +10 %, remonter le stop au prix initial couvrant les deux frais, arrondi au centime supérieur.
- **trail** — après +10 %, suivre la meilleure clôture à une distance de deux écarts-types des vingt rendements quotidiens précédant la séance de décision, bornée entre 4 et 10 %. Plancher au prix couvrant les frais.
- **fade** — après +10 %, attendre deux clôtures consécutives en baisse et un recul d’au moins 3 % depuis la meilleure clôture, puis vendre la moitié.
- **combined** — appliquer ensemble trail et fade.

Priorité à l’échéance et au stop d’ouverture, puis à la protection mixte B29, puis à la vente partielle. Quantité arrondie vers le bas et vente minimale de 50 USD. Une seule tentative par position, aucune restauration de la moitié vendue par E22. Les montants restants peuvent subir les ajustements B29 ordinaires.

## Deux comparaisons

1. Imposer les entrées exactes de B29, dates, prix et quantités. Répliquer les ajustements mixtes du témoin sur les titres encore détenus dans la limite du solde disponible en actions et des réductions mixtes non restaurées. Aucun remplacement. Comparer les bénéfices nets des positions clôturées par B29. Mesurer séparément les pertes évitées, les gains supplémentaires et les gains sacrifiés. Ce diagnostic ne conditionne pas les achats à la trésorerie modifiée.
2. Rejouer chaque compte de manière autonome en conservant les propositions du même pilote. Laisser évoluer liquidités, tailles, limites et protection mixte. Comme dans le moteur B29, tout stop compte dans la fréquence des stops, même s’il est bénéficiaire. Vérifier la référence contre les courbes et achats d’E21 aux deux tarifs. Rapporter l’exposition, le recul maximal en séance, les années et les fenêtres de fin 2024 et début 2025.

## Décision

Exiger à chacun des deux tarifs au moins 50 sorties effectivement modifiées à achats imposés, une somme des différences de bénéfices positive, un capital final supérieur en simulation autonome et un recul maximal en séance non aggravé. Exiger aussi un avantage de rendement journalier significatif face à B29, test unilatéral par rééchantillonnage circulaire E7 sur 10 000 tirages de blocs de 20 séances, correction de Holm sur les douze comparaisons, sensibilités à 10 et 40 séances. Aucun réglage après lecture des résultats. Aucune activation automatique.
