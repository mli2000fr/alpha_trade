import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e67_events import marks, study
from scripts.research.us_e67_reprise import ARMS, Recovery, early, trajectories
from scripts.research.us_e67_review import compare


@pytest.mark.parametrize(
    ("rule", "cuts"),
    [
        ("R", [0, 3, 3, 2, 2, 2, 3, 0, 0, 0]),
        ("A", [0, 3, 3, 0, 0, 0, 3, 0, 0, 0]),
        ("B", [0, 3, 3, 2, 1, 0, 3, 2, 1, 0]),
        ("C", [0, 3, 3, 0, 0, 0, 3, 0, 0, 0]),
    ],
)
def test_recovery(rule, cuts):
    state = Recovery()
    assert [state.advance(v, rule) for v in [0, 3, 3, 2, 2, 2, 3, 0, 0, 0]] == cuts


def test_new_worsening_aborts_ramp():
    state = Recovery()
    assert [state.advance(v, "B") for v in [3, 2, 3, 3, 3]] == [3, 2, 3, 3, 3]
    with pytest.raises(ValueError):
        state.advance(4, "A")


def test_early_return_is_local():
    state = Recovery()
    cut = state.advance(2, "C")
    assert early("C", cut, (1, 0.01))
    assert not early("C", cut, (1, 0))
    assert not early("A", cut, (1, 0.01))
    assert not early("C", 1, (np.nan, 0.01))
    assert not early("C", 0, (1, 0.01))
    assert state.advance(2, "C") == 2


def test_paired_trajectory_dates_version_and_no_future():
    dates = pd.bdate_range("2026-01-02", periods=6)
    pool = pd.DataFrame(
        {
            "date": dates,
            "symbol": "A",
            "oracle_rank": [15, 191, 9, 6, 3, 1],
            "long_probability": [0.51, 0.52, 0.53, 0.54, 0.55, 0.01],
            "version": ["v", "v", "x", "v", "v", "v"],
        }
    )
    x = trajectories(pool, dates)
    assert x[4]["A"] == pytest.approx((3, 0.01))
    assert not early("C", 2, x[3]["A"])
    assert not early("C", 2, x[5]["A"])
    pool.loc[5, "oracle_rank"] = 103
    assert trajectories(pool, dates)[4] == x[4]
    pool.loc[0, "version"] = "old"
    assert np.isnan(trajectories(pool, dates)[4]["A"]).all()
    with pytest.raises(ValueError):
        trajectories(pool, dates[::-1])


def test_only_first_easing_per_alert():
    assert list(marks([1, 2, 1, 2, 1, 0, 0, 3, 3, 0])) == [(0, "onset"), (2, "ease"), (7, "onset"), (9, "ease")]


def test_event_includes_first_execution_and_no_truncated_window():
    rows = []
    for arm in ARMS:
        for i in range(6):
            rows.append(
                {
                    "period": "continuous",
                    "selection": "B5",
                    "bp": 8,
                    "arm": arm,
                    "date": i + 1,
                    "signal": i,
                    "nav": 100000 + (i + 1) * 1000,
                    "level": int(i in (0, 3)),
                }
            )
    x = study(pd.DataFrame(rows))
    assert len(x) == 16 and x.horizon.eq(5).all()
    np.testing.assert_allclose(x[x.kind == "onset"].ret, 0.05)
    np.testing.assert_allclose(x[x.kind == "ease"].ret, 106 / 101 - 1)
    assert x.vs_reference.eq(0).all()


def test_comparison_requires_both_costs_and_strict_window_majority():
    rows = []
    for arm in ARMS:
        for bp in (8, 18):
            rows.append(
                {
                    "selection": "B29",
                    "arm": arm,
                    "period": "continuous",
                    "bp": bp,
                    "stress": -0.2 if arm == "N" else -0.1,
                }
            )
            periods = {"continuous": 1, "fresh": 1, "reference": 1}
            if bp == 8:
                periods.update(offset=24, winter_spring=75, summer=45)
            for period, count in periods.items():
                for i in range(count):
                    end = 120000 if arm in ("N", "ER", "DR") else 121000
                    if period == "fresh" and arm == "EA" and bp == 18:
                        end = 119999
                    if period == "summer" and arm == "EB" and i >= 22:
                        end = 120000
                    rows.append(
                        {
                            "selection": "B5",
                            "arm": arm,
                            "period": period,
                            "offset": i,
                            "start": i,
                            "last": 200,
                            "bp": bp,
                            "dd": -0.2 if arm == "N" else -0.16,
                            "end": end,
                            "constant": 115000,
                        }
                    )
    result = compare(pd.DataFrame(rows))
    assert result[result.arm == "EA"].passed.tolist() == [True, False]
    assert not result[result.arm.isin(["EA", "EB"])].eligible.any()
    assert result[result.arm == "EB"].summer_equal.eq(23).all()
    assert result[result.arm == "EC"].eligible.all()
