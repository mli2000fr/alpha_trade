"""E45 point-in-time recovery rules and paired results."""

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e45_rebond import DOC, old, scores, signals
from scripts.research.us_e45_replay import permute
from scripts.research.us_e45_review import decision


def example():
    i = np.arange(35)
    x = pd.DataFrame(
        {
            "spy": 100.0 + i,
            "state": 1,
            "above20": 0.3 + i / 100,
            "rising": 0.6,
            "vol5": 0.16,
            "vol20": 0.23,
            "daily": 0.01,
            "score": 0.55 + i / 1000,
        },
        index=pd.bdate_range("2025-01-02", periods=len(i)),
    )
    x.loc[x.index[12], "state"] = 2
    return x


def test_window_includes_current_and_nine_prior_days():
    x = example()
    y = signals(x)
    assert y.index[y.E45].equals(x.index[12:22])
    x.loc[x.index[16], "state"] = 0
    assert not signals(x).E45.iloc[16]


def test_two_confirmations_and_positive_spy_required():
    x = example()
    assert signals(x).strict.iloc[12]
    x["score"] = 0.55
    assert signals(x).E45.iloc[12] and not signals(x).strict.iloc[12]
    x["vol5"] = 0.25
    assert not signals(x).E45.iloc[12]
    assert not signals(example().assign(spy=100.0)).E45.any()


def test_no_future_information():
    x = example()
    y = signals(x)
    x.loc[x.index[16] :, ["spy", "score", "vol5", "rising", "above20"]] = 0
    pd.testing.assert_frame_equal(y.iloc[:16], signals(x).iloc[:16])


def test_candidate_availability_and_top_ten():
    c = pd.DataFrame(
        {
            "symbol": list("ABCDEFGHIJK"),
            "date": pd.Timestamp("2024-01-02"),
            "long_probability": np.arange(11) / 10,
            "long_auc": 0.5,
            "cal_end": pd.Timestamp("2024-01-01"),
        }
    )
    assert scores(c).item() == pytest.approx(0.55)
    with pytest.raises(ValueError):
        scores(c.assign(cal_end=c.date))
    with pytest.raises(ValueError):
        scores(c.iloc[:9])


def test_placebos_preserve_regime_and_year():
    d = pd.read_csv(DOC / "signals.csv", index_col="date", parse_dates=True)
    before = d.copy()
    shuffled = permute(d, np.random.default_rng(42))
    assert not shuffled.loc[~d.eligible].any()
    keys = [d.index.year, d.state]
    pd.testing.assert_series_equal(shuffled.groupby(keys).sum(), d.E45.groupby(keys).sum())
    pd.testing.assert_frame_equal(before, d)


def test_proposals_and_outcomes_match():
    z = pd.read_csv(DOC / "proposals.csv")
    orig = pd.read_csv(old.DOC / "proposals.csv")
    pd.testing.assert_frame_equal(z[orig.columns], orig, check_exact=True)
    assert z.E45.eq(z.E44.where(~z.restore_E45, z.E43)).all() and z.E45.ge(z.E44).all()
    changes = z.query("date>='2023-01-03' and E45>E44")
    assert len(changes) == 13 and changes.date.nunique() == 11
    t = pd.read_csv(DOC / "trades.csv").query("bp==8")
    np.testing.assert_allclose(t.direct, t.pnl_E44 * (t.E45 / t.E44 - 1))
    v = pd.read_csv(DOC / "severe.csv")
    assert len(v) == 113 and v.big.sum() == 16 and v.restored.sum() == 13
    assert v.big.eq(v.net.ge(0.15)).all() and v.loc[v.big, "ret3"].lt(0).all()


def test_paired_criteria():
    r = pd.read_csv(DOC / "accounts.csv")
    assert len(r) == 57 * 2 * 10
    assert r.groupby(["bp", "period", "start"]).initial.nunique().eq(1).all()
    assert r.query("period=='cycle'").sessions.eq(146).all()
    assert r.query("period=='rebound60'").start.eq("2025-04-04").all()
    result = decision(r, pd.read_csv(DOC / "stability.csv"), pd.read_csv(DOC / "tests.csv"))
    assert result["rebound60_8"] and result["cycle_8"]
    assert not result["capital_8_E44"] and not result["winners"]
