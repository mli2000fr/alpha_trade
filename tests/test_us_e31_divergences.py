"""E31 timing, split, sizing and replay tests."""
import json

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e31_divergences as exp
from scripts.research.us_e31_controls import alternate_caps


def sample():
    z = pd.DataFrame(dict(date=[pd.Timestamp("2024-06-07")], filed=[pd.Timestamp("2024-06-06")],
                          filed_lag1=[pd.Timestamp("2024-03-01")], filed_lag2=[pd.Timestamp("2023-12-01")]))
    for key in exp.METRICS:
        z[key] = -.03
        z[key + "_lag1"] = -.01
        z[key + "_lag2"] = -.10
    for n in exp.HORIZONS:
        z[f"price{n}"] = -.01 if n != 5 else .01
        z[f"relative{n}"] = .01
    z["price1"] = .01
    return z


def test_three_quarters_and_majority():
    r = exp.classify(sample()).iloc[0]
    assert r.group == "improving_down" and r.rel_group == "improving_up"
    assert r.day_group == "weakening_up"
    z = sample()
    z["growth_lag2"] = np.nan
    assert exp.classify(z).group.item() == "unchanged"
    assert exp.direction(pd.DataFrame([[1., -1., 0.]])).item() == 0


@pytest.mark.parametrize("column, value", [("filed", "2024-06-07"), ("date", "2024-11-01"),
                                            ("filed_lag1", "2024-06-06"), ("filed_lag2", "2024-04-15")])
def test_bad_publication_order(column, value):
    z = sample()
    z[column] = pd.Timestamp(value)
    with pytest.raises(ValueError, match="publication"):
        exp.classify(z)


def test_past_prices_only_and_split_adjustment():
    dates = pd.bdate_range("2024-01-02", periods=65)
    price = np.r_[np.full(40, 100.), np.full(25, 50.)]
    bars = pd.DataFrame(dict(date=dates, symbol="T", open=price, close=price, adj_close=price,
                             is_filled=0, volume=10, instrument_id=1, data_source="A", data_adjustment="raw"))
    chosen = bars.loc[[60], ["date", "symbol"]]
    splits = pd.DataFrame([dict(symbol="T", event_ex_date=dates[40], split_ratio=2.)])
    reference = exp.price_paths(bars, chosen, dates, splits)
    assert reference.price60.item() == 0
    bars.loc[61:, "close"] = 1.
    bars.loc[61:, "adj_close"] = 1.
    pd.testing.assert_frame_equal(exp.price_paths(bars, chosen, dates, splits), reference)
    bars.loc[0, "data_source"] = "B"
    assert exp.price_paths(bars, chosen, dates, splits).price5.isna().all()
    bars.loc[0, "data_source"] = "A"
    bars.loc[25, "is_filled"] = 1
    assert exp.price_paths(bars, chosen, dates, splits).price60.isna().all()


def test_never_increase_above_pilot_or_override_a_stricter_cap():
    pool = pd.DataFrame(dict(group=["improving_down", "weakening_up", "weakening_up",
                                    "weakening_up", "improving_up", "unchanged", "weakening_down"],
                             reference=1., matched=[.25, 1., .25, .75, 1., .75, 1.],
                             date=pd.Timestamp("2024-02-01")))
    pool["rel_group"] = pool["day_group"] = pool.group
    sizes = exp.sizing(pool)
    assert sizes.E31.tolist() == [1., .5, .25, .5, 1., .75, 1.]
    assert sizes.cap.tolist() == [.25, .5, .25, .5, 1., .75, 1.]
    assert sizes.le(1).all().all() and sizes.gt(0).all().all()
    pool["cap"] = sizes.cap
    for _, coeffs in exp.randomizations(pool, sizes.E31, 4):
        assert sorted(coeffs) == sorted(sizes.E31)
        assert coeffs[5] == .75
    for _, coeffs in alternate_caps(pool, 4):
        assert sorted(coeffs) == sorted(pool.cap)
        np.testing.assert_array_equal(coeffs[[0, 2, 3, 5, 6]], [.25, .25, .5, .75, 1.])


def test_frozen_archive():
    report = json.loads((exp.DOC / "manifest.json").read_bytes())
    for name, expected in report["hashes"].items():
        if name.startswith(exp.DOC.as_posix() + "/"):
            assert exp.digest(exp.DOC / name.split("/")[-1]) == expected
    assert report["sessions"] == 1190 and report["proposals"] == 860
    pool = pd.read_csv(exp.DOC / "decisions.csv")
    assert pool.E31.ne(pool.E26).sum() == 116
    assert pool.loc[pool.group == "unchanged", "E26"].equals(pool.loc[pool.group == "unchanged", "E31"])
    table = pd.read_csv(exp.DOC / "portfolios.csv").set_index(["capital", "bp", "arm"])
    assert table.loc[(100000, 8, "E26"), "end"] == pytest.approx(444389.42, abs=.005)
    assert table.loc[(100000, 8, "E31"), "end"] == pytest.approx(431728.59, abs=.005)
    assert not report["approved"]
