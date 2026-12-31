# E89 · Faut-il rétablir les achats après une reprise des pilotes ?

**Conserver E87-B comme référence de recherche.** Attendre trois hausses de suite rapporte 453 $ de plus sur 178 séances, avec un recul plus important. Cette avance disparaît si un seul achat, DKNG le 6 août, conserve le montant prévu par E87-B. Aucune variante ne remplit les [critères fixés avant la simulation](protocole.md). Aucun ajout au suivi virtuel, aucun changement de modèle, de batch ou d’ordre chez le courtier.

![Soldes comparés sur 139 départs et sensibilité au meilleur supplément investi](e89.png)

## Ce que l’on teste

[E88](../us_e88_collectif_20261229/README.md) avait observé plusieurs rebonds après une alerte collective. Peut-on attendre le début du rebond pour investir de nouveau le montant initial sur les prochains achats ?

Les cinq pilotes sont cinq portefeuilles simulés qui proposent des titres. On additionne leurs capitaux à chaque clôture. Un gain collectif peut ainsi coexister avec la baisse d’un ou plusieurs pilotes. Le signal est disponible pour l’ouverture suivante. Il mesure la trajectoire des pilotes et ne permet pas à lui seul de conclure à une inversion du modèle Per Symbol.

- **A** reprend [E87-B](../us_e87_priorite_20261229/README.md), qui réduit jusqu’à 25 % les montants proposés par les pilotes en difficulté.
- **B et C** annulent cette réduction après respectivement deux et trois hausses quotidiennes consécutives du capital collectif. Une clôture stable ou en baisse interrompt la série.
- **D** annule une partie de la réduction selon la vitesse de remontée sur deux séances, rapportée à l’amplitude habituelle des variations des dix dernières séances.
- **U et N** rétablissent toujours la moitié ou la totalité du montant retiré. N reproduit E87-A.

Pour un achat prévu à 10 000 $ et réduit à 8 000 $ par A, U demanderait 9 000 $ et C demanderait 10 000 $ après trois hausses. Les dix premières décisions sont identiques. Les titres proposés, leur classement et les règles de sortie restent les mêmes. Les montants ne concernent que les nouveaux achats. Chaque compte démarre sans position avec 100 000 $, cinq places et des actions entières.

## Résultats au 16 octobre 2026

Soldes en dollars après frais de 0,08 % à chaque achat et à chaque vente. Les trois parcours ont la même date de fin. Le recul maximal mesure la pire baisse depuis un sommet du portefeuille. Les deux dernières colonnes reprennent le parcours du 3 février avec des frais plus élevés.

| Règle | 3 fév. · 178 séances | Recul sur 178 | 18 juin · 84 | 29 juin · 78 | 178 à 0,18 % | Recul à 0,18 % |
|---|---:|---:|---:|---:|---:|---:|
| A · E87-B | 111 775 | −14,57 % | 125 225 | 102 536 | 106 017 | −15,34 % |
| B · Deux hausses | 112 194 | −15,73 % | 125 740 | 103 553 | 106 630 | −16,52 % |
| C · Trois hausses | 112 228 | −15,01 % | 126 063 | 103 051 | 106 434 | −15,82 % |
| D · Vitesse | 110 905 | −15,67 % | 127 425 | 103 063 | 104 739 | −16,47 % |
| U · Moitié systématique | 110 992 | −16,14 % | 126 419 | 102 623 | 104 558 | −16,94 % |
| N · Totalité systématique | 109 520 | −17,88 % | 127 451 | 103 354 | 103 206 | −18,71 % |

B et C terminent devant A sur les trois parcours aux deux tarifs. Aucune variante B, C ou D ne réduit le recul maximal sur ces parcours. Les écarts sont calculés avant arrondi.

### Si l’on démarre un autre jour

Chaque ligne compare les soldes au bout de 40 séances, pour 139 dates de départ du 3 février au 21 août. Une victoire signifie que le solde dépasse celui de A, même si les deux comptes ont perdu de l’argent.

| Règle | Frais par côté | Victoires | Égalités | Défaites | Écart médian |
|---|---:|---:|---:|---:|---:|
| B | 0,08 % | 45 | 22 | 72 | −26 $ |
| C | 0,08 % | 36 | 49 | 54 | 0 $ |
| D | 0,08 % | 60 | 1 | 78 | −44 $ |
| B | 0,18 % | 42 | 24 | 73 | −25 $ |
| C | 0,18 % | 41 | 49 | 49 | 0 $ |
| D | 0,18 % | 58 | 1 | 80 | −56 $ |

Il fallait notamment atteindre 70 victoires et un écart médian positif aux deux tarifs. À 0,08 %, sur les 40 départs où A finit sous 100 000 $, B améliore le solde 5 fois, C 3 fois et D 9 fois. Deux fenêtres voisines partagent 39 séances sur 40. Sur les quatre fenêtres sans chevauchement, B, C et D gagnent respectivement 2, 0 et 2 fois. Ces dates déjà étudiées ne constituent pas une validation indépendante.

## Pourquoi le résultat est fragile

Sur 178 séances à 0,08 %, A, B, C et D réalisent chacun 142 achats. Les trois variantes conservent les dix meilleures entrées de A. Les pertes cumulées sur les opérations clôturées passent toutefois de 67 953 $ pour A à 70 501 $ pour B, 68 715 $ pour C et 70 983 $ pour D.

| Règle | Jours avec demande relevée | Achats avec plus d’actions | Dont achats en période faible | Jours suivis d’une baisse sur cinq séances |
|---|---:|---:|---:|---:|
| B | 36 | 17 | 2 | 20 sur 36 |
| C | 18 | 7 | 0 | 13 sur 18 |
| D | 85 | 41 | 7 | 39 sur 84 |

La période est dite faible si le capital des pilotes baisse encore sur cinq **et** dix séances. C intervient rarement dans cette situation. Sur les 18 jours où C augmente une demande, un seul est encore faible et ce jour-là aucune action supplémentaire n’est achetée. Une proposition peut rester sans exécution, notamment si les places sont occupées.

La dernière colonne décrit après coup le capital collectif des pilotes. Une observation manque en fin de période pour D. Lorsque ce capital recule sur les cinq séances suivantes, les achats renforcés clôturés et comparables rapportent au total 1 090 $ de moins pour B, 375 $ de moins pour C et 1 181 $ de moins pour D que les mêmes achats de A. Quand il se maintient ou progresse, les écarts sont de +1 539 $, +901 $ et +508 $. Ces montants mesurent les opérations jusqu’à leur sortie. La trajectoire future reste exclue de toute décision.

### Contrôle supplémentaire après examen des résultats

Le 6 août, C achète 983 actions DKNG contre 741 pour A. Le gain réalisé passe de 2 891,87 $ à 3 836,31 $, soit **944,44 $ de plus**. À l’inverse, les achats renforcés d’ADMA et ALB le 29 mai coûtent ensemble 548 $ de plus.

Pour chaque variante et chaque tarif, on repère après coup l’achat renforcé qui a apporté le plus de bénéfice supplémentaire réalisé. On conserve cet achat au montant demandé par A et on rejoue tout le portefeuille, y compris les effets ultérieurs sur les liquidités et les quantités. Ce contrôle mesure la concentration du résultat.

| Règle | Achat ramené au montant de A | Écart initial face à A à 0,08 % | Écart après contrôle | Écart après contrôle à 0,18 % |
|---|---|---:|---:|---:|
| B | ZD · 26 février | +418 $ | −1 106 $ | −796 $ |
| C | DKNG · 6 août | +453 $ | −558 $ | −540 $ |
| D | DKNG · 6 août | −870 $ | −1 804 $ | −2 166 $ |

Le mouvement exceptionnel de ZD du 3 mars reste traité comme dans [E82](../us_e82_consensus_20261229/README.md). Les deux améliorations observées sur le parcours complet dépendent chacune d’un seul supplément investi.

**Piste E90.** Isoler les périodes où le capital collectif baisse encore sur cinq et dix séances. Comparer A à un rétablissement partiel dès la première hausse après un ralentissement des pertes. Compter d’abord les épisodes distincts et les achats réellement modifiés. Si les cas sont trop rares, attendre de nouvelles données avant de conclure.

## Vérification et reproduction

Les 1 668 comptes incluent les deux témoins. Les 23 120 observations quotidiennes de A et N concordent avec E87. Depuis la racine du projet, avec les archives locales des expériences précédentes disponibles, exécuter dans cet ordre les commandes suivantes.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e89_replay
.\.venv\Scripts\python.exe -m scripts.research.us_e89_review
.\.venv\Scripts\python.exe -m pytest --no-cov -o addopts= -q tests/test_us_e89_reprise.py
```

- [Comptes](accounts.csv), [comparaisons](comparisons.csv), [témoins](controls.csv), [horizons](horizons.csv) et [critères de décision](decision.csv).
- [Activité](activity.csv), [événements](events.csv), [contributions](contributions.csv), [meilleures entrées](winners.csv) et [sensibilité](sensitivity.csv).
- [Signaux](signals.csv), [demandes](requests.csv), [plans](plans.csv), [ordres simulés](orders.csv), [capital quotidien](daily.csv) et [empreintes de contrôle](manifest.json).
