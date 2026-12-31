import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e119_rapport import blocks
from scripts.research.us_e123_probabilites import features, indicators
from scripts.research.us_e123_rapport import baskets, paired_ci, prepare, trend


def test_percentile_excludes_today_credits_ties_and_requires_all_prior_scores():
    x = pd.DataFrame({"S": [0.2] * 20 + [0.4] * 20 + [0.6] * 20 + [0.4, 0.9], "T": [0.2] * 62})
    delta, pct = indicators(x)
    assert pct.iloc[:60].isna().all().all()
    assert pct.loc[60, "S"] == pytest.approx(0.5)
    assert pct.loc[60, "T"] == 0.5 and delta.loc[60, "T"] == 0
    assert pct.loc[61, "S"] == 1
    x.loc[0, "S"] = np.nan
    assert pd.isna(indicators(x)[1].loc[60, "S"])


def test_disjoint_calendar_and_no_future_values():
    cal = pd.date_range("2025-01-03", periods=63)
    f = pd.DataFrame({"date": cal, "symbol": "A", "p": [0.3] * 20 + [0.5] * 5 + [0.7] * 38})
    d, p = features(f, cal)
    assert d[24] == pytest.approx(0.2)
    d2, p2 = features(f.iloc[:61], cal)
    np.testing.assert_allclose(d2, d[:61])
    np.testing.assert_allclose(p2, p[:61])
    assert pd.isna(features(f.drop(index=5), cal)[0][23])
    with pytest.raises(AssertionError):
        features(f, cal.union(pd.DatetimeIndex(["2026-01-02"])))


def test_basket_does_not_replace_a_missing_outcome_and_breaks_ties_by_rank():
    day = pd.Timestamp("2025-03-20")
    x = prepare(
        pd.DataFrame(
            {
                "date": day,
                "symbol": ["A", "B", "C"],
                "oracle_rank": [2, 1, 3],
                "p": [0.6, 0.6, 0.51],
                "pct": [1, 0.7, 0.5],
                "net": [np.nan, 0.1, 0.2],
            }
        )
    )
    y = baskets(x, 1).iloc[0]
    assert not y.complet and np.isnan(y.net_brut) and np.isnan(y.net_relatif)
    x = prepare(x.assign(net=[0.0, 0.1, 0.2]))
    y = baskets(x, 1).iloc[0]
    assert y.complet and y.change and y.net_brut == 0.1 and y.net_relatif == 0
    assert y.gain == -1 and y.grand == -1


def test_trend_matching_uses_date_and_same_five_point_bin_only():
    cal = pd.date_range("2025-03-20", periods=2)
    x = prepare(
        pd.DataFrame(
            {
                "date": cal[[0, 0, 0, 0, 1]],
                "symbol": list("ABCDE"),
                "p": [0.51, 0.52, 0.56, 0.52, 0.51],
                "delta": [0.01, -0.01, -0.02, 0, 0.03],
                "net": [0.1, -0.05, -0.2, 0.3, 0.2],
            }
        )
    )
    _, pairs = trend(x)
    assert len(pairs) == 1 and pairs.net.iloc[0] == pytest.approx(0.15)
    summary = paired_ci(pairs, cal, blocks(2, n=10, width=2))
    assert summary["net_bas"] == pytest.approx(0.15) and summary["ecart_gain"] == 1


def test_score_boundaries_and_labels():
    x = prepare(
        pd.DataFrame(
            {"date": pd.Timestamp("2025-01-02"), "p": [0.5, 0.6, 0.75, 0.85, 1.0], "net": [0, 0.1, 0.05, -0.1, np.nan]}
        )
    )
    assert x.classe.tolist() == ["50-60", "60-70", "75-85", "85-100", "85-100"]
    assert x.gain.iloc[0] == 0 and x.grand.iloc[1] == 1 and np.isnan(x.gain.iloc[-1])
