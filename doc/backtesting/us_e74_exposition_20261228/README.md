# E74 · Mieux choisir les montants ou simplement investir moins ?

**C5 + E71-D remplit les critères historiques d’E74 aux deux tarifs.** Sur les 84 séances de juin à octobre, le compte dynamique conserve 1 768 USD de plus qu’un compte à montant uniforme exposé presque autant. Son recul maximal est toutefois plus profond de 0,23 point. La règle a mieux réparti ses achats sur cette période, sans réduire systématiquement le risque face à une réduction fixe.

**Je recommande un suivi virtuel comparatif de C5 + E71-D avec C5 habituel.** B5 + E68-C arrive en deuxième position. Voir le [bilan des quatorze expériences E60 à E73](bilan_e60_e73.md). Aucune activation ni modification du batch.

![Écart quotidien avec un compte investissant 90 % de chaque proposition, de juin à octobre 2026](e74.png)

## Ce que l’on compare

Les sélections [E64](../us_e64_oracle_20261228/README.md) utilisent les trajectoires Oracle sur cinq séances. C5 récompense les rangs en amélioration. B5 ajoute une pénalité en cas de détérioration. Le pilote gère au plus cinq positions. La protection [E68-C](../us_e68_confirmations_20261228/README.md) réduit les nouveaux achats quand le compte baisse et tient compte d’une reprise simultanée du compte et de SPY. [E71-D](../us_e71_rebonds_20261228/README.md) peut rétablir la taille prévue pour un titre en forte baisse derrière SPY dont la probabilité LONG Per Symbol remonte.

À la clôture du 17 juin, chaque compte dynamique est dupliqué. Les copies conservent leurs cinq positions, les quantités, la trésorerie, les dividendes attendus, les stops, les historiques et la protection mixte. Les propositions restent identiques dans chaque groupe. À partir du 18 juin, seule la taille des nouveaux achats change. Chaque copie évolue ensuite avec ses propres contraintes de liquidités et de protection. Le recul maximal de la période est mesuré depuis le capital du 17 juin, valorisations en séance incluses.

| Compte | Montant appliqué avant la protection mixte |
|---|---|
| D · Dynamique | E71-D pour C5, E68-C pour B5. |
| N · Habituel | 100 % du montant proposé dès le 18 juin. |
| F90 · Réduction simple | 90 % de chaque proposition. |
| H · Fixé au 17 juin | Parmi 51 comptes appliquant 50 à 100 % depuis janvier, retenir celui dont la part moyenne investie est la plus proche de D sur les 114 premières séances. Conserver son coefficient. |
| R · Révisé | Répéter ce choix tous les 20 jours de bourse d’après les 60 séances achevées avant chaque décision. |

La part investie mesure la valeur des titres divisée par le capital total à chaque observation du simulateur, puis moyennée. Un coefficient de 90 % réduit un achat prévu de 10 000 à 9 000 USD. Le portefeuille peut garder une part de liquidités bien supérieure à 10 %, selon les occasions d’achat et les sorties.

## Résultat principal avec positions conservées

Du 18 juin au 16 octobre 2026. Soldes en USD, titres encore détenus inclus. Les frais s’appliquent séparément à chaque achat et vente. Les montants, pourcentages et écarts sont arrondis après calcul.

### C5 avec E71-D

Le 17 juin à 0,08 %, les copies disposent chacune de 132 875 USD et détiennent EYE, FUTU, ZS, W et SA. Elles effectuent chacune 68 achats sur la période.

| Compte | Solde à 0,08 % | Rendement | Recul maximal | Part investie | Solde à 0,18 % |
|---|---:|---:|---:|---:|---:|
| **D · E71-D** | **130 449** | **−1,83 %** | −13,96 % | 65,80 % | **124 629** |
| N · Habituel | 127 814 | −3,81 % | −15,05 % | 71,85 % | 122 450 |
| F90 · 90 % | 128 819 | −3,05 % | **−13,56 %** | 65,19 % | 122 943 |
| H · 94 % | 128 512 | −3,28 % | −14,12 % | 67,92 % | 122 684 |
| R · Révisé | 128 818 | −3,05 % | −14,29 % | 68,10 % | 122 984 |

Au tarif de 0,08 %, D limite la perte de 2 635 USD face à N et de 1 629 USD face à F90. F90 réduit davantage la pire baisse, avec 0,40 point d’avantage sur D. Le coefficient de R évolue de 97 % à 96 %, 95 %, 90 % puis 89 %. Au tarif de 0,18 %, chaque copie part de 129 728 USD et D conserve 1 645 USD d’avance sur R.

### B5 avec E68-C

À 0,08 %, les copies disposent chacune de 147 712 USD et détiennent EYE, FUTU, PAAS, BVN et ZS. Elles effectuent chacune 65 achats.

| Compte | Solde à 0,08 % | Rendement | Recul maximal | Part investie | Solde à 0,18 % |
|---|---:|---:|---:|---:|---:|
| **D · E68-C** | **140 419** | **−4,94 %** | **−12,31 %** | 63,00 % | **134 653** |
| N · Habituel | 135 181 | −8,48 % | −16,07 % | 68,67 % | 129 221 |
| F90 · 90 % | 137 641 | −6,82 % | −13,73 % | 63,53 % | 130 273 |
| H · 93 % | 135 588 | −8,21 % | −15,24 % | 64,92 % | 130 312 |
| R · Révisé | 138 041 | −6,55 % | −13,58 % | 64,13 % | 130 630 |

À 0,08 %, D conserve 2 778 USD de plus que F90 et évite 1,42 point de recul maximal. R passe de 94 % à 90 %, 90 %, 89 % puis 86 %. À 0,18 %, les copies partent de 144 279 USD.

## À exposition égale, reste-t-il un avantage ?

Pour ce diagnostic rétrospectif, on choisit **après calcul** le coefficient uniforme dont la part investie est la plus proche de D pendant les 84 séances. Ce coefficient ne pouvait pas être connu le 17 juin. Les témoins H et R ci-dessus n’utilisent que le passé.

| Sélection et frais | Coefficient uniforme | Part investie D / témoin | Avantage final de D | Recul maximal évité par D |
|---|---:|---:|---:|---:|
| C5 à 0,08 % | 91 % | 65,80 % / 65,91 % | +1 768 USD | −0,23 point |
| C5 à 0,18 % | 90 % | 65,23 % / 65,12 % | +1 686 USD | −0,30 point |
| B5 à 0,08 % | 89 % | 63,00 % / 62,92 % | +2 633 USD | +1,24 point |
| B5 à 0,18 % | 90 % | 63,01 % / 62,86 % | +4 380 USD | +2,65 points |

Les 13 comparaisons de la grille situées à un point d’exposition près donnent aussi un capital final supérieur pour D. La part moyenne en liquidités explique donc une partie seulement des différences observées. La répartition entre titres, les dates de réduction et les réactions ultérieures du portefeuille évoluent ensemble.

### Sensibilité aux dates des réductions

Les multiplicateurs de D sont décalés circulairement d’une proposition à la fois sur les mêmes propositions. Ce diagnostic conserve leur distribution mais change leur affectation aux dates et aux titres. Les frais, la trésorerie et la protection mixte sont recalculés. Ces décalages emploient des informations ultérieures et ne sont pas des stratégies utilisables en direct.

| Sélection et frais | Décalages à un point d’exposition près | Soldes dépassés par D | Recul plus faible pour D |
|---|---:|---:|---:|
| C5 à 0,08 % | 22 sur 86 | 19 sur 22 | 21 sur 22 |
| C5 à 0,18 % | 23 sur 86 | 20 sur 23 | 18 sur 23 |
| B5 à 0,08 % | 14 sur 84 | 8 sur 14 | 8 sur 14 |
| B5 à 0,18 % | 10 sur 84 | 6 sur 10 | 3 sur 10 |

**Constat complémentaire après lecture des courbes.** Le 14 septembre, les comptes dynamiques et les témoins F90 perdent tous de la valeur. L’avance de C5 + E71-D sur F90 passe de 1 127 à 3 305 USD en une séance, soit +2 179 USD. Celle de B5 + E68-C passe de 637 à 3 144 USD, soit +2 507 USD. Pour C5, la variation de cette seule séance est plus importante que l’écart final. Ce constat comptable souligne la concentration du résultat. Supprimer la séance modifierait les décisions suivantes.

## Stabilité sur quinze périodes de quarante séances

Chaque période part d’une copie du compte dynamique existant. Les départs sont espacés de sept séances entre le 1er avril et le 21 août. Les cellules indiquent le nombre de soldes strictement dépassés par D sur quinze.

| Sélection et frais | N habituel | F90 | H fixé avant le départ | R révisé |
|---|---:|---:|---:|---:|
| C5 à 0,08 % | 11 | 11 | 11 | 10 |
| C5 à 0,18 % | 10 | 11 | 11 | 10 |
| B5 à 0,08 % | 7 | 10 | 9 | 9 |
| B5 à 0,18 % | 7 | 7 | 8 | **7** |

Le [protocole](protocole.md) exige au moins huit victoires contre H et R à chaque tarif. C5 remplit tous les critères. B5 échoue face à R aux frais élevés. Sur C5, D limite le recul face à N dans les quinze périodes aux deux tarifs, mais seulement dans cinq périodes face à F90 à chaque tarif. Les fenêtres se chevauchent et ne sont pas indépendantes.

## Deux comparaisons distinctes

Les comptes ci-dessous démarrent chacun avec 100 000 USD en liquidités. Les résultats de janvier incluent les décisions antérieures au 18 juin. Ceux de juin réinitialisent le pilote et les positions. Ils ne doivent pas être confondus avec les comptes copiés au 17 juin.

| Compte à 0,08 % | Solde depuis le 5 janvier | Recul maximal | Part investie | Solde en repartant le 18 juin |
|---|---:|---:|---:|---:|
| C5 habituel | 130 764 | −15,00 % | 70,09 % | 97 495 |
| C5 à 90 % | 128 029 | −13,55 % | 63,24 % | 97 461 |
| **C5 + E71-D** | **130 449** | **−13,96 %** | **65,07 %** | **102 001** |
| B5 habituel | 138 078 | −16,04 % | 70,84 % | 93 522 |
| B5 à 90 % | 135 223 | −13,72 % | 64,93 % | 93 406 |
| **B5 + E68-C** | **140 419** | **−12,31 %** | **64,97 %** | **93 727** |

Sur le départ en liquidités de juin, C5 + E71-D dépasse aussi H et R qui terminent à 97 647 et 98 255 USD. B5 + E68-C reste derrière H et R qui terminent à 93 949 et 93 902 USD. L’état du portefeuille au départ a donc de l’importance.

## Décision et suite

E74 répond à une question de gestion des montants. Sur C5, l’amélioration face aux réductions uniformes justifie de mesurer la règle sur des séances nouvelles. L’avance sur le compte habituel n’est pas établie sur l’ensemble de la période. Les signaux et les sélections ont été étudiés sur ces mêmes archives depuis plusieurs expériences. Aucun résultat n’est une estimation garantie des gains futurs.

La piste suivante serait de vérifier la dépendance à septembre en neutralisant les ajustements sur chaque mois à tour de rôle et en recalculant les alertes ultérieures. Un suivi virtuel comparatif peut être mené indépendamment de ce diagnostic. Aucun ordre ni compte n’a été créé.

## Vérification et reproduction

Deux exécutions ont produit les 36 mêmes fichiers CSV de simulation. Les 356 lignes de synthèse incluent les témoins fixes choisis rétrospectivement. Les 204 essais à montant uniforme et les 340 décalages figurent dans des fichiers séparés. Les valeurs des comptes dynamiques ont été rapprochées au jour le jour de celles d’E72. Les contrôles portent aussi sur les dates de calibrage, les dates des signaux, les positions conservées, les multiplicateurs, les frais et les achats.

Depuis la racine du projet, avec les archives locales, lancer les modules dans cet ordre.

```text
python -m scripts.research.us_e74_replay
python -m scripts.research.us_e74_review
```

[Critères](summary.csv) · [Comptes](accounts.csv) · [Comparaisons](comparisons.csv) · [Quinze fenêtres](windows.csv) · [Calibrage](calibration.csv) · [Historique des expositions](history.csv)

[Positions héritées](holdings.csv) · [Valeurs quotidiennes](daily.csv) · [Écart face à F90](daily_gap.csv) · [Propositions](proposals.csv) · [Ordres simulés](orders.csv)

[Grille des coefficients](grid.csv) · [Expositions proches](nearby.csv) · [Décalages](timing.csv) · [Résumé des décalages](timing_summary.csv) · [Vérifications](manifest.json)

Les CSV utilisent whole pour le parcours depuis janvier, ongoing pour la poursuite dès juin, fresh pour le redémarrage en liquidités et window pour les fenêtres de 40 séances. Les écarts de rendement, de recul et d’exposition sont exprimés en points. Une différence positive de recul indique une baisse moins profonde pour D.
