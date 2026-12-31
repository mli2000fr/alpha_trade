import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e122_rapport import estimates, series
from scripts.research.us_e122_retours import populations, returns_flag


def test_return_requires_twenty_prior_dates_and_current_day_excluded():
    cal = pd.date_range("2025-03-01", periods=24)
    close = pd.DataFrame({"S": 10.0, "Y": 20.0}, index=cal)
    s = pd.DataFrame({"date": cal, "symbol": "Y", "oracle_rank": 1, "fold_start": "2025-02-01"})
    z = pd.concat([s, s.iloc[[0, 21, 22]].assign(symbol="S", oracle_rank=2)], ignore_index=True)
    y = returns_flag(z, close)
    assert np.isnan(y[-3]) and y[-2] == 1 and y[-1] == 0
    assert y[20] == 0 and np.isnan(y[19])
    close.loc[cal[3], "S"] = np.nan
    assert np.isnan(returns_flag(z, close)[-2])


def test_window_breaks_with_year_or_model():
    cal = pd.date_range("2025-12-15", periods=40)
    close = pd.DataFrame({"S": 10.0}, index=cal)
    s = pd.DataFrame({"date": cal, "symbol": "S", "oracle_rank": 2, "fold_start": "2025-02-01"})
    y = returns_flag(s, close)
    assert np.isnan(y[36]) and y[37] == 0
    s.loc[29:, "fold_start"] = "2026-01-10"
    assert np.isnan(returns_flag(s, close)[-1])


def test_full_ranks_before_auc_and_b5_can_replace_name():
    day = pd.Timestamp("2026-03-05")
    x = pd.DataFrame(
        {
            "date": day,
            "symbol": list("ABCDE"),
            "long_probability": [0.7, 0.6, 0.58, 0.55, 0.5],
            "long_auc": [0.49, 0.5, 0.5, 0.52, 0.7],
            "long_auc_available_date": day - pd.Timedelta(1, "d"),
            "long_rank": [1, 2, 11, 21, 22],
        }
    )
    slates = pd.DataFrame({"date": day, "symbol": ["B", "C"], "signal": ["base", "B5"]})
    result = populations(x, slates)
    assert result.B.sum() == 3 and result.C.sum() == 2
    assert result.loc[result.B29, "symbol"].tolist() == ["B"]
    assert result.loc[result.B5, "symbol"].tolist() == ["C"]
    x.loc[1, "long_auc_available_date"] = day
    with pytest.raises(AssertionError):
        populations(x, slates)


def test_same_session_match_excludes_unmatched_and_weights_each_return():
    cal = pd.date_range("2025-04-04", periods=4, name="date")
    x = pd.DataFrame(
        {
            "date": cal[[0, 0, 0, 1, 1, 2]],
            "retour": [1, 1, 0, 1, 0, 1],
            "net": [0.2, 0.1, -0.05, 0, 0.1, 0.3],
            "grand": [1, 1, 0, 0, 1, 1],
        }
    )
    daily = series(x, cal)
    assert daily.paires.tolist() == [2, 1, 0, 0] and len(daily) == 4
    stats = estimates(daily.sum())
    assert stats["taux"] == pytest.approx(0.25)
    assert stats["taux_apparie"] == pytest.approx(1 / 3)
    assert stats["net_apparie"] == pytest.approx(0.1)
