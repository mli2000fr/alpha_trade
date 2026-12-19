# Réalisme des stratégies de la comparaison Q051 et SPY

<!-- CORRECTED_REPLAYS_PUBLISHED_20261129 -->

## Mise à jour après les replays corrigés

Les dix replays ont terminé et passé les contrôles de prix réalisés, comptabilité et cumul annuel. La popin affiche désormais les huit stratégies rejouées, avec la même courbe SPY. **Le meilleur compromis historique parmi ces recettes est maintenant Vol20 + régime TOP10 : +162,74 %, DD intraday −17,58 % et DD aux clôtures −16,80 %.** B seul et B + anti-SL restent les candidats plus offensifs (respectivement +297,35 % / DD −40,99 % et +303,52 % / DD −34,98 %). La simplicité des règles et les réserves sur l’anti-SL justifient de garder B seul dans les choix par défaut.

Q051 TOP10 corrigé vaut +201,55 % ; plafond avec attente corrigé +242,70 %. Vol20 TOP5 vaut +126,71 %. Les deux fenêtres de 60 séances valent +126,74 % sans anti-SL et −10,01 % avec anti-SL. Ces résultats supplantent les anciens chiffres affectés par DD/MLI.

Les cinq choix par défaut sont SPY, Vol20 TOP5, Vol20 TOP10, Q051 TOP5 et B seul. Ce choix est indépendant du classement des rendements. La qualification porte sur les prix du replay ; les anciens scores ML sont conservés et la disponibilité historique de tout leur corpus n’est pas certifiée. Les limites d’exécution simplifiée, de quantités sur prix ajustés, de conversion et de couverture 5m restent présentes. Aucun résultat n’est certifié identique au live.

[Tableau complet avant et après correction](q051_prix_corriges_20261129.md). **Le texte ci-dessous est l’audit initial des anciennes archives ; les mentions « à rejouer » décrivent leur statut avant cette correction.**


Audit du 29 novembre 2026 des neuf courbes réellement raccordées à la fenêtre « Comparaison interactive des stratégies et de SPY ». Période : 1er janvier 2021 au 1er octobre 2026, capital initial de 4 000 USD, sans remise à zéro annuelle. Les deux études récentes de fenêtres de 60 séances ne font pas partie de cette fenêtre ; une réserve les concernant figure à la fin.

**Dans les archives actuelles, Volatilité 20 % + régime TOP5 est le compromis prudent le plus défendable. B seul est le candidat actif plus offensif dont les fenêtres de prix exécutées sont mieux qualifiées. SPY reste le plus simple à reproduire. Plusieurs résultats TOP10 classiques comportent des erreurs de base de prix et doivent être rejoués avant de servir de référence.** Ces appréciations portent sur la crédibilité des archives et la facilité de mise en œuvre, pas sur une prévision de rendement.

## Comparaison des neuf courbes

Les performances ci-dessous sont les chiffres archivés, pas des performances corrigées. Le DD des stratégies est celui du replay intraday, partiellement fondé sur des protections journalières. SPY n’a qu’un DD aux clôtures. Comparer aussi les colonnes de même fréquence dans les fichiers de l’audit.

| Courbe | Rendement archivé | DD archivé | Exposition moyenne | Appréciation du réalisme |
| --- | ---: | ---: | ---: | --- |
| SPY | +103,56 % | −25,36 % aux clôtures | Achat conservé | Mise en œuvre la plus simple ; cours seuls, sans dividendes ni frais |
| Q051 témoin TOP5 | +206,51 % | −36,89 % | 83,43 % | Entrée simple ; risque élevé et marge nette sur coûts limitée ; pas d’anomalie d’échelle identifiée par le contrôle ciblé |
| Vol20 + régime TOP5 | +125,98 % | −24,29 % | 44,76 % | Premier candidat prudent ; règles observables et moins de capital exposé ; reste exploratoire |
| Vol20 + régime TOP10 | +150,90 % | −17,58 % | 45,67 % | Recette intéressante à retester ; chiffres affectés par le faux gain DD, non retenus comme preuve de supériorité |
| Q051 témoin TOP10 | +280,94 % | −40,45 % | 88,72 % | Trois trades DD/MLI à bases de prix incompatibles ; rendement et risque à recalculer |
| Témoin apparié B, 24 variables | +129,06 % | −39,12 % | 88,14 % | Contrôle méthodologique utile ; prix exécutés mieux qualifiés, équilibre économique peu favorable |
| B seul, 29 variables TOP10 | +297,35 % | −40,99 % | 87,63 % | Candidat offensif le plus défendable pour une validation ; exécution simple et fenêtres de prix contrôlées, mais DD très élevé |
| B + anti-SL TOP10 | +303,52 % | −34,98 % | 84,57 % | Résultat séduisant mais modèle supplémentaire, une discordance de label et effet annuel instable ; avantage à confirmer |
| Q051 TOP10 plafond, attente deux séances | +364,84 % | −46,26 % | 88,61 % | Priorité faible en l’état : prix DD/MLI incompatibles, exécution plus complexe et disponibilité 5m qualifiée après coup |

« Pas d’anomalie identifiée » ne signifie pas que toutes les données historiques sont certifiées. Le contrôle supplémentaire compare les extrémités des trades ouverture→ouverture à la base quotidienne cohérente utilisée par la famille B. Il ne certifie ni tous les prix intraday ni tout l’historique d’apprentissage.

## Des erreurs de prix changent la lecture des meilleurs rendements

### DD en juin 2026

Le témoin TOP10 achète 54 unités de DD le 3 juin à 48,38 et les revend le 17 juin à 145,08. Il enregistre +199,56 %, soit +5 213,44 USD nets sur ce seul trade. Or la base quotidienne cohérente de B donne 145,14 à l’entrée et 145,08 à la sortie : environ −0,04 % sur les deux ouvertures, avant coûts. L’entrée de l’ancienne archive est divisée par trois, la sortie ne l’est pas.

Le même problème produit +1 062,00 USD dans Vol20 TOP10 et +5 020,35 USD dans le plafond avec attente. Le dépôt officiel de DuPont situe le regroupement 1 pour 3 au **24 juin 2026**, après ce trade : [rapport trimestriel SEC](https://www.sec.gov/Archives/edgar/data/1666700/000166670026000053/dd-20260630.htm). Un changement de convention de prix au milieu d’un lot ne crée pas un gain économique.

### MLI en juin 2026

Le témoin TOP10 enregistre notamment une entrée à 138,65 le 17 juin, puis une sortie à 68,895 le 22 juin, pour −50,43 %. La base B cohérente indique 69,33 puis 68,90, soit environ −0,62 % entre les deux ouvertures. Un autre trade MLI passe de 63,805 à 138,96 et affiche +117,53 %, également avec un changement d’échelle.

L’émetteur a annoncé une division 2 pour 1 dont les échanges ajustés étaient prévus au **1er juillet 2026**, après ces dates : [annonce SEC](https://www.sec.gov/Archives/edgar/data/89439/000008943926000025/mli-20260602.htm). Le problème touche gains et pertes ; sa correction peut donc modifier les deux sens du classement.

Le contrôle ciblé identifie un trade incompatible dans Vol20 TOP10, trois dans Q051 TOP10 et trois dans le plafond avec attente. Aucune de ces sept occurrences n’a été retrouvée dans les cinq autres stratégies actives par ce contrôle. La famille B dispose en plus de `price-window-validation.json`, sans réserve sur les fenêtres observées de ces cas, tout en conservant explicitement un statut de recherche.

Il faut rejouer les portefeuilles sur une convention cohérente. Soustraire simplement ces gains ou pertes du capital final ne corrige pas les tailles futures, le cash disponible, les refus, les sorties et la capitalisation des profits. Aucun rendement corrigé n’est inventé dans cet audit.

## Pourquoi Vol20 TOP5 est le choix prudent le plus défendable en l’état

Le profil garde une entrée J+1 et une sortie open11 simples. Il ajoute deux règles fondées sur le passé : covariance sur 60 séances connues pour réduire les nouveaux achats, et autorisation d’achat lorsque SPY à J dépasse 98 % de sa moyenne 200 séances. Les positions déjà détenues ne sont pas liquidées par ces règles. La cible de volatilité de 20 % n’est pas un plafond de drawdown.

Son exposition moyenne est de 44,76 %, contre 83,43 % pour le témoin TOP5. La volatilité annualisée des rendements de clôture mesurée est de 17,10 %, contre 30,49 % pour ce témoin et 16,70 % pour SPY. Son DD aux clôtures est de −23,40 %, comparé à −25,36 % pour SPY. Ces différences sont des observations historiques, pas une limite garantie pour la suite.

Il faut accepter une progression irrégulière : son capital peut rester sous un précédent plus haut pendant **844 jours calendaires** sur cette archive, et 2025 ne rapporte que +1,84 %. Son meilleur équilibre de risque ne le transforme pas en rendement annuel régulier. Le benchmark SPY omet les dividendes, ce qui rend son rendement incomplet ; un avantage en rendement total ne peut être certifié par cette comparaison.

TOP10 avec ces protections mérite un nouveau replay sur prix corrigés, mais son +150,90 % et son DD −17,58 % ne doivent pas servir à le classer premier aujourd’hui.

## Pourquoi privilégier B seul pour valider une stratégie plus offensive

B ajoute cinq variables de volatilité aux 24 variables du modèle par titre. Il conserve les mêmes Oracles que son témoin apparié T0 et une entrée quotidienne simple. Il n’ajoute pas un budget de volatilité au portefeuille. Son contrôle de prix couvre les fenêtres de détention observées, avec zéro réserve déclarée, sans certifier tout le corpus historique.

L’avantage doit être mesuré face au **témoin apparié B à +129,06 %**, et non attribué à la comparaison directe avec Q051 classique à +280,94 %. Ces familles emploient des Oracles annuels différents. B contre T0 constitue une comparaison plus informative de l’ajout des cinq variables.

Le risque reste élevé : exposition moyenne 87,63 %, DD intraday −40,99 %, volatilité de clôture annualisée 32,03 %. Les cinq plus gros trades gagnants représentent 7,26 % du total des gains des trades positifs : le résultat ne se résume pas à un seul énorme gain dans cette mesure, mais cela ne constitue pas un test de robustesse hors échantillon.

B + anti-SL augmente le rendement cumulé de seulement 6,17 points et réduit le DD archivé d’environ 6,01 points face à B. Le taux gagnant gagne environ 0,49 point. Il ajoute toutefois une tête de modèle et un seuil calibré ; le contrôle d’événement conserve **une discordance sur 1 354 labels évaluables**. En 2025, B fait +14,04 %, tandis que B + anti-SL fait −14,49 %. L’effet n’est donc pas une amélioration uniforme de chaque période. Cela justifie une validation séparée avant de choisir la complexité supplémentaire. Les échecs d’autres variantes anti-SL ne réfutent pas à eux seuls ce modèle précis.

## Limites communes d’exécution et de validation

1. **Données historiques réellement disponibles.** Les poids annuels sont temporellement séparés de l’année test, mais l’univers de 1 790 titres est rétrospectif. Il manque une reconstruction intégrale, à chaque date, des titres cotés, négociables et de toutes les données alors connues. Hors échantillon temporel ne signifie pas disponibilité historique certifiée.
2. **Période réutilisée.** De nombreuses règles et variantes ont été étudiées sur 2021–2026. Même avec des modèles causaux, choisir la meilleure règle sur cette période n’est pas une nouvelle validation indépendante.
3. **Ouverture et dimensionnement idéalisés.** Le replay dimensionne avec l’ouverture observée et remplit au même cours. C’est une approximation d’exécution : connaître cette impression puis obtenir exactement le même prix n’est pas garanti. Le live doit définir une quantité avant l’envoi et accepter le prix réellement exécuté.
4. **Protections partiellement journalières.** Entre 13,53 % et 15,51 % des sorties clôturées de ces cas sont marquées `DAILY_OHLC`. L’ordre exact des événements et le DD pendant ces séances ne sont pas intégralement observés. Les 3 144 replis symbole-séance du témoin TOP10 ne sont pas 3 144 trades et ne donnent pas un pourcentage complet de couverture.
5. **Coûts conventionnels.** Les 8 points de base par côté sont comptabilisés, mais pas un spread et un impact propres à chaque ordre, ni toutes les latences, les refus et les exécutions partielles. Un stop ne garantit pas un prix d’exécution : [ordres Alpaca](https://docs.alpaca.markets/us/docs/orders-at-alpaca). Les gaps peuvent donc produire des pertes supérieures à 5 %, même après correction des anomalies de prix.
6. **Restrictions du courtier.** La présence d’un compte margin dans le replay n’est pas une certification des règles de marge, des titres admissibles ou des règles en vigueur chaque année. Ces cas autorisent aussi les sorties le jour d’entrée. Les règles PDT historiques et le cadre intraday de 2026 ne sont pas interchangeables : [évolution FINRA chez Alpaca](https://docs.alpaca.markets/us/docs/understanding-finras-new-intraday-margin-rule-and-the-end-of-pdt). Aucun refus courtier réel n’est rejoué exhaustivement.
7. **Surveillance nécessaire.** Les pannes du PC, du réseau, les interruptions de cotation et le délai réel de pose des protections ne sont pas reproduits complètement. Le paper broker lui-même omet notamment impact, latence et position dans la file : [documentation Alpaca Paper Trading](https://docs.alpaca.markets/us/v1.4.2/docs/paper-trading).

Le plafond avec attente ajoute une réserve propre : les achats tardifs ne sont admis que lorsque la journée 5m s’avère complète et compatible dans l’archive. Cela utilise une qualité de données connue après coup. Sur 1 451 achats, 27 utilisent une ouverture 5m après l’ouverture officielle. Le plafond évite le raccourci irréaliste « le plus bas a touché donc l’ordre a été exécuté », mais ne certifie ni l’accès en temps réel à cette impression ni un remplissage réel sous le plafond.

## Résistance descriptive aux coûts

Un calcul supplémentaire conserve exactement les trades, quantités et prix archivés et augmente seulement le coût par côté. Il ne recalcule pas le portefeuille, ses choix, ni la capitalisation des frais : ce n’est pas un nouveau backtest de rendement. Le profit factor est le rapport entre les gains nets des trades positifs et la valeur absolue des pertes nettes.

| Cas sans anomalie d’échelle identifiée par le contrôle ciblé | 8 pb par côté | 16 pb par côté | 24 pb par côté | 40 pb par côté |
| --- | ---: | ---: | ---: | ---: |
| Q051 TOP5 | 1,191 | 1,138 | 1,088 | 0,995 |
| Vol20 TOP5 | 1,302 | 1,243 | 1,188 | 1,086 |
| Témoin apparié B | 1,120 | 1,069 | 1,022 | 0,935 |
| B seul | 1,254 | 1,198 | 1,146 | 1,050 |
| B + anti-SL | 1,238 | 1,182 | 1,130 | 1,034 |

Dans ce contrôle limité, Vol20 TOP5 conserve davantage de marge relative sur les coûts que Q051 TOP5. L’anti-SL B ne relève pas ce ratio face à B seul. Les cas avec DD/MLI incompatibles sont exclus de cette interprétation, car leurs profits pollués rendraient le calcul trompeur.

## Ordre de validation proposé

1. Conserver SPY comme benchmark, en ajoutant un calcul en rendement total pour une comparaison économique complète.
2. Prendre Vol20 + régime TOP5 comme candidat prudent à vérifier en paper, sans promettre les chiffres archivés.
3. Prendre B seul comme candidat offensif distinct ; conserver B + anti-SL comme variante à valider, pas comme amélioration acquise.
4. Corriger la convention des prix et rejouer les trois archives TOP10 touchées avant de choisir entre TOP5 et TOP10 ou d’utiliser le plafond avec attente.
5. Sur les candidats retenus, confronter ensuite les décisions et les ordres paper : quantité approuvée, heure d’envoi, cours réel du fill, heure de pose du stop et sortie temporelle. Utiliser une période nouvelle qui n’a pas servi à choisir les règles.

Cet audit ne modifie aucun profil, modèle, paramètre de production, résultat archivé ou ordre. Aucun nouveau replay de portefeuille n’a été lancé.

## Réserve sur les deux essais récents de fenêtre de 60 séances

Ils ne sont pas dans la popin, mais réutilisent la base de prix classique. LONG60 contient un trade DD du 4 au 18 juin 2026, de 48,02 à 145,80, avec +4 295,50 USD enregistrés ; LONG60 + anti-SL enregistre +1 952,50 USD sur ce même parcours. La base cohérente donne 144,05 à l’entrée, et non 48,02. Les résultats +259,14 % et +35,65 % doivent donc eux aussi être requalifiés et rejoués. Leurs contrôles de chronologie et de comptabilité ont passé, ce qui ne valide pas ce changement d’échelle. Leur comparaison publiée précédemment était trop confiante sur la qualité des prix.

## Sources locales et reproduction de l’audit

- Inventaire effectif : `ihm/components/winner_profile_comparison.py`.
- Conditions et modèles : `doc/backtesting/guide_reconstruction_comparaison_q051.md` et ses annexes.
- Vérifications B : `artifacts/research/us_q051_feature_groups/20261116-lot1/price-window-validation.json`.
- Vérifications anti-SL : `artifacts/research/us_q051_b_early_sl/20261116-v1/post-run-review.json`.
- Audit reproductible : `scripts/research/audit_q051_comparison_realism_20261129.py`.
- Mesures, empreintes et trades concernés : `artifacts/research/us_q051_comparison_realism/20261129-v1/`.

Commande : `.venv\Scripts\python.exe -X utf8 -m scripts.research.audit_q051_comparison_realism_20261129`.

L’audit vérifie les courbes finales, les comptes de trades, les frais et les PnL, puis calcule les métriques de clôture, la sensibilité descriptive aux coûts et les écarts d’échelle aux ouvertures. Les empreintes des sources sont conservées dans `audit.json`. Aucune revue humaine indépendante ni certification de tout le corpus n’est revendiquée.
