-- Contrôles de l'inventaire au 20 décembre 2026, schéma alpha_trade.
-- Les tables non versionnées peuvent changer après la date de l'audit.
START TRANSACTION READ ONLY;

SELECT batch_name, SUM(status IN ('COMPLETED', 'COMPLETED_WITH_WARNINGS')) AS termines,
       SUM(status = 'COMPLETED_WITH_WARNINGS') AS avertissements,
       SUM(status = 'FAILED') AS echecs,
       MAX(CASE WHEN status IN ('COMPLETED', 'COMPLETED_WITH_WARNINGS') THEN finished_at END) AS fin
FROM pit_collection_runs
WHERE started_at < '2026-12-21' AND batch_name NOT LIKE 'us_pipeline%'
GROUP BY batch_name;

SELECT COUNT(*) AS lignes, COUNT(DISTINCT symbol) AS symboles,
       COUNT(DISTINCT snapshot_date) AS dates, SUM(historical_pit_qualified) AS qualifies
FROM stock_ipo_eodhd_history;

SELECT COUNT(*) AS lignes, COUNT(DISTINCT old_option_root) AS racines
FROM option_contract_adjustments;

SELECT COUNT(*) AS lignes, COUNT(DISTINCT symbol) AS symboles,
       COUNT(DISTINCT event_type) AS libelles, SUM(event_type LIKE '%<%') AS balises_possibles
FROM sec_corporate_events;

SELECT form_type, COUNT(*) AS lignes, COUNT(issuer_symbol) AS symboles_renseignes,
       COUNT(DISTINCT issuer_symbol) AS symboles, COUNT(report_period) AS periodes_renseignees
FROM sec_ownership_snapshots GROUP BY form_type;

WITH ecarts AS (
    SELECT DATEDIFF(trade_date, fiscal_period_end) AS jours
    FROM stock_fundamentals_daily
    WHERE source = 'SEC_EDGAR' AND form IN ('10-Q', '10-K')
      AND trade_date >= '2026-07-01' AND fetched_at >= '2026-09-01'
      AND fetched_at < '2026-12-21' AND fiscal_period_end IS NOT NULL
), rangs AS (
    SELECT jours, ROW_NUMBER() OVER (ORDER BY jours) AS rang, COUNT(*) OVER () AS total FROM ecarts
)
SELECT MAX(total) AS lignes, AVG(jours) AS mediane_jours
FROM rangs WHERE rang IN (FLOOR((total + 1)/2), FLOOR((total + 2)/2));

ROLLBACK;
