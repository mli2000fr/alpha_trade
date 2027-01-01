"""E127 · No DB or model access in these checks."""
import json

import numpy as np
import pandas as pd
import pytest

from scripts.research import us_e127_data as data, us_e127_report as report


def test_training_contract_rejects_changes(tmp_path, monkeypatch):
    core = {"horizon": 10, "training_config": {"seed": 42, "data": {"training_start_date": "2020-01-01"}}}
    roots = {"reference": tmp_path / "old", "candidat": tmp_path / "new"}
    monkeypatch.setattr(data, "ROOTS", roots)
    for k, root in roots.items():
        root.mkdir()
        core["training_config"]["data"]["training_end_date"] = "2026-12-24" if k == "reference" else "2026-12-31"
        doc = {**core, "universe": list(range(1786)) + (["DD", "MLI"] if k == "reference" else [])}
        if k == "candidat":
            doc["split_check"] = {"revision": "E126-1"}
        (root / "protocol.json").write_text(json.dumps(doc))
    data.check()
    doc["training_config"]["seed"] = 43
    (roots["candidat"] / "protocol.json").write_text(json.dumps(doc))
    with pytest.raises(ValueError, match="protocole"):
        data.check()


def test_only_common_dates_are_eligible(tmp_path, monkeypatch):
    monkeypatch.setattr(data, "WORK", tmp_path)
    monkeypatch.setattr(data, "DOC", tmp_path)
    monkeypatch.setattr(data.predict, "prediction_coverage_ratio", lambda: .93)
    roots = {"reference": tmp_path / "old", "candidat": tmp_path / "new"}
    monkeypatch.setattr(data, "ROOTS", roots)
    for i, root in enumerate(roots.values()):
        root.mkdir()
        (root / "protocol.json").write_text(json.dumps({"universe": list(range(102 - i * 2))}))
    frame = pd.DataFrame([(date, s) for date, n in zip(data.DATES, [95, 94, 97]) for s in range(n)],
                         columns=["date", "symbol"])
    frame.to_parquet(tmp_path / "features.parquet")
    assert list(data.coverage()) == [data.DATES[0], data.DATES[2]]


def test_decline_includes_initial_capital_and_resets_at_high():
    nav = pd.DataFrame({"first": [4500, 4800, 4900], "peak": [5200, 6000, 4800]})
    start = pd.Series(5000, index=nav.columns)
    np.testing.assert_allclose(report.drawdown(nav, start), [-.1, -.2])


def test_paired_resampling_preserves_equal_returns():
    calendar = pd.bdate_range("2025-12-30", "2026-12-31")
    a = pd.DataFrame({report.B29: 5000 + np.sin(np.arange(len(calendar))) * 50}, index=calendar)
    np.testing.assert_allclose(report.sensitivity(a, 2 * a, repetitions=30), [0, 0, 0])


def test_report_preserves_the_comparison_direction():
    table = pd.DataFrame({
        "ecart_usd": [100, 0, -50], "ecart_points_2026": [2, 0, -1],
        "ecart_points_repli_2026": [1, 0, 1], "2026_reference": [0, 0, 0], "2026_candidat": [.02, 0, -.01]
    }, index=[report.B29, "B", "T3"])
    r = report.summary("principal", table)
    assert (r["mieux"], r["identiques"], r["pire"]) == (1, 1, 1)
    assert r["b29_points"] == 2 and r["b29_points_repli"] == 1
