"""Prospective sizing, independent E37 priority and UI, without a broker."""

import json
from contextlib import nullcontext
from datetime import UTC, date, datetime
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from common.virtual_portfolios import FOLLOWUPS, journal, pair_directory, settings
from ihm.services.pilot_performance import common_period, load_pilot_history
from service.q051_paper import e28, e33, e37, pilot
from service.q051_paper import virtual_followups as live


def test_e33_all_archived_proposals():
    archive = Path("doc/backtesting/us_e33_ventes_marges_20261226/decisions.csv")
    df = pd.read_csv(archive, float_precision="round_trip")
    assert len(df) == 860 and df.rising.sum() == 161
    for row in df.itertuples():
        cap = (
            e33.cap(
                [row.growth_lag2, row.growth_lag1, row.growth], [row.op_change_lag2, row.op_change_lag1, row.op_change]
            )
            if row.rising
            else 1
        )
        assert min(cap, row.E26) == row.trajectory


def test_e33_preserves_stronger_e26_cut_and_falls_back(monkeypatch):
    x = np.arange(100.0, 161.0).reshape(-1, 1)
    dates = pd.bdate_range(end="2026-12-24", periods=61)
    bars = pd.DataFrame({"symbol": "A", "date": dates, "volume": 100, "data_source": "sip"})
    prices = SimpleNamespace(cols={"A": 0}, open=x, close=x, split=np.ones_like(x), dates=dates)
    monkeypatch.setattr(e33.e28_scores, "sec_index", lambda: None)
    monkeypatch.setattr(
        e33.e28_scores,
        "filing",
        lambda *a, **kw: {"reason": "SCORED", "growth": [0.12, 0.10, 0.08], "op_change": [1, 1, 1]},
    )
    for factor, expected in [(1, 0.5), (0.25, 0.25)]:
        result = e33.evaluate(dates[-1].date(), ["A"], prices, bars, {"A": {"factor": factor}})
        assert result["A"]["factor"] == expected
    result = e33.evaluate(dates[-1].date(), ["A"], prices, bars.iloc[1:], {"A": {"factor": 0.75}})
    assert result["A"]["factor"] == 0.75 and result["A"]["reason"] == "PRICE_HISTORY"


def test_e37_same_gates_and_rank_as_replay():
    from scripts.research.us_e19_portfolio import order

    assert e37.percentile([0.7] * 20) is None
    assert e37.percentile([0.7] * 21) == 0.5
    assert e37.percentile([0.9] * 10 + [0.4] * 126 + [0.7]) == 1
    assert e37.percentile([0.7] * 29 + [np.nan, 0.5]) is None
    names = list("ABCDEFG")
    scores = {"A": 0.2, "B": 0.95, "C": None, "D": 0.9, "E": 0.95, "F": 0.01, "G": 0.75}
    ranks = (pd.Series(scores).dropna().rank(ascending=False) - 1).to_dict()
    assert e37.prioritize(names, scores) == order(names, ranks)
    assert e37.prioritize(names, scores)[2] == "C"
    assert e37.prioritize(names, {}) == names


@pytest.fixture
def accounts(tmp_path, monkeypatch):
    cfg = settings(
        {
            "us_pipeline": {
                "virtual_portfolios": {
                    "p2_p4_enabled": True,
                    "e33_enabled": True,
                    "e37_enabled": True,
                    "e42_enabled": True,
                    "e43_enabled": True,
                }
            }
        }
    )
    monkeypatch.setattr(live, "settings", lambda: cfg)
    monkeypatch.setattr(pilot, "SqlIntradaySource", lambda *a, **kw: lambda *x: pd.DataFrame())
    monkeypatch.setattr(pilot, "dividends", lambda *a: [])
    monkeypatch.setattr(
        e33,
        "evaluate",
        lambda day, names, *args: {s: {"factor": 0.5, "cap": 0.5, "e26": 1.0, "reason": "SCORED"} for s in names},
    )
    monkeypatch.setattr(
        e37,
        "evaluate",
        lambda engine, root, scored, *args: {
            s: {"score": 0.6, "observations": 50, "percentile": 0.7, "reason": "SCORED"} for s in scored.symbol
        },
    )

    def risk(engine, root, folder, day, source, inputs, guard):
        size = 0.75 if inputs["mode"] == "E42" else 1.0
        return (
            {t["symbol"]: {"risk": 0.5, "available": 40, "factor": size} for t in source["targets"]},
            {"model": {"quarter": "2026Q4", "training": 100}, "risk_sha256": "shared"},
        )

    monkeypatch.setattr(live.e42, "evaluate", risk)

    def bars(conn, labels, start, end):
        x = pd.MultiIndex.from_product([pd.bdate_range(start, end), labels], names=["date", "symbol"]).to_frame(
            index=False
        )
        x = x.assign(open=100.0, close=100.0, high=101.0, low=99.0)
        x.loc[x.symbol.eq("A") & x.date.eq("2026-12-24"), "low"] = 94.0
        return x

    monkeypatch.setattr(pilot, "daily_bars", bars)
    db = SimpleNamespace(connect=lambda: nullcontext(None))
    for directory in ("p2-signals-v1", pair_directory(cfg.capital)):
        (tmp_path / directory).mkdir()

    def prepare(d, entry):
        day = date(2026, 12, d)
        folder = tmp_path / f"run{d}"
        folder.mkdir()
        (folder / "selection.json").write_text("{}")
        names = ["A"] if d == 22 else []
        pd.DataFrame(
            {
                "symbol": names,
                "oracle_rank": 1,
                "long_probability": 0.6,
                "fold_start": "2026-01-01",
                "long_model_sha256": "abcd",
            }
        ).to_parquet(folder / "selection.parquet")
        p2 = pilot.publish(
            tmp_path / "p2-signals-v1" / f"{day}.json",
            {
                "version": 1,
                "day": str(day),
                "state": pilot.snapshot(pilot.restore()),
                "index": 0,
                "history": [],
                "p2_scores": {s: {"score": 0.0} for s in names},
                "expected_value": dict.fromkeys(names, 0.5),
            },
        )
        src = {
            "sha256": str(day),
            "data": {
                "entry": f"2026-12-{entry}",
                "parent": None,
                "index": d - 22,
                "inputs": {
                    "batch": "test",
                    "source_sha256": p2["sha256"],
                    "candidates": json.dumps(
                        [{"symbol": s, "rank": 1, "oracle_rank": 1, "long_probability": 0.6} for s in names]
                    ),
                },
                "ranking": names,
                "targets": [{"symbol": s, "weight": 0.2, "close": 100.0} for s in names],
            },
        }
        pilot.publish(
            tmp_path / pair_directory(cfg.capital) / f"{day}.json",
            {
                "version": 1,
                "day": str(day),
                "inputs": {"capital": cfg.capital, "source_sha256": str(day)},
                "decisions": {},
            },
        )
        monkeypatch.setattr(e28, "selection", lambda *args: (day, names, src, "selection"))
        return db, folder, folder

    return prepare


def test_virtual_lifecycle_and_display(accounts, monkeypatch, tmp_path):
    for d, entry in [(22, 23), (23, 24), (24, 28)]:
        args = accounts(d, entry)
        for mode in FOLLOWUPS:
            with pytest.raises(ValueError, match="ouverture"):
                live.publish(*args, mode, now=datetime(2026, 12, d, 12, tzinfo=UTC))
            record = live.publish(*args, mode, now=datetime(2026, 12, d, 22, tzinfo=UTC))
            assert record == live.publish(*args, mode)
            data = record["data"]
            with pytest.raises(ValueError, match="virtuel"):
                pilot._paper_weights(data, "P2-P4")
            if d == 22:
                # The independent P2 pilot uses 75% of 20% during its first 60 purchases.
                expected = {"E33": 0.1, "E37": 0.15, "E42": 0.15, "E43": 0.2}
                assert data["targets"][0]["weight"] == pytest.approx(expected[mode])
            elif d == 23:
                assert data["state"]["held"]["A"]["qty"] == {"E33": 100, "E37": 150, "E42": 150, "E43": 200}[mode]
            else:
                assert data["transactions"][0]["reason"].startswith("STOP")
    books = common_period({m: load_pilot_history(journal(tmp_path, m, 100000)) for m in FOLLOWUPS})
    assert books["E33"][0].nav.iloc[-1] > books["E37"][0].nav.iloc[-1]
    assert books["E42"][0].nav.iloc[-1] > books["E43"][0].nav.iloc[-1]
    monkeypatch.setattr("ihm.services.pilot_performance.BASE", tmp_path)
    monkeypatch.setattr("ihm.components.pilot_performance.settings", live.settings)
    app = AppTest.from_string(
        "from ihm.components.pilot_performance import render_pilot_performance\nrender_pilot_performance()"
    ).run(timeout=20)
    assert not app.exception and not app.warning
    assert app.dataframe[0].value["Portefeuille"].tolist() == list(FOLLOWUPS.values())
    assert len(json.loads(app.get("plotly_chart")[0].proto.spec)["data"]) == 8


def test_independent_failures(monkeypatch, accounts):
    calls = []

    def record(*args):
        calls.append(args[-1])
        if calls[-1] == "E33":
            raise ValueError("unavailable")
        return {"data": {"day": "today", "targets": []}}

    monkeypatch.setattr(live, "publish", record)
    live.observe(*accounts(22, 23))
    assert calls == list(FOLLOWUPS)


def test_dialog_comparison():
    app = AppTest.from_string(
        "from ihm.components.winner_profile_comparison import show_reference_comparison\nshow_reference_comparison()"
    ).run(timeout=30)
    app.button(key="bt_e33_e37").click().run(timeout=30)
    assert not app.exception
    assert app.dataframe[0].value["Capital final ($)"].tolist() == [15160.96, 17169.14, 17982.71, 16619.33]
    app.button(key="bt_e42_e43").click().run(timeout=30)
    assert not app.exception
    assert app.dataframe[0].value["Capital final ($)"].tolist() == [15160.96, 16515.72, 16718.61]


@pytest.mark.parametrize("mode", list(FOLLOWUPS))
def test_virtual_reset_only(tmp_path, mode):
    from service.paper_reset.files import plan

    for capital in (4000, 100000):
        folder = journal(tmp_path / "q051_paper", mode, capital)
        folder.mkdir(parents=True)
        assert folder.relative_to(tmp_path) not in plan(tmp_path, set(), False)[0]
        assert folder.relative_to(tmp_path) in plan(tmp_path, set(), True)[0]
