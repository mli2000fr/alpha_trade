import numpy as np
import pandas as pd
import pytest
from scipy.special import expit

from scripts.research import us_e7_calibration as e7
from scripts.research import us_e7_report as report


def candidates():
    x = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-02"] * 3 + ["2024-01-03"] * 3),
            "symbol": list("ABC") * 2,
            "oracle_rank": [1, 3, 2] * 2,
            "long_auc": [0.49, 0.5, 0.62] * 2,
            "selected": [False, True, False] + [False] * 3,
            "b29": [0.95, 0.7, 0.42, 0.49, 0.48, 0.44],
            "net": [0.03, 0.02, 0.4, 0.06, 0.02, 0.03],
        }
    )
    for arm in e7.CHALLENGERS:
        x[arm] = [0.99, 0.41, 0.41] * 2
    x["long"] = 1.0
    x["net18"] = x.net - 0.002
    x["category"] = 2.0
    return x


def test_k_ties_auc_and_no_outcome_backfill():
    x = e7.select(candidates())
    assert x.loc[x.pick_no_auc, "symbol"].tolist() == ["A"]
    assert x.loc[x.pick_b29, "symbol"].tolist() == ["B"]
    for arm in e7.CHALLENGERS:
        assert x.loc[x["pick_" + arm], "symbol"].tolist() == ["C"]
    assert report.daily_results(x)[0].comparable.tolist() == [True, False]
    x.loc[x.symbol.eq("C"), "net"] = np.nan
    assert e7.select(x).pick_shared.sum() == 1
    assert not report.daily_results(x)[0].comparable.any()


def test_bad_baseline_is_rejected():
    x = candidates()
    x.loc[1, "b29"] = 0.1
    with pytest.raises(ValueError, match="B29 ordering"):
        e7.select(x)


def test_unmatured_labels_excluded_including_boundary():
    x = candidates()
    x["available"] = pd.to_datetime(["2024-01-17", "2024-01-18", "2024-01-19"] * 2)
    x.loc[3, "long"] = np.nan
    assert list(e7.mature(x, pd.Timestamp("2024-01-18")).index) == [0]


def test_partial_pooling_shrinks_offsets_and_handles_new_symbols():
    train = pd.DataFrame(
        {
            "symbol": list("AB") * 80,
            "date": np.repeat(np.arange(80), 2),
            "raw_logit": np.repeat([-1.0, 1.0] * 40, 2),
            "long": [1.0, 0.0] * 80,
        }
    )
    test = pd.DataFrame({"symbol": list("ABC"), "raw_logit": [0.0, 0.0, 0.0]})
    small, _ = e7.predict(train, test, 1)
    strong, m = e7.predict(train, test, 100)
    assert small[0] > strong[0] > 0.5 > strong[1] > small[1]
    assert m["unseen"] == 1
    assert strong[2] == pytest.approx(expit(m["intercept"]))


def test_holm_and_paired_calendar_bootstrap():
    diff = pd.DataFrame({"gain": np.ones(100), "loss": -np.ones(100), "flat": np.zeros(100)})
    diff.loc[20:23, :] = np.nan
    result = report.bootstrap(diff, 10, reps=400).set_index("arm")
    assert result.loc["gain", "passed"]
    assert result.loc["gain", "holm"] == pytest.approx(3 / 401)
    assert not result.loc[["loss", "flat"], "passed"].any()


def test_stability_uses_consecutive_years_only():
    p = pd.DataFrame(
        {
            "date": pd.to_datetime(np.repeat(["2021-01-01", "2022-01-01", "2024-01-01"], 20)),
            "symbol": "A",
            "long": [0, 1] * 30,
            "raw": [0, 1] * 10 + [1, 0] * 20,
        }
    )
    pairs = report.stability(p)
    assert pairs.year.tolist() == [2022]
    assert not pairs.stable.any()


def test_matched_random_respects_strata():
    dates = pd.date_range("2025-01-01", periods=181)
    x = pd.DataFrame(
        {
            "date": dates.repeat(3),
            "symbol": list("ABC") * 181,
            "long_auc": 0.5,
            "net": [0.1, 0.2, 0.3] * 181,
            "oracle_rank": [1, 61, 121] * 181,
            "vol20": [0.02, 0.03, 0.04] * 181,
            "selected": [True, False, True] * 181,
        }
    )
    r = report.placebo(x, dates, draws=20)
    np.testing.assert_allclose(r.random, 0.2)
    np.testing.assert_allclose(r.b29, r.random)
