import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from common.virtual_portfolios import journal, settings
from scripts.research.us_e113_correlation import rule
from service.q051_paper import e113, virtual_followups, virtual_reset


def test_virtual_settings_and_reset(tmp_path):
    cfg = {"us_pipeline": {"virtual_portfolios": {"e113_enabled": True}}}
    with pytest.raises(ValueError, match="p2_p4_enabled"):
        settings(cfg)
    cfg["us_pipeline"]["virtual_portfolios"]["p2_p4_enabled"] = True
    assert settings(cfg).followups == ("E113",)
    assert virtual_reset.virtual_directory(journal(tmp_path, "E113", 5000).name)
    assert journal(tmp_path, "E113", 5000) != journal(tmp_path, "P2-P4", 5000)
    assert not settings({}).followups


def test_history_matches_offline_rule_with_gaps():
    dates = pd.bdate_range("2026-02-02", periods=115)
    rho = pd.Series(np.random.default_rng(113).uniform(-0.3, 0.5, len(dates)), index=dates)
    rho.iloc[[2, 4, 22, 32, 58, 59, 60]] = np.nan
    expected = rule(rho)
    prior = None
    for i, day in enumerate(dates):
        if pd.isna(rho[day]):
            continue
        r = e113.update(prior, dates[: i + 1].date, rho[day])
        assert r["factor"] == expected.at[day, "factor"]
        assert len(r["history"]) <= 25
        prior = {"correlation": r}
    with pytest.raises(ValueError, match="Chronologie"):
        e113.update(prior, dates.date, 0.0)


def test_candidates_are_distinct_from_orders():
    dates = pd.bdate_range("2026-01-05", periods=65)
    a = np.linspace(-0.01, 0.01, 65)
    r = np.column_stack([a, -a, a])
    p = SimpleNamespace(cols={"A": 0, "B": 1, "C": 2}, dates=dates, ret=r, split=np.ones_like(r))
    source = {
        "inputs": {"batch": "frozen", "candidates": json.dumps([{"symbol": s} for s in "ABC"])},
        "targets": [{"symbol": "A", "weight": 0.16, "close": 80}],
    }
    prior = {
        "inputs": source["inputs"],
        "correlation": {"start": str(dates[0].date()), "history": {str(d.date()): 0.6 for d in dates[-25:-1]}},
    }
    decisions, extra = e113.evaluate(source, prior, p, dates.date, 64)
    assert extra["correlation"]["rho"] == pytest.approx(-1 / 3)
    assert extra["correlation"]["factor"] == 0.5
    book = SimpleNamespace(mixed=SimpleNamespace(factor=0.75))
    targets = virtual_followups._targets("E113", source["targets"], book, decisions, {})
    assert len(targets) == 1 and targets[0]["weight"] == pytest.approx(0.06)
    assert source["targets"][0]["weight"] == 0.16
    assert e113.correlation(p, ["A"]) is None
    r[-20:, 0] = np.nan
    assert e113.correlation(p, ["A", "B"]) is None


def test_archived_curves_and_ui():
    from streamlit.testing.v1 import AppTest

    from ihm.components.e113_comparison import curves

    nav = curves()
    assert len(nav.columns) == 32
    assert nav["E114-A"].iloc[-1] == pytest.approx(18871.74, abs=0.01)
    assert nav.E113.iloc[-1] == pytest.approx(17254.98, abs=0.01)
    app = AppTest.from_string("from ihm.components.e113_comparison import render\nrender()").run(timeout=30)
    assert not app.exception and not app.warning
    table = app.dataframe[0].value
    assert table["Portefeuille"].iloc[0].startswith("E113")
    assert table["Capital final ($)"].iloc[0] == 17254.98
