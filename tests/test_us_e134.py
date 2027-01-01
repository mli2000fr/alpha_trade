"""E134 — Tests des substitutions et des mesures appariées."""
import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e134_replay import mix
from scripts.research.us_e134_scores import daily_corr, first, interval
from scripts.research.us_e134_report import periods, concentration, paired, B29


def test_mix_swaps_exactly_the_requested_heads():
    a = pd.DataFrame(dict(prob=[.3], gain=[.12], loss=[.05]))
    b = pd.DataFrame(dict(prob=[.6], gain=[.25], loss=[.08]))
    assert mix("old", a, b).iloc[0] == pytest.approx(.001)
    assert mix("PG", a, b).iloc[0] == pytest.approx(.13)
    assert mix("L", a, b).iloc[0] == pytest.approx(-.02)
    assert mix("PGL", a, b).iloc[0] == pytest.approx(.118)
    with pytest.raises(ValueError):
        mix("PG", a, b.set_axis([1]))
    with pytest.raises(ValueError):
        mix("wrong", a, b)


def test_tied_scores_and_constant_session():
    f = pd.DataFrame(dict(date=[1,1,1,2,2,3,3], x=[1,1,2,8,7,0,0], net=[3,3,4,0,1,1,0]))
    r = daily_corr(f,"x")
    np.testing.assert_allclose(r, [1,-1,np.nan])
    np.testing.assert_allclose(interval(pd.Series([.2]*40)), [.2,.2])


def test_first_does_not_peek_at_label_or_skip_invalid_target():
    frame = pd.DataFrame(dict(date=[1,1,1], symbol=list("BAC"), oracle_rank=[2,1,3],
                              ev=[.1,.1,.09], net=[1,np.nan,2]))
    selection = first(frame,"ev")
    assert selection.loc[1,"symbol"] == "A" and np.isnan(selection.loc[1,"net"])


def test_weekly_mark_to_market_conserves_gap():
    curve = pd.Series([10.,14.,8.,12.], index=pd.to_datetime(["2026-01-02","2026-01-05",
                                                              "2026-01-06","2026-01-12"]))
    np.testing.assert_allclose(periods(curve,"W-SUN",0.), [10,-2,4])
    result = concentration(pd.Series([-10,5,4,3,2,1]))
    assert result["total"] == 5 and result["reste"] == 1
    assert result["part_absolue"] == pytest.approx(24/25)


def test_aggregate_partial_sales_and_distinct_dates():
    orders = pd.DataFrame(dict(mode=B29, symbol="T", reason=["OPEN","MIXED_TRIM","STOP"],
        day=["a","b","c"], entry=[None,"a","a"], qty=[3,1,2], price=[5,6,4], pnl=[np.nan,1,-2]))
    other = orders.assign(day=["b","c","d"],entry=[None,"b","b"],pnl=[np.nan,2,-1])
    table = paired(orders,other)
    assert list(table["type"]) == ["ancien_seul","nouveau_seul"]
    assert table.ecart.sum() == 2
