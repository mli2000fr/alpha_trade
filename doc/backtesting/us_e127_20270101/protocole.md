# E127 · Protocole avant résultats

Le 1er janvier 2027, comparer le lot de référence `model-factory-20261227104347-f84316` au candidat `model-factory-20270101014824-caa8e0`. Aucun essai d’hyperparamètre. [Commande du candidat](training_args.json). Le réentraînement porte sur 1 786 titres de janvier 2020 au 31 décembre 2026. La référence s’arrête le 24 décembre avec DD et MLI en plus. Le contrôle E126 est actif sur le candidat.

## Questions

1. Sur les mêmes observations corrigées, les modèles prévoient-ils mieux les mouvements futurs ? Comparer les classements Oracle et les décisions LONG à dix séances, les gains nets et les taux de réussite. Employer uniquement des fenêtres disponibles avant chaque signal.
2. À budget et calendrier identiques, le changement de lot améliore-t-il les soldes et les replis des 32 stratégies ? Chaque compte dispose de 5 000 USD le 4 janvier 2021, capitalisés sans apport. Les achats ont lieu au plus tôt le lendemain du signal. Conserver les règles de coûts, de positions, de dividendes et de sorties de la simulation historique. Rejouer aussi un démarrage indépendant à 5 000 USD en janvier 2026 pour mesurer la sensibilité aux positions héritées.
3. Le lot complet est-il compatible avec les modes opérationnels, les archives et les portefeuilles en cours ?

## Comparabilité

Les deux lots ne contiennent des modèles LONG annuels que pour 2026 et 2027. Conserver les décisions annuelles archivées sur 2021–2025 dans les deux bras, après retrait de DD et MLI. Cette période commune sert à constituer les historiques des portefeuilles. Elle n’apporte aucune preuve pour départager les lots. Recalculer les deux sélections à partir de janvier 2026 sur les mêmes données corrigées, en respectant les populations de normalisation propres à chaque Oracle. Écarter DD et MLI avant la présélection des 179 titres. Conserver le seuil de couverture de 93 % de chaque univers et l’intersection des dates admissibles. Indiquer explicitement où s’arrêtent les signaux. Les séances ultérieures servent à solder les positions et à calculer les soldes de fin d’année.

La référence historique E126 utilisait des recommandations figées. E127 simule la décision de changer de lot après correction de la base. Il ne faut donc pas attendre une reproduction à l’identique des résultats E126. L’univers reconstruit, les règles étudiées précédemment et les expériences dérivées des mêmes années limitent la portée des conclusions.

## Décision

Donner la priorité à B29 (P2-P4 mixte) et au comportement médian des comptes en 2026. Examiner les replis et la stabilité avec un nouveau départ. Les 32 stratégies partagent des signaux et certaines sont identiques. Leur nombre ne constitue pas un nombre d’essais indépendants. Une bascule demande un lot valide et exploitable, une amélioration économique cohérente et la continuité des historiques. En cas de bilan défavorable ou contradictoire, conserver la référence en service. Aucun ordre, aucune réinitialisation de portefeuille ou d’E110.
