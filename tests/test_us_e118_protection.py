import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e118_protection import CONTROL, A, prev, schedules
from scripts.research.us_e118_rapport import BASES, drawdown, episodes, market, omit


def test_masks_follow_a_and_keep_missing_dates_full():
    d = pd.DataFrame(
        {"factor": [1, 0.5, 1, 0.5] * 2, "delta": [np.nan, -0.2, 0.3, 0] * 2, "propositions": [1] * 4 + [2] * 4},
        index=pd.date_range("2024-01-02", periods=8),
    )
    masks = schedules(d, 20)
    assert prev.C not in masks and masks[A].equals(d.factor.eq(0.5))
    assert not masks[CONTROL].any()
    assert not masks["neutralise_2024"].any()
    for group in prev.GROUPS:
        x = masks.filter(regex=f"^{group}_")
        assert x.sum().eq(4).all() and (d.propositions @ x).eq(6).all()
        if group != "toutes":
            assert not x.loc[d.delta.isna()].any().any()


def test_high_reset_threshold_ties_and_unrecovered():
    spy = pd.Series([100, 99, 100, 95, 95, 100, 104, 101, 94, 98], index=pd.date_range("2024-01-01", periods=10))
    i = spy.index
    assert episodes(spy) == [(i[2], i[3], i[5]), (i[6], i[8], pd.NaT)]
    assert not episodes(spy, threshold=0.1)


def test_portfolio_interval_peak_is_local_and_distinct_from_return():
    spy = pd.Series([100, 105, 104, 98, 90, 107], index=pd.date_range("2024-01-01", periods=6))
    nav = pd.DataFrame({k: [5000, 4000, 5000, 4400, 4500, 5100] for k in [*BASES, "mesurables_000"]}, index=spy.index)
    r = market(nav, spy).iloc[0]
    assert r["rendement_" + A] == pytest.approx(0.125)
    assert r["repli_" + A] == pytest.approx(-0.12)
    assert drawdown(nav[A]).min() == pytest.approx(-0.2)
    assert drawdown(pd.Series([4500, 4600])).min() == pytest.approx(-0.1)


def test_remove_year_keeps_daily_path_and_no_jump():
    idx = pd.to_datetime(["2023-12-29", "2024-02-01", "2024-11-29", "2025-01-02", "2025-01-03"])
    names = [*BASES, "mesurables_000", "neutralise_2023", "neutralise_2024", "neutralise_2025"]
    nav = pd.DataFrame({k: [5500, 2750, 2200, 1980, 2420] for k in names}, index=idx)
    result = omit(nav).set_index("sans")
    assert result.loc[2024, "solde_" + A] == pytest.approx(6050)
    assert result.loc[2024, "repli_" + A] == pytest.approx(-0.1)
    assert result.loc[2025, "repli_" + A] == pytest.approx(-0.6)
    assert result.repli_queue.eq(1).all()
