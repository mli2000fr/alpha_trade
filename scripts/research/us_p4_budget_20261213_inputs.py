"""Read the same archived price sources as the original B and Q051 simulations."""
from scripts.research import us_b_allocation_20261213 as replay
from scripts.research import us_b_allocation_20261213_prices as cache
from scripts.research import us_gap_size_20261212 as gap
from scripts.research.us_b_marginal_capital_20261213 import folder,CAPITALS,p3,digest,atomic_json
from unittest.mock import patch
from pathlib import Path
import numpy as np
import pandas as pd

OUT=Path('artifacts/research/us_p4_budget/20261213-v1')
PROTECTED_B=Path('artifacts/research/us_b_c_budget/20261130-v1/variants/B_C/cases/B/result')
CASES=('C','B','B2','T0','T3')
def signals(profile):
    path=gap.signals(profile)
    assert digest(path)==p3.read(gap.BASE[profile]/'protocol.json')['signal_hash']
    return pd.read_parquet(path).assign(ev=np.nan)

def prepare():
    slate=signals('C')
    tape=p3.driver.archive.Tape('Q051_TOP10')
    with patch.object(cache,'OUT',OUT/'q051'),patch.object(p3,'SIGNALS',gap.signals('C')),patch.object(
            p3,'load_expectations',return_value=slate),patch.object(p3.driver.archive,'Tape',return_value=tape):
        cache.prepare()

def market(profile):
    if profile=='T0':return replay.Market()
    slate=signals(profile)
    with patch.object(replay,'OUT',OUT/'q051' if profile=='C' else replay.OUT),patch.object(
            p3,'load_expectations',return_value=slate):
        return replay.Market()

if __name__=='__main__':prepare()
