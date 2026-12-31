import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e77_replay import VARIANTS, direction, indicators, step
from scripts.research.us_e77_skill import rolling_skill


@pytest.mark.parametrize("arm", VARIANTS)
def test_incomplete_history(arm):
    obs = indicators({"C5": [100, 104], "B5": [100, 102]}, {"C5": 0.01, "B5": 0.01})
    assert direction(arm, obs) == 0
    assert step(arm, 0.5, 0) == 0.5


def test_rebound_requires_relative_and_absolute_rise():
    data = {"gap5": -0.01, 1: 0.001, "c1": -0.002, "b1": -0.003}
    assert direction("77A", data) == 1 and direction("77B", data) == 0
    data["c1"] = 0.001
    assert direction("77B", data) == 1
    data[1] = 0
    assert direction("77B", data) == 0
    assert step("77B", 0.7, 0) == 0.65
    assert step("77A", 0.7, 0) == 0.7


@pytest.mark.parametrize("sign", [-1, 1])
def test_recovery_is_symmetric_and_uses_lagging_slate(sign):
    key = "skill_c" if sign > 0 else "skill_b"
    obs = {20: -0.003 * sign, 10: -0.002 * sign, 5: -0.001 * sign, "skill_c": 0.1, "skill_b": 0.1}
    assert direction("77C", obs) == direction("77D", obs) == sign
    for score in (-0.01, 0, np.nan):
        obs[key] = score
        assert direction("77D", obs) == 0
    obs[10] = obs[20]
    assert direction("77C", obs) == 0


def test_daily_rate_removes_horizon_length():
    h = {"C5": [100 * 0.99**i for i in range(21)], "B5": [100] * 21}
    obs = indicators(h, {"C5": 0.01, "B5": 0.01})
    assert obs[20] == pytest.approx(-0.01)
    assert direction("77C", obs) == 0


def test_weight_bounds():
    for arm in VARIANTS:
        weight = 0.5
        upper = 0.75 if arm in ("77A", "77B") else 0.70
        for sign in (1, -1):
            for _ in range(20):
                new = step(arm, weight, sign)
                assert abs(weight - new) <= 0.050000001
                weight = new
            assert weight == pytest.approx(upper if sign == 1 else 1 - upper)


def test_skill_cannot_see_early_outcomes_or_incomplete_slate():
    cal = pd.bdate_range("2026-01-02", periods=35)
    x = pd.DataFrame(
        [
            {"arm": arm, "symbol": name, "date": cal[i], "available": cal[i + 11], "long_probability": 0.7, "long": 1.0}
            for arm in ("C5", "B5")
            for name in ("X", "Y")
            for i in range(20)
        ]
    )
    skill, _ = rolling_skill(x, cal)
    assert skill.C5.iloc[:20].isna().all()
    assert skill.C5.iloc[20] == pytest.approx(0.16)
    x.loc[(x.arm == "C5") & (x.date == cal[10]), "long"] = 0
    updated, _ = rolling_skill(x, cal)
    pd.testing.assert_frame_equal(updated.iloc[:21], skill.iloc[:21])
    assert updated.C5.iloc[21] < skill.C5.iloc[21]
    x.loc[0, "long"] = np.nan
    now, _ = rolling_skill(x, cal)
    assert pd.isna(now.C5.iloc[20])
    x.loc[1, "available"] = cal[11]
    with pytest.raises(ValueError, match="Maturity"):
        rolling_skill(x, cal)
