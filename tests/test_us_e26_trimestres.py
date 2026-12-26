from datetime import date
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.research.us_e26_models import FULL, rank, sizes
from scripts.research.us_e26_portfolio import plan, shuffle
from scripts.research.us_e26_quarters import CFO, cumulative, old, trajectories


def series():
    data = {t: {"units": {"USD": []}} for t in (old.SALES[0], old.INCOME, CFO)}
    rows = []
    for q, (m, d) in enumerate([(3, 31), (6, 30), (9, 30), (12, 31)], 1):
        a, b = date(2024, m, d), date(2023, m, d)
        r = SimpleNamespace(
            end=a,
            prior_end=b,
            start=date(2024, m - 2, 1),
            prior_start=date(2023, m - 2, 1),
            form="10-K" if q == 4 else "10-Q",
            accn=str(q),
            filed=pd.Timestamp(a) + pd.Timedelta(days=30),
            tag=old.SALES[0],
            sales=120,
            prior_sales=100,
            income=12,
            prior_income=8,
            symbol="X",
            duplicate=False,
        )
        rows.append(r)
        for tag, x, y in [(r.tag, 120, 100), (old.INCOME, 12, 8), (CFO, 20, 10)]:
            for end, val in [(a, x), (b, y)]:
                data[tag]["units"]["USD"].append(
                    {
                        "start": f"{end.year}-01-01",
                        "end": str(end),
                        "val": q * val,
                        "accn": r.accn,
                        "filed": str(r.filed.date()),
                        "form": r.form,
                        "fp": f"Q{q}" if q < 4 else "FY",
                    }
                )
    return data, rows


def build(data, rows):
    return list(trajectories(rows, dict(cumulative(data, rows, "1900-01-01"))))


def test_quarter_isolation_and_year_end():
    records = build(*series())
    assert len(records) == 4
    q = records[-1]
    assert (q["q"], q["sales"], q["cash"], q["prior_cash"]) == (4, 120, 20, 10)
    assert q["cash_change"] == pytest.approx(20 / 120 - 0.1)
    assert q["accn_lag2"] == "2" and q["acceleration"] == 0 and q["cash_trend"] == 0


@pytest.mark.parametrize("reason", ["gap", "duplicate", "shift", "ambiguous", "revised", "date"])
def test_breaks_in_history(reason):
    data, rows = series()
    cash = data[CFO]["units"]["USD"]
    if reason == "gap":
        rows.pop(1)
    if reason == "duplicate":
        rows[1].duplicate = True
    if reason == "shift":
        cash[2]["start"] = "2024-01-02"
    if reason == "ambiguous":
        cash.append({**cash[2], "val": 9999})
    if reason == "revised":
        rows[1].sales = 500
    if reason == "date":
        rows[1].filed = rows[0].filed
    assert all("acceleration" not in q for q in build(data, rows))


def test_later_filing_cannot_revise_earlier_features():
    data, rows = series()
    before = build(data, rows)
    data[CFO]["units"]["USD"][-2]["val"] = 999999
    after = build(data, rows)
    assert before[:-1] == after[:-1] and before[-1] != after[-1]
    assert set(FULL).isdisjoint({"net", "rebound", "known", "large", "stop3", "symbol", "date"})


def test_ties_boundaries_and_missing():
    a = rank(pd.Series([1.0, 1.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, np.nan, 1.0]), pd.Series([1] * 9 + [2]))
    assert sizes(a).tolist() == [0.75, 0.75] + [1.0] * 8
    assert sizes(pd.Series([0.125, 0.25, 0.251, np.nan])).tolist() == [0.25, 0.75, 1, 1]


def test_shuffle_and_plan():
    a = np.array([0.25, 0.75, 1.0, 1.0, 0.25])
    b = shuffle(a, [[0, 1], [3, 4]], np.random.default_rng(42))
    assert sorted(b[:2]) == [0.25, 0.75] and b[2] == 1 and sorted(b[3:]) == [0.25, 1]
    pool = pd.DataFrame({"j": [0, 0], "symbol": ["Z", "A"], "weight": [0.1, 0.2]})
    plans = plan(pool, [0.25, 0.75], 2)
    assert list(plans[0]) == ["Z", "A"] and plans[0]["A"] == pytest.approx(0.15) and plans[1] == {}
