"""No published selections or broker access. Isolated step 10 journals only."""

from contextlib import nullcontext
from datetime import date, timedelta
from types import SimpleNamespace

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from common.virtual_portfolios import TRACKED, journal, settings
from service.paper_reset.files import plan
from service.q051_paper import e55, pilot
from service.q051_paper import virtual_followups as live


def test_vote_weights_ranking_and_decay():
    def guide(names, factor):
        return {
            "ranking": names,
            "targets": [{"symbol": s, "weight": 0.2, "close": 100.0, "coeff": {"P2": 0.75}} for s in names],
            "decay": dict.fromkeys(names, factor),
        }

    guides = [guide(["X", "A", "B"], 1.0), guide(["A", "B"], 1.0), guide(["A", "B"], 0.5), guide(["B"], 0.5)]
    decisions, targets, ranking = e55.decisions_for(guides)
    assert ranking == ["B", "A", "X"] and decisions["X"]["factor"] == 0
    assert [t["weight"] for t in targets] == pytest.approx([0.1125, 0.0625])
    assert decisions["A"]["pilots"] == [1, 2, 3]
    assert e55.decisions_for([None] * 4) == ({}, [], [])


def test_virtual_only(tmp_path):
    with pytest.raises(ValueError, match="e55_enabled"):
        settings({"us_pipeline": {"virtual_portfolios": {"e55_enabled": 1}}})
    folder = journal(tmp_path / "q051_paper", "E55", 100000)
    folder.mkdir(parents=True)
    assert folder.relative_to(tmp_path) in plan(tmp_path, set(), True)[0]
    assert folder.relative_to(tmp_path) not in plan(tmp_path, set(), False)[0]


def test_virtual_journal_and_ui(tmp_path, monkeypatch):
    cfg = settings(
        {"us_pipeline": {"virtual_portfolios": {"p2_p4_enabled": True, "e55_enabled": True, "e56_enabled": True}}}
    )
    monkeypatch.setattr(live, "settings", lambda: cfg)
    monkeypatch.setattr("ihm.services.pilot_performance.BASE", tmp_path)
    monkeypatch.setattr("ihm.components.pilot_performance.settings", live.settings)
    app = AppTest.from_string(
        "from ihm.components.pilot_performance import render_pilot_performance\nrender_pilot_performance()"
    ).run(timeout=30)
    assert not app.exception and any(TRACKED["E55"] in i.value for i in app.info)
    assert any(TRACKED["E56"] in i.value for i in app.info)
    db = SimpleNamespace(connect=lambda: nullcontext(None))
    monkeypatch.setattr(pilot, "SqlIntradaySource", lambda *a, **kw: lambda *b: pd.DataFrame())
    monkeypatch.setattr(pilot, "dividends", lambda *a: [])

    def bars(conn, labels, start, end):
        idx = pd.MultiIndex.from_product([pd.bdate_range(start, end), labels], names=["date", "symbol"])
        return idx.to_frame(index=False).assign(open=100.0, close=100.0, low=99.0, high=101.0)

    monkeypatch.setattr(pilot, "daily_bars", bars)
    calendar = pilot.get_market_calendar("US_EQ", allow_us_weekday_fallback=False)
    grid = [s for s in calendar.sessions(date(2026, 12, 22), date(2027, 2, 1)) if s.is_open]
    (tmp_path / "p2-signals-v1").mkdir()
    for i in range(17):
        session = grid[i]
        day = session.session_date
        entry = str(grid[i + 1].session_date)
        folder = tmp_path / str(day)
        folder.mkdir()
        names = ["A"] if i == 10 else ["B"] if i == 15 else []
        slate = pd.DataFrame(
            {
                "symbol": names,
                "oracle_rank": 1,
                "long_probability": 0.7,
                "long_model_sha256": "abc",
                "fold_start": "2026-01-01",
            }
        )
        slate.to_parquet(folder / "selection.parquet")
        contract = {
            "batch": e55.ACTIVE,
            "protocol_sha256": e55.PROTOCOL,
            "ev_sha256": "ev",
            "p2_sha256": "p2",
            "candidates": slate.assign(rank=1).to_json(orient="records"),
        }
        rec = pilot.publish(
            tmp_path / "p2-signals-v1" / f"{day}.json",
            {
                "version": 1,
                "day": str(day),
                "entry": entry,
                "inputs": contract,
                "excluded": {},
                "expected_value": dict.fromkeys(names, 0.1),
                "p2_scores": {s: {"score": 0.0} for s in names},
            },
        )
        src = {"entry": entry, "inputs": dict(**contract, source_sha256=rec["sha256"]), "targets": []}
        receipt = (day, names, {"sha256": "b29", "data": src}, "selection")
        monkeypatch.setattr(live.e28, "selection", lambda *a, receipt=receipt: receipt)
        args = (db, folder, folder, "E55")
        stamp = session.close_at_utc + timedelta(minutes=1)
        if i == 0:
            with pytest.raises(ValueError, match="ouverture"):
                live.publish(*args, now=session.open_at_utc)
            src["inputs"]["source_sha256"] = "bad"
            with pytest.raises(ValueError, match="incompatible"):
                live.publish(*args, now=stamp)
            src["inputs"]["source_sha256"] = rec["sha256"]
        result = live.publish(*args, now=stamp)
        assert live.publish(*args) == result
        shared = live.publish(*args[:3], "E56", now=stamp)
        assert live.publish(*args[:3], "E56") == shared
        follower = shared["data"]
        assert "guides" not in follower and follower["inputs"]["e55_sha256"] == result["sha256"]
        assert follower["active_guides"] == 1 + i // 5
        with pytest.raises(ValueError, match="virtuel"):
            pilot._paper_weights(follower, "P2-P4")
        row = result["data"]
        assert row["index"] == i and sum(bool(g) for g in row["guides"]) == 1 + i // 5
        with pytest.raises(ValueError, match="virtuel"):
            pilot._paper_weights(row, "P2-P4")
        if i <= 10:
            assert row["state"]["nav"] == 100000 and not row["state"]["held"]
        if i == 10:
            assert row["targets"][0]["weight"] == pytest.approx(0.075)
            assert follower["targets"][0]["weight"] == pytest.approx(0.0375)
            assert follower["agreement"]["current"] is None
        if i == 11:
            assert row["state"]["held"]["A"]["qty"] == 75
            assert follower["state"]["held"]["A"]["qty"] == 37
        if i == 15:
            assert row["targets"][0]["weight"] == pytest.approx(0.15)
            assert follower["targets"][0]["weight"] == pytest.approx(0.075)
            assert follower["agreement"]["current"] == 1
            app.run(timeout=30)
            assert not app.exception and not app.warning
            assert sum(t.value["Votes"].tolist() == [4] for t in app.dataframe if "Votes" in t.value) == 2
            assert TRACKED["E55"] in app.get("plotly_chart")[0].proto.spec
            assert TRACKED["E56"] in app.get("plotly_chart")[0].proto.spec
        if i == 16:
            assert row["state"]["held"]["B"]["qty"] in (149, 150)
