# E129 · Réparation des cours et audit des 1 786 titres US

**1er janvier 2027.** Les 11 séries étudiées en détail dans [E128](../us_e128_20270101/README.md) ont été corrigées dans MySQL sur ce poste. **Différer le réentraînement** jusqu’au contrôle groupé des volumes et de la couverture d’octobre. Le modèle f84316 reste actif. Les deux modèles déjà entraînés, les listes, les ordres, les comptes virtuels et le suivi E110 sont inchangés.

[Tableau des 1 786 titres](univers.csv) · [Volumes à examiner en premier](volumes_prioritaires.csv) · [Historiques arrêtés](historiques_arretes.csv) · [Détail des séances](details.csv) · [Rapport avant entraînement](controle_entrainement.csv)

## 1. Modifications réellement effectuées

La [migration](../../../scripts/repair_e129_splits.py) a contrôlé 42 407 lignes et leurs miroirs. Elle a modifié **42 370 lignes de stock_bars_daily et 42 353 de stock_bars en 1D** dans une transaction InnoDB. Les deux tables recouvrent en grande partie les mêmes observations. L’écart provient des rendements propres à la table quotidienne et des jours où les deux sources coexistent. Aucune barre intrajournalière ni version fournisseur n’a été modifiée. Sur la fenêtre auditée depuis décembre 2016, les lectures prioritaires changent sur 18 417 lignes et uniquement sur les 11 titres prévus. La migration remonte au premier historique disponible pour les changements d’unité, jusqu’en 1996 selon le titre. L’audit systématique des autres titres commence le 27 décembre 2016.

| Titres | Traitement |
|---|---|
| SNEX, MNST, SFBS, RUSHA, EMBJ, SITM | Harmonisation des prix et des volumes avec les dates et facteurs publiés dans [E128](../us_e128_20270101/README.md). Les intervalles déjà corrigés sont distingués de ceux dont seul le volume était surajusté. |
| ATRO | Facteur de cotation 1,253 observé autour du 15 juin, également indiqué dans [l’historique de cotation](https://m.splithistory.com/atro/). La [distribution de titres de classe B](https://infomemo.theocc.com/infomemos?number=59143#page=2) porte sur une action pour cinq. Le facteur de cotation ne décrit pas le nombre de titres livrés. Les 1er et 2 juin et les 9–12 juin étaient déjà sur la nouvelle échelle. |
| CLBK | Conversion de 2,2 pour 1 [documentée par le Nasdaq](https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2026-510). Volume réduit sur le segment déjà ajusté du 13 au 20 juillet. |
| AVB, REZI, SPGI | Retrait des ajustements anticipés sur les seuls blocs identifiés. Rétablissement de la base de cotation avant [fusion AVB](https://stockanalysis.com/stocks/avb/history/), [scission REZI](https://investor.adiglobal.com/news/news-details/2026/Resideo-Board-of-Directors-Sets-Record-Date-and-Announces-Expected-Timing-for-Spin-off-of-ADI-Global-Distribution/default.aspx) et [scission SPGI](https://investor.spglobal.com/mobility-global/default.aspx). |

Les facteurs des prix et des volumes sont indépendants. Les prix OHLC, clôture ajustée et VWAP ont huit décimales, les volumes sont arrondis à l’unité. Les rendements déjà renseignés ont été recalculés aux changements d’échelle. Le 9 juin, le rendement quotidien d’ATRO passe de −19,94 % à +0,32 %. Les anciennes opérations de SNEX, RUSHA, MNST et ATRO ont aussi été prises en compte pour éviter de multiplier les volumes plusieurs fois. La normalisation corrige une échelle. Elle ne reconstitue pas le nombre exact de titres de chaque transaction à partir des données d’origine arrondies.

**Limite économique.** Une scission peut encore faire baisser le cours du parent le jour réel de détachement. Par exemple, REZI ouvre le 4 août environ 28 % sous sa clôture précédente. La valeur de la filiale distribuée ne figure pas dans un rendement calculé uniquement sur le cours du parent. Ces fenêtres doivent être identifiées dans toute étude de rendement total.

[Modifications depuis 2016](modifications.csv) · [Comparaison des cibles à dix séances](cibles.csv)

En réappliquant les fonctions du projet à l’historique 2020–2026, 162 amplitudes Oracle et 126 rendements LONG varient, avec **72 inversions de signe**, dont les 31 trouvées sur les six premiers titres dans E128. Le calcul porte sur les cibles calculables des 11 titres. Les fenêtres se chevauchent. Ce chiffre ne décrit ni le nombre d’ordres ni la performance d’un futur modèle.

## 2. Couverture et qualité après correction

Les deux listes `univers_filtred_tradable.txt` de `config/univers_batch` et `config/univers` contiennent les mêmes 1 786 titres distincts. Tous figurent dans la liste de collecte de 13 103 symboles. Parmi eux, 242 ne figurent pas dans `action_ordinaire.txt`, qui a un périmètre différent. Ces listes de collecte élargies n’ont pas fait l’objet du contrôle historique intégral. DD et MLI restent hors des 1 786, même si l’ancien modèle les connaît. SPY est le témoin de marché.

| Contrôle | Constat |
|---|---|
| Calendrier et prix | 4 355 118 lignes quotidiennes du 27 décembre 2016 au 31 décembre 2026 après sélection de source. Aucun OHLC incohérent, jour hors calendrier, changement d’identifiant interne ou rendement renseigné divergent de plus de 0,1 point sur séances consécutives. |
| Miroir | Aucune divergence OHLC ou volume à source identique sur les lignes retenues. 8 252 lignes comparent deux fournisseurs distincts. Les six lignes synthétiques sans miroir ne sont pas assimilées à des prix réels. |
| Ouverture brute | 3 899 711 recoupements à 9 h 30, heure de New York. 98 titres OTC sans ouverture brute comparable. Le nombre d’alertes stables d’E128 passe de 43 à 27, de 24 à 8 depuis 2020. Toutes les alertes corrigées de 2026 ont disparu. LEG reste à examiner. |
| Autre fournisseur | 134 143 clôtures correspondantes sur 1 652 titres via Business Quant à partir de septembre 2026. Aucune différence supérieure à 10 % après remise sur la même échelle. Un petit écart ou une absence de données peut donc échapper à ce contrôle. |
| Couverture interne | 3 680 séances absentes entre la première et la dernière observation de 100 titres. Les suspensions, changements d’identité et interruptions de source doivent être distingués. |
| Volume nul | 6 125 observations dont 1 436 depuis 2020 sur 182 titres. Depuis 2020, 15 titres ont des séries d’au moins cinq séances consécutives sans volume, dont CWEN.A (39), LEG (24) et LBRDK (19). |
| Identité | IAC est marqué inactif. Pour 19 titres, le rapport entre ouverture brute et quotidienne est particulièrement instable sur au moins deux mois. Examiner en priorité GEN, GOLD, TEN, CNR et B. Le même code peut avoir désigné des instruments différents. |

**Le problème du 19 octobre est quantifié.** Le 16 octobre, 1 742 titres ont une barre quotidienne. Le 19 octobre, 1 646 restent présents. Les 96 historiques qui s’arrêtent le 16 comprennent 95 OTC et ATKR. Le seuil de 93 % exige 1 661 titres pour 1 786. Il manque donc au minimum 15 titres le 19 octobre, même avant le calcul des indicateurs. Au 31 décembre, seuls 1 626 titres ont une barre. Les 160 historiques arrêtés comprennent 98 OTC, 41 NYSE et 21 Nasdaq. Une fin de cotation légitime et un défaut de collecte exigent des réponses différentes.

Dans [le tableau principal](univers.csv), 103 titres sont classés en priorité prix, 412 en priorité couverture ou volume et 1 271 sans alerte prioritaire. Ces classes servent au tri. Le nombre de titres exempts de défauts ne peut pas être déduit d’un filtre statistique. Les colonnes vides de comparaison signifient que le contrôle n’était pas disponible.

[Transitions de prix](ruptures.csv) · [Mois instables](ecarts_mensuels.csv) · [Écarts de clôture](ecarts_independants.csv)

## 3. Nouveaux problèmes à traiter par groupe

### Volumes ajustés plusieurs fois

Les 1 786 séries ont été parcourues. Sur 239 titres sélectionnés par transitions ou écarts persistants d’échelle, 556 225 séances ont aussi été agrégées à partir des barres brutes de cinq minutes. Le rapport du volume quotidien au volume intrajournalier est divisé par le facteur de prix. Les enchères et horaires diffèrent entre les sources. Leur quotient ne vaut donc pas nécessairement 1.

Sur ces 239 titres, 151 ont au moins un segment atypique. Parmi eux, **67 titres et 76 segments** réunissent des indices spécifiques d’ajustement multiple. Chaque segment prioritaire couvre au moins 60 observations, avec une dispersion relative du facteur inférieure à 1 %, un facteur d’au moins 1,45 et une médiane qui redevient plausible après retrait d’un facteur. Les intervalles mesurés dépendent des séances disponibles et ne constituent pas des bornes d’écriture SQL.

| Séance vérifiée | Volume en base | Historique publié | Rapport |
|---|---:|---:|---:|
| [BKNG, 2 avril 2026](https://ca.finance.yahoo.com/quote/BKNG/history/) | 146 312 500 | 5 852 500 | 25 |
| [GOOGL, 15 juillet 2022](https://finance.yahoo.com/quote/GOOGL/history/?period1=1640995200&period2=1672531200) | 935 400 000 | 46 770 000 | 20 |
| [TSLA, 28 août 2020](https://finance.yahoo.com/quote/TSLA/history/?period1=1585407060&period2=1743173444) | 4 518 270 000 | 301 218 000 | 15 |

L’[adaptateur EODHD](../../../service/eodhd/adapters.py) multiplie le volume reçu par le facteur cumulé. Lorsque le volume d’entrée a déjà été ajusté, cette règle produit exactement le défaut observé. Les réponses originales de chaque import ne sont pas toutes disponibles. Ce mécanisme reste une explication à vérifier, surtout pour les changements de ticker. Les 67 titres nouvellement signalés restent inchangés.

[Segments prioritaires](volumes_prioritaires.csv) · [Tous les segments analysables](volumes.csv) · [Séances témoins](temoins_volume.csv)

### Prix, identité et sources

- Vérifier les ADR TKOMY, DWAHY et TOELY. [TKOMY](https://finance.yahoo.com/quote/TKOMY/history/) présente un facteur 15 le 7 octobre. [DWAHY](https://finance.yahoo.com/quote/DWAHY/history/) est déjà sur une autre échelle dans la base le 8 octobre. [TOELY](https://stockanalysis.com/quote/otc/TOELY/history/) change d’échelle en juillet puis s’arrête le 16 septembre avant l’événement d’octobre. Ne pas recoller une autre cotation sur le seul critère du nom.
- Contrôler les dernières lignes AMWD et THR, la scission CTVA et le passage de source sur CLF le 19 octobre. Examiner les 8 alertes résiduelles depuis 2020 sur ACIC, BIP, COR, CZR, GOLD, LEG et TEN. Un mouvement de marché réel doit rester dans la série.
- Obtenir les séances manquantes depuis une source autorisée ou documenter la fin de cotation. Ne pas remplir automatiquement les absences avec la dernière clôture. Aucune collecte EODHD n’a été réactivée.

## 4. Prévention et reproduction

Le [contrôle avant entraînement](../../../modelFactory/oracle_path/split_checks.py) vérifie désormais les régressions E126 et E129 sur les 14 titres concernés lorsque les dates sont incluses. Sur les 11 d’E129, il contrôle le rapport ouverture / clôture précédente et le produit prix × volume des séances témoins. Les tolérances de 2 % et 10 % permettent un réajustement uniforme ultérieur. Une régression sur ces témoins, un doublon ou des OHLC invalides interrompent l’entraînement Oracle parcours.

Pour les nouveaux lots et les reprises, [le moteur](../../../modelFactory/oracle_path/train.py) produit également `oracle_path/market_checks.json` avant l’ajustement des modèles. Les trous, volumes nuls, variations des médianes de volume sur deux fenêtres de 20 séances, grands écarts de prix et témoins encore suspects des 67 titres y sont signalés. Ces avertissements ne déclenchent aucune écriture de prix. Sur 2020–2026, 582 titres génèrent un avertissement, avec des critères différents du tri approfondi. Le rapprochement complet avec les données intrajournalières reste une opération de recherche séparée.

La sauvegarde locale est `backups/e129_splits/20270101T082641Z_b55c89d9b011.json.gz`. L’empreinte après validation a été vérifiée sur une nouvelle connexion. Nouvelle simulation à zéro écriture et simulation de retour arrière conformes. La restauration restitue les valeurs de marché. MySQL gère les horodatages techniques.

Sur un autre PC, mettre d’abord les sources à jour puis exécuter la simulation. La migration n’accepte que la photographie exacte avant correction ou celle déjà corrigée. Si les données diffèrent, examiner les différences au lieu de changer les empreintes.

```powershell
.\.venv\Scripts\python.exe -m scripts.repair_e129_splits
```

L’option `--apply` applique la correction après sauvegarde. Sur ce poste elle a déjà été effectuée. L’option `--restore CHEMIN` simule la restauration, avec écriture uniquement si `--apply` est également présent.

Pour répéter le contrôle de cette période, conserver les ouvertures E128 et la copie locale avant migration dans `artifacts/research/us_e129/before`. Les scripts suivants relisent les sources locales et régénèrent les rapports E129.

```powershell
python -m scripts.research.us_e129_sources
python -m scripts.research.us_e129_sources volume
python -m scripts.research.us_e129_audit
python -m scripts.research.us_e129_effect
```

