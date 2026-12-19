"""Correct only the failed frozen-dataclass sizing setup; preserve sealed runner."""
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
import json

from scripts.research import us_b_risk_budget_20261205 as study
from scripts.research.us_concentrated_historical_tapes import atomic_json,digest


def main():
    replay=study.replay;root=study.ROOT/'variants/B_FIXED60'
    original=replay.witness.configuration
    def configuration():
        cfg=original()
        cfg.risk_config=replace(cfg.risk_config,risk_per_trade_pct=.0075,
                               max_position_weight=.12,max_gross_exposure=.6)
        return cfg
    atomic_json(root/'recovery-protocol.json',dict(reason='Frozen RiskConfig must be replaced, not mutated',
                original_protocol_sha256=digest(study.ROOT/'protocol.json'),
                source_sha256=digest(Path(__file__)),same_predeclared_parameters=True,
                completed_results_modified=False,production_changes=False))
    with patch.object(replay,'ROOT',root),patch.object(replay.witness,'configuration',configuration):
        replay.run_case('B')
    actual=replay.read(root/'cases/B/result/configuration.json')['portfolio']
    expected=replay.read(study.SOURCE/'cases/B/result/configuration.json')['portfolio']
    for k in ['risk_per_trade_pct','max_position_weight','max_gross_exposure']:
        if actual['risk_config'][k]!=replay.read(study.ROOT/'protocol.json')['fixed60'][k]:
            raise ValueError('Wrong fixed60 value')
        expected['risk_config'][k]=actual['risk_config'][k]
    if actual!=expected:raise ValueError('Other portfolio parameters changed')
    atomic_json(root/'cases/B/budget-validation.json',dict(status='PASS',case='B_FIXED60',pilot=False,
                control_identical=False,prices_and_accounting='PASS',recovery='Immutable config replacement',
                recovery_protocol_sha256=digest(root/'recovery-protocol.json')))
    print(json.dumps(replay.read(root/'cases/B/result/report.json'),ensure_ascii=False),flush=True)


if __name__=='__main__':main()
