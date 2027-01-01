from types import SimpleNamespace

import pandas as pd
import pytest

from scripts.research.us_e128_audit import scan
from scripts.research.us_e128_labels import harmonize
from scripts.research.us_e128_replay import filtered


def bars(prices, dates=None):
    if dates is None:
        dates = pd.bdate_range("2026-07-09", periods=len(prices))
    return pd.DataFrame(dict(symbol="MNST", date=dates, open=prices, high=prices, low=prices,
                             close=prices, adj_close=prices, volume=10, is_filled=0))


@pytest.mark.parametrize("daily,raw,count", [
    ([100, 100, 50, 50], [100, 100, 100, 100], 1),
    ([100, 100, 50, 50], [100, 100, 50, 50], 0),
    ([50, 50, 50, 50], [100, 100, 50, 50], 0),
    ([100, 100, 50, 50], [100, 100, 100, None], 0),
])
def test_raw_confirmation(daily, raw, count):
    x = bars(daily)
    stats, _, _ = scan(x, x[["date", "symbol"]].assign(raw_open=raw))
    assert stats.alertes.iloc[0] == count
    assert stats.controles.iloc[0] == pd.Series(raw).count()


def test_no_bridge_over_missing_open_or_duplicate():
    x = bars([100, 100, 100, 50, 50])
    y = x[["date", "symbol"]].assign(raw_open=100).drop(index=2)
    assert scan(x, y)[0].alertes.iloc[0] == 0
    with pytest.raises(AssertionError):
        scan(x, pd.concat([y, y]))


def test_snex_already_adjusted_segments_and_no_mutation():
    dates = pd.to_datetime(["2026-06-08", "2026-06-09", "2026-06-18", "2026-06-22",
                            "2026-07-10", "2026-07-13", "2026-07-20"])
    x = bars([150., 100., 100., 150., 150., 100., 100.], dates).assign(symbol="SNEX")
    old = x.copy()
    out = harmonize(x, "SNEX")
    assert out.open.eq(100).all() and out.adj_close.eq(100).all()
    pd.testing.assert_series_equal(out.volume, x.volume)
    pd.testing.assert_frame_equal(old, x)


def test_veto_only_from_first_break_on_each_slate():
    days = {date: {name: [SimpleNamespace(symbol=s) for s in ("MNST", "AAPL")]
                   for name in ("base", "second")}
            for date in pd.to_datetime(["2026-07-10", "2026-07-13"])}
    early, late = filtered(days).values()
    assert all(len(v) == 2 for v in early.values())
    assert all([x.symbol for x in v] == ["AAPL"] for v in late.values())
