import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e59_confiance as e
from scripts.research import us_e59_replay as replay


def test_thresholds_and_unknowns():
    np.testing.assert_array_equal(e.sizing([0, 19.99, 20, 40, 60, 80, 100]), [0, 0, 0.25, 0.5, 0.75, 1, 1])
    for bad in (-1, 101, np.nan):
        with pytest.raises(ValueError):
            e.sizing([bad])


def test_maturity_and_future_independence():
    raw = pd.DataFrame(0.01, index=pd.bdate_range("2025-01-02", periods=50), columns=["spread", "edge", "brier"])
    original = e.collective(raw)
    assert original.iloc[:16].eq(50).all() and original.iloc[16] > 50
    raw.iloc[9:] = -1.0
    changed = e.collective(raw)
    pd.testing.assert_series_equal(original.iloc[:20], changed.iloc[:20])
    assert changed.iloc[20] < original.iloc[20]
    with pytest.raises(ValueError):
        e.collective(raw.iloc[::-1])


def test_new_version_is_neutral_without_history_and_discounts_old_version():
    x = pd.DataFrame(
        {
            "version_n20": [0, 0, 10],
            "ticker_n20": [0, 10, 10],
            "ticker_brier_diff20": [0, -0.01, -0.01],
            "version_brier_diff20": [0, 0, -0.01],
        }
    )
    neutral, old, new = e.individual(x, 20)
    assert neutral == 50 and 50 < old < new
    assert e.individual(x, 20, 0)[1] == 50
    assert e.individual(x, 20, 1)[1] == pytest.approx(new)


def test_environment_excludes_current_year():
    dates = pd.Series(pd.to_datetime(["2023-02-01", "2023-03-01", "2024-01-01", "2024-02-01"]))
    v = pd.Series([0.1, 0.3, 0.2, 0.4])
    selected = pd.DataFrame({"date": dates[2:]})
    assert e.closeness(v, dates, selected).tolist() == [50, 0]
    v.iloc[3] = 0
    assert e.closeness(v, dates, selected).tolist() == [50, 100]


def test_weights_drop_and_no_replacement():
    z = pd.DataFrame({"i": [0, 0], "symbol": ["A", "B"]})
    plans = replay.weights([{"A": 0.2, "B": 0.1, "C": 0.15}, {}], z, [0, 0.25])
    assert plans == [{"B": 0.025}, {}]
    with pytest.raises(ValueError):
        replay.weights([{}], z, [0, np.nan])


def test_quarter_permutation_preserves_sizes():
    z = pd.DataFrame({"date": pd.date_range("2024-01-01", periods=200), "factor": np.arange(200)})
    a = replay.shuffle(z, np.random.default_rng(42))
    for ids in z.groupby(z.date.dt.to_period("Q")).indices.values():
        np.testing.assert_array_equal(np.sort(a[ids]), ids)
