# Trading-R1 et B29 — audit du 23 décembre 2026

**Décision proposée.** Conserver la sélection et les sorties B29. Tester en parallèle si une information nouvelle, vérifiable et défavorable permet d’identifier certains futurs stops parmi les candidats LONG. Aucune preuve actuelle de gain avec le modèle publié sur cet univers.

## Ce que l’on peut réutiliser

Les auteurs combinent apprentissage supervisé et apprentissage par renforcement GRPO. Ils évaluent la qualité de présentation, l’appui sur les sources puis la décision financière. La méthode traite plusieurs horizons, avec une échelle en cinq classes adaptée à la volatilité. Pour B29, l’intérêt serait de relier une modification de la trajectoire à une information datée, par exemple une baisse de prévisions de l’entreprise. La qualité d’une explication et la rentabilité d’une sélection doivent être mesurées séparément. [Article de Xiao et al., sections 3 à 5 et annexes](https://arxiv.org/pdf/2509.11420) · [Présentation de Tauric](https://tauric.ai/research/trading-r1)

Le [dépôt officiel](https://github.com/TauricResearch/Trading-R1) fournit une application d’analyse avec plusieurs fournisseurs. La [documentation d’inférence](https://docs.tauric.ai/ai/model-inference) présente un identifiant public, `tauric`. Je n’ai trouvé ni poids officiels téléchargeables du modèle évalué dans l’article ni garantie que cet identifiant désigne exactement cette version. Une réponse de l’application avec un autre fournisseur ne reproduit pas l’expérience. Réentraîner le modèle serait disproportionné à ce stade. La section 4.1 de l’article indique huit H100 pour l’étape supervisée et huit H200 pour le renforcement.

## Limites du transfert

- Les [tableaux 3 et 4](https://arxiv.org/pdf/2509.11420#page=13) couvrent NVDA, AAPL, MSFT, AMZN, META et SPY de juin à août 2024. Les rendements cumulés annoncés vont de +2,38 % à +8,08 % selon l’actif. Les auteurs comparent principalement des modèles de langage avec possibilité de vente à découvert. Aucun portefeuille B29 n’est évalué.
- Le texte indique que les trois mois ont été réservés au test, mais décrit un corpus de janvier 2024 à mai 2025. Les dates ne permettent pas de vérifier un apprentissage exclusivement antérieur au test. Le corpus contient environ 100 000 exemples sur 14 actifs, ce qui ne représente pas autant d’événements boursiers indépendants. Les [travaux de Glasserman et Lin](https://arxiv.org/abs/2309.17322) expliquent le risque de mémorisation des événements historiques par les modèles de langage.
- Pour AAPL, la [présentation des auteurs](https://tauric.ai/research/trading-r1) évoque un recul inférieur à GPT-4.1. Le tableau 3 du [PDF](https://arxiv.org/pdf/2509.11420#page=13) donne au contraire 3,68 % pour Trading-R1 et 2,89 % pour GPT-4.1. Ne pas généraliser l’amélioration du risque.
- Dans les archives [E22](../us_e22_sorties_20261223/README.md), 858 achats B29 à 0,08 % par côté portent sur 257 titres. Seuls neuf achats NVDA et deux META recoupent les six actifs publiés. Aucun des 43 achats de juin à août 2024 ne les concerne. Cette comparaison mesure le recouvrement, sans établir l’échec du modèle sur d’autres titres.

## Vérification locale sur les prix

La [section 3.5 et l’algorithme S1](https://arxiv.org/pdf/2509.11420#page=31) ne donnent pas la même lecture temporelle. Le texte parle de rendements futurs pour fabriquer les cibles d’apprentissage. La formule de l’annexe compare le prix lissé courant à un prix passé et calcule les seuils sur les observations valides sans préciser ici la séparation temporelle. Il serait imprudent de copier cette procédure telle quelle dans le batch.

J’ai évalué uniquement la lecture rétrospective de la formule comme indicateur de tendance. Ce calcul ne produit aucune prédiction de Trading-R1. Il ne teste ni son analyse de texte ni le renforcement.

- Cours locaux corrigés des divisions identifiées par le moteur B29. Calcul à la clôture précédant l’achat avec moyenne mobile exponentielle de portée 3, variations à 3, 7 et 15 séances, divisées chacune par leur écart-type sur 20 séances. Pondérations de 30 %, 50 % et 20 %.
- Adaptation locale pour éviter l’utilisation du futur. Chaque titre est comparé aux 252 séances précédentes, avec au moins 126 scores antérieurs valides. Les seuils de 3, 15, 53 et 85 % correspondent aux percentiles de l’article. J’ai vérifié que couper les archives à la fin de chaque année de 2022 à 2025 ne modifie aucun score ni aucune classe déjà calculés.
- Les deux classes basses sont regroupées, de même que les deux hautes. Ces catégories mesurent une position dans l’historique propre à chaque titre. Elles ne donnent pas nécessairement le signe de la variation. Les résultats utilisent les gains nets effectivement simulés de B29 sur 854 positions clôturées, quatre positions ouvertes exclues.

| Classe de trajectoire avant achat | Opérations | Sorties au stop | Gains ≥ 15 % | Rendement net moyen par opération |
|---|---:|---:|---:|---:|
| Basse | 287 | 57,84 % | 41 sur 287 | +1,16 % |
| Intermédiaire | 337 | 48,96 % | 36 sur 337 | +1,71 % |
| Haute | 230 | 54,78 % | 18 sur 230 | +0,57 % |
| Ensemble | 854 | 53,51 % | 95 sur 854 | +1,22 % |

Le groupe bas a davantage de stops, mais aussi 41 des 95 grands gagnants. Un veto sur cette seule base les aurait tous écartés. Le classement varie selon les années. Parmi les entrées du 28 novembre 2024 au 8 avril 2025, les trois groupes perdent en moyenne respectivement 1,52 %, 1,63 % et 3,03 %. Le groupe haut ne compte que douze opérations sur cette période. La mesure porte sur les positions entrées dans cet intervalle jusqu’à leur sortie, sans limitation à la dernière clôture de la période.

Ces rendements individuels ne sont pas un rendement de portefeuille. Les opérations se chevauchent et l’échantillon est déjà filtré par B29. Aucun seuil n’est conseillé à partir de cette exploration, sans simulation d’un nouveau portefeuille ni validation sur des dates inédites.

[Résultats détaillés par année](results.csv) · [Entrées et résultats individuels](entries.csv) · [Empreintes des données et du script](checks.json) · [Script reproductible](../../../scripts/research/us_trading_r1_audit.py)

## Proposition d’essai indépendant

1. Observer les candidats LONG avant l’ouverture, sans influer sur les ordres. Réutiliser les [contextes du filtre Q051](../../../service/q051_paper/llm_filter.py) et les [sources horodatées](../../../service/llm_directional/fresh_evidence.py). Le filtre existant peut retirer des candidats. L’essai doit enregistrer ses propres avis sans appeler la fonction qui applique les exclusions.
2. Distinguer une baisse accompagnée d’une annonce défavorable d’une simple correction sans fait nouveau. Retenir notamment les publications SEC et les révisions d’objectifs publiées par l’entreprise. Exiger une référence précise, l’heure de publication et de réception, un fait nouveau, les éventuels éléments contraires et une abstention si les sources sont insuffisantes. Éviter les doublons de dépêches. EODHD reste désactivé.
3. Enregistrer à l’avance les avis avec le même dossier pour le filtre GPT existant et le modèle candidat. Séparer B29 seul, B29 avec les prix seuls, B29 avec extraits factuels et B29 avec interprétation du modèle. En cas d’indisponibilité, conserver B29 et mesurer le taux d’abstention. L’[ancien comparatif v12](../us_b_qualification_20261212.md) ne disposait que de quatre dates échues et donnait dix gagnants sur vingt dans chacun des deux TOP5.
4. Avant toute activation, comparer les pertes évitées, les grands gagnants éliminés et les coûts d’inférence, d’abord à achats imposés puis avec trésorerie et places recalculées. Prévoir deux niveaux de frais, un témoin qui écarte autant de titres au hasard, des tests par blocs de séances et une période prospective réellement nouvelle. Pour l’étude des sorties après achat proposée en E23, isoler la contribution d’une nouvelle information apparue depuis l’entrée.

Commande locale depuis la racine du projet

~~~powershell
.\.venv\Scripts\python.exe -m scripts.research.us_trading_r1_audit
~~~

Aucun appel d’inférence, aucun envoi des données du projet à un modèle externe, aucune modification du pipeline, aucun ordre.
