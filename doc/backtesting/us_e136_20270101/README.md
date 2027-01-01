# E136 — Pourquoi les probabilités LONG sont trop élevées

1er janvier 2027 · [Courbes interactives par date, étape et lot](comparaison.html) · [Protocole avant calculs](protocole.md) · [E135](../us_e135_20270101/README.md)

**Le plus grand écart se forme lorsqu’on retient les dix meilleurs scores Per Symbol.** Pour le candidat, la probabilité annoncée passe de 37,39 % après Oracle à 62,45 % pour les dix premiers. La proportion réelle de gains passe seulement de 27,89 % à 29,68 %. Le même phénomène touche le lot actif. Les scores élevés de titres différents ne sont donc pas directement comparables comme des chances de réussite fiables.

**Le suivi aurait repéré une aggravation le 23 juin 2026 pour les deux lots.** Il mesure un problème déjà présent. Un autre épisode le 10 juillet précède un rebond. Aucune suspension d’achat ni modification de modèle ne découle de ce diagnostic.

## 1. Où apparaît l’écart ?

La probabilité porte sur un gain net après frais, avec une entrée à l’ouverture suivante, un stop à 5 % et une sortie à l’ouverture après dix séances au plus tard. Le taux réel est la proportion de propositions dont ce résultat est positif. Une ligne correspond à une proposition titre-date, même sans achat. Le biais est la probabilité moyenne moins la fréquence réelle des gains, en points de pourcentage.

| Étape du candidat | Résultats mesurables | Probabilité | Taux réel | Biais |
|---|---:|---:|---:|---:|
| Univers avec un score LONG | 351 552 | 45,05 % | 40,47 % | +4,59 pts |
| Après Oracle à 163 places | 34 551 | 37,39 % | 27,89 % | +9,51 pts |
| Dix premiers scores | 2 288 | 62,45 % | 29,68 % | +32,77 pts |
| Après le seuil strict de 50 % | 2 288 | 62,45 % | 29,68 % | +32,77 pts |
| Sélection finale après AUC | 2 189 | 62,75 % | 29,83 % | +32,92 pts |
| Contrôle des dix premiers dans tout l’univers, sans Oracle | 2 284 | 80,70 % | 45,67 % | +35,03 pts |

Pour le lot actif à 179 places, le biais passe de +4,60 points sur l’univers à +9,16 après Oracle, +32,46 sur le top 10 puis +32,73 sur la liste finale. Aucun des 2 400 candidats du top 10 de chaque lot n’est rejeté par le seuil de 50 %. L’AUC de calibration retire 99 propositions actives et 112 candidates avant contrôle des résultats disponibles. Le diagnostic sans Oracle conserve dix valeurs par séance, sans les seuils finaux. Oracle modifie les titres, le risque et la fréquence de gain. Sa suppression ne suffit pas à rétablir des probabilités fiables.

La sélection des valeurs les plus élevées parmi de nombreux modèles entraîne aussi la sélection d’erreurs optimistes lorsque les estimations sont bruitées. Les résultats sont compatibles avec ce mécanisme. Les étapes changent également la composition des listes. Ces différences descriptives ne mesurent pas isolément un effet causal.

### Classement et rentabilité sont deux questions distinctes

| Rang LONG dans Oracle, avant filtres, candidat | Prévision | Taux réel | Rendement net moyen par proposition |
|---|---:|---:|---:|
| 1 à 3 | 69,56 % | 31,63 % | +0,61 % |
| 4 à 10 | 59,40 % | 28,84 % | −0,40 % |
| 11 à 30 | 50,30 % | 28,13 % | −0,08 % |
| 31 et suivants | 33,20 % | 27,70 % | −0,11 % |

Les trois premiers présentent un petit avantage de fréquence sur les rangs suivants, très inférieur à celui suggéré par les probabilités. Leur rendement dépend aussi de la taille des gains et pertes. Les positions virtuelles ont leurs propres contraintes de capital et de risque. Ce tableau ne teste pas un portefeuille limité à trois titres.

[Étapes et trimestres](etapes.csv) · [Tranches de dix points](tranches.csv)

## 2. Que fait la calibration ?

Le modèle de chaque titre fournit un score brut. Une régression logistique ajustée sur les 239 observations de calibration de 2025 transforme ce score en probabilité LONG pour 2026. Les fenêtres à dix séances se chevauchent. Ces observations apportent moins d’information que 239 opérations indépendantes.

Sur les **mêmes 2 189 propositions finales du candidat**, le score brut moyen vaut 44,19 %, le score après calibration 62,75 % et le taux de gains 29,83 %. La transformation ajoute en moyenne 18,56 points sur ce groupe. Les titres sont choisis selon le score transformé. Ce contrôle ne décrit donc pas la liste qu’aurait produite un classement par score brut.

Le score de Brier mesure la moyenne des erreurs au carré entre probabilité et résultat binaire. Plus il est bas, mieux c’est.

| Candidat, mêmes observations dans chaque ligne | Score brut | Score calibré | Fréquence 2025 du titre |
|---|---:|---:|---:|
| Univers | 0,2682 | 0,2517 | 0,2452 |
| Présélection Oracle | 0,2434 | 0,2234 | 0,2180 |
| LONG finale | 0,2903 | 0,3209 | 0,2608 |

La calibration réduit l’erreur moyenne sur l’univers et après Oracle. Dans la liste finale, l’erreur augmente. Une autre façon de décomposer les +32,92 points est de partir de la fréquence historique de gain de chaque titre. Pondérée selon sa présence dans la liste finale, cette fréquence de 2025 vaut 51,53 %. Elle dépasse le résultat réel de 21,70 points. Le score calibré la dépasse encore de 11,22 points. Les deux décompositions se recouvrent et ne doivent pas être additionnées.

### Contrôle complémentaire des pentes et de l’AUC

Ce contrôle a été ajouté après observation des pentes. Pour 632 des 1 601 titres de chaque lot, la pente de calibration est négative. Un score brut plus faible donne alors une probabilité corrigée plus forte pour ce titre. Cette propriété est possible avec la régression utilisée. Elle ne démontre ni erreur d’implémentation ni inversion durable du marché.

Sur le candidat, les 822 propositions finales mesurables à pente négative ont un taux réel de 36,62 % contre 25,75 % pour les 1 367 à pente positive. Les deux groupes sont trop optimistes. Exclure les pentes négatives sur cette seule base serait injustifié.

L’AUC mesure la capacité à classer un cas gagnant devant un cas perdant. Pour les 1 520 titres satisfaisant le filtre AUC du candidat, la moyenne par titre passe de **0,5743 sur la calibration 2025 à 0,5002 sur les observations 2026**. Une AUC de 0,50 correspond à un classement au hasard. La corrélation entre les deux AUC par titre est de 0,040. Les 81 autres titres ont une AUC moyenne de 0,5048 en 2026. Ce calcul compare les jours d’un même titre sur l’univers mesurable, indépendamment de la sélection quotidienne. L’AUC de 2025 est calculée sur la période qui a servi à ajuster la calibration. Elle ne constitue pas un test indépendant.

[Contrôle des 3 202 couples lot-titre](controle.csv) · [Pentes](pentes.csv) · [AUC par titre](auc_titres.csv) · [AUC par groupe](auc_groupes.csv)

## 3. Quelques titres répétés suffisent-ils à expliquer le problème ?

| Contrôle sur la sélection finale | Biais actif | Biais candidat |
|---|---:|---:|
| Toutes les propositions mesurables | +32,73 pts | +32,92 pts |
| Hors cinq titres les plus fréquents | +32,92 pts | +33,74 pts |
| Même poids par titre mesurable | +27,97 pts | +28,36 pts |
| Au moins onze séances entre deux propositions retenues du même titre | +29,93 pts | +30,82 pts |

Les cinq titres les plus fréquents du candidat sont GLW, STX, TER, SANM et ZS. Ils totalisent 653 des 2 288 propositions. Les exclure du calcul ne fait pas disparaître l’écart. Cette exclusion utilise l’année entière pour identifier les titres et ne simule aucun arbitrage.

En échantillonnant une séance sur onze, le biais du candidat reste compris entre +28,56 et +37,45 points sur les onze décalages. Sur 5 000 rééchantillonnages par blocs circulaires de vingt séances, l’intervalle central à 95 % du biais est de +26,42 à +39,32 points pour le candidat et de +26,29 à +39,12 pour l’actif. Ces contrôles mesurent la sensibilité aux périodes retenues sur cette seule année.

[Concentration par titre](titres.csv) · [Sensibilités](sensibilites.csv) · [Pondération identique](poids_identiques.csv)

## 4. Quand pouvait-on voir la dégradation ?

À la clôture du jour J, le suivi inclut uniquement les observations dont la date de disponibilité est au plus tard J. Même un stop précoce est compté seulement à l’échéance commune, l’ouverture de la onzième séance après le signal. Une fenêtre de 20 séances doit contenir au moins 16 dates de résultats, et une de 60 au moins 48. Les jours non mesurables ne comptent jamais comme pertes.

- La **surestimation persistante** dépasse 10 points sur les 20 dernières séances pendant cinq clôtures consécutives. Elle apparaît le 17 février pour le candidat et le 18 février pour l’actif. Le critère est rempli lors de 190 et 194 des 203 clôtures mesurables respectivement. Trop fréquent, il distingue mal les épisodes de dégradation.
- L’**aggravation** demande que l’écart sur les 20 dernières séances dépasse d’au moins 10 points celui des 60 séances précédentes, sans recouvrement, pendant cinq clôtures consécutives. La première date commune est le **23 juin**. Le résultat le plus récent provient alors du signal du 5 juin. Dans le candidat, on connaissait 196 résultats récents, avec 64,48 % prévus et 25,00 % gagnants. Le biais de 39,48 points dépassait celui de la fenêtre précédente de 14,57 points.
- L’interruption du suivi court du 23 octobre au 23 novembre provient des résultats non qualifiés sur les fenêtres traversant le changement de fournisseur en octobre. Le 9 décembre, le biais sur vingt séances atteint 54,75 points pour le candidat, avec 64,59 % prévus contre 9,84 % observés. Il porte alors sur les signaux mesurables allant jusqu’au 23 novembre.

### Après les alertes théoriques

Les chiffres qui suivent utilisent les vingt prochaines dates de signal, strictement après la détection. Ils ne sont jamais utilisés pour la déclencher. Les épisodes proches se chevauchent et ne sont pas indépendants.

| Début | Lots concernés | Rendement moyen suivant, actif | Rendement moyen suivant, candidat |
|---|---|---:|---:|
| 23 juin | Les deux | −2,67 % | −3,25 % |
| 10 juillet | Les deux | +1,45 % | +1,21 % |
| 30 juillet | Actif | −1,72 % | — |
| 28 septembre | Actif | Couverture insuffisante | — |
| 1er décembre | Les deux | Série incomplète | Série incomplète |

Le repère identifie une dégradation récente. Le nombre d’épisodes et le rebond de juillet ne permettent pas d’en faire une règle automatique de réduction des achats. [Suivi quotidien](suivi.csv) · [Chronologie complète](episodes.csv)

## 5. Limites et suite

Les scores recalculés reproduisent les archives E135. Les 30 agrégats communs aux deux expériences concordent. Les 99 propositions finales non mesurables de chaque liste sont exclues des taux, dont 97 autour de la transition EODHD vers Alpaca SIP. Le calcul utilise les signaux du 2 janvier au 15 décembre et les résultats jusqu’au 31 décembre 2026, sur l’univers corrigé connu après coup. Les deux lots partagent l’essentiel des modèles et observations. Les seuils de suivi sont exploratoires. Les poids destinés à 2027 restent hors de l’étude.

**E137 proposée — Vérifier si une calibration commune résiste mieux à la sélection.** Comparer le modèle actuel, le score brut, la fréquence historique du titre et une calibration partagée utilisant les résultats arrivés à échéance. Distinguer une première évaluation à listes fixes d’une seconde où le classement peut bouger. Séparer chronologiquement ajustement et évaluation, préserver une période indépendante et mesurer la fiabilité des probabilités avant de tester une règle d’achat. Aucune de ces variantes n’est activée.

## Reproduction

À la racine du projet, avec les deux lots et les archives E131 et E135. Les champs probabilités, rendements, biais et intervalles sont exprimés en fractions. Les scripts n’envoient aucun ordre et n’écrivent que dans les dossiers de recherche et de documentation E136.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m scripts.research.us_e136_inputs
if ($LASTEXITCODE) { throw "Échec de la vérification des modèles" }
& $python -m scripts.research.us_e136_audit
if ($LASTEXITCODE) { throw "Échec de l’analyse des étapes" }
& $python -m scripts.research.us_e136_calibration
if ($LASTEXITCODE) { throw "Échec des contrôles complémentaires" }
& $python -m scripts.research.us_e136_chart
```
