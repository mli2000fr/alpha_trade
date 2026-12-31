"""Shared sealed risk decisions, calendar lags and virtual-only isolation."""

from datetime import date
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from common.virtual_portfolios import journal, settings
from scripts.research import us_e42_risque as research
from service.paper_reset.files import plan
from service.q051_paper import e42, pilot
from service.q051_paper.virtual_followups import _targets


def test_reproduce_quarterly_predictions_on_mature_examples():
    train = e42.initial()
    assert len(train) == 9363 and train.available.max() == pd.Timestamp("2026-10-01")
    expected = pd.read_csv(research.DOC / "choices.csv", parse_dates=["date"])
    p = train.merge(expected, on=research.KEY, validate="1:1")
    assert len(p) == 7551
    for _, g in p.groupby("quarter"):
        x = g[research.FULL].to_dict("index")
        actual, model = e42.score(train, x, g.date.min())
        assert pd.Timestamp(model["last"]) < g.date.min().to_period("Q").start_time
        results = pd.DataFrame.from_dict(actual, orient="index")
        np.testing.assert_allclose(results.risk, g.risk, rtol=0, atol=1e-10)
        np.testing.assert_array_equal(results.E42, g.E42)
        np.testing.assert_array_equal(results.E43, np.where(g.E42 == 0.5, 0.5, 1.0))
    assert e42.score(train, {}, date(2026, 12, 24))[1]["training"] == 9353
    assert e42.score(train, {}, date(2027, 1, 4))[1]["training"] == 9363


def test_same_signal_distinct_sizes_and_protection(monkeypatch):
    x = {"A": {"E42": 0.75, "E43": 1.0}, "B": {"E42": 0.5, "E43": 0.5}}
    monkeypatch.setattr(e42, "shared", lambda *a: {"data": {"model": {}, "decisions": x}, "sha256": "abc"})
    for mode, sizes in [("E42", [0.75, 0.5]), ("E43", [1.0, 0.5])]:
        v, meta = e42.evaluate(None, None, None, None, None, {"mode": mode}, None)
        assert meta["risk_sha256"] == "abc"
        book = SimpleNamespace(mixed=SimpleNamespace(factor=0.75))
        proposed = [{"symbol": s, "weight": 0.2, "close": 100.0} for s in x]
        targets = _targets(mode, proposed, book, v, {})
        np.testing.assert_allclose([r["weight"] for r in targets], np.array(sizes) * 0.2 * 0.75)
        assert all(t["weight"] == 0.2 for t in proposed)
        with pytest.raises(ValueError, match="virtuel"):
            pilot._paper_weights({"targets": targets, "inputs": {"mode": mode}}, "P2-P4")


def test_labels_become_available_only_once_at_j11(monkeypatch):
    from modelFactory.oracle_path import labels

    calendar = pd.bdate_range("2027-01-04", periods=18)
    bars = pd.DataFrame(
        {
            "date": calendar,
            "symbol": "A",
            "open": 100.0,
            "high": 101.0,
            "low": 99.0,
            "close": 100.0,
            "adj_close": 100.0,
            "is_filled": 0,
            "volume": 100,
            "data_source": "fixture",
            "instrument_id": 1,
            "data_adjustment": "raw",
        }
    )
    bars.loc[11, ["open", "high", "low", "close", "adj_close"]] = [120.0, 121.0, 119.0, 120.0, 120.0]
    monkeypatch.setattr(labels, "load_bars", lambda *a: bars)
    records = {calendar[0]: {"features": {"A": {"current": 0.6}}, "settled": {}}}
    settled = e42.resolve(None, records, calendar[:12])
    label = str(calendar[0].date())
    assert settled[label]["net"]["A"] == pytest.approx(1.2 * 0.9992 / 1.0008 - 1)
    records[calendar[11]] = {"features": {}, "settled": settled}
    assert e42.resolve(None, records, calendar) == {}
    train, collective = e42.history(records, calendar[:13])
    assert train.iloc[-1].available == calendar[11] and train.iloc[-1].large == 1
    assert np.isnan(collective["net_5"])
    settled[label]["available"] = str(calendar[10].date())
    with pytest.raises(ValueError, match="Échéance"):
        e42.history(records, calendar)


def test_past_versions_and_missing_history():
    current = pd.Series([0.7] * 10 + [0.6])
    older = pd.Series([0.6] * 10 + [0.4])
    v = e42.trajectory(current, older)
    assert v["prior5"] == 5 and v["prior10"] == 10
    assert v["down3"] == 1 and v["loss10"] == pytest.approx(10)
    assert v["disagree"] == 1 and v["spread"] == pytest.approx(0.2)
    assert "prior5" not in e42.trajectory(current, None)
    assert np.isnan(e42.trajectory(current.iloc[-3:], older)["loss3"])


def test_shared_risk_sealed_once_per_selection(tmp_path, monkeypatch):
    folder = tmp_path / "run"
    folder.mkdir()
    (folder / "selection.json").write_text("{}")
    (folder / "protocol.json").write_text('{"training_config":{"data":{"training_start_date":"2026-01-02"}}}')
    pd.DataFrame([{"symbol": "A", "selected_before_pilot": True, "oracle_rank": 2}]).to_parquet(
        folder / "selection.parquet"
    )
    src = {"inputs": {"candidates": '[{"symbol":"A"}]'}}
    key = {"capital": 100000.0, "selection_sha256": "abc", "source_sha256": "b29", "batch": "same"}
    calls = []

    def stub(*args):
        calls.append(args[2])
        return {"A": {"current": 0.65, "long_auc": 0.61, "oracle_rank": 2.0}}

    monkeypatch.setattr(e42, "features", stub)

    def run(mode, key):
        return e42.evaluate(None, folder, folder, date(2026, 12, 24), src, {**key, "mode": mode}, lambda: "closed")

    a, m = run("E42", key)
    b, n = run("E43", key)
    assert m == n and len(calls) == 1
    assert a["A"]["risk"] == b["A"]["risk"]
    assert b["A"]["factor"] == (0.5 if a["A"]["factor"] == 0.5 else 1.0)
    with pytest.raises(ValueError, match="déjà figé"):
        run("E43", {**key, "selection_sha256": "other"})


def test_shared_risk_file_only_reset_with_virtual(tmp_path):
    p = tmp_path / "q051_paper" / "e42-risk-v1-10000000c"
    p.mkdir(parents=True)
    assert p.relative_to(tmp_path) not in plan(tmp_path, set(), False)[0]
    assert p.relative_to(tmp_path) in plan(tmp_path, set(), True)[0]
    assert not settings({"us_pipeline": {"virtual_portfolios": {}}}).followups
    for mode in e42.MODES:
        assert journal(tmp_path, mode, 100000) != journal(tmp_path, mode, 4000)
        key = mode.lower() + "_enabled"
        with pytest.raises(ValueError, match=key):
            settings({"us_pipeline": {"virtual_portfolios": {key: 1}}})
