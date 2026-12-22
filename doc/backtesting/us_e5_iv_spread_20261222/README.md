# E5 — Écart de volatilité implicite entre calls et puts

**Décision de recherche du 22 décembre 2026 — le complément de classement E5 n'est pas retenu.** L'écart d'IV apporte une piste de recherche sur des titres étroitement appariés, mais son ajout au score IV + repli dégrade les résultats à trois et dix séances. La couverture historique reste insuffisante lors de 27 des 53 dates étudiées.

## 1. Couverture et qualité des données

Le replay couvre les dates d'entrée du 21 septembre au 3 décembre 2026, avec coupure à 13 h UTC, sur le même univers que le détecteur LONG indépendant et les résultats de l'audit du 20 décembre.

Les cotations, métadonnées et références du sous-jacent ont été extraites de MySQL en transaction de lecture seule. La collecte historique Alpaca Basic indicative contient les cotations et les données de chaîne. Les métadonnées sont disponibles dans le catalogue différé et les réponses originales du fournisseur.

| Qualification successive | Nombre |
|---|---:|
| Lignes de cotation extraites avec lot terminé, univers et échéances bornés | 544 475 |
| Jour de bourse, délai et racine identifiée | 512 235 |
| Cotations avec IV, spread et horodatage qualifiés | 342 132 |
| Paires call/put d'une séance, même contrat économique et même collecte | 40 864 |
| Triplets à paire constante sur trois séances consécutives | 3 939 |
| Triplets sur les candidats du détecteur | 3 744 |
| Triplets avec les six jambes de contrat confirmées | 3 733 |
| Observations titre-date avec au moins un triplet confirmé | 3 398 |
| Observations avec secteur et repli relatif disponibles | 3 391 |
| Observations finales sur les dates comportant ≥ 50 titres | 2 960 |

Sur les 53 dates d'entrée, le détecteur originel trouve 50 dates admissibles. E5 en conserve **26**. Les trois abstentions du détecteur et 24 dates supplémentaires de faible couverture constituent 27 abstentions E5. Après application du seuil de 50 titres, chaque date retenue compte entre 53 et 186 titres. Seuls quatre des 2 960 rendements à dix séances ne sont pas mesurables après qualification des prix et ruptures.

**Métadonnées.** Le catalogue normalisé suffit initialement pour 2 989 triplets. L'extraction ciblée des réponses Alpaca originales de la même collecte récupère 2 476 jambes manquantes sur 2 476 demandées, dont 2 474 satisfont les conditions contractuelles. Onze des 3 744 triplets potentiels restent exclus après qualification complète et contrôle OCC. Parmi les jambes de toutes les paires de cotation, 55 730 sont qualifiées par le catalogue, 2 474 par la réponse d'origine, 170 écartées par le contrôle OCC et 23 354 demeurent non qualifiées. Ces comptes de jambes dépassent le seul sous-ensemble des triplets candidats.

[Couverture par date](couverture.csv) · [Qualification des métadonnées](metadata.csv) · [Triplets qualifiés](../../../artifacts/research/us_e5_iv_spread/20261222-v1/triples_qualified.parquet)

## 2. Contrat de calcul

Pour une observation donnée, les contrats doivent porter le même sous-jacent, le même strike, la même échéance et les racines OCC attendues pour chaque jambe. Les deux contrats sont standards, de style américain, de taille et multiplicateur 100. Les composantes de livraison ajustées sont écartées. Le catalogue doit être connu avant la coupure de la séance suivante, et dater de 14 jours au plus. Les réponses d'origine de la même collecte complètent sa couverture. Les ajustements OCC connus, rattachés à la racine et situés entre 90 jours avant la collecte et l'échéance, écartent la paire.

Du jour de la collecte à l'échéance, il faut entre 7 et 25 jours calendaires. La distance du strike est au plus 5 % du prix de référence SIP archivé dans la même collecte, pour la même date de marché. Les références historiques issues du format journalier utilisent la clôture du jour et le format minute utilise le prix SIP de référence du collecteur. Les prix de référence absents sont écartés. Les deux quotes doivent avoir un bid positif d'au moins 0,01 USD, un ask supérieur ou égal, un spread relatif au plus égal à 50 % et une IV positive finie. Chaque quote doit se trouver dans les 30 minutes avant la clôture régulière ou au plus cinq minutes après celle-ci, antérieure à sa réception. L'écart d'horodatage entre les deux quotes ne dépasse pas cinq minutes. Les deux lignes proviennent du même run et partagent exactement le même horodatage d'observation du collecteur.

Les trois captures doivent être disponibles avant les coupures respectives des trois séances suivantes et provenir de trois séances NYSE réellement consécutives. Les deux symboles de contrat restent identiques sur les trois dates. Aucun strike ni aucune échéance ne peut être substitué. Si plusieurs paires communes satisfont les contrôles, leur moyenne équipondérée détermine le signal.

```text
écart = IV(call) − IV(put)
niveau = moyenne des trois écarts à paire constante
variation = dernier écart − premier écart
```

La moyenne des IV call/put de ces mêmes paires sert à l'appariement des titres. Les cotations indicatives et le délai variable de collecte limitent la fidélité des IV. Les deux IV peuvent intégrer des méthodes de calcul et des primes de liquidité différentes. L'écart mesuré est un signal de recherche dont la conversion en prix d'exécution ou en arbitrage n'a pas été établie.

## 3. Classement sur la couverture commune

Les trois classements utilisent exactement les mêmes 2 960 candidats du détecteur. Les rangs centiles sont recalculés chaque jour. Le témoin privilégie IV faible et repli. La variante principale donne un tiers du poids au rang de variation positive de l'écart call-put, un tiers à l'IV faible et un tiers au repli. La variante de sensibilité emploie le rang de niveau positif moyen à la place du rang de variation. Toutes les variantes retiennent les 20 premières places, avec symbole pour départager. L'entrée a lieu à l'ouverture de la séance de décision, la sortie à la clôture de la troisième ou de la dixième séance, frais aller-retour de 20 pb. Chaque date reçoit le même poids.

| Panier | Net à 3 séances | Net à 10 séances | Gagnants à 10 séances | Gain ≥ 5 % | Perte ≥ 5 % |
|---|---:|---:|---:|---:|---:|
| IV faible + repli (témoin) | +0,29 % | +0,24 % | 50,77 % | 19,23 % | 17,88 % |
| IV + repli + variation de l'écart | +0,06 % | −0,38 % | 46,75 % | 17,22 % | 21,36 % |
| IV + repli + niveau de l'écart | +0,11 % | −0,03 % | 49,74 % | 17,94 % | 18,08 % |
| Univers commun | −0,14 % | −1,31 % | 41,99 % | 18,14 % | 28,45 % |

Chaque sélection top20 contient 520 places expérimentales, avec 520 rendements mesurables pour le témoin, 518 pour la variation et 519 pour le niveau. La variante variation conserve 311 des 520 choix du témoin et la variante niveau en conserve 329. Chacune change au moins un titre sur les 26 dates.

La différence moyenne de rendement net à dix séances est de **−0,62 point** pour la variation et de −0,28 point pour le niveau. Bootstrap stationnaire apparié du calendrier, 5 000 tirages et blocs moyens de dix séances.

| Écart contre le témoin | Moyenne | Intervalle descriptif 95 % |
|---|---:|---:|
| Variation, dix séances | −0,62 pt | [−1,04 ; −0,13] |
| Niveau, dix séances | −0,28 pt | [−0,64 ; +0,14] |
| Variation, trois séances | −0,23 pt | [−0,37 ; −0,09] |

Les intervalles restent descriptifs, sans correction pour les expériences multiples précédant E5. La couverture concentrée sur certaines dates et le chevauchement des fenêtres réduisent l'information indépendante.

La variante variation surpasse le témoin sur 8 dates sur 26 et la variante niveau sur 9. Sur les 24 dates aux trois paniers entièrement mesurables, la différence à dix séances est de −0,55 point pour la variation et −0,24 point pour le niveau. Hors octobre, elle est respectivement de −0,34 et −0,06 point. Huit des dix décalages de dates non chevauchantes de la variante variation donnent une différence négative. Chaque décalage n'a qu'une à quatre occurrences.

[Paniers et titres](paniers.csv) · [Résultats consolidés](synthese.csv) · [Écarts quotidiens](ecarts_quotidiens.csv) · [Intervalles](incertitude.csv) · [Achats communs](achats_communs.csv) · [Sensibilités](sensibilite.csv)

## 4. Comparaison de titres appariés

Le test apparié cherche à isoler la variation de l'écart d'IV. À date et secteur identiques, les titres au-dessus et en dessous de la médiane de variation sont appariés un à un. Les écarts absolus de repli relatif et d'IV moyenne des paires sont limités à 0,5 et 3 points. L'appariement ignore les rendements futurs.

Au total, 109 paires de titres sont mesurables sur 22 dates, soit environ cinq paires par jour. L'écart moyen de variation des IV est de 9,31 points entre les groupes, avec un déséquilibre de repli relatif de +0,05 point et d'IV moyenne de −0,18 point.

| Hautes moins basses variations d'IV | Différence de rendement | Intervalle descriptif 95 % |
|---|---:|---:|
| Trois séances | +0,31 pt | [−0,81 ; +1,74] |
| Dix séances | +0,62 pt | [−0,57 ; +2,59] |

Ce résultat est compatible avec l'hypothèse directionnelle E5. La moyenne est positive en septembre, octobre et décembre partiel mais négative en novembre à dix séances. La faible taille de l'échantillon et les intervalles larges empêchent de tirer une conclusion opérationnelle. Le signal de variation peut contenir de l'information dans un sous-ensemble apparié et rester préjudiciable quand il remplace un tiers du classement global.

[Paires de titres](appariement.csv) · [Comparaisons quotidiennes](appariement_quotidien.csv) · [Intervalles appariés](appariement_incertitude.csv) · [Répartition mensuelle des paniers](mensuel.csv)

## 5. Conclusion

L'hypothèse E5 est examinée sur des paires de contrats constantes, avec métadonnées, dates de disponibilité et frais de simulation identiques pour les trois classements. Les données permettent une première mesure sur 26 dates seulement. Le résultat apparié positif est incertain. Le classement complémentaire est défavorable, même en dehors d'octobre et lorsque tous les résultats du jour sont observables. Le détecteur IV + repli demeure la référence retenue.

Les 16 tests ciblés passent, dont trois nouveaux tests sur les triplets consécutifs, la qualification des métadonnées et l'appariement. L'étude utilise les archives de recherche et conserve les extractions dans son propre dossier.

### Reproduction

Avec les extractions existantes, le calcul suivant reproduit les candidats, la sélection des paires, les triplets et tous les tableaux.

```powershell
.\.venv\Scripts\python.exe -m scripts.research.us_e5_iv_spread
.\.venv\Scripts\python.exe -m scripts.research.us_e5_report
.\.venv\Scripts\python.exe -m pytest -q -o addopts="" --no-cov tests/test_us_e5_iv_spread.py tests/test_us_e4_rebound.py tests/test_long_us_experimental.py
```

Les deux scripts d'extraction lisent la base locale et produisent les Parquet. Les exécuter uniquement pour reconstituer les extraits manquants. Les données récentes pourraient différer si des reprises ont eu lieu depuis l'étude.

[Manifeste](manifest.json) · [Extraction](../../../scripts/research/us_e5_extract.py) · [Métadonnées ciblées](../../../scripts/research/us_e5_metadata_extract.py) · [Paires et triplets](../../../scripts/research/us_e5_iv_spread.py) · [Rapport](../../../scripts/research/us_e5_report.py) · [Tests](../../../tests/test_us_e5_iv_spread.py) · [Panel individuel](../../../artifacts/research/us_e5_iv_spread/20261222-v1/panel.parquet)
