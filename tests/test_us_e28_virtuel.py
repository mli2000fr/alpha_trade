"""E28 uses simulated books and can never submit an order."""

import json
from contextlib import nullcontext
from datetime import UTC, date, datetime
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from common.virtual_portfolios import DEFAULT_CAPITAL, VirtualPortfolios, journal, pair_directory
from ihm.services.pilot_performance import load_e28
from service.q051_paper import e28, pilot
from service.q051_paper import e28_scores as sc


def test_frozen_scores_and_ranks_match_replay():
    root = sc.ROOT / "artifacts/research"
    archived = root / "us_e26_trimestres/20261226-v1/scores.parquet"
    if not archived.is_file():
        pytest.skip("E26 local replay unavailable")
    v = pd.read_parquet(archived)
    z = v[v.ready & v.date.eq(pd.Timestamp("2026-09-30"))]
    cols = ["date", "symbol"]
    x = pd.read_parquet(root / "us_e25_fondamentaux/20261226-v1/scores.parquet", columns=cols + sc.FEATURES)
    z = z.assign(matched_score=z.matched_rebound + z.matched_large - z.matched_stop3)
    joined = z[cols + ["matched_rank", "matched_score"]].merge(x, on=cols, validate="1:1")
    assert len(joined) == len(z) > 8
    scored = sc.predict(joined)
    np.testing.assert_array_equal(scored["rank"], joined.matched_rank)
    np.testing.assert_allclose(scored.score, joined.matched_score, rtol=0, atol=1e-12)


def test_missing_features_and_model_failure(tmp_path, monkeypatch):
    x = pd.DataFrame([[0.01, 0.1, 0.005, 0, 20]] * 8, columns=sc.FEATURES)
    assert sc.predict(x).factor.eq(1).all()
    monkeypatch.setattr(sc, "ARCHIVE", tmp_path)
    (tmp_path / "2026_matched_rebound.txt").write_bytes(b"wrong")
    with pytest.raises(ValueError, match="modifié"):
        sc.predict(x)


def test_correction_window_and_split():
    c = np.ones((61, 1)) * 100
    z = SimpleNamespace(close=c, open=c.copy(), cols={"A": 0}, split=np.ones_like(c))
    z.close[-1] = 48
    z.open[-1] = 50
    z.split[-1] = 2
    assert sc.correction(z, "A") == pytest.approx(-0.04)
    z.close[-8] = np.nan
    assert sc.correction(z, "A") is None


def test_price_history_survives_old_feed_change_but_not_recent_change(tmp_path, monkeypatch):
    monkeypatch.setattr(sc, "CACHE", tmp_path)
    (tmp_path / "company_tickers.json").write_text("{}")
    dates = pd.bdate_range(end="2026-12-24", periods=61)
    c = np.full((61, 1), 100.0)
    c[-1] = 95.0
    prices = SimpleNamespace(dates=dates, close=c, open=c, split=np.ones_like(c), cols={"A": 0})
    bars = pd.DataFrame({"date": dates, "volume": 20, "symbol": "A", "data_source": ["old"] * 13 + ["new"] * 48})
    assert sc.evaluate(dates[-1].date(), ["A"], prices, bars)["A"]["reason"] == "NO_CIK"
    bars.loc[40, "data_source"] = "old"
    rec = sc.evaluate(dates[-1].date(), ["A"], prices, bars)["A"]
    assert rec["reason"] == "PRICE_HISTORY" and rec["factor"] == 1.0


def pair_fixture(tmp_path, monkeypatch):
    day = date(2026, 12, 22)
    folder = tmp_path / "run"
    folder.mkdir()
    src = {
        "sha256": "abc",
        "data": {
            "inputs": {"batch": "test"},
            "entry": "2026-12-23",
            "targets": [{"symbol": "A", "weight": 0.2, "close": 100.0}],
        },
    }
    monkeypatch.setattr(e28, "settings", lambda: SimpleNamespace(enabled=["P2-P4"], capital=100000.0))
    monkeypatch.setattr(e28, "selection", lambda folder, capital: (day, ["A"], src, "selection"))
    monkeypatch.setattr(sc, "evaluate", lambda *a: {"A": {"reason": "SCORED", "rank": 0.1, "factor": 0.25}})

    def bars(conn, labels, start, end):
        x = pd.MultiIndex.from_product([pd.bdate_range(start, end), labels], names=["date", "symbol"]).to_frame(
            index=False
        )
        return x.assign(open=100.0, close=100.0, high=101.0, low=99.0)

    monkeypatch.setattr(pilot, "daily_bars", bars)
    db = SimpleNamespace(connect=lambda: nullcontext(None))
    return db, folder, src


def test_publish_both_atomic_idempotent_and_nontradable(tmp_path, monkeypatch):
    db, folder, src = pair_fixture(tmp_path, monkeypatch)
    with pytest.raises(ValueError, match="ouverture"):
        e28.publish_pair(db, folder, now=datetime(2026, 12, 23, 16, tzinfo=UTC))
    record = e28.publish_pair(db, folder, now=datetime(2026, 12, 22, 22, tzinfo=UTC))
    assert record == e28.publish_pair(db, folder)
    pair, decisions, latest, summary = load_e28(tmp_path / pair_directory(DEFAULT_CAPITAL), capital=DEFAULT_CAPITAL)
    assert len(pair) == 2 and len(decisions) == 1 and summary == (0, 0.0, 0.0)
    assert all(f.nav.tolist() == [100000.0] for f, _ in pair.values())
    assert decisions.iloc[0]["Poids B29 (%)"] == 20
    assert decisions.iloc[0]["Poids E26 (%)"] == 5
    assert src["data"]["targets"][0]["weight"] == 0.2
    for book in latest["books"].values():
        with pytest.raises(ValueError, match="virtuel"):
            pilot._paper_weights(book, "P2-P4")
    src["sha256"] = "changed"
    with pytest.raises(ValueError, match="figée"):
        e28.publish_pair(db, folder)
    assert len(list((tmp_path / pair_directory(DEFAULT_CAPITAL)).glob("*.json"))) == 1


def test_next_open_and_stop_use_frozen_amounts(tmp_path, monkeypatch):
    db, folder, src = pair_fixture(tmp_path, monkeypatch)
    monkeypatch.setattr(pilot, "SqlIntradaySource", lambda *args, **kw: lambda *x: pd.DataFrame())
    monkeypatch.setattr(pilot, "dividends", lambda *args: [])
    daily = pilot.daily_bars

    def bars(*args):
        x = daily(*args)
        x.loc[x.symbol.eq("A") & x.date.eq("2026-12-24"), "low"] = 94.0
        return x

    monkeypatch.setattr(pilot, "daily_bars", bars)
    first = e28.publish_pair(db, folder, now=datetime(2026, 12, 22, 22, tzinfo=UTC))
    assert all(not b["transactions"] for b in first["data"]["books"].values())
    for day, entry in [(23, 24), (24, 28)]:
        src["data"].update(entry=f"2026-12-{entry}", targets=[])
        monkeypatch.setattr(
            e28, "selection", lambda folder, capital, day=day: (date(2026, 12, day), ["A"], src, "test")
        )
        row = e28.publish_pair(db, folder, now=datetime(2026, 12, day, 22, tzinfo=UTC))["data"]
        b, e = row["books"].values()
        if day == 23:
            assert b["transactions"][0]["qty"] > e["transactions"][0]["qty"] > 0
            assert b["transactions"][0]["price"] == e["transactions"][0]["price"] == 100
        else:
            assert all(x["transactions"][0]["reason"].startswith("STOP") for x in (b, e))
            assert b["state"]["nav"] < e["state"]["nav"] < 100000
    pair, _, _, (closed, avoided, sacrificed) = load_e28(tmp_path / pair_directory(DEFAULT_CAPITAL), capital=DEFAULT_CAPITAL)
    assert closed == 1 and avoided > 0 and sacrificed == 0
    assert all(len(frame) == 3 for frame, _ in pair.values())


def test_pair_dashboard(tmp_path, monkeypatch):
    db, folder, _ = pair_fixture(tmp_path, monkeypatch)
    record = e28.publish_pair(db, folder, now=datetime(2026, 12, 22, 22, tzinfo=UTC))
    source = journal(tmp_path, "P2-P4", DEFAULT_CAPITAL)
    source.mkdir()
    parent = None
    for i, nav in enumerate((100000, 95000)):
        day = f"2026-12-{21+i}"
        original = record["data"]["books"]["E28-B29"]
        row = dict(original, version=1, day=day, index=i, parent=parent, targets=[],
                   state=dict(original["state"], nav=nav, cash=nav))
        parent = pilot.publish(source / f"{day}.json", row)["sha256"]
    monkeypatch.setattr("ihm.services.pilot_performance.BASE", tmp_path)
    monkeypatch.setattr("ihm.components.pilot_performance.settings",
                        lambda: VirtualPortfolios(DEFAULT_CAPITAL, ("P2-P4",), True))
    app = AppTest.from_string("""
from ihm.components.pilot_performance import render_pilot_performance
render_pilot_performance()
""").run(timeout=20)
    assert not app.exception and not app.warning and not app.toggle
    table = app.dataframe[0].value
    assert table["Portefeuille"].tolist() == ["P2 brut + P4", *e28.LABELS.values()]
    assert table["Capital ($)"].tolist() == [95000, 100000, 100000]
    assert table["Rendement (%)"].eq(0).all() and table["Recul maximal (%)"].eq(0).all()
    assert len(app.metric) == 12 and len(app.get("download_button")) == 4
    traces = json.loads(app.get("plotly_chart")[0].proto.spec)["data"]
    assert [t["name"] for t in traces[::2]] == table["Portefeuille"].tolist()
    assert all(t["x"] == ["2026-12-22"] and t["y"] == [0] for t in traces)
    app.radio(key="paper_pilot_view").set_value("Capital ($)").run(timeout=20)
    assert not app.exception and not app.warning
    traces = json.loads(app.get("plotly_chart")[0].proto.spec)["data"]
    assert [t["y"][0] for t in traces[::2]] == [95000, 100000, 100000]


def test_popup_pair():
    app = AppTest.from_string("""
from ihm.components.winner_profile_comparison import show_reference_comparison
show_reference_comparison()
""").run(timeout=30)
    assert not app.exception
    app.button(key="bt_e28_pair").click().run(timeout=30)
    assert not app.exception
    traces = json.loads(app.get("plotly_chart")[0].proto.spec)["data"]
    assert [t["meta"] for t in traces] == list(e28.LABELS.values()) * 2
    assert app.dataframe[0].value["Capital final ($)"].tolist() == [15160.96, 17169.14]


@pytest.mark.parametrize("capital", [4000, DEFAULT_CAPITAL])
def test_virtual_reset_only(tmp_path, capital):
    from service.paper_reset.files import plan

    folder = tmp_path / "q051_paper" / pair_directory(capital)
    folder.mkdir(parents=True)
    assert folder.relative_to(tmp_path) not in plan(tmp_path, set(), False)[0]
    assert folder.relative_to(tmp_path) in plan(tmp_path, set(), True)[0]
