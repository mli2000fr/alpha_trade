from contextlib import nullcontext
from datetime import date, timedelta
from hashlib import sha256
from types import SimpleNamespace

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from common.virtual_portfolios import E80, journal, settings
from ihm.services import pilot_performance as performance
from service.paper_reset.files import plan
from service.q051_paper import e74, e80, pilot, virtual_p2
from service.q051_paper import virtual_followups as live


def test_settings_and_quarantine(tmp_path):
    with pytest.raises(ValueError, match="e80_enabled"):
        settings({"us_pipeline": {"virtual_portfolios": {"e80_enabled": 1}}})
    assert not settings({}).followups
    paths = {journal(tmp_path / "q051_paper", mode, 100000) for mode in E80}
    assert len(paths) == 1
    path = paths.pop()
    path.mkdir(parents=True)
    assert path.relative_to(tmp_path) in plan(tmp_path, set(), True)[0]
    assert path.relative_to(tmp_path) not in plan(tmp_path, set(), False)[0]


def test_archive_ui():
    app = AppTest.from_string("from ihm.components.e74_comparison import render\nrender(include_e80=True)").run(
        timeout=30
    )
    assert not app.exception and not app.warning
    assert app.dataframe[0].value["Capital final ($)"].tolist()[-2:] == [103264.53, 104738.48]
    assert set(E80.values()) <= set(app.multiselect[0].value)


def test_publication_and_page(tmp_path, monkeypatch):
    cfg = settings({"us_pipeline": {"virtual_portfolios": {"p2_p4_enabled": True, "e80_enabled": True}}})
    assert cfg.followups == tuple(E80)
    monkeypatch.setattr(live, "settings", lambda: cfg)
    monkeypatch.setattr(performance, "BASE", tmp_path)
    monkeypatch.setattr("ihm.components.pilot_performance.settings", live.settings)
    app = AppTest.from_string(
        "from ihm.components.pilot_performance import render_pilot_performance\nrender_pilot_performance()"
    ).run(timeout=30)
    assert not app.exception and all(any(label in note.value for note in app.info) for label in E80.values())
    (tmp_path / "protocol.json").write_bytes(b"test")
    monkeypatch.setattr(e74, "PROTOCOL", sha256(b"test").hexdigest())
    monkeypatch.setattr(pilot, "weights_file", lambda *a: "ev")
    monkeypatch.setattr(virtual_p2, "resolve_model", lambda *a: (None, "p2"))
    monkeypatch.setattr(virtual_p2, "predict", lambda x, *a, **kw: {s: {"score": 0.0} for s in x.symbol})
    monkeypatch.setattr(pilot, "rescore", lambda e, r, b, x, *a, **kw: x.assign(ev=0.1))
    monkeypatch.setattr(pilot, "SqlIntradaySource", lambda *a, **kw: lambda *b: pd.DataFrame())
    monkeypatch.setattr(pilot, "dividends", lambda *a: [])

    def bars(conn, labels, start, end):
        idx = pd.MultiIndex.from_product([pd.bdate_range(start, end), labels], names=["date", "symbol"])
        return idx.to_frame(index=False).assign(open=100.0, close=100.0, low=99.0, high=101.0)

    monkeypatch.setattr(pilot, "daily_bars", bars)
    monkeypatch.setattr(e80, "observe", lambda *args: ([0.8] + [0.4] * 178, {}))
    db = SimpleNamespace(connect=lambda: nullcontext(None))
    cal = pilot.get_market_calendar("US_EQ", allow_us_weekday_fallback=False)
    grid = [s for s in cal.sessions(date(2026, 12, 1), date(2026, 12, 23)) if s.is_open]
    for i in [0, 1, 2, 4, 5]:
        day = grid[i].session_date
        folder = tmp_path / str(day)
        folder.mkdir()
        slate = pd.DataFrame(
            {
                "date": pd.Timestamp(day),
                "symbol": [f"S{j}" for j in range(179)],
                "oracle_rank": range(1, 180),
                "long_rank": range(1, 180),
                "long_probability": [0.7] + [0.4] * 178,
                "long_auc": 0.61,
                "long_auc_available_date": "2025-12-24",
                "fold_start": "2026-01-01",
                "long_model_sha256": "a",
            }
        )
        path = folder / "selection.parquet"
        slate.to_parquet(path)
        source = {
            "inputs": {"batch": e74.ACTIVE, "protocol_sha256": e74.PROTOCOL, "ev_sha256": "ev", "p2_sha256": "p2"},
            "entry": str(grid[i + 1].session_date),
        }
        receipt = (day, [], {"sha256": "day", "data": source}, sha256(path.read_bytes()).hexdigest())
        monkeypatch.setattr(live.e28, "selection", lambda *a, receipt=receipt: receipt)
        args = (db, folder, tmp_path)
        stamp = grid[i].close_at_utc + timedelta(minutes=1)
        if i == 0:
            with pytest.raises(ValueError, match="ouverture"):
                live.publish(*args, "E80-C", now=grid[i].open_at_utc)
            source["inputs"]["batch"] = "old"
            with pytest.raises(ValueError, match="E49"):
                live.publish(*args, "E80-C", now=stamp)
            source["inputs"]["batch"] = e74.ACTIVE
        record = live.publish(*args, "E80-C", now=stamp)
        assert live.publish(*args, "E80-D") == record
        assert set(record["data"]["books"]) == set(E80)
        for book in record["data"]["books"].values():
            assert book["index"] == i and book["slate"] == ["S0"]
            if i == 0:
                assert book["state"]["nav"] == 100000 and book["targets"][0]["symbol"] == "S0"
            else:
                assert "S0" in book["state"]["held"]
        if i == 0:
            app.run(timeout=30)
            assert not app.exception and not app.warning
    shared = performance.common_period(performance.load_e80(cfg.capital))
    assert len(shared) == 2 and all(len(h) == 5 for h, _ in shared.values())
    app.run(timeout=30)
    assert not app.exception and len(app.warning) == 2
    assert all("1 séance(s) sans valorisation" in note.value for note in app.warning)
    assert all(label in app.get("plotly_chart")[0].proto.spec for label in E80.values())


def test_maturity_and_gaps():
    days = pd.bdate_range("2026-01-01", periods=100).date
    pool = pd.DataFrame({"symbol": ["a", "b"], "oracle_rank": [1, 2], "long_probability": [0.8, 0.4]})
    memory = {}
    for i in range(72, 93):
        plans, memory = e80.select(pool, 1, days[:i], memory, [0.2, 0.9], {"a": 0, "b": 1})
        assert memory["weight"] == (0.5 if i < 92 else 0.8)
        assert len(memory["pending"]) <= 11
    assert plans["D"].symbol.tolist() == ["b"]
    _, memory = e80.select(pool, 1, days[0:100], memory, [0.2, 0.9], {})
    assert len(memory["pending"]) == 4
    assert len(memory["advantages"]) == 10


def test_model_file():
    frame = pd.DataFrame(0.0, index=[0], columns=e80.BASE + e80.LOCAL)
    assert 0 < e80.predict(frame)[0] < 1
