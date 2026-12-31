# E126 · Correction des ajustements avant entraînement US

Le 31 décembre 2026, la migration locale a corrigé KLAC, SBS et NVDA. Les trois titres restent dans l’univers. Le [rapport E126 initial](../us_e126_audit_20261231/README.md) et les lots historiques restent les témoins de la situation antérieure.

## Décisions et références

Les historiques utilisent l’unité de cotation après fractionnement, sans dividendes. Même diviseur pour ouverture, haut, bas, clôture, clôture ajustée et VWAP. Calcul décimal sur huit décimales. Le rendement simple est recalculé au changement d’échelle s’il était renseigné.

- **KLAC** · [KLA a annoncé un fractionnement par 10 avec cotation ajustée le 12 juin 2026](https://ir.kla.com/sec-filings/all-sec-filings/content/0001193125-26-212093/d116682d8k.htm). Avant cette séance, division des prix par 10 et multiplication des volumes par 10, sauf les 1, 2, 9, 10 et 11 juin. Les prix de ces cinq séances étaient déjà ajustés et leurs volumes devaient être divisés par 10, comme le confirme [l’historique de marché](https://chartexchange.com/symbol/nasdaq-klac/historical/). Le 18 juin, les cours concordent et le volume était nul. ChartExchange et [FinanceCharts](https://www.financecharts.com/stocks/KLAC/summary/price) donnent 26 167 269 titres. Seul ce volume manquant a été complété.
- **SBS** · [Sabesp indique la première séance des ADR ajustés à New York le 7 mai 2026](https://www.sec.gov/Archives/edgar/data/1170858/000129281426002570/sbs20260427_6k1.htm). Prix divisés par 5 et volumes multipliés par 5 jusqu’au 6 mai inclus. La clôture de 33,16 devient 6,632, en accord avec [les prix NYSE](https://chartexchange.com/symbol/nyse-sbs/historical/). Les neuf volumes nuls de 2002 et 2003 sont conservés, hors période étudiée.
- **NVDA** · [Historique des six opérations](https://companiesmarketcap.com/nvidia/stock-splits), dont les annonces NVIDIA de [2021](https://nvidianews.nvidia.com/news/nvidia-announces-four-for-one-stock-split-pending-stockholder-approval-at-annual-meeting-set-for-june-3) et [2024](https://investor.nvidia.com/news/press-release-details/2024/NVIDIA-Announces-Financial-Results-for-First-Quarter-Fiscal-2025/). Diviseurs successifs de 480, 240, 120, 60, 40, 10 puis 1. Les changements de série interviennent les 27 juin 2000, 17 septembre 2001 (première cotation disponible après le 10), 7 avril 2006, 11 septembre 2007, 20 juillet 2021 et 10 juin 2024. Volumes conservés. Les médianes de vingt séances de part et d’autre de juin 2024 sont de 424 puis 291 millions de titres. Appliquer encore un facteur 10 aurait introduit une rupture.

## Contrôles en base et effet sur l’apprentissage

Sur les seules lignes eodhd_eod au format split, 20 003 lignes de stock_bars_daily ont changé, dont 7 580 KLAC, 6 037 SBS et 6 386 NVDA. Le miroir stock_bars en 1D a changé sur 20 002 lignes. Le 7 mai pour SBS, seul le rendement de la table quotidienne change. Les 168 lignes Alpaca SIP des trois titres restent identiques. Aucun appel de collecte EODHD.

| Titre | Date | Rendement enregistré avant | Après |
|---|---|---:|---:|
| KLAC | 01/06/2026 | −89,90 % | +0,95 % |
| KLAC | 03/06/2026 | +939,07 % | +3,91 % |
| KLAC | 09/06/2026 | −89,85 % | +1,49 % |
| SBS | 07/05/2026 | −80,79 % | −3,95 % |

Du 1er janvier 2020 au 30 décembre 2026, les lectures de `load_universe_bars` et `load_bars` concordent exactement sur les 5 274 lignes communes de cours, volumes, dates, titres, sources et marques de remplissage. Comparaison avant/après sur le calendrier NYSE avec `symbol_paths` et `directional.labels` à dix séances, stop 5 %, frais 0,08 % par jambe. Les changements se comptent uniquement parmi les cibles calculables dans les deux versions, avant les sélections Oracle.

| Titre | Amplitudes modifiées | Cibles LONG changeant de signe | Cibles LONG redevenues calculables |
|---|---:|---:|---:|
| KLAC | 13 | 7 | 12 |
| SBS | 10 | 0 | 0 |
| NVDA | 20 | 8 | 0 |

Les 15 changements de signe concernent des exemples historiques. Ils ne mesurent aucun gain de portefeuille. Le modèle f84316 passe encore sa validation de contrat. Ses poids et ses archives demeurent inchangés.

## Exploitation et restauration

Le [contrôle Oracle parcours](../../../modelFactory/oracle_path/split_checks.py) vérifie les paires de séances concernées, amorçage de 1 100 jours inclus. Les ratios ouverture et clôtures sur clôture précédente doivent rester entre 0,75 et 1,33 sur ces paires. Pour les six volumes KLAC identifiés, le produit clôture × volume doit être positif et inférieur à 10 milliards de dollars. Ces bornes servent uniquement à détecter une réapparition des anomalies observées. Le contrôle échouait pour chaque titre avant correction et réussit après. La révision E126-1 entre dans le protocole des nouveaux entraînements concernés. Utiliser un nouveau lot pour éviter la reprise d’anciens calculs.

La [migration](../../../scripts/repair_e126_splits.py) verrouille les deux séries dans une transaction InnoDB. Les valeurs communes aux deux tables sont sauvegardées une seule fois après contrôle de leur égalité. L’empreinte porte sur les 20 008 lignes lues, y compris les séances témoins. Seul l’historique exact contrôlé sur ce poste est accepté. La restauration restitue les valeurs de marché et laisse MySQL actualiser last_updated. Une nouvelle simulation après validation indique zéro écriture. Le retour arrière a été vérifié en simulation.

```powershell
.\.venv\Scripts\python.exe -m scripts.repair_e126_splits
.\.venv\Scripts\python.exe -m scripts.repair_e126_splits --restore backups/e126_splits/20261231T213545Z_7f867df9c994.json.gz
```

Sans `--apply`, ces deux commandes sont en lecture seule. La sauvegarde est locale, hors Git. Les [tests de régression](../../../tests/test_e126_split_repair.py) couvrent notamment les doubles ajustements, la restauration et le refus d’un historique partiellement modifié.
