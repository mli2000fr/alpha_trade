from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e24_horizons as h
from scripts.research import us_e24_portfolio as replay


def sample(n=1):
    past = np.tile(100 + np.sin(np.arange(35)), (n, 1))
    past[:, -1] = 95
    return past, np.full((n, 16), 100.0), np.full((n, 7), 99.0)


def test_exact_open_horizons_fees_and_weights():
    past, op, lo = sample()
    op[0, [3, 7, 15]] = [100.1, 106, 98]
    y = h.labels(past, op, lo).iloc[0]
    assert (y.up3, y.up7, y.up15) == (0, 1, 0)
    expected = 0
    for lag, weight in [(3, 0.3), (7, 0.5), (15, 0.2)]:
        sigma = pd.Series(past[0]).pct_change(lag).tail(20).std()
        expected += weight * np.clip((op[0, lag] / 100 * 0.9992 / 1.0008 - 1) / sigma, -5, 5)
    assert y.adjusted == pytest.approx(expected)


def test_rebound_requires_correction_and_no_early_stop():
    past, op, lo = sample(4)
    past[0, -1] = 101
    op[:, 7] = 106
    lo[2, -1] = 95
    op[3, 7] = 105
    y = h.labels(past, op, lo)
    assert np.isnan(y.rebound.iloc[0])
    assert y.rebound.iloc[1:].tolist() == [1, 0, 0]
    assert y.up7.eq(1).all()


def test_incomplete_or_constant_series():
    past, op, lo = sample(2)
    past[0] = 100.0
    op[1, -1] = np.nan
    y = h.labels(past, op, lo)
    assert not y.history[0] and np.isnan(y.adjusted[0])
    assert y.history[1] and np.isnan(y.up15[1]) and np.isnan(y.adjusted[1])
    with pytest.raises(ValueError, match="Horizon"):
        h.labels(past, op[:, :15], lo)


def test_training_cutoff_and_unmatured_prediction():
    v = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-12-01"] * 3 + ["2025-01-03"]),
            "known": pd.to_datetime(["2024-12-31", "2025-01-01", "2024-12-31", None]),
            "net": [0.1, 0.2, -0.01, np.nan],
            "valid": [True, True, False, True],
        }
    )
    train, test = h.split(v, 2025)
    assert train.tolist() == [True, False, False, False]
    assert test.tolist() == [False, False, False, True]


def test_tied_rank_sums_do_not_depend_on_float_or_column_order():
    frame = pd.DataFrame([[1, 1, 1, 2, 3], [2, 2, 2, 1, 1], [3, 3, 3, 3, 2], [np.nan] * 5, [0] * 5])
    dates = pd.Series([1, 1, 1, 1, 2])
    s = h.relative_score(frame, dates)
    assert s[0] == s[1] == 8 / 15
    assert np.isnan(s[3]) and s[4] == 1
    pd.testing.assert_series_equal(s, h.relative_score(frame.iloc[:, ::-1], dates))
    frame.iloc[0, 0] = np.nan
    with pytest.raises(ValueError, match="populations"):
        h.relative_score(frame, dates)


def test_model_excludes_long_and_label_data():
    assert all(not x.startswith("long_") for cols in h.FEATURES.values() for x in cols)
    assert not set(h.FEATURES["path"]) & set(h.TARGETS + ["symbol", "net", "known", "selected"])
    assert len(h.FEATURES["now"]) == 9 and len(h.FEATURES["path"]) == 181


def test_missing_score_preserves_slot_and_no_future_result_used():
    d = SimpleNamespace(signal="2025-01-03", names=list("ABCD"))
    v = pd.DataFrame(
        {
            "date": pd.Timestamp(d.signal),
            "symbol": d.names,
            "net": [0, 0.1, 0.2, 0.3],
            **{arm: [0, np.nan, 0.3, 0.1] for arm in h.ARMS[1:]},
        }
    )
    ranks = replay.scores(v, [d])
    assert ranks == replay.scores(v.assign(net=np.nan), [d])
    assert replay.order(d.names, ranks["e24"][0]) == list("CBAD")
    with pytest.raises(ValueError, match="slate"):
        replay.scores(v.iloc[:2], [d])
