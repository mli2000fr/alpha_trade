import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e20_rebond as e
from scripts.research.us_e20_portfolio import order, permutations


def panel():
    x = pd.DataFrame(
        {
            "date": pd.Timestamp("2024-12-05"),
            "symbol": range(20),
            "past60": np.arange(20, 0, -1) / 100,
            "history_ok": True,
            "group": "faded",
            "dip15": np.log(0.94),
            "vs15": -0.02,
            "gain2": 0.01,
            "gain5": 0.03,
            "vs2": 0.01,
            "vs5": 0.02,
            "braking": 0.02,
            "volatility_change": -0.01,
            "volume_change": -0.01,
        }
    )
    return x


def test_leader_correction_and_confirmations():
    x = panel()
    x.loc[1, "vs2"] = -0.01
    x.loc[2, ["gain2", "gain5"]] = -0.01
    x.loc[3, "volume_change"] = 0.1
    x.loc[4, "vs15"] = 0.1
    z = e.evaluate(x)
    assert z.leader.sum() == 5
    assert z.stage.iloc[:6].tolist() == ["confirmed", "early", "falling", "confirmed", "outside", "outside"]
    assert z.e20.iloc[:6].tolist() == [5, 4, 0, 4, 0, 0]
    assert z.strict.iloc[:6].tolist() == [5, 0, 0, 0, 0, 0]
    assert z.bounce.iloc[:6].tolist() == [3, 3, 0, 3, 0, 0]
    assert z.dip.iloc[:6].tolist() == [3, 3, 3, 3, 0, 0]


def test_sparse_history_and_missing_rows():
    x = panel()
    x.loc[0, "history_ok"] = False
    assert e.evaluate(x).loc[0, list(e.ARMS[1:])].isna().all()
    x.loc[:2, "past60"] = np.nan
    assert e.evaluate(x).e20.isna().all()


def test_disjoint_intervals_and_no_future_values():
    idx = pd.bdate_range("2022-01-03", periods=100)
    r = pd.DataFrame(
        {"A": [0.01] * 60 + [-0.01] * 10 + [-0.003] * 5 + [0.004] * 3 + [0.01] * 2 + [0.0] * 20}, index=idx
    )
    spy = pd.Series(100.0, index=idx)
    vol = pd.DataFrame({"A": 1000.0}, index=idx)
    i, j = np.array([79]), np.array([0])
    x = e.observe(r, vol, spy, i, j)
    assert x.past60.item() == pytest.approx(0.6)
    assert x.dip15.item() == pytest.approx(-0.115)
    assert x.braking.item() == pytest.approx(0.007)
    assert x.gain5.item() == pytest.approx(0.032)
    assert x.gain2.item() == pytest.approx(0.02)
    assert x.volume_change.item() == pytest.approx(0, abs=1e-12)
    r.iloc[80:] = -0.1
    vol.iloc[80:] = 0
    spy.iloc[80:] = 50.0
    pd.testing.assert_frame_equal(x, e.observe(r, vol, spy, i, j))
    vol.iloc[74] = 0
    assert not e.observe(r, vol, spy, i, j).history_ok.item()
    with pytest.raises(ValueError, match="calendar"):
        e.observe(r, vol, spy, np.array([78]), j)


def test_price_drop_needs_absolute_and_relative_weakness():
    x = panel()
    x.loc[0, "dip15"] = np.log(0.951)
    x.loc[1, "dip15"] = np.log(0.95)
    x.loc[2, "vs15"] = 0.0
    x.loc[3, "braking"] = 0.0
    x.loc[4, "gain5"] = 0.0
    z = e.evaluate(x)
    assert z.setup.iloc[:5].tolist() == [False, True, False, True, True]
    assert z.e20.iloc[:5].tolist() == [0, 5, 0, 4, 4]


def test_priority_ties_keep_baseline_and_missing_slots():
    names = list("ABCDE")
    assert order(names, dict.fromkeys(names, 0)) == names
    assert order(names, {"A": 0, "B": 0, "D": 2, "E": 0}) == list("ADCBE")
    assert order(names, {"A": 0, "B": 0, "D": 3, "E": 0}) == list("DACBE")
    assert names == list("ABCDE")


def test_permutations_preserve_ties_and_day():
    data = [{"A": 0, "D": 3, "C": 3}, {}, {"B": 0, "E": 5}]
    a = permutations(data, np.random.default_rng(20))
    assert a == permutations(data, np.random.default_rng(20))
    for before, after in zip(data, a, strict=True):
        assert before.keys() == after.keys()
        assert sorted(before.values()) == sorted(after.values())
