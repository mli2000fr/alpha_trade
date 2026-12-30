import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import Ridge

from scripts.research import us_e13_trajectoires as experiment
from scripts.research.us_e13_portfolio import scale_guides, schedules
from scripts.research.us_e13_trajectoires import (
    ARMS,
    TARGETS,
    WIDTH,
    WINDOWS,
    columns,
    constrain,
    design,
    outcomes,
    solve,
)


@pytest.mark.parametrize("h", WINDOWS)
def test_same_today_and_summaries_different_order(h):
    a = np.random.default_rng(42).normal(size=(80, WIDTH))
    b = a.copy()
    b[[78, 79 - h + 1]] = b[[79 - h + 1, 78]]
    x, y = [design(z, np.array([79]))[0] for z in (a, b)]
    np.testing.assert_array_equal(x[columns(1, False)], y[columns(1, False)])
    np.testing.assert_allclose(x[columns(h, False)], y[columns(h, False)], atol=1e-14)
    assert not np.allclose(x[columns(h, True)], y[columns(h, True)])
    np.testing.assert_array_equal(x[columns(h, True)][: h * WIDTH].reshape(h, WIDTH), a[-h:][::-1])


def test_exclude_future_and_history_outside_window():
    rng = np.random.default_rng(5)
    x = rng.normal(size=(90, WIDTH))
    y = x.copy()
    y[80:] = 100
    y[:20] = -100
    np.testing.assert_array_equal(design(x, np.array([79])), design(y, np.array([79])))
    y[59] = 900
    ids = columns(20, True)
    np.testing.assert_array_equal(design(x, np.array([79]))[:, ids], design(y, np.array([79]))[:, ids])


def test_stop_first_hit_gap_and_large_gain():
    op = np.full(60, 100.0)
    low = op.copy()
    low[1] = 95
    low[2] = op[2] = 80
    low[14] = op[14] = 92
    low[27] = 94
    op[47] = 118
    y = outcomes(op, low, np.arange(0, 48, 12))
    np.testing.assert_array_equal(y[:, :5], [[1, 1, 1, 0, 0], [0, 1, 1, 1, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 1]])
    np.testing.assert_allclose(y[:, -1], np.array([0.95, 0.92, 0.95, 1.18]) * 0.9992 / 1.0008 - 1)


def test_multi_output_matches_direct_ridge():
    rng = np.random.default_rng(8)
    x = rng.normal(size=(150, WIDTH))
    y = rng.normal(size=(150, len(TARGETS)))
    a = np.column_stack([np.ones(len(x)), x, y])
    beta = solve(a.T @ a, columns(1, False))
    z = (x - x.mean(axis=0)) / x.std(axis=0)
    expected = Ridge(alpha=0.01 * len(x)).fit(z, y).predict(z)
    np.testing.assert_allclose(x @ beta[1:] + beta[0], expected, atol=1e-12)
    np.testing.assert_allclose(constrain(np.array([[0.4, 0.2, 0.6, -1, 2, -0.12]])), [[0.4, 0.4, 0.6, 0, 1, -0.12]])


def test_annual_cutoffs_ignore_pending_labels_and_future_features(monkeypatch, tmp_path):
    monkeypatch.setattr(experiment, "OUT", tmp_path)
    monkeypatch.setattr(experiment, "DOC", tmp_path)
    monkeypatch.setattr(experiment, "YEARS", [2022])
    rng = np.random.default_rng(4)
    d = pd.bdate_range("2021-08-02", periods=140)
    obs = pd.DataFrame({"date": d, "symbol": "A", "available": d.shift(11), "net": 0.1, "valid": True})
    x = design(rng.normal(size=(200, WIDTH)), np.arange(60, 200))
    train = obs.available.dt.year < 2022
    data = np.column_stack([np.ones(len(x)), x, rng.normal(size=(len(x), 6))])[train]
    moments = {2022: data.T @ data}
    known = {2022: obs.available[train].max()}
    first = experiment.fit(moments, known, obs, x)
    x[(~train) & (obs.date.dt.year == 2021)] = 999.0
    obs.loc[~train, "net"] = np.nan
    other = experiment.fit(moments, known, obs, x)
    pd.testing.assert_frame_equal(first.drop(columns="net"), other.drop(columns="net"))
    with pytest.raises(ValueError):
        experiment.fit(moments, {2022: pd.Timestamp("2022-01-03")}, obs, x)


def test_per_title_weights_and_controls():
    guides = [{}, {"B": 0.2, "A": 0.1}, {"A": 0.1}]
    scaled, count = scale_guides(guides, [1, 0.5, 0.7])
    assert count == 2 and scaled[1] == {"B": 0.2, "A": 0.05}
    assert guides[1]["A"] == 0.1 and scaled[2]["A"] == pytest.approx(0.07)
    with pytest.raises(ValueError):
        scale_guides(guides, [1])
    f = np.tile([1, 0.7, 0.5], 60)
    arms = list(schedules(pd.DataFrame(dict.fromkeys(ARMS, f))))
    assert len({offset for _, _, offset in arms if offset}) == 100
    for _, factors, offset in arms:
        if offset:
            np.testing.assert_array_equal(factors, np.roll(f, offset))
