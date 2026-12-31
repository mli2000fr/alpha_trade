from types import SimpleNamespace

import pytest

from common.virtual_portfolios import journal, settings
from service.q051_paper import e114, virtual_followups, virtual_reset


def test_dependencies(tmp_path):
    options = {
        "p2_p4_enabled": True,
        "e28_enabled": True,
        "e33_enabled": True,
        "e113_enabled": True,
        "e114_a_enabled": True,
    }
    config = {"us_pipeline": {"virtual_portfolios": options}}
    assert settings(config).followups == ("E33", "E113", "E114-A")
    path = journal(tmp_path, "E114-A", 5000)
    assert virtual_reset.virtual_directory(path.name)
    assert path != journal(tmp_path, "E33", 5000)
    for name in ("e28_enabled", "e113_enabled", "e33_enabled"):
        options[name] = False
        with pytest.raises(ValueError, match="E114-A"):
            settings(config)
        options[name] = True


def test_independent_sizing():
    source = [{"symbol": "A", "weight": 0.16, "close": 100.0}]
    records = {
        "E33": {"data": {"decisions": {"A": {"factor": 0.75}}}},
        "E113": {"data": {"decisions": {"A": {"factor": 0.5}}, "correlation": {"factor": 0.5}, "preparation": 0}},
    }
    decision, _ = e114.evaluate(records, source)
    book = SimpleNamespace(mixed=SimpleNamespace(factor=0.75))
    t = virtual_followups._targets("E114-A", source, book, decision, {})
    assert t[0]["weight"] == pytest.approx(0.16 * 0.75 * 0.5 * 0.75)
    assert source[0]["weight"] == 0.16
    records["E113"]["data"]["decisions"]["A"]["factor"] = 1.0
    with pytest.raises(ValueError):
        e114.evaluate(records, source)
    with pytest.raises(ValueError):
        e114.evaluate(records, [])


def test_same_sealed_selection(monkeypatch, tmp_path):
    inputs = {"mode": "E114-A", "capital": 5000, "batch": "ok", "selection_sha256": "same", "source_sha256": "same"}
    row = {"run_id": "id", "entry": "next", "inputs": {**inputs, "mode": "E33", "source_sha256": "other"}}
    monkeypatch.setattr(e114, "read_record", lambda _: {"data": row})
    with pytest.raises(ValueError, match="incompatible"):
        e114.inputs_for(tmp_path, "id", "day", "next", inputs)
