import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e17_propagation as e
from scripts.research.us_e17_portfolio import schedules
from scripts.research.us_e17_review import bands, classify


def test_same_endpoint_opposite_motion_and_missing_marks():
    x = pd.DataFrame({col: [0.2, 0.3, 0.45, 0.7, 0.95, 0.9, 0.8, 0.7, np.nan, 0.3, 0.4, 0.5, 0.7] for col in e.SERIES})
    z = e.paths(x)
    assert z.top_loss_3_speed.iloc[3] == pytest.approx(0.5)
    assert z.top_loss_3_speed.iloc[7] == pytest.approx(-0.25)
    assert z.top_loss_3_accel.iloc[3] == pytest.approx(0.15)
    assert z.top_loss_3_persistence.iloc[[3, 7]].tolist() == [1, -1]
    assert z.top_loss_3_turn.iloc[5] == pytest.approx(-0.05)
    assert z.iloc[8:12].isna().all().all()
    assert z.iloc[12].notna().all()


def test_count_titles_not_just_change_in_total_and_delay_until_close():
    dates = pd.bdate_range("2024-12-02", periods=10)
    signal = np.repeat(dates[:1].to_numpy(), 4)
    net = {
        1: np.array([-1.0, 1.0, 1.0, 1.0]),
        3: np.array([-1.0, -1.0, -1.0, 1.0]),
        5: np.array([-1.0, 0.0, 1.0, -1.0]),
    }
    three = e.cohort(signal, net, dates, 3)
    five = e.cohort(signal, net, dates, 5)
    assert three.dropna().index.tolist() == [dates[3]]
    assert five.dropna().index.tolist() == [dates[5]]
    assert three.at[dates[3], "fixed_3_new"] == 0.5
    assert five.at[dates[5], "fixed_5_new"] == 0.25
    assert five.at[dates[5], "fixed_5_recovered"] == 0.5
    assert five.at[dates[5], "fixed_persistent"] == 0.25
    assert five.at[dates[5], "fixed_turn"] == -0.25
    assert five.at[dates[5], "fixed_accel"] == -0.75
    net[5][:] = np.nan
    pd.testing.assert_frame_equal(three, e.cohort(signal, net, dates, 3))


def test_joint_coverage_required():
    dates = pd.bdate_range("2024-12-02", periods=10)
    signal = np.repeat(dates[:1].to_numpy(), 10)
    net = {h: np.ones(10) for h in (1, 3, 5)}
    net[1][0] = np.nan
    net[3][0] = -1
    assert e.cohort(signal, net, dates, 3).at[dates[3], "fixed_3_new"] == 0
    net[5][1] = np.nan
    assert e.cohort(signal, net, dates, 5).isna().all().all()


def test_both_endpoints_included_and_no_missing_vote():
    assert bands(pd.Series([0, 0.649, 0.65, 0.7, 0.75, 0.751, 1])).tolist() == [0, 60, 70, 70, 70, 80, 100]
    out = classify(pd.Series([0.6, 0.8, 0.61, np.nan]), pd.Series([0.7] * 4))
    assert out.iloc[:3].tolist() == ["rising", "falling", "flat"]
    assert pd.isna(out.iloc[-1])


def test_folds_do_not_use_unexpired_labels_or_later_features():
    rng = np.random.default_rng(17)
    dates = pd.bdate_range("2021-01-04", "2022-03-31")
    cols = e.MODELS["e17"]
    assert len(set(cols)) == len(cols) == 115
    x = pd.DataFrame(rng.normal(size=(len(dates), len(cols))), index=dates, columns=cols)
    target = e.prev.prev.labels(pd.Series(rng.normal(size=len(dates)), index=dates), dates)
    a, fits = e.predict(x, target)
    target.loc[target.known.ge("2022-01-01"), "loss"] = 1.0
    x.iloc[-1] = 100.0
    b, changed = e.predict(x, target)
    assert fits == changed
    pd.testing.assert_frame_equal(a.iloc[:-1], b.iloc[:-1])


def test_placebos_preserve_e17_schedule():
    x = pd.DataFrame({a: np.ones(145) for a in e.ARMS})
    x["e17"] = np.resize([0.5, 0.7, 0.85, 1.0], 145)
    shifts = [(values, offset) for _, values, offset in schedules(x) if offset]
    assert len({offset for _, offset in shifts}) == 100
    for values, offset in shifts:
        np.testing.assert_array_equal(values, np.roll(x.e17, offset))
