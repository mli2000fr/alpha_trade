"""E89. Decision clock, confirmation and bounded sizing."""

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e89_replay as e


def test_recovery_is_strict_and_resets_on_flat_close():
    x = np.repeat(np.array([20000] * 8 + [19700, 19800, 19900, 20000, 20000, 20100, 20000])[:, None], 5, axis=1)
    # Include the following opening to observe the last completed close.
    f = e.recovery(np.vstack([x, x[-1]]))
    assert f.streak.tolist()[-6:] == [1, 2, 3, 0, 1, 0]
    assert f.B.tolist()[-6:] == [0, 1, 1, 0, 0, 0]
    assert f.C.tolist()[-6:] == [0, 0, 1, 0, 0, 0]
    np.testing.assert_array_equal(f.loc[:9, ["B", "C", "D"]], 0)


def test_same_day_marks_never_affect_an_order():
    nav = np.random.default_rng(42).uniform(19000, 21000, (50, 5))
    changed = nav.copy()
    changed[21:] *= 0.5
    x = e.recovery(nav)
    pd.testing.assert_frame_equal(x.iloc[:22], e.recovery(changed).iloc[:22])
    pd.testing.assert_frame_equal(x.iloc[:22], e.recovery(nav[:22]))


def test_recovery_speed():
    x = np.full((17, 5), 20000.0)
    x[10:] = np.array([18000, 18200, 18400, 21000, 17000, 16000, 16000])[:, None]
    f = e.recovery(x)
    assert f.D.iloc[10] == f.D.iloc[11] == 0
    assert 0 < f.D.iloc[13] < 1
    assert f.weak.iloc[13]
    assert f.D.iloc[14] == 1
    assert f.D.iloc[16] == 0
    with pytest.raises(ValueError):
        e.recovery(x[:, :4])


def test_restoration_only_changes_the_gap():
    low = {"X": 0.15, "Y": 0.12}
    high = {"X": 0.2, "Y": 0.12}
    assert e.restore(low, high, 0) == low
    assert e.restore(low, high, 1) == high
    assert e.restore(low, high, 0.5) == pytest.approx({"X": 0.175, "Y": 0.12})
    assert e.restore({}, {}, 0.5) == {}
    with pytest.raises(ValueError):
        e.restore(high, low, 0.5)
    with pytest.raises(ValueError):
        e.restore(low, dict(reversed(high.items())), 1)
    with pytest.raises(ValueError):
        e.restore(low, high, 1.1)
