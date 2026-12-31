"""Validate all 32 E110 strategies against synthetic signed ledgers only."""

import json
from datetime import date, timedelta

import pytest
from streamlit.testing.v1 import AppTest

from common.virtual_portfolios import MIXED, MODES, TRACKED, VirtualPortfolios, journal
from ihm.components import e110_observation as ui
from service.q051_paper import e110, virtual_followups, virtual_reset
from service.q051_paper import e110_panel as panel
from service.q051_paper.pilot_journal import fingerprint

CFG = VirtualPortfolios(5000, tuple(MODES.values()), True, tuple(TRACKED))


def stage(base, i, parents, *, skip=None, wrong=None):
    day = str(date(2027, 1, 1) + timedelta(days=i))
    groups = panel.sources(base, CFG.capital)
    main = journal(base, "P2-P4", CFG.capital)
    pair = journal(base, "E98-B", CFG.capital)
    for folder in [main, *[p for p in groups if p not in (main, pair)], pair]:
        members = groups[folder]
        if skip in members:
            continue
        folder.mkdir(exist_ok=True)
        inputs = {
            "batch": "sample",
            "capital": 5000,
            "mode": members[0],
            "selection_sha256": "selection",
            "source_sha256": parents.get(main),
        }
        if folder == pair:
            inputs["e83_sha256"] = parents[journal(base, "E87-B", CFG.capital)]
        if "E114-A" in members:
            for mode in ("E33", "E113"):
                inputs[mode.lower() + "_sha256"] = parents[journal(base, mode, CFG.capital)]
        if wrong in members:
            inputs["source_sha256"] = "wrong"
        row = {
            "version": 1,
            "day": day,
            "entry": "next",
            "parent": parents.get(folder),
            "index": i,
            "inputs": inputs,
            "run_id": "test",
            "pilot_index": i,
        }
        books = {}
        for mode in members:
            book = {
                "day": day,
                "entry": "next",
                "index": i,
                "inputs": {**inputs, "mode": mode},
                "state": {"nav": 5000 + (i if mode == "E53" else 0)},
                "transactions": [],
                "settlements": [],
                "preparation": max(0, 20 - i) if mode in e110.MODES else max(0, 24 - i) if mode == "E113" else 0,
            }
            if mode == MIXED:
                book["state"]["mixed"] = {"closes": [[5000, 200 - i]]}
            if mode == "B":
                book["inputs"] = {"batch": "sample"}
            if mode == "E53":
                del book["settlements"]
                book["sleeves"] = [None, {"settlements": []}]
            if mode in ("E53", "E83-A") and i == 25:
                book["transactions"] = [
                    {"day": day, "reason": "OPEN", "symbol": "X", "qty": v, "price": 100} for v in (1, 2)
                ]
            if mode == "E53" and i == 26:
                book["transactions"] = [
                    {"day": day, "reason": "STOP", "symbol": "X", "qty": v, "price": 100, "pnl": p}
                    for v, p in [(1, -5), (2, 20)]
                ]
            books[mode] = book
        if len(books) > 1:
            row["books"] = books
        else:
            row.update(books[members[0]])
        parents[folder] = fingerprint(row)
        (folder / f"{day}.json").write_text(json.dumps({"data": row, "sha256": parents[folder]}))
    return day


@pytest.fixture
def local(tmp_path, monkeypatch):
    base = tmp_path / "q"
    base.mkdir()
    monkeypatch.setattr(ui.pilot_performance, "BASE", base)
    monkeypatch.setattr(ui, "settings", lambda: CFG)
    monkeypatch.setattr(virtual_followups, "settings", lambda: CFG)
    monkeypatch.setattr(e110, "signature", lambda *_: "rules")
    return base


def test_all_32_two_checkpoints(local):
    parents = {}
    assert len(panel.MEMBERS) == 32
    for i in range(145):
        day = stage(local, i, parents)
        record = panel.observe(local, local, day, CFG)
        assert record["sessions"] == max(i - 24, 0)
        assert ("report" in record) == (i in (84, 144))
    assert panel.observe(local, local, day, CFG) == record
    assert virtual_reset.virtual_directory(panel.directory(local, 5000).name)
    rows = panel.history(local, 5000)
    assert len(rows[84]["report"]["results"]) == 32
    assert rows[0]["protocol"] == record["report"]["protocol"]
    assert rows[84]["report"]["stage"] == "interim"
    assert all(v["p_adjusted"] is None for v in rows[84]["report"]["results"].values())
    assert record["report"]["stage"] == "final"
    results = record["report"]["results"]
    assert results["E98-B"]["verdict"] == "Référence"
    assert results["E53"]["p_adjusted"] <= 0.05
    assert results["E53"]["positive_months"] == results["E53"]["months"] == 3
    assert results["B"]["p_adjusted"] is None
    assert results["E98-B"]["gain"] == 0 and results["B"]["win_pct"] is None
    assert results["E53"]["gain"] == 120 and results["E53"]["win_pct"] == 50
    assert results["E53"]["fills"] == 4 and results["E53"]["fees"] == pytest.approx(0.48)
    assert results["E53"]["buys"] == 1 and results["E53"]["down_count"] == 120
    assert results["E53"]["sharpe"] > 0 and results["E98-B"]["sharpe"] is None
    assert results["E53"]["down_pct"] == pytest.approx(120 / 5024 * 100)
    app = AppTest.from_string("from ihm.components.e110_observation import render\nrender()").run(timeout=30)
    assert not app.exception and not app.warning
    assert len(app.get("download_button")) == 2
    assert [len(frame.value) for frame in app.dataframe] == [32, 32]
    assert "p ajustée" in app.dataframe[0].value and "p ajustée" not in app.dataframe[1].value
    assert "Conclusion" in app.dataframe[0].value


def test_missing_day_single_calendar_and_signature(local, monkeypatch):
    parents = {}

    def publish(engine, folder, root, mode):
        return json.loads((journal(local, mode, 5000) / f"{day}.json").read_bytes())

    monkeypatch.setattr(virtual_followups, "publish", publish)
    for i in (24, 25, 26):
        day = stage(local, i, parents, skip="B" if i == 25 else None)
        virtual_followups.observe(None, local / "run", local)
    assert not e110.history(local, 5000)
    records = panel.history(local, 5000)
    assert records[-1]["sessions"] == 1
    assert len(records[-1]["books"]["E53"]["transactions"]) == 4
    stats = e110.report(records, panel.MEMBERS)
    assert stats["unpublished"] == 1 and stats["results"]["E53"]["daily_count"] == 0
    assert panel.observe(local, local, day, CFG) == records[-1]
    day = stage(local, 27, parents, wrong="E42")
    with pytest.raises(ValueError, match="Source incompatible"):
        panel.observe(local, local, day, CFG)
    virtual_followups.observe(None, local / "run", local)
    assert len(panel.history(local, 5000)) == 2 and not e110.history(local, 5000)
    monkeypatch.setattr(panel, "signature", lambda *_: "changed")
    with pytest.raises(ValueError, match="Version"):
        panel.observe(local, local, day, CFG)
