import pandas as pd
import pytest
from scripts.research.resume_us_b_dec04_delisting_20261208 import required_prices


def test_unexecutable_signal_is_retained_and_needs_no_invented_holding_prices():
    calendar=pd.bdate_range('2026-05-01','2026-06-30')
    signals=pd.DataFrame(dict(symbol=['THR','AAA'],trade_date=pd.to_datetime(['2026-05-29','2026-05-29'])))
    before=signals.copy(deep=True);needed,audit=required_prices(signals,calendar)
    pd.testing.assert_frame_equal(signals,before)
    assert not any(symbol=='THR' for symbol,day in needed)
    assert len(needed)==11 and audit[0]['entry_date']=='2026-06-01'
    assert audit[0]['signal_retained'] and audit[0]['no_refill']


def test_existing_exposure_crossing_merger_is_never_silently_discarded():
    calendar=pd.bdate_range('2026-05-01','2026-06-30')
    signals=pd.DataFrame(dict(symbol=['THR'],trade_date=pd.to_datetime(['2026-05-27'])))
    with pytest.raises(ValueError,match='merger conversion'):required_prices(signals,calendar)


@pytest.mark.usefixtures('isolated_winner_config')
def test_native_winner_skips_missing_entry_open_without_refill_or_buy():
    from tests.test_winner_daily_entry import port
    book,store,decisions,gaps,audit,rows,kwargs=port(daily_price=float('nan'))
    assert not any(e.get('event')=='BUY_FILL' for e in book.events)
    assert not decisions
    assert any(reason=='DAILY_OPEN_MISSING' for day,symbol,reason in gaps)
