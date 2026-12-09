"""V3 price qualification with all replay status writes confined to its folder.

No change to the original sealed scripts, models, predictions or price inputs.
Only two aggregate status destinations are redirected into this version's
workspace; the outer supervisor publishes progress after the guard exits.
"""
from datetime import datetime,UTC
from pathlib import Path
from unittest.mock import patch

from scripts.research import repair_us_b_model_refresh_prices_20261207 as v2
from scripts.research.repair_us_b_model_refresh_prices_v3_20261207 import qualify_overlap

ROOT=v2.ORIGINAL/'price-repair-v4'


def main():
    from modelFactory.oracle_path import train
    original=train.atomic_json
    ROOT.mkdir(exist_ok=True)
    policy=dict(adapter_sha256=train.digest(__file__),overlap_adapter_sha256=train.digest(qualify_overlap.__code__.co_filename),
        native_price_basis_sha256=train.digest('backtesting/winner_daily_protection.py'),
        relative_tolerance=.01,guard_root=str(ROOT),
        redirected_status_files=['progress.json','comparison-price-repaired.json'],
        economic_changes=False,SQL_writes=0,production_changed=False)
    marker=ROOT/'qualification-policy.json'
    if marker.exists() and v2.study.read(marker)!=policy:raise ValueError('Resume policy changed')
    original(marker,policy)
    original(v2.ORIGINAL/'progress.json',dict(status='RUNNING',phase='comparison_price_repair',
        comparison_path=str(ROOT),current_training='INDEPENDENT',updated_at=datetime.now(UTC).isoformat()))
    destinations={str((v2.ORIGINAL/name).resolve()):ROOT/name for name in policy['redirected_status_files']}
    def scoped_status(path,value):return original(destinations.get(str(Path(path).resolve()),path),value)
    v2.ROOT=ROOT;v2.verify_overlap=qualify_overlap
    with patch.object(train,'atomic_json',scoped_status):v2.main()
    original(v2.ORIGINAL/'progress.json',v2.study.read(ROOT/'progress.json'))
    original(v2.ORIGINAL/'comparison-price-repaired.json',v2.study.read(ROOT/'comparison.json'))


if __name__=='__main__':
    try:main()
    except Exception as exc:
        from modelFactory.oracle_path.train import atomic_json
        failure=dict(status='FAILED',error=str(exc),phase='price_repair_v4',observed_at=datetime.now(UTC).isoformat())
        atomic_json(ROOT/'failure.json',failure);atomic_json(v2.ORIGINAL/'progress.json',failure)
        raise
