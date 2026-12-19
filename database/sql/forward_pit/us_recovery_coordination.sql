-- Unwired coordination building blocks. They do not authorize a recovery.
CREATE TABLE IF NOT EXISTS us_recovery_coordination (
    scope VARCHAR(32) NOT NULL PRIMARY KEY,
    maintenance_id CHAR(32) NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS us_recovery_participants (
    participant_id CHAR(32) NOT NULL PRIMARY KEY,
    scope VARCHAR(32) NOT NULL,
    role VARCHAR(32) NOT NULL,
    started_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    INDEX idx_us_recovery_participants_scope (scope)
) ENGINE=InnoDB;

INSERT IGNORE INTO us_recovery_coordination (scope, maintenance_id)
VALUES ('us_paper', NULL);
