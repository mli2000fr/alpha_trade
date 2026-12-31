import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e119_rapport import blocks, summarize
from scripts.research.us_e119_trajectoires import A, context, isolated, paired


def test_disjoint_windows_ignore_future_and_unavailable_stocks():
    data = pd.DataFrame(
        {
            "SPY": [0.01] * 20 + [0.02, -0.02, 0, 0, 0, 1],
            "X": [0.02] * 20 + [-0.01] * 6,
            "Y": [np.nan] * 20 + [0.01] * 6,
        }
    )
    t = context(data)
    assert np.isnan(t.loc[23, "tendance"])
    assert t.loc[24, "tendance"] == pytest.approx(0.01)
    assert t.loc[24, "participation"] == pytest.approx(0.5)
    assert t.loc[24, "dispersion"] == pytest.approx(0.01)
    assert t.loc[24, "volatilite"] == pytest.approx(np.sqrt(0.0008 / 5))
    pd.testing.assert_frame_equal(t.iloc[:25], context(data.iloc[:25]))


def test_single_changed_day_and_paired_orientation():
    cal = pd.date_range("2025-01-02", periods=4)
    d = pd.DataFrame({"date": cal[:2], "factor": [0.5, 1.0]}, index=cal[1:3])
    masks = isolated(d)
    assert masks[A].tolist() == [True, False]
    assert (masks.iloc[:, 1:].ne(masks[A], axis=0).to_numpy() == np.eye(2, dtype=bool)).all()
    nav = pd.DataFrame(
        {A: [100, 95, 105, 110], masks.columns[1]: [100, 90, 103, 140], masks.columns[2]: [100, 95, 100, 103]},
        index=cal,
    )
    y = paired(nav, d, horizon=2)
    assert y.effet.iloc[0] == pytest.approx(0.02)
    assert y.protection.iloc[0] == pytest.approx(0.05)
    assert y.effet.iloc[1] == pytest.approx(-7 / 95)
    assert summarize(y)["positifs"] == 1
    nav.iloc[1, 2] = 94
    with pytest.raises(AssertionError):
        paired(nav, d, horizon=2)


def test_no_execution_kept_and_initial_peak_included():
    cal = pd.date_range("2026-02-02", periods=3)
    d = pd.DataFrame({"date": cal[:1], "factor": [1.0]}, index=cal[1:2])
    series = [100, 93, 105]
    nav = pd.DataFrame({A: series, str(cal[1].date()): series}, index=cal)
    r = paired(nav, d, horizon=2).iloc[0]
    assert r.identique and r.effet == 0 and r.protection == 0
    assert r.repli_demi == pytest.approx(-0.07)


def test_bootstrap_wraps_complete_session_calendar():
    w = blocks(31, n=100, width=20)
    assert (w.sum(axis=1) == 31).all()
    np.testing.assert_array_equal(w, blocks(31, n=100, width=20))
    assert np.all(blocks(31, n=100, width=31) == 1)


def test_symmetric_exclusions_only_change_selected_decisions():
    from scripts.research.us_e119_attribution import scenarios

    dates = pd.date_range("2026-03-01", periods=9)
    d = pd.DataFrame({"factor": [1.0] + [0.5] * 8}, index=dates)
    x = pd.Series([1.0, -2.0, 3.0, -4.0, 5.0, -6.0, 7.0, -8.0], index=dates[1:])
    masks = scenarios(d, x)
    assert masks.index[masks.sans_couts != masks[A]].equals(dates[[4, 6, 8]])
    assert masks.index[masks.sans_aides != masks[A]].equals(dates[[3, 5, 7]])
    assert masks.sans_six.sum() == 2


def test_attribution_uses_entry_date_not_sale_date():
    from scripts.research.us_e119_attribution import cohort

    t = pd.DataFrame(
        {
            "reason": ["OPEN", "STOP", "STOP"],
            "symbol": ["X", "X", "Y"],
            "day": ["d", "d", "d"],
            "entry": [None, "d", "prior"],
            "pnl": [np.nan, -7.0, -9.0],
        }
    )
    assert cohort(t, "d").to_dict() == {"X": -7.0}
    with pytest.raises(AssertionError):
        cohort(t.iloc[:1], "d")
