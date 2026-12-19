# B TOP10 — sortie après invalidation de cassure en première séance

Statut au lancement du 7 décembre 2026 : deux replays de recherche en cours. Aucun réglage de production modifié. Cette adaptation fait suite à la vidéo Toutiao `7715115432453898767`, consacrée à Tito Adhikary ; elle ne prétend pas reproduire ses opérations sur options.

## Hypothèse et règle figée

L'objectif est de mesurer une invalidation précoce d'un scénario déjà présent lors de l'achat, en conservant la sélection et les protections du témoin.

1. Après la clôture du signal J, calculer une résistance égale au maximum des hauts de J−20 à J−1. Exiger vingt séances de hauts positifs disponibles ; J est exclu de ce maximum.
2. Seuls les signaux dont la clôture J dépasse strictement cette résistance sont concernés. Les autres signaux B restent inchangés.
3. Tous les candidats B suivent l'admission native à l'ouverture J+1, sous réserve du capital et du risque. Cette expérience n'ajoute pas de filtre d'achat ni d'attente de confirmation.
4. Après la première séance réellement détenue, si la clôture J+1 est strictement sous la résistance figée et qu'une quantité reste détenue, programmer la vente de cette quantité à l'ouverture officielle J+2.
5. Les stops existants restent actifs pendant la première séance et la nuit. À J+2, un stop déclenché par le gap est traité avant la nouvelle sortie. Il n'y a pas de double vente, de vente rétroactive à la clôture ni de substitution par une ouverture ultérieure plus favorable.
6. La quantité est rapprochée du portefeuille avant vente ; les protections sont annulées et confirmées, puis la sortie passe dans le journal et la comptabilité natifs du replay. Le solde est disponible avant les nouvelles admissions de la séance.
7. L'égalité avec la résistance conserve le parcours normal. Historique ou clôture inconnus : conserver le parcours natif et consigner le motif. Aucun titre n'est effacé sur la base de son futur.

L'horizon originel n'est jamais modifié : les positions sans invalidation gardent SL5, sans TP ni trailing, avec sortie open11. Pas de nouvelle interdiction de réentrée : les règles natives de concentration et de pertes consécutives restent en place, et peuvent autoriser un nouvel achat du même titre à l'ouverture de sa vente.

## Référence et conditions

- B TOP10 corrigé, modèles et signaux annuels archivés : TOP10 % Oracle H10 → TOP10 LONG per-symbol B29, score >0,50 et AUC de calibration ≥0,50.
- Période continue : 1er janvier 2021–1er octobre 2026. Capital initial 4 000 dollars, aucune remise à zéro annuelle.
- Entrée quotidienne J+1 sans confirmation ; position complète entière ; risque par entrée 1,25 %, poids maximal 20 %, vingt positions, minimum notionnel 50 dollars ; plafond de risque des nouvelles entrées 1×, capacité du compte margin 2×.
- Frais : 8 points de base par achat et par vente ; financement et autres règles natifs conservés. B4, volatilité cible, régime, facteurs, corrélation, limites sectorielles et anti-SL ne sont pas ajoutés.
- Témoin attendu : 15 894,14 dollars, +297,35 %, DD intraday −40,99 %, 1 419 trades clôturés. Les courbes, trades et événements doivent être reproduits exactement avant consolidation.

Sources économiques : `artifacts/research/us_q051_price_repair/20261129-v1`. Le code natif n'est pas modifié : un adaptateur isolé ajoute uniquement une observation après la réconciliation de clôture et une exécution après les ordres déjà actifs à l'ouverture. Les appels réseau sont interdits pendant le replay, SQL partagé en lecture seule, aucun accès broker.

## Contrôles et fréquence initiale

Neuf tests initiaux couvrent causalité du niveau, données manquantes, stop maintenu la nuit, ouverture suivante avec gap, frais, horizon immuable, annulation non confirmée et identité du témoin sur un petit replay. Deux tests supplémentaires bout en bout vérifient la priorité du stop dans l'adaptateur ainsi que l'ordre vente puis réentrée native.

Le lancement a détecté une conversion LF → CRLF du seul ancien script de recherche. Son empreinte après normalisation des fins de ligne correspond exactement à l'empreinte archivée ; les 39 autres sources scellées sont identiques. Ce cas précis est documenté et rescellé uniquement dans le nouveau protocole. Les anciens fichiers et manifestes ne sont pas modifiés ; toute autre différence fait échouer le contrôle.

Sur les 10 492 signaux B, 553 ont une clôture J au-dessus de la résistance, tous avec historique qualifié. Parmi les 1 419 trades clôturés du témoin archivé, 63 sont issus de ces cassures ; 11 sortent déjà dans la première séance par le parcours natif. Seuls **8** autres présentent la clôture d'invalidation recherchée. Ce sont des comptes de fréquence initiaux, pas le nombre final de sorties de la variante, dont le capital et les admissions peuvent diverger.

L'effectif est trop faible pour établir une efficacité robuste. Il ne sera pas augmenté après observation des rendements en modifiant le niveau, la durée ou le seuil.

## Exécution et sorties

Commande de reprise du coordinateur :

```powershell
.venv\Scripts\python.exe -X utf8 -u -m scripts.research.us_b_failed_breakout_20261207 --phase all
```

Racine : `artifacts/research/us_b_failed_breakout/20261207-v1`.

- `protocol.json` : paramètres, empreintes et requalification des fins de ligne.
- `progress.json` : suivi global ; `variants/CONTROL/cases/B/progress.json` et `variants/INVALIDATION/cases/B/progress.json` : séances rejouées.
- `candidate-audit.parquet`, `candidate-counts.csv` et `original-closed-holdings-frequency.csv` : périmètre et fréquence.
- Après réussite : `comparison.csv`, `annual-comparison.csv`, `comparison.png`, `matched-control-exits.csv` et `validation.json`.
- Dans chaque résultat : `invalidation-decisions.csv`, trades, événements, capital quotidien, capital intraday, frais, statistiques de détention et exposition.

Le diagnostic à quantités fixes rapproche les ventes anticipées des issues originales pour compter les gagnants coupés et pertes évitées. Il ne se somme pas en un rendement de portefeuille et n'attribue pas le financement par position. Le replay complet mesure séparément les effets du capital libéré et des réentrées.

Les périodes ont déjà été explorées, l'univers est rétrospectif, les historiques révisés et la couverture intraday partielle avec secours OHLC. Une validation comptable PASS ne constitue pas une certification de parité live ou un nouvel échantillon indépendant.

## Résultats consolidés — terminé le 7 décembre à 14h36

Après une interruption des premiers processus vers 19 %, les deux replays ont été relancés depuis le début, sans changement des règles, dans un processus local indépendant. Les deux cas sont terminés ; les validations de comptabilité et de prix sont PASS, le témoin est reproduit exactement et aucun horizon natif n'a été modifié.

| Cas | Capital final | Rendement | DD maximal intraday | Gagnants | Trades clôturés | Sorties anticipées |
|---|---:|---:|---:|---:|---:|---:|
| B TOP10 témoin | 15 894,14 $ | +297,35 % | −40,99 % | 37,63 % | 1 419 | 0 |
| Cassure invalidée première séance | 14 082,15 $ | +252,05 % | −49,71 % | 38,12 % | 1 401 | 5 |

La variante perd 45,30 points de rendement et aggrave le drawdown de 8,72 points, malgré un taux gagnant légèrement supérieur. Les cinq sorties effectivement exécutées ne constituent pas un échantillon robuste ; cette règle ne mérite pas de promotion en production.

Le diagnostic séparé sur les huit positions du témoin concernées trouve trois gagnantes sous le parcours normal et aucune avec la sortie précoce. L'écart de PnL cumulé, à quantités originales fixes et ouverture journalière canonique, est de −3,91 dollars, hors attribution du financement. Ce montant n'est pas l'écart des portefeuilles complets : les réallocations, admissions, quantités et contraintes natives créent ensuite des chemins différents. Le replay utilise ses prix d'ouverture observés natifs, avec le secours journalier déjà déclaré ; le diagnostic canonique ne certifie pas des prix de fill exactement identiques.

Courbes : [comparaison du capital et du drawdown aux clôtures](../../artifacts/research/us_b_failed_breakout/20261207-v1/comparison.png). Résultats détaillés : [comparaison globale](../../artifacts/research/us_b_failed_breakout/20261207-v1/comparison.csv), [comparaison annuelle](../../artifacts/research/us_b_failed_breakout/20261207-v1/annual-comparison.csv), [diagnostic des huit positions d'origine](../../artifacts/research/us_b_failed_breakout/20261207-v1/matched-control-exits.csv).

Aucun changement en production, aucun entraînement, appel fournisseur ou ordre broker. Le verdict concerne cette règle précise, pas toutes les invalidations de cassure possibles ni les opérations sur options de la vidéo.
