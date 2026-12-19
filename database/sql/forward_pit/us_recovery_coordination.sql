-- Unwired coordination building blocks. They do not authorize a recovery.
CREATE TABLE IF NOT EXISTS us_recovery_coordination (
    scope VARCHAR(32) NOT NULL PRIMARY KEY,
    maintenance_id CHAR(32) NULL,
    maintenance_invalidated BOOLEAN NOT NULL DEFAULT FALSE,
    emergency_generation BIGINT UNSIGNED NOT NULL DEFAULT 0
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS us_recovery_participants (
    participant_id CHAR(32) NOT NULL PRIMARY KEY,
    scope VARCHAR(32) NOT NULL,
    role VARCHAR(32) NOT NULL,
    started_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    INDEX idx_us_recovery_participants_scope (scope)
) ENGINE=InnoDB;

-- Candidate observations are not resolution receipts and confer no authority.
CREATE TABLE IF NOT EXISTS us_interrupted_run_observations (
    observation_id CHAR(32) NOT NULL PRIMARY KEY,
    run_id VARCHAR(64) NOT NULL,
    observed_at_utc DATETIME(6) NOT NULL,
    evidence_json LONGTEXT NOT NULL,
    INDEX idx_us_interrupted_observations_run (run_id)
) ENGINE=InnoDB;

INSERT IGNORE INTO us_recovery_coordination (scope, maintenance_id)
VALUES ('us_paper', NULL);
