"""Resume only unfinished capital replays; never refit completed models."""
from datetime import datetime,timezone
import json

from scripts.research import run_us_pipeline_improvements_20261205 as campaign
from scripts.research import us_b_risk_budget_20261205 as risk
from scripts.research.us_concentrated_historical_tapes import atomic_json


def main():
    root=campaign.ROOT
    models=json.loads((root/'models/selection-validation.json').read_text(encoding='utf-8'))
    if models.get('status')!='PASS' or models.get('annual_control_identical') is not True:
        raise ValueError('Completed models and selections must be qualified before resuming')
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    recovery=root/'recovery';recovery.mkdir(exist_ok=True)
    atomic_json(recovery/(stamp+'.json'),dict(reason='Replay processes absent; prior progress stalled',
        previous_progress=json.loads((root/'progress.json').read_text(encoding='utf-8')),
        completed_models_reused=True,completed_replays_reused=True,production_changes=False))
    try:
        campaign.status('REPLAYING_LONG_MODEL_VARIANTS_RESUMED',status='RUNNING')
        campaign.call('scripts.research.us_b_calibration_replays_20261205',['--phase','all'],
                      'model-replays-recovery-'+stamp+'.log')
        risk.finish()
        campaign.finish()
        campaign.status('COMPLETED_EXPLORATORY',status='COMPLETED_EXPLORATORY')
    except BaseException as exc:
        campaign.status('FAILED',status='FAILED',error_type=type(exc).__name__,error=str(exc));raise


if __name__=='__main__':main()
