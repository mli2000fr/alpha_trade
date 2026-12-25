import numpy as np
import pandas as pd

from scripts.research import us_e19_rotation as r
from scripts.research.us_e19_portfolio import order, permutations


def test_missing_rank_holds_slot_and_ties_retain_priority():
    names = list("ABCDE")
    assert order(names, {}) == names
    assert order(names, {"A": 3, "B": 0, "D": 1, "E": 2}) == list("BACDE")
    assert order(names, {"A": 1.5, "B": 0, "C": 1.5, "D": 3, "E": 4}) == names
    assert names == list("ABCDE")


def test_reference_universe_is_fixed_for_the_comparison():
    x = pd.DataFrame(
        {
            "date": pd.Timestamp("2025-01-02"),
            "rel20": [8, 7, 6, 5, 4, 3, 2, 1],
            "prior20": [7, 5, 8, 6, 4, 3, 2, 1],
            "strength": 1.0,
        }
    )
    assert r.classify(x).tolist() == ["persistent", "new", "faded", *(["other"] * 5)]
    x["rel20"] = -1.0
    assert r.classify(x).tolist()[:3] == ["faded", "other", "faded"]
    x.loc[4, "strength"] = np.nan
    assert (r.classify(x) == "unknown").all()


def test_split_identity_and_missing_session():
    idx = pd.bdate_range("2024-01-02", periods=9)
    spy = pd.Series(100.0, index=idx)
    bars = pd.DataFrame(
        {
            "symbol": "X",
            "instrument_id": 1,
            "data_source": "archive",
            "data_adjustment": "split",
            "date": idx,
            "is_filled": 0,
            "close": [100.0, 50.0, 50.0, 50.0, 50.0, 50.0, 50.0, 50.0, 50.0],
            "open": [100.0, 50.0, 50.0, 50.0, 50.0, 50.0, 50.0, 50.0, 50.0],
        }
    )
    bars.loc[3, "is_filled"] = 1
    bars.loc[5:, "instrument_id"] = 2
    splits = pd.Series([2.0], index=pd.MultiIndex.from_tuples([(idx[1], "X")], names=r.KEY))
    got = r.relative(bars.drop(index=7), spy, splits).X
    assert got.iloc[[1, 2, 6]].eq(0.0).all()
    assert got.iloc[[0, 3, 4, 5, 7, 8]].isna().all()


def test_etf_link_excludes_the_current_twenty_sessions_and_future():
    rng = np.random.default_rng(42)
    idx = pd.bdate_range("2022-01-04", periods=110)
    x = pd.DataFrame({"A": rng.normal(size=len(idx))}, index=idx)
    etfs = pd.DataFrame({"X": x.A, "Y": -x.A}, index=idx)
    score = pd.DataFrame({"X": 0.8, "Y": -0.5}, index=idx)
    i, j = np.array([90]), np.array([0])
    x.iloc[71:] *= -10
    labels, quality, sector = r.proxy(x, etfs, score, i, j)
    assert labels[0] == "X" and np.isclose(quality[0], 1.0) and sector[0] == 0.8
    etfs.iloc[11:22] = np.nan
    labels, quality, sector = r.proxy(x, etfs, score, i, j)
    assert labels[0] is None and np.isnan(sector[0])


def test_prefix_and_prior_horizon():
    x = pd.DataFrame({"X": np.linspace(-0.02, 0.04, 110)})
    scores = r.momentum(x, 0.02)
    assert scores["strength"].first_valid_index() == 59
    assert np.isclose(scores["prior20"].at[59, "X"], x.X.iloc[20:40].sum())
    x.loc[90:, "X"] = 100
    for col, z in r.momentum(x, 0.02).items():
        pd.testing.assert_frame_equal(z.iloc[:90], scores[col].iloc[:90])


def test_shuffles_preserve_slots_ties_and_daily_coverage():
    daily = [{}, {"A": 0.5, "B": 0.5, "C": 2.0}, {"X": 1.0, "Y": 0.0}]
    a = permutations(daily, np.random.default_rng(19))
    assert a == permutations(daily, np.random.default_rng(19))
    for before, after in zip(daily, a, strict=True):
        assert before.keys() == after.keys()
        assert sorted(before.values()) == sorted(after.values())
