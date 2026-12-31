import numpy as np
import pandas as pd
import pytest
from threadpoolctl import threadpool_limits

from scripts.research.us_e81_review import compare
from scripts.research.us_e81_train import choose, families, profiles


def test_outcome_boundary_and_smoothing():
    x = pd.DataFrame(
        {
            "symbol": ["ABC"] * 4,
            "date": pd.date_range("2025-11-05", periods=4),
            "available": pd.date_range("2025-12-28", periods=4),
            "long": [1, 0, 1, 0],
            "return_5d": [-0.06, 0.06, 0.02, 0.04],
            "benchmark_return_5": [-0.04, 0.02, 0.02, -0.01],
            "momentum_60": [0.01, 0.02, 0.03, 0.04],
            "rolling_volatility_20": 0.1,
        }
    )
    r = profiles(x).iloc[0]
    assert r.after_drop == pytest.approx(11 / 21)
    assert r.after_rise == pytest.approx(10 / 21)
    assert r.defence == pytest.approx(-0.02)
    x.loc[3, "available"] = pd.Timestamp("2026-01-01")
    with pytest.raises(ValueError, match="cutoff"):
        profiles(x)


def test_reproducibility_and_shuffled_group_sizes():
    x = pd.DataFrame(np.random.default_rng(42).normal(size=(120, 3)), columns=["vol20", "beta5", "jumps"])
    with threadpool_limits(limits=1):
        a = families(x)
        pd.testing.assert_frame_equal(a, families(x))
    assert a.family.nunique() == 6
    assert a.family.value_counts().to_dict() == a.shuffled.value_counts().to_dict()
    assert not a.family.equals(a.shuffled)


def test_rank_ties_and_quota():
    x = pd.DataFrame(
        {
            "trade_date": 1,
            "symbol": ["M", "N", "O"],
            "oracle_rank": [1, 2, 3],
            "C": [0.1, 0.4, 0.4],
            "D": [0.5, 0.4, 0.3],
            "E": [0.1, 0.3, 0.4],
        }
    )
    ref = pd.DataFrame({"trade_date": 1, "symbol": ["M", "N", "O"], "arm": ["A", "B", "F"], "priority": 1})
    assert choose(x, ref).symbol.tolist() == list("MNNMOO")


def test_must_also_beat_the_common_model():
    rows = []
    for arm, end in zip("ABCDF", [100, 120, 110, 130, 99], strict=True):
        for bp in (8, 18):
            for i, period in enumerate(["continuous", "fresh", "fork", "omit"] + ["window"] * 15):
                rows.append([arm, bp, period, i, 100, end, -0.1, end / 100 - 1])
    accounts = pd.DataFrame(rows, columns=["arm", "bp", "period", "offset", "initial", "end", "dd", "ret"])
    _, summary = compare(accounts)
    assert set(summary[summary.eligible].arm) == {"D"}
    assert summary[summary.arm.eq("C")].both_A.all()
    assert not summary[summary.arm.eq("C")].both_B.any()
