import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e25_fondamentaux import alerts, attach
from scripts.research.us_e25_portfolio import apply
from scripts.research.us_e25_sec import INCOME, SALES, comparisons


def facts(form="10-Q"):
    def pair(values):
        return {
            "units": {
                "USD": [
                    {
                        "form": form,
                        "filed": "2024-04-25",
                        "accn": "A",
                        "start": f"{year}-01-01",
                        "end": f"{year}-03-31",
                        "val": v,
                    }
                    for year, v in zip([2023, 2024], values, strict=True)
                ]
            }
        }

    return {SALES[0]: pair([100, 90]), INCOME: pair([10, 8])}


def test_yoy_uses_only_same_accession():
    data = facts()
    rows = data[INCOME]["units"]["USD"]
    rows.append({**rows[1], "accn": "B", "filed": "2025-03-10", "val": 800})
    a, b = list(comparisons(data))
    assert a["sales_yoy"] == pytest.approx(-0.1)
    assert a["margin_delta"] == pytest.approx(8 / 90 - 0.10)
    assert "margin" not in b
    rows[0]["accn"] = "C"
    assert all("margin" not in r for r in comparisons(data))


@pytest.mark.parametrize("reason", ["identity", "ambiguous", "annual", "zero", "duration"])
def test_refuse_unusable_reports(reason):
    data = facts("10-K" if reason == "annual" else "10-Q")
    rows = data[SALES[0]]["units"]["USD"]
    if reason == "ambiguous":
        rows.append({**rows[1], "val": 101})
    if reason == "zero":
        rows[0]["val"] = 0
    if reason == "duration":
        rows[0]["start"] = "2022-10-01"
    reports = list(comparisons(data, "2024-01-01" if reason == "identity" else "1900-01-01"))
    assert reports and all("margin" not in r for r in reports)


def test_asof_date_staleness_and_ambiguity():
    f = pd.Timestamp("2024-04-25")
    v = pd.DataFrame(
        {
            "date": f + pd.to_timedelta([0, 1, 130, 131, 150, 151], unit="D"),
            "symbol": "X",
            "valid": True,
            "correction": True,
        }
    )
    r = pd.DataFrame(
        {
            "filed": f + pd.to_timedelta([0, 150, 150], unit="D"),
            "form": "10-Q",
            "symbol": "X",
            "sales_yoy": -0.1,
            "margin": 0.08,
            "margin_delta": -0.02,
        }
    )
    assert attach(v, r).rule.tolist() == [False, True, True, False, False, False]
    r.loc[1, "filed"] = f + pd.Timedelta(days=5)
    r.loc[1, "margin"] = np.nan
    assert not attach(v, r).eligible.iloc[2]


def test_daily_rank_excludes_unknown_and_preserves_ties():
    score = pd.Series([1.0, 1.0, 2.0, 3.0, np.nan, 1.0, 2.0, 3.0, 4.0])
    dates = pd.Series([1] * 5 + [2] * 4)
    assert alerts(score, dates).tolist() == [False] * 5 + [True, False, False, False]


def test_only_flagged_weights_change():
    g = {"a": 0.1, "b": 0.2}
    assert apply(g, {"a"}, 0) == {"b": 0.2}
    assert apply(g, {"b"}, 0.5) == {"a": 0.1, "b": 0.1}
    assert g == {"a": 0.1, "b": 0.2}
