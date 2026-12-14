# P5 — Coûts d’exécution par titre et par ordre

Étude du 14 décembre 2026. **Garder les coûts individualisés comme test de sensibilité. Ne pas appliquer la réduction automatique des achats dans le batch.** L’amélioration conjointe du rendement et du drawdown apparaît dans 8 comparaisons sur 30. Aucune des trois stratégies ne remplit le critère annoncé dans le [plan](../../artifacts/research/us_p5_execution_costs/20261214-v1/plan.json).

## Comparaison continue sur 1 443 séances

Du 4 janvier 2021 au 1ᵉʳ octobre 2026, 4 000 $ au départ, sans remise à zéro annuelle. Les propositions du pilote sont figées dans chaque profil. Le compte en actions entières est recalculé après chaque opération, avec cinq positions au maximum, 50 $ minimum, SL de 5 % et sortie à l’ouverture de la 11ᵉ séance. Les positions encore ouvertes sont valorisées à la dernière clôture. Les rendements sont cumulés, les drawdowns maximaux mesurés sur le parcours intraday disponible. Les séances avec repli journalier peuvent sous-estimer les pertes en cours de séance.

| Profil | Forfait 8 pb, rendement et DD | Coûts variables, rendement et DD | Coûts variables et demi-achat, rendement et DD |
|---|---:|---:|---:|
| P1-A | +231,50 % / −27,33 % | +226,81 % / −27,73 % | +217,24 % / −26,88 % |
| P4 | +232,44 % / −24,26 % | +228,93 % / −24,41 % | +216,45 % / −24,02 % |
| P2 brut | +334,82 % / −25,33 % | +329,20 % / −25,57 % | +309,65 % / −25,15 % |

![Capital et drawdown à la clôture](../../artifacts/research/us_p5_execution_costs/20261214-v1/comparaison.png)

| Profil à coûts variables | Capital final | Taux gagnant | Clôturés | Exposition moyenne | Coût simulé pondéré par le montant |
|---|---:|---:|---:|---:|---:|
| P1-A | 13 072,55 $ | 36,98 % | 1 060 | 73,27 % | 8,57 pb |
| P4 | 13 157,03 $ | 36,96 % | 1 058 | 68,79 % | 8,59 pb |
| P2 brut | 17 167,89 $ | 38,78 % | 1 034 | 75,92 % | 8,53 pb |

Sur P4, 253 des 2 121 opérations dépassent le minimum de 8 pb. Les [24 achats clôturés dont le coût simulé à l’entrée atteint 16 pb](../../artifacts/research/us_p5_execution_costs/20261214-v1/P4-costly-entries.csv) représentent 13 titres, 12 gagnants et 523,47 $ nets. Cette analyse après exécution est distincte du seuil appliqué sur le montant prévisionnel avant achat. Le résultat dépend aussi du capital disponible pour les opérations suivantes. La règle économise 96,24 $ de coûts simulés mais fait perdre 499,01 $ de capital final. L’écart de drawdown est d’environ 0,38 point avant arrondi.

## Données et limites

Sur 318 titres proposés par les pilotes, aucune cotation SIP qualifiée dans la table historique sur la période du replay. Beaucoup d’anciennes observations ont une paire de prix, mais la source et la qualification de séance sont absentes. Les 251 exécutions PAPER du 28 octobre au 10 décembre 2026 ne couvrent que 29 titres et sont postérieures. Un écart entre cours de décision et achat peut comprendre la variation nocturne. Aucune de ces données récentes ne sert au calcul historique.

Vérification séparée sur 6 951 paires acheteur/vendeur SIP qualifiées, horodatées dans les 15 dernières minutes de séance, du 9 novembre au 10 décembre 2026. Après 20 séances d’amorçage, 304 titres sur 23 jours, dont 303 observés au moins dix fois. La corrélation de rang entre demi-spread estimé et observé atteint 0,66 sur les médianes par titre et 0,54 en médiane par séance. Les demi-spreads médians observés progressent de 2,31 à 6,93 pb entre premier et dernier quintile. Les estimations correspondantes valent 0,72 et 5,26 pb. Le classement semble informatif mais le niveau est sous-estimé, surtout dans les groupes intermédiaires. Le spread en clôture ne mesure ni le prix à l’ouverture ni le glissement lors d’un stop. Le seuil de 16 pb reste expérimental.

## Hypothèses fixées avant les replays

- Un point de base (pb) vaut 0,01 %. Chaque exécution débite une fois le maximum entre 8 pb et la somme du demi-spread estimé et de l’impact. Le scénario de stress ajoute 10 pb à chaque débit. La référence à 8 pb reste donc un plancher conservateur par rapport à l’ancien forfait. Les données récentes ne calibrent aucun coefficient.
- Sur les 20 séances précédant l’opération, au moins 15 valides, σ est la racine de la moyenne des carrés des variations ouverture-clôture en pb. V est la médiane des volumes en dollars, calculés par clôture × volume. P est la dernière clôture. M est le montant exécuté en dollars. Demi-spread supposé = max(50/P, 0,5 × σ × √(10 000/V)). Impact supposé = 0,5 × σ × √(M/V). Les coefficients et le montant de référence de 10 000 $ sont des hypothèses internes. La [littérature sur l’impact des ordres](https://arxiv.org/abs/2105.00521) motive la forme en racine carrée sans valider les paramètres pour ces petits ordres. Si les données manquent, le scénario prévoit 18 pb. Aucun repli de ce type n’a été nécessaire.
- Avant l’entrée, estimer M avec le poids cible et le capital de la veille. À partir de 16 pb hors supplément de stress, diviser le poids par deux sans remplacer le titre. Calculer ensuite les coûts sur le montant réellement simulé. Le stop et le prix brut d’exécution restent ceux de la référence dans l’expérience principale. Tester aussi un forfait égal au coût moyen pondéré constaté après coup pour isoler l’effet de répartition des frais. Ce dernier contrôle ne peut pas servir de décision en temps réel.
- 3 profils × 5 capitaux (2 000, 4 000, 6 000, 8 000 et 10 000 $) × 2 niveaux de frais × 4 règles = 120 simulations. Les 30 références ont été reproduites à moins de 0,000001 près sur capital final, DD, frais, nombre de trades et taux gagnant. Pour retenir la règle, exiger un gain sur les deux métriques à 4 000 $ et pour au moins quatre capitaux sur cinq, sous les deux hypothèses de frais. Les scénarios partagent le même marché et ne sont pas des échantillons indépendants.
- Le DD est moins profond dans 29/30 comparaisons de la demi-taille aux mêmes coûts variables sans réduction. Avec P1-A et P4, 2/5 capitaux réussissent sur les deux métriques par niveau de coût, avec P2 aucun. En stress à 4 000 $, sans réduction, P1-A réalise +123,62 % / −31,02 %, P4 +130,04 % / −27,19 %, P2 +201,62 % / −28,72 %.
- Contrôle complémentaire décidé après la première comparaison, 60 simulations. Déplacer le prix exécuté du surcoût au-dessus de 8 pb et recalculer le SL sans double débit. À 4 000 $, P4 passe de +226,34 % / −24,20 % à +213,54 % / −24,14 % avec demi-achat. L’amélioration conjointe concerne 11 paires sur 30 et le DD seul ou conjoint 25 sur 30. Les stops peuvent changer de date, donc des hypothèses de coûts plus élevés ne réduisent pas mécaniquement chaque rendement final.

## Reproduction

Depuis la racine du projet, en utilisant les archives de [P4](us_p4_signal_decay_20261214.md) et de [P2](us_p2_joint_20261214.md). La première commande interroge uniquement la base US en lecture seule et peut être omise si les extractions de contrôle sont présentes.

```powershell
.venv/Scripts/python.exe -B -u -m scripts.research.us_p5_execution_costs_20261214_audit
.venv/Scripts/python.exe -B -u -m scripts.research.us_p5_execution_costs_20261214
.venv/Scripts/python.exe -B -u -m scripts.research.us_p5_execution_costs_20261214_check
.venv/Scripts/python.exe -B -u -m scripts.research.us_p5_execution_costs_20261214_fills
.venv/Scripts/python.exe -B -u -m scripts.research.us_p5_execution_costs_20261214_chart
```

[120 scénarios](../../artifacts/research/us_p5_execution_costs/20261214-v1/results.csv) · [Par année à 4 000 $](../../artifacts/research/us_p5_execution_costs/20261214-v1/annual.csv) · [Écarts appariés](../../artifacts/research/us_p5_execution_costs/20261214-v1/pair-deltas.csv) · [Prix d’exécution dégradés](../../artifacts/research/us_p5_execution_costs/20261214-v1/adverse-fills.csv) · [Contrôle SIP par titre](../../artifacts/research/us_p5_execution_costs/20261214-v1/sip-by-symbol.csv)

