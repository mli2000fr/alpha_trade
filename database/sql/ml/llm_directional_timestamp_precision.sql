-- Preserve UTC microseconds. Existing values/JSON archives are not shifted.
USE alpha_trade;
ALTER TABLE llm_directional_runs
    MODIFY started_at DATETIME(6) NOT NULL,
    MODIFY completed_at DATETIME(6) NULL,
    MODIFY risk_started_at DATETIME(6) NULL,
    MODIFY execution_started_at DATETIME(6) NULL;
ALTER TABLE llm_directional_assessments
    MODIFY observed_at DATETIME(6) NOT NULL;
ALTER TABLE llm_directional_evaluations
    MODIFY evaluated_at DATETIME(6) NOT NULL;
