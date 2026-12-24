import numpy as np
import pandas as pd

from scripts.research.us_e10_portfolio import episodes, schedules
from scripts.research.us_e10_suivi import METRICS, complete_mean, monitor, vote


def example():
    v = pd.DataFrame(0.0, index=pd.bdate_range("2022-01-03", periods=60), columns=METRICS)
    v[["basket", "vs_oracle", "vs_prior", "spread"]] = -0.01
    v[["error_basket", "error_pool", "early_gap"]] = 0.06
    return v


def test_early_result_cannot_change_decision_before_open_eleven():
    v = example()
    v.early_gap = 0.0
    before = monitor(v)
    v.iloc[25, v.columns.get_loc("early_gap")] = 1.1
    after = monitor(v)
    pd.testing.assert_frame_equal(before.iloc[:36], after.iloc[:36])
    assert before.iloc[36].factor == 0.70 and after.iloc[36].factor == 0.50
    assert after.iloc[36].most_recent_signal == v.index[25]
    assert after.iloc[56].factor == 0.70


def test_minimum_and_missing_data_do_not_silently_extend_window():
    v = example()
    v.iloc[12:21, v.columns.get_loc("spread")] = np.nan
    watch = monitor(v)
    assert not watch.iloc[:22].alert.any()
    assert watch.iloc[22].ready and watch.iloc[22].factor == 0.5
    assert not watch.iloc[31].ready and watch.iloc[31].factor == 1.0


def test_double_conditions_and_progressive_exposure():
    v = example().iloc[:4].copy()
    v.iloc[1:, v.columns.get_loc("vs_prior")] = 0.0
    v.iloc[2:, v.columns.get_loc("error_pool")] = 0.0
    v.iloc[3:, v.columns.get_loc("early_gap")] = 0.0499
    v.iloc[0, v.columns.get_loc("early_gap")] = 0.05
    watch = vote(v)
    assert watch.count_signs.tolist() == [5, 4, 3, 2]
    assert watch.factor.tolist() == [0.5, 0.7, 0.85, 1.0]


def test_incomplete_or_empty_selection_cannot_be_a_return():
    x = pd.DataFrame({"date": [1, 1, 2], "net": [np.nan, 0.5, 0.2]})
    result = complete_mean(x, "net", pd.Series([2, 1, 0], index=[1, 2, 3]))
    assert np.isnan(result[1]) and result[2] == 0.2 and np.isnan(result[3])


def test_shifted_controls_preserve_every_factor():
    f = np.tile([1.0, 0.85, 0.7, 0.5], 50)
    v = pd.DataFrame({"factor": f, "legacy": f})
    ref, adaptive, uniform, _, *controls = schedules(v)
    assert np.all(ref[1] == 1) and np.all(uniform[1] == f.mean())
    assert len({offset for _, _, offset in controls}) == 100
    for _, values, offset in controls:
        np.testing.assert_array_equal(values, np.roll(adaptive[1], offset))


def test_episode_reference_dates_are_retrospective():
    v = example()
    v["alert"] = False
    v.iloc[22, v.columns.get_loc("alert")] = True
    event = episodes(v).iloc[0]
    assert event.delay == 11 and event.alert_days == 1 and event.censored
