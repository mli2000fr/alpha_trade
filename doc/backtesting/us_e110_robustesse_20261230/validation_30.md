# E110 — Validation prospective des 30 portefeuilles virtuels

Protocole du 30 décembre 2026, version 1. Il remplace la validation limitée à quatre profils. Les 30 portefeuilles démarrent la mesure sur la même clôture. E98-B sert de référence aux 29 autres. Aucun profil ne peut être ajouté ou retiré en fonction de ses performances.

## Lire le résultat

Dans **Portefeuilles virtuels → E110**, le compteur avance à l’étape 10 de `us_pipeline`. Chaque bilan est téléchargeable en CSV. Les comptes ont leurs propres liquidités, positions, exécutions simulées et frais. Ils peuvent partager des signaux. Le capital configuré au lancement de ce protocole est de 5 000 $ par compte.

| Échéance | Ce que fait E110 |
|---|---|
| Préparation | Attend la fin des 20 séances de préparation des pilotes concernés. La première clôture commune prête fixe les 30 soldes de départ. |
| 60 variations communes | Affiche les mesures descriptives. Aucun test, aucune élimination, aucun changement de règle. |
| 120 variations communes | Compare les 29 stratégies à E98-B en une seule analyse. Chaque ligne reçoit une conclusion. |
| Ensuite | Les deux bilans restent figés. Les portefeuilles continuent à publier leurs opérations habituelles. Pour approfondir un cas incertain, définir une nouvelle échéance avant d’examiner les données supplémentaires. |

Une stratégie peut présenter un avantage significatif avec un gain net positif, un avantage relatif avec un rendement nul ou négatif, ou un avantage non démontré. Un écart constant est déclaré non concluant. La référence ne reçoit aucune valeur p. **Il est possible qu’aucune stratégie ne se distingue.** Aucune conclusion ne passe d’ordre, ne remplace un modèle ou ne modifie les règles d’Alpaca PAPER.

Exemple fictif. Une stratégie perd 2 % et E98-B perd 8 %. L’écart de 6 points joue en faveur de la stratégie, qui a tout de même perdu de l’argent. Les deux rendements finaux seuls ne permettent pas de calculer la significativité.

## Groupe fixé avant la première clôture

| Groupe | Comptes |
|---|---|
| Référence | E98-B |
| Profils de base | B, T3, P1-A, P1-B, P2, P4, P1-A-P3B, P2-P4, P2-P4-MIXED |
| E28 à E56 | E28-B29, E28-E26, E33, E37, E42, E43, E53, E55, E56 |
| E74 à E80 | E74-C5, E74-C5-D, E74-B5, E74-B5-C, E80-C, E80-D |
| E83 et suivantes hors référence | E83-A, E83-D, E87-B, E96-C, E105-B |

Les 21 journaux sources regroupent parfois plusieurs comptes. Une clôture manquante suspend le compteur pour cette date. La prochaine publication complète inclut les transactions intermédiaires vérifiées. La variation entre les deux clôtures communes reste un seul intervalle, même s’il couvre plusieurs séances. Les trous sont indiqués dans le bilan. Les rendements intermédiaires et les creux absents ne sont pas reconstruits.

## Critères et limites

Le critère principal est la moyenne des écarts de croissance logarithmique nette par intervalle commun. Pour chaque stratégie, on soustrait au logarithme du rapport entre ses deux soldes successifs celui d’E98-B sur les mêmes dates. La somme des écarts compare les performances composées, même si les soldes de fin de préparation diffèrent.

L’hypothèse testée pour chaque profil est que son avantage moyen est nul ou négatif. On retient un avantage si le rendement cumulé dépasse celui d’E98-B et si la valeur p ajustée est au plus 0,05. Le gain net doit aussi être positif pour obtenir la mention correspondante. Un écart dont l’amplitude ne dépasse pas 10⁻¹⁴ reste sans conclusion statistique.

Le calcul applique la version de base de la procédure descendante de [Romano et Wolf, *Econometrica*, 2005](https://users.ssc.wisc.edu/~behansen/718/RomanoWolf2005.pdf), sans division par une erreur type. Les trois étapes suivantes utilisent les paramètres fixés pour E110.

1. Centrer chaque série d’écarts sur sa moyenne observée.
2. Générer 9 999 répétitions avec la graine 110. Chaque répétition tire 24 blocs circulaires de cinq intervalles. Les 29 séries partagent les mêmes tirages pour préserver leurs dépendances.
3. Trier les moyennes observées par ordre décroissant. À chaque rang, comparer la moyenne observée au maximum des moyennes simulées des stratégies encore en lice. Compter les dépassements, égalités incluses, puis calculer `(1 + nombre de dépassements) / 10 000`. Conserver le maximum cumulé de ces valeurs p.

La correction vise à limiter à 5 % le risque d’au moins une fausse détection dans cette famille, sous les hypothèses de la méthode. Cette protection est asymptotique. Un échantillon de 120 intervalles, des données manquantes, une dépendance longue ou un changement de régime peuvent limiter sa fiabilité. Une valeur p ajustée de 0,03 ne donne pas une probabilité de réussite future de 97 %. La comparaison avec E98-B ne démontre pas qu’un profil bat tous les autres.

Les mesures suivantes aident à interpréter le résultat sans multiplier les tests.

| Mesure | Interprétation |
|---|---|
| Rendement et recul maximal | Variation nette depuis le solde de départ et pire baisse depuis un sommet de clôture commune. |
| Frais et transactions | 0,08 % du montant par côté, déjà intégré aux soldes. Chaque exécution compte. Les achats sont regroupés par date et titre pour comparer les quantités. |
| Sharpe annualisé | Moyenne des rendements simples quotidiens divisée par leur écart type, multipliée par √252, taux sans risque nul. Les intervalles de plusieurs séances sont exclus. |
| Régularité mensuelle | Nombre de mois positifs parmi les mois observés, entre dernières clôtures disponibles de mois consécutifs, hors premier et dernier mois potentiellement partiels. |
| Marché en baisse | Rendement composé des séances consécutives pour lesquelles SPY avait déjà perdu plus de 2 % sur les 20 séances précédentes. |
| Concentration et réussite | Part des trois meilleures ventes dans les gains positifs et proportion de ventes gagnantes parmi les clôtures de positions. Une case vide indique une mesure indisponible. |

## Traçabilité

Le nouveau journal est `artifacts/q051_paper/e110-validation-v1-500000c/` pour 5 000 $. Le suffixe représente le capital en centimes. Les anciens journaux descriptifs ne sont pas requalifiés. La première ligne conserve le protocole. Chaque publication vérifie les empreintes des sources, des fichiers surveillés et des manifestes du lot. En cas de divergence, consulter le journal de l’étape 10. Une réinitialisation volontaire des comptes virtuels efface aussi les bilans et relance la préparation.

Voir le [calcul statistique](../../../service/q051_paper/e110_validation.py), la [collecte des 30 comptes](../../../service/q051_paper/e110_panel.py) et l’[audit historique E110](README.md).

Les tests utilisent des comptes synthétiques et ne lancent aucun batch de trading.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m pytest --no-cov -o addopts= -q tests/test_e110_validation.py tests/test_e110_panel.py tests/test_e110_observation.py
```
