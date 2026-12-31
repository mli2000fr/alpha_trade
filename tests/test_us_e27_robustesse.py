import numpy as np
import pandas as pd

from scripts.research.us_e26_models import sizes as original
from scripts.research.us_e27_robustesse import CENTRE, GRID, mask, regime, sectors, shuffle, sizes


def test_grid_centre_and_missing():
    x = pd.Series([0.01, 0.125, 0.126, 0.25, 0.251, np.nan])
    np.testing.assert_array_equal(sizes(x, *CENTRE), original(x))
    assert len(set(GRID)) == 81 and CENTRE in GRID
    for params in GRID:
        w = sizes(x, *params)
        assert np.all(np.diff(w) >= 0) and min(w) > 0 and w[-1] == 1.0


def test_no_future_regime_and_full_history():
    c = pd.Series(np.arange(1.0, 231))
    before = regime(c)
    assert before.iloc[:199].isna().all()
    assert before.iloc[199] == "above_low"
    c.iloc[210:] = 1.0
    after = regime(c)
    pd.testing.assert_series_equal(before.iloc[:210], after.iloc[:210])
    assert after.iloc[210] == "below_high"
    c.iloc[10] = np.nan
    assert pd.isna(regime(c).iloc[200])


def test_sector_snapshot_identity():
    data = pd.DataFrame(
        {
            "symbol": ["A", "A", "B", "B"],
            "t": [3, 1, 1, 2],
            "d": [3, 1, 1, 2],
            "run_id": ["z", "a", "a", "d"],
            "sector": ["Technology", "Industrials", "Consumer Cyclical", "Consumer Discretionary"],
        }
    )
    table = sectors(data)
    assert table.loc["A"].tolist() == ["Industrials", "Technology"]
    assert table.loc["B"].nunique() == 1


def test_masks_restore_b29():
    f = np.array([0.25, 0.75, 1.0, 0.25])
    inside = np.array([True, False, True, False])
    off = mask(f, inside, False)
    only = mask(f, inside, True)
    np.testing.assert_array_equal(off, [1.0, 0.75, 1.0, 0.25])
    np.testing.assert_array_equal(only, [0.25, 1.0, 1.0, 1.0])
    np.testing.assert_array_equal(off * only, f)


def test_permutations_preserve_sector_and_quarter():
    pool = pd.DataFrame(
        {
            "sector": ["A", "A", "B", "B", "A", "A"],
            "date": pd.to_datetime(
                ["2025-01-03", "2025-02-02", "2025-03-10", "2025-01-02", "2025-04-04", "2025-01-11"]
            ),
            "ready": [True] * 5 + [False],
        }
    )
    g = pool[pool.ready]
    groups = list(g.groupby(["sector", g.date.dt.to_period("Q")]).groups.values())
    f = np.array([1.0, 0.75, 0.25, 0.75, 0.25, 1.0])
    out = shuffle(f, groups, np.random.default_rng(42))
    for group in groups:
        np.testing.assert_array_equal(sorted(out[group]), sorted(f[group]))
    assert out[-1] == 1 and out[4] == 0.25
