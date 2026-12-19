"""Resume the in-sample B replay with local cross-feed transition qualification.

Keep the 1% threshold unchanged. Check the last two available sessions BEFORE
the first missing date, rather than demanding identical venue OHLC over the
entire wider download window. Archive all older overlap differences as well.
No prices are rescaled, no symbols excluded, no thresholds chosen by returns.
"""
import argparse
from datetime import datetime,UTC
import json
import logging
from pathlib import Path
import subprocess
import sys
import os
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts.research import us_b_dec04_retrospective_20261208 as study


def qualify_transition(primary,recovered,symbol,first_missing):
    from scripts.research.repair_us_b_model_refresh_prices_v3_20261207 import qualify_overlap
    overlaps=primary.loc[primary.symbol.eq(symbol)].merge(recovered.loc[recovered.symbol.eq(symbol)],
        on=['date','symbol'],suffixes=('_db','_recovered'),validate='one_to_one')
    earlier=overlaps.loc[overlaps.date.lt(pd.Timestamp(first_missing))].sort_values('date')
    if len(earlier)<2:raise ValueError('Two pre-gap price anchors required for '+symbol)
    anchors=earlier.tail(2).date
    checked=qualify_overlap(primary.loc[primary.date.isin(anchors)],recovered,symbol)
    errors={c:float(np.max(np.abs(overlaps[c+'_recovered'].to_numpy(float)/overlaps[c+'_db'].to_numpy(float)-1)))
        for c in ['open','high','low','close']}
    checked.update(anchor_policy='LAST_TWO_QUALIFIED_SESSIONS_BEFORE_FIRST_GAP',first_missing=str(pd.Timestamp(first_missing).date()),
        all_overlap_sessions=len(overlaps),all_overlap_max_relative_error=errors,
        provider_prints_not_identical=True,price_rescaling=False)
    return checked


def main(argv=None):
    logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(name)s %(message)s')
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('phase',choices=['all','prices'])
    parser.add_argument('--allow-in-sample-lookahead',action='store_true');args=parser.parse_args(argv)
    if not args.allow_in_sample_lookahead:raise ValueError('Explicit lookahead authorization required')
    from modelFactory.oracle_path.train import atomic_json,digest
    root=study.ROOT;plan=study.read(root/'protocol.json');study.verify(plan)
    if args.phase=='all':
        evidence=dict(adapter_sha256=digest(__file__),original_plan_sha256=digest(root/'protocol.json'),
            old_price_qualifier_sha256=digest('scripts/research/repair_us_b_model_refresh_prices_v3_20261207.py'),
            anchor_policy='LAST_TWO_QUALIFIED_SESSIONS_BEFORE_FIRST_GAP',relative_tolerance=.01,
            thresholds_and_models_unchanged=True,SQL_writes=0,production_changed=False)
        marker=root/'resume-price-transition.json'
        if marker.exists() and study.read(marker)!=evidence:raise ValueError('Resume policy changed')
        atomic_json(marker,evidence)
        for phase in ['prices','replay']:
            study.progress(phase.upper()+'_RESUMED')
            module=__spec__.name if phase=='prices' else study.__name__
            with (root/(phase+'-resume.stdout.log')).open('ab') as out,(root/(phase+'-resume.stderr.log')).open('ab') as err:
                result=subprocess.run([sys.executable,'-X','utf8','-u','-m',module,phase,'--allow-in-sample-lookahead'],
                    stdout=out,stderr=err,check=False,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            if result.returncode:raise RuntimeError('Resume '+phase+' failed; inspect '+phase+'-resume.stderr.log')
        study.verify(plan)
        atomic_json(root/'progress.json',dict(status='COMPLETED_EXPLORATORY',evaluation_mode=study.MODE))
        from ihm.services.backtesting_import import import_continuous_winner
        record=import_continuous_winner(root,run_id=plan['history_id'],
            label='B témoin TOP10 — refresh-dec04 fixe — AVEC ANTICIPATION — 2021–2026')
        atomic_json(root/'ihm.json',dict(run_id=record['run_id']));return
    from scripts.research import repair_us_b_model_refresh_prices_v3_20261207 as price_check
    from scripts.research.repair_us_b_model_refresh_prices_20261207 import yahoo_frame
    from hashlib import sha256
    def check(primary,recovered,symbol):
        gaps=pd.read_csv(root/'prices/initial-gaps.csv',parse_dates=['date'])
        first=gaps.loc[gaps.symbol.eq(symbol),'date'].min()
        # Capture the original function before patching its module attribute.
        with patch.object(price_check,'qualify_overlap',original):
            return qualify_transition(primary,recovered,symbol,first)
    original=price_check.qualify_overlap
    with study.isolated(allow_prices=True),patch.object(price_check,'qualify_overlap',check):
        # Reuse the already downloaded Yahoo response; no duplicate request.
        local=root/'prices'/('symbol-'+sha256(b'LNVGY').hexdigest()[:20])
        if (local/'yahoo.json').exists() and not (local/'qualified.seal.json').exists():
            primary=pd.read_parquet(root/'prices/primary.parquet')
            recovered=yahoo_frame(study.read(local/'yahoo.json'),'LNVGY')
            evidence=check(primary,recovered,'LNVGY');evidence['raw_response_sha256']=digest(local/'yahoo.json')
            atomic_json(local/'validation.json',evidence)
            recovered.to_parquet(local/'qualified.parquet',index=False)
            atomic_json(local/'qualified.seal.json',dict(sha256=digest(local/'qualified.parquet')))
        study.prices(plan)


if __name__=='__main__':
    try:main()
    except Exception as exc:
        from modelFactory.oracle_path.train import atomic_json
        failure=dict(status='FAILED',error_type=type(exc).__name__,error=str(exc),phase=sys.argv[1:],evaluation_mode=study.MODE)
        atomic_json(study.ROOT/'progress.json',failure)
        atomic_json(study.ROOT/'resume-failure.json',failure)
        raise
