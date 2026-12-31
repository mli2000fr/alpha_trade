from types import SimpleNamespace

import numpy as np
import pandas as pd

from scripts.research.us_e125_selection import H, alerts, marks, match, pair_ids, paired


def test_matching_prioritizes_coverage_and_never_reuses_rejections():
    v = np.array([[0.25], [0.10], [0.20], [0.40], [0.99]])
    a, b = match(v, np.array([True, True, False, False, False]))
    assert set(zip(a, b, strict=True)) == {(0, 3), (1, 2)}
    assert not len(match(v, np.array([True, True, True, True, False]))[0])


def test_pairing_is_blind_to_future_returns_and_missing_models():
    f = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-01-03"] * 4 + ["2025-01-06"]),
            "symbol": list("ABCDE"),
            "B": [True, False, False, False, False],
            "long_auc": [0.6, 0.4, 0.7, np.nan, 0.8],
        }
    )
    for key in ["q_oracle_rank", "q_momentum", "q_vol"]:
        f[key] = [0.5, 0.51, 0.6, np.nan, 0.5]
        f[key.removeprefix("q_")] = f[key] * 10
    for h in H:
        f[f"r{h}"] = [0.01, 0.03, -0.01, 0.01, 0.02]
    f.loc[1, "r11"] = np.nan
    ids = pair_ids(f)
    np.testing.assert_array_equal(ids, [[0, 1]])
    np.testing.assert_array_equal(pair_ids(f, True), [[0, 2]])
    result = paired(f, ids)
    assert np.isnan(result.g11a.iloc[0]) and result.g3a.iloc[0] == 1
    assert np.isnan(result.g11b.iloc[0]) and result.g3b.iloc[0] == 1


def test_marks_freeze_after_stop_and_respect_split_and_gap():
    cal = pd.bdate_range("2025-01-02", periods=12)
    p = SimpleNamespace(
        dates=cal,
        cols={"A": 0, "B": 1, "C": 2},
        open=np.full((12, 3), 100.0),
        low=np.full((12, 3), 99.0),
        close=np.full((12, 3), 100.0),
        split=np.ones((12, 3)),
    )
    p.low[1, 0] = 94.0
    p.open[2, 0] = np.nan
    p.open[2, 1] = p.low[2, 1] = 90.0
    p.split[2, 2] = 2.0
    for arr in (p.open, p.low, p.close):
        arr[2:, 2] /= 2.0
    f = pd.DataFrame({"date": [cal[0]] * 3, "symbol": list("ABC")})
    m = marks(f, p)
    for h in (3, 5, 11):
        np.testing.assert_allclose(m[h], np.array([0.95, 0.90, 1.0]) * 0.9992 / 1.0008 - 1)
    p.open[11, 2] = np.nan
    n = marks(f, p)
    assert np.isnan(n[11][2])
    np.testing.assert_array_equal(n[5], m[5])


def test_early_alarm_cannot_see_unobserved_pairs():
    cal = pd.bdate_range("2024-01-02", periods=150)
    pairs = pd.DataFrame({"g3a": 1.0, "g3b": 1.0}, index=cal.repeat(2))
    base = alerts(pairs, cal, 3)
    pairs.loc[cal[126] :, "g3a"] = 0.0
    replay = alerts(pairs, cal, 3)
    pd.testing.assert_frame_equal(base.iloc[:129], replay.iloc[:129])
    assert not replay.alerte.iloc[129] and replay.alerte.iloc[130]
    assert replay.recent.iloc[130] == -0.1
    absent = alerts(pairs.drop(cal[127]), cal, 3)
    assert absent.n20.iloc[130] == 38 and not absent.alerte.iloc[130]


def test_common_drop_is_not_a_relative_alert():
    cal = pd.bdate_range("2024-01-02", periods=150)
    pairs = pd.DataFrame({"g3a": 1.0, "g3b": 1.0}, index=cal.repeat(2))
    pairs.loc[cal[126] :, :] = 0.0
    assert not alerts(pairs, cal, 3).alerte.iloc[-1]
    assert alerts(pairs, cal, 3, True).alerte.iloc[-1]
