# E131 — Réentraînement US sur 1 626 titres

**Décision du 1er janvier 2027 — conserver f84316 dans `us_pipeline`.** Le candidat 5a75ad a terminé son entraînement. Il recule sur 29 des 32 portefeuilles simulés à 5 000 USD. Le résultat reste défavorable avec les cours journaliers seuls et avec 15 000 USD. Aucune bascule en exploitation.

[Courbes interactives des 32 comptes](comparaison.html) · [Détail des soldes](principal.csv) · [Synthèse](synthese.csv) · [Protocole](protocole.md) · [Méthode](methode.md)

## 2026 avec 5 000 USD par compte

Les deux portefeuilles de chaque paire partent sans position le 2 janvier. Les 251 séances sont couvertes. Le dernier signal autorisé est le 15 décembre pour dénouer toutes les positions avant la clôture annuelle. Les frais simulés sont compris dans les soldes. Le repli mesure la perte la plus profonde depuis un sommet de la valeur du compte en clôture.

| Stratégie | Solde actif | Solde E131 | Rendement actif | Rendement E131 | Repli actif | Repli E131 |
|---|---:|---:|---:|---:|---:|---:|
| B29 · P2-P4 mixte | 4 830 $ | 4 259 $ | −3,40 % | −14,82 % | −16,65 % | −33,31 % |
| E74-B5 | 6 587 $ | 3 982 $ | +31,74 % | −20,36 % | −31,86 % | −45,96 % |
| E74-C5-D | 6 215 $ | 5 168 $ | +24,31 % | +3,37 % | −29,82 % | −36,16 % |
| E114-A | 4 865 $ | 4 372 $ | −2,71 % | −12,56 % | −13,71 % | −26,27 % |
| E80-C | 4 043 $ | 4 775 $ | −19,13 % | −4,49 % | −28,45 % | −18,66 % |

L’écart médian apparié atteint **−13,10 points**. Les trois comptes qui progressent, E80-C, E53 et E80-D, restent sous 5 000 USD. Seul E74-C5-D termine en gain avec E131, contre onze comptes positifs avec la référence. P2-P4 mixte et E28-B29 suivent la même règle. Les 32 observations partagent des signaux et ne sont pas indépendantes.

| Scénario | Comptes améliorés | Écart médian de rendement | Écart B29 |
|---|---:|---:|---:|
| [Principal](principal.csv) | 3/32 | −13,10 points | −11,42 points |
| [Cours journaliers seuls](daily.csv) | 3/32 | −13,26 points | −11,35 points |
| [15 000 USD](capital15000.csv) | 4/32 | −13,62 points | −7,35 points |

## Pourquoi les résultats changent

La diminution de l’univers fait passer les 10 % présélectionnés par Oracle de 179 à 163. Un témoin supplémentaire limite le modèle actif à 163 places, sans changer ses poids. Il explique une partie de l’écart.

| Portefeuille | Actif 179 | Actif 163 | E131 163 | Effet de la liste | Effet du nouveau lot à 163 |
|---|---:|---:|---:|---:|---:|
| B29 | 4 830,00 $ | 4 791,30 $ | 4 259,24 $ | −38,70 $ | −532,06 $ |
| E74-B5 | 6 587,01 $ | 5 297,24 $ | 3 982,02 $ | −1 289,78 $ | −1 315,22 $ |

Chez B29, l’essentiel du recul survient à taille de liste identique. Pour E74-B5, les deux effets ont une ampleur comparable. [Les 32 décompositions](effets.csv) permettent de refaire ce calcul.

B29 E131 était devant fin juin, avec 5 583 USD contre 4 944 USD. Fin septembre, il était passé derrière, avec 4 774 USD contre 5 132 USD. Au total il ouvre 199 positions contre 190. Sur l’année, les écarts de résultat par titre incluent STX (−344 USD), RVMD (−226 USD) et FLEX (−168 USD), en partie compensés par SANM (+504 USD) et VSEC (+272 USD). Les différences de montant et de date d’achat s’ajoutent aux changements de titre. [Contributions par symbole](contributions.csv) · [Courbes quotidiennes](courbes.csv)

Sur les [1 638 228 observations communes hors entraînement](oracle_commun.csv), l’AUC d’Oracle passe de 0,78861 à 0,78843. Sa capacité à classer les mouvements importants reste très proche. Pour 2026, 1 593 des 1 601 modèles individuels LONG communs ont même une empreinte identique. Le classement Oracle, les présélections et les pondérations modifient pourtant les positions prises.

Parmi les [choix LONG](decisions_long.csv), 2 051 couples date-titre sont communs. Sur les choix propres à chaque lot dont le résultat est mesurable, 31,65 % sont positifs pour la référence contre 24,11 % pour E131. Les résultats individuels ne sont pas disponibles pour 99 choix dans chaque lot. [Détail par trimestre](trimestres.csv) · [Sélections](selection.csv)

## Qualité et compatibilité

- Les [contrôles des cours](controle_cours.csv) confirment les corrections sur NVDA, SBS et KLAC. Les 1 626 titres sont présents sur les [251 séances](couverture.csv). Les [422 titres signalés](alertes_marche.csv) sur sept ans comprennent des variations de prix ou de volume à examiner. Six historiques présentent des trous internes avant 2026. Aucune série ne s’arrête avant le 31 décembre 2026.
- Pour 2027, **1 500 titres sur 1 626** disposent d’un modèle individuel LONG qualifié chez E131, contre 1 499 pour la référence sur le même périmètre. KLAC est le titre supplémentaire. Les 126 autres ne remplissent pas les seuils d’historique ou de représentation des deux classes. Les modèles annuels 2027 n’ont pas encore de performance mesurée. [Disponibilité par titre](disponibilite_long.csv) · [Empreintes des modèles LONG](modeles_long.csv)
- Le [contrôle des contrats](lots.json) valide le chargement P2-P4 pour le 4 janvier 2027. E53 reste lié au modèle actif et la signature E110 change avec le lot. E74 et E80 ont des hypothèses sur les 179 places. Une bascule nécessiterait de traiter ces dépendances et la continuité prospective.
- L’univers nettoyé a été déterminé après la période évaluée. Ce biais de survivance et l’utilisation répétée de 2026 limitent la portée des conclusions. Avec des blocs de vingt séances, l’[intervalle simulé des écarts de B29](incertitude_b29.csv) va de −42,78 à +29,37 points. Le candidat ne fournit pas de motif suffisant pour remplacer la référence.

## Transfert manuel sur un autre PC

Copier le dossier local `backups/E131-5a75ad` contenant le modèle allégé, `model_training_batch.sql`, les empreintes et une notice. Après synchronisation du projet et des listes E130, placer le sous-dossier `model-factory-20270101153028-5a75ad` sous `artifacts/models` sur la cible. Exécuter le SQL dans MySQL sur la cible. L’insertion est conditionnelle à l’absence de la fiche. Une fiche existante reste inchangée.

Les 6 249 fichiers de prédiction et la fiche SQL ont été vérifiés sur le PC source. Ce dossier manuel en clair est à conserver en lieu privé. Il ne contient aucun cours, score historique, portefeuille ou paramétrage d’activation. Les données locales corrigées restent nécessaires pour reproduire les résultats. Le modèle actif, les comptes et les journaux prospectifs ont été conservés.
