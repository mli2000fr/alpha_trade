import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e9_hierarchy as e9
from scripts.research.us_e9_panel import FEATURES, combine
from scripts.research.us_e9_report import choose


def test_schur_result_equals_joint_regression():
    rng = np.random.default_rng(42)
    n, p = 90, len(FEATURES)
    raw = rng.normal(size=(n, p))
    y = rng.integers(0, 2, n)
    groups = np.repeat(np.arange(3), 30)
    matrix = np.column_stack([np.ones(n), raw, y])
    moments = np.stack([m.T @ m for m in np.split(matrix, 3)])
    result = e9.solve(moments)
    z = np.column_stack([np.ones(n), (raw - raw.mean(axis=0)) / raw.std(axis=0)])
    effects = np.column_stack([z[:, e9.IDX] * (groups == i)[:, None] for i in range(3)])
    design = np.column_stack([z, effects])
    penalty = np.r_[0, np.full(p, 0.01 * n), np.full(9, 252)]
    expected = np.linalg.lstsq(
        np.vstack([design, np.diag(np.sqrt(penalty))]), np.r_[y, np.zeros(len(penalty))], rcond=None
    )[0]
    np.testing.assert_allclose(np.r_[result["shared"], result["local"].ravel()], expected, atol=1e-10)
    np.testing.assert_allclose(result["base"], y.mean())


def test_new_stock_does_not_inherit_last_stock_coefficients():
    m = len(FEATURES)
    frame = pd.DataFrame(np.ones((2, m)), columns=FEATURES)
    frame["identity"] = ["A", "NEW"]
    fit = {
        "center": np.zeros(m),
        "scale": np.ones(m),
        "base": 0.4,
        "common": np.r_[0.4, np.zeros(m)],
        "shared": np.r_[0.3, np.zeros(m)],
        "single": np.array([np.r_[0.8, np.zeros(m)]]),
        "local": np.ones((1, 3)) * 0.1,
    }
    out = e9.predict(fit, pd.Index(["A"]), frame)
    np.testing.assert_allclose(out.hierarchy, [0.6, 0.3])
    np.testing.assert_allclose(out.individual, [0.8, 0.4])
    assert 0 <= e9.bucket("NEW") < 5


def test_training_window_and_delayed_maturity():
    x = pd.DataFrame(
        {
            "date": pd.to_datetime(["2014-12-31", "2015-01-02", "2021-12-16", "2021-12-17"]),
            "available": pd.to_datetime(["2015-01-16", "2015-01-20", "2021-12-31", "2022-01-03"]),
            "long": [0.0, 1.0, 0.0, 1.0],
        }
    )
    assert e9.training_mask(x, 2022).tolist() == [False, True, True, False]
    assert e9.training_mask(x, 2023).tolist() == [False, False, True, True]


def test_annual_sources_never_overwrite_earlier_bars():
    x = pd.DataFrame({"date": pd.to_datetime(["2021-01-04", "2022-01-03"]), "symbol": "A", "close": [20, 30]})
    assert combine([x, x.assign(close=[40, 50])]).close.tolist() == [20, 50]
    with pytest.raises(ValueError, match="Duplicate bar"):
        combine([pd.concat([x, x])])


def test_k_and_eligibility_are_known_before_labels():
    x = pd.DataFrame(
        {
            "date": [1, 1, 1, 2],
            "symbol": list("ABCD"),
            "oracle_rank": [1, 3, 2, 1],
            "long_probability": [0.8, 0.7, 0.4, 0.4],
            "long_auc": [0.49, 0.5, 0.5, 0.7],
            "selected": [False, True, False, False],
            "net": [0.9, 0.1, np.nan, 0.2],
        }
    )
    for arm in e9.ARMS:
        x[arm] = [0.99, 0.2, 0.2, 0.7]
    p, k = choose(x)
    assert k.tolist() == [1, 0]
    assert p[p.pick_hierarchy].symbol.tolist() == ["C"]
    assert p[p.pick_b29].symbol.tolist() == ["B"]
