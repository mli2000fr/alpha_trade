# E103 · Faut-il renforcer le dernier pilote persistant ?

**Conserver E98-B à 50 % sur ce signal.** Sur 178 séances, porter la demande à 75 % coûte 196,67 $ et la porter à 100 % coûte 442,25 $ à 0,08 % de frais par côté. Le recul maximal reste identique. Un seul achat explique ce résultat sur le parcours principal. Sur les 139 départs glissants de 40 séances, seuls huit portefeuilles changent à ce tarif, dont sept terminent en retrait. Aucune variante retenue pour le suivi virtuel. Aucune modification du batch.

## Pourquoi les hausses d’E102 ne se retrouvent pas dans le portefeuille

[E102](../us_e102_derniere_voix_20261230/README.md) mesurait la variation du cours entre l’ouverture et la clôture de la cinquième séance. Parmi 17 cas sous alerte avec le même pilote, 15 montaient. Cinq couples date-titre ont effectivement donné lieu à un achat dans le témoin avec cinq séances observables sur le même départ. Les cinq cours étaient en hausse à cet horizon. Le portefeuille suit toutefois ses propres règles de sortie, dont une vente de protection en cours de séance.

![Cours à cinq séances et rendement net à la vente](e103.png)

| Achat | Variation brute à 5 séances | Sortie simulée | Rendement net du témoin |
|---|---:|---|---:|
| TRIP · 2 mars | +7,76 % | Stop le 13 mars | −5,12 % |
| CSTL · 12 mai | +1,95 % | Stop le 13 mai | −5,17 % |
| EPAM · 24 juin | +4,50 % | Échéance le 9 juillet | +9,14 % |
| LBRT · 27 juillet | +9,54 % | Stop le 28 juillet | −5,13 % |
| PLAB · 20 août | +0,03 % | Stop le 28 août | −5,15 % |

CSTL et LBRT ont déclenché le stop dès le lendemain de l’achat, avant de remonter. TRIP et PLAB l’ont déclenché après la cinquième séance. Le rendement net rapporte le résultat enregistré à la vente au montant acheté, avec les frais du témoin. Les mouvements à cinq séances sont hors frais et dividendes. BWIN et une occurrence de LBRT ont moins de cinq séances observables. Ils restent inclus dans le replay de 40 séances. Les cinq couples du tableau correspondent à six achats, car PLAB intervient sur deux départs glissants.

## Méthode

Le [protocole](protocole.md) reprend les propositions des cinq pilotes E98 et les alertes E96-C de chaque tarif. Le titre doit avoir reçu au moins deux propositions à la séance précédente et une seule aujourd’hui, émise par un pilote déjà présent hier. Le dernier pilote propose un achat à la clôture du signal. L’ouverture suivante détermine si le portefeuille peut l’exécuter.

Sur ce signal, les trois comptes demandent respectivement 50 %, 75 % et 100 % de la taille initialement prévue par E91-C avant la protection mixte. Les autres demandes restent celles d’E98-B. Le classement, les cinq places, les quantités entières et les règles de sortie sont communs. Chaque compte gère sa trésorerie et ses positions indépendamment. Aucun filtre fondé sur les achats exécutés ou leurs résultats futurs.

## Solde et baisse maximale sur 178 séances

Capital de départ de 100 000 $ le 3 février 2026. Fin du parcours le 16 octobre 2026. Les frais s’appliquent à l’achat et à la vente.

| Variante | Solde à 0,08 % | Baisse maximale | Solde à 0,18 % | Baisse maximale |
|---|---:|---:|---:|---:|
| A · E98-B, 50 % | 119 291,60 $ | 12,43 % | 114 071,42 $ | 12,42 % |
| B · E103, 75 % | 119 094,93 $ | 12,43 % | 113 850,90 $ | 12,42 % |
| C · E103, 100 % | 118 849,35 $ | 12,43 % | 113 603,90 $ | 12,42 % |

Le seul renforcement du parcours principal concerne PLAB le 20 août. À 0,08 %, l’achat à 30,24 $ porte sur 295, 442 ou 590 actions. Le stop à 28,73 $ entraîne des pertes nettes de 459,37 $, 688,27 $ et 918,73 $. Pour C, les 459,37 $ de perte supplémentaire sont partiellement compensés par 17,12 $ sur le reste du parcours. Rétablir la taille initiale pour PLAB reproduit exactement le résultat du témoin. Les deux variantes conservent les dix meilleures entrées closes du témoin aux deux tarifs.

Les résultats changent avec la date de départ. Sur 84 séances à partir du 18 juin, B termine à +275,03 $ et C à +538,98 $ face au témoin à 0,08 %. Tout cet avantage repose sur TRIP le 24 septembre. Sur 78 séances à partir du 29 juin, les trois soldes sont égaux à 0,08 %. À 0,18 %, B et C gagnent respectivement 204,29 $ et 386,26 $ face au témoin sur ces 78 séances. Le portefeuille peut exécuter des achats différents selon les frais.

## Robustesse sur les 139 départs glissants

| Frais | Variante | Mieux / égal / moins bien | Écart moyen sur 139 départs | Écart moyen sur les départs modifiés |
|---|---|---:|---:|---:|
| 0,08 % | B | 1 / 131 / 7 | −7,06 $ | −122,67 $ |
| 0,08 % | C | 1 / 131 / 7 | −14,77 $ | −256,67 $ |
| 0,18 % | B | 2 / 129 / 8 | −8,12 $ | −112,80 $ |
| 0,18 % | C | 2 / 129 / 8 | −16,91 $ | −235,06 $ |

À 0,08 %, 112 départs n’ont pas de signal et 19 autres ont une demande modifiée sans effet sur les quantités. Les 29 demandes de renforcement se traduisent par huit achats sur six dates. À 0,18 %, 113 départs n’ont pas de signal, 16 ont une demande sans effet et dix sont modifiés. Les 139 fenêtres se chevauchent. Les quatre fenêtres disjointes donnent quatre égalités aux deux tarifs.

L’alerte demande dix séances terminées. Les résultats sont donc identiques à cinq et dix séances. À vingt séances à 0,08 %, on observe une victoire, deux défaites et 136 égalités par variante. À quarante séances, aucun des départs n’améliore la baisse maximale. À 0,08 %, B la dégrade dans trois départs et C dans quatre.

### Dépendance aux achats individuels

Pour chaque signal, le replay rétablit la demande de A uniquement sur la date et le titre considérés, puis recalcule les positions et la trésorerie jusqu’à la fin. Pour les résultats sur 139 départs, cette correction est appliquée ensemble à tous les départs concernés par le même achat.

- À 0,08 %, EPAM le 24 juin apporte l’unique victoire. En annulant son renforcement, l’écart moyen tombe à −9,77 $ pour B et −20,04 $ pour C.
- LBRT le 27 juillet est le renforcement le plus coûteux en moyenne sur les départs. Rétablir la demande initiale sur LBRT laisse encore −4,03 $ pour B et −8,72 $ pour C.
- À 0,18 %, l’écart moyen reste également négatif après chaque retrait individuel. Même le retrait le plus favorable laisse −3,35 $ pour B et −7,37 $ pour C.

Les deux variantes échouent aux critères fixés. Le seuil de 70 victoires est inaccessible vu la rareté du signal, et les départs effectivement modifiés sont eux-mêmes majoritairement défavorables. Les données ont déjà servi à définir E102. Cette étude ne permet pas de généraliser la fréquence des stops ni de conclure qu’il faudrait les supprimer.

**Piste E104.** Sur l’ensemble des achats du témoin E98-B, distinguer les stops suivis d’une reprise avant la cinquième séance, les hausses à cinq séances suivies d’un stop et les pertes durablement évitées. Comparer ensuite la sortie actuelle à une sortie à cinq séances avec le même stop. Cette séparation permet d’étudier le délai de sortie sans faire disparaître la protection.

## Reproduction et contrôle

- [Demandes](requests.csv), [alertes](signals.csv), [comptes](accounts.csv), [trajectoires quotidiennes](daily.csv), [ordres](orders.csv) et [montants demandés après protection](plans.csv).
- [Comparaisons par horizon](paired.csv), [fenêtres disjointes](disjoint.csv), [décision](decision.csv), [départs non modifiés](unaffected.csv) et [meilleures entrées](winners.csv).
- [Achats ciblés](alert_orders.csv), [cours et sorties](signal_vs_trade.csv), [attribution des écarts](attribution.csv), [retrait individuel](omit_alert.csv), [retrait sur les 139 départs](omit_rolling.csv) et [empreintes de contrôle](manifest.json).

Depuis la racine du projet, avec l’environnement existant et les archives locales, exécuter dans cet ordre.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e103_replay
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e103_review
.\.venv\Scripts\python.exe -X utf8 -m scripts.research.us_e103_chart
.\.venv\Scripts\python.exe -X utf8 -m pytest --no-cov -o addopts= -q tests/test_us_e103_renforcement.py
```

834 comptes simulés, soit 139 départs × trois règles × deux tarifs. Les 11 560 observations quotidiennes du témoin, ses demandes après protection, ses ordres et soldes concordent avec E100-A. Les votes E98 confirment les signaux E102 indépendamment de la simulation. Les 151 tests ciblés d’E78 à E103 ont réussi. Joblib a utilisé le nombre de cœurs logiques après un avertissement de détection des cœurs physiques.
