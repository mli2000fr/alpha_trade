"""Regression evidence for the real archived mixed-basis price failures."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_q051_price_repair_20261129 import ROOT,DAILY,SIGNALS,read,verify


@pytest.fixture
def prepared():
    if not (ROOT/'protocol.json').exists():pytest.skip('Research price archive absent')
    return ROOT/'inputs'


def test_dd_and_mli_no_longer_manufacture_split_returns(prepared):
    op=pd.read_parquet(prepared/'open.parquet')
    assert op.at[pd.Timestamp('2026-06-03'),'DD']==145.14
    assert op.at[pd.Timestamp('2026-06-17'),'DD']==145.08
    assert abs(op.at[pd.Timestamp('2026-06-17'),'DD']/op.at[pd.Timestamp('2026-06-03'),'DD']-1)<.001
    assert abs(op.at[pd.Timestamp('2026-06-22'),'MLI']/op.at[pd.Timestamp('2026-06-17'),'MLI']-1)<.01
    assert 1.08<op.at[pd.Timestamp('2026-06-16'),'MLI']/op.at[pd.Timestamp('2026-06-02'),'MLI']<1.10


def test_no_candidate_deleted_or_reranked_by_future_price_quality(prepared):
    for case,source in SIGNALS.items():
        pd.testing.assert_frame_equal(pd.read_parquet(source),pd.read_parquet(prepared/f'signals-{case}.parquet'))
    assert read(ROOT/'protocol.json')['models_and_scores_unchanged'] is True


def test_canonical_prices_preserved_except_documented_successor_continuations(prepared):
    for field in ['open','high','low','close','volume']:
        original=pd.read_parquet(DAILY/(field+'.parquet'))
        corrected=pd.read_parquet(prepared/(field+'.parquet'))
        pd.testing.assert_frame_equal(original.drop(columns=['CUK','TOELY']),corrected.drop(columns=['CUK','TOELY']))
        pd.testing.assert_series_equal(original.CUK.loc[:'2026-05-06'],corrected.CUK.loc[:'2026-05-06'])
        pd.testing.assert_series_equal(original.TOELY.loc[:'2026-09-16'],corrected.TOELY.loc[:'2026-09-16'])
        np.testing.assert_allclose(corrected.CUK.loc['2026-05-07':],corrected.CCL.loc['2026-05-07':])
        assert corrected.TOELY.loc['2026-09-17':].notna().all()
