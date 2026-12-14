"""Forward and replay P4 use the previous B selection, including candidates without a fill."""

import json
from datetime import UTC, date, datetime
from unittest.mock import MagicMock

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from backtesting.winner_pilot_book import PilotSettings
from common.p4_signal_decay import evaluate
from common.q051_paper import PILOT_IDS, profile_scope
from common.virtual_portfolios import journal, settings
from ihm.components import pilot_performance as ui
from ihm.services.pilot_performance import load_pilot_history
from service.q051_paper import pilot, virtual_b


def slate(day, names):
    return pd.DataFrame(
        {
            "symbol": list(names),
            "rank": range(1, len(names) + 1),
            "oracle_rank": range(1, len(names) + 1),
            "long_probability": 0.8,
            "selected": True,
            "date": day,
            "fold_start": "2026-01-02",
            "long_model_sha256": "a" * 64,
        }
    )


def test_decay_requires_last_appearance_same_models_and_five_sessions():
    day = date(2026, 12, 7)
    a = slate(day, "A")
    initial, _ = evaluate(a, {}, 0, day, "x")
    b = a.assign(long_probability=0.6, oracle_rank=4)
    for frame, session, batch in [
        (b, 6, "x"),
        (b, 5, "y"),
        (b.assign(oracle_rank=1), 5, "x"),
        (b.assign(long_probability=0.8), 5, "x"),
        (b.assign(fold_start="2026-04-01"), 5, "x"),
        (b.assign(long_model_sha256="b" * 64), 5, "x"),
    ]:
        _, audit = evaluate(frame, initial, session, date(2026, 12, 14), batch)
        assert audit["A"]["p4_factor"] == 1
    updated, audit = evaluate(b, initial, 5, date(2026, 12, 14), "x")
    assert audit["A"]["p4_factor"] == 0.5
    _, audit = evaluate(b.assign(long_probability=0.7, oracle_rank=5), updated, 6, date(2026, 12, 15), "x")
    assert audit["A"]["p4_factor"] == 1
    with pytest.raises(ValueError, match="P4"):
        PilotSettings(sizing="P4", t3=False)


@pytest.mark.parametrize("paper", ["p1_a", "p4"])
def test_p4_forward_separate_and_reentrant(tmp_path, monkeypatch, paper):
    cfg = {"us_pipeline": {"virtual_portfolios": {"p4_enabled": True, "p1_a_enabled": True, "initial_capital": 4000}}}
    monkeypatch.setattr(virtual_b, "load_config", lambda: cfg)
    monkeypatch.setattr(ui, "settings", lambda: settings(cfg))
    monkeypatch.setattr(
        ui, "load_virtual_history", lambda mode, capital: load_pilot_history(journal(tmp_path, mode, capital))
    )
    (tmp_path / "protocol.json").write_text("{}")

    def bars(conn, names, start, end):
        return pd.DataFrame(
            [
                {
                    "symbol": s,
                    "date": d,
                    "open": 100.0,
                    "high": 100.0,
                    "close": 100.0,
                    "low": 94.0 if s == "A" and d.day == 8 else 100.0,
                }
                for s in names
                for d in pd.bdate_range(start, end)
            ]
        )

    monkeypatch.setattr(pilot, "daily_bars", bars)
    monkeypatch.setattr(pilot, "SqlIntradaySource", lambda *a, **kw: lambda *x: pd.DataFrame())
    monkeypatch.setattr(pilot, "dividends", lambda *a: [])
    monkeypatch.setattr(pilot, "weights_file", lambda *a: "ev")
    monkeypatch.setattr(pilot, "rescore", lambda e, r, b, c, *a: c.assign(ev=10 - c["rank"]))
    real = pilot.prepare

    def prepare(*args, **kwargs):
        return real(*args, now=datetime(2026, 12, args[5].day, 23, tzinfo=UTC), **kwargs)

    monkeypatch.setattr(pilot, "prepare", prepare)
    with profile_scope(PILOT_IDS[paper]):
        for d in [7, 8, 9]:
            day = date(2026, 12, d)
            frame = slate(day, "ABCDEF") if d == 7 else slate(day, "F").assign(oracle_rank=7, long_probability=0.6)
            args = (MagicMock(), tmp_path / "q051-test", frame, tmp_path, "batch", day)
            main = pilot.prepare(*args)
            assert pilot.prepare(*args) == main
            if paper == "p4":
                chosen = pilot.apply(frame, main, "P4")
                report = dict(trade_date=str(day), selected=chosen.loc[chosen.selected, "symbol"].tolist(),
                              pilot_sha256=main["sha256"], batch_id="batch",
                              protocol_sha256=main["data"]["inputs"]["protocol_sha256"])
                allowed = pilot.validate(args[1], report, chosen)
                if d == 8:
                    assert allowed["F"] == pytest.approx(main["data"]["targets"][0]["weight"] * .375)
                    altered = json.loads(json.dumps(main))
                    altered["data"]["targets"][0]["coeff"]["P4"] = .75
                    with pytest.raises(ValueError, match="Coefficient P4"):
                        pilot.apply(frame, altered, "P4")
                if d == 9:
                    assert main["data"]["state"]["held"]["F"]["qty"] > 100
            else:
                assert "p4_history" not in main["data"]
                with pytest.raises(ValueError, match="PAPER P4"):
                    pilot.apply(frame, main, "P4")
            virtual_b.observe(*args, set(frame.symbol), signals=main)
            file = journal(tmp_path, "P4", 4000) / f"{day}.json"
            p4 = pilot.read_record(file)
            data = p4["data"]
            p1 = pilot.read_record(journal(tmp_path, "P1-A", 4000) / file.name)["data"]
            virtual_b.observe(*args, set(frame.symbol), signals=main)
            assert pilot.read_record(file) == p4
            assert pilot.read_record(tmp_path / "pilot-v1" / file.name) == main
            with pytest.raises(ValueError, match="réservé"):
                pilot.apply(frame, p4, "P1-A")
            with pytest.raises(ValueError, match="réservé"):
                pilot.apply(frame, p4, "P4")
            if d == 7:
                assert data["state"]["nav"] == 4000 and not data["transactions"]
                assert "F" in data["p4_history"] and all(t["symbol"] != "F" for t in data["targets"])
            elif d == 8:
                (target,) = data["targets"]
                assert target["symbol"] == "F" and target["p4_previous_date"] == "2026-12-07"
                (baseline,) = p1["targets"]
                assert baseline["symbol"] == "F" and baseline["coefficient"] == 0.75
                assert target["coefficient"] == 0.375
                assert target["weight"] == pytest.approx(baseline["weight"] / 2)
            else:
                assert data["state"]["held"]["F"]["qty"] == 2
                assert p1["state"]["held"]["F"]["qty"] == 5
                assert data["state"]["held"]["B"]["qty"] == p1["state"]["held"]["B"]["qty"]
    app = AppTest.from_string(
        "from ihm.components.pilot_performance import render_pilot_performance\nrender_pilot_performance()"
    ).run(timeout=25)
    assert not app.exception
    traces = json.loads(app.get("plotly_chart")[0].proto.spec)["data"]
    assert [t["name"] for t in traces] == ["P1-A", "P1-A", ui.P4, ui.P4]
    assert len(app.get("download_button")) == 2
    # The independent mirror can also start without any enabled PAPER pilot or P1-A mirror.
    flags = cfg["us_pipeline"]["virtual_portfolios"]
    flags.update(p1_a_enabled=False, initial_capital=6000)
    virtual_b.observe(*args, set(frame.symbol))
    new_file = journal(tmp_path, "P4", 6000) / file.name
    assert pilot.read_record(new_file)["data"]["state"]["nav"] == 6000
    assert not journal(tmp_path, "P1-A", 6000).exists()
    flags.update(p4_enabled=False, initial_capital=7000)
    virtual_b.observe(*args, set(frame.symbol))
    assert not journal(tmp_path, "P4", 7000).exists()
