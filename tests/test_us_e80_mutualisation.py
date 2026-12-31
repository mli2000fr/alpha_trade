from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e80_panel import personal
from scripts.research.us_e80_replay import with_missing_opens
from scripts.research.us_e80_train import combine, select


def test_personal_labels_not_known_early():
    a = pd.DataFrame(
        {"net": 0.0, "long": 0.0, "relative_strength_20": 1.0, "rolling_volatility_20": 0.1}, index=range(140)
    )
    a.loc[50, ["long", "net"]] = [1, 0.12]
    p = personal(a)
    assert np.isnan(p.hit60[39])
    assert p.hit60[60] == 0 and p.net252[60] == 0
    assert p.hit60[61] == pytest.approx(1 / 51)
    assert p.net60[120] == pytest.approx(0.12 / 60)
    assert p.net60[121] == 0


def test_dynamic_weights_with_delayed_labels():
    x = pd.DataFrame(
        {
            "t": np.repeat(np.arange(42), 2),
            "A": [0.9, 0.1] * 42,
            "B": [0.5, 0.5] * 42,
            "C": [0.1, 0.9] * 42,
            "y": [0, 1] * 42,
        }
    )
    x["trade_date"] = pd.to_datetime("2026-01-01") + pd.to_timedelta(x.t, unit="D")
    a = combine(x)
    assert (a.B == 0.5).all()
    assert a.weight_C.iloc[:20].eq(0.5).all()
    assert a.weight_C.iloc[20:].eq(0.8).all()
    assert x.loc[x.t.eq(25), "D"].tolist() == pytest.approx([0.6, 0.9])
    x.loc[x.t >= 15, "y"] = 1 - x.loc[x.t >= 15, "y"]
    b = combine(x)
    pd.testing.assert_series_equal(a.weight_C.iloc[:26], b.weight_C.iloc[:26])
    assert b.weight_C.iloc[-1] == pytest.approx(0.2)


def test_broad_and_narrow_have_same_budget():
    g = pd.DataFrame(
        {
            "trade_date": 1,
            "symbol": ["M", "N", "O"],
            "oracle_rank": [3, 2, 1],
            "B": [0.3, 0.3, 0.4],
            "C": [0.2, 0.3, 0.1],
            "D": [0.7, 0.3, 0.9],
            "restricted": [True, True, False],
        }
    )
    ref = pd.DataFrame({"trade_date": 1, "symbol": ["M", "N"], "arm": ["A", "F"], "priority": 1})
    result = select(g, ref).set_index("arm").symbol
    assert result.to_dict() == dict(zip("ABCDXYZF", "MONONNMN", strict=True))


def test_unpriced_name_is_never_marked():
    dates = pd.date_range("2026-01-01", periods=2)
    d = str(dates[1].date())
    tape = {"X": np.ones((2, 4))}
    prices = SimpleNamespace(cols={"Y": 0}, open=np.array([[5.0], [np.nan]]))
    m = SimpleNamespace(prices=prices, dates=dates, t={d: tape}, quality={(d, "Y"): "MISSING"})

    def build(m, *args):
        day = m.t[d]
        return [
            SimpleNamespace(slate=pd.DataFrame({"symbol": ["Y"]}), tape=day, inputs=(None, None, {"Y": day["Y"][0, 0]}))
        ]

    day = with_missing_opens(build, m, "B", *dates)[0]
    assert "Y" not in day.tape and np.isnan(day.inputs[2]["Y"])
    prices.open[1, 0] = 1.0
    with pytest.raises(ValueError, match="Inconsistent"):
        with_missing_opens(build, m, "B", *dates)
