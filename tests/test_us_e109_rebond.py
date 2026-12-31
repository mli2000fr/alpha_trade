"""E109. All information stops at the signal close."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e109_signals import FLAGS, describe, enrich, summarize


def prices(stock=(100, 98, 90, 93), spy=(100, 100, 100, 101)):
    n = len(stock)
    dates = pd.bdate_range("2026-02-05", periods=n + 1)
    return SimpleNamespace(
        dates=dates,
        cols={"X": 0, "SPY": 1},
        close=np.array([*zip(stock, spy, strict=True), [np.nan, np.nan]], dtype=float),
        split=np.ones((n + 1, 2)),
    )


def signal(p, gap=2):
    return describe(p, str(p.dates[-1].date()), str(p.dates[-2].date()), "X", gap)


def test_combination_and_execution_day_independence():
    p = prices()
    r = signal(p)
    assert r["anchor"] == "2026-02-05"
    assert all(r[k] for k in FLAGS.values())
    assert r["absence"] == pytest.approx(-0.10)
    assert r["recovery"] == pytest.approx(0.30)
    p.close[-1] = [1, 1000]
    p.split[-1] = [2, 3]
    assert signal(p) == r


def test_splits_on_both_series():
    p = prices()
    p.close[1:, 0] /= 2
    p.split[1, 0] = 2
    p.close[3:, 1] /= 4
    p.split[3, 1] = 4
    assert signal(p) == signal(prices())


def test_beat_market_but_slowing():
    r = signal(prices((100, 110, 121, 123)))
    assert r["rel_today"] > 0 and not r["relative"]
    assert not r["turn"] and not r["correction"]


def test_flat_eve_and_weak_market():
    r = signal(prices((100, 99, 99, 100), (100, 100, 100, 105)))
    assert r["turn"] and r["correction"] and not r["relative"] and not r["combined"]
    r = signal(prices((100, 99, 98, 97), (100, 100, 100, 95)))
    assert r["relative"] and not r["turn"]


def test_long_absence_and_bad_clock():
    p = prices((100, 98, 99, 98, 97, 96, 98), [100] * 7)
    assert signal(p, 5)["combined"]
    with pytest.raises(ValueError):
        signal(p, 6)
    with pytest.raises(ValueError):
        describe(p, str(p.dates[-1].date()), str(p.dates[-3].date()), "X", 5)


@pytest.mark.parametrize("price", [0, np.nan, np.inf])
def test_bad_prices(price):
    p = prices()
    p.close[1, 1] = price
    r = signal(p)
    assert not r["available_price"] and not any(r[k] for k in FLAGS.values())


def test_same_event_different_launch_history():
    p = prices((100, 99, 98, 96))
    common = {"entry": str(p.dates[-1].date()), "signal": str(p.dates[-2].date()), "symbol": "X", "A": True}
    req = pd.DataFrame(
        [
            dict(common, gap=g, observed=n, back=b, size_B=f)
            for g, n, b, f in [(2, 7, True, 1.0), (2, 5, False, 1.0), (1, 10, False, 0.75)]
        ]
    )
    r = enrich(p, req)
    assert r.available_price.tolist() == [True, False, False]
    assert r.scale_T.tolist() == [1, 1, 1]
    assert r.scale_A.tolist() == r.scale_R.tolist() == [1, 1, 0.75]
    for a in "BCD":
        assert r["scale_" + a].tolist() == [0.75, 1, 0.75]


def test_unclosed_and_omissions():
    d = pd.DataFrame(
        {
            "bp": [8] * 3,
            "symbol": ["TSEM", "Y", "X"],
            "net_return": [0.5, np.nan, -0.05],
            **dict.fromkeys(FLAGS.values(), True),
        }
    )
    r = summarize(d).query("arm=='D' and selected").set_index("trial")
    assert list(r.loc["all", ["events", "closed", "wins"]]) == [3, 2, 1]
    assert r.loc["symbols", "mean"] == pytest.approx(-0.05)
