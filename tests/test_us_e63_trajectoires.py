import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e63_selection as e63


def fixture():
    x = pd.MultiIndex.from_product(
        [pd.bdate_range("2026-01-02", periods=30), list("ABCDEFGHIJKL")], names=["date", "symbol"]
    ).to_frame(index=False)
    rank = x.groupby("date").cumcount() + 1
    x["long_rank"] = rank.astype(float)
    x["oracle_rank"] = 13 - rank
    x["long_model_sha256"] = x.symbol
    x["long_auc_available_date"] = "2025-12-01"
    x["long_auc"] = 0.50
    x["long_probability"] = 0.71 - rank / 100
    return x


def test_slope_preserves_session_gaps_and_coverage():
    m = np.nan
    raw = [[1, m, m, 7, 9], [1, m, m, m, 9], [1, 2, 3, 4, m], [1, 1, 1, 1, 1], [4, 3, 2, 1, 0]]
    np.testing.assert_allclose(e63.slope(raw, 5), [2, m, m, 0, -1], equal_nan=True)


def test_normalization_by_day_and_sign():
    x = pd.Series([1, -2, 0, np.nan, 2, -1])
    out = e63.strength(x, pd.Series([1, 1, 1, 1, 1, 2]))
    np.testing.assert_allclose(out, [1 / 3, -2.5 / 3, 0, 0, 2.5 / 3, -1])


def test_agreement_and_multi_window():
    x = pd.DataFrame({f"{name}{h}": np.zeros(3) for h in e63.WINDOWS for name in e63.METRICS})
    x.long5 = [0.8, -0.5, 1]
    x.oracle5 = [0.4, -0.2, -1]
    x.prob20 = [0, 0, 0.6]
    a = e63.adjustments(x)
    np.testing.assert_allclose(a["D"], [0.4, 0, 0])
    np.testing.assert_allclose(a["G"], [0, -0.2, 0])
    np.testing.assert_allclose(a["F"], [0.1, -0.7 / 12, 0.05])


def test_flat_paths_and_tie_break():
    x = e63.trajectories(fixture())
    plans = e63.choose(x)
    assert plans.adjustment.eq(0).all() and not plans.new.any()
    assert plans.groupby(["arm", "trade_date"]).size().eq(10).all()
    assert plans[plans.priority.eq(1)].symbol.eq("L").all()


def test_rank_direction_and_cold_start():
    x = fixture()
    x.loc[x.symbol.eq("A"), "long_rank"] = np.linspace(20, 1, 30)
    x.loc[x.symbol.eq("A"), "long_probability"] = np.linspace(0.52, 0.7, 30)
    t = e63.trajectories(x)
    a = t[t.symbol.eq("A")]
    assert a.iloc[:4].long5.eq(0).all()
    assert a.iloc[4:].long5.eq(1).all()
    assert a.iloc[19:].prob20.eq(1).all()


def test_no_future_and_no_implicit_rank_when_outside_oracle():
    x = fixture()
    x.loc[(x.symbol == "A") & x.date.isin(x.date.unique()[15:18]), ["oracle_rank", "long_rank"]] = [300, np.nan]
    until = x.date.unique()[19]
    past = e63.trajectories(x[x.date <= until])
    x.loc[x.date > until, "long_probability"] = 0.93
    full = e63.trajectories(x.sample(frac=1, random_state=5))
    pd.testing.assert_frame_equal(past, full[full.date <= until])
    last = past[(past.date == until) & past.symbol.eq("A")].iloc[0]
    assert np.isnan(last.slope_long5) and last.long5 == 0 and last.oracle5 > 0
    assert np.isfinite(last.slope_prob5)


@pytest.mark.parametrize("field,value", [("long_auc_available_date", "2026-01-02"), ("long_model_sha256", "other")])
def test_bad_provenance(field, value):
    x = fixture()
    x.loc[0, field] = value
    with pytest.raises(ValueError):
        e63.trajectories(x)


def test_eligibility():
    x = fixture()
    x.loc[x.symbol == "K", "long_probability"] = 0.5
    x.loc[x.symbol == "A", "long_auc"] = 0.49
    x.loc[x.symbol == "L", "long_rank"] = 21
    y = e63.choose(e63.trajectories(x))
    assert y.groupby(["arm", "trade_date"]).size().eq(9).all()
    assert set(y.symbol) == set("BCDEFGHIJ")
