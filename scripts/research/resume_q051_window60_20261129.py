"""Resume the sealed study with typed empty anti-SL serving metadata.

The sealed driver, model inputs and completed LONG weights are unchanged.
Only empty serve-rows date columns are normalized before the original head
routine reads .dt.year. No observations or predictions are manufactured.
"""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import pandas as pd

from scripts.research import us_q051_window60_20261129 as study
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest


def typed_empty_dates(reader):
    def read(path, *args, **kwargs):
        frame = reader(path, *args, **kwargs)
        if (Path(path).name == 'serve-rows.parquet' and frame.empty
                and 'date' in frame.columns):
            frame['date'] = pd.to_datetime(frame['date'])
        return frame
    return read


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--year', type=int, choices=range(2021, 2027))
    args = parser.parse_args()
    root = study.ROOT
    plan = study.read(root / 'protocol.json')
    study.verify({k: v for k, v in plan['sources'].items() if k.endswith('.py')})
    if args.year:
        with patch.object(pd, 'read_parquet', typed_empty_dates(pd.read_parquet)):
            study.train_head(args.year)
        return
    receipt = root / 'resume-empty-dates.json'
    details = dict(
        status='RUNNING', started_at_utc=datetime.now(timezone.utc).isoformat(),
        repair='Cast only empty serve-rows.date to datetime; original head routine unchanged',
        source_sha256=digest(Path(__file__)), original_driver_sha256=digest(Path(study.__file__)),
        completed_LONG_models_preserved=True, inputs_changed=False,
        observations_added=0, production_changes=False)
    atomic_json(receipt, details)
    try:
        for year in range(2021, 2027):
            if (root / 'heads' / str(year) / 'done.json').exists():
                study.verify(study.read(root / 'heads' / str(year) / 'done.json')['files'])
                continue
            atomic_json(root / 'progress.json', dict(status='TRAINING_ANTI60', year=year,
                completed_LONG_chunks=432, total_LONG_chunks=432))
            with (root / 'logs' / f'resume-head-{year}.log').open('ab') as log:
                subprocess.run([sys.executable, '-X', 'utf8', '-u', '-m',
                    'scripts.research.resume_q051_window60_20261129', '--year', str(year)],
                    stdout=log, stderr=subprocess.STDOUT, check=True,
                    creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        subprocess.run([sys.executable, '-X', 'utf8', '-u', '-m',
            'scripts.research.us_q051_window60_20261129', '--phase', 'all', '--workers', '4'], check=True)
        subprocess.run([sys.executable, '-X', 'utf8', '-u', '-m',
            'scripts.research.audit_q051_window60_20261129'], check=True)
        atomic_json(receipt, {**details, 'status': 'COMPLETED',
            'finished_at_utc': datetime.now(timezone.utc).isoformat()})
    except BaseException as exc:
        atomic_json(receipt, {**details, 'status': 'FAILED', 'error': str(exc)})
        atomic_json(root / 'progress.json', dict(status='FAILED', error=str(exc)))
        raise


if __name__ == '__main__':
    main()
