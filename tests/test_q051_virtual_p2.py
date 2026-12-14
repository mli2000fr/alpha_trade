"""Only virtual journals in tmp_path. Synthetic inputs, no database, accounts or API calls."""

import json
from datetime import UTC, date, datetime
from unittest.mock import MagicMock

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from common.q051_paper import PILOT_IDS, profile_scope, reference
from common.virtual_portfolios import journal, settings
from ihm.components import pilot_performance as ui
from ihm.services.pilot_performance import load_pilot_history
from service.q051_paper import pilot, virtual_b, virtual_p2


def test_p2_ties_and_cap():
    scores = {"A": {"score": -1.0}, "B": {"score": 1.0}, "C": {"score": 1.0}}
    assert virtual_p2.order(["A", "B", "C"], scores) == ["B", "A", "C"]
    assert virtual_p2.order(["A", "B"], {s: scores[s] for s in "AB"}) == ["A", "B"]
    assert virtual_p2.order([], {}) == []
    with pytest.raises(ValueError):
        virtual_p2.order(["A"], {})
    targets = [{"symbol": s, "coeff": {"P1-A": 0.9}} for s in "ABC"]
    virtual_p2.adjust({"targets": targets}, scores)
    assert [t["coeff"]["P2"] for t in targets] == pytest.approx([0.72, 1, 1])


def test_p2_config_and_integrity(tmp_path, monkeypatch):
    assert "P2" not in settings({"us_pipeline": {"virtual_portfolios": {}}}).enabled
    with pytest.raises(ValueError, match="booléen"):
        settings({"us_pipeline": {"virtual_portfolios": {"p2_enabled": "true"}}})
    with pytest.raises(ValueError):
        virtual_p2.model_id(date(2028, 1, 3))
    monkeypatch.setattr(virtual_p2, "ROOT", tmp_path)
    (tmp_path / "2026.json").write_text("{}")
    with pytest.raises(ValueError, match="Empreinte"):
        virtual_p2.predict(pd.DataFrame(), date(2026, 12, 7))


def test_p2_forward_independent_fills_and_ui(tmp_path, monkeypatch, caplog):
    cfg = {"us_pipeline": {"virtual_portfolios": {"p1_a_enabled": True, "p2_enabled": True, "initial_capital": 4000}}}
    monkeypatch.setattr(virtual_b, "load_config", lambda: cfg)
    monkeypatch.setattr(ui, "settings", lambda: settings(cfg))
    monkeypatch.setattr(
        ui, "load_virtual_history", lambda mode, capital: load_pilot_history(journal(tmp_path, mode, capital))
    )
    (tmp_path / "protocol.json").write_text("{}")
    names = list("ABCDEFGHIJ")

    def bars(conn, names, start, end):
        return pd.DataFrame(
            [
                {"date": d, "symbol": s, "open": 100.0, "close": 100.0, "high": 100.0, "low": 100.0}
                for d in pd.bdate_range(start, end)
                for s in names
            ]
        )

    monkeypatch.setattr(pilot, "daily_bars", bars)
    monkeypatch.setattr(pilot, "SqlIntradaySource", lambda *a, **kw: lambda *x: pd.DataFrame())
    monkeypatch.setattr(pilot, "dividends", lambda *a: [])
    monkeypatch.setattr(pilot, "weights_file", lambda *a: "ev")

    def rescore(e, r, b, c, *args, return_inputs=False):
        frame = c.assign(ev=range(10, 0, -1))
        if return_inputs:
            frame["vol"] = 1.0
        return frame

    monkeypatch.setattr(pilot, "rescore", rescore)

    def predict(frame, day, *, weights):
        assert weights[1] == virtual_p2.model_id(day)
        assert "vol" in frame
        if day.day == 9:
            raise ValueError("P2 unavailable")
        return {s: {"score": 1.0 if s == "F" else -1.0} for s in names}

    monkeypatch.setattr(virtual_p2, "predict", predict)
    real = pilot.prepare

    def prepare(*args, **kw):
        return real(*args, now=datetime(2026, 12, args[5].day, 23, tzinfo=UTC), **kw)

    monkeypatch.setattr(pilot, "prepare", prepare)
    with profile_scope(PILOT_IDS["p1_a"]):
        for day in [date(2026, 12, i) for i in [7, 8, 9]]:
            slate = pd.DataFrame(
                {
                    "symbol": names,
                    "rank": range(1, 11),
                    "oracle_rank": range(1, 11),
                    "long_probability": 0.8,
                    "date": day,
                    "selected": True,
                }
            )
            before = slate.copy()
            args = (MagicMock(), tmp_path / "q051-test", slate, tmp_path, "batch", day)
            main = pilot.prepare(*args)
            virtual_b.observe(*args, names, signals=main)
            pd.testing.assert_frame_equal(slate, before)
            assert reference()["profile_id"] == PILOT_IDS["p1_a"]
            assert pilot.read_record(tmp_path / "pilot-v1" / f"{day}.json") == main
            other = pilot.read_record(journal(tmp_path, "P1-A", 4000) / f"{day}.json")["data"]
            assert other["inputs"]["source_sha256"] == main["sha256"]
            dest = journal(tmp_path, "P2", 4000) / f"{day}.json"
            if day.day == 9:
                assert not dest.exists() and "P2 brut virtuel indisponible" in caplog.text
                continue
            raw = dest.read_bytes()
            virtual_b.observe(*args, names, signals=main)
            assert dest.read_bytes() == raw
            mirror = pilot.read_record(dest)["data"]
            pilot2 = pilot.read_record(tmp_path / "p2-signals-v1" / dest.name)
            assert mirror["inputs"]["source_sha256"] == pilot2["sha256"] != main["sha256"]
            assert pilot2["data"]["state"]["nav"] > 90000
            with pytest.raises(ValueError, match="réservé"):
                pilot.apply(slate, pilot2, "P1-A")
            with pytest.raises(ValueError, match="incompatible"):
                pilot.prepare(*args, simulation="P2", signals=main)
            with pytest.raises(ValueError, match="incompatible"):
                pilot.prepare(*args, simulation="P1-A", signals=pilot2)
            if day.day == 7:
                assert mirror["state"]["nav"] == 4000 and not mirror["transactions"]
                assert "F" not in [x["symbol"] for x in other["targets"]]
                target = next(t for t in mirror["targets"] if t["symbol"] == "F")
                assert target["coefficient"] == pytest.approx(0.90)
                assert target["weight"] == pytest.approx(0.18)
            else:
                assert len(mirror["state"]["held"]) == 5
                assert mirror["state"]["held"]["F"]["qty"] == 7
                assert "F" not in other["state"]["held"]
    app = AppTest.from_string(
        "from ihm.components.pilot_performance import render_pilot_performance\nrender_pilot_performance()"
    ).run(timeout=20)
    assert not app.exception
    traces = json.loads(app.get("plotly_chart")[0].proto.spec)["data"]
    assert [t["name"] for t in traces] == ["P1-A", "P1-A", "P2 brut", "P2 brut"]
    assert len(app.get("download_button")) == 2
