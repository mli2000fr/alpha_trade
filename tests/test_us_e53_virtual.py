"""Synthetic step 10 journals only. No account or network access."""

from contextlib import nullcontext
from datetime import date, timedelta
from types import SimpleNamespace

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from common.virtual_portfolios import TRACKED, journal, settings
from ihm.services.pilot_performance import load_pilot_history
from service.paper_reset.files import plan
from service.q051_paper import e53, pilot
from service.q051_paper import virtual_followups as live


def test_virtual_configuration_and_reset(tmp_path):
    with pytest.raises(ValueError, match="e53_enabled"):
        settings({"us_pipeline": {"virtual_portfolios": {"e53_enabled": 1}}})
    p = journal(tmp_path / "q051_paper", "E53", 100000)
    p.mkdir(parents=True)
    assert p.relative_to(tmp_path) in plan(tmp_path, set(), True)[0]
    assert p.relative_to(tmp_path) not in plan(tmp_path, set(), False)[0]


def test_schedule_and_display(tmp_path, monkeypatch):
    cfg = settings({"us_pipeline": {"virtual_portfolios": {"e53_enabled": True, "p2_p4_enabled": True}}})
    monkeypatch.setattr(live, "settings", lambda: cfg)
    monkeypatch.setattr("ihm.services.pilot_performance.BASE", tmp_path)
    monkeypatch.setattr("ihm.components.pilot_performance.settings", live.settings)
    app = AppTest.from_string(
        "from ihm.components.pilot_performance import render_pilot_performance\nrender_pilot_performance()"
    ).run(timeout=25)
    assert not app.exception and any(TRACKED["E53"] in info.value for info in app.info)
    monkeypatch.setattr(pilot, "SqlIntradaySource", lambda *a, **kw: lambda *x: pd.DataFrame())
    monkeypatch.setattr(pilot, "dividends", lambda *a: [])
    db = SimpleNamespace(connect=lambda: nullcontext(None))

    def bars(conn, labels, start, end):
        f = pd.MultiIndex.from_product([pd.bdate_range(start, end), labels], names=["date", "symbol"]).to_frame(
            index=False
        )
        return f.assign(open=100.0, close=100.0, low=99.0, high=101.0)

    def hybrid(engine, root, day, slate):
        return slate.assign(ev=0.1), {s: {"score": 0.0} for s in slate.symbol}, {"batch": e53.PREVIOUS}

    monkeypatch.setattr(pilot, "daily_bars", bars)
    monkeypatch.setattr(e53, "hybrid_scores", hybrid)
    cal = pilot.get_market_calendar("US_EQ", allow_us_weekday_fallback=False)
    grid = [s for s in cal.sessions(date(2026, 12, 22), date(2027, 2, 1)) if s.is_open]
    for i in [0, 1, 5, 11, 15, 16]:
        session = grid[i]
        day = session.session_date
        folder = tmp_path / str(day)
        folder.mkdir()
        slate = pd.DataFrame(
            {
                "symbol": ["A"],
                "oracle_rank": [1],
                "long_probability": [0.7],
                "fold_start": ["2026-01-01"],
                "long_model_sha256": ["abc"],
            }
        )
        slate.to_parquet(folder / "selection.parquet")
        source = {
            "entry": str(grid[i + 1].session_date),
            "inputs": {
                "batch": e53.ACTIVE,
                "protocol_sha256": e53.PROTOCOL,
                "candidates": slate.assign(rank=1).to_json(orient="records"),
            },
        }
        receipt = (day, [], {"sha256": "b29", "data": source}, "hash")
        monkeypatch.setattr(live.e28, "selection", lambda *a, receipt=receipt: receipt)
        args = (db, folder, folder, "E53")
        stamp = session.close_at_utc + timedelta(minutes=1)
        if i == 0:
            with pytest.raises(ValueError, match="ouverture"):
                live.publish(*args, now=session.open_at_utc)
            source["inputs"]["batch"] = e53.PREVIOUS
            with pytest.raises(ValueError, match="E49"):
                live.publish(*args, now=stamp)
            source["inputs"]["batch"] = e53.ACTIVE
        record = live.publish(*args, now=stamp)
        assert live.publish(*args) == record
        data = record["data"]
        assert data["index"] == i
        parts = [p for p in data["sleeves"] if p]
        assert len(parts) == 1 + i // 5
        assert data["state"]["nav"] == pytest.approx(sum(p["state"]["nav"] for p in parts) + (4 - len(parts)) * 25000)
        assert parts[0]["index"] == i
        if i == 11:
            assert parts[2]["index"] == 0 and not parts[2]["state"]["held"]
        if i == 1:
            assert data["state"]["held"]["P1 · A"]["qty"] == 37
        with pytest.raises(ValueError, match="virtuel"):
            pilot._paper_weights(data, "P2-P4")
    assert len(data["state"]["held"]) >= 2
    assert len(load_pilot_history(journal(tmp_path, "E53", 100000))[0]) == 6
    app.run(timeout=25)
    assert not app.exception
    assert len(app.dataframe[0].value) == 4
    assert TRACKED["E53"] in app.get("plotly_chart")[0].proto.spec
