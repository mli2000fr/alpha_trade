import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e121_presence import histories, profile
from scripts.research.us_e121_rapport import compare, gaps


def example(gap, rank=10):
    seen = np.zeros(25, bool)
    seen[-1] = True
    seen[-gap - 2] = True
    return profile(seen, np.ones(25, bool), np.ones(25, bool), rank)


@pytest.mark.parametrize("gap,a,b,e", [(4, 0, 0, 0), (5, 0, 1, 1), (19, 0, 1, 1), (20, 1, 0, 1)])
def test_absences_exclude_current_close(gap, a, b, e):
    x = example(gap)
    assert (x["A"], x["B"], x["E"]) == (a, b, e)
    assert example(gap, 11)["E"] == 0


def test_frequency_persistence_and_separate_coverage_checks():
    seen = np.ones(25, bool)
    valid = np.ones(25, bool)
    independent = np.ones(25, bool)
    assert profile(seen, valid, independent, 10)["D"] == 0
    seen[0] = False
    assert profile(seen, valid, independent, 10)["D"] == 1
    valid[-6] = False
    independent[-1] = False
    x = profile(seen, valid, independent, 10)
    assert x["C"] == 1 and not x["controle5"]
    assert all(np.isnan(x[k]) for k in ("A", "B", "D", "E", "retour"))
    assert np.isnan(profile(seen[:4], valid[:4], independent[:4], 2)["C"])


def test_missing_long_does_not_remove_oracle_presence_or_read_future():
    dates = pd.date_range("2025-03-01", periods=9)
    close = pd.DataFrame({"S": 10.0}, index=dates)
    scores = pd.DataFrame(
        {
            "symbol": "S",
            "date": dates,
            "oracle_rank": 2,
            "fold_start": "2025-01-01",
            "long_probability": [np.nan] * 6 + [0.7, 0.8, 0.9],
            "long_model_sha256": "a",
            "long_rank": 1,
        }
    )
    z = pd.DataFrame({"date": [dates[6]], "symbol": "S", "groupe": "reduit", "C_E120": np.nan})
    x = histories(z, scores, close, close.gt(0))
    assert x.raison.iat[0] == "score_manquant" and x.C.iat[0] == 1 and x.E.iat[0] == 0
    pd.testing.assert_frame_equal(x, histories(z, scores.iloc[:7], close.iloc[:7], close.gt(0)))
    scores.loc[6, "fold_start"] = "2025-03-07"
    y = histories(z, scores, close, close.gt(0))
    assert np.isnan(y.C.iat[0]) and y.raison.iat[0] == "changement_et_score_absent"


def test_undetermined_excluded_from_comparison():
    z = pd.DataFrame(
        {
            "date": pd.date_range("2025-01-01", periods=4),
            "groupe": "reduit",
            "annee": 2025,
            "grand": [1, 0, 1, np.nan],
            "rendement": [0.11, -0.05, 0.12, np.nan],
            "apport": 0.0,
        }
    )
    z["entry"] = z.date + pd.Timedelta(days=1)
    for k in ("A", "B", "C", "D", "E", "retour"):
        z[k] = [1, 0, np.nan, 1]
    for width in (5, 6, 21, 25):
        z[f"controle{width}"] = True
    result = gaps(compare(z)).query("periode=='total'")
    assert result.ecart_taux.eq(1).all() and result.achats_oui.eq(1).all()
