# E94 · Le titre résiste-t-il mieux au marché ou aux cinq pilotes ?

**Aucune des six règles ne dépasse la double confirmation d’E91-C sur 178 séances.** Le meilleur nouveau résultat atteint 111 833 $ contre 111 906 $ pour la référence avec 100 000 $ au départ. La baisse maximale reste identique à 14,57 %. Remplacer les pilotes par SPY change rarement les quantités achetées. Les données ne permettent pas de choisir un comparateur avec confiance.

La dernière expérience achevée était [E92](../us_e92_composantes_20261229/README.md). E93 était proposée et E94 restait à définir. Le [protocole fixé avant la simulation](protocole.md) intègre les trois règles proposées pour E93 comme témoins et les compare chacune à la même règle appliquée à SPY. E93 n’a pas fait l’objet d’un rapport séparé. Aucun changement de modèle, d’ordre, de batch ou de suivi virtuel.

![Soldes comparés sur 139 départs selon la règle et le comparateur](e94.png)

## Ce que mesure le test

Les cinq pilotes sont les portefeuilles simulés qui proposent les titres. On étudie les nouveaux achats déjà réduits par E87-B lorsque le capital cumulé des pilotes baisse sur cinq et dix séances et que les deux dernières séances sont négatives, avec une seconde perte moins forte. Cette condition reste la même dans les deux groupes.

À l’ouverture, on prend les sept dernières clôtures connues. Elles donnent trois blocs successifs de deux séances. Dans chaque bloc, l’avance du titre est son rendement moins celui du comparateur. Un titre à −1 % face à un comparateur à −3 % possède ainsi une avance de deux points. Les cours des titres et de SPY sont corrigés des divisions et hors dividendes. Les portefeuilles comptabilisent les frais et les dividendes.

| Règle | Face à SPY | Face aux pilotes | Quand accorder le supplément |
|---|---|---|---|
| Deux blocs | B | P | Avance positive sur chacun des deux derniers blocs |
| Progression | C | Q | Avance strictement croissante sur les trois blocs et positive à la fin |
| Montant gradué | D | S | Supplément entier après deux blocs positifs, moitié si seul le dernier est positif, zéro si le dernier est nul ou négatif |

La référence **A** reprend [E91-C](../us_e91_confirmation_20261229/README.md), appelée E92-D. Elle exige que le titre batte les pilotes sur le dernier bloc et fasse mieux que sur son bloc précédent. Un supplément entier rend un quart de la réduction. Pour un achat ramené de 10 000 $ à 8 000 $, la demande devient 8 500 $ ou 8 250 $ avec le demi-supplément. Sans supplément, l’achat reste prévu à 8 000 $. Le classement, les sorties et les cinq places disponibles restent inchangés.

## Soldes au 16 octobre 2026

Chaque compte part de 100 000 $ sans position. Les montants en dollars incluent les positions encore ouvertes. Les frais sont de 0,08 % à chaque achat et vente sauf dans la dernière colonne, qui reprend les 178 séances à 0,18 % par côté. Le nombre d’achats augmentés compare les quantités à celles d’E87-B sur le parcours du 3 février au tarif ordinaire.

| Règle | 3 fév. · 178 séances | Achats augmentés | 18 juin · 84 séances | 29 juin · 78 séances | 178 à frais élevés |
|---|---:|---:|---:|---:|---:|
| A · Double confirmation | 111 906 | 5 | 125 253 | 102 602 | 106 241 |
| B · Deux blocs face à SPY | 111 775 | 0 | 125 225 | 102 536 | 106 017 |
| P · Deux blocs face aux pilotes | 111 775 | 0 | 125 225 | 102 536 | 106 017 |
| C · Progression face à SPY | 111 833 | 1 | 125 226 | 102 536 | 106 165 |
| Q · Progression face aux pilotes | 111 823 | 1 | 125 332 | 102 524 | 106 063 |
| D · Montant gradué face à SPY | 111 803 | 4 | 125 239 | 102 565 | 106 061 |
| S · Montant gradué face aux pilotes | 111 822 | 5 | 125 306 | 102 557 | 106 080 |

Sur 178 séances, les sept règles passent chacune 142 achats à 0,08 %. Elles ont la même baisse maximale en séance, soit 14,57 % à 0,08 % et 15,34 % à 0,18 %. Toutes conservent les dix meilleures entrées de A. Ces entrées rapportent entre 32 555 $ et 32 624 $ à 0,08 %. Elles sont identifiées après coup.

Les trois parcours finissent le même jour. Le 18 juin, Q et S terminent respectivement 78,83 $ et 53,59 $ devant A au tarif ordinaire. Le 29 juin, elles finissent 77,71 $ et 44,48 $ derrière. Les écarts sont calculés avant arrondi.

Les fichiers incluent aussi les deux repères historiques X et R. X, le premier palier d’E90-C, termine à 111 933 $ et R, E87-B sans supplément, à 111 775 $ sur 178 séances au tarif ordinaire.

## Pourquoi le choix de SPY change si peu de choses

**Deux blocs consécutifs.** Parmi les 27 propositions susceptibles d’être renforcées à 0,08 %, B accorde le supplément à ASX et LBRT le 2 septembre. P le réserve à LBRT. Aucune de ces demandes n’aboutit à un achat. B et P reproduisent donc le solde de R. Les cinq achats renforcés par A avaient tous pris du retard sur les pilotes pendant l’avant-dernier bloc avant de reprendre l’avantage au dernier.

**Progression.** Deux achats seulement distinguent C et Q sur 178 séances. Voici leur avance en points de pourcentage sur les trois blocs, du plus ancien au plus récent.

| Achat | Face à SPY | Face aux pilotes | Effet à 0,08 % |
|---|---|---|---|
| SHAK · 27 juillet | −2,67 → −2,52 → +3,21 | −3,44 → −3,71 → +4,35 | C achète 5 actions de plus que Q |
| GPI · 12 octobre | −7,36 → −3,97 → −0,43 | −6,51 → −2,17 → +0,87 | Q achète 5 actions de plus que C |

Les cinq actions supplémentaires de SHAK rapportent 59,98 $ à la sortie. GPI reste en portefeuille au 16 octobre. Le solde de C dépasse celui de Q de 10,41 $. Si on ramène uniquement SHAK au montant demandé par Q et qu’on rejoue les achats suivants, C termine 47,67 $ derrière Q. Le résultat dépend donc d’une opération, y compris au tarif élevé où l’avance de 101,66 $ devient un retard de 46,51 $.

**Montant gradué.** La seule différence de renforcement exécutée entre D et S concerne GPI, avec deux actions supplémentaires pour S. Elle explique l’avance de 19,07 $ de S sur D au 16 octobre à 0,08 %. Cette différence reste liée à une position ouverte.

## Robustesse sur 139 dates de départ

Les trois premières colonnes de comparaison dénombrent les soldes au bout de 40 séances. Les deux dernières indiquent la différence moyenne du solde de la première règle par rapport à la seconde.

| Comparaison | Supérieur à 0,08 % | Identique | Inférieur | Écart moyen à 0,08 % | Écart moyen à 0,18 % |
|---|---:|---:|---:|---:|---:|
| B face à A | 6 | 102 | 31 | −8,20 $ | −7,21 $ |
| P face à A | 6 | 101 | 32 | −8,99 $ | −9,40 $ |
| C face à A | 3 | 109 | 27 | −8,16 $ | −6,65 $ |
| Q face à A | 6 | 108 | 25 | −7,75 $ | −7,47 $ |
| D face à A | 6 | 102 | 31 | −4,39 $ | −4,98 $ |
| S face à A | 7 | 99 | 33 | −4,85 $ | −6,67 $ |
| B face à P | 7 | 131 | 1 | +0,79 $ | +2,19 $ |
| C face à Q | 7 | 127 | 5 | −0,41 $ | +0,82 $ |
| D face à S | 10 | 126 | 3 | +0,47 $ | +1,69 $ |

Les dix premières décisions restent identiques. À 20 séances et 0,08 %, les six règles dépassent A entre une et cinq fois. À 40 séances, aucune ne satisfait les 70 victoires demandées et tous les écarts médians sont nuls. Les différences de quantité entre SPY et les pilotes ne couvrent que trois dates distinctes pour B et P, cinq pour C et Q, sept pour D et S à 0,08 %.

Deux fenêtres voisines partagent 39 séances sur 40. Sur les quatre fenêtres disjointes, changer de comparateur laisse les quatre soldes identiques pour les trois règles aux deux tarifs. À 0,08 %, supprimer toutes les fenêtres touchées par une même date d’achat, une date à la fois, peut inverser le signe de l’écart moyen de chacune des trois comparaisons. Les données ont déjà servi à d’autres expériences.

## Suite proposée

**E95 pourrait tester le passage du retard à l’avance.** Garder A comme référence et distinguer le titre qui vient de repasser devant les pilotes de celui qui était déjà devant. Mesurer les occasions réellement distinctes sur de nouvelles dates avant de conclure. Les cinq renforcements observés ici suggèrent cette hypothèse, sans fournir de validation indépendante.

## Reproduction et contrôles

Les 1 946 comptes simulés comprennent les sept règles, 139 départs et deux tarifs. Les 11 560 observations quotidiennes de A concordent avec E92-D. Les contrôles recalculent les trois blocs à partir des prix archivés, la chronologie des pilotes, les frais et les montants. Depuis la racine du projet avec les archives locales disponibles, exécuter les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e94_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e94_review
.\.venv\Scripts\python.exe -m pytest --no-cov -o addopts= -q tests/test_us_e94_persistance.py
```

- [Comptes](accounts.csv), [horizons](horizons.csv), [comparaisons](paired.csv), [fenêtres disjointes](disjoint.csv) et [critères de décision](decision.csv).
- [Signaux](signals.csv), [trajectoires](features.csv), [demandes](requests.csv), [plans](plans.csv), [ordres simulés](orders.csv) et [capital quotidien](daily.csv).
- [Activité](activity.csv), [achats concernés](events.csv), [résultats réalisés](impact.csv), [contributions](contributions.csv), [meilleures entrées](winners.csv), [sensibilité par achat](sensitivity.csv), [retrait des dates répétées](drop_date.csv) et [empreintes de contrôle](manifest.json).
