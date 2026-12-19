import pandas as pd
import pytest
from scripts.research.repair_us_b_model_refresh_prices_20261207 import append_missing,verify_overlap,yahoo_frame


def payload():
    stamps=[int(pd.Timestamp(d,tz='America/New_York').timestamp()) for d in ['2026-10-15 09:30','2026-10-16 09:30','2026-10-19 09:30']]
    return dict(chart=dict(result=[dict(meta=dict(symbol='TKOMY',currency='USD',instrumentType='EQUITY',
        exchangeTimezoneName='America/New_York'),timestamp=stamps,indicators=dict(quote=[dict(
        open=[3.36,3.45,3.60],high=[3.50,3.53,3.60],low=[3.36,3.45,3.37],close=[3.39,3.48,3.48],volume=[10,20,30])]))]))


def test_real_rows_fill_only_missing_keys_without_changing_existing_prices():
    fresh=yahoo_frame(payload(),'TKOMY');original=fresh.iloc[:2].copy()
    original['data_source']='eodhd_eod'
    assert verify_overlap(original,fresh,'TKOMY')['sessions']==2
    merged,added=append_missing(original,fresh)
    assert len(added)==1 and len(merged)==3
    pd.testing.assert_frame_equal(merged.iloc[:2].reset_index(drop=True),original.reset_index(drop=True))
    assert merged.iloc[-1]['open']==3.60


def test_unqualified_identity_or_price_scale_is_rejected():
    p=payload();p['chart']['result'][0]['meta']['currency']='JPY'
    with pytest.raises(ValueError,match='currency'):yahoo_frame(p,'TKOMY')
    fresh=yahoo_frame(payload(),'TKOMY');original=fresh.iloc[:2].copy();original['open']*=10
    with pytest.raises(ValueError,match='scale mismatch'):verify_overlap(original,fresh,'TKOMY')
    with pytest.raises(ValueError,match='Two historical'):verify_overlap(fresh.iloc[:1],fresh,'TKOMY')
    with pytest.raises(ValueError,match='Duplicate'):append_missing(pd.concat([fresh,fresh]),fresh)


def test_v3_records_small_cross_feed_differences_but_rejects_another_price_scale():
    from scripts.research.repair_us_b_model_refresh_prices_v3_20261207 import qualify_overlap
    fresh=yahoo_frame(payload(),'TKOMY');original=fresh.iloc[:2].copy()
    original['open']*=1.005
    result=qualify_overlap(original,fresh,'TKOMY')
    assert 0<result['max_relative_error_by_field']['open']<.01
    assert result['volume_not_equated']
    original['open']*=1.1
    with pytest.raises(ValueError,match='exceeds'):qualify_overlap(original,fresh,'TKOMY')
