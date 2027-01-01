# E127 · Faut-il remplacer le modèle US après les corrections de cours ?

**Décision du 1er janvier 2027 — conserver f84316 en exploitation.** Le réentraînement a réussi. Le candidat caa8e0 ne passe pas la validation de remplacement. Le rendement médian des écarts est proche de zéro dans le scénario principal et 23 comptes sur 32 connaissent une baisse plus profonde en 2026. B29 perd 615,17 USD par rapport à la référence. Le résultat change avec le capital de départ et les hypothèses d’exécution.

[Comparer les 32 courbes et les quatre scénarios](comparaison.html) · [Résultats annuels par compte](principal.csv) · [Synthèse](synthese.csv) · [Protocole avant résultats](protocole.md) · [Méthode et reproduction](methode.md)

## Ce que les années permettent de tester

Chaque portefeuille commence avec 5 000 USD le 4 janvier 2021. Les 1 255 séances jusqu’à fin 2025 utilisent les décisions historiques communes. Les deux lots fournissent des modèles LONG pour 2026 et 2027 seulement. Les 32 trajectoires historiques ont été rapprochées exactement de l’archive E126 jusqu’au 31 décembre 2025. **Seule l’année 2026 départage les lots dans les portefeuilles.** Le millésime LONG 2027 reste à évaluer sur de nouvelles séances.

En 2026, 199 séances de signaux entre le 2 janvier et le 16 octobre satisfont le seuil commun de 93 %. Dès le 19 octobre, 1 648 titres sur 1 788 et 1 646 sur 1 786 sont couverts. Aucune séance ultérieure de l’année ne satisfait ce seuil. Les dernières entrées datent du 19 octobre et les dernières ventes du 2 novembre. Le capital reste en liquidités jusqu’au 31 décembre. Les 1 506 observations de solde par compte couvrent donc une période de signaux incomplète. [Couverture quotidienne](couverture.csv)

## Résultats des portefeuilles

Le test principal réinvestit les gains et pertes au fil des six années. Le repli mesure la plus grande perte depuis un sommet sur les clôtures de 2026, solde initial de l’année inclus. Les soldes finaux sont arrondis au dollar.

| Portefeuille | Solde réf. | Solde candidat | Rendement 2026 réf. | Candidat | Repli 2026 réf. | Candidat |
|---|---:|---:|---:|---:|---:|---:|
| B29 · P2-P4 mixte | 13 950 $ | 13 335 $ | −5,37 % | −9,55 % | −18,62 % | −24,26 % |
| E114-A | 17 110 $ | 16 540 $ | +4,42 % | +0,94 % | −13,04 % | −20,07 % |
| E28-E26 | 17 107 $ | 15 833 $ | −0,60 % | −8,00 % | −17,70 % | −25,32 % |
| E33 | 16 595 $ | 15 809 $ | −3,50 % | −8,07 % | −17,77 % | −24,28 % |
| E74-B5 | 11 115 $ | 8 907 $ | +26,66 % | +1,50 % | −18,16 % | −28,31 % |
| E53 | 14 129 $ | 16 494 $ | +2,61 % | +19,79 % | −14,73 % | −14,43 % |
| E105-B | 7 019 $ | 9 042 $ | −8,30 % | +18,12 % | −15,50 % | −9,78 % |

**E114-A termine en tête dans les deux lots** grâce à la progression acquise avant 2026. E53 améliore son rendement annuel de 17,18 points en continu, mais perd 5,36 points avec un nouveau départ. E105-B bénéficie du changement dans les quatre scénarios. Il s’agit d’une observation après examen des résultats, qui demande une validation indépendante. P2-P4-MIXED et E28-B29 sont identiques et les stratégies partagent de nombreux signaux.

### Stabilité du résultat

| Scénario | Comptes améliorés | Écart médian de rendement 2026 | Écart médian de repli | Écart B29 |
|---|---:|---:|---:|---:|
| [Capital continu](principal.csv) | 16/32 | +0,19 pt | −5,19 pts | −4,17 pts |
| [5 000 $ au 2 janvier 2026](depart2026.csv) | 25/32 | +5,16 pts | −0,42 pt | +5,16 pts |
| [Cours journaliers seuls](daily.csv) | 15/32 | −0,27 pt | −2,67 pts | −1,55 pt |
| [Sans nouveaux achats SNEX après l’alerte](sans_snex.csv) | 14/32 | −3,01 pts | −5,43 pts | −6,77 pts |

Les écarts sont calculés avant arrondi, candidat moins référence. Pour les replis, une valeur négative correspond à une perte plus profonde. La médiane porte sur les différences compte par compte.

B29 commence 2026 avec 14 742,15 USD dans la série continue. Les contraintes d’actions entières, les places disponibles et le suivi du risque font varier les ordres. Le candidat ouvre 174 positions en 2026 contre 162. En recommençant avec 5 000 USD, il termine à 4 075,45 USD contre 3 817,26 USD. Il perd donc moins sur ce second test, mais son repli atteint −29,36 % contre −26,89 %. L’[analyse par blocs](incertitude_b29.csv) donne un intervalle très large pour l’écart de B29, de −31,55 à +31,51 points avec des blocs de vingt séances. Une supériorité durable de l’un ou l’autre lot n’est pas établie.

**Réserve sur SNEX.** Une position E80-D de référence ouverte le 18 juin et fermée le 6 juillet affiche un profit simulé de 852,06 USD affecté par la rupture du 22 juin. Le [fractionnement annoncé par StoneX](https://www.sec.gov/Archives/edgar/data/913760/000091376026000034/pressrelease-may2026_stock.htm) et [l’historique de marché](https://chartexchange.com/symbol/nasdaq-snex/historical/) confirment l’écart d’échelle. Le scénario de sensibilité retire SNEX dès le signal du 9 juin dans les deux lots. La décision sur B29 reste la même. [Position concernée](positions_snex.csv)

## Où apparaît la différence ?

Sur les 1 798 090 observations communes hors entraînement du 5 juillet 2022 au 24 juillet 2026, l’AUC d’Oracle passe de 0,78733 à 0,78777. La proportion de mouvements extrêmes parmi les 179 premiers passe de 57,53 % à 57,55 %. Oracle apprend l’amplitude des mouvements, baisses comprises. Ce léger écart ne se traduit pas par une meilleure sélection LONG. [Comparaison annuelle d’Oracle](oracle_commun.csv)

Les lots partagent 1 798 sélections titre-date. La liste change lors de 92 séances sur 199. Parmi les choix propres à chaque lot dont le résultat est calculable, la référence gagne en moyenne 0,68 % sur 96 cas et le candidat perd 0,20 % sur 92 cas. Sur l’ensemble des choix évaluables, le taux de réussite recule de 33,48 % à 33,17 %. Les fenêtres se chevauchent et 95 choix par lot sont sans cible exploitable. Ces résultats par signal sont distincts du rendement des positions effectivement financées.

[Décisions LONG](decisions_long.csv) · [Détail des choix](selection.csv) · [Trimestres](trimestres.csv) · [Valeurs quotidiennes](courbes.csv) · [Ordres de référence](ordres_reference.csv.gz) · [Ordres du candidat](ordres_candidat.csv.gz)

## Entraînement et exploitation

Les deux lignes de `model_training_batch` sont au statut `completed`. Le lot `model-factory-20270101014824-caa8e0` utilise 1 786 titres, 173 variables Oracle, huit fenêtres et les mêmes hyperparamètres que `model-factory-20261227104347-f84316`. L’historique va du 1er janvier 2020 au 31 décembre 2026. Les trois corrections sont confirmées dans les fichiers du candidat. Les deux lots fournissent espérance de gain et P2 pour 2026 et 2027. Le candidat contient 1 717 modèles LONG en 2026 et 1 620 en 2027. DD et MLI sortent des deux millésimes. KLAC retrouve un modèle LONG pour 2027.

Le contrat P2-P4 de base est lisible pour le 4 janvier 2027 dans les deux lots. E53 et les stratégies associées exigent l’empreinte de la référence. L’export quotidien T5.6 du candidat n’inclurait pas la dépendance historique E53. Le changement de signature serait aussi refusé par le protocole E110 en cours. Les deux clôtures de préparation déjà enregistrées sont conservées. Aucune modification du paramétrage actif, des ordres PAPER, des portefeuilles ou des journaux E110.

[Contrôles des lots](lots.json) · [Cours dans les fichiers](controle_cours.csv) · [Modèles LONG par titre](modeles_long.csv) · [Paramètres du nouvel entraînement](training_args.json)
