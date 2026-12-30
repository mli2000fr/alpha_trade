"""E83 controls on causal allocation, common orders and aggregate portfolio risk."""

from types import SimpleNamespace

import numpy as np
import pytest

from scripts.research import us_e83_replay as e


def test_ties_and_warmup():
    np.testing.assert_allclose(e.ranks([1, 1, 1, 1, 1]), 0.5)
    np.testing.assert_allclose(e.ranks([0, 1, 1, 2, 3]), [0, 0.375, 0.375, 0.75, 1])
    history = [[-0.01, -0.005, 0, 0.005, 0.01]] * 20
    np.testing.assert_allclose(e.voices(history[:4])["D"], 0.2)
    np.testing.assert_allclose(e.voices(history[:19])["C"], 0.2)
    np.testing.assert_allclose(e.voices(history)["C"], [0.10, 0.15, 0.20, 0.25, 0.30])
    np.testing.assert_allclose(e.voices(history)["D"], [0.15, 0.175, 0.20, 0.225, 0.25])


def test_trend_rewards_recovery_and_forgets_older_sessions():
    up = np.arange(5) * 0.01
    history = [up] * 55 + [-up] * 5
    got = e.voices(history)
    assert got["C"][4] > got["C"][0]
    assert got["D"][4] < got["D"][0]
    for k, v in got.items():
        np.testing.assert_allclose(e.voices([-up] * 30 + history)[k], v)
        assert np.isclose(v.sum(), 1)
        assert min(v) >= 0.1 - 1e-12 and max(v) <= 0.3 + 1e-12


def test_common_support_and_single_order_size():
    proposals = [{"A": 0.2, "B": 0.1}, {"B": 0.15}, {}, {}, {}]
    pool = e.combine(proposals, [0.2] * 5)
    assert list(pool) == ["B", "A"]
    assert pool == pytest.approx({"B": 0.125, "A": 0.2})
    weighted = e.combine(proposals, [0.3, 0.1, 0.2, 0.2, 0.2])
    assert list(weighted) == ["A", "B"]
    assert weighted["B"] == pytest.approx(0.1125)
    assert e.combine([{}] * 5, [0.2] * 5) == {}
    assert list(e.combine([dict.fromkeys("FEDCBA", 0.1), {}, {}, {}, {}], [0.2] * 5)) == list("ABCDE")
    with pytest.raises(ValueError):
        e.combine(proposals, [0.2] * 4)


def test_sum_before_drawdown_and_financing():
    def book(x):
        return SimpleNamespace(last_equity=np.array(x, float), last_gross=np.zeros(3), last_interest=1.0, nav=x[-1] - 1)

    result = e.aggregate([book([100, 50, 100]), book([100, 150, 100])])
    assert (result["high"], result["low"]) == (200, 198)
    assert result["intraday"] == pytest.approx(-0.01)


def test_weights_ignore_current_session_and_future():
    import pandas as pd

    from scripts.research.us_e83_diagnostic import reconstruct

    returns = np.random.default_rng(42).normal(0, 0.01, (80, 5))
    path = pd.DataFrame(e.CAPITAL * (1 + returns).cumprod(axis=0))
    changed = path.copy()
    changed.iloc[61:, 0] *= 2
    original, modified = reconstruct(path), reconstruct(changed)
    for arm in "CD":
        np.testing.assert_array_equal(original[arm].iloc[:62], modified[arm].iloc[:62])
        np.testing.assert_allclose(original[arm].iloc[61], e.voices(returns[:61])[arm])
        assert not original[arm].iloc[62:].equals(modified[arm].iloc[62:])
