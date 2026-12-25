import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e14_formes import ARMS, MODELS, TARGETS, score_path, split
from scripts.research.us_e14_panel import FORMS, shapes
from scripts.research.us_e14_portfolio import schedules


def test_identical_current_and_moments_can_hide_opposite_paths():
    a = np.zeros((2, 60, 7))
    a[0, :5, 1] = [0, 0.03, 0.02, -0.02, -0.03]
    a[1, :5, 1] = [0, -0.03, -0.02, 0.02, 0.03]
    np.testing.assert_array_equal(a[0, 0], a[1, 0])
    np.testing.assert_allclose(a[0].mean(axis=0), a[1].mean(axis=0), atol=1e-14)
    np.testing.assert_allclose(a[0].std(axis=0), a[1].std(axis=0))
    f = pd.DataFrame(shapes(a), columns=FORMS)
    assert f.accel_5.iloc[0] > 0 > f.accel_5.iloc[1]
    assert f.bounce_5.iloc[0] > f.bounce_5.iloc[1]
    np.testing.assert_allclose(f.filter(like="_5").to_numpy(), shapes(a)[:, :12])


def test_volume_volatility_and_resistance():
    a = np.zeros((2, 60, 7))
    a[0, :2, 3] = 0.4
    a[1, :2, 3] = -0.2
    a[1, :2, 1] = -0.05
    a[:, :5, 4] = -0.01
    f = pd.DataFrame(shapes(a), columns=FORMS)
    assert f.accumulation_5.iloc[0] == pytest.approx(0.4)
    assert f.dry_drop_5.iloc[1] == pytest.approx(0.01)
    assert f.resistance_5.iloc[0] > 0 > f.resistance_5.iloc[1]
    a[:, 5:] = 10
    np.testing.assert_allclose(shapes(a)[:, :12], f.to_numpy()[:, :12])


def test_score_path_no_reused_model_or_unseen_day():
    x = np.arange(12, dtype=float)[:, None]
    ids = np.ones_like(x)
    ids[:5] = 0
    x[6] = np.nan
    i, j = np.array([5, 7, 8]), np.array([0, 0, 0])
    a = score_path(x, ids, i, j, "long")
    np.testing.assert_array_equal(a["long_n20"], [1, 2, 3])
    np.testing.assert_allclose(a["long_delta20"], [np.nan, np.nan, 3])
    assert a["long_slope5"][-1] == pytest.approx(1)
    x[9:] = -100
    x[:5] = 300
    for k, v in score_path(x, ids, i, j, "long").items():
        np.testing.assert_allclose(v, a[k])


def test_pending_outcome_excluded_and_incomplete_selection_retained():
    rows = pd.DataFrame(
        {
            "date": pd.to_datetime(["2021-12-01", "2021-12-23", "2022-01-03"]),
            "available": pd.to_datetime(["2021-12-16", "2022-01-10", None]),
            "net": [0.02, -0.05, np.nan],
            "valid": [True, True, False],
            "selected": True,
        }
    )
    train, test = split(rows, 2022)
    assert train.index.tolist() == [0] and test.index.tolist() == [2]


def test_nested_features_do_not_include_later_labels():
    assert set(MODELS["today"]) < set(MODELS["summary"]) < set(MODELS["shapes"]) < set(MODELS["e14"])
    for cols in MODELS.values():
        assert not set(cols).intersection([*TARGETS, "selected", "available", "valid"])
        assert len(cols) == len(set(cols))


def test_calendar_controls_only_roll_primary_factors():
    f = np.tile([1, 0.7, 0.5], 60)
    data = pd.DataFrame(dict.fromkeys(ARMS, np.ones(len(f))))
    data["e14"] = f
    arms = list(schedules(data))
    assert len(arms) == 108
    for name, v, offset in arms:
        if offset:
            np.testing.assert_array_equal(v, np.roll(f, offset))
        elif name == "uniform":
            np.testing.assert_allclose(v, f.mean())
