# E77 · Repérer une reprise de la stratégie en retard

**E77-A est la combinaison la plus prometteuse sur le parcours depuis janvier. Aucune variante ne satisfait les critères de suivi aux deux tarifs.** E77-A termine 1 598 $ devant la répartition 50/50, avec une baisse maximale moins profonde de 0,71 point. Au redémarrage en liquidités du 18 juin, elle termine 1 007 $ derrière. Les quatre portefeuilles virtuels E74 restent inchangés.

[Protocole avant calcul](protocole.md) · [Étude précédente E76](../us_e76_combinaison_20261229/README.md) · [Suivi virtuel existant](../us_e75_mois_20261228/suivi_e74.md)

## 1. Comparaison sur la même période

Du 5 janvier au 16 octobre 2026, 198 séances avec 100 000 USD au total. Les combinaisons commencent avec 50 000 $ dans C5 + E71-D et 50 000 $ dans B5 + E68-C. Les deux stratégies seules sont aussi simulées avec 100 000 $ chacune. Les rendements et reculs ci-dessous utilisent des frais de 0,08 % par côté. Le recul mesure la baisse maximale depuis un précédent sommet sur les valorisations à cinq minutes.

| Stratégie | Solde final | Rendement | Recul maximal | Solde à 0,18 % de frais |
|---|---:|---:|---:|---:|
| C5 seule | 130 449 $ | +30,45 % | −13,96 % | 124 629 $ |
| B5 seule | 140 419 $ | +40,42 % | −12,31 % | 134 653 $ |
| 50/50 permanent, E76-A | 135 540 $ | +35,54 % | −12,72 % | 130 051 $ |
| **E77-A · Renforcer la stratégie en retard sur cinq séances** | **137 138 $** | **+37,14 %** | **−12,01 %** | **131 517 $** |
| E77-B · Attendre une séance de rebond | 135 876 $ | +35,88 % | −12,78 % | 131 219 $ |
| E77-C · Amélioration sur 20, 10 et 5 séances | 134 364 $ | +34,36 % | −12,08 % | 129 201 $ |
| E77-D · Ajouter le filtre Per Symbol à C | 135 540 $ | +35,54 % | −12,72 % | 130 051 $ |

E77-A déplace sa cible de cinq points par séance vers le pilote en retard. Chaque poche peut représenter de 25 à 75 % du capital visé. Les transferts utilisent uniquement la trésorerie disponible, sans vendre les titres pour rééquilibrer. À 0,08 %, E77-A a transféré un montant cumulé de 762 044 $ au cours du test et la trésorerie a limité les transferts 33 jours. Ces mouvements internes sont gratuits dans la simulation. Les achats et les ventes de titres supportent les frais.

![Écart de chaque variante par rapport au 50/50 selon le départ](e77.png)

## 2. Le départ de juin change les résultats

Sur les 84 séances du 18 juin au 16 octobre, le test principal reprend exactement le portefeuille 50/50 du 17 juin, ses positions, ses liquidités et ses alertes. À 0,08 %, son capital vaut 140 157 $. Le second test repart avec 100 000 $ en liquidités et remet les pilotes à zéro. Il modifie donc plusieurs paramètres à la fois.

| Stratégie | Avec positions | Rendement | Recul maximal | Nouveau départ | Rendement |
|---|---:|---:|---:|---:|---:|
| 50/50 | 135 540 $ | −3,29 % | −12,72 % | 97 924 $ | −2,08 % |
| E77-A | 139 568 $ | −0,42 % | −11,94 % | 96 917 $ | −3,08 % |
| E77-B | 135 456 $ | −3,35 % | −12,80 % | 98 057 $ | −1,94 % |
| E77-C | 135 982 $ | −2,98 % | −12,18 % | 97 719 $ | −2,28 % |
| E77-D | 135 540 $ | −3,29 % | −12,72 % | 97 924 $ | −2,08 % |

**Les 4 028 $ d’avance d’E77-A dans le test principal correspondent à une perte évitée en partie.** E77-A a perdu 589 $ et le 50/50 a perdu 4 617 $. Si chaque compte conserve son propre parcours depuis janvier au lieu de reprendre le portefeuille commun, les rendements sur les mêmes 84 séances sont de −2,16 % pour A, −3,68 % pour B, −3,01 % pour C et −3,29 % pour D.

### Les achats des 29 et 30 juillet

E76 avait repéré ces dates après calcul. E77-A avait porté C5 à 75 % les deux jours, contre 25 % pour E76-B, qui favorisait la stratégie récemment gagnante. Les positions ouvertes ces deux jours dans les deux poches puis clôturées ont produit 16 673 $ nets pour E77-A et 11 747 $ pour le 50/50. **La différence de 4 926 $ dépasse l’avance finale de 4 028 $.** C’est une contribution comptable sur des dates déjà connues. Supprimer ces opérations modifierait la suite du portefeuille.

### Que se passe-t-il si on conserve le 50/50 pendant la fin de juin ?

En imposant la cible de 50 % du 18 au 30 juin, puis en reprenant E77-A, le compte termine à 132 844 $, soit 2 696 $ derrière le 50/50. À la clôture du 30 juin, la variante intacte ne devançait pourtant la variante suspendue que de 15,65 $. Les cibles étaient redevenues identiques dès le 28 juillet. Les titres détenus et leurs quantités avaient changé.

Par exemple, dans le parcours intact, la poche B5 achète 108 actions SANM le 18 septembre et dégage 3 288 $ nets à la sortie du 2 octobre. Dans le parcours suspendu en juin, B5 détenait déjà SANM et ne réalise pas ce nouvel achat. On retrouve cette différence dans le [journal des ordres](orders.csv) en filtrant sur la période fork, le tarif 8 et la variante 77A.

## 3. Pourquoi le filtre E77-D reste à 50/50

E77-C cherche une amélioration du rendement relatif par séance à trois horizons. E77-D demande en plus que les probabilités LONG du pilote à renforcer aient récemment mieux prévu le résultat binaire qu’une prévision constante de 50 %, selon le score de Brier.

Les listes C5 et B5 contiennent ensemble 3 786 prévisions, avec des doublons entre les deux listes. Au 16 octobre, 3 615 résultats sont connus, soit 1 929 couples date et titre distincts. Un résultat n’est admis qu’à la clôture de la onzième séance après le signal. La cible applique le stop de 5 % et les frais du modèle, même lorsque le portefeuille est simulé au tarif élevé.

| Liste avant sélection finale | Résultats disponibles | Score LONG moyen | Résultats nets positifs | Dates de compétence positive |
|---|---:|---:|---:|---:|
| C5 | 1 808 | 61,47 % | 32,58 % | 7 sur 178 |
| B5 | 1 807 | 61,18 % | 32,04 % | 7 sur 178 |

Le score récent est positif pour les deux paniers sur sept clôtures, du 2 au 10 février. Aucune ne coïncide avec les 55 demandes de renforcement d’E77-C à 0,08 % sur le parcours complet. À 0,18 %, les 56 demandes sont également bloquées. E77-D reproduit ainsi le 50/50. Le test ne permet pas de mesurer un bénéfice du filtre pendant un renforcement.

Sur les 1 929 prévisions distinctes, le score moyen atteint 61,11 % pour 32,19 % de résultats positifs. Cet écart mérite une étude de calibration. Ces observations portent sur des candidats déjà présélectionnés, avant la décision d’achat. Elles peuvent se chevaucher sur un même titre. Elles ne mesurent ni le taux de réussite des transactions du portefeuille ni la capacité du modèle à classer les titres entre eux. Quelques gains importants peuvent compenser de nombreux petits échecs.

## 4. Robustesse face au 50/50

Les écarts sont calculés avant arrondi. Une égalité ne compte pas comme une victoire. Les quinze fenêtres de 40 séances se chevauchent. Les suspensions remplacent temporairement la cible dynamique par 50 % pendant un mois, sur le départ commun. Juin et octobre sont partiels.

| Variante | Frais | Avec positions | Nouveau départ | Fenêtres gagnées | Suspensions gagnées |
|---|---:|---:|---:|---:|---:|
| E77-A | 0,08 % | +4 028 $ | −1 007 $ | 9/15 | 4/5 |
| E77-A | 0,18 % | +3 485 $ | −446 $ | 8/15 | 4/5 |
| E77-B | 0,08 % | −84 $ | +133 $ | 8/15 | 2/5 |
| E77-B | 0,18 % | +143 $ | +113 $ | 9/15 | 5/5 |
| E77-C | 0,08 % | +442 $ | −205 $ | 9/15 | 4/5 |
| E77-C | 0,18 % | +1 109 $ | −282 $ | 10/15 | 5/5 |
| E77-D | Les deux | 0 $ | 0 $ | 0/15 | 0/5 |

E77-B remplit les critères au tarif élevé uniquement. Aucun candidat ne passe les deux tarifs. Les scénarios réutilisent une seule année partielle déjà étudiée. L’avance d’E77-A dépend d’épisodes particuliers. Une prochaine étude pourrait séparer la qualité du classement Per Symbol de celle des probabilités annoncées, puis vérifier leur évolution avec des résultats déjà échus.

## Vérifications et reproduction

322 simulations, 338 bilans en comptant les 16 mesures supplémentaires de juin à octobre, 18 312 valorisations quotidiennes et 55 676 ordres simulés, répétitions comprises. Les contrôles reproduisent les résultats d’E76. Vérification des frais, des quantités, de la continuité du capital, des dates de maturité et des décisions reconstruites depuis les seules clôtures antérieures. Deux exécutions ont produit les huit CSV de calcul à l’identique.

```text
python -m scripts.research.us_e77_replay
python -m scripts.research.us_e77_review
python -m pytest tests/test_us_e77_retournements.py
```

[Critères](summary.csv) · [Comparaisons](comparisons.csv) · [Comptes](accounts.csv) · [Valorisations](daily.csv) · [Ordres](orders.csv) · [Renforcements](signals.csv) · [Lots clôturés](closed_lots.csv) · [Dates d’achat](cohorts.csv)

[Prévisions et résultats](labels.csv) · [Compétence disponible chaque soir](skill.csv) · [Calibration](calibration.csv) · [Décisions filtrées](filter.csv) · [Empreintes](manifest.json)

Le code A désigne la référence E76-A, les codes 77A à 77D les variantes. Dans les CSV, whole désigne le parcours complet, ongoing les 84 dernières séances de chaque parcours propre, fork le départ commun depuis le 50/50, fresh le redémarrage en liquidités et window les fenêtres de 40 séances. Les poids concernent C5.
